from sqlalchemy import Column, Integer, DateTime, ForeignKey, UniqueConstraint, Enum as SAEnum
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db.base_class import Base
import enum


class ProjectAccessLevel(str, enum.Enum):
    VIEWER = "VIEWER"  # read documents and use the AI assistant
    EDITOR = "EDITOR"  # additionally upload and delete documents


class ProjectMember(Base):
    __tablename__ = "project_members"
    __table_args__ = (
        UniqueConstraint("project_id", "user_id", name="uq_project_members_project_user"),
    )

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    access_level = Column(
        SAEnum(
            ProjectAccessLevel,
            name="project_access_level_enum",
            values_callable=lambda x: [e.value for e in x],
        ),
        nullable=False,
        default=ProjectAccessLevel.VIEWER,
    )
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project")
    user = relationship("User")

    def __repr__(self):
        return f"<ProjectMember project={self.project_id} user={self.user_id} level={self.access_level}>"
