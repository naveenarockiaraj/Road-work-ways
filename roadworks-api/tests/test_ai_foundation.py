"""AI settings and project-level authorization (no database or network access)."""
from types import SimpleNamespace

import pytest

from app.core.config import Settings
from app.core.exceptions import ForbiddenException, NotFoundException
from app.core.permissions import Role
from app.models.project_member import ProjectAccessLevel, ProjectMember
from app.services import project_access_service as access_module
from app.services.project_access_service import project_access_service

AI_ENV_VARS = (
    "AZURE_OPENAI_ENDPOINT",
    "AZURE_OPENAI_API_KEY",
    "AZURE_OPENAI_CHAT_DEPLOYMENT",
    "AZURE_OPENAI_EMBEDDING_DEPLOYMENT",
    "DOCUMENT_STORAGE_DIR",
    "DOCUMENT_MAX_SIZE_MB",
)


@pytest.fixture
def clean_ai_env(monkeypatch):
    for name in AI_ENV_VARS:
        monkeypatch.delenv(name, raising=False)


def test_settings_load_without_ai_credentials(clean_ai_env):
    settings = Settings(_env_file=None)
    assert settings.ai_configured is False
    assert settings.AZURE_OPENAI_API_KEY is None
    assert settings.document_max_size_bytes == 20 * 1024 * 1024


def test_ai_requires_every_azure_setting(clean_ai_env):
    values = dict(
        AZURE_OPENAI_ENDPOINT="https://example.openai.azure.com",
        AZURE_OPENAI_API_KEY="test-key",
        AZURE_OPENAI_CHAT_DEPLOYMENT="chat",
        AZURE_OPENAI_EMBEDDING_DEPLOYMENT="embed",
    )
    assert Settings(_env_file=None, **values).ai_configured is True
    for missing in values:
        partial = {k: v for k, v in values.items() if k != missing}
        assert Settings(_env_file=None, **partial).ai_configured is False


def test_document_size_limit_is_bounded(clean_ai_env):
    with pytest.raises(ValueError):
        Settings(_env_file=None, DOCUMENT_MAX_SIZE_MB=0)
    with pytest.raises(ValueError):
        Settings(_env_file=None, DOCUMENT_MAX_SIZE_MB=1000)


def _user(role: Role, user_id: int = 7):
    return SimpleNamespace(id=user_id, role=role)


@pytest.fixture
def fake_store(monkeypatch):
    """In-memory stand-ins for the project and membership repositories."""
    store = SimpleNamespace(projects={1: SimpleNamespace(id=1), 2: SimpleNamespace(id=2)}, members={})

    monkeypatch.setattr(
        access_module.project_repository, "get_by_id", lambda db, pid: store.projects.get(pid)
    )
    monkeypatch.setattr(
        access_module.project_member_repository,
        "get",
        lambda db, pid, uid: store.members.get((pid, uid)),
    )
    monkeypatch.setattr(
        access_module.project_member_repository,
        "list_project_ids_for_user",
        lambda db, uid: [pid for (pid, user) in store.members if user == uid],
    )
    return store


def _member(project_id: int, user_id: int, level: ProjectAccessLevel) -> ProjectMember:
    return ProjectMember(project_id=project_id, user_id=user_id, access_level=level)


@pytest.mark.parametrize("role", [Role.SUPER_ADMIN, Role.CONTRACTOR])
def test_unrestricted_roles_access_every_project(fake_store, role):
    user = _user(role)
    assert project_access_service.require_edit(None, user, 1).id == 1
    assert project_access_service.accessible_project_ids(None, user) is None


@pytest.mark.parametrize(
    "role",
    [Role.PROJECT_MANAGER, Role.SITE_ENGINEER, Role.SITE_SUPERVISOR, Role.STORE_KEEPER, Role.ACCOUNTANT],
)
def test_other_roles_need_membership(fake_store, role):
    user = _user(role)
    with pytest.raises(ForbiddenException):
        project_access_service.require_view(None, user, 1)

    fake_store.members[(1, user.id)] = _member(1, user.id, ProjectAccessLevel.VIEWER)
    assert project_access_service.require_view(None, user, 1).id == 1
    with pytest.raises(ForbiddenException):
        project_access_service.require_view(None, user, 2)
    assert project_access_service.accessible_project_ids(None, user) == [1]


def test_viewer_cannot_edit_but_editor_can(fake_store):
    user = _user(Role.PROJECT_MANAGER)
    fake_store.members[(1, user.id)] = _member(1, user.id, ProjectAccessLevel.VIEWER)
    fake_store.members[(2, user.id)] = _member(2, user.id, ProjectAccessLevel.EDITOR)

    with pytest.raises(ForbiddenException):
        project_access_service.require_edit(None, user, 1)
    assert project_access_service.require_edit(None, user, 2).id == 2


def test_membership_does_not_leak_across_users(fake_store):
    fake_store.members[(1, 99)] = _member(1, 99, ProjectAccessLevel.EDITOR)
    with pytest.raises(ForbiddenException):
        project_access_service.require_view(None, _user(Role.PROJECT_MANAGER, user_id=7), 1)


def test_unknown_project_is_not_found(fake_store):
    with pytest.raises(NotFoundException):
        project_access_service.require_view(None, _user(Role.SUPER_ADMIN), 404)
