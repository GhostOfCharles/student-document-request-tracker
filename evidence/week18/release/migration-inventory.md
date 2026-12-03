# Database & Migration Inventory — Student Document Request Tracker (v1.0.0)

**Engine:** MySQL 8.4.3 (`InnoDB`, `utf8mb4`)  
**ORM / Migration Tool:** SQLAlchemy 2.0.55 + PyMySQL 1.2.3 + Alembic 1.20.1  
**Current Revision:** `0002_published_children` (`head`)  
**Total Tables:** `24` (`23` permanent business entities in `backend/app/models.py` + `alembic_version`)  
**Total Triggers:** `22` immutability triggers active across `sdrt` and `sdrt_staging`

---

## 1. Alembic Migration History

| Revision ID | Down Revision | Source File | Purpose |
|---|---|---|---|
| `0001_week13` | `None` | `backend/migrations/versions/0001_week13.py` (`schema_week13.py`) | Creates all 23 foundational InnoDB `utf8mb4` tables, foreign keys, `CHECK` constraints, unique keys, and 20 immutability `BEFORE UPDATE` / `BEFORE DELETE` triggers across 7 historical tables and 3 published service definition tables. |
| `0002_published_children` | `0001_week13` | `backend/migrations/versions/0002_pin_published_children.py` | Adds 2 `BEFORE INSERT` triggers (`immutable_published_requirement_insert`, `immutable_published_option_insert`) preventing new requirement fields or options from being inserted into an already-published `document_service_versions` record. |

---

## 2. Database Tables (`backend/app/models.py`)

| # | Table Name | Purpose |
|---|---|---|
| 1 | `users` | Student and registrar staff identities, Argon2id password hashes, `can_manage_services`, and `must_change_password` flags |
| 2 | `auth_sessions` | Server-managed opaque session hashes (`SHA-256`), `remember_me`, expiry, and revocation timestamps |
| 3 | `document_services` | Stable service identities (`service_code`, `is_active`, `current_version_id` pointer) |
| 4 | `document_service_versions` | Draft and immutable published service configurations, fees, instructions, and optimistic `row_version` |
| 5 | `service_requirements` | Dynamic form fields (`text`, `select`, `date`, `checkbox`, `file`) and validation constraints per service version |
| 6 | `requirement_options` | Select field dropdown choices linked to `service_requirements` |
| 7 | `document_requests` | Core tracked requests (`request_number`, current `status`, pinned `service_version_id`, `row_version`, due timestamps) |
| 8 | `request_revisions` | Immutable submission snapshots (`client_submission_key`, canonical `submission_payload_hash`, revision numbers) |
| 9 | `request_field_values` | Typed submitted field values (`text`, `option_id`, `date`, `boolean`) pinned to each revision |
| 10 | `stored_files` | Private uploaded file metadata (`storage_key`, MIME type, byte length, `sha256_hex`, `storage_status`) |
| 11 | `request_attachments` | Links uploaded files to request revisions and requirement slots or manual payment receipts |
| 12 | `payment_reviews` | Revision-scoped manual verification outcomes (`verified` / `rejected`) recorded by registrar staff |
| 13 | `correction_rounds` | Multi-point correction requests opened by staff (`general_instructions`, resolution state) |
| 14 | `correction_items` | Specific target requirements or payment evidence flagged for student correction |
| 15 | `request_status_history` | Append-only audit trail of every workflow status transition and actor role |
| 16 | `request_notes` | Append-only request comments scoped by visibility (`staff_only` or `student_visible`) |
| 17 | `notifications` | In-app notifications deduplicated via `(recipient_user_id, event_key)` |
| 18 | `automation_runs` | Execution logs for APScheduler periodic and scheduled runs |
| 19 | `automation_jobs` | Durable outbox/automation tasks (`pending`, `running`, `succeeded`, `failed_permanently`, `resolved_manually`) |
| 20 | `automation_attempts` | Lease-based (`120s`) execution attempts with outcomes (`running`, `succeeded`, `failed_transient`, `interrupted`, `failed_permanent`) |
| 21 | `request_alerts` | Active/resolved aging and escalation alerts triggered by overdue scans |
| 22 | `daily_request_summaries` | Persistent `Asia/Manila` `17:00` daily pending & status snapshot counts |
| 23 | `audit_logs` | Sanitized append-only security and workflow event log |
| 24 | `alembic_version` | Alembic schema version tracking (`0002_published_children`) |

---

## 3. MySQL Immutability Triggers (`22` Total)

* **Append-only historical evidence (`14` triggers, `BEFORE UPDATE` & `BEFORE DELETE`):** `request_revisions`, `request_field_values`, `request_attachments`, `payment_reviews`, `request_status_history`, `request_notes`, `audit_logs`.
* **Published service version protection (`8` triggers):**
  * `immutable_published_version_update` / `delete` on `document_service_versions`
  * `immutable_published_requirement_insert` / `update` / `delete` on `service_requirements`
  * `immutable_published_option_insert` / `update` / `delete` on `requirement_options`
* *Operational prerequisite:* Enable `SET GLOBAL log_bin_trust_function_creators = 1;` before running migrations when MySQL binary logging is active.
