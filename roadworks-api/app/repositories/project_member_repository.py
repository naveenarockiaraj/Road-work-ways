from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.project_member import ProjectMember


class ProjectMemberRepository:
    def get(self, db: Session, project_id: int, user_id: int) -> Optional[ProjectMember]:
        return (
            db.query(ProjectMember)
            .filter(ProjectMember.project_id == project_id, ProjectMember.user_id == user_id)
            .first()
        )

    def list_project_ids_for_user(self, db: Session, user_id: int) -> List[int]:
        rows = db.query(ProjectMember.project_id).filter(ProjectMember.user_id == user_id).all()
        return [row[0] for row in rows]


project_member_repository = ProjectMemberRepository()
