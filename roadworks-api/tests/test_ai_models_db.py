"""Constraints and pgvector behaviour of the AI tables (disposable PostgreSQL only)."""
import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.pool import NullPool

from app.core.permissions import Role
from app.models.ai_document import AIDocument, AIDocumentChunk, DocumentStatus, EMBEDDING_DIMENSIONS
from app.models.project import Project
from app.models.project_member import ProjectAccessLevel, ProjectMember
from app.models.user import User
from app.db import base as _registry  # noqa: F401

pytestmark = pytest.mark.disposable_db


@pytest.fixture
def session(migrated_db):
    engine = create_engine(migrated_db, poolclass=NullPool)
    with Session(engine) as db:
        yield db
    engine.dispose()


def _seed(db):
    user = User(username="pm", email="pm@example.com", full_name="PM", password_hash="x", role=Role.PROJECT_MANAGER)
    project = Project(project_code="P-1", project_name="Road A")
    db.add_all([user, project])
    db.commit()
    return user, project


def _document(project, user, sha="a" * 64, name="stored-1.pdf"):
    return AIDocument(
        project_id=project.id,
        uploaded_by=user.id,
        original_filename="report.pdf",
        stored_filename=name,
        content_type="application/pdf",
        size_bytes=10,
        sha256=sha,
    )


def _vector(first: float):
    values = [0.0] * EMBEDDING_DIMENSIONS
    values[0] = first
    values[1] = 1.0
    return values


def test_membership_is_unique_per_project_and_user(session):
    user, project = _seed(session)
    session.add(ProjectMember(project_id=project.id, user_id=user.id, access_level=ProjectAccessLevel.VIEWER))
    session.commit()
    session.add(ProjectMember(project_id=project.id, user_id=user.id, access_level=ProjectAccessLevel.EDITOR))
    with pytest.raises(IntegrityError):
        session.commit()


def test_deleting_project_is_blocked_by_documents_but_not_by_members(session):
    user, project = _seed(session)
    session.add(ProjectMember(project_id=project.id, user_id=user.id))
    session.commit()
    session.delete(project)
    session.commit()  # members cascade

    other = Project(project_code="P-2", project_name="Road B")
    session.add(other)
    session.commit()
    session.add(_document(other, user))
    session.commit()
    session.delete(other)
    with pytest.raises(IntegrityError):
        session.commit()


def test_duplicate_content_is_rejected_per_project_only(session):
    user, project = _seed(session)
    other = Project(project_code="P-2", project_name="Road B")
    session.add(other)
    session.commit()

    session.add(_document(project, user, name="stored-1.pdf"))
    session.add(_document(other, user, name="stored-2.pdf"))  # same hash, different project
    session.commit()

    session.add(_document(project, user, name="stored-3.pdf"))
    with pytest.raises(IntegrityError):
        session.commit()


def test_chunks_cascade_with_document_and_support_cosine_search(session):
    user, project = _seed(session)
    document = _document(project, user)
    session.add(document)
    session.commit()
    assert document.status == DocumentStatus.PENDING

    session.add_all(
        [
            AIDocumentChunk(document_id=document.id, project_id=project.id, chunk_index=0, content="near", embedding=_vector(0.1)),
            AIDocumentChunk(document_id=document.id, project_id=project.id, chunk_index=1, content="far", embedding=_vector(50.0)),
        ]
    )
    session.commit()

    nearest = session.scalars(
        select(AIDocumentChunk)
        .where(AIDocumentChunk.project_id == project.id)
        .order_by(AIDocumentChunk.embedding.cosine_distance(_vector(0.0)))
        .limit(1)
    ).one()
    assert nearest.content == "near"

    session.delete(document)
    session.commit()
    assert session.scalars(select(AIDocumentChunk)).all() == []
