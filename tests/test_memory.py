"""
Tests for KiranaGuard: MySQL auth (bcrypt + allowed_emails + login_history),
multi-device sessions, Terms & Conditions, HTTPS headers, static files, and Geniffy memory.
"""

import os
import re
import sqlite3
import uuid
import pytest
from fastapi.testclient import TestClient

from src.server import auth
from src.server.app import app, _evaluate_credit_from_memory, _evaluate_supplier_from_memory
from src.memory import memory


class _FakeMySQLCursor:
    def __init__(self, sq_conn: sqlite3.Connection, dictionary: bool = False):
        self._conn = sq_conn
        self._dictionary = dictionary
        self._cur = sq_conn.cursor()
        self.lastrowid = None
        self.rowcount = 0

    def execute(self, sql: str, params=()):
        q = sql.strip()
        # Handle ON DUPLICATE KEY UPDATE for allowed_emails in test shim
        if "ON DUPLICATE KEY UPDATE" in q:
            q = q.split("ON DUPLICATE KEY UPDATE")[0].strip()
            q = re.sub(r"^INSERT INTO", "INSERT OR REPLACE INTO", q, flags=re.IGNORECASE)
        q = q.replace("%s", "?").replace("= TRUE", "= 1").replace("= FALSE", "= 0")
        norm_params = tuple(p.isoformat() if hasattr(p, "isoformat") else p for p in params)
        self._cur.execute(q, norm_params)
        self.lastrowid = self._cur.lastrowid
        self.rowcount = self._cur.rowcount

    def fetchone(self):
        row = self._cur.fetchone()
        if row is None:
            return None
        if self._dictionary:
            return dict(row)
        return tuple(row)

    def fetchall(self):
        rows = self._cur.fetchall()
        if self._dictionary:
            return [dict(r) for r in rows]
        return [tuple(r) for r in rows]

    def close(self):
        self._cur.close()


class _FakeMySQLConnection:
    """In-memory SQLite shim mimicking mysql.connector's cursor(dictionary=True) for unit tests."""

    def __init__(self, sq_conn: sqlite3.Connection):
        self._conn = sq_conn

    def cursor(self, dictionary: bool = False):
        return _FakeMySQLCursor(self._conn, dictionary=dictionary)

    def commit(self):
        self._conn.commit()

    def close(self):
        pass


@pytest.fixture()
def isolated_db(tmp_path, monkeypatch):
    sq_conn = sqlite3.connect(str(tmp_path / "test_mysql_shim.db"), check_same_thread=False)
    sq_conn.row_factory = sqlite3.Row
    sq_conn.executescript(
        """
        PRAGMA foreign_keys = ON;
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            shop_id TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'staff',
            password_hash TEXT NOT NULL,
            terms_accepted INTEGER NOT NULL DEFAULT 0,
            terms_version TEXT,
            terms_accepted_at TEXT,
            created_at TEXT NOT NULL
        );
        CREATE TABLE allowed_emails (
            email TEXT PRIMARY KEY,
            shop_id TEXT NOT NULL,
            permission_status TEXT NOT NULL DEFAULT 'pending',
            is_allowed INTEGER NOT NULL DEFAULT 0,
            gmail_permission_granted INTEGER NOT NULL DEFAULT 0,
            granted_at TEXT
        );
        CREATE TABLE login_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            success INTEGER NOT NULL,
            device_info TEXT,
            ip_address TEXT,
            logged_in_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            device_name TEXT NOT NULL,
            ip_address TEXT,
            created_at TEXT NOT NULL,
            last_seen_at TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        """
    )
    monkeypatch.setattr(auth, "get_connection", lambda: _FakeMySQLConnection(sq_conn))
    yield sq_conn
    sq_conn.close()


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


def test_check_login_bcrypt_allowed_emails_and_login_history(isolated_db):
    auth.register_user(
        full_name="Sayan Kundu",
        gmail="sayan.owner@gmail.com",
        password="MySecurePassword9",
        shop_id="sharma_kirana",
        grant_gmail_permission=True,
        accept_terms=True,
    )

    # Valid login returns user without password_hash and records success=1
    user = auth.check_login("  SAYAN.OWNER@GMAIL.COM ", "MySecurePassword9", "Counter PC", "127.0.0.1")
    assert user is not None
    assert user["email"] == "sayan.owner@gmail.com"
    assert "password_hash" not in user

    # Wrong password returns None and logs success=0
    bad = auth.check_login("sayan.owner@gmail.com", "WrongPassword", "Phone", "10.0.0.5")
    assert bad is None

    # >72 byte password returns None safely without crashing bcrypt
    too_long = auth.check_login("sayan.owner@gmail.com", "A" * 100, "Phone", "10.0.0.5")
    assert too_long is None

    hist = auth.list_login_history("sharma_kirana")
    assert len(hist) == 3
    assert hist[0]["success"] is False
    assert any(h["success"] is True and h["device_info"] == "Counter PC" for h in hist)


def test_simultaneous_multi_device_and_owner_gmail_permissions(isolated_db):
    anon = TestClient(app)
    assert anon.get("/").status_code == 200
    assert anon.post(
        "/api/credit/check",
        json={"customer_name": "Ramesh", "amount_inr": 2500, "use_memory": False},
    ).status_code == 401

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
    assert reg.json()["user"]["is_allowed"] is True

    # Same user signs in simultaneously on Device 2 (Phone)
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

    r1 = dev1.post(
        "/api/credit/check",
        json={"customer_name": "Ramesh", "amount_inr": 2500, "use_memory": False},
    )
    r2 = dev2.post(
        "/api/credit/check",
        json={"customer_name": "Ramesh", "amount_inr": 2500, "use_memory": False},
    )
    assert r1.status_code == 200 and r2.status_code == 200

    me = dev1.get("/api/auth/me").json()
    assert len(me["sessions"]) == 2
    assert len(me["login_history"]) >= 1

    # New staff signs up -> pending (is_allowed=False) until owner approves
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

    assert staff_client.post(
        "/api/credit/check",
        json={"customer_name": "Ramesh", "amount_inr": 500, "use_memory": False},
    ).status_code == 403

    # Also verify direct check_login blocks pending staff (is_allowed=FALSE)
    assert auth.check_login("raju.helper@gmail.com", "StaffPassword99") is None

    # Owner grants read_only Gmail permission -> is_allowed becomes True
    perm = dev1.post(
        "/api/auth/permissions",
        json={"target_gmail": "raju.helper@gmail.com", "permission_status": "read_only"},
    )
    assert perm.status_code == 200
    assert perm.json()["updated_user"]["is_allowed"] is True

    assert staff_client.post(
        "/api/credit/check",
        json={"customer_name": "Ramesh", "amount_inr": 500, "use_memory": False},
    ).status_code == 200
    assert staff_client.post(
        "/api/log",
        json={"category": "credit", "entity_name": "Ramesh", "outcome_text": "Paid on time"},
    ).status_code == 403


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
