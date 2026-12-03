# Week 18 Before-and-After Evolution Summary

This directory documents the concrete visual, structural, and functional evolution of **Student Document Request Tracker (SDRT)** from the initial **Week 13 baseline** to the **Week 18 frozen final release**.

---

## Comparison Boards

| File | Before (Week 13 Baseline) | After (Week 18 Final Release) | Engineering Improvements |
|---|---|---|---|
| **BA01_login_before_vs_after.png** | `evidence/week13/screenshots/login-desktop.png` | `screenshots/EV01_final_login_screen.png` | Replaced development disclaimer copy with `University Document Request Portal`, added **Remember me** (30-day session), password visibility toggle, and `Create student account` registration (`A02`). |
| **BA02_student_portal_before_vs_after.png** | `evidence/week13/screenshots/services-desktop.png` | Student Services Catalog (`S02` live capture) | Replaced bare horizontal tab bar and synthetic placeholder hints with responsive `StudentAppShell` navigation sidebar/drawer, interactive service focus cards, Help navigation, and sanitized service copy. |
| **BA03_request_detail_and_review_before_vs_after.png** | `evidence/week13/screenshots/completed-timeline-desktop.png` | `screenshots/EV07_document_processing.png` | Re-architected single-column raw timeline dump into a responsive 2-column workspace (`>=900px`) with `StudentDocumentCard`, `StudentPropertyGrid`, readable local timestamps, `StudentMilestoneStepper`, and inline Staff/Student note composer (`DEF-005`). |
| **BA04_help_and_mobile_before_vs_after.png** | `evidence/week13/screenshots/staff-visual/staff-services-desktop.png` | Staff Service Management (`T04`) & Help (`S11`/`T11`) | Replaced deferred empty service/help surfaces with full Staff Service Draft/Preview/Publish editor (`T04`–`T06`), searchable role-based Student/Staff Help (`S11`/`T11`), responsive 390px mobile drawer, and fixed separator bullets (`•`) on Staff Automation Monitoring (`T09`). |

---

## Key Defect & Polish Resolutions Between Week 13 and Week 18

1. **Usability Redesign (`DEF-005`, Week 15):** Partitioned Request Detail / Review into a two-column split prioritizing registrar workflow actions and document evidence cards.
2. **Copy Sanitization (`DEF-004` & `ISS-003`, Weeks 15–17):** Removed interim academic rubric disclaimers from navigation drawers, registration forms, login subtitles, and seed records.
3. **Role-Specific Help & Routing Fix (`ISS-001` & `ISS-002`, Week 17):** Added `lib/help_page.dart` (`S11`/`T11`) with real-time topic filtering and fixed the `data == null` fallback bug in `lib/main.dart`.
4. **Final Typography & Contract Alignment (Week 18):** Replaced 7 remaining UTF-8 `?` character artifacts with clean bullet separators (`•`) across service and automation views (`lib/main.dart`) and synchronized `docs/api-openapi.json` to all 47 live FastAPI paths.
