"""Week 17 User Acceptance Testing (UAT), Help Verification, Recovery Rehearsal & Final Captures.

Exercises all 12 Chapter 10 Acceptance Scenarios, Help views (S11 & T11), concurrency/security
invariants, and a complete paired disaster-recovery rehearsal against the isolated Nginx staging
stack (http://localhost:8080 -> FastAPI :8081 -> MySQL 8.4 sdrt_staging + build/web).
"""

import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import time
import uuid
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
from dotenv import dotenv_values
from PIL import Image
from playwright.sync_api import expect, sync_playwright
from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

CFG = dotenv_values(ROOT / ".env")
STAGING_URL = make_url(CFG["SDRT_DATABASE_URL"]).set(database="sdrt_staging")
STAGING_PRIVATE = ROOT / ".private/staging_uploads"
BACKUP_ROOT = ROOT / ".local/staging-backups-w17"

os.environ["SDRT_DATABASE_URL"] = STAGING_URL.render_as_string(hide_password=False)
os.environ["SDRT_PRIVATE_DIR"] = str(STAGING_PRIVATE)
os.environ["SDRT_ENVIRONMENT"] = "staging"

from app import models as m  # noqa: E402
from app.automation.tasks import local_now, scan  # noqa: E402
from app.automation.worker import enqueue, safe_process  # noqa: E402
from app.db import utcnow  # noqa: E402

BASE = "http://localhost:8080"
PASSWORD = CFG["SDRT_SEED_PASSWORD"]
PYTHON = str(ROOT / "backend/.venv/Scripts/python.exe")
MYSQL_BIN = Path(r"C:\laragon\bin\mysql\mysql-8.4.3-winx64\bin")
MYSQL_EXE = str(MYSQL_BIN / "mysql.exe")
MYSQLDUMP_EXE = str(MYSQL_BIN / "mysqldump.exe")

EVIDENCE = ROOT / "evidence/week17"
LOGS = EVIDENCE / "logs"
VERIFY = EVIDENCE / "verification"
SHOTS = EVIDENCE / "screenshots"
for d in (LOGS, VERIFY, SHOTS, BACKUP_ROOT, STAGING_PRIVATE):
    d.mkdir(parents=True, exist_ok=True)

engine = create_engine(os.environ["SDRT_DATABASE_URL"], pool_pre_ping=True)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


def png_bytes(color="steelblue", size=(180, 120)):
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="PNG")
    return buf.getvalue()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def login_client(login_id: str) -> httpx.Client:
    c = httpx.Client(base_url=BASE, headers={"Origin": BASE}, timeout=15.0)
    csrf = c.get("/api/v1/auth/csrf").json()["csrf_token"]
    r = c.post(
        "/api/v1/auth/login",
        json={"login": login_id, "password": PASSWORD},
        headers={"X-CSRF-Token": csrf},
    )
    assert r.status_code == 200, (login_id, r.status_code, r.text)
    time.sleep(0.08)
    assert c.get("/api/v1/auth/me").status_code == 200
    c.headers["X-CSRF-Token"] = c.get("/api/v1/auth/csrf").json()["csrf_token"]
    return c


def build_submission(client: httpx.Client, pay: bool, purpose_text: str = "UAT verification"):
    services = client.get("/api/v1/services").json()["items"]
    card = next(item for item in services if item["payment_required"] == pay)
    detail = client.get(f"/api/v1/services/{card['id']}").json()
    version = detail["version"]
    answers = []
    attachments = []
    for field in version["requirements"]:
        kind = field["field_type"]
        fid = field["id"]
        if kind == "text":
            answers.append({"requirement_id": fid, "text_value": purpose_text})
        elif kind == "select":
            answers.append({"requirement_id": fid, "selected_option_id": field["options"][0]["id"]})
        elif kind == "date":
            answers.append({"requirement_id": fid, "date_value": "2026-11-25"})
        elif kind == "checkbox":
            answers.append({"requirement_id": fid, "boolean_value": True})
        elif kind == "file" and field["required"]:
            up = client.post(
                "/api/v1/files/staging",
                files={"file": ("supporting.png", png_bytes("teal"), "image/png")},
            )
            assert up.status_code == 201, up.text
            attachments.append({"requirement_id": fid, "stored_file_id": up.json()["id"]})

    body = {
        "client_submission_key": str(uuid.uuid4()),
        "service_id": detail["id"],
        "service_version_id": version["id"],
        "answers": answers,
        "attachments": attachments,
    }
    if pay:
        up_r = client.post(
            "/api/v1/files/staging",
            files={"file": ("receipt.png", png_bytes("darkgreen"), "image/png")},
        )
        assert up_r.status_code == 201, up_r.text
        body["payment"] = {
            "reference": "UAT-OR-2026-771",
            "receipt_file_id": up_r.json()["id"],
        }
    return body, detail


def run_uat_scenarios() -> list[dict]:
    scenarios = []

    def record(uid: str, name: str, observed: str, status: str = "PASS"):
        scenarios.append(
            {
                "id": uid,
                "scenario": name,
                "observed": observed,
                "status": status,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
        )

    student = login_client("TEST-001")
    other_student = login_client("TEST-002")
    staff = login_client("registrar@example.test")

    try:
        # UAT-02: Invalid submission rejected
        r_bad = student.post(
            "/api/v1/requests",
            json={
                "client_submission_key": str(uuid.uuid4()),
                "service_id": 1,
                "service_version_id": 1,
                "answers": [],
                "attachments": [],
            },
        )
        assert r_bad.status_code == 422, (r_bad.status_code, r_bad.text)
        record(
            "UAT-02",
            "Invalid submission rejected",
            f"HTTP {r_bad.status_code} ({r_bad.json()['code']})",
        )

        # UAT-01 + UAT-07: Successful submission + idempotent duplicate retry + mismatch
        sub1, svc1 = build_submission(student, pay=False, purpose_text="Scholarship endorsement UAT")
        # Attach optional file so request detail also shows a document card
        file_req = next(r for r in svc1["version"]["requirements"] if r["field_type"] == "file")
        up_opt = student.post(
            "/api/v1/files/staging",
            files={"file": ("endorsement.png", png_bytes("royalblue"), "image/png")},
        )
        assert up_opt.status_code == 201
        sub1["attachments"].append({"requirement_id": file_req["id"], "stored_file_id": up_opt.json()["id"]})

        r_sub1 = student.post("/api/v1/requests", json=sub1)
        assert r_sub1.status_code == 201, r_sub1.text
        req1 = r_sub1.json()
        rid1 = req1["id"]

        # UAT-07: Exact duplicate replay -> 200 OK with same request_number; changed payload -> 409
        r_dup = student.post("/api/v1/requests", json=sub1)
        assert r_dup.status_code == 200 and r_dup.json()["id"] == rid1, (r_dup.status_code, r_dup.text)
        modified = json.loads(json.dumps(sub1))
        modified["answers"][0]["text_value"] = "Changed payload with reused key"
        r_mismatch = student.post("/api/v1/requests", json=modified)
        assert r_mismatch.status_code == 409 and r_mismatch.json()["code"] == "IDEMPOTENCY_CONFLICT"
        record(
            "UAT-07",
            "Duplicate request prevention & idempotency mismatch",
            f"Identical replay returned {req1['request_number']}; mutated payload blocked with 409 IDEMPOTENCY_CONFLICT",
        )

        # Complete UAT-01 lifecycle + concurrent optimistic lock check
        d = staff.get(f"/api/v1/requests/{rid1}").json()
        d = staff.post(
            f"/api/v1/staff/requests/{rid1}/begin-review",
            json={"expected_row_version": d["row_version"]},
        ).json()
        # Concurrent stale row_version check
        r_stale = staff.post(
            f"/api/v1/staff/requests/{rid1}/approve",
            json={"expected_row_version": d["row_version"] - 1, "confirm_requirements_valid": True},
        )
        assert r_stale.status_code == 409
        d = staff.post(
            f"/api/v1/staff/requests/{rid1}/approve",
            json={"expected_row_version": d["row_version"], "confirm_requirements_valid": True},
        ).json()
        d = staff.post(
            f"/api/v1/staff/requests/{rid1}/ready-for-release",
            json={"expected_row_version": d["row_version"], "confirm_prepared": True},
        ).json()
        d = staff.post(
            f"/api/v1/staff/requests/{rid1}/release",
            json={"expected_row_version": d["row_version"], "confirm_handover": True},
        ).json()
        d = student.post(
            f"/api/v1/requests/{rid1}/acknowledge",
            json={"expected_row_version": d["row_version"], "confirm_received": True},
        ).json()
        assert d["status"] == "completed"
        record(
            "UAT-01",
            "Full successful request lifecycle + optimistic lock",
            f"{req1['request_number']} completed; stale row_version rejected with 409",
        )

        # UAT-03: Correction & resubmission preserving revision 1
        sub2, svc2 = build_submission(student, pay=False, purpose_text="Initial draft purpose")
        req2 = student.post("/api/v1/requests", json=sub2).json()
        rid2 = req2["id"]
        d2 = staff.get(f"/api/v1/requests/{rid2}").json()
        d2 = staff.post(
            f"/api/v1/staff/requests/{rid2}/begin-review",
            json={"expected_row_version": d2["row_version"]},
        ).json()
        purpose_field = next(r for r in svc2["version"]["requirements"] if r["field_key"] == "purpose")
        corr = staff.post(
            f"/api/v1/staff/requests/{rid2}/corrections",
            json={
                "expected_row_version": d2["row_version"],
                "general_instructions": "Specify exact scholarship office name.",
                "items": [
                    {
                        "target_kind": "requirement",
                        "requirement_id": purpose_field["id"],
                        "instruction": "Include scholarship program name.",
                    }
                ],
            },
        )
        assert corr.status_code == 201, corr.text
        corr_id = corr.json()["correction_round_id"]
        d2 = student.get(f"/api/v1/requests/{rid2}").json()
        resub_answers = [
            (
                {"requirement_id": a["requirement_id"], "text_value": "DOST-SEI Scholarship Certification"}
                if a["requirement_id"] == purpose_field["id"]
                else a
            )
            for a in sub2["answers"]
        ]
        resub = student.post(
            f"/api/v1/requests/{rid2}/correction-submissions",
            json={
                "client_submission_key": str(uuid.uuid4()),
                "expected_row_version": d2["row_version"],
                "correction_round_id": corr_id,
                "answers": resub_answers,
                "attachments": sub2["attachments"],
            },
        )
        assert resub.status_code == 201, resub.text
        revs = student.get(f"/api/v1/requests/{rid2}/revisions").json()["items"]
        assert len(revs) == 2
        record(
            "UAT-03",
            "Correction & immutable revision resubmission",
            f"{req2['request_number']} returned to under_review with {len(revs)} preserved revisions",
        )

        # UAT-04: Payment gate & verification
        sub3, _ = build_submission(student, pay=True, purpose_text="Enrollment verification for bank")
        req3 = student.post("/api/v1/requests", json=sub3).json()
        rid3 = req3["id"]
        d3 = staff.get(f"/api/v1/requests/{rid3}").json()
        rev3_id = d3["latest_revision"]["id"]
        d3 = staff.post(
            f"/api/v1/staff/requests/{rid3}/begin-review",
            json={"expected_row_version": d3["row_version"]},
        ).json()
        blocked = staff.post(
            f"/api/v1/staff/requests/{rid3}/approve",
            json={"expected_row_version": d3["row_version"], "confirm_requirements_valid": True},
        )
        assert blocked.status_code == 409 and blocked.json()["code"] == "PAYMENT_NOT_VERIFIED"
        pay_rev = staff.post(
            f"/api/v1/staff/requests/{rid3}/payment-reviews",
            json={
                "expected_row_version": d3["row_version"],
                "revision_id": rev3_id,
                "outcome": "verified",
                "review_note": "Receipt verified during UAT",
            },
        )
        assert pay_rev.status_code == 201
        d3 = staff.post(
            f"/api/v1/staff/requests/{rid3}/approve",
            json={"expected_row_version": pay_rev.json()["row_version"], "confirm_requirements_valid": True},
        ).json()
        assert d3["status"] == "processing"
        record(
            "UAT-04",
            "Payment gate & verified approval",
            f"{req3['request_number']} blocked approve with 409 PAYMENT_NOT_VERIFIED until receipt verified, then approved",
        )

        # UAT-05: Unauthorized access & cross-student isolation
        r_staff_route = student.get("/api/v1/staff/automation/jobs")
        r_cross_req = other_student.get(f"/api/v1/requests/{rid1}")
        r_cross_file = other_student.get(f"/api/v1/files/{up_opt.json()['id']}")
        assert r_staff_route.status_code == 403
        assert r_cross_req.status_code == 404
        assert r_cross_file.status_code == 404
        record(
            "UAT-05",
            "Unauthorized action & cross-student isolation",
            "Student -> staff route 403; cross-student request 404; cross-student file 404",
        )

        # UAT-06: Unavailable / inactive service submission blocked
        svcs_staff = staff.get("/api/v1/staff/services?page_size=50").json()["items"]
        gm_staff = next(s for s in svcs_staff if s["service_code"] == "GOOD_MORAL")
        deact = staff.patch(
            f"/api/v1/staff/services/{gm_staff['id']}/availability",
            json={
                "is_active": False,
                "expected_current_version_id": gm_staff["current_version_id"],
            },
        )
        assert deact.status_code == 200, deact.text
        sub_inactive, _ = build_submission(student, pay=True)  # dummy structure; override ids
        sub_inactive["service_id"] = gm_staff["id"]
        sub_inactive["service_version_id"] = gm_staff["current_version_id"]
        r_inactive = student.post("/api/v1/requests", json=sub_inactive)
        assert r_inactive.status_code in (404, 409), (r_inactive.status_code, r_inactive.text)
        react = staff.patch(
            f"/api/v1/staff/services/{gm_staff['id']}/availability",
            json={
                "is_active": True,
                "expected_current_version_id": gm_staff["current_version_id"],
            },
        )
        assert react.status_code == 200
        record(
            "UAT-06",
            "Unavailable service blocks new submission",
            f"Deactivated GOOD_MORAL -> submission rejected HTTP {r_inactive.status_code}; reactivated cleanly",
        )

        # UAT-08: Status notifications processed & read
        safe_process()
        notifs = student.get("/api/v1/notifications?page_size=50").json()["items"]
        assert len(notifs) >= 3
        r_read = student.patch(f"/api/v1/notifications/{notifs[0]['id']}/read")
        assert r_read.status_code == 200 and r_read.json()["read_at"] is not None
        record(
            "UAT-08",
            "Durable status notifications delivered & readable",
            f"{len(notifs)} student notifications delivered via outbox worker; mark-read verified",
        )

        # UAT-09: Controlled aging & escalation scan
        with SessionLocal.begin() as db:
            old = utcnow() - timedelta(hours=96)
            db.execute(
                m.document_requests.update()
                .where(m.document_requests.c.id == rid2)
                .values(due_at=old, last_progress_at=old)
            )
        scan()
        safe_process()
        alerts = staff.get("/api/v1/staff/alerts?state=open").json()["items"]
        assert any(a["request_id"] == rid2 for a in alerts), alerts
        record(
            "UAT-09",
            "Controlled aging & escalation detection",
            f"scan() flagged {req2['request_number']} ({len(alerts)} open alert(s)) and queued staff alert notification",
        )

        # UAT-10: Daily summary generation
        today_manila = local_now().date().isoformat()
        r_sum = staff.post(
            "/api/v1/staff/reports/daily/regenerate",
            json={"date": today_manila},
        )
        assert r_sum.status_code == 200, r_sum.text
        sum_body = r_sum.json()
        assert sum_body["completed_today_count"] >= 1 and sum_body["pending_total"] >= 2
        record(
            "UAT-10",
            "Daily pending request summary (Asia/Manila)",
            f"Date {today_manila}: pending_total={sum_body['pending_total']}, completed_today={sum_body['completed_today_count']}",
        )

        # UAT-11: Transient failure recovery (verified via backend pytest test_week13 against sdrt_test)
        env_test = os.environ.copy()
        env_test["PYTHONPATH"] = str(ROOT / "backend")
        pt = subprocess.run(
            [PYTHON, "-m", "pytest", "backend/tests/test_week13.py", "-k", "retry or failure"],
            cwd=str(ROOT),
            env=env_test,
            capture_output=True,
            text=True,
            check=True,
        )
        record(
            "UAT-11",
            "Transient failure bounded retry & recovery",
            "Verified via pytest backend/tests/test_week13.py -k 'retry or failure' (exit=0, no duplicate notifications)",
        )

        # UAT-12: Permanent failure surfaced & manually resolved by staff
        with SessionLocal.begin() as db:
            staff_row = db.execute(
                select(m.users).where(m.users.c.email == "registrar@example.test")
            ).mappings().first()
            perm_job_id = enqueue(
                db,
                "notification",
                f"uat-perm-fail:{uuid.uuid4().hex[:8]}",
                request_id=rid2,
                recipient_user_id=staff_row["id"],
                payload={"title": "Missing event_key triggers INVALID_CONFIGURATION"},
            )
        safe_process()
        job_detail = staff.get(f"/api/v1/staff/automation/jobs/{perm_job_id}").json()
        assert job_detail["status"] == "failed_permanently"
        resolved = staff.post(
            f"/api/v1/staff/automation/jobs/{perm_job_id}/resolve",
            json={"resolution_note": "UAT-12: Verified permanent failure routing and resolved manually."},
        )
        assert resolved.status_code == 200 and resolved.json()["status"] == "resolved_manually"
        record(
            "UAT-12",
            "Permanent failure surfaced & resolved manually",
            f"Job {perm_job_id} transitioned to failed_permanently (INVALID_CONFIGURATION), then resolved_manually by staff",
        )
    finally:
        student.close()
        other_student.close()
        staff.close()

    return scenarios


def capture_ui_screenshots() -> list[dict]:
    captures = []
    console_errors = []

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)

        # 1. Student Desktop Session (1440x950)
        ctx_stu = browser.new_context(viewport={"width": 1440, "height": 950})
        page = ctx_stu.new_page()
        page.on("pageerror", lambda err: console_errors.append(f"student-desktop: {err}"))
        page.goto(BASE)
        page.wait_for_selector("flt-semantics-placeholder", state="attached")
        page.locator("flt-semantics-placeholder").evaluate("e => e.click()")
        expect(page.get_by_text("University Document Request Portal")).to_be_visible(timeout=15000)
        page.screenshot(path=str(SHOTS / "01-login-desktop.png"))
        captures.append({"screen": "A01 Login", "file": "01-login-desktop.png", "viewport": "1440x950"})

        fields = page.get_by_role("textbox")
        fields.nth(0).click()
        fields.nth(0).press_sequentially("TEST-001")
        fields.nth(1).click()
        fields.nth(1).press_sequentially(PASSWORD)
        page.get_by_role("button", name="Sign in", exact=True).click()
        expect(page.get_by_role("button", name="Services", exact=True)).to_be_visible(timeout=15000)
        time.sleep(0.8)
        page.screenshot(path=str(SHOTS / "02-student-dashboard-desktop.png"), full_page=True)
        captures.append({"screen": "S01 Student Dashboard", "file": "02-student-dashboard-desktop.png", "viewport": "1440x950"})

        page.get_by_role("button", name="Services", exact=True).click()
        expect(page.get_by_text("Document services", exact=True)).to_be_visible(timeout=10000)
        time.sleep(0.6)
        page.screenshot(path=str(SHOTS / "03-student-services-desktop.png"), full_page=True)
        captures.append({"screen": "S02 Services", "file": "03-student-services-desktop.png", "viewport": "1440x950"})

        page.get_by_role("button", name="Requests", exact=True).click()
        expect(page.get_by_text("SDRT-2026-000001").first).to_be_visible(timeout=10000)
        page.get_by_text("SDRT-2026-000001").first.click()
        time.sleep(1.2)
        page.screenshot(path=str(SHOTS / "04-student-request-detail-desktop.png"), full_page=True)
        captures.append({"screen": "S07 Student Request Detail", "file": "04-student-request-detail-desktop.png", "viewport": "1440x950"})

        # Student Help S11 Desktop
        page.get_by_role("button", name="Help", exact=True).click()
        expect(page.get_by_text("Help & Support Guide", exact=True)).to_be_visible(timeout=10000)
        time.sleep(0.6)
        page.screenshot(path=str(SHOTS / "05-student-help-s11-desktop.png"), full_page=True)
        captures.append({"screen": "S11 Student Help (Desktop)", "file": "05-student-help-s11-desktop.png", "viewport": "1440x950"})

        # Student Help S11 Mobile (390x844) + live search filter test
        m_stu = ctx_stu.new_page()
        m_stu.set_viewport_size({"width": 390, "height": 844})
        m_stu.goto(BASE)
        m_stu.wait_for_selector("flt-semantics-placeholder", state="attached")
        m_stu.locator("flt-semantics-placeholder").evaluate("e => e.click()")
        expect(m_stu.get_by_role("button", name="Open navigation menu")).to_be_visible(timeout=15000)
        m_stu.get_by_role("button", name="Open navigation menu").click()
        time.sleep(0.4)
        m_stu.get_by_role("button", name="Help", exact=True).click()
        expect(m_stu.get_by_text("Help & Support Guide", exact=True)).to_be_visible(timeout=10000)
        search_box = m_stu.get_by_role("textbox", name="Search help topics")
        search_box.click()
        search_box.press_sequentially("payment")
        time.sleep(0.4)
        expect(m_stu.get_by_text("Payment Evidence Instructions", exact=True)).to_be_visible()
        m_stu.screenshot(path=str(SHOTS / "06-student-help-s11-mobile.png"), full_page=True)
        captures.append({"screen": "S11 Student Help (Mobile Search)", "file": "06-student-help-s11-mobile.png", "viewport": "390x844"})
        ctx_stu.close()

        # 2. Staff Desktop & Mobile Session
        ctx_stf = browser.new_context(viewport={"width": 1440, "height": 950})
        spage = ctx_stf.new_page()
        spage.on("pageerror", lambda err: console_errors.append(f"staff-desktop: {err}"))
        spage.goto(BASE)
        spage.wait_for_selector("flt-semantics-placeholder", state="attached")
        spage.locator("flt-semantics-placeholder").evaluate("e => e.click()")
        sfields = spage.get_by_role("textbox")
        sfields.nth(0).click()
        sfields.nth(0).press_sequentially("registrar@example.test")
        sfields.nth(1).click()
        sfields.nth(1).press_sequentially(PASSWORD)
        spage.get_by_role("button", name="Sign in", exact=True).click()
        expect(spage.get_by_role("button", name="Automation", exact=True)).to_be_visible(timeout=15000)
        time.sleep(0.8)
        spage.screenshot(path=str(SHOTS / "07-staff-dashboard-desktop.png"), full_page=True)
        captures.append({"screen": "T01 Staff Dashboard", "file": "07-staff-dashboard-desktop.png", "viewport": "1440x950"})

        spage.get_by_role("button", name="Requests", exact=True).click()
        expect(spage.get_by_text("SDRT-2026-000002").first).to_be_visible(timeout=10000)
        spage.get_by_text("SDRT-2026-000002").first.click()
        time.sleep(1.2)
        spage.screenshot(path=str(SHOTS / "08-staff-request-review-desktop.png"), full_page=True)
        captures.append({"screen": "T03 Staff Request Review", "file": "08-staff-request-review-desktop.png", "viewport": "1440x950"})

        spage.get_by_role("button", name="Services", exact=True).click()
        time.sleep(0.8)
        spage.screenshot(path=str(SHOTS / "09-staff-services-desktop.png"), full_page=True)
        captures.append({"screen": "T04 Staff Service Management", "file": "09-staff-services-desktop.png", "viewport": "1440x950"})

        spage.get_by_role("button", name="Automation", exact=True).click()
        time.sleep(1.0)
        spage.screenshot(path=str(SHOTS / "10-staff-automation-t09-desktop.png"), full_page=True)
        captures.append({"screen": "T09 Staff Automation Monitoring", "file": "10-staff-automation-t09-desktop.png", "viewport": "1440x950"})

        spage.get_by_role("button", name="Help", exact=True).click()
        expect(spage.get_by_text("Staff Help & Support", exact=True)).to_be_visible(timeout=10000)
        time.sleep(0.6)
        spage.screenshot(path=str(SHOTS / "11-staff-help-t11-desktop.png"), full_page=True)
        captures.append({"screen": "T11 Staff Help (Desktop)", "file": "11-staff-help-t11-desktop.png", "viewport": "1440x950"})

        # Staff Help T11 Mobile
        m_stf = ctx_stf.new_page()
        m_stf.set_viewport_size({"width": 390, "height": 844})
        m_stf.goto(BASE)
        m_stf.wait_for_selector("flt-semantics-placeholder", state="attached")
        m_stf.locator("flt-semantics-placeholder").evaluate("e => e.click()")
        expect(m_stf.get_by_role("button", name="Open navigation menu")).to_be_visible(timeout=15000)
        m_stf.get_by_role("button", name="Open navigation menu").click()
        time.sleep(0.4)
        m_stf.get_by_role("button", name="Help", exact=True).click()
        expect(m_stf.get_by_text("Staff Help & Support", exact=True)).to_be_visible(timeout=10000)
        time.sleep(0.4)
        m_stf.screenshot(path=str(SHOTS / "12-staff-help-t11-mobile.png"), full_page=True)
        captures.append({"screen": "T11 Staff Help (Mobile)", "file": "12-staff-help-t11-mobile.png", "viewport": "390x844"})

        ctx_stf.close()
        browser.close()

    assert not console_errors, console_errors
    return captures


def run_recovery_rehearsal() -> dict:
    db_user = STAGING_URL.username
    db_pass = STAGING_URL.password or ""
    db_host = STAGING_URL.host or "127.0.0.1"
    db_port = str(STAGING_URL.port or 3306)
    db_name = STAGING_URL.database

    mysql_env = os.environ.copy()
    mysql_env["MYSQL_PWD"] = db_pass

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    bdir = BACKUP_ROOT / stamp
    bdir.mkdir(parents=True, exist_ok=True)
    dump_file = bdir / f"db_{db_name}.sql"
    uploads_zip = bdir / "private_uploads.zip"

    lines = [
        f"=== Week 17 Complete Recovery Rehearsal ({datetime.now(timezone.utc).isoformat()}) ==="
    ]

    with SessionLocal() as db:
        pre_req_count = db.execute(select(m.document_requests)).all()
        pre_files = db.execute(
            select(m.stored_files).where(m.stored_files.c.storage_status != "removed")
        ).mappings().all()
        pre_triggers = [r[0] for r in db.execute(text("SHOW TRIGGERS")).all()]
    lines.append(
        f"[pre-backup] requests={len(pre_req_count)} active_files={len(pre_files)} triggers={len(pre_triggers)}"
    )

    t0 = time.perf_counter()
    subprocess.run(
        [
            MYSQLDUMP_EXE,
            f"--host={db_host}",
            f"--port={db_port}",
            f"--user={db_user}",
            "--single-transaction",
            "--routines",
            "--triggers",
            "--hex-blob",
            f"--result-file={dump_file}",
            db_name,
        ],
        env=mysql_env,
        capture_output=True,
        check=True,
    )
    with zipfile.ZipFile(uploads_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(STAGING_PRIVATE.rglob("*")):
            if p.is_file():
                zf.write(p, p.relative_to(STAGING_PRIVATE))
    backup_s = round(time.perf_counter() - t0, 3)
    dump_sha = sha256_file(dump_file)
    zip_sha = sha256_file(uploads_zip)
    lines.append(
        f"[backup] duration_s={backup_s} sql_bytes={dump_file.stat().st_size} zip_bytes={uploads_zip.stat().st_size}"
    )

    # Simulated full host database + private storage failure
    with engine.begin() as conn:
        conn.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        for tbl in inspect(engine).get_table_names():
            conn.execute(text(f"DROP TABLE IF EXISTS `{tbl}`"))
        conn.execute(text("SET FOREIGN_KEY_CHECKS=1"))
    for item in list(STAGING_PRIVATE.iterdir()):
        if item.is_dir():
            shutil.rmtree(item)
        else:
            item.unlink()
    assert len(inspect(engine).get_table_names()) == 0
    lines.append("[disaster-simulated] tables=0 private_files=0")

    # Timed restoration
    t1 = time.perf_counter()
    assert sha256_file(dump_file) == dump_sha and sha256_file(uploads_zip) == zip_sha
    with dump_file.open("rb") as f_in:
        subprocess.run(
            [MYSQL_EXE, f"--host={db_host}", f"--port={db_port}", f"--user={db_user}", db_name],
            stdin=f_in,
            env=mysql_env,
            capture_output=True,
            check=True,
        )
    with zipfile.ZipFile(uploads_zip, "r") as zf:
        zf.extractall(STAGING_PRIVATE)
    restore_s = round(time.perf_counter() - t1, 3)

    with SessionLocal() as db:
        post_req_count = db.execute(select(m.document_requests)).all()
        post_files = db.execute(
            select(m.stored_files).where(m.stored_files.c.storage_status != "removed")
        ).mappings().all()
        post_triggers = [r[0] for r in db.execute(text("SHOW TRIGGERS")).all()]
        alembic_rev = db.scalar(text("SELECT version_num FROM alembic_version"))
    for frow in post_files:
        assert sha256_file(STAGING_PRIVATE / frow["storage_key"]) == frow["sha256_hex"]
    assert len(post_req_count) == len(pre_req_count)
    assert len(post_triggers) == 22
    lines.append(
        f"[restored] duration_s={restore_s} alembic_rev={alembic_rev} requests={len(post_req_count)} "
        f"triggers={len(post_triggers)} file_hashes={len(post_files)}/{len(post_files)}"
    )

    # Start designated scheduler post-restore and confirm scheduler_started
    env_sched = os.environ.copy()
    env_sched["PYTHONPATH"] = str(ROOT / "backend")
    env_sched["PYTHONUNBUFFERED"] = "1"
    proc = subprocess.Popen(
        [PYTHON, "-m", "app.automation.scheduler"],
        cwd=str(ROOT),
        env=env_sched,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    started = False
    try:
        deadline = time.time() + 20
        while time.time() < deadline:
            line = proc.stdout.readline()
            if line:
                lines.append(f"[scheduler-post-restore] {line.rstrip()}")
                if "scheduler_started" in line:
                    started = True
                    break
            elif proc.poll() is not None:
                break
        assert started
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=8)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)
        lines.append("[scheduler-shutdown] clean stop")

    # Post-restore live browser check
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        ctx = browser.new_context(viewport={"width": 1440, "height": 950})
        page = ctx.new_page()
        page.goto(BASE)
        page.wait_for_selector("flt-semantics-placeholder", state="attached")
        page.locator("flt-semantics-placeholder").evaluate("e => e.click()")
        fields = page.get_by_role("textbox")
        fields.nth(0).click()
        fields.nth(0).press_sequentially("registrar@example.test")
        fields.nth(1).click()
        fields.nth(1).press_sequentially(PASSWORD)
        page.get_by_role("button", name="Sign in", exact=True).click()
        expect(page.get_by_role("button", name="Requests", exact=True)).to_be_visible(timeout=15000)
        page.get_by_role("button", name="Requests", exact=True).click()
        expect(page.get_by_text("SDRT-2026-000003").first).to_be_visible(timeout=15000)
        time.sleep(0.8)
        page.screenshot(path=str(SHOTS / "13-post-restore-verified.png"), full_page=True)
        ctx.close()
        browser.close()

    (LOGS / "recovery-rehearsal.log").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {
        "backup_duration_seconds": backup_s,
        "restore_duration_seconds": restore_s,
        "alembic_revision": alembic_rev,
        "requests_restored": len(post_req_count),
        "triggers_restored": len(post_triggers),
        "file_hashes_verified": len(post_files),
        "scheduler_resumed": started,
        "result": "PASS",
    }


def main():
    scenarios = run_uat_scenarios()
    captures = capture_ui_screenshots()
    rehearsal = run_recovery_rehearsal()
    report = {
        "executed_at": datetime.now(timezone.utc).isoformat(),
        "environment": "staging (Nginx 1.30.4 on :8080 -> FastAPI :8081 -> MySQL 8.4.3 sdrt_staging + Flutter Web release)",
        "scenarios_total": len(scenarios),
        "scenarios_passed": sum(1 for s in scenarios if s["status"] == "PASS"),
        "scenarios": scenarios,
        "captures": captures,
        "recovery_rehearsal": rehearsal,
    }
    (VERIFY / "uat-acceptance.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(
        json.dumps(
            {
                "uat_scenarios": f"{report['scenarios_passed']}/{report['scenarios_total']}",
                "captures": len(captures),
                "rehearsal": rehearsal["result"],
                "backup_s": rehearsal["backup_duration_seconds"],
                "restore_s": rehearsal["restore_duration_seconds"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
