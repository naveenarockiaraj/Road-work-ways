"""Document upload, listing, status and download API (disposable PostgreSQL, real JWT authentication)."""
import io
import zipfile

import pytest
from fastapi.testclient import TestClient

from app.core.permissions import Role
from app.main import app
from app.models.ai_document import AIDocument, DocumentStatus
from app.models.project_member import ProjectAccessLevel
from app.services import document_service as service_module
from tests.api_support import client, seed, session_factory, small_upload_limit, storage_root  # noqa: F401
from tests.document_factory import make_docx, make_pdf, rewrite_zip

DOCX_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _docs(project_id, document_id=None, suffix=""):
    base = f"/api/v1/projects/{project_id}/documents"
    return base if document_id is None else f"{base}/{document_id}{suffix}"


def _upload(client, project_id, headers, data=None, name="report.pdf", mime="application/pdf"):
    data = make_pdf() if data is None else data
    return client.post(_docs(project_id), files={"file": (name, data, mime)}, headers=headers)


def _stored_files(root):
    return sorted(p for p in root.rglob("*") if p.is_file())


def _assert_no_internal_details(response, storage_root):
    text = response.text
    assert str(storage_root) not in text and "document-storage" not in text
    assert "stored_filename" not in text and "sha256" not in text


# --- unauthenticated (no database needed) -------------------------------------------------

@pytest.mark.parametrize(
    "method, suffix",
    [("get", ""), ("post", ""), ("get", "/1"), ("get", "/1/status"), ("get", "/1/download")],
)
def test_unauthenticated_requests_are_rejected(method, suffix):
    unauthenticated = TestClient(app)
    url = f"/api/v1/projects/1/documents{suffix}"
    kwargs = {"files": {"file": ("a.pdf", b"x", "application/pdf")}} if method == "post" else {}
    assert getattr(unauthenticated, method)(url, **kwargs).status_code == 403
    assert getattr(unauthenticated, method)(
        url, headers={"Authorization": "Bearer garbage"}, **kwargs
    ).status_code == 401


# DB-backed tests below are marked individually so the tests above always run.
db = pytest.mark.disposable_db


@pytest.fixture
def world(seed):
    project = seed.project()
    return {
        "project": project,
        "other_project": seed.project(),
        "admin": seed.user(Role.SUPER_ADMIN),
        "contractor": seed.user(Role.CONTRACTOR),
        "viewer": _member(seed, project, ProjectAccessLevel.VIEWER),
        "editor": _member(seed, project, ProjectAccessLevel.EDITOR),
        "outsider": seed.user(Role.PROJECT_MANAGER),
    }


def _member(seed, project, level):
    user = seed.user(Role.SITE_ENGINEER)
    seed.member(project, user["id"], level)
    return user


# --- upload: authorization --------------------------------------------------------------

@db
@pytest.mark.parametrize("actor", ["admin", "contractor", "editor"])
def test_roles_allowed_to_upload(client, world, actor, storage_root):
    response = _upload(client, world["project"], world[actor]["headers"])
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "PENDING" and body["project_id"] == world["project"]
    assert body["uploaded_by"] == world[actor]["id"] and body["chunk_count"] == 0
    assert body["content_type"] == "application/pdf" and body["original_filename"] == "report.pdf"
    _assert_no_internal_details(response, storage_root)
    assert len(_stored_files(storage_root)) == 1


@db
@pytest.mark.parametrize("actor", ["viewer", "outsider"])
def test_viewer_and_non_member_cannot_upload(client, world, actor, storage_root, seed):
    response = _upload(client, world["project"], world[actor]["headers"])
    assert response.status_code == 403 and response.json()["error_code"] == "FORBIDDEN"
    assert _stored_files(storage_root) == [] and seed.count(AIDocument) == 0


@db
def test_editor_of_one_project_cannot_upload_to_another(client, world, storage_root):
    assert _upload(client, world["other_project"], world["editor"]["headers"]).status_code == 403
    assert _stored_files(storage_root) == []


@db
def test_upload_to_unknown_project_is_404(client, world):
    assert _upload(client, 99999, world["admin"]["headers"]).status_code == 404


# --- upload: validation -----------------------------------------------------------------

@db
def test_valid_pdf_and_docx_are_stored(client, world, seed, storage_root):
    pdf = _upload(client, world["project"], world["admin"]["headers"], make_pdf("A"), "plan.PDF")
    docx = _upload(client, world["project"], world["admin"]["headers"], make_docx("B"), "spec.docx", DOCX_TYPE)
    assert pdf.status_code == 201 and docx.status_code == 201
    assert pdf.json()["original_filename"] == "plan.PDF"
    assert docx.json()["content_type"] == DOCX_TYPE
    assert {p.suffix for p in _stored_files(storage_root)} == {".pdf", ".docx"}
    assert all(d.status == DocumentStatus.PENDING for d in seed.rows(AIDocument))


@db
@pytest.mark.parametrize("name", ["malware.exe", "notes.txt", "old.doc", "noextension", "report.pdf.exe"])
def test_unsupported_extension_is_rejected(client, world, storage_root, name):
    response = _upload(client, world["project"], world["admin"]["headers"], make_pdf(), name)
    assert response.status_code == 415 and response.json()["error_code"] == "UNSUPPORTED_MEDIA_TYPE"
    assert _stored_files(storage_root) == []


@db
def test_client_mime_type_is_not_trusted(client, world):
    headers = world["admin"]["headers"]
    ok = _upload(client, world["project"], headers, make_pdf("m"), "a.pdf", "image/png")
    assert ok.status_code == 201 and ok.json()["content_type"] == "application/pdf"
    bad = _upload(client, world["project"], headers, b"not a pdf at all", "b.pdf", "application/pdf")
    assert bad.status_code == 400


@db
@pytest.mark.parametrize(
    "data, name",
    [
        (make_pdf(), "disguised.docx"),
        (make_docx(), "disguised.pdf"),
        (b"MZ\x90\x00 executable bytes", "a.pdf"),
        (b"plain text", "a.docx"),
    ],
    ids=["pdf-as-docx", "docx-as-pdf", "exe-as-pdf", "text-as-docx"],
)
def test_content_and_extension_mismatch_is_rejected(client, world, storage_root, data, name):
    response = _upload(client, world["project"], world["admin"]["headers"], data, name)
    assert response.status_code == 400 and response.json()["error_code"] == "INVALID_DOCUMENT"
    assert _stored_files(storage_root) == []


@db
@pytest.mark.parametrize(
    "data, name",
    [
        (make_pdf()[:-150], "truncated.pdf"),
        (make_docx()[:200], "truncated.docx"),
        (zipfile.ZipFile(io.BytesIO(make_docx())).read("word/document.xml"), "xmlonly.docx"),
        (rewrite_zip(make_docx(), drop=("word/document.xml",)), "nomain.docx"),
    ],
    ids=["truncated-pdf", "truncated-docx", "bare-xml-as-docx", "docx-without-main-part"],
)
def test_corrupted_documents_are_rejected(client, world, seed, storage_root, data, name):
    response = _upload(client, world["project"], world["admin"]["headers"], data, name)
    assert response.status_code == 400
    assert _stored_files(storage_root) == [] and seed.count(AIDocument) == 0


@db
def test_empty_file_is_rejected(client, world, storage_root):
    response = _upload(client, world["project"], world["admin"]["headers"], b"", "empty.pdf")
    assert response.status_code == 400 and response.json()["error_code"] == "EMPTY_DOCUMENT"
    assert _stored_files(storage_root) == []


@db
def test_missing_file_field_is_a_validation_error(client, world):
    response = client.post(_docs(world["project"]), data={"note": "x"}, headers=world["admin"]["headers"])
    assert response.status_code == 422


@db
def test_file_exactly_at_the_size_limit_is_accepted(client, world, small_upload_limit):
    data = make_pdf(target_size=small_upload_limit)
    assert len(data) == small_upload_limit
    response = _upload(client, world["project"], world["admin"]["headers"], data)
    assert response.status_code == 201 and response.json()["size_bytes"] == small_upload_limit


@db
def test_file_one_byte_over_the_limit_is_rejected(client, world, small_upload_limit, storage_root, seed):
    data = make_pdf(target_size=small_upload_limit + 1)
    response = _upload(client, world["project"], world["admin"]["headers"], data)
    assert response.status_code == 413 and response.json()["error_code"] == "PAYLOAD_TOO_LARGE"
    assert _stored_files(storage_root) == [] and seed.count(AIDocument) == 0


@db
def test_grossly_oversized_body_is_rejected_by_the_upload_guard(client, world, small_upload_limit, storage_root):
    response = _upload(client, world["project"], world["admin"]["headers"], b"%PDF-1.4" + b"0" * (3 * 1024 * 1024))
    assert response.status_code == 413 and response.json()["error_code"] == "PAYLOAD_TOO_LARGE"
    assert _stored_files(storage_root) == []


@db
def test_duplicate_content_in_same_project_is_rejected_but_allowed_in_another(client, world, storage_root):
    headers = world["admin"]["headers"]
    data = make_pdf("dup")
    assert _upload(client, world["project"], headers, data).status_code == 201
    again = _upload(client, world["project"], headers, data, "renamed.pdf")
    assert again.status_code == 409
    assert len(_stored_files(storage_root)) == 1
    assert _upload(client, world["other_project"], headers, data).status_code == 201


# --- upload: filenames -----------------------------------------------------------------

@db
def test_identical_original_filenames_get_distinct_storage_names(client, world, storage_root, seed):
    headers = world["admin"]["headers"]
    first = _upload(client, world["project"], headers, make_pdf("one"), "same.pdf")
    second = _upload(client, world["project"], headers, make_pdf("two"), "same.pdf")
    assert first.status_code == second.status_code == 201
    assert first.json()["id"] != second.json()["id"]
    names = {d.stored_filename for d in seed.rows(AIDocument)}
    assert len(names) == 2 and all(n != "same.pdf" for n in names)


@db
@pytest.mark.parametrize(
    "raw, expected",
    [
        ("../../../etc/passwd.pdf", "passwd.pdf"),
        ("..\\..\\boot\\evil.pdf", "evil.pdf"),
        ("/absolute/path/doc.pdf", "doc.pdf"),
        ("C:\\Windows\\win.pdf", "win.pdf"),
        ("evil%00.pdf", "evil%00.pdf"),
    ],
)
def test_malicious_filenames_never_affect_storage_paths(client, world, storage_root, raw, expected, tmp_path):
    response = _upload(client, world["project"], world["admin"]["headers"], make_pdf(raw), raw)
    assert response.status_code == 201
    assert response.json()["original_filename"] == expected
    stored = _stored_files(storage_root)
    assert len(stored) == 1 and stored[0].parent == storage_root.resolve()
    assert expected not in {p.name for p in stored}
    outside = [p for p in tmp_path.rglob("*") if p.is_file() and storage_root not in p.parents]
    assert outside == []


# --- upload: failure consistency ---------------------------------------------------------

@db
def test_database_failure_leaves_no_orphaned_file(client, world, storage_root, seed, monkeypatch):
    def boom(*_args, **_kwargs):
        raise RuntimeError("database unavailable")

    monkeypatch.setattr(service_module.document_repository, "create", boom)
    response = _upload(client, world["project"], world["admin"]["headers"])
    assert response.status_code == 500 and response.json()["error"] == "Internal server error"
    assert _stored_files(storage_root) == []
    assert seed.count(AIDocument) == 0


@db
def test_database_failure_on_commit_rolls_back_and_cleans_up(client, world, storage_root, seed, monkeypatch):
    from sqlalchemy.orm import Session

    def failing_commit(self):
        raise RuntimeError("commit failed")

    with monkeypatch.context() as patched:
        patched.setattr(Session, "commit", failing_commit)
        response = _upload(client, world["project"], world["admin"]["headers"])
    assert response.status_code == 500
    assert _stored_files(storage_root) == [] and seed.count(AIDocument) == 0


@db
def test_filesystem_failure_creates_no_database_record(client, world, storage_root, seed, monkeypatch):
    def fail(*_args, **_kwargs):
        raise OSError("disk full at C:\\secret\\location")

    monkeypatch.setattr("app.services.document_storage.os.replace", fail)
    response = _upload(client, world["project"], world["admin"]["headers"])
    assert response.status_code == 500 and response.json()["error_code"] == "STORAGE_ERROR"
    assert "secret" not in response.text
    assert _stored_files(storage_root) == [] and seed.count(AIDocument) == 0


@db
def test_filesystem_failure_while_writing_creates_no_record(client, world, storage_root, seed, monkeypatch):
    def fail(*_args, **_kwargs):
        raise PermissionError("read-only file system")

    monkeypatch.setattr("app.services.document_storage.os.open", fail)
    response = _upload(client, world["project"], world["admin"]["headers"])
    assert response.status_code == 500 and response.json()["error_code"] == "STORAGE_ERROR"
    assert seed.count(AIDocument) == 0


# --- retrieval: list / metadata / status -----------------------------------------------

@pytest.fixture
def uploaded(client, world):
    headers = world["admin"]["headers"]
    ids = []
    for index in range(3):
        response = _upload(client, world["project"], headers, make_pdf(f"doc{index}"), f"doc{index}.pdf")
        ids.append(response.json()["id"])
    other = _upload(client, world["other_project"], headers, make_pdf("other"), "other.pdf").json()["id"]
    return {"ids": ids, "other": other}


@db
@pytest.mark.parametrize("actor", ["admin", "contractor", "viewer", "editor"])
def test_authorised_users_can_list_documents(client, world, uploaded, actor, storage_root):
    response = client.get(_docs(world["project"]), headers=world[actor]["headers"])
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3 and body["page"] == 1 and body["size"] == 20 and body["pages"] == 1
    # Deterministic ordering: newest first, id as tie-breaker.
    assert [d["id"] for d in body["items"]] == sorted(uploaded["ids"], reverse=True)
    assert uploaded["other"] not in [d["id"] for d in body["items"]]
    _assert_no_internal_details(response, storage_root)


@db
def test_list_pagination(client, world, uploaded):
    headers = world["admin"]["headers"]
    first = client.get(_docs(world["project"]) + "?size=2", headers=headers).json()
    second = client.get(_docs(world["project"]) + "?size=2&page=2", headers=headers).json()
    assert [len(first["items"]), len(second["items"]), first["pages"]] == [2, 1, 2]
    assert not {d["id"] for d in first["items"]} & {d["id"] for d in second["items"]}
    assert client.get(_docs(world["project"]) + "?size=1000", headers=headers).status_code == 422


@db
def test_non_member_cannot_list_or_read(client, world, uploaded):
    outsider = world["outsider"]["headers"]
    doc = uploaded["ids"][0]
    for url in (_docs(world["project"]), _docs(world["project"], doc), _docs(world["project"], doc, "/status"),
                _docs(world["project"], doc, "/download")):
        assert client.get(url, headers=outsider).status_code == 403


@db
def test_metadata_and_status(client, world, uploaded, storage_root):
    doc = uploaded["ids"][0]
    meta = client.get(_docs(world["project"], doc), headers=world["viewer"]["headers"])
    assert meta.status_code == 200
    assert meta.json()["id"] == doc and meta.json()["status"] == "PENDING"
    _assert_no_internal_details(meta, storage_root)

    status = client.get(_docs(world["project"], doc, "/status"), headers=world["viewer"]["headers"])
    assert status.status_code == 200
    assert set(status.json()) == {"id", "status", "chunk_count", "error_message", "updated_at", "processed_at"}
    assert status.json()["status"] == "PENDING" and status.json()["error_message"] is None


@db
def test_missing_document_is_404(client, world, uploaded):
    for suffix in ("", "/status", "/download"):
        response = client.get(_docs(world["project"], 99999, suffix), headers=world["admin"]["headers"])
        assert response.status_code == 404 and response.json()["error_code"] == "NOT_FOUND"


@db
def test_cross_project_document_ids_do_not_resolve(client, world, uploaded, seed):
    """A document id from project B is invisible through project A, even for an admin or a member of A."""
    foreign = uploaded["other"]
    for actor in ("admin", "viewer", "editor"):
        for suffix in ("", "/status", "/download"):
            response = client.get(_docs(world["project"], foreign, suffix), headers=world[actor]["headers"])
            assert response.status_code == 404, (actor, suffix)

    # A member of the other project cannot reach it through the project they do not belong to either.
    other_viewer = _member(seed, world["other_project"], ProjectAccessLevel.VIEWER)
    assert client.get(_docs(world["project"], uploaded["ids"][0]), headers=other_viewer["headers"]).status_code == 403
    assert client.get(_docs(world["other_project"], foreign), headers=other_viewer["headers"]).status_code == 200


# --- download --------------------------------------------------------------------------

@db
def test_authorised_download_streams_the_original_bytes(client, world, storage_root):
    data = make_pdf("download me")
    doc = _upload(client, world["project"], world["admin"]["headers"], data, "Site report.pdf").json()["id"]
    for actor in ("viewer", "editor", "admin", "contractor"):
        response = client.get(_docs(world["project"], doc, "/download"), headers=world[actor]["headers"])
        assert response.status_code == 200 and response.content == data
        assert response.headers["content-type"] == "application/pdf"
        disposition = response.headers["content-disposition"]
        assert disposition.startswith("attachment;") and 'filename="Site report.pdf"' in disposition
        assert "no-store" in response.headers["cache-control"] and "private" in response.headers["cache-control"]
        assert response.headers["x-content-type-options"] == "nosniff"
        assert str(storage_root) not in str(response.headers)


@db
def test_download_header_encodes_unicode_filenames(client, world):
    doc = _upload(client, world["project"], world["admin"]["headers"], make_pdf("u"), "रिपोर्ट.pdf").json()["id"]
    response = client.get(_docs(world["project"], doc, "/download"), headers=world["admin"]["headers"])
    disposition = response.headers["content-disposition"]
    assert "filename*=UTF-8''%E0%A4%B0" in disposition and "\r" not in disposition and "\n" not in disposition


def test_content_disposition_resists_header_injection():
    from app.api.v1.documents import _content_disposition

    header = _content_disposition('a"; filename="evil.exe\r\nSet-Cookie: x=1.pdf')
    assert "\r" not in header and "\n" not in header
    assert header.count('"') == 2  # only the delimiters of the ASCII fallback


@db
def test_unauthorised_download_never_touches_the_file(client, world, storage_root, monkeypatch):
    doc = _upload(client, world["project"], world["admin"]["headers"]).json()["id"]

    def forbidden(*_args, **_kwargs):
        raise AssertionError("storage must not be accessed before authorisation")

    monkeypatch.setattr("app.services.document_storage.DocumentStorage.existing_file", forbidden)
    response = client.get(_docs(world["project"], doc, "/download"), headers=world["outsider"]["headers"])
    assert response.status_code == 403


@db
def test_missing_stored_file_returns_controlled_error(client, world, storage_root, seed):
    doc = _upload(client, world["project"], world["admin"]["headers"]).json()["id"]
    for path in _stored_files(storage_root):
        path.unlink()
    response = client.get(_docs(world["project"], doc, "/download"), headers=world["admin"]["headers"])
    assert response.status_code == 404 and response.json()["error_code"] == "DOCUMENT_FILE_MISSING"
    _assert_no_internal_details(response, storage_root)
    # Metadata remains available.
    assert client.get(_docs(world["project"], doc), headers=world["admin"]["headers"]).status_code == 200


@db
def test_tampered_stored_filename_cannot_escape_the_storage_root(client, world, seed, session_factory, tmp_path, storage_root):
    outside = tmp_path / "outside-secret.pdf"
    outside.write_bytes(b"top secret")
    doc = _upload(client, world["project"], world["admin"]["headers"]).json()["id"]
    with session_factory() as session:
        record = session.get(AIDocument, doc)
        record.stored_filename = "../../outside-secret.pdf"
        session.commit()
    response = client.get(_docs(world["project"], doc, "/download"), headers=world["admin"]["headers"])
    assert response.status_code == 404 and b"top secret" not in response.content
