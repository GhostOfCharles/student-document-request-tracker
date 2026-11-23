# Week 17 Disaster Recovery Rehearsal Report

**Date**: 23 November 2026  
**Target**: Isolated Staging Stack (`sdrt_staging` MySQL 8.4.3 + `.private/staging_uploads`)  
**Verbatim Log**: [logs/recovery-rehearsal.log](logs/recovery-rehearsal.log)  
**Post-Restore UI Proof**: [screenshots/13-post-restore-verified.png](screenshots/13-post-restore-verified.png)

---

## 1. Rehearsal Objective

Validate the Section 13 paired backup and restoration runbook (`deploy/README.md` / `deploy/backup.sh`) under simulated total host data loss, measuring actual backup/restore durations and confirming database triggers, uploaded evidence SHA-256 hashes, scheduler startup locking, and live UI availability post-recovery.

---

## 2. Measured Execution Timeline

| Step | Action | Measured Outcome |
|---|---|---|
| **1. Pre-Backup Baseline** | Inventory `sdrt_staging` & `.private/staging_uploads` | `3` requests (`SDRT-2026-000001`..`000003`), `5` active stored files, `22` triggers |
| **2. Paired Backup** | `mysqldump --single-transaction --routines --triggers --hex-blob` + `private_uploads.zip` | **Duration: `0.828s`** (`97,645` bytes SQL dump, `1,608` bytes uploads zip) |
| **3. Disaster Simulation** | Dropped all `24` tables in `sdrt_staging` and wiped `.private/staging_uploads` | `0` tables remaining, `0` private files remaining |
| **4. Paired Restore** | Verified archive SHA-256 checksums, restored SQL via `mysql.exe`, extracted uploads zip | **Duration: `4.876s`**; Alembic rev `0002_published_children` |
| **5. Integrity Checks** | Verified triggers, row counts, and SHA-256 hashes of all restored private files | `3/3` requests restored, `22/22` triggers active, `5/5` file SHA-256 hashes matched |
| **6. Scheduler Resumption** | Started `python -m app.automation.scheduler` post-restore | Acquired `GET_LOCK`, ran `scan_completed` (`3` records), logged `scheduler_started`, stopped cleanly |
| **7. Live UI Smoke** | Signed into `http://localhost:8080` as `registrar@example.test` via Playwright Edge | Request queue rendered all `3` restored requests (`13-post-restore-verified.png`) |
