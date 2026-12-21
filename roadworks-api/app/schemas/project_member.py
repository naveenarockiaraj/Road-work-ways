from datetime import datetime

from pydantic import BaseModel, Field

from app.models.project_member import ProjectAccessLevel


class ProjectMemberCreate(BaseModel):
    user_id: int = Field(..., ge=1)
    access_level: ProjectAccessLevel = ProjectAccessLevel.VIEWER


class ProjectMemberUpdate(BaseModel):
    access_level: ProjectAccessLevel


class ProjectMemberResponse(BaseModel):
    id: int
    project_id: int
    user_id: int
    username: str
    full_name: str
    access_level: ProjectAccessLevel
    created_at: datetime
