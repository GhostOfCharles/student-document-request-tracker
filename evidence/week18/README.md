# Week 18 Final Release, Evidence Archive & Handover Package

**Project:** Student Document Request Tracker (SDRT) — Release `v1.0.0-week18`  
**Student / Author:** Charles Klyde T. Namoc  
**Date:** 3 December 2026  
**Verified Stack:** Flutter Web `3.47.8` (Dart `3.13.7`) • Python `3.14.8` / FastAPI `1.0.0` • MySQL `8.4.3` (InnoDB) • APScheduler `3.11.2` • Nginx `1.30.4` • Microsoft Edge (Playwright)

---

## 1. Week 18 Completion Plan & System Closure Summary

To bring the full system from Week 17 UAT sign-off to a frozen, defensible final release, the following finalization steps were completed and verified:

1. **Contract & UI Finalization:**
   - Synchronized `docs/api-openapi.json` from live FastAPI `app.openapi()` (`39` stale paths -> **`47` verified paths**) to satisfy Chapter 10 Release Acceptance.
   - Updated `docs/api-contract.md` and `docs/implementation-progress.md` to reflect final Release `v1.0.0` completion.
   - Fixed 7 garbled `?` UTF-8 bullet separators (`•`) across service list tiles and Staff Automation Monitoring (`lib/main.dart`).
2. **Full Regression & Release Bundle Build:**
   - Verified MySQL `log_bin_trust_function_creators = 1` and Alembic schema revision `0002_published_children (head)` (`24` tables, `22` immutability triggers).
   - Passed `flutter analyze` (`0` issues), `flutter test` (`19/19`), and `pytest backend/tests backend/week14_tests` (`19/19`).
   - Built fresh production bundle (`flutter build web --release --no-wasm-dry-run` -> `40` files, `43,138,501` bytes in `build/web/`).
3. **Live Reverse-Proxied Smoke & Scheduler Verification:**
   - Booted isolated Nginx (`:8080`) -> FastAPI (`:8081`) -> MySQL `sdrt_staging` and passed `26/26` HTTP checks (OpenAPI sync, CSRF, invalid login rejection, student/staff RBAC, file isolation, 404 JSON API routes, session revocation, daily summary regeneration) plus `scheduler_started` & clean shutdown check.
4. **Evidence Archival, Before-and-After Comparison & Defense Preparation:**
   - Captured fresh live screenshots (`EV01`–`EV09`), compiled 4 genuine Week 13-vs-Week 18 before-and-after comparison boards (`BA01`–`BA04`), generated real build/test/handover visual cards (`EV10`–`EV16`), assembled complete documentation/inventories, generated `handover-checklist.pdf`, and generated the plain-language `Student_Document_Request_Tracker_Viva_Cheat_Sheet.pdf`.
5. **Release Freeze:**
   - Mirrored tracked Week 18 evidence into `evidence/week18/`, committed finalized updates cleanly on `main`, and froze release tag `v1.0.0-week18`.

---

## 2. Week 18 Deliverable Folder Structure (`C:\Users\charl\Projects\Flutter\week 18\`)

```text
week 18/
├── screenshots/
│   ├── EV01_final_login_screen.png          # Final A01 Login Screen (1440x950)
│   ├── EV02_final_dashboard.png             # Final S01 Student Dashboard
│   ├── EV03_student_document_request.png    # S04 Dynamic Document Request Form
│   ├── EV04_admin_dashboard.png             # T01 Registrar Staff Dashboard
│   ├── EV05_request_management.png          # T02 Registrar Request Queue
│   ├── EV06_request_status_tracking.png     # S07 Student Tracking & Audit Trail
│   ├── EV07_document_processing.png         # T03 Two-Column Staff Review & Processing
│   ├── EV08_final_application_screens.png   # 9-Panel Application Showcase Collage
│   └── EV09_final_application_running.png   # Live Nginx (:8080) + Swagger (/docs) Running Proof
├── before_and_after/
│   ├── BA01_login_before_vs_after.png
│   ├── BA02_student_portal_before_vs_after.png
│   ├── BA03_request_detail_and_review_before_vs_after.png
│   ├── BA04_help_and_mobile_before_vs_after.png
│   └── before-after-summary.md
├── release/
│   ├── EV10_release_build.png               # Production Flutter Web release build output
│   ├── EV11_application_package.png         # build/web/ bundle & deploy/ templates
│   ├── EV12_final_project_files.png         # Complete repository structure listing
│   ├── release-inventory.json               # Exact bundle metrics and versions
│   └── migration-inventory.md               # Tables, Alembic revisions, triggers
├── testing/
│   ├── EV13_final_smoke_test.png            # Live 26/26 staging smoke + scheduler check
│   ├── EV14_final_test_results.png          # flutter analyze + flutter test + pytest results
│   └── final-testing-log.txt                # Complete consolidated verbatim verification log
├── logs/
│   ├── flutter-analyze-and-test.log
│   ├── backend-pytest.log
│   ├── release-build.log
│   ├── smoke-and-uat.log
│   ├── scheduler-verification.log
│   └── git-release-freeze.log
├── documentation/
│   ├── README.md
│   ├── api-contract.md
│   ├── api-openapi.json                     # Synced 47-path OpenAPI specification
│   ├── architecture-and-workflows.md
│   ├── demo-procedure.md
│   ├── deployment-runbook.md
│   ├── implementation-decisions.md
│   ├── implementation-progress.md
│   ├── migration-and-database-inventory.md
│   └── source-and-config-inventory.md
├── handover/
│   ├── EV15_source_code_handover.png        # Git release freeze, tag & secret exclusion proof
│   ├── EV16_documentation_handover.png      # Handover docs & OpenAPI verification proof
│   └── handover-checklist.pdf               # Formal Week 18 Release & Handover Checklist
├── Student_Document_Request_Tracker_Viva_Cheat_Sheet.pdf  # Oral defense / viva study guide
└── README.md
```

---

## 3. Final Verification Summary

| Check | Command / Target | Result | Evidence |
|---|---|---|---|
| Static Dart Analysis | `flutter analyze` | **PASS** (`0` issues, `3.1s`) | `logs/flutter-analyze-and-test.log` |
| Flutter Widget & Layout Suite | `flutter test -r expanded` | **PASS** (`19/19`) | `logs/flutter-analyze-and-test.log` |
| Backend MySQL Integration Suite | `pytest backend/tests backend/week14_tests -v` | **PASS** (`19/19`, `48.88s`) | `logs/backend-pytest.log` |
| Production Web Build | `flutter build web --release --no-wasm-dry-run` | **PASS** (`40` files, `43,138,501` B) | `logs/release-build.log` |
| Staging Live HTTP Smoke & OpenAPI | `http://localhost:8080` + `:8081/openapi.json` | **PASS** (`26/26`, `47/47` paths) | `logs/smoke-and-uat.log` |
| Designated Scheduler Lock & Scan | `python -m app.automation.scheduler` | **PASS** (`scheduler_started`) | `logs/scheduler-verification.log` |
| Disaster Recovery (Week 17 Baseline) | Paired `mysqldump` + uploads zip restore | **PASS** (`0.828s` / `4.876s`) | `../Student Document Request Tracker/student_document_request_tracker/evidence/week17/recovery-rehearsal.md` |

---

## 4. Quick Reproduction & Demo Startup

From `c:\Users\charl\Projects\Flutter\Student Document Request Tracker\student_document_request_tracker`:

```powershell
# 1. Start MySQL 8.4 (Laragon) and allow trigger creation
& "C:\laragon\bin\mysql\mysql-8.4.3-winx64\bin\mysql.exe" -u root -e "SET GLOBAL log_bin_trust_function_creators = 1;"

# 2. Terminal 1 — FastAPI Backend (serves API at /api/v1 & Swagger at /docs, plus build/web at /)
$env:PYTHONPATH = 'backend'
& backend/.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# 3. Terminal 2 — Designated Background Scheduler Worker
$env:PYTHONPATH = 'backend'
& backend/.venv/Scripts/python.exe -m app.automation.scheduler
```

*Note: All seeded test accounts (`TEST-001`, `TEST-002`, `registrar@example.test`) use synthetic records and the local development `SDRT_SEED_PASSWORD` configured inside the git-ignored `.env` file.*
