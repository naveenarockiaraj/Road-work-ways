import logging
from pathlib import Path
from typing import BinaryIO, Optional, Tuple

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import ConflictException, NotFoundException
from app.models.ai_document import AIDocument, DocumentStatus
from app.models.user import User
from app.repositories.document_repository import document_repository
from app.schemas.document import DocumentResponse, DocumentStatusResponse
from app.services.document_storage import DocumentStorage, get_document_storage
from app.services.document_validation import (
    InvalidDocumentError,
    resolve_extension,
    sanitize_filename,
    validate_document,
)
from app.services.project_access_service import project_access_service
from app.utils.pagination import PaginatedResponse, PaginationParams

logger = logging.getLogger(__name__)

_UNIQUE_VIOLATION = "23505"


class DocumentService:
    def upload(
        self,
        db: Session,
        user: User,
        project_id: int,
        source: BinaryIO,
        raw_filename: Optional[str],
        storage: Optional[DocumentStorage] = None,
    ) -> DocumentResponse:
        project_access_service.require_edit(db, user, project_id)

        filename = sanitize_filename(raw_filename)
        if not filename:
            raise InvalidDocumentError("A filename is required.", "FILENAME_REQUIRED")
        extension = resolve_extension(filename)

        storage = storage or get_document_storage()
        staged = storage.stage(source, settings.document_max_size_bytes)
        stored_filename: Optional[str] = None
        try:
            validated = validate_document(staged.path, extension)
            if document_repository.get_by_hash(db, project_id, staged.sha256):
                raise ConflictException("This document has already been uploaded to the project.")
            stored_filename = storage.commit(staged, extension)
            document = AIDocument(
                project_id=project_id,
                uploaded_by=user.id,
                original_filename=filename,
                stored_filename=stored_filename,
                content_type=validated.content_type,
                size_bytes=staged.size_bytes,
                sha256=staged.sha256,
                status=DocumentStatus.PENDING,
            )
            document_repository.create(db, document)
        except BaseException as exc:
            # Never leave a staged or finalised file behind without its database record.
            storage.discard(staged)
            if stored_filename:
                storage.delete(stored_filename)
            if isinstance(exc, IntegrityError) and getattr(exc.orig, "pgcode", None) == _UNIQUE_VIOLATION:
                raise ConflictException("This document has already been uploaded to the project.") from None
            raise
        return DocumentResponse.model_validate(document)

    def list_documents(
        self, db: Session, user: User, project_id: int, params: PaginationParams
    ) -> PaginatedResponse[DocumentResponse]:
        project_access_service.require_view(db, user, project_id)
        items, total = document_repository.list_for_project(
            db, project_id, skip=params.skip, limit=params.limit
        )
        return PaginatedResponse(
            items=[DocumentResponse.model_validate(d) for d in items],
            total=total,
            page=params.page,
            size=params.limit,
        )

    def get_document(self, db: Session, user: User, project_id: int, document_id: int) -> DocumentResponse:
        return DocumentResponse.model_validate(self._get_authorized(db, user, project_id, document_id))

    def get_status(
        self, db: Session, user: User, project_id: int, document_id: int
    ) -> DocumentStatusResponse:
        return DocumentStatusResponse.model_validate(
            self._get_authorized(db, user, project_id, document_id)
        )

    def get_download(
        self,
        db: Session,
        user: User,
        project_id: int,
        document_id: int,
        storage: Optional[DocumentStorage] = None,
    ) -> Tuple[Path, AIDocument]:
        document = self._get_authorized(db, user, project_id, document_id)
        path = (storage or get_document_storage()).existing_file(document.stored_filename)
        return path, document

    def _get_authorized(self, db: Session, user: User, project_id: int, document_id: int) -> AIDocument:
        # Authorisation runs before any document lookup or file access.
        project_access_service.require_view(db, user, project_id)
        document = document_repository.get_for_project(db, project_id, document_id)
        if not document:
            raise NotFoundException("Document", str(document_id))
        return document


document_service = DocumentService()
