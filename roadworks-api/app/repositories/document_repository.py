from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from app.models.ai_document import AIDocument


class DocumentRepository:
    def get_for_project(self, db: Session, project_id: int, document_id: int) -> Optional[AIDocument]:
        # Always scoped by project so a document id from another project never resolves.
        return (
            db.query(AIDocument)
            .filter(AIDocument.id == document_id, AIDocument.project_id == project_id)
            .first()
        )

    def get_by_hash(self, db: Session, project_id: int, sha256: str) -> Optional[AIDocument]:
        return (
            db.query(AIDocument)
            .filter(AIDocument.project_id == project_id, AIDocument.sha256 == sha256)
            .first()
        )

    def list_for_project(
        self, db: Session, project_id: int, skip: int = 0, limit: int = 20
    ) -> Tuple[List[AIDocument], int]:
        query = db.query(AIDocument).filter(AIDocument.project_id == project_id)
        total = query.count()
        items = (
            query.order_by(AIDocument.created_at.desc(), AIDocument.id.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total

    def create(self, db: Session, document: AIDocument) -> AIDocument:
        db.add(document)
        try:
            db.commit()
        except Exception:
            db.rollback()
            raise
        db.refresh(document)
        return document


document_repository = DocumentRepository()
