# Road Work Ways – Project Details (for Attendance Research)

This document describes the project and its current **Attendance** module, so you can research
attendance systems online and know what to compare, improve, or add.

---

## 1. What the project is

**Road Work Ways** is a full-stack web app for **Indian road construction contractors**. It manages:

- Employees (daily-wage labourers, Aadhaar, designation)
- Projects (road construction sites – NH, SH, district, rural, urban roads)
- **Attendance** (daily, per employee, per project/site)
- Materials & stock (inward/outward)
- Vendors (with GST details)
- Expenses
- Reports & dashboard

Typical users: contractors, project managers, site engineers, site supervisors, store keepers, accountants.

---

## 2. Tech stack (actual, from code)

> Note: the root `README.md` says the backend is Node.js/Express, but the actual code is **Python FastAPI**.

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, Vite, MUI 5, React Router 6, TanStack React Query 5, Axios, React Hook Form, Zod, date-fns |
| Backend | Python, FastAPI 0.104, SQLAlchemy 2.0, Alembic, Pydantic 2, JWT (python-jose), passlib/bcrypt |
| Database | PostgreSQL 15 |
| Gateway / Deploy | Docker, docker-compose, Apache APISIX 3.9, Nginx |

### Folder layout

```
Road-work-ways/
├── roadworks-web/       # React frontend (feature-based folders: src/features/<module>/)
├── roadworks-api/       # FastAPI backend (models / schemas / api/v1 / services / repositories)
├── roadworks-db/        # init.sql (extensions) + seed.sql
├── roadworks-compose/   # docker-compose + APISIX gateway config
├── deployment/          # Dockerfiles, nginx, compose
└── docs/                # API.md, SETUP.md, this file
```

---

## 3. User roles & attendance permissions

Defined in `roadworks-api/app/core/permissions.py`:

| Role | Attendance access |
|------|-------------------|
| SUPER_ADMIN | full (`attendance:*`) |
| CONTRACTOR | full |
| PROJECT_MANAGER | full |
| SITE_ENGINEER | read + write |
| SITE_SUPERVISOR | read + write |
| STORE_KEEPER | none |
| ACCOUNTANT | none |

> ⚠️ These permissions are **defined but not enforced** on attendance endpoints – any logged-in user can read/write attendance.

---

## 4. Current Attendance module

### 4.1 Data model (`roadworks-api/app/models/attendance.py`)

Table: `attendance`

| Column | Type | Notes |
|--------|------|-------|
| id | int PK | |
| employee_id | FK → employees.id | required |
| project_id | FK → projects.id | optional (site where worked) |
| attendance_date | date | required |
| status | enum | `PRESENT`, `ABSENT`, `HALF_DAY`, `LEAVE`, `HOLIDAY` |
| working_hours | numeric(4,2) | default 8.0, 0–24 |
| remarks | varchar(500) | optional |
| created_at / updated_at | timestamp | |

Related tables:
- `employees` – `employee_code`, `full_name`, `mobile_number`, `aadhaar_number`, `designation`, **`daily_wage`**, `joining_date`, `status`
- `employee_logs` – daily task log per employee/project (`task_description`, `hours_worked`)
- `projects` – `project_code`, `road_type`, `location`, `district`, `state`, `status`

### 4.2 API endpoints (`roadworks-api/app/api/v1/attendance.py`, prefix `/api/v1/attendance`)

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/attendance` | List (paginated). Filters: `employee_id`, `project_id`, `from_date`, `to_date`, `page`, `size` |
| POST | `/attendance` | Mark attendance for one employee |
| PUT | `/attendance/{id}` | Update status / hours / remarks |

Reports using attendance (`reports.py`):
- Dashboard: today's PRESENT count
- Daily report: present / absent / half_day / leave / total for a date (optionally per project)

### 4.3 Frontend (`roadworks-web/src/features/attendance/`)

- `AttendancePage.tsx` – table of records for a selected date + "Mark Attendance" dialog
- Form fields: Employee ID, Project ID (typed manually as numbers), Date, Status, Working Hours, Remarks
- Uses React Query (`use-attendance-query.ts`, `use-attendance-mutations.ts`)

---

## 5. Known gaps / issues in the current attendance feature

These are good starting points for research:

1. **Frontend ↔ API mismatch**
   - Frontend sends `?date=...`, but API expects `from_date` / `to_date` → date filter is ignored.
   - API returns `{ items, total, page, size }`, but frontend expects a plain array.
2. **No duplicate protection** – same employee can be marked twice for the same date (no unique constraint on `employee_id + attendance_date`).
3. **No bulk marking** – `AttendanceBulkCreate` schema exists but no endpoint/UI uses it. Supervisors must mark one worker at a time.
4. **Poor UX** – Employee/Project entered as raw IDs; table shows IDs, not names.
5. **No role enforcement** on attendance endpoints.
6. **No delete**, no audit trail of who marked/changed attendance.
7. **No check-in / check-out times**, no overtime, no GPS/geo-fence, no photo/selfie proof.
8. **No wage/payroll link** – `daily_wage` exists on employee, but no wage calculation from attendance (e.g. HALF_DAY = 0.5 × wage).
9. **No monthly attendance report / muster roll** export (Excel/PDF).
10. **No offline support** – construction sites often have poor internet.

---

## 6. What to research on the internet

### 6.1 Search keywords

- "construction site attendance management system"
- "daily wage labour attendance app India"
- "muster roll format construction India" / "Form XII / Form XVI muster roll Contract Labour Act"
- "bulk attendance marking UI design"
- "geo-fencing attendance mobile app" / "GPS attendance construction site"
- "face recognition attendance for labourers"
- "QR code attendance for workers"
- "offline-first attendance PWA"
- "overtime calculation construction workers India"
- "attendance to payroll wage calculation"
- "FastAPI bulk insert upsert PostgreSQL ON CONFLICT"
- "React MUI attendance grid / calendar view"

### 6.2 Questions to answer during research

- How do Indian contractors legally record labour attendance (muster roll, Contract Labour (R&A) Act, Minimum Wages Act, new Labour Codes)?
- What proof of presence is practical on road sites (GPS, selfie, QR, biometric, supervisor sign-off)?
- How should HALF_DAY, overtime, night shift, and holidays affect wages?
- What does a fast "mark whole crew in one screen" UI look like in existing apps?
- How do existing apps handle offline marking and later sync?
- What monthly/weekly reports do contractors and accountants need?

### 6.3 Example apps / products to compare

Look at features of construction / field-workforce attendance tools (e.g. labour management apps, site diary apps,
HRMS with field attendance) and note: bulk marking, geo-fencing, selfie proof, offline mode, wage calculation, muster roll export.

---

## 7. Possible improvements (ideas checklist)

- [ ] Fix `date` filter and paginated response handling in frontend
- [ ] Add unique constraint `(employee_id, attendance_date)` + upsert
- [ ] Add `POST /attendance/bulk` and a crew-wise bulk marking grid
- [ ] Employee/Project dropdowns (autocomplete) and show names in the table
- [ ] Enforce role permissions (`attendance:read` / `attendance:write`)
- [ ] Add `check_in_time`, `check_out_time`, `overtime_hours`, `marked_by_user_id`
- [ ] Optional GPS latitude/longitude + photo URL for proof
- [ ] Monthly muster roll report with Excel/PDF export
- [ ] Wage calculation from attendance × `daily_wage`
- [ ] Offline/PWA support for site supervisors

---

## 8. Key files reference

| Area | File |
|------|------|
| Model | `roadworks-api/app/models/attendance.py` |
| Schemas | `roadworks-api/app/schemas/attendance.py` |
| API routes | `roadworks-api/app/api/v1/attendance.py` |
| Reports | `roadworks-api/app/api/v1/reports.py` |
| Permissions | `roadworks-api/app/core/permissions.py` |
| Employee model | `roadworks-api/app/models/employee.py` |
| Frontend page | `roadworks-web/src/features/attendance/pages/AttendancePage.tsx` |
| Frontend service | `roadworks-web/src/features/attendance/services/attendance.service.ts` |
| API endpoint constants | `roadworks-web/src/shared/constants/api-endpoints.ts` |
