"""Project member management API (disposable PostgreSQL, real JWT authentication)."""
import pytest

from app.core.permissions import Role
from app.models.project_member import ProjectAccessLevel, ProjectMember
from tests.api_support import client, seed, session_factory, storage_root  # noqa: F401

pytestmark = pytest.mark.disposable_db


def _url(project_id, user_id=None):
    base = f"/api/v1/projects/{project_id}/members"
    return base if user_id is None else f"{base}/{user_id}"


@pytest.fixture
def world(seed):
    return {
        "admin": seed.user(Role.SUPER_ADMIN),
        "contractor": seed.user(Role.CONTRACTOR),
        "manager": seed.user(Role.PROJECT_MANAGER),
        "engineer": seed.user(Role.SITE_ENGINEER),
        "project": seed.project(),
        "other_project": seed.project(),
    }


# --- authentication / authorization ------------------------------------------------------

@pytest.mark.parametrize("method", ["get", "post"])
def test_unauthenticated_requests_are_rejected(client, world, method):
    kwargs = {"json": {"user_id": 1}} if method == "post" else {}
    assert getattr(client, method)(_url(world["project"]), **kwargs).status_code == 403
    bad = {"Authorization": "Bearer not-a-token"}
    assert getattr(client, method)(_url(world["project"]), headers=bad, **kwargs).status_code == 401


@pytest.mark.parametrize("level", [None, ProjectAccessLevel.VIEWER, ProjectAccessLevel.EDITOR])
def test_only_admin_and_contractor_can_manage_members(client, seed, world, level):
    """Neither plain roles nor project editors may grant, change or revoke access."""
    actor = world["manager"]
    if level:
        seed.member(world["project"], actor["id"], level)
    target = seed.user(Role.SITE_SUPERVISOR)
    seed.member(world["project"], target["id"], ProjectAccessLevel.VIEWER)

    assert client.get(_url(world["project"]), headers=actor["headers"]).status_code == 403
    assert client.post(
        _url(world["project"]), json={"user_id": world["engineer"]["id"]}, headers=actor["headers"]
    ).status_code == 403
    assert client.put(
        _url(world["project"], target["id"]), json={"access_level": "EDITOR"}, headers=actor["headers"]
    ).status_code == 403
    assert client.delete(_url(world["project"], target["id"]), headers=actor["headers"]).status_code == 403


def test_editor_cannot_escalate_own_permissions(client, seed, world):
    viewer = world["engineer"]
    seed.member(world["project"], viewer["id"], ProjectAccessLevel.VIEWER)
    response = client.put(
        _url(world["project"], viewer["id"]), json={"access_level": "EDITOR"}, headers=viewer["headers"]
    )
    assert response.status_code == 403
    assert seed.rows(ProjectMember)[0].access_level == ProjectAccessLevel.VIEWER


def test_editor_cannot_add_themselves_to_another_project(client, seed, world):
    editor = world["manager"]
    seed.member(world["project"], editor["id"], ProjectAccessLevel.EDITOR)
    response = client.post(
        _url(world["other_project"]), json={"user_id": editor["id"], "access_level": "EDITOR"},
        headers=editor["headers"],
    )
    assert response.status_code == 403
    assert seed.count(ProjectMember) == 1


# --- create -----------------------------------------------------------------------------

@pytest.mark.parametrize("actor", ["admin", "contractor"])
def test_manager_roles_can_add_a_member(client, seed, world, actor):
    response = client.post(
        _url(world["project"]),
        json={"user_id": world["engineer"]["id"], "access_level": "EDITOR"},
        headers=world[actor]["headers"],
    )
    assert response.status_code == 201
    body = response.json()
    assert body["user_id"] == world["engineer"]["id"]
    assert body["project_id"] == world["project"]
    assert body["access_level"] == "EDITOR"
    # Only minimal user information is exposed.
    assert set(body) == {"id", "project_id", "user_id", "username", "full_name", "access_level", "created_at"}


def test_access_level_defaults_to_viewer(client, world):
    response = client.post(
        _url(world["project"]), json={"user_id": world["engineer"]["id"]}, headers=world["admin"]["headers"]
    )
    assert response.status_code == 201 and response.json()["access_level"] == "VIEWER"


def test_duplicate_membership_is_rejected(client, seed, world):
    payload = {"user_id": world["engineer"]["id"], "access_level": "VIEWER"}
    assert client.post(_url(world["project"]), json=payload, headers=world["admin"]["headers"]).status_code == 201
    response = client.post(_url(world["project"]), json=payload, headers=world["admin"]["headers"])
    assert response.status_code == 409
    assert response.json()["error_code"] == "CONFLICT"
    assert seed.count(ProjectMember) == 1


def test_concurrent_duplicate_is_resolved_by_the_database_constraint(client, seed, world, monkeypatch):
    """Both racers pass the pre-check; the unique constraint turns the loser into a 409."""
    from app.services import project_member_service as service_module

    seed.member(world["project"], world["engineer"]["id"], ProjectAccessLevel.VIEWER)
    monkeypatch.setattr(service_module.project_member_repository, "get", lambda *a, **k: None)
    response = client.post(
        _url(world["project"]), json={"user_id": world["engineer"]["id"]}, headers=world["admin"]["headers"]
    )
    assert response.status_code == 409
    assert seed.count(ProjectMember) == 1


def test_same_user_can_join_different_projects(client, seed, world):
    for project in (world["project"], world["other_project"]):
        response = client.post(
            _url(project), json={"user_id": world["engineer"]["id"]}, headers=world["admin"]["headers"]
        )
        assert response.status_code == 201


def test_unknown_user_is_rejected(client, world):
    response = client.post(_url(world["project"]), json={"user_id": 99999}, headers=world["admin"]["headers"])
    assert response.status_code == 404 and "User" in response.json()["error"]


def test_unknown_project_is_rejected(client, world):
    response = client.post(
        _url(99999), json={"user_id": world["engineer"]["id"]}, headers=world["admin"]["headers"]
    )
    assert response.status_code == 404 and "Project" in response.json()["error"]


@pytest.mark.parametrize(
    "payload",
    [
        {"user_id": 1, "access_level": "OWNER"},
        {"user_id": 1, "access_level": "viewer"},
        {"user_id": 1, "access_level": ""},
        {"access_level": "VIEWER"},
        {"user_id": "abc"},
        {"user_id": 0},
    ],
)
def test_invalid_payload_is_rejected(client, seed, world, payload):
    response = client.post(_url(world["project"]), json=payload, headers=world["admin"]["headers"])
    assert response.status_code == 422
    assert seed.count(ProjectMember) == 0


# --- list / update / remove -------------------------------------------------------------

def test_list_members_is_scoped_to_the_project_and_paginated(client, seed, world):
    seed.member(world["project"], world["engineer"]["id"], ProjectAccessLevel.VIEWER)
    seed.member(world["project"], world["manager"]["id"], ProjectAccessLevel.EDITOR)
    seed.member(world["other_project"], world["engineer"]["id"], ProjectAccessLevel.EDITOR)

    body = client.get(_url(world["project"]), headers=world["contractor"]["headers"]).json()
    assert body["total"] == 2 and body["page"] == 1 and body["pages"] == 1
    assert [m["user_id"] for m in body["items"]] == [world["engineer"]["id"], world["manager"]["id"]]
    assert all(m["project_id"] == world["project"] for m in body["items"])
    assert all("email" not in m and "password_hash" not in m for m in body["items"])

    page2 = client.get(_url(world["project"]) + "?page=2&size=1", headers=world["admin"]["headers"]).json()
    assert page2["total"] == 2 and len(page2["items"]) == 1 and page2["pages"] == 2


def test_list_for_unknown_project_is_404(client, world):
    assert client.get(_url(99999), headers=world["admin"]["headers"]).status_code == 404


def test_role_update_changes_effective_permissions(client, seed, world):
    member = world["engineer"]
    seed.member(world["project"], member["id"], ProjectAccessLevel.VIEWER)
    docs = f"/api/v1/projects/{world['project']}/documents"

    assert client.get(docs, headers=member["headers"]).status_code == 200
    upload = {"file": ("a.pdf", b"%PDF-1.4", "application/pdf")}
    assert client.post(docs, files=upload, headers=member["headers"]).status_code == 403

    response = client.put(
        _url(world["project"], member["id"]), json={"access_level": "EDITOR"}, headers=world["admin"]["headers"]
    )
    assert response.status_code == 200 and response.json()["access_level"] == "EDITOR"
    # Editor access now passes authorization (the bogus PDF is then rejected on content, not on permission).
    assert client.post(docs, files=upload, headers=member["headers"]).status_code == 400


def test_update_rejects_invalid_role_and_missing_membership(client, seed, world):
    seed.member(world["project"], world["engineer"]["id"], ProjectAccessLevel.VIEWER)
    admin = world["admin"]["headers"]
    assert client.put(
        _url(world["project"], world["engineer"]["id"]), json={"access_level": "ADMIN"}, headers=admin
    ).status_code == 422
    missing = client.put(
        _url(world["project"], world["manager"]["id"]), json={"access_level": "EDITOR"}, headers=admin
    )
    assert missing.status_code == 404 and missing.json()["error_code"] == "NOT_FOUND"
    assert client.put(_url(99999, 1), json={"access_level": "EDITOR"}, headers=admin).status_code == 404


def test_removal_revokes_access(client, seed, world):
    member = world["engineer"]
    seed.member(world["project"], member["id"], ProjectAccessLevel.EDITOR)
    docs = f"/api/v1/projects/{world['project']}/documents"
    assert client.get(docs, headers=member["headers"]).status_code == 200

    assert client.delete(_url(world["project"], member["id"]), headers=world["contractor"]["headers"]).status_code == 204
    assert client.get(docs, headers=member["headers"]).status_code == 403
    assert seed.count(ProjectMember) == 0


def test_remove_missing_membership_is_404(client, world):
    admin = world["admin"]["headers"]
    assert client.delete(_url(world["project"], world["engineer"]["id"]), headers=admin).status_code == 404
    assert client.delete(_url(99999, 1), headers=admin).status_code == 404


def test_removal_only_affects_the_given_project(client, seed, world):
    member = world["engineer"]["id"]
    seed.member(world["project"], member, ProjectAccessLevel.VIEWER)
    seed.member(world["other_project"], member, ProjectAccessLevel.VIEWER)
    client.delete(_url(world["project"], member), headers=world["admin"]["headers"])
    assert [m.project_id for m in seed.rows(ProjectMember)] == [world["other_project"]]
