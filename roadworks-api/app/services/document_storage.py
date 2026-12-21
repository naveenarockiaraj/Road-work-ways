"""Local-disk storage for uploaded project documents.

Files live under ``DOCUMENT_STORAGE_DIR`` with server-generated names only; the
user-supplied filename is never used as a path. Uploads are streamed into a staging
file inside the storage root, validated, then atomically moved to their final name.
"""
import hashlib
import io
import logging
import os
import re
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Optional

from app.core.config import settings
from app.core.exceptions import AppException, PayloadTooLargeException
from app.services.document_validation import InvalidDocumentError

logger = logging.getLogger(__name__)

CHUNK_SIZE = 64 * 1024
STAGING_DIR_NAME = ".incoming"
_STORED_NAME = re.compile(r"^[0-9a-f]{32}\.(pdf|docx)$")
_O_BINARY = getattr(os, "O_BINARY", 0)


class DocumentStorageError(AppException):
    def __init__(self, detail: str = "Document storage is currently unavailable.", error_code: str = "STORAGE_ERROR"):
        super().__init__(status_code=500, detail=detail, error_code=error_code)


class StoredFileMissingError(AppException):
    def __init__(self):
        super().__init__(
            status_code=404,
            detail="The stored file for this document is no longer available.",
            error_code="DOCUMENT_FILE_MISSING",
        )


@dataclass(frozen=True)
class StagedFile:
    path: Path
    size_bytes: int
    sha256: str


class DocumentStorage:
    def __init__(self, root: str, chunk_size: int = CHUNK_SIZE):
        self._configured_root = Path(root)
        self._chunk_size = chunk_size

    @property
    def root(self) -> Path:
        return self._configured_root.resolve()

    def stage(self, source: BinaryIO, max_bytes: int) -> StagedFile:
        """Stream ``source`` into a private staging file, enforcing the size limit while reading."""
        staging_dir = self._ensure_staging_dir()
        staged_path = staging_dir / f"{uuid.uuid4().hex}.part"
        digest = hashlib.sha256()
        total = 0
        try:
            try:
                source.seek(0)
            except (AttributeError, io.UnsupportedOperation):
                pass  # non-seekable sources are read from their current position
            fd = os.open(staged_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | _O_BINARY, 0o600)
            with os.fdopen(fd, "wb") as out:
                while True:
                    chunk = source.read(self._chunk_size)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > max_bytes:
                        raise PayloadTooLargeException(
                            f"File exceeds the maximum allowed size of {max_bytes // (1024 * 1024)} MB."
                        )
                    digest.update(chunk)
                    out.write(chunk)
            if total == 0:
                raise InvalidDocumentError("The uploaded file is empty.", "EMPTY_DOCUMENT")
        except AppException:
            self._unlink_quietly(staged_path)
            raise
        except OSError:
            self._unlink_quietly(staged_path)
            logger.exception("Failed to write staged upload")
            raise DocumentStorageError() from None
        return StagedFile(path=staged_path, size_bytes=total, sha256=digest.hexdigest())

    def commit(self, staged: StagedFile, extension: str) -> str:
        """Atomically move a staged file to its final server-generated name and return that name."""
        stored_filename = f"{uuid.uuid4().hex}{extension}"
        if not _STORED_NAME.match(stored_filename):
            raise DocumentStorageError()
        final_path = self.root / stored_filename
        try:
            if final_path.exists() or final_path.is_symlink():
                raise DocumentStorageError()
            os.replace(staged.path, final_path)
        except OSError:
            logger.exception("Failed to finalise stored document")
            raise DocumentStorageError() from None
        return stored_filename

    def discard(self, staged: StagedFile) -> None:
        self._unlink_quietly(staged.path)

    def delete(self, stored_filename: str) -> None:
        """Best-effort removal used to roll back after a failed database write."""
        try:
            self._unlink_quietly(self.resolve(stored_filename))
        except AppException:
            logger.warning("Refusing to delete an invalid stored filename")

    def resolve(self, stored_filename: str) -> Path:
        """Map a stored filename to a path guaranteed to be a regular file inside the storage root."""
        if not _STORED_NAME.match(stored_filename or ""):
            raise StoredFileMissingError()
        root = self.root
        path = root / stored_filename
        try:
            if path.is_symlink():
                raise StoredFileMissingError()
            resolved = path.resolve()
        except OSError:
            raise StoredFileMissingError() from None
        if resolved.parent != root:
            raise StoredFileMissingError()
        return resolved

    def existing_file(self, stored_filename: str) -> Path:
        path = self.resolve(stored_filename)
        if not path.is_file():
            raise StoredFileMissingError()
        return path

    def _ensure_staging_dir(self) -> Path:
        staging = self.root / STAGING_DIR_NAME
        try:
            staging.mkdir(parents=True, exist_ok=True, mode=0o700)
        except OSError:
            logger.exception("Failed to create document storage directory")
            raise DocumentStorageError() from None
        return staging

    @staticmethod
    def _unlink_quietly(path: Optional[Path]) -> None:
        if path is None:
            return
        try:
            path.unlink()
        except FileNotFoundError:
            pass
        except OSError:
            logger.warning("Could not remove file during cleanup", exc_info=True)


def get_document_storage() -> DocumentStorage:
    return DocumentStorage(settings.DOCUMENT_STORAGE_DIR)
