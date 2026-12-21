"""Secure storage service and upload size guard (no database or network access)."""
import asyncio
import io
import json
import os
from pathlib import Path

import pytest

from app.core.config import settings
from app.core.exceptions import PayloadTooLargeException
from app.core.upload_limit import MULTIPART_OVERHEAD_BYTES, UploadSizeLimitMiddleware
from app.services.document_storage import (
    STAGING_DIR_NAME,
    DocumentStorage,
    DocumentStorageError,
    StoredFileMissingError,
)
from app.services.document_validation import InvalidDocumentError


@pytest.fixture
def storage(tmp_path):
    return DocumentStorage(str(tmp_path / "root"), chunk_size=4)


def _files(root: Path):
    return sorted(p.name for p in root.rglob("*") if p.is_file())


def test_stage_streams_hashes_and_counts_bytes(storage):
    staged = storage.stage(io.BytesIO(b"hello world"), max_bytes=100)
    assert staged.size_bytes == 11
    assert staged.sha256 == "b94d27b9934d3e08a52e52d7da7dabfac484efe37a5380ee9088f7ace2efcde9"
    assert staged.path.read_bytes() == b"hello world"
    assert staged.path.parent == storage.root / STAGING_DIR_NAME


def test_stage_accepts_file_exactly_at_the_limit(storage):
    assert storage.stage(io.BytesIO(b"x" * 10), max_bytes=10).size_bytes == 10


def test_stage_rejects_oversized_file_and_removes_partial_data(storage):
    with pytest.raises(PayloadTooLargeException):
        storage.stage(io.BytesIO(b"x" * 11), max_bytes=10)
    assert _files(storage.root) == []


def test_stage_rejects_empty_file(storage):
    with pytest.raises(InvalidDocumentError) as exc:
        storage.stage(io.BytesIO(b""), max_bytes=10)
    assert exc.value.error_code == "EMPTY_DOCUMENT"
    assert _files(storage.root) == []


def test_stage_reads_in_bounded_chunks(storage):
    class Spy(io.BytesIO):
        sizes = []

        def read(self, size=-1):
            Spy.sizes.append(size)
            return super().read(size)

    storage.stage(Spy(b"y" * 20), max_bytes=100)
    assert Spy.sizes and all(size == 4 for size in Spy.sizes)


def test_oversized_stream_is_not_read_to_the_end(storage):
    class Endless(io.RawIOBase):
        reads = 0

        def read(self, size=-1):
            Endless.reads += 1
            return b"z" * size

    with pytest.raises(PayloadTooLargeException):
        storage.stage(Endless(), max_bytes=40)
    assert Endless.reads <= 11


def test_commit_uses_random_server_side_name_inside_root(storage):
    staged = storage.stage(io.BytesIO(b"data"), max_bytes=10)
    name = storage.commit(staged, ".pdf")
    assert len(name) == 36 and name.endswith(".pdf") and name[:-4].isalnum()
    assert storage.existing_file(name).read_bytes() == b"data"
    assert storage.existing_file(name).parent == storage.root
    assert not staged.path.exists()
    assert storage.commit(storage.stage(io.BytesIO(b"data"), 10), ".pdf") != name


def test_discard_and_delete_remove_files(storage):
    staged = storage.stage(io.BytesIO(b"data"), max_bytes=10)
    storage.discard(staged)
    assert _files(storage.root) == []
    name = storage.commit(storage.stage(io.BytesIO(b"data"), 10), ".docx")
    storage.delete(name)
    assert _files(storage.root) == []
    storage.delete(name)  # idempotent


@pytest.mark.parametrize(
    "name",
    ["../secret.pdf", "..\\secret.pdf", "/etc/passwd", "a" * 32 + ".exe", "short.pdf", "", "a" * 32 + ".pdf/../x.pdf",
     "A" * 32 + ".pdf"],
)
def test_resolve_rejects_traversal_and_unexpected_names(storage, name):
    with pytest.raises(StoredFileMissingError):
        storage.resolve(name)


def test_resolve_never_leaves_the_storage_root(tmp_path):
    outside = tmp_path / "outside.pdf"
    outside.write_bytes(b"secret")
    storage = DocumentStorage(str(tmp_path / "root"))
    storage.stage(io.BytesIO(b"x"), 10)  # creates the root
    link = storage.root / ("a" * 32 + ".pdf")
    try:
        os.symlink(outside, link)
    except (OSError, NotImplementedError):
        pytest.skip("symlinks are not available on this system")
    with pytest.raises(StoredFileMissingError):
        storage.resolve(link.name)
    with pytest.raises(StoredFileMissingError):
        storage.existing_file(link.name)


def test_symlinked_stored_file_is_refused(storage, monkeypatch):
    storage.stage(io.BytesIO(b"x"), 10)  # creates the root
    name = "b" * 32 + ".pdf"
    (storage.root / name).write_bytes(b"data")
    real_is_symlink = Path.is_symlink
    monkeypatch.setattr(Path, "is_symlink", lambda self: self.name == name or real_is_symlink(self))
    with pytest.raises(StoredFileMissingError):
        storage.existing_file(name)


def test_missing_stored_file_raises_controlled_error(storage):
    storage.stage(io.BytesIO(b"x"), 10)
    with pytest.raises(StoredFileMissingError) as exc:
        storage.existing_file("a" * 32 + ".pdf")
    assert exc.value.status_code == 404 and exc.value.error_code == "DOCUMENT_FILE_MISSING"


def test_filesystem_failure_while_staging_is_wrapped_and_cleaned(storage, monkeypatch):
    class Boom(io.BytesIO):
        def read(self, size=-1):
            raise OSError("disk exploded at /secret/path")

    with pytest.raises(DocumentStorageError) as exc:
        storage.stage(Boom(b"x"), 10)
    assert "secret" not in exc.value.detail
    assert _files(storage.root) == []


def test_filesystem_failure_on_commit_is_wrapped(storage, monkeypatch):
    staged = storage.stage(io.BytesIO(b"x"), 10)

    def fail(*_args, **_kwargs):
        raise OSError("no space left")

    monkeypatch.setattr("app.services.document_storage.os.replace", fail)
    with pytest.raises(DocumentStorageError):
        storage.commit(staged, ".pdf")


def test_unwritable_storage_root_is_wrapped(tmp_path):
    blocker = tmp_path / "file-not-dir"
    blocker.write_text("x")
    with pytest.raises(DocumentStorageError):
        DocumentStorage(str(blocker / "sub")).stage(io.BytesIO(b"x"), 10)


def test_default_storage_dir_is_not_inside_a_web_served_directory():
    repo_root = Path(__file__).resolve().parents[2]
    root = (Path(__file__).resolve().parents[1] / settings.model_fields["DOCUMENT_STORAGE_DIR"].default).resolve()
    for web_dir in ("roadworks-web", "deployment"):
        assert (repo_root / web_dir).resolve() not in root.parents


# --- upload size guard ------------------------------------------------------------------

def _run_middleware(messages, headers=(), path="/api/v1/projects/1/documents", method="POST", limit_mb=1):
    sent, app_saw = [], {"received": 0, "called": False}

    async def app(scope, receive, send):
        app_saw["called"] = True
        while True:
            message = await receive()
            if message["type"] != "http.request":
                break
            app_saw["received"] += len(message["body"])
            if not message.get("more_body"):
                break
        await send({"type": "http.response.start", "status": 201, "headers": []})
        await send({"type": "http.response.body", "body": b"ok"})

    async def run():
        queue = list(messages)

        async def receive():
            return queue.pop(0) if queue else {"type": "http.disconnect"}

        async def send(message):
            sent.append(message)

        scope = {"type": "http", "method": method, "path": path, "headers": list(headers)}
        original = settings.DOCUMENT_MAX_SIZE_MB
        settings.DOCUMENT_MAX_SIZE_MB = limit_mb
        try:
            await UploadSizeLimitMiddleware(app)(scope, receive, send)
        finally:
            settings.DOCUMENT_MAX_SIZE_MB = original

    asyncio.run(run())
    return sent, app_saw


def _status(sent):
    return next(m["status"] for m in sent if m["type"] == "http.response.start")


def test_guard_rejects_declared_oversize_without_reading_body():
    too_big = 1024 * 1024 + MULTIPART_OVERHEAD_BYTES + 1
    sent, saw = _run_middleware([], headers=[(b"content-length", str(too_big).encode())])
    assert _status(sent) == 413 and not saw["called"]
    body = json.loads(next(m["body"] for m in sent if m["type"] == "http.response.body"))
    assert body["error_code"] == "PAYLOAD_TOO_LARGE" and body["success"] is False


def test_guard_rejects_undeclared_oversize_while_streaming():
    chunk = b"x" * (512 * 1024)
    messages = [{"type": "http.request", "body": chunk, "more_body": True} for _ in range(5)]
    sent, saw = _run_middleware(messages)
    assert [m["status"] for m in sent if m["type"] == "http.response.start"] == [413]
    assert saw["received"] < 5 * len(chunk)


def test_guard_allows_bodies_within_limit_and_other_routes():
    sent, saw = _run_middleware([{"type": "http.request", "body": b"x" * 1000, "more_body": False}])
    assert _status(sent) == 201 and saw["received"] == 1000

    huge = [(b"content-length", str(50 * 1024 * 1024).encode())]
    sent, saw = _run_middleware([{"type": "http.request", "body": b"", "more_body": False}], huge, path="/api/v1/projects")
    assert _status(sent) == 201 and saw["called"]
    sent, _ = _run_middleware([{"type": "http.request", "body": b"", "more_body": False}], huge, method="GET")
    assert _status(sent) == 201
