# AI Implementation Status (handover)

Single source of truth for the AI Project Assistant work. Update it at the end of every phase.
The repository is the source of truth; this file summarises decisions and where things live.

## 1. Phases

| Phase | Scope | Status |
| ----- | ----- | ------ |
| 0 | Repository analysis (`PROJECT_ANALYSIS.md`) | Done |
| 1A | Settings, pgvector models, migration `a7c4e91b3d52`, project access service | Done (commit `69c5dcb`) |
| 1B | Secure document upload API and project member management | **Done (uncommitted)** |
| 1C | Document processing: text extraction, chunking, status transitions | Not started |
| 1D | Docker/Compose: pgvector database image, persistent document volume | Not started |
| 2 | Embeddings, vector retrieval, grounded Q&A with sources | Not started |
| 3 | LangGraph workflow | Not started |
| 4 | React chat UI, document upload UI, member management UI | Not started |
| 5 | Final tests and documentation | Not started |

Phase 1C/1D boundaries above are the working assumption from the Phase 1A/1B hand-offs; confirm before starting.

## 2. Architecture decisions (Phase 1B)

- **Layering** follows the existing `api/v1 → services → repositories → models` structure; new modules are flat files, not a new package tree.
- **Authorization** is centralised in `project_access_service` (Phase 1A) and reused by every document endpoint. Authorization runs *before* any document lookup or file access. `SUPER_ADMIN`/`CONTRACTOR` access every project as editors; every other role needs a `project_members` row (`VIEWER` read, `EDITOR` read + upload).
- **Membership management** (list/add/update/remove) is limited to `SUPER_ADMIN` and `CONTRACTOR` via the `project_access_manager` dependency. Listing members is also restricted to them (decision, see section 6). Members are addressed by `user_id`, so a membership can never be reached through another project.
- **Documents are resolved only through their project** (`document_repository.get_for_project`), preventing cross-project IDOR (`404`, not `403`, for a foreign document id).
- **Storage** (`document_storage.py`): files live under `DOCUMENT_STORAGE_DIR` with server-generated `<uuid4 hex>.<ext>` names; the sanitised original filename is metadata only. Upload flow: stream into `<root>/.incoming/<uuid>.part` (bounded 64 KiB chunks, size limit and SHA-256 computed while reading, empty files rejected) → validate content → atomic `os.replace` to the final name → insert `ai_documents` row (`PENDING`). Any failure removes the staged/final file, so the database and filesystem stay consistent. Resolution only accepts `^[0-9a-f]{32}\.(pdf|docx)$`, refuses symlinks and confirms the resolved parent is the storage root.
- **Validation** (`document_validation.py`): case-insensitive extension allowlist (`.pdf`, `.docx`; chosen because the plan did not define formats), content checks independent of the client MIME type. PDF: `%PDF-` signature at offset 0, `%%EOF` near the end, readable by `pypdf`, at least one page, not encrypted. DOCX: ZIP signature, entry-count/size/compression-ratio limits, no unsafe entry paths, no encryption, no macros, no DTD/entity declarations in metadata parts, `[Content_Types].xml` declares the standard Word main part, `_rels/.rels` points at `word/document.xml`, and `python-docx` can open it. Nothing is extracted to disk and no text is extracted.
- **Upload size guard** (`app/core/upload_limit.py`): Starlette buffers the whole multipart body before the endpoint runs, so an ASGI middleware limits the body of `POST /api/v1/projects/{id}/documents` to `DOCUMENT_MAX_SIZE_MB` plus 1 MiB of multipart framing (declared `Content-Length` and bytes actually received). The exact limit is enforced by the storage service.
- **Download** uses `FileResponse` with `Content-Disposition: attachment` (ASCII fallback plus RFC 5987 `filename*`), `Cache-Control: private, no-store`, `X-Content-Type-Options: nosniff`, and a controlled `404 DOCUMENT_FILE_MISSING` if the file is gone.
- **Duplicates:** identical content (SHA-256) in the same project returns `409`; the same file may be uploaded to different projects.
- **Errors** reuse the existing `{success, error, error_code}` format. Added `PayloadTooLargeException` (413) and `UnsupportedMediaTypeException` (415) to `app/core/exceptions.py`.

## 3. Important file locations (`roadworks-api/`)

| Concern | Files |
| ------- | ----- |
| Settings | `app/core/config.py` (`AZURE_OPENAI_*`, `DOCUMENT_STORAGE_DIR`, `DOCUMENT_MAX_SIZE_MB`, `ai_configured`) |
| Models | `app/models/ai_document.py`, `app/models/project_member.py`, registered in `app/db/base.py` |
| Migration | `alembic/versions/20261207_1800_a7c4e91b3d52_add_ai_documents_and_project_members.py` |
| Routers | `app/api/v1/documents.py`, `app/api/v1/project_members.py`, mounted in `app/api/router.py` |
| Services | `document_service.py`, `document_storage.py`, `document_validation.py`, `project_member_service.py`, `project_access_service.py` |
| Repositories | `document_repository.py`, `project_member_repository.py` |
| Schemas | `app/schemas/document.py`, `app/schemas/project_member.py` |
| Upload guard | `app/core/upload_limit.py` (registered in `app/main.py` before CORS) |
| Tests | `tests/test_document_validation.py`, `test_document_storage.py`, `test_documents_api.py`, `test_project_members_api.py`, `test_ai_foundation.py`, `test_ai_models_db.py`; helpers `tests/api_support.py`, `tests/document_factory.py` |
| Public docs | `docs/API.md`, `docs/SETUP.md`, `docs/DATABASE_OPERATIONS.md`, `roadworks-api/README.md` |

## 4. Database

- Baseline `d2fa37494fac` → `a7c4e91b3d52` (head). Phase 1B added **no** migration.
- `a7c4e91b3d52` runs `CREATE EXTENSION IF NOT EXISTS vector`; the target PostgreSQL must ship pgvector. The downgrade leaves the extension installed. `init.sql` is unchanged.
- `ai_documents` unique constraints: `stored_filename`, and `(project_id, sha256)`. Project deletion is blocked while documents exist; memberships cascade.
- The production Compose database image is still `postgres:15-alpine` (no pgvector) and no document volume is defined. Both are Phase 1D. `alembic upgrade head` will fail on that image until then.

## 5. Testing environment

- Python venv: `roadworks-api/.venv` (git-ignored); `pip install -r requirements-dev.txt`.
- DB-backed tests need a disposable server, `RWW_TEST_DATABASE_URL` and the safeguards in `docs/DATABASE_OPERATIONS.md` section 10:

```powershell
docker run -d --rm --name rww-test-pgvector -e POSTGRES_PASSWORD=<random> `
  -e POSTGRES_INITDB_ARGS="--locale=C --encoding=UTF8" `
  -p 127.0.0.1:55432:5432 --tmpfs /var/lib/postgresql/data pgvector/pgvector:pg15
$env:RWW_TEST_DATABASE_URL = "postgresql://postgres:<random>@127.0.0.1:55432/postgres"
python -m pytest        # from roadworks-api/
```

- `--locale=C --encoding=UTF8` is mandatory (schema-reference ordering and `init.sql` encoding).
- Document tests write only to pytest temporary directories.
- Database-backed API tests use real JWTs and users stored in the disposable database; only `get_db` is overridden.

## 6. Verified results (2026-12-21, Windows, Python 3.12.10, PostgreSQL 15 + pgvector)

| Check | Result |
| ----- | ------ |
| `pip check` | No broken requirements |
| Full backend suite, database enabled | 228 passed, 1 skipped |
| Full backend suite, no database | 122 passed, 107 skipped |
| Alembic `upgrade head`, `current`, `heads`, `check` on a fresh disposable DB | head `a7c4e91b3d52`, "No new upgrade operations detected" |
| Startup with no `AZURE_OPENAI_*` set | `/health` 200, OpenAPI lists the new routes, unauthenticated upload → 403 |

The single skip is `test_resolve_never_leaves_the_storage_root`, which needs OS symlink privileges (the symlink-refusal logic is covered by a separate non-skipped test).
Mutation check: removing the project scoping in `get_for_project`, or downgrading upload from `require_edit` to `require_view`, makes the cross-project and viewer-upload tests fail.

## 7. Outstanding issues and limitations

- FastAPI 0.104.1 / Starlette 0.27.0 are old and predate several multipart-parsing hardening releases. `python-multipart` is now 0.0.37 and the upload route has its own size guard, but a separately approved FastAPI/Starlette upgrade is recommended.
- `import multipart` in Starlette 0.27 emits a `PendingDeprecationWarning` with python-multipart ≥ 0.0.13 (harmless; resolved by upgrading Starlette).
- Crash between moving a file and committing its row can leave an orphan file; crashes mid-upload can leave `.incoming/*.part` files. There is no sweeper yet.
- No document delete/replace endpoint; documents stay `PENDING` until Phase 1C.
- `DOCUMENT_STORAGE_DIR` defaults to `./storage/documents` relative to the working directory; production must set an absolute path on a persistent volume (Phase 1D).
- The existing project, employee, expense, etc. endpoints still only require authentication (no RBAC); this was not changed.
- Download has no HTTP range support.
- Encrypted PDFs and macro-enabled/legacy Word files are rejected; scanned PDFs are accepted but will need OCR later.

## 8. Decisions made without explicit guidance

1. Supported formats are PDF and DOCX only (documented as the initial set).
2. Listing project members is restricted to `SUPER_ADMIN`/`CONTRACTOR`, consistent with "manage memberships".
3. Duplicate content per project returns `409`.
4. python-multipart pinned to `0.0.37` (latest stable at the time; verified with the pinned FastAPI/Starlette).
5. An ASGI body-size guard was added because Starlette buffers uploads before the endpoint runs.
6. Adding a membership for a user who already has implicit access (`SUPER_ADMIN`/`CONTRACTOR`) is allowed; it only matters if their global role later changes.
7. `storage/` added to `roadworks-api/.gitignore`; `DOCUMENT_*` added to `roadworks-api/.env.example`.

## 9. Next phase scope (recommended: Phase 1C)

Background processing of `PENDING` documents: text extraction with `pypdf`/`python-docx`, chunking, writing `ai_document_chunks` (no embeddings yet), and status transitions `PENDING → PROCESSING → READY/FAILED` with safe `error_message` values. Decide first how work is triggered (FastAPI `BackgroundTasks` vs a worker) and how stuck `PROCESSING` rows are recovered.
