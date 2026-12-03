# Source Code, Dependencies & Configuration Inventory (Release v1.0.0)

**Project:** Student Document Request Tracker (SDRT)  
**Target Stack:** Flutter Web `3.47.8` (Dart `3.13.7`) • Python `3.14.8` / FastAPI `1.0.0` • MySQL `8.4.3` • APScheduler `3.11.2` • Nginx `1.30.4`

---

## 1. Frontend Source Modules (`lib/`)

| File | Responsibility |
|---|---|
| `lib/main.dart` | Application entry (`TrackerApp`), authentication gate (`A01` Login), navigation router, Student & Staff dashboards, request queues, request review/detail workspace, and automation monitoring (`T09`). |
| `lib/design_system.dart` | Material 3 theme tokens (`StudentColors`, `StudentSpace`, `StudentRadius`), responsive `StudentAppShell` (desktop sidebar + mobile drawer + top search/user bar), `StudentSectionCard`, `StudentDocumentCard`, `StudentMilestoneStepper`, and `StudentPropertyGrid`. |
| `lib/api.dart` | Browser/CLI HTTP client (`Api`) handling `API_BASE`, automatic `/auth/csrf` token renewal, `X-CSRF-Token` injection, multipart uploads, and structured `ApiError` parsing. |
| `lib/platform.dart`, `platform_web.dart`, `platform_stub.dart` | Platform-conditional `BrowserClient` enabling `withCredentials = true` on Flutter Web for HttpOnly cookie transmission. |
| `lib/account_pages.dart` | Student self-registration (`A02` / `RegisterPage`) and profile + forced/voluntary password change (`S10`/`T10` / `AccountPage`). |
| `lib/requirements_form.dart` | Dynamic field renderer (`text`, `select`, `date`, `checkbox`, `file` + payment reference/receipt) supporting initial submissions (`S04`) and targeted correction rounds (`S08`). |
| `lib/service_management.dart` | Staff service catalog manager (`T04`), immutable version history drawer, service draft editor (`T05`), live student-form preview (`T06`), publishing, and availability controls. |
| `lib/service_focus_carousel.dart` | Focusable horizontal carousel widget used in registrar service catalog browsing. |
| `lib/help_page.dart` | Searchable, role-aware Student (`S11`) and Registrar Staff (`T11`) Help & Support guides. |

---

## 2. Backend Source Modules (`backend/app/`)

| File / Package | Responsibility |
|---|---|
| `backend/app/main.py` | FastAPI application bootstrap, CORS & security headers middleware, structured exception handlers, router registration, and static `build/web` mounting. |
| `backend/app/config.py` | Pydantic `BaseSettings` loader (`SDRT_*` env vars) with MySQL-only and CSRF secret length validators. |
| `backend/app/db.py` | SQLAlchemy engine (`READ COMMITTED`, `pool_pre_ping`), bounded session timeouts, and UTC timestamp helper. |
| `backend/app/models.py` | Declarative SQLAlchemy Table definitions for all 23 core MySQL entities. |
| `backend/app/common.py` | Transaction helpers (`one`, `rows`, `add`, `change`, `audit`, `fail`, pagination, UTC formatting). |
| `backend/app/auth.py` | Argon2id password hashing, opaque SHA-256 `auth_sessions`, HttpOnly cookie issuance, HMAC CSRF verification, IP rate limiting, and `session_user` / `user` / `student` / `staff` dependency guards. |
| `backend/app/account.py` | `PATCH /account/me` and `POST /account/password` (revoking active sessions upon password rotation). |
| `backend/app/services.py` | Public active published service catalog and version detail endpoints (`GET /services`, `GET /services/{id}`). |
| `backend/app/service_management.py` | Service-manager-gated (`can_manage_services`) draft creation/cloning, optimistic `row_version` editing, publication, availability toggles, and deduplicated student announcement queuing. |
| `backend/app/requests.py` | Document request submission with UUID + canonical SHA-256 idempotency, owner isolation (`404`), payment verification gates, targeted corrections, immutable revision creation, status transitions, and append-only notes. |
| `backend/app/files.py` & `file_validation.py` | Private staging uploads, magic-byte/parser validation (PDF/JPEG/PNG up to 5 MiB), and authorized file streaming outside static web folders. |
| `backend/app/operations.py` | Role-aware dashboard summary, notification inbox/read endpoints, daily summary retrieval/regeneration, alerts, automation job inspection, allowlisted manual retry/resolution, and audit log filtering. |
| `backend/app/schemas.py` & `service_schemas.py` | Strict Pydantic request models rejecting unknown properties (`extra="forbid"`). |
| `backend/app/automation/` | Single-instance MySQL named-lock `scheduler.py`, lease-based `worker.py`, `tasks.py` (aging/escalation scans, staging cleanup, `17:00 Asia/Manila` daily summaries), and bounded retry policies. |
| `backend/app/seed.py` & `provision_week14_demo.py` | Loopback-guarded development seeders for test accounts and baseline document services. |

---

## 3. Environment Variable Inventory (`.env.example` / `deploy/.env.production.example`)

| Variable | Baseline / Purpose |
|---|---|
| `SDRT_DATABASE_URL` | `mysql+pymysql://...` connection string to primary InnoDB database (`sdrt`) |
| `SDRT_TEST_DATABASE_URL` | Isolated `_test` schema required by pytest (`sdrt_test`) |
| `SDRT_CSRF_SECRET` | Random >= 32-character secret for HMAC-signed CSRF tokens |
| `SDRT_ENVIRONMENT` | `development`, `staging`, `test`, or `production` |
| `SDRT_SECURE_COOKIES` | `true` behind HTTPS in production; `false` only for local HTTP |
| `SDRT_ALLOWED_ORIGINS` | Explicit browser origin allowlist (`Origin` header checked on state-changing routes) |
| `SDRT_PRIVATE_DIR` | Private filesystem directory outside web root for uploaded files |
| `SDRT_SEED_PASSWORD` | Synthetic test account password read only by seed scripts (min 12 chars) |

---

## 4. Production Deployment & Test Suites

* **Deployment Templates (`deploy/`):** `nginx.conf`, `sdrt-api.service`, `sdrt-scheduler.service`, `backup.sh`, `.env.production.example`, `README.md`.
* **Frontend Tests (`test/`):** `widget_test.dart`, `help_page_test.dart`, `service_focus_carousel_test.dart`, `visual_system_test.dart`.
* **Backend Tests (`backend/tests/`, `backend/week14_tests/`):** `test_week13.py`, `test_acceptance_edges.py`, `test_service_accounts.py`.
