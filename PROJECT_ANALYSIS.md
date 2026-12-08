# Project Analysis (Phase 0)

Scope: read-only inspection of the repository to plan the AI Project Assistant. No application code was changed.

## 1. Current Architecture

Monorepo with four deployable areas:

| Area | Stack | Notes |
| --- | --- | --- |
| `roadworks-api/` | FastAPI 0.104, SQLAlchemy 2.0, Alembic 1.12, PostgreSQL (psycopg2), Pydantic 2.5, python-jose (JWT HS256), passlib/bcrypt | API served under `/api`; docs at `/api/docs` |
| `roadworks-web/` | React 18, TypeScript, Vite 5, MUI 5, TanStack Query 5, Axios, React Hook Form, Zod, React Router 6 | Feature-folder layout under `src/features/` |
| `roadworks-db/` | `init.sql` (extensions `pg_trgm`, `uuid-ossp`), `seed.sql` | Schema itself is owned by Alembic |
| `deployment/`, `roadworks-compose/` | Dockerfiles, `docker-compose.yml` (postgres:15-alpine, api, web), nginx, APISIX config | Migrations are an explicit `alembic upgrade head` step |

Dependency manifests: `roadworks-api/requirements.txt` (pinned) and `roadworks-api/pyproject.toml` (Poetry, Python `^3.11`, same pins). Both must be kept in sync when adding AI packages.

## 2. Backend Modules

- `app/main.py`: FastAPI app; lifespan does **not** create tables; CORS from settings; `/health`.
- `app/api/router.py`: mounts 9 v1 routers: `auth`, `employees`, `attendance`, `projects`, `materials`, `stock`, `vendors`, `expenses`, `reports`.
- Layering: `api/v1` → `services/` → `repositories/` → `models/`; `schemas/` for Pydantic; `core/` (config, security, permissions, exceptions); `dependencies/` (DB session, auth); `utils/` (pagination, response).
- `app/core/config.py`: `Settings` (pydantic-settings) with `DATABASE_URL`, `SECRET_KEY`, JWT settings, CORS origins. No AI settings yet.
- `app/cli/create_admin.py`: admin creation is a CLI, not automatic (consistent with the "never seed admins" rule).

## 3. Database Models and Migrations

- 10 tables: `users`, `employees`, `attendance`, `employee_logs`, `projects`, `materials`, `material_stocks`, `material_transactions`, `vendors`, `expenses`.
- `projects` (`app/models/project.py`) is the anchor: attendance, employee logs, material stock, material transactions and expenses all reference it. Integer PKs, `project_code` unique, `status` enum.
- Alembic: explicit migrations only. Single baseline `d2fa37494fac` (`alembic/versions/20261030_1200_..._initial_baseline_schema.py`). `alembic/env.py` imports `app.db.base`, so any model registered there is picked up by autogenerate.
- `alembic/` has no `__init__.py` (correct; see repo memory).
- No pgvector, no document or conversation tables exist yet.

## 4. Authentication and Authorization

- Login at `/api/v1/auth/login`; also `/logout` and `/me`. Bearer JWT (HS256, 480 min).
- `app/dependencies/auth.py::get_current_user` validates the token, loads the user and rejects inactive users. This is reusable for every AI endpoint.
- Seven roles (`app/core/permissions.py::Role`): `SUPER_ADMIN`, `CONTRACTOR`, `PROJECT_MANAGER`, `SITE_ENGINEER`, `SITE_SUPERVISOR`, `STORE_KEEPER`, `ACCOUNTANT`.
- **Gap:** role enforcement is not applied to endpoints. Every v1 router (e.g. `projects.py`) uses only `Depends(get_current_user)`. `ROLE_PERMISSIONS` / `has_permission` are defined but not used anywhere. There are two duplicate `require_roles` helpers (`dependencies/auth.py` and `core/permissions.py`).
- **Gap:** there is no user-to-project assignment table, so there is no project-level access control to reuse.

## 5. Frontend Structure

- Path aliases `@shared/*`, `@features/*` (see `src/app/router.tsx`).
- Routes: `src/app/router.tsx` (protected routes under `ProtectedRoute` + `AppLayout`), route constants in `src/shared/constants/routes.ts`, endpoint builders in `src/shared/constants/api-endpoints.ts`.
- Navigation: `src/shared/components/layout/Sidebar.tsx` (array of `{label, icon, path}`, lines ~34–42).
- HTTP: `src/shared/api/http-client.ts` (Axios, Bearer header). Token and user are stored in `localStorage` (`http-client.ts:7`, `auth.service.ts`).
- Feature pattern to copy: `features/<name>/{pages,queries,mutations,services}` with TanStack Query hooks, and shared `ErrorState`, `LoadingSpinner`, `EmptyState`, `DataTable` components.
- Scripts: `lint`, `type-check`, `build` (`tsc && vite build`). **No frontend test runner is configured.**

## 6. Existing Tests

- `roadworks-api/tests/`: 5 files, about 58 test functions. `test_create_admin_cli.py` (33), `test_app_smoke.py` (9), `test_migrations.py` (7), `test_disposable_db_safeguards.py` (5), plus `conftest.py`.
- `conftest.py` forces a non-reachable `DATABASE_URL` (port 1) and a test `SECRET_KEY`. DB tests run only when `RWW_TEST_DATABASE_URL` points at a disposable loopback PostgreSQL on a non-5432 port.
- **Baseline not established:** `pytest` is not installed in the active Python 3.12 environment (`No module named pytest`). I did not install it during Phase 0.

## 7. Working Tree State (pre-existing, not touched)

- Modified: `docs/SETUP.md`.
- Untracked: `CURRENT_APPLICATION_AUDIT.md`, `Untitled-1.md`, `docs/DATABASE_OPERATIONS.md`, `docs/PROJECT_DETAILS_FOR_ATTENDANCE_RESEARCH.md`.
- These will be left as-is. Please confirm whether `Untitled-1.md` should be kept.

## 8. Recommended AI Integration Points

| Concern | Integration point |
| --- | --- |
| Settings | Add optional `AZURE_OPENAI_*` and AI feature settings to `app/core/config.py`; app must start with them unset |
| Models | New models (documents, chunks, embeddings, conversations) registered in `app/db/base.py` |
| Migrations | New explicit revision on top of `d2fa37494fac` |
| API | New router `app/api/v1/ai.py` (or `ai/` package) mounted in `app/api/router.py` with prefix `/v1/ai` |
| Services | New `app/services/ai/`, `app/services/rag/`, `app/services/embeddings/`; read project, stock, expense data through existing `project_service`, `stock_repository`, `expense_repository` |
| Auth | Reuse `get_current_user`; add a project-access check helper |
| Errors / responses | Reuse `app/core/exceptions.py` and `app/utils/response.py` |
| Frontend | `features/ai/`, routes in `routes.ts`, endpoints in `api-endpoints.ts`, nav item in `Sidebar.tsx`, route in `router.tsx`; reuse `http-client.ts` |

## 9. Dependencies to Introduce

Backend (only if justified in Phase 1):
- `langchain-core`, `langchain-openai` (Azure OpenAI chat and embeddings), `langgraph`
- `pypdf` (PDF text), `python-docx` (DOCX text)
- `pgvector` (Python adapter) and the `vector` PostgreSQL extension
- Test-only: nothing extra expected; mocks via `unittest.mock`

Frontend: none required up front. Markdown rendering for answers is optional and would need approval.

## 10. Risks and Blockers

1. **Authorization gap (highest):** no endpoint RBAC and no project membership. Without a decision, any logged-in user could retrieve any project's documents through the AI assistant.
2. **pgvector availability:** `docker-compose.yml` uses `postgres:15-alpine`, which lacks pgvector. Either switch the image to a pgvector build or store embeddings in a plain column and search in Python. The disposable test template (`init.sql` + migrations) must also support the extension.
3. **Dependency conflicts:** current LangChain/LangGraph releases may require Pydantic and FastAPI versions newer than the pins (`pydantic==2.5.2`, `fastapi==0.104.1`). Resolving this may touch existing pins and needs approval.
4. **Old upload stack:** `python-multipart==0.0.6` is old; file upload validation must be hardened or the library upgraded.
5. **Background processing:** FastAPI `BackgroundTasks` is in-process and lost on restart or with multiple workers. A durable queue would add infrastructure.
6. **Token storage:** JWT is in `localStorage`, which is exposed to XSS. Chat renders LLM output, so output must be escaped and never use raw HTML.
7. **Secrets:** `SECRET_KEY` has a placeholder default in `config.py`; AI keys must come only from environment variables.
8. **Test environment:** backend tests cannot run until `pytest` and dev dependencies are installed; the frontend has no test runner.
9. **Data quality:** text extraction from scanned PDFs needs OCR, which is out of scope unless approved.

## 11. Proposed Implementation Order

1. Phase 1: AI settings and provider configuration (optional, safe without credentials); models and one explicit migration for documents, chunks and conversations; upload endpoint with validation (type, size, project access); text extraction, chunking and background processing; document list and status endpoints.
2. Phase 2: embedding service behind an interface (Azure OpenAI in production, fake in tests); vector storage; project-scoped retrieval; grounded answers with source references.
3. Phase 3: LangGraph workflow (understand → resolve project → retrieve documents or app data → generate → validate evidence → respond with sources), with nodes injected so they are testable.
4. Phase 4: React `features/ai` chat UI with project selector, upload, history, sources, loading and error states, clear-conversation action.
5. Phase 5: tests (mocked LLM and embeddings), environment examples, setup and architecture docs.

## 12. Decisions Needed Before Phase 1

1. **Document access model:** (a) role-based only, (b) new `project_members` table with an Alembic migration, or (c) role-based with all project data visible to permitted roles.
2. **Vector storage:** pgvector (change Postgres image) or Python-side cosine search over stored vectors.
3. **File storage:** local disk path (configurable) or database `bytea`.
4. **Dependency pins:** approve upgrading FastAPI/Pydantic/python-multipart if needed for LangChain and upload safety.
5. **Background processing:** in-process `BackgroundTasks` for now, or add a worker/queue.
