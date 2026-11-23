# Week 17 Submission Evidence: Student Document Request Tracker

**Student**: Namoc, Charles Klyde T.  
**Course Milestone**: Week 17 — User Acceptance Testing, Help Refinement & Demo Rehearsal  
**Project**: Student Document Request Tracker  
**Date**: 23 November 2026  
**Target Environment**: Windows 11, Flutter Web `3.47.7` (Release Bundle), Python `3.14.8` (FastAPI), Nginx `1.30.4` (`127.0.0.1:8080`), MySQL `8.4.3` (`sdrt_staging` & `sdrt_test`), Microsoft Edge (Playwright)

---

## 1. Submission Package Contents

| File / Folder | Description |
|---|---|
| **[uat-results.md](uat-results.md)** | Formal UAT sign-off report covering all 12 Chapter 10 Acceptance Scenarios, 12 Additional Verification Tests, and `S11`/`T11` Help verification. |
| **[issue-dispositions.md](issue-dispositions.md)** | Disposition register documenting UAT findings (`ISS-001` through `ISS-005`), fixes applied, accepted constraints, and verification proof. |
| **[demo-procedure.md](demo-procedure.md)** | Step-by-step reproducible live demonstration script covering Student, Staff, Service Manager, Automation Monitoring, and Help flows. |
| **[recovery-rehearsal.md](recovery-rehearsal.md)** | Timed disaster recovery and scheduler restart rehearsal report (`0.828s` backup, `4.876s` restore, `22` triggers & `5/5` file hashes verified). |
| **[verification/uat-acceptance.json](verification/uat-acceptance.json)** | Machine-readable UAT execution log (`12/12` scenarios passed, `12` UI capture records, recovery rehearsal metrics). |
| **[logs/recovery-rehearsal.log](logs/recovery-rehearsal.log)** | Verbatim execution log from the paired MySQL + private uploads backup, wipe, restore, and post-restore scheduler check. |
| **[screenshots/](screenshots/)** | 13 high-resolution desktop (`1440x950`) and mobile (`390x844`) captures across Login, Student Portal (`S01`–`S11`), Staff Console (`T01`–`T11`), and Post-Restore Queue. |

---

## 2. Verification Summary

| Suite / Check | Scope | Result | Notes |
|---|---|---|---|
| `flutter analyze` | Static Dart analysis (`lib/` + `test/`) | **PASS** | 0 issues (`4.1s`) |
| `flutter test` | Widget & layout tests (`help_page_test.dart` included) | **PASS** | `19 / 19` passed |
| `flutter build web --release` | Production static web bundle | **PASS** | Built `build/web` (`63.6s`) |
| `pytest backend/tests backend/week14_tests` | Backend core, acceptance edges, Week 14/15 suites | **PASS** | `19 / 19` passed against `sdrt_test` (`63.23s`) |
| `scripts/week17_uat.py` | 12 Chapter 10 UAT scenarios, 13 captures, recovery rehearsal | **PASS** | `12 / 12` scenarios passed; `0` console errors; recovery `PASS` |
