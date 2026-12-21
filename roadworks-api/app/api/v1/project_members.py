from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.dependencies.auth import project_access_manager
from app.dependencies.database import get_db
from app.models.user import User
from app.schemas.project_member import (
    ProjectMemberCreate,
    ProjectMemberResponse,
    ProjectMemberUpdate,
)
from app.services.project_member_service import project_member_service
from app.utils.pagination import PaginatedResponse, PaginationParams

router = APIRouter()


@router.get("/{project_id}/members", response_model=PaginatedResponse[ProjectMemberResponse])
def list_project_members(
    project_id: int,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(project_access_manager),
):
    return project_member_service.list_members(db, project_id, PaginationParams(page, size))


@router.post(
    "/{project_id}/members",
    response_model=ProjectMemberResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_project_member(
    project_id: int,
    payload: ProjectMemberCreate,
    db: Session = Depends(get_db),
    _: User = Depends(project_access_manager),
):
    return project_member_service.add_member(db, project_id, payload)


@router.put("/{project_id}/members/{user_id}", response_model=ProjectMemberResponse)
def update_project_member(
    project_id: int,
    user_id: int,
    payload: ProjectMemberUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(project_access_manager),
):
    return project_member_service.update_member(db, project_id, user_id, payload)


@router.delete("/{project_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_project_member(
    project_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(project_access_manager),
):
    project_member_service.remove_member(db, project_id, user_id)
