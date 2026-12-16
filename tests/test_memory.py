"""
Tests for KiranaGuard: multi-device Gmail auth, permissions, Terms & Conditions, and Geniffy memory.
"""

import os
import uuid
import pytest
from fastapi.testclient import TestClient

from src.server import auth
from src.server.app import app, _evaluate_credit_from_memory, _evaluate_supplier_from_memory
from src.memory import memory


@pytest.fixture()
def isolated_db(tmp_path, monkeypatch):
    db_file = tmp_path / "test_kg.db"
    monkeypatch.setattr(auth, "DB_PATH", db_file)
    auth.init_db()
    return db_file


def test_registration_requires_gmail_permission_and_terms(isolated_db):
    client = TestClient(app)

    res_no_terms = client.post(
        "/api/auth/register",
        json={
            "full_name": "Sayan Kundu",
            "gmail": "sayan.test@gmail.com",
            "password": "Password123!",
            "grant_gmail_permission": True,
            "accept_terms": False,
        },
    )
    assert res_no_terms.status_code == 400
    assert "Terms" in res_no_terms.json()["detail"]

    res_no_perm = client.post(
        "/api/auth/register",
        json={
            "full_name": "Sayan Kundu",
            "gmail": "sayan.test@gmail.com",
            "password": "Password123!",
            "grant_gmail_permission": False,
            "accept_terms": True,
        },
    )
    assert res_no_perm.status_code == 400
    assert "Gmail access permission" in res_no_perm.json()["detail"]


def test_simultaneous_multi_device_and_owner_gmail_permissions(isolated_db):
    # Unauthenticated credit check is blocked
    anon = TestClient(app)
    assert anon.get("/").status_code == 200
    assert anon.post(
        "/api/credit/check",
        json={"customer_name": "Ramesh", "amount_inr": 2500, "use_memory": False},
    ).status_code == 401

    # Owner signs up on Device 1
    dev1 = TestClient(app)
    reg = dev1.post(
        "/api/auth/register",
        json={
            "full_name": "Sayan Kundu",
            "gmail": "owner.sayan@gmail.com",
            "password": "StrongPassword99",
            "shop_id": "sharma_kirana",
            "grant_gmail_permission": True,
            "accept_terms": True,
            "device_name": "Counter PC",
        },
    )
    assert reg.status_code == 200
    assert reg.json()["user"]["role"] == "owner"
    assert reg.json()["user"]["permission_status"] == "approved"

    # Same user logs in simultaneously on Device 2 (Phone)
    dev2 = TestClient(app)
    login2 = dev2.post(
        "/api/auth/login",
        json={
            "gmail": "owner.sayan@gmail.com",
            "password": "StrongPassword99",
            "device_name": "Phone Browser",
        },
    )
    assert login2.status_code == 200

    # Both devices can work at the same time
    r1 = dev1.post(
        "/api/credit/check",
        json={"customer_name": "Ramesh", "amount_inr": 2500, "use_memory": False},
    )
    r2 = dev2.post(
        "/api/credit/check",
        json={"customer_name": "Ramesh", "amount_inr": 2500, "use_memory": False},
    )
    assert r1.status_code == 200 and r2.status_code == 200
    assert r1.json()["evaluation"]["decision"] == "APPROVE (STATELESS)"

    # Verify 2 active sessions exist simultaneously
    me = dev1.get("/api/auth/me").json()
    assert len(me["sessions"]) == 2

    # New staff user signs up to join the same shop -> starts pending until owner grants Gmail access
    staff_client = TestClient(app)
    staff_reg = staff_client.post(
        "/api/auth/register",
        json={
            "full_name": "Raju Helper",
            "gmail": "raju.helper@gmail.com",
            "password": "StaffPassword99",
            "shop_id": "sharma_kirana",
            "grant_gmail_permission": True,
            "accept_terms": True,
            "device_name": "Helper Phone",
        },
    )
    assert staff_reg.status_code == 200
    assert staff_reg.json()["user"]["permission_status"] == "pending"

    # Staff is blocked until owner grants permission
    blocked = staff_client.post(
        "/api/credit/check",
        json={"customer_name": "Ramesh", "amount_inr": 500, "use_memory": False},
    )
    assert blocked.status_code == 403

    # Owner grants read_only Gmail permission to staff
    perm = dev1.post(
        "/api/auth/permissions",
        json={"target_gmail": "raju.helper@gmail.com", "permission_status": "read_only"},
    )
    assert perm.status_code == 200
    assert perm.json()["updated_user"]["permission_status"] == "read_only"

    # Staff can now read/check credit, but cannot write/log outcomes while read_only
    allowed_read = staff_client.post(
        "/api/credit/check",
        json={"customer_name": "Ramesh", "amount_inr": 500, "use_memory": False},
    )
    assert allowed_read.status_code == 200
    blocked_write = staff_client.post(
        "/api/log",
        json={"category": "credit", "entity_name": "Ramesh", "outcome_text": "Paid on time"},
    )
    assert blocked_write.status_code == 403


def test_https_security_headers_and_secure_cookie(isolated_db):
    client = TestClient(app)
    res = client.get("/", headers={"X-Forwarded-Proto": "https"})
    assert res.status_code == 200
    assert res.headers["x-content-type-options"] == "nosniff"
    assert res.headers["x-frame-options"] == "DENY"
    assert "max-age=31536000" in res.headers["strict-transport-security"]

    reg = client.post(
        "/api/auth/register",
        headers={"X-Forwarded-Proto": "https"},
        json={
            "full_name": "HTTPS Test",
            "gmail": "https.test@gmail.com",
            "password": "Password123!",
            "grant_gmail_permission": True,
            "accept_terms": True,
        },
    )
    assert reg.status_code == 200
    assert "; Secure" in reg.headers.get("set-cookie", "")


def test_static_files_and_favicon_no_404(isolated_db):
    client = TestClient(app)
    home = client.get("/")
    assert home.status_code == 200
    assert '<video id="bgVideo"' not in home.text

    assert client.get("/static/favicon.svg").status_code == 200
    assert client.get("/favicon.ico").status_code == 200


def test_geniffy_ledger_backend_endpoints(isolated_db, monkeypatch):
    from types import SimpleNamespace
    from geniffy import NotFoundError

    store = {}
    added_notes = []

    class FakeFiles:
        def get(self, path):
            if path not in store:
                raise NotFoundError("not found", status=404)
            return SimpleNamespace(path=path, text=store[path])

        def put(self, path, text, labels=None):
            store[path] = text
            return SimpleNamespace(path=path, size=len(text))

    class FakeMemories:
        def add(self, messages=None, title=None, **kwargs):
            added_notes.append((title, messages))
            return SimpleNamespace(id="src_1", status="queued")

    fake_space = SimpleNamespace(files=FakeFiles(), memories=FakeMemories())
    monkeypatch.setattr(memory, "space_for", lambda uid: fake_space)

    client = TestClient(app)
    client.post(
        "/api/auth/register",
        json={
            "full_name": "Sayan Kundu",
            "gmail": "sayan.ledger@gmail.com",
            "password": "Password123!",
            "shop_id": "ledger_shop",
            "grant_gmail_permission": True,
            "accept_terms": True,
        },
    )

    log_res = client.post(
        "/api/log",
        json={
            "category": "credit",
            "entity_name": "Ramesh",
            "outcome_text": "Cleared ₹2,000 14 days late",
        },
    )
    assert log_res.status_code == 200
    entry_id = log_res.json()["entry"]["id"]
    assert len(added_notes) == 1

    led_res = client.get("/api/ledger")
    assert led_res.status_code == 200
    assert len(led_res.json()["records"]) == 1
    assert led_res.json()["records"][0]["entity_name"] == "Ramesh"

    del_res = client.delete(f"/api/ledger/{entry_id}")
    assert del_res.status_code == 200
    assert client.get("/api/ledger").json()["records"] == []


def test_excel_auto_sync_on_signup_and_export_endpoint(isolated_db):
    import io
    from openpyxl import load_workbook

    client = TestClient(app)
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Sayan Kundu",
            "gmail": "excel.owner@gmail.com",
            "password": "Password123!",
            "shop_id": "excel_shop",
            "grant_gmail_permission": True,
            "accept_terms": True,
        },
    )
    assert reg.status_code == 200

    excel_path = auth.get_excel_path()
    assert excel_path.exists()
    wb = load_workbook(excel_path)
    ws = wb.active
    emails = [row[2] for row in ws.iter_rows(min_row=2, values_only=True)]
    assert "excel.owner@gmail.com" in emails

    dl = client.get("/api/auth/users/export.xlsx")
    assert dl.status_code == 200
    assert "spreadsheetml.sheet" in dl.headers["content-type"]
    wb_dl = load_workbook(io.BytesIO(dl.content))
    assert wb_dl.active.cell(2, 3).value == "excel.owner@gmail.com"


def test_delete_account_removes_user_and_updates_excel(isolated_db):
    from openpyxl import load_workbook

    client = TestClient(app)
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Temp User",
            "gmail": "temp.delete@gmail.com",
            "password": "Password123!",
            "shop_id": "del_shop",
            "grant_gmail_permission": True,
            "accept_terms": True,
        },
    )
    assert reg.status_code == 200

    wb_before = load_workbook(auth.get_excel_path())
    emails_before = [row[2] for row in wb_before.active.iter_rows(min_row=2, values_only=True)]
    assert "temp.delete@gmail.com" in emails_before

    del_res = client.delete("/api/auth/account")
    assert del_res.status_code == 200
    assert del_res.json()["status"] == "deleted"

    # Session and login no longer work
    assert client.get("/api/auth/me").status_code == 401
    assert client.post(
        "/api/auth/login",
        json={"gmail": "temp.delete@gmail.com", "password": "Password123!"},
    ).status_code == 401

    # Excel sheet no longer contains the deleted user's details
    wb_after = load_workbook(auth.get_excel_path())
    emails_after = [row[2] for row in wb_after.active.iter_rows(min_row=2, values_only=True)]
    assert "temp.delete@gmail.com" not in emails_after


def test_credit_fails_without_geniffy_and_caps_with_geniffy():
    off_res = _evaluate_credit_from_memory(
        customer_name="Ramesh",
        amount_inr=2500,
        items_note="Rice and oil",
        memory_notes="",
        use_memory=False,
    )
    assert off_res["decision"] == "APPROVE (STATELESS)"
    assert off_res["recommended_cap_inr"] == 2500

    on_res = _evaluate_credit_from_memory(
        customer_name="Ramesh",
        amount_inr=2500,
        items_note="Rice and oil",
        memory_notes="- Cleared ₹2,000 bill 14 days late. Prefers India Gate Basmati.",
        use_memory=True,
    )
    assert on_res["decision"] == "CAP CREDIT"
    assert on_res["recommended_cap_inr"] == 1000.0
    assert any("India Gate Basmati" in p for p in on_res["preferences"])


def test_supplier_warns_with_geniffy_memory():
    on_res = _evaluate_supplier_from_memory(
        supplier_name="Gupta Wholesale",
        item_name="Basmati Rice 25kg",
        quantity="10 bags",
        delivery_day="Tuesday",
        memory_notes="- Tuesday rice delivery was 2kg short per bag.",
        use_memory=True,
    )
    assert on_res["badge"] == "red"
    assert any("Tuesday" in a for a in on_res["alerts"])


@pytest.mark.skipif(
    not os.getenv("GENIFFY_API_KEY"),
    reason="GENIFFY_API_KEY not set; skipping live Geniffy round-trip test.",
)
def test_geniffy_round_trip_remember_wait_recall_forget():
    test_shop = f"test_shop_{uuid.uuid4().hex[:8]}"
    try:
        res = memory.remember(
            test_shop,
            "Customer Ramesh (udhaar/credit log): Paid 2000 INR 14 days late and only buys India Gate Basmati.",
            title="Test credit log",
        )
        source_id = res.get("source_id")
        if source_id:
            memory.wait_for_source(test_shop, source_id, timeout=90.0)

        briefing = memory.recall(test_shop, cue="Ramesh credit history and brand preference")
        assert "Ramesh" in briefing or "14 days late" in briefing or "India Gate" in briefing
    finally:
        memory.forget(test_shop)
