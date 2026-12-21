"""Fixtures for API tests that run against the disposable PostgreSQL database.

The application's ``get_db`` dependency is overridden to use the disposable database, while
authentication stays real: users are stored in the database and called with genuine JWTs.
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import settings
from app.core.permissions import Role
from app.core.security import create_access_token
from app.dependencies.database import get_db
from app.main import app
from app.models.project import Project
from app.models.project_member import ProjectAccessLevel, ProjectMember
from app.models.user import User


class Seeder:
    def __init__(self, session_factory):
        self._session_factory = session_factory
        self._counter = 0

    def user(self, role: Role, **overrides) -> dict:
        self._counter += 1
        with self._session_factory() as db:
            user = User(
                username=overrides.get("username", f"user{self._counter}"),
                email=f"user{self._counter}@example.com",
                full_name=overrides.get("full_name", f"User {self._counter}"),
                password_hash="not-a-real-hash",
                role=role,
                is_active=overrides.get("is_active", True),
            )
            db.add(user)
            db.commit()
            user_id = user.id
        token = create_access_token(user_id)
        return {"id": user_id, "headers": {"Authorization": f"Bearer {token}"}}

    def project(self, code: str = None) -> int:
        self._counter += 1
        with self._session_factory() as db:
            project = Project(project_code=code or f"P-{self._counter}", project_name=f"Project {self._counter}")
            db.add(project)
            db.commit()
            return project.id

    def member(self, project_id: int, user_id: int, level: ProjectAccessLevel) -> None:
        with self._session_factory() as db:
            db.add(ProjectMember(project_id=project_id, user_id=user_id, access_level=level))
            db.commit()

    def count(self, model) -> int:
        with self._session_factory() as db:
            return db.query(model).count()

    def rows(self, model) -> list:
        with self._session_factory() as db:
            return db.query(model).all()


@pytest.fixture
def storage_root(tmp_path, monkeypatch):
    """Per-test document storage inside pytest's temporary directory (never the real storage dir)."""
    root = tmp_path / "document-storage"
    monkeypatch.setattr(settings, "DOCUMENT_STORAGE_DIR", str(root))
    return root


@pytest.fixture
def session_factory(migrated_db):
    engine = create_engine(migrated_db, poolclass=NullPool)
    yield sessionmaker(bind=engine, autoflush=False)
    engine.dispose()


@pytest.fixture
def seed(session_factory):
    return Seeder(session_factory)


@pytest.fixture
def client(session_factory, storage_root):
    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        yield TestClient(app, raise_server_exceptions=False)
    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def small_upload_limit(monkeypatch):
    monkeypatch.setattr(settings, "DOCUMENT_MAX_SIZE_MB", 1)
    return 1024 * 1024
