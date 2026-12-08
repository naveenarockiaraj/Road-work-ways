from typing import List, Optional
from sqlalchemy.orm import Session
from app.core.exceptions import ForbiddenException, NotFoundException
from app.core.permissions import Role
from app.models.project import Project
from app.models.project_member import ProjectAccessLevel
from app.models.user import User
from app.repositories.project_member_repository import project_member_repository
from app.repositories.project_repository import project_repository

# These roles already hold projects:* in ROLE_PERMISSIONS, so they see every project
# and act as editors. Every other role needs an explicit project_members row.
UNRESTRICTED_ROLES = frozenset({Role.SUPER_ADMIN, Role.CONTRACTOR})


class ProjectAccessService:
    """Project-level authorization shared by document and AI endpoints."""

    def get_access_level(self, db: Session, user: User, project_id: int) -> Optional[ProjectAccessLevel]:
        if user.role in UNRESTRICTED_ROLES:
            return ProjectAccessLevel.EDITOR
        member = project_member_repository.get(db, project_id, user.id)
        return member.access_level if member else None

    def require_view(self, db: Session, user: User, project_id: int) -> Project:
        project = project_repository.get_by_id(db, project_id)
        if not project:
            raise NotFoundException("Project", str(project_id))
        if self.get_access_level(db, user, project_id) is None:
            raise ForbiddenException("You do not have access to this project.")
        return project

    def require_edit(self, db: Session, user: User, project_id: int) -> Project:
        project = self.require_view(db, user, project_id)
        if self.get_access_level(db, user, project_id) != ProjectAccessLevel.EDITOR:
            raise ForbiddenException("Editor access to this project is required.")
        return project

    def accessible_project_ids(self, db: Session, user: User) -> Optional[List[int]]:
        """Project ids the user may read, or None when every project is accessible."""
        if user.role in UNRESTRICTED_ROLES:
            return None
        return project_member_repository.list_project_ids_for_user(db, user.id)


project_access_service = ProjectAccessService()
