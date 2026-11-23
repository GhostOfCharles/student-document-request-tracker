# Week 17 UAT Issue Dispositions

**Project**: Student Document Request Tracker  
**Milestone**: Week 17 — User Acceptance, Help Refinement & Demo Rehearsal  
**Date**: 23 November 2026  
**Summary**: 5 items recorded (`4 Resolved`, `1 Accepted / Operational Prerequisite`)

---

## 1. Issue & Disposition Summary

| ID | Category | Severity | Summary | Disposition | Verification |
|---|---|---|---|---|---|
| **ISS-001** | Feature Gap | **High** | Student (`S11`) and Staff (`T11`) Help & Support views missing from navigation | **Resolved** | Implemented `lib/help_page.dart`, wired into `StudentAppShell` & `main.dart`, tested in `help_page_test.dart` + Playwright |
| **ISS-002** | Defect (UAT Catch) | **High** | Navigating to `Help` rendered empty body due to `data == null` fallback guard in `content()` | **Resolved** | Added early `if (screen == 'Help') return HelpPage(staff: staff);` before `data == null` check in `lib/main.dart`; verified in live browser |
| **ISS-003** | UX / Copy Polish | **Low** | Login screen displayed `'Development environment • test accounts'` subtitle | **Resolved** | Updated subtitle to `'University Document Request Portal'` (`01-login-desktop.png`); preserved sign-out dialog wording for smoke compatibility |
| **ISS-004** | Environment / MySQL | **Medium** | MySQL 8.4 `log_bin_trust_function_creators` resets to `0` after daemon restart unless persisted in `my.ini` | **Accepted (Runbook)** | Documented in `deploy/README.md` & `demo-procedure.md` pre-flight checklist; enabled via `SET GLOBAL` during setup |
| **ISS-005** | Security Design | **Info** | `UAT-11` transient failure injection flags (`_test_transient`) are disabled when `SDRT_ENVIRONMENT=staging` | **Accepted (By Design)** | `backend/app/automation/worker.py` restricts test injection to `environment == 'test'`; `UAT-11` verified against `sdrt_test` (`pytest`) |

---

## 2. Detailed Disposition Notes

### ISS-001: Missing Help & Support Views (`S11` / `T11`)
* **Observation**: Earlier Week 13–16 builds deferred `S11` and `T11` per the delivery plan.
* **Action Taken**: Created `lib/help_page.dart` implementing role-specific, searchable help cards for students (`S11`) and registrar staff (`T11`) with zero backend schema changes, matching Section 14 of `docs/specification/project-extracted.txt`.
* **Verification**: `test/help_page_test.dart` passed (`320px` and `1200px` widths) and Playwright captures confirmed both desktop (`1440x950`) and mobile (`390x844`) views.

### ISS-002: Blank Body on `Help` Route (`lib/main.dart`)
* **Observation**: During the initial live Playwright UAT execution, clicking `Help` updated the sidebar active state, but the page body rendered an empty `SizedBox.shrink()`.
* **Root Cause**: `navigate('Help')` resets `data = null` before calling `load()`. Because `Help` requires no API call, `data` remained `null`, hitting the `if (data == null && screen != 'Detail')` guard in `content()`.
* **Action Taken**: Moved `if (screen == 'Help') return HelpPage(staff: staff);` above the `data == null` check and excluded `'Help'` from `StudentLoadingState` in `studentWorkspace()` and `staffWorkspace()`.
* **Verification**: Rebuilt `flutter build web --release`, re-ran `scripts/week17_uat.py`, and confirmed `S11` and `T11` rendered immediately with zero console errors.

### ISS-003: Login Subtitle Polish
* **Observation**: Login screen showed `'Development environment • test accounts'`.
* **Action Taken**: Replaced with `'University Document Request Portal'` in `lib/main.dart`. Kept the sign-out confirmation string `'Leave this development session?'` unchanged to preserve compatibility with existing Week 13/15 Playwright regression assertions (`scripts/browser_demo.py`, `scripts/staff_design_smoke.py`).

### ISS-004 & ISS-005: Operational & Security Constraints
* Both items represent expected platform behavior rather than code defects: MySQL trigger creation requires `log_bin_trust_function_creators=1` on fresh hosts, and production/staging environments intentionally reject `_test_*` failure-injection payloads.
