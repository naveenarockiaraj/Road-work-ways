from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.models.ai_document import DocumentStatus


class DocumentResponse(BaseModel):
    id: int
    project_id: int
    uploaded_by: int
    original_filename: str
    content_type: str
    size_bytes: int
    status: DocumentStatus
    chunk_count: int
    error_message: Optional[str]
    created_at: datetime
    updated_at: datetime
    processed_at: Optional[datetime]

    model_config = {"from_attributes": True}


class DocumentStatusResponse(BaseModel):
    id: int
    status: DocumentStatus
    chunk_count: int
    error_message: Optional[str]
    updated_at: datetime
    processed_at: Optional[datetime]

    model_config = {"from_attributes": True}
