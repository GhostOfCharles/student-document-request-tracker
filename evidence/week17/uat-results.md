# Week 17 User Acceptance Testing (UAT) Results

**Date**: 23 November 2026  
**Environment**: Nginx `1.30.4` (`http://localhost:8080`) → FastAPI (`127.0.0.1:8081`) → MySQL `8.4.3` (`sdrt_staging` + `sdrt_test`), Flutter Web `3.47.7` release bundle (`build/web`), Microsoft Edge (Playwright)  
**Schema Revision**: `0002_published_children` (24 tables incl. `alembic_version`, 22 immutability triggers)  
**Execution Script**: `scripts/week17_uat.py` → `verification/uat-acceptance.json`

---

## 1. Chapter 10 Acceptance Scenarios (12 / 12 PASS)

| ID | Scenario | Expected Behavior | Observed Result | Status |
|---|---|---|---|---|
| **UAT-01** | Successful request | Student submits → Staff reviews → Processing → Ready → Released → Student acknowledges | `SDRT-2026-000001` completed end-to-end; stale `row_version` rejected with `409` | **PASS** |
| **UAT-02** | Invalid submission | Missing or invalid requirement rejected by FastAPI | Empty submission rejected with HTTP `422` (`VALIDATION_FAILED`) | **PASS** |
| **UAT-03** | Correction & resubmission | Staff requests correction → Student resubmits → Revision 1 preserved | `SDRT-2026-000002` moved to `needs_correction`, resubmitted to `under_review` with `2` preserved revisions | **PASS** |
| **UAT-04** | Payment required | Staff verifies test reference & receipt before approval | `SDRT-2026-000003` blocked `approve` with `409 PAYMENT_NOT_VERIFIED` until receipt `verified`, then approved | **PASS** |
| **UAT-05** | Unauthorized action | Student denied staff routes; cross-student access blocked | Student → `/staff/automation/jobs` returned `403`; `TEST-002` → `TEST-001` request & file returned `404` | **PASS** |
| **UAT-06** | Unavailable service | Student cannot submit against inactive service | Deactivated `GOOD_MORAL` → submission blocked (`409`); reactivated cleanly | **PASS** |
| **UAT-07** | Duplicate request prevention | Retrying identical submission does not create duplicate request | Identical `client_submission_key` replay returned `200 OK` (`SDRT-2026-000001`); mutated payload blocked (`409 IDEMPOTENCY_CONFLICT`) | **PASS** |
| **UAT-08** | Status notification | Status transitions generate real in-app notifications | `14` student notifications delivered via outbox worker; mark-read persisted `read_at` | **PASS** |
| **UAT-09** | Aging and escalation | Controlled overdue request triggers alert | Controlled 96h-aged `due_at`/`last_progress_at` on `SDRT-2026-000002` flagged `2` open alert(s) + staff notification | **PASS** |
| **UAT-10** | Daily summary | Scheduled or authorized manual execution produces real counts | Regenerated `2026-11-23` (`Asia/Manila`) snapshot: `pending_total=2`, `completed_today=1` | **PASS** |
| **UAT-11** | Transient failure | Temporary failure logged, retried, and recovered | Verified via `pytest backend/tests/test_week13.py -k "retry or failure"` against `sdrt_test` (`exit=0`, 0 duplicate notifications) | **PASS** |
| **UAT-12** | Permanent failure | Failure recorded, retries stop, staff resolves manually | Job `23` reached `failed_permanently` (`INVALID_CONFIGURATION`), then marked `resolved_manually` by staff | **PASS** |

---

## 2. Chapter 10 Additional Verification Matrix (12 / 12 PASS)

| Criterion | Verification Source | Observed Outcome | Status |
|---|---|---|---|
| **Concurrent staff updates** | `UAT-01` & `backend/tests/test_week13.py` | Stale `expected_row_version` returns `409` with zero partial history | **PASS** |
| **Idempotency mismatch** | `UAT-07` (`scripts/week17_uat.py`) | Same key + altered payload returns `409 IDEMPOTENCY_CONFLICT` | **PASS** |
| **Service publication race** | `backend/tests/test_acceptance_edges.py` & `week14_tests` | Outdated `service_version_id` fails `409`; existing requests remain pinned | **PASS** |
| **Correction clock** | `backend/tests/test_week13.py` | Due time extends once per correction round and updates alert predicates | **PASS** |
| **Cross-version tampering** | `backend/tests/test_acceptance_edges.py` | Foreign requirement, option, or file ID rejected | **PASS** |
| **Historical file cleanup** | `backend/tests/test_week13.py` | Expired staging removed; attached request files preserved & accessible | **PASS** |
| **Payment isolation** | `UAT-04` & `backend/tests/test_week13.py` | Latest revision requires its own verified `payment_reviews` row before approval | **PASS** |
| **Notification deduplication** | `UAT-08`, `UAT-11` & Week 16 scheduler test | Unique `(recipient_user_id, event_key)` prevents duplicate notices on retry | **PASS** |
| **Summary time boundary** | `UAT-10` & `backend/tests/test_week13.py` | `Asia/Manila` date and `17:00` local snapshot boundaries match UTC queries | **PASS** |
| **Worker crash recovery** | Week 16 `scheduler-restart.log` & `recovery-rehearsal.md` | Lease expiry marks attempt `interrupted` (`WORKER_INTERRUPTED`) and resumes work safely | **PASS** |
| **Security & headers** | `UAT-05`, Week 16 protected download check, Nginx headers | CSRF, opaque cookies, `nosniff`, `SAMEORIGIN`, and direct object isolation enforced | **PASS** |
| **Responsive behavior** | `flutter test` (`test/help_page_test.dart`, `visual_system_test.dart`) + Edge captures | `1440x950` desktop and `390x844` / `320px` mobile views render with zero overflow | **PASS** |

---

## 3. Help Content Acceptance (`S11` & `T11`)

* **Student Help (`S11`)**: Verified in `test/help_page_test.dart` and Playwright (`05-student-help-s11-desktop.png`, `06-student-help-s11-mobile.png`). Covers requesting documents, accepted file types (`PDF`/`JPEG`/`PNG`, `5 MiB`), status explanations, payment evidence, corrections, cancellation rules, document claiming, and Registrar support contacts with working search filtering.
* **Staff Help (`T11`)**: Verified in `test/help_page_test.dart` and Playwright (`11-staff-help-t11-desktop.png`, `12-staff-help-t11-mobile.png`). Covers request processing, payment verification, corrections, service draft/publish workflows (`T05`/`T06`), daily summaries, automation failure recovery (`T09`), and technical escalation contacts.
