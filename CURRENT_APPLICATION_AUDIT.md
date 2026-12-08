I'll take a look at the attached files.

Read 
Completed with input: {
  "path": "c:\\Users\\hp\\AppData\\Roaming\\Code\\agentSessionData\\537ffff4-7053-4e19-9214-6d25c53eb2f1\\attachments\\d90d4d3c-4264-44a0-a6d1-00670afa755a\\Untitled-1.txt"
}

Read , lines 1 to 30
Completed with input: {
  "path": "c:\\Users\\hp\\AppData\\Roaming\\Code\\agentSessionData\\537ffff4-7053-4e19-9214-6d25c53eb2f1\\attachments\\03b38846-d8bb-4fb6-9d0f-453728d3f242\\file_Untitled-1.txt",
  "view_range": [
    1,
    30
  ]
}

Read , lines 30 to 251
Completed with input: {
  "path": "c:\\Users\\hp\\AppData\\Roaming\\Code\\agentSessionData\\537ffff4-7053-4e19-9214-6d25c53eb2f1\\attachments\\03b38846-d8bb-4fb6-9d0f-453728d3f242\\file_Untitled-1.txt",
  "view_range": [
    30,
    251
  ]
}

Read , lines 1 to 30
Completed with input: {
  "path": "c:\\Users\\hp\\AppData\\Roaming\\Code\\agentSessionData\\537ffff4-7053-4e19-9214-6d25c53eb2f1\\attachments\\d90d4d3c-4264-44a0-a6d1-00670afa755a\\Untitled-1.txt",
  "view_range": [
    1,
    30
  ]
}

Read , lines 180 to 251
Completed with input: {
  "path": "c:\\Users\\hp\\AppData\\Roaming\\Code\\agentSessionData\\537ffff4-7053-4e19-9214-6d25c53eb2f1\\attachments\\03b38846-d8bb-4fb6-9d0f-453728d3f242\\file_Untitled-1.txt",
  "view_range": [
    180,
    251
  ]
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways"
}

Read , lines 170 to 182
Completed with input: {
  "path": "c:\\Users\\hp\\AppData\\Roaming\\Code\\agentSessionData\\537ffff4-7053-4e19-9214-6d25c53eb2f1\\attachments\\03b38846-d8bb-4fb6-9d0f-453728d3f242\\file_Untitled-1.txt",
  "view_range": [
    170,
    182
  ]
}

Find files matching `**/*`

Find files matching `**/*`

Find files matching `**/*`

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\README.md"
}

README says the backend is Node/Express, but the code is Python (FastAPI-style). That's the first discrepancy. Next I'll list the frontend source files.

Find files matching `**/*`

Find files matching `*.{json,ts,js,cjs,yaml}`

I'll start with the backend core: entry point, config, security, models, and dependency files.

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\main.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\core\\config.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\core\\security.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\core\\permissions.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\core\\exceptions.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\requirements.txt"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\pyproject.toml"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\api\\router.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\dependencies\\auth.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\dependencies\\database.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\db\\session.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\db\\init_db.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\db\\base.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\db\\base_class.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\api\\v1\\auth.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\services\\auth_service.py"
}

Auth is basic JWT login only; there are no user-management routes. Next I'll read every API router.

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\api\\v1\\attendance.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\api\\v1\\employees.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\api\\v1\\reports.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\api\\v1\\projects.py"
}

Search for `require_roles|admin_only|manager_and_above|has_permission|init_db\(`

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\api\\v1\\stock.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\api\\v1\\materials.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\api\\v1\\vendors.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\api\\v1\\expenses.py"
}

Key backend finding: **no endpoint enforces roles**. `require_roles` and the permission map are defined but never used, and `init_db()` is never called. Next I'll check the models and schemas.

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\models\\attendance.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\models\\employee.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\models\\user.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\models\\employee_log.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\models\\project.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\schemas\\attendance.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\schemas\\employee.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\schemas\\auth.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\models\\material_stock.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\models\\material_transaction.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\models\\material.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\models\\expense.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\models\\vendor.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\services\\stock_service.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\services\\employee_service.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\repositories\\employee_repository.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\repositories\\stock_repository.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\schemas\\stock.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\repositories\\user_repository.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\utils\\pagination.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\schemas\\user.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\repositories\\expense_repository.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\utils\\response.py"
}

Stock updates and transaction inserts are committed separately, so they aren't atomic. I'll read the remaining services, schemas, and the DB SQL next.

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\services\\project_service.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\services\\material_service.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\services\\vendor_service.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\services\\expense_service.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-db\\init.sql"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-db\\seed.sql"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\alembic\\env.py"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\Dockerfile"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\.env.example"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\README.md"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\.gitignore"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-compose\\docker-compose.yml"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\deployment\\docker-compose.yml"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-compose\\.env.example"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-compose\\apisix_conf\\apisix.yaml"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-compose\\apisix_conf\\config.yaml"
}

Find files matching `{Dockerfile,.dockerignore,.gitignore,README.md,nginx.conf}`

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\package.json"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\vite.config.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\.env.example"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\deployment\\Dockerfile.web"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\deployment\\nginx.conf"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\deployment\\Dockerfile.api"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\Dockerfile"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\nginx.conf"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\shared\\api\\http-client.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\shared\\constants\\api-endpoints.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\shared\\api\\api-error.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\shared\\api\\endpoint-builder.ts"
}

Search for `Bearer`

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\attendance\\pages\\AttendancePage.tsx"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\attendance\\services\\attendance.service.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\attendance\\queries\\use-attendance-query.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\attendance\\mutations\\use-attendance-mutations.ts"
}

Attendance has frontend/backend contract mismatches: the response shape and the date filter don't line up. I'll check the shared table and other pages to see how they consume paginated responses.

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\shared\\components\\tables\\DataTable.tsx"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\employees\\services\\employee.service.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\employees\\pages\\EmployeesPage.tsx"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\shared\\types\\pagination.types.ts"
}

Read , lines 1 to 140
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\employees\\pages\\EmployeesPage.tsx",
  "view_range": [
    1,
    140
  ]
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\app\\router.tsx"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\shared\\components\\common\\ProtectedRoute.tsx"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\auth\\hooks\\use-auth.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\shared\\constants\\roles.ts"
}

Read , lines 140 to 330
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\employees\\pages\\EmployeesPage.tsx",
  "view_range": [
    140,
    330
  ]
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\auth\\services\\auth.service.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\auth\\components\\LoginForm.tsx"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\auth\\schemas\\auth.schema.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\auth\\types\\auth.types.ts"
}

Next I'll check the remaining feature services against the backend contracts.

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\dashboard\\services\\dashboard.service.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\materials\\services\\stock.service.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\expenses\\services\\expense.service.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\projects\\services\\project.service.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\vendors\\services\\vendor.service.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\materials\\services\\material.service.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\dashboard\\pages\\DashboardPage.tsx"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\reports\\pages\\ReportsPage.tsx"
}

Search for `VILLAGE_ROAD|RURAL_ROAD|project_id: 0|Project ID|Material ID|Employee ID|stoc...`

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\app\\schemas\\project.py"
}

Read , lines 1 to 120
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\reports\\pages\\ReportsPage.tsx",
  "view_range": [
    1,
    120
  ]
}

Read , lines 30 to 70
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\projects\\pages\\ProjectsPage.tsx",
  "view_range": [
    30,
    70
  ]
}

Read , lines 30 to 160
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\features\\materials\\pages\\MaterialStockPage.tsx",
  "view_range": [
    30,
    160
  ]
}

Find files matching `{.github/**,**/tests/**,**/*.test.*,**/test_*.py}`

Search for `^#{1,3} |Express|Node|npm run|schema\.sql|users|GPS|geo|check-in|bulk`

Read , lines 1 to 15
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\alembic.ini",
  "view_range": [
    1,
    15
  ]
}

Read , lines 96 to 120
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\docs\\API.md",
  "view_range": [
    96,
    120
  ]
}

Search for `role|ROLES|ReactQueryDevtools|DatePicker|date-fns|zod|useForm`

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\shared\\utils\\format.ts"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-api\\.dockerignore"
}

Read 
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\app\\providers.tsx"
}

Read , lines 1 to 60
Completed with input: {
  "path": "C:\\Users\\hp\\aro\\Road-work-ways\\roadworks-web\\src\\shared\\components\\layout\\Sidebar.tsx",
  "view_range": [
    1,
    60
  ]
}

I've finished the read-only audit. In this mode I can't create files, so **`docs/CURRENT_APPLICATION_AUDIT.md` was not created**. The `docs/` folder exists, so you can save the report below there, or switch to an agent with write access and ask it to save it.

---

# Road Work Ways — Current Application Audit

## 1. Executive summary

- **Purpose:** A management system for Indian road-construction contractors covering projects, employees, attendance, materials and stock, vendors, expenses, and reports.
- **Actually present:**
  - A FastAPI + SQLAlchemy backend with JWT login and CRUD routes for employees, projects, materials, vendors and expenses.
  - Stock transactions, read-only reports, and a basic create/list/update for attendance.
  - A React 18 + Vite + MUI + TanStack Query frontend.
- **Confirmed stack:**
  - Frontend: React/TypeScript, Vite 5, MUI 5, React Router 6, TanStack Query 5, Axios.
  - Backend: Python 3.11, FastAPI 0.104.1, SQLAlchemy 2.0.23, Pydantic 2.5.2, python-jose, passlib/bcrypt.
  - Database: PostgreSQL 15 (Docker image).
  - Deployment: Docker Compose, nginx, and an APISIX 3.9 gateway.
  - **The root README's "Node.js/Express" backend is wrong.**
- **Top risks:**
  1. **No authorization anywhere.** Every authenticated user can create, edit or delete everything.
  2. **The attendance page likely crashes** because of a response-shape mismatch.
  3. **No duplicate-attendance protection.**
  4. **No migrations exist.** Tables come from `create_all`.
  5. **The Reports page and dashboard KPIs don't match the API.**
  6. **Insecure default secrets** are hard-coded.
- **Could not verify:** runtime behaviour, database state, whether the seeded bcrypt hash matches `Admin@123`, Docker startup success, and APISIX behaviour. No commands were executed.

## 2. Repository structure

```
Road-work-ways/
├── roadworks-api/        FastAPI backend
│   ├── app/api/v1/       Routers: auth, employees, attendance, projects, materials, stock, vendors, expenses, reports
│   ├── app/core/         config, security (JWT/bcrypt), permissions (unused), exceptions
│   ├── app/db/           engine/session, Base, model registry, init_db (never called)
│   ├── app/dependencies/ get_db, get_current_user, require_roles (unused)
│   ├── app/models/       10 SQLAlchemy models
│   ├── app/schemas/      Pydantic DTOs
│   ├── app/services/, app/repositories/  Business/data layers (no attendance/employee_log/user services)
│   ├── alembic/          Configured, but versions/ is EMPTY
│   └── Dockerfile, requirements.txt, pyproject.toml, .env.example (Node-style, stale)
├── roadworks-web/        React SPA
│   ├── src/app/          Providers, router, theme, query client
│   ├── src/features/     auth, dashboard, employees, attendance, projects, materials, vendors, expenses, reports
│   └── src/shared/       http-client, endpoints, DataTable, layout, roles, utils
├── roadworks-db/         init.sql (extensions only), seed.sql (demo data)
├── roadworks-compose/    Primary compose: postgres + api + web + APISIX
├── deployment/           Alternative compose, Dockerfile.api/web, nginx.conf
└── docs/                 SETUP.md, API.md, PROJECT_DETAILS_FOR_ATTENDANCE_RESEARCH.md
```

## 3. Verified technology stack

| Layer | Technology | Version | Evidence | Notes |
|---|---|---|---|---|
| Frontend | React + TypeScript | ^18.2.0 / ^5.2.2 | `roadworks-web/package.json` | |
| Build | Vite, npm | ^5.0.8 | package.json, package-lock.json | Path aliases in `vite.config.ts`; `/api` dev proxy to :8000 |
| UI | MUI + Emotion | ^5.15.0 | package.json | `@mui/x-date-pickers` is **installed but unused** |
| Routing | react-router-dom | ^6.21.0 | `src/app/router.tsx` | |
| Server state | TanStack Query (+ devtools) | ^5.13.4 | `src/app/providers.tsx` | Devtools are rendered unconditionally |
| Global state | none (localStorage) | — | `use-auth.ts` | |
| HTTP | Axios | ^1.6.2 | `shared/api/http-client.ts` | |
| Forms | react-hook-form + zod | ^7.49 / ^3.22 | `LoginForm.tsx` | Used only on login; other pages use `useState`. `useForm` is imported but unused in `EmployeesPage.tsx` |
| Dates | date-fns | ^3.0.6 | package.json | **Unused**; `format.ts` uses `Intl` |
| Toasts | react-hot-toast | ^2.4.1 | providers.tsx | |
| Backend | FastAPI / uvicorn | 0.104.1 / 0.24.0 | `requirements.txt` | Python 3.11 (Dockerfile, pyproject) |
| ORM / migrations | SQLAlchemy / Alembic | 2.0.23 / 1.12.1 | requirements.txt | **No migration files**; `Base.metadata.create_all` at startup (`app/main.py`) |
| Validation | Pydantic / pydantic-settings | 2.5.2 / 2.1.0 | | |
| Auth | python-jose (HS256), passlib bcrypt | 3.3.0 / 1.7.4 | `core/security.py` | |
| DB | PostgreSQL | 15-alpine (image) | compose files | Driver: psycopg2-binary 2.9.9 |
| Email / storage / jobs | **none** | — | — | `email-validator` only validates `EmailStr` |
| Logging | `print` only | — | `init_db.py` | |
| Tests | pytest configured, **no tests** | — | `pyproject.toml` (`testpaths=["tests"]`, folder absent) | |
| Infra | Docker, nginx 1.25, APISIX 3.9.0 | | `roadworks-compose/` | **No CI/CD** (no `.github/`) |

## 4. Architecture and request flow

```mermaid
flowchart LR
  B[Browser SPA] -->|Axios + Bearer token from localStorage| G[APISIX :9080]
  G -->|/api/*| A[FastAPI :8000]
  G -->|/*| W[nginx static :80]
  A -->|SQLAlchemy Session| P[(PostgreSQL)]
```

- **Frontend startup and routing:**
  - `main.tsx` → `App.tsx` → `providers.tsx`.
  - `router.tsx` has a public `/login`. Everything else sits behind `ProtectedRoute` + `AppLayout`.
  - Several "create" and "details" routes render the same list page.
- **Requests and base URL:**
  - `httpClient` uses `baseURL = VITE_API_BASE_URL || ""` and endpoint constants under `/api/v1` (`api-endpoints.ts`).
  - Dev: Vite proxies `/api` to `localhost:8000`.
  - roadworks-compose: the build argument is `http://localhost:9080`.
- **Backend startup:** `app/main.py` runs `create_all` in lifespan, adds CORS (`BACKEND_CORS_ORIGINS`), sets up exception handlers, and mounts `api_router` at `/api`. There is also `/health`.
- **Authentication:**
  - `dependencies/auth.py::get_current_user` decodes the HS256 JWT (`sub` = user id) and loads the user.
  - **Every route uses only `get_current_user`.** No role checks are applied.
- **Database access:** request-scoped `SessionLocal` (`dependencies/database.py`). Repositories `commit()` per operation.
- **Errors:**
  - `AppException` → `{success:false, error, error_code}`.
  - Validation failures → 422 with `details`.
  - `IntegrityError` → 409 with "record already exists" (misleading for foreign-key violations).
  - `HTTPException` from the auth dependencies → FastAPI default `{detail}`.
  - Net effect: the error shape is inconsistent. The frontend `ApiError` handles both `error` and `detail`.
- **Run and deploy:** see section 10.

## 5. Feature inventory

| Module | Frontend | Backend | Model | Current behavior | Status |
|---|---|---|---|---|---|
| Login / auth | `features/auth/*` | `POST /auth/login`, `POST /auth/logout`, `GET /auth/me` | `users` | Username-or-email login; token kept in localStorage; logout is client-side only | Implemented |
| User management | — | **none** (repo and schemas exist; docs claim `/users`) | `users` | Users can only be created via `seed.sql` | Defined but not wired up |
| Roles / permissions | `roles.ts` (labels only) | `permissions.py`, `require_roles`, `admin_only` (never used) | `users.role` | No enforcement | Defined but not wired up |
| Dashboard | `DashboardPage.tsx` | `GET /reports/dashboard` | various | Two KPI field names mismatch (§7) | Partial / buggy |
| Projects | `ProjectsPage.tsx` | full CRUD | `projects` | Works, except `VILLAGE_ROAD` (FE) vs `RURAL_ROAD`/`OTHER` (BE) → 422 | Partial |
| Employees | `EmployeesPage.tsx` | full CRUD (hard delete) | `employees` | Create/edit/delete. Edits to code, Aadhaar and joining date are silently ignored (`EmployeeUpdate`). No `TERMINATED` option in the UI. Empty Aadhaar → 422 | Partial |
| Attendance | `AttendancePage.tsx` | `GET`, `POST`, `PUT /{id}` | `attendance` | See §7. List is likely broken | Broken / partial |
| Employee task logs | — | — | `employee_logs` | Table only | Defined but not wired up |
| Materials | `MaterialsPage.tsx` | full CRUD | `materials` | | Implemented |
| Stock | `MaterialStockPage.tsx` | `GET /stock/project/{id}`, `GET /stock/low-stock`, `POST /stock/transaction` | `material_stock`, `material_transactions` | Manual ID entry; non-atomic writes; no endpoint to set minimum stock (`StockUpdate` is unused) | Partial |
| Vendors | `VendorsPage.tsx` | full CRUD | `vendors` | Not linked to materials or expenses | Implemented |
| Expenses | `ExpensesPage.tsx` | full CRUD | `expenses` | Project entered as a raw ID; `created_by` recorded | Implemented |
| Reports | `ReportsPage.tsx` | `daily`, `monthly`, `material-consumption` | — | Wrong query param name and all three response shapes mismatch | Broken |

## 6. Employee and authentication audit

- **Lifecycle:**
  - Create, list/search, get, update and **hard delete** (`employee_repository.delete`).
  - Delete fails with a misleading 409 once attendance or log rows reference the employee (foreign key without `ondelete`).
  - "Deactivate" is possible only by setting `status`.
- **Fields:** code (unique), full_name, mobile, aadhaar (unique, **stored in plaintext and returned to every authenticated user**), designation, daily_wage, address, joining_date, status.
- **Login accounts:**
  - **Employees have no email address, no login account, and no link to `users`.**
  - Employees cannot log in.
  - `users` and `employees` are fully separate tables.
- **Passwords:**
  - Hashed with bcrypt (`core/security.py`).
  - There is no password create, change or reset flow and no API for it.
  - `UserUpdate` supports password hashing, but no endpoint uses it.
- **JWT:**
  - HS256 with only `sub` and `exp`.
  - 480-minute lifetime (`ACCESS_TOKEN_EXPIRE_MINUTES`).
  - No refresh token and no revocation; logout is a no-op on the server.
  - The token is stored in **localStorage** (`rww_access_token`, `http-client.ts`).
  - The frontend user object is cached in localStorage (`rww_user`), and `useAuth` treats "token + cached user" as authenticated without validating with the server.
- **Invitation, activation, reset:** not present.
- **Authorization:** `ROLE_PERMISSIONS` and `require_roles` exist but are **referenced by no router**. Every endpoint only requires authentication.
- **Trusting client input:**
  - `employee_id` and `project_id` in attendance and expense payloads are fully client-supplied.
  - `created_by` is correctly set server-side for expenses and stock transactions.
  - Attendance records **no actor at all**.
- **Default credential drift:**
  - root README: `admin@roadworks.in` / `Admin@123`
  - `seed.sql`: `admin@roadworkways.com` (the comment claims Admin@123; unverified)
  - API README: `Admin@123456` via `init_db`, which is never called

## 7. Attendance audit

**Model (`models/attendance.py`):**
- `id`
- `employee_id` (FK, NOT NULL, indexed)
- `project_id` (FK, nullable, indexed)
- `attendance_date` (Date, indexed)
- `status` enum PRESENT/ABSENT/HALF_DAY/LEAVE/HOLIDAY (default PRESENT)
- `working_hours` Numeric(4,2), default 8.0
- `remarks` String(500)
- `created_at` and `updated_at` (naive `datetime.utcnow`)

Constraints:
- **No unique constraint** on (employee_id, attendance_date[, project_id]).
- No `ondelete` behaviour on the foreign keys.

**API (`api/v1/attendance.py`):**
- `GET ""`: params `page`, `size` (≤200, but `PaginationParams` silently caps at 100), `employee_id`, `project_id`, `from_date`, `to_date`. Returns `PaginatedResponse{items,total,page,size,pages}`.
- `POST ""`: `AttendanceCreate`, inserted directly; no checks that the employee or project exists or is active.
- `PUT /{id}`: updates status, hours or remarks.
- **No DELETE, no bulk endpoint.** `AttendanceBulkCreate` is defined but never used.
- Logic lives in the router (no service or repository).

**Frontend (`features/attendance/*`):**

| # | Issue | Evidence | Impact |
|---|---|---|---|
| 1 | The service expects `Attendance[]`, but the API returns a paginated object | `attendance.service.ts` `list()` vs `PaginatedResponse` | `data.length` is `undefined`, and `DataTable` calls `rows.map` on an object → **page likely crashes** when the request succeeds (needs a runtime check) |
| 2 | Sends `?date=`; the backend ignores it (expects `from_date`/`to_date`) | `AttendancePage` `useAttendanceQuery({date})` | The date filter does nothing; all records are returned (first 50) |
| 3 | Project defaults to `0` and employee to `0`, entered as raw numbers | `INITIAL` in `AttendancePage.tsx` | Foreign-key violation → 409 "record already exists" (misleading) |
| 4 | Records display raw employee and project IDs | columns | Poor usability |
| 5 | The update service exists, but there is no UI and no mutation hook | `attendance.service.ts update` | Records can't be corrected from the UI |
| 6 | Default date uses `toISOString()` (UTC) | `AttendancePage` | Between 00:00 and 05:30 IST it defaults to **yesterday** |
| 7 | No duplicate prevention in the app or the database | model/router | Double-marking inflates counts and wages |
| 8 | Hours not tied to status (e.g. ABSENT with 8 h) | schema | Inconsistent data |
| 9 | No marked-by user, no edit audit, no check-in/out, GPS, geofence, selfie, or offline support | model | Not present |

- **Time zones:** dates are naive. The backend uses `date.today()` (server-local; UTC in containers) for dashboard and daily reports, so "today" differs from IST in the early morning.
- **Half-days, leave, holidays:** status values only. There is no calculation, holiday calendar or wage computation.
- **Dashboard count:** counts all PRESENT rows for today (`reports.py dashboard`). It isn't distinct per employee, so duplicates inflate it. HALF_DAY isn't counted. The frontend reads `today_attendance`, but the API returns `today_attendance_count`, so **the card always shows 0**. Similarly, `low_stock_count` vs `low_stock_materials` means **Low Stock always shows 0**.
- **Reports:** the daily report expects `report_date` (frontend sends `date`) and returns a nested `attendance{present,...}`. The frontend expects `present_count`, `total_wage`, and so on. No wage computation exists.

## 8. Database and data integrity

- **Tables:** users, employees, attendance, employee_logs, projects, materials, material_stock, material_transactions, vendors, expenses.
- **Foreign keys:** attendance/employee_logs → employees and projects; material_stock/material_transactions → materials and projects; expenses → projects; material_transactions.created_by and expenses.created_by → users. No `ondelete` anywhere.
- **Unique constraints:** users.username, users.email, employees.employee_code, employees.aadhaar_number, projects.project_code, materials.material_code, vendors.gst_number. **Missing:** material_stock(material_id, project_id) and attendance(employee_id, date).
- **Migrations:** `alembic/versions/` is empty, so `alembic upgrade head` (Dockerfile CMD) does nothing. The schema comes from `create_all` and can't evolve safely. Enums are PostgreSQL enum types, so adding values will need migrations.
- **Seed:** `seed.sql` assumes the tables exist. In `roadworks-compose`, it is mounted into `docker-entrypoint-initdb.d`, which runs **before** the API creates the tables. That likely fails the first Postgres init (needs a runtime check).
- **Transactions:** `stock_service.record_transaction` commits the stock upsert and the transaction insert **separately**, so it isn't atomic. Stock is silently clamped at 0. RETURN *decreases* stock (semantics unclear). ADJUSTMENT can only be positive (`quantity gt=0`). Concurrent first-time inserts can create duplicate stock rows.
- **Read-modify-write:** stock quantity updates have no row locking, so there is a race-condition risk.

## 9. API inventory

All routes are under `/api/v1`. Every route requires a Bearer token **except** `POST /auth/login` and `/health`. **No route checks roles.**

| Module | Endpoints |
|---|---|
| Auth | `POST /auth/login` (public), `POST /auth/logout`, `GET /auth/me` |
| Employees | `GET /employees` (page, size, search, status), `POST`, `GET/PUT/DELETE /employees/{id}` |
| Attendance | `GET /attendance` (page, size, employee_id, project_id, from_date, to_date), `POST`, `PUT /attendance/{id}` |
| Projects | `GET /projects` (search, status), `POST`, `GET/PUT/DELETE /{id}` |
| Materials | `GET /materials` (search), `POST`, `GET/PUT/DELETE /{id}` |
| Stock | `GET /stock/project/{project_id}`, `GET /stock/low-stock`, `POST /stock/transaction` |
| Vendors | `GET /vendors` (search), `POST`, `GET/PUT/DELETE /{id}` |
| Expenses | `GET /expenses` (project_id, category, from_date, to_date), `POST`, `GET/PUT/DELETE /{id}` |
| Reports | `GET /reports/dashboard`, `/daily` (report_date, project_id), `/monthly` (year, month, project_id), `/material-consumption` (project_id, from_date, to_date) |
| Health | `GET /health` (root, not under `/api`) |

`docs/API.md` lists a `/users` CRUD that **does not exist**, and documents the attendance body as `date` instead of `attendance_date`.

## 10. Configuration, integrations, deployment

- **Backend settings** (`core/config.py`): `PROJECT_NAME`, `DEBUG`, `DATABASE_URL`, `SECRET_KEY` (**hard-coded insecure default**), `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`, `BACKEND_CORS_ORIGINS`, `FIRST_SUPERUSER_*` (unused).
- **`roadworks-api/.env.example`** lists Node-style names (`PORT`, `DB_HOST`, `JWT_SECRET`, …) that the app **does not read**. A developer who follows it ends up running on the default `SECRET_KEY`, which would let anyone forge tokens.
- **Frontend:** `VITE_API_BASE_URL`.
- **roadworks-compose:**
  - Services: postgres:5432, api (internal 8000), web (internal 80), APISIX on 9080/9443/**9180 (Admin API exposed)**.
  - Uses `POSTGRES_*` and `APISIX_ADMIN_KEY`.
  - APISIX route `/api/*` → api, with CORS `*`, `limit-req` at 100 r/s and request-id. `/*` (GET only) → web.
  - Healthchecks exist for postgres, api and web.
  - An unused `etcd_data` volume is declared.
- **deployment/docker-compose.yml:**
  - Contains **hard-coded credentials and secret key**.
  - The web image is built from `roadworks-web/nginx.conf`, which has **no `/api` proxy**. `deployment/nginx.conf` (which has the proxy) is **not used**.
  - `VITE_API_BASE_URL` is unset, so API calls likely hit the SPA fallback. This stack appears broken (needs a runtime check).
- **Email, storage, external integrations:** none.
- **CI/CD:** none.
- **Docs vs config:** see the final summary below.

## 11. Tests and code quality

- **No tests** in the frontend or backend, and no `tests/` folder.
- **Available commands:**
  - Frontend: `npm run lint`, `npm run type-check`, `npm run build`.
  - Backend: pytest is configured but there are no tests and no linter.
- **Commands run:** none. The audit was read-only and no terminal was used.
- **Concerns:**
  - Business logic sits in the attendance and reports routers.
  - Inconsistent error envelopes.
  - Aadhaar PII is exposed.
  - Devtools ship in production builds.
  - Pagination: the UI passes `size=10`, but the dropdown offers 10/25/50 with no handler.
  - Unused dependencies: date-fns, x-date-pickers.

## 12. Risk register

| P | Finding | Evidence | Impact | Next step |
|---|---|---|---|---|
| P0 | No authorization on any endpoint | all `api/v1/*.py` use only `get_current_user`; `require_roles` unused | Any logged-in user can delete projects or employees and change wages | Wire up `require_roles` / permission checks per route |
| P0 | Insecure default `SECRET_KEY`; stale `.env.example`; hard-coded secrets in `deployment/docker-compose.yml` | `config.py`, `.env.example`, deployment compose | Token forgery | Fail startup on the default key; fix `.env.example` |
| P0 | No attendance uniqueness | `models/attendance.py` | Duplicate records, wrong counts and wages | Unique constraint + upsert |
| P1 | Attendance list contract mismatch (array vs paginated; `date` vs `from_date`) | `attendance.service.ts`, `AttendancePage.tsx` | Page likely crashes; filter ignored | Align the contract |
| P1 | No Alembic migrations; `create_all` at startup | `alembic/versions/` empty, `main.py` | No safe schema evolution (blocks GPS/login work) | Baseline migration |
| P1 | Seed runs before tables exist in compose | `roadworks-compose/docker-compose.yml` mounts | First boot likely fails | Seed after migrate |
| P1 | Non-atomic stock writes, clamping, races | `stock_repository.py` | Stock drift | Single transaction + row lock |
| P2 | Dashboard KPI key mismatch | `dashboard.service.ts` vs `reports.py` | Attendance and Low Stock cards always 0 | Rename fields |
| P2 | Reports page params and shapes mismatched | `ReportsPage.tsx` vs `reports.py` | Reports unusable | Align DTOs |
| P2 | Road type enum mismatch | `project.service.ts` vs `models/project.py` | 422 on VILLAGE_ROAD | Sync enums |
| P2 | Employee edits silently drop fields; Aadhaar PII exposed; hard-delete gives misleading 409 | `EmployeesPage.tsx`, `schemas/employee.py` | Data confusion, privacy | Soft-delete, mask Aadhaar |
| P3 | Raw ID inputs everywhere; UTC default dates | attendance, expense and stock pages | Usability and date errors | Selectors, local dates |

Needs runtime confirmation: the attendance page crash, compose first boot, the deployment stack's API routing, and whether the seeded hash matches the documented password.

## 13. Readiness for employee login and GPS attendance

| # | Capability | Classification | Why | Likely files |
|---|---|---|---|---|
| 1 | Employee login accounts | Database/API redesign | No employee↔user link and no employee email | models/user.py, models/employee.py, new migration, auth_service |
| 2 | Invitation email + first password | Not present | No email provider, tokens or endpoints | config.py, new service/router |
| 3 | Reset / activation | Not present | `is_active` exists only | auth.py, user_repository |
| 4 | Employee role + endpoint authorization | Small change (+ new role) | Building blocks exist but are unused | dependencies/auth.py, permissions.py, all routers |
| 5 | Check-in/out sessions | Database/API redesign | No time columns or session concept | models/attendance.py, schemas, router |
| 6 | Server timestamps / timezone | Small change | Naive `utcnow`, `date.today()` | models, reports.py, security.py |
| 7 | Browser geolocation | Not present | No frontend code or DB columns | AttendancePage, attendance schemas |
| 8 | Project geofence | Database/API redesign | Projects have only text `location` | models/project.py |
| 9 | Audit history / exceptions | Not present | No actor or history tables | new model + router |
| 10 | Duplicate / concurrency protection | Database/API redesign | No constraints; per-call commits | model + migration + router |
| 11 | Employee history + admin reports | Small change → redesign | List filters exist; reports broken | attendance.py, reports.py, ReportsPage |
| 12 | Mobile / offline | Not present | MUI is responsive, but no PWA or service worker | roadworks-web |

Prerequisite for everything: **Alembic baseline migrations** (currently unable to evolve the schema safely).

## 14. Recommended next steps

1. **Foundation (no feature change):**
   - Generate an Alembic baseline and remove `create_all`.
   - Fix the seed ordering.
   - Fix `.env.example` and fail on the default `SECRET_KEY`.
   - Add a pytest skeleton.
   - *Tests:* migration up/down; app startup.
2. **Authorization:** apply role dependencies per route (depends on 1). *Tests:* 403 matrix per role.
3. **Fix contract bugs:** attendance list/filter, dashboard keys, reports, road type, employee edit. *Tests:* API contract tests; frontend type-check.
4. **Attendance integrity:**
   - Unique constraint and upsert.
   - Server-side timestamps and `marked_by`.
   - Use the bulk endpoint (depends on 1).
   - *Tests:* duplicate and concurrency tests.
5. **Employee accounts:** link employees to users and add an EMPLOYEE role; then invitation, reset and email (depends on 1–2).
6. **Check-in/out sessions + GPS + geofence + audit log** (depends on 4–5).
7. **Reports, mobile UX, optional offline support.**

## 15. Evidence and limitations

- **Inspected:**
  - All files under `roadworks-api/app` relevant to routing, models, schemas, services, repositories, core, db and dependencies; plus alembic, Dockerfile, requirements, pyproject, `.env.example`, README.
  - Frontend `package.json`, `vite.config.ts`, `.env.example`, Dockerfile, nginx.conf; `src/app` and `src/shared` (api, constants, DataTable, ProtectedRoute, Sidebar, format); auth, attendance, employees, dashboard, reports, projects and stock pages and services.
  - Both compose files, APISIX configs, deployment Dockerfiles/nginx, `roadworks-db/*`, docs, and `.gitignore`/`.dockerignore`.
- **Not opened in full:** vendor/material/expense pages and the backend vendor/material/expense schemas. Those pages were checked only via their services.
- **Commands run:** none.
- **Unavailable:** database state, runtime, Docker, APISIX, and git history (whether `.env` files are tracked). Real `.env` values were intentionally not read.
- **One display gap:** the tool redacted the `Authorization` header line in `http-client.ts`, so I couldn't confirm the exact `Bearer` string. Login works per the code path, but this needs a runtime check.

---

## Final summary

1. **Most important discoveries:**
   - **No endpoint enforces roles.** The permission system is defined but unused.
   - The **attendance list likely crashes** because of a response-shape mismatch, and its date filter is ignored.
   - **There are no migrations**, which blocks safe schema changes.
   - **Dashboard and reports show wrong or empty data** because field names don't match.
   - **Employees can't log in**; they aren't linked to user accounts at all.
2. **Report file:** `docs/CURRENT_APPLICATION_AUDIT.md` was **not** created. Save the report above there, or switch to an agent with write access and ask it to.
3. **README-versus-code discrepancies:**
   - Root README says Node/Express, npm and `schema.sql`; the code is FastAPI with no `schema.sql`.
   - Default login credentials differ across the root README, API README, seed and compose.
   - The API README and `docs/API.md` list `/users` routes that don't exist.
   - The API README says migrations create tables and the admin user; there are no migrations and `init_db` is never called.
   - `docs/API.md` documents the attendance body field as `date` instead of `attendance_date`.
   - `docs/SETUP.md` lists Node prerequisites.
   - `roadworks-api/.env.example` uses Node-style variable names the app doesn't read.
4. **Top five to fix before employee login and GPS attendance:**
   1. Create an Alembic baseline migration and stop using `create_all`.
   2. Enforce role-based authorization on every route.
   3. Remove the insecure default secrets and fix `.env.example`.
   4. Add a unique constraint and upsert for attendance, and record who marked it.
   5. Fix the attendance frontend/backend contract (response shape, filter params, timezone handling).
5. Please review this audit before any implementation begins.  