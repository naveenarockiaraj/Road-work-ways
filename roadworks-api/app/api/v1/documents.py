from urllib.parse import quote

from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.models.user import User
from app.schemas.document import DocumentResponse, DocumentStatusResponse
from app.services.document_service import document_service
from app.utils.pagination import PaginatedResponse, PaginationParams

router = APIRouter()


def _content_disposition(filename: str) -> str:
    # The filename was sanitised at upload (no quotes, backslashes or control characters);
    # the ASCII fallback plus RFC 5987 encoding keeps the header injection-proof.
    fallback = "".join(ch if 0x20 <= ord(ch) < 0x7F and ch not in '"\\%;' else "_" for ch in filename)
    return f"attachment; filename=\"{fallback or 'document'}\"; filename*=UTF-8''{quote(filename, safe='')}"


@router.post(
    "/{project_id}/documents",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def upload_document(
    project_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return document_service.upload(db, current_user, project_id, file.file, file.filename)
    finally:
        file.file.close()


@router.get("/{project_id}/documents", response_model=PaginatedResponse[DocumentResponse])
def list_documents(
    project_id: int,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return document_service.list_documents(db, current_user, project_id, PaginationParams(page, size))


@router.get("/{project_id}/documents/{document_id}", response_model=DocumentResponse)
def get_document(
    project_id: int,
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return document_service.get_document(db, current_user, project_id, document_id)


@router.get("/{project_id}/documents/{document_id}/status", response_model=DocumentStatusResponse)
def get_document_status(
    project_id: int,
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return document_service.get_status(db, current_user, project_id, document_id)


@router.get("/{project_id}/documents/{document_id}/download")
def download_document(
    project_id: int,
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    path, document = document_service.get_download(db, current_user, project_id, document_id)
    return FileResponse(
        path,
        media_type=document.content_type,
        headers={
            "Content-Disposition": _content_disposition(document.original_filename),
            "Cache-Control": "private, no-store",
            "Pragma": "no-cache",
            "X-Content-Type-Options": "nosniff",
        },
    )
