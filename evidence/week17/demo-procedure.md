# Week 17 Reproducible Demonstration Procedure

**Project**: Student Document Request Tracker (SDRT)  
**Target Stack**: Laragon MySQL 8.4.3 (`sdrt_staging`), FastAPI (`127.0.0.1:8081`), Nginx `1.30.4` (`http://localhost:8080`), APScheduler worker, Flutter Web release (`build/web`)

---

## 1. Pre-Flight Setup Checklist

1. **Start MySQL 8.4.3** and ensure trigger creation is enabled:
   ```powershell
   & "C:\laragon\bin\mysql\mysql-8.4.3-winx64\bin\mysql.exe" -u root -e "SET GLOBAL log_bin_trust_function_creators = 1;"
   ```
2. **Verify Release Bundle & Tests**:
   ```powershell
   flutter analyze
   flutter test
   flutter build web --release --no-wasm-dry-run
   $env:PYTHONPATH = 'backend'
   & backend/.venv/Scripts/python.exe -m pytest backend/tests backend/week14_tests
   ```
3. **Start Staging Services** (3 terminals):
   - **Terminal 1 (FastAPI API on `:8081`)**:
     ```powershell
     $env:PYTHONPATH = 'backend'
     & backend/.venv/Scripts/python.exe .local/run_staging_api.py
     ```
   - **Terminal 2 (Nginx Reverse Proxy on `:8080`)**:
     ```powershell
     & "C:\laragon\bin\nginx\nginx-1.30.4\nginx.exe" -p "C:\laragon\bin\nginx\nginx-1.30.4" -c "c:\Users\charl\Projects\Flutter\Student Document Request Tracker\student_document_request_tracker\.local\nginx-staging\nginx.conf" -g "daemon off;"
     ```
   - **Terminal 3 (Designated Scheduler)**:
     ```powershell
     $env:PYTHONPATH = 'backend'
     # Set SDRT_DATABASE_URL to sdrt_staging if demonstrating staging
     & backend/.venv/Scripts/python.exe -m app.automation.scheduler
     ```

---

## 2. Live Walkthrough Script

### Part A — Student Portal (`TEST-001`)
1. Open `http://localhost:8080` (`A01` Login). Sign in with `TEST-001` and the configured `SDRT_SEED_PASSWORD`.
2. **Dashboard (`S01`)**: Show active/completed counts and recent requests.
3. **Services (`S02`–`S03`)**: Inspect *Certificate of Good Moral* (no fee) and *Certificate of Enrollment* (PHP 50.00 fee, receipt required).
4. **Create Request (`S04`–`S05`)**: Submit a request with dynamic fields + PNG/PDF attachment (and receipt for fee-based service) to receive a tracking number (`SDRT-2026-XXXXXX`).
5. **Student Help (`S11`)**: Open **Help** in the sidebar; search `"payment"` or `"cancel"` to demonstrate real-time filtering and responsive mobile drawer layout.

### Part B — Registrar Staff Console (`registrar@example.test`)
1. Sign out and sign in as `registrar@example.test`.
2. **Requests Queue & Review (`T02`–`T03`)**:
   - Open a submitted request and click **Begin Review** (`submitted` → `under_review`).
   - Demonstrate **Request Correction** (`needs_correction`), then show how student resubmission creates Revision 2 while preserving Revision 1.
   - For fee-based requests, demonstrate that **Approve** is blocked until **Payment Review** is recorded as **Verified**.
   - Progress through **Approve** (`processing`) → **Ready for Release** → **Release**, then switch to Student to **Acknowledge Receipt** (`completed`).
3. **Service Management (`T04`–`T06`)**: Open **Services**, show draft editor and preview (`T06`), and explain MySQL immutability on published versions.
4. **Automation Monitoring (`T09`) & Staff Help (`T11`)**:
   - Open **Automation** to show daily pending summary, open aging alerts, scheduler run history, and manual resolution controls for `failed_permanently` jobs.
   - Open **Help** to display `T11` Staff procedural guides.

### Part C — Automated Rehearsal Verification
Run the reproducible full UAT & recovery suite at any time:
```powershell
& backend/.venv/Scripts/python.exe scripts/week17_uat.py
```
