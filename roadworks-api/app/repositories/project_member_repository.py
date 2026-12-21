from typing import List, Optional, Tuple
from sqlalchemy.orm import Session, joinedload
from app.models.project_member import ProjectAccessLevel, ProjectMember


class ProjectMemberRepository:
    def get(self, db: Session, project_id: int, user_id: int) -> Optional[ProjectMember]:
        return (
            db.query(ProjectMember)
            .filter(ProjectMember.project_id == project_id, ProjectMember.user_id == user_id)
            .first()
        )

    def get_with_user(self, db: Session, project_id: int, user_id: int) -> Optional[ProjectMember]:
        return (
            db.query(ProjectMember)
            .options(joinedload(ProjectMember.user))
            .filter(ProjectMember.project_id == project_id, ProjectMember.user_id == user_id)
            .first()
        )

    def list_project_ids_for_user(self, db: Session, user_id: int) -> List[int]:
        rows = db.query(ProjectMember.project_id).filter(ProjectMember.user_id == user_id).all()
        return [row[0] for row in rows]

    def list_for_project(
        self, db: Session, project_id: int, skip: int = 0, limit: int = 20
    ) -> Tuple[List[ProjectMember], int]:
        query = db.query(ProjectMember).filter(ProjectMember.project_id == project_id)
        total = query.count()
        items = (
            query.options(joinedload(ProjectMember.user))
            .order_by(ProjectMember.id)
            .offset(skip)
            .limit(limit)
            .all()
        )
        return items, total

    def create(
        self, db: Session, project_id: int, user_id: int, access_level: ProjectAccessLevel
    ) -> ProjectMember:
        member = ProjectMember(project_id=project_id, user_id=user_id, access_level=access_level)
        db.add(member)
        try:
            db.commit()
        except Exception:
            db.rollback()
            raise
        return member

    def update_access_level(
        self, db: Session, member: ProjectMember, access_level: ProjectAccessLevel
    ) -> ProjectMember:
        member.access_level = access_level
        db.commit()
        return member

    def delete(self, db: Session, member: ProjectMember) -> None:
        db.delete(member)
        db.commit()


project_member_repository = ProjectMemberRepository()
