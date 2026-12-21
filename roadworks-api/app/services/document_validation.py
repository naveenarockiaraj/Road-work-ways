"""Document validation for uploads: filename sanitising and PDF/DOCX content checks.

Nothing here extracts text or extracts archive members to disk. Client-supplied MIME types
are never consulted; the content type is derived from the validated file structure.
"""
import logging
import re
import unicodedata
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
from xml.etree import ElementTree

from app.core.exceptions import AppException, UnsupportedMediaTypeException

logger = logging.getLogger(__name__)

PDF_CONTENT_TYPE = "application/pdf"
DOCX_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

# Initial supported formats (PDF and DOCX); extend here and add a validator below.
ALLOWED_EXTENSIONS = {".pdf": PDF_CONTENT_TYPE, ".docx": DOCX_CONTENT_TYPE}

MAX_FILENAME_LENGTH = 200

# DOCX (zip) limits guarding against zip bombs and pathological archives.
MAX_ZIP_ENTRIES = 5000
MAX_ZIP_UNCOMPRESSED_BYTES = 150 * 1024 * 1024
MAX_ZIP_XML_PART_BYTES = 20 * 1024 * 1024
MAX_ZIP_COMPRESSION_RATIO = 100
ZIP_RATIO_MIN_ENTRY_BYTES = 1024 * 1024
MAX_METADATA_PART_BYTES = 1024 * 1024

_WORD_MAIN_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"
_OFFICE_DOCUMENT_REL_SUFFIX = "/officeDocument"
_PDF_HEADER = re.compile(rb"%PDF-[12]\.\d")
_UNSAFE_FILENAME_CHARS = re.compile(r'[<>:"/\\|?*]')
_FORBIDDEN_UNICODE_CATEGORIES = {"Cc", "Cf", "Cs", "Co", "Cn", "Zl", "Zp"}


class InvalidDocumentError(AppException):
    def __init__(self, detail: str, error_code: str = "INVALID_DOCUMENT"):
        super().__init__(status_code=400, detail=detail, error_code=error_code)


@dataclass(frozen=True)
class ValidatedDocument:
    extension: str
    content_type: str


def sanitize_filename(raw_name: Optional[str]) -> str:
    """Return a display-safe filename. The result is metadata only and never a filesystem path."""
    name = unicodedata.normalize("NFC", raw_name or "")
    name = name.replace("\\", "/").rsplit("/", 1)[-1]
    name = "".join(ch for ch in name if unicodedata.category(ch) not in _FORBIDDEN_UNICODE_CATEGORIES)
    name = _UNSAFE_FILENAME_CHARS.sub("_", name)
    name = re.sub(r"\s+", " ", name).strip(" .")
    if len(name) > MAX_FILENAME_LENGTH:
        stem, dot, ext = name.rpartition(".")
        if dot and 0 < len(ext) <= 10:
            name = stem[: MAX_FILENAME_LENGTH - len(ext) - 1].rstrip(" .") + "." + ext
        else:
            name = name[:MAX_FILENAME_LENGTH]
    return name


def resolve_extension(sanitized_name: str) -> str:
    """Case-insensitive extension allowlist check on the sanitised filename."""
    if not sanitized_name or "." not in sanitized_name.lstrip("."):
        raise UnsupportedMediaTypeException("A file with a .pdf or .docx extension is required.")
    extension = "." + sanitized_name.rsplit(".", 1)[-1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise UnsupportedMediaTypeException(
            f"Unsupported file type. Allowed types: {', '.join(sorted(ALLOWED_EXTENSIONS))}."
        )
    return extension


def validate_document(path: Path, extension: str) -> ValidatedDocument:
    """Validate that the file content matches ``extension`` and is structurally readable."""
    if extension == ".pdf":
        _validate_pdf(path)
    elif extension == ".docx":
        _validate_docx(path)
    else:  # pragma: no cover - resolve_extension already filters
        raise UnsupportedMediaTypeException()
    return ValidatedDocument(extension=extension, content_type=ALLOWED_EXTENSIONS[extension])


def _validate_pdf(path: Path) -> None:
    from pypdf import PdfReader

    size = path.stat().st_size
    with path.open("rb") as handle:
        head = handle.read(16)
        handle.seek(max(0, size - 2048))
        tail = handle.read()
    if not head.startswith(b"%PDF-") or not _PDF_HEADER.match(head):
        raise InvalidDocumentError("File content is not a valid PDF (missing PDF signature).")
    if b"%%EOF" not in tail:
        raise InvalidDocumentError("PDF appears to be truncated or corrupted.")

    try:
        reader = PdfReader(str(path))
        if reader.is_encrypted:
            raise InvalidDocumentError("Password-protected PDFs are not supported.", "ENCRYPTED_DOCUMENT")
        if len(reader.pages) < 1:
            raise InvalidDocumentError("PDF contains no pages.")
        reader.pages[0]
    except InvalidDocumentError:
        raise
    except Exception:
        logger.warning("PDF structure validation failed", exc_info=True)
        raise InvalidDocumentError("PDF could not be read; the file may be corrupted.") from None


def _validate_docx(path: Path) -> None:
    with path.open("rb") as handle:
        if handle.read(4) != b"PK\x03\x04":
            raise InvalidDocumentError("File content is not a valid DOCX (missing ZIP signature).")

    try:
        with zipfile.ZipFile(path) as archive:
            _check_archive_limits(archive)
            names = set(archive.namelist())
            for required in ("[Content_Types].xml", "_rels/.rels", "word/document.xml"):
                if required not in names:
                    raise InvalidDocumentError(
                        f"File is not a valid Word document (missing '{required}')."
                    )
            if any(name.lower().endswith("vbaproject.bin") for name in names):
                raise InvalidDocumentError("Macro-enabled documents are not supported.")
            _check_content_types(_read_xml(archive, "[Content_Types].xml"))
            _check_package_relationships(_read_xml(archive, "_rels/.rels"))
    except InvalidDocumentError:
        raise
    except (zipfile.BadZipFile, zipfile.LargeZipFile, NotImplementedError, RuntimeError, EOFError, OSError):
        raise InvalidDocumentError("DOCX archive is corrupted or unreadable.") from None

    try:
        from docx import Document

        Document(str(path))
    except Exception:
        logger.warning("DOCX structure validation failed", exc_info=True)
        raise InvalidDocumentError("DOCX could not be read; the file may be corrupted.") from None


def _check_archive_limits(archive: zipfile.ZipFile) -> None:
    entries = archive.infolist()
    if len(entries) > MAX_ZIP_ENTRIES:
        raise InvalidDocumentError("Document archive contains too many entries.")
    total = 0
    for info in entries:
        name = info.filename
        if name.startswith("/") or "\\" in name or ".." in name.split("/"):
            raise InvalidDocumentError("Document archive contains an unsafe entry path.")
        if info.flag_bits & 0x1:
            raise InvalidDocumentError("Encrypted documents are not supported.", "ENCRYPTED_DOCUMENT")
        total += info.file_size
        if total > MAX_ZIP_UNCOMPRESSED_BYTES:
            raise InvalidDocumentError("Document expands to an unreasonable size.")
        if name.lower().endswith((".xml", ".rels")) and info.file_size > MAX_ZIP_XML_PART_BYTES:
            raise InvalidDocumentError("Document contains an oversized XML part.")
        if (
            info.file_size > ZIP_RATIO_MIN_ENTRY_BYTES
            and info.file_size > max(info.compress_size, 1) * MAX_ZIP_COMPRESSION_RATIO
        ):
            raise InvalidDocumentError("Document has a suspicious compression ratio.")


def _read_xml(archive: zipfile.ZipFile, name: str) -> ElementTree.Element:
    with archive.open(name) as member:
        data = member.read(MAX_METADATA_PART_BYTES + 1)
    if len(data) > MAX_METADATA_PART_BYTES:
        raise InvalidDocumentError("Document metadata part is too large.")
    # OOXML package parts never need a DTD; rejecting it blocks entity-expansion attacks.
    lowered = data.lower()
    if b"<!doctype" in lowered or b"<!entity" in lowered:
        raise InvalidDocumentError("Document contains forbidden XML declarations.")
    try:
        return ElementTree.fromstring(data)
    except ElementTree.ParseError:
        raise InvalidDocumentError("Document package metadata is malformed.") from None


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _check_content_types(root: ElementTree.Element) -> None:
    for element in root:
        if (
            _local_name(element.tag) == "Override"
            and element.get("PartName") == "/word/document.xml"
            and element.get("ContentType") == _WORD_MAIN_CONTENT_TYPE
        ):
            return
    raise InvalidDocumentError("File is not a standard Word (.docx) document.")


def _check_package_relationships(root: ElementTree.Element) -> None:
    for element in root:
        if (
            _local_name(element.tag) == "Relationship"
            and (element.get("Type") or "").endswith(_OFFICE_DOCUMENT_REL_SUFFIX)
            and (element.get("Target") or "").lstrip("/") == "word/document.xml"
        ):
            return
    raise InvalidDocumentError("File is not a standard Word (.docx) document.")
