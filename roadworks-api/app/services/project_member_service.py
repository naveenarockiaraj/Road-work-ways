from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.models.project_member import ProjectMember
from app.repositories.project_member_repository import project_member_repository
from app.repositories.project_repository import project_repository
from app.repositories.user_repository import user_repository
from app.schemas.project_member import (
    ProjectMemberCreate,
    ProjectMemberResponse,
    ProjectMemberUpdate,
)
from app.utils.pagination import PaginatedResponse, PaginationParams

_UNIQUE_VIOLATION = "23505"
_FOREIGN_KEY_VIOLATION = "23503"


def _to_response(member: ProjectMember) -> ProjectMemberResponse:
    return ProjectMemberResponse(
        id=member.id,
        project_id=member.project_id,
        user_id=member.user_id,
        username=member.user.username,
        full_name=member.user.full_name,
        access_level=member.access_level,
        created_at=member.created_at,
    )


class ProjectMemberService:
    """Membership management. Callers must already be restricted to SUPER_ADMIN/CONTRACTOR."""

    def _require_project(self, db: Session, project_id: int) -> None:
        if not project_repository.get_by_id(db, project_id):
            raise NotFoundException("Project", str(project_id))

    def _require_member(self, db: Session, project_id: int, user_id: int) -> ProjectMember:
        member = project_member_repository.get_with_user(db, project_id, user_id)
        if not member:
            raise NotFoundException("Project member", str(user_id))
        return member

    def list_members(
        self, db: Session, project_id: int, params: PaginationParams
    ) -> PaginatedResponse[ProjectMemberResponse]:
        self._require_project(db, project_id)
        items, total = project_member_repository.list_for_project(
            db, project_id, skip=params.skip, limit=params.limit
        )
        return PaginatedResponse(
            items=[_to_response(m) for m in items], total=total, page=params.page, size=params.limit
        )

    def add_member(
        self, db: Session, project_id: int, payload: ProjectMemberCreate
    ) -> ProjectMemberResponse:
        self._require_project(db, project_id)
        if not user_repository.get_by_id(db, payload.user_id):
            raise NotFoundException("User", str(payload.user_id))
        if project_member_repository.get(db, project_id, payload.user_id):
            raise ConflictException("User is already a member of this project.")
        try:
            project_member_repository.create(db, project_id, payload.user_id, payload.access_level)
        except IntegrityError as exc:
            # The unique constraint is the source of truth when two requests race.
            code = getattr(exc.orig, "pgcode", None)
            if code == _UNIQUE_VIOLATION:
                raise ConflictException("User is already a member of this project.") from None
            if code == _FOREIGN_KEY_VIOLATION:
                raise NotFoundException("Project or user") from None
            raise
        return _to_response(self._require_member(db, project_id, payload.user_id))

    def update_member(
        self, db: Session, project_id: int, user_id: int, payload: ProjectMemberUpdate
    ) -> ProjectMemberResponse:
        self._require_project(db, project_id)
        member = self._require_member(db, project_id, user_id)
        project_member_repository.update_access_level(db, member, payload.access_level)
        return _to_response(self._require_member(db, project_id, user_id))

    def remove_member(self, db: Session, project_id: int, user_id: int) -> None:
        self._require_project(db, project_id)
        member = self._require_member(db, project_id, user_id)
        project_member_repository.delete(db, member)


project_member_service = ProjectMemberService()
