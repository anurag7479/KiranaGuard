"""
auth.py — Multi-device Gmail authentication, permissions, and Terms & Conditions
for KiranaGuard backed by MySQL (kiranaguard_auth) and bcrypt.
"""

from __future__ import annotations

import logging
import os
import re
import secrets
import socket
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

import bcrypt
import mysql.connector
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

logger = logging.getLogger("kiranaguard.auth")

TERMS_VERSION = "2026.1"

TERMS_AND_CONDITIONS = {
    "version": TERMS_VERSION,
    "effective_date": "December 16, 2026",
    "title": "KiranaGuard Terms & Conditions and Gmail Access Policy",
    "sections": [
        {
            "heading": "1. Purpose & Eligibility",
            "body": (
                "KiranaGuard is a counter-operations tool for shopkeepers and authorized staff to track "
                "informal credit (udhaar), customer brand preferences, and supplier delivery reliability."
            ),
        },
        {
            "heading": "2. Gmail Identity & Permission Access",
            "body": (
                "By registering with your Gmail address and granting Gmail access permission, you authorize "
                "KiranaGuard to use your Gmail address to identify your account, synchronize sessions across "
                "multiple devices simultaneously, and let your Shop Owner approve or revoke your counter access. "
                "KiranaGuard never reads your personal Gmail inbox or sends emails without explicit action."
            ),
        },
        {
            "heading": "3. Multi-Device & Account Security",
            "body": (
                "You are responsible for keeping your KiranaGuard password confidential. Active sessions and "
                "sign-in history are logged per device and can be viewed or signed out from Access & Terms."
            ),
        },
        {
            "heading": "4. Consented Shop Data & Geniffy Memory",
            "body": (
                "Only store consented business notes and test data. Each shop is isolated in its own Geniffy "
                "memory space (user_<shop_id>). Shop owners may inspect, correct, delete individual logs, or "
                "permanently erase all shop memories via 'Forget Me'."
            ),
        },
        {
            "heading": "5. Advisory Decisions Only",
            "body": (
                "Credit caps and supplier warnings are decision-support aids based on previously logged shop "
                "notes. Final lending and purchasing decisions remain the responsibility of the shop owner."
            ),
        },
    ],
}

GMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+-]+@gmail\.com$", re.IGNORECASE)
SHOP_ID_RE = re.compile(r"^[a-zA-Z0-9_-]{2,40}$")

_SCHEMA_STATEMENTS = [
    """
    CREATE TABLE IF NOT EXISTS users (
      id INT AUTO_INCREMENT PRIMARY KEY,
      full_name VARCHAR(80) NOT NULL,
      email VARCHAR(120) NOT NULL UNIQUE,
      shop_id VARCHAR(40) NOT NULL,
      role ENUM('owner', 'staff') NOT NULL DEFAULT 'staff',
      password_hash VARCHAR(255) NOT NULL,
      terms_accepted TINYINT(1) NOT NULL DEFAULT 0,
      terms_version VARCHAR(20) NULL,
      terms_accepted_at DATETIME NULL,
      created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
      INDEX idx_users_shop_id (shop_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS allowed_emails (
      email VARCHAR(120) PRIMARY KEY,
      shop_id VARCHAR(40) NOT NULL,
      permission_status ENUM('approved', 'read_only', 'pending', 'revoked') NOT NULL DEFAULT 'pending',
      is_allowed BOOLEAN NOT NULL DEFAULT FALSE,
      gmail_permission_granted TINYINT(1) NOT NULL DEFAULT 0,
      granted_at DATETIME NULL,
      INDEX idx_allowed_shop (shop_id, permission_status)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS login_history (
      id BIGINT AUTO_INCREMENT PRIMARY KEY,
      email VARCHAR(120) NOT NULL,
      success TINYINT(1) NOT NULL,
      device_info VARCHAR(255) NULL,
      ip_address VARCHAR(45) NULL,
      logged_in_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
      INDEX idx_login_email_time (email, logged_in_at)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
    """
    CREATE TABLE IF NOT EXISTS sessions (
      token VARCHAR(128) PRIMARY KEY,
      user_id INT NOT NULL,
      device_name VARCHAR(80) NOT NULL,
      ip_address VARCHAR(45) NULL,
      created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
      last_seen_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
      expires_at DATETIME NOT NULL,
      INDEX idx_sessions_user_id (user_id),
      CONSTRAINT fk_sessions_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
    """,
]


def _utc_now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def get_connection():
    password = os.getenv("MYSQL_PASSWORD")
    if password is None:
        raise RuntimeError(
            "MYSQL_PASSWORD is not set. Add MYSQL_PASSWORD to your .env file."
        )
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "kirana_app"),
        password=password,
        database=os.getenv("MYSQL_DATABASE", "kiranaguard_auth"),
    )


def init_db() -> None:
    """Create the kiranaguard_auth database and tables if they do not exist."""
    password = os.getenv("MYSQL_PASSWORD")
    if password is None:
        raise RuntimeError("MYSQL_PASSWORD is not set.")
    db_name = os.getenv("MYSQL_DATABASE", "kiranaguard_auth")
    if not re.fullmatch(r"[a-zA-Z0-9_]+", db_name):
        raise ValueError("Invalid MYSQL_DATABASE name.")

    conn = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "127.0.0.1"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "kirana_app"),
        password=password,
    )
    try:
        cur = conn.cursor()
        try:
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            cur.execute(f"USE `{db_name}`")
            for stmt in _SCHEMA_STATEMENTS:
                cur.execute(stmt)
            conn.commit()
        finally:
            cur.close()
    finally:
        conn.close()


def hash_password(password: str) -> str:
    pw_bytes = password.encode("utf-8")
    if len(pw_bytes) > 72:
        raise ValueError("Password must be 72 bytes or fewer for bcrypt.")
    return bcrypt.hashpw(pw_bytes, bcrypt.gensalt()).decode("utf-8")


def _verify_bcrypt(password: str, stored_hash: Any) -> bool:
    try:
        pw_bytes = password.encode("utf-8")
        if len(pw_bytes) > 72:
            return False
        hash_bytes = stored_hash if isinstance(stored_hash, (bytes, bytearray)) else str(stored_hash).encode("utf-8")
        return bcrypt.checkpw(pw_bytes, hash_bytes)
    except ValueError:
        return False


def validate_gmail(gmail: str) -> str:
    clean = gmail.strip().lower()
    if not GMAIL_RE.fullmatch(clean):
        raise ValueError("Please enter a valid @gmail.com address.")
    return clean


def _derive_shop_id(email: str, requested_shop_id: Optional[str]) -> str:
    if requested_shop_id and requested_shop_id.strip():
        clean_shop = requested_shop_id.strip().lower()
        if not SHOP_ID_RE.fullmatch(clean_shop):
            raise ValueError("Shop ID must be 2–40 characters (letters, numbers, _ or -).")
        return clean_shop
    local_part = email.split("@", 1)[0]
    slug = re.sub(r"[^a-z0-9_-]+", "_", local_part.lower()).strip("_-")
    return (slug[:28] or "kirana_shop") + "_shop"


def check_login(email, password, device_info=None, ip_address=None):
    """Return the user's details if sign-in is valid, otherwise None."""
    email = email.strip().lower()
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                """SELECT u.id, u.full_name, u.email, u.shop_id, u.role,
                          u.password_hash, u.terms_accepted, u.terms_version,
                          a.permission_status, a.is_allowed, a.gmail_permission_granted
                   FROM users u
                   JOIN allowed_emails a ON a.email = u.email
                   WHERE u.email = %s AND a.is_allowed = TRUE""",
                (email,),
            )
            user = cur.fetchone()
            ok = bool(user) and _verify_bcrypt(password, user["password_hash"])
            cur.execute(
                """INSERT INTO login_history (email, success, device_info, ip_address)
                   VALUES (%s, %s, %s, %s)""",
                (email, 1 if ok else 0, (device_info or "")[:255], ip_address),
            )
            conn.commit()
            if not ok:
                return None
            del user["password_hash"]
            return _normalize_user_row(user)
        finally:
            cur.close()
    finally:
        conn.close()


def register_user(
    full_name: str,
    gmail: str,
    password: str,
    shop_id: Optional[str],
    grant_gmail_permission: bool,
    accept_terms: bool,
) -> dict[str, Any]:
    clean_email = validate_gmail(gmail)
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    if not grant_gmail_permission:
        raise ValueError("Gmail access permission must be granted to create an account.")
    if not accept_terms:
        raise ValueError("You must accept the Terms & Conditions to register.")

    target_shop = _derive_shop_id(clean_email, shop_id)
    now = _utc_now()
    pw_hash = hash_password(password)

    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute("SELECT id FROM users WHERE email = %s", (clean_email,))
            if cur.fetchone():
                raise ValueError("An account with this Gmail already exists. Please sign in.")

            cur.execute(
                "SELECT id FROM users WHERE shop_id = %s AND role = 'owner' LIMIT 1",
                (target_shop,),
            )
            shop_owner = cur.fetchone()

            if shop_owner is None:
                role = "owner"
                permission_status = "approved"
                is_allowed = True
            else:
                role = "staff"
                permission_status = "pending"
                is_allowed = False

            cur.execute(
                """
                INSERT INTO users (
                    full_name, email, shop_id, role, password_hash,
                    terms_accepted, terms_version, terms_accepted_at, created_at
                ) VALUES (%s, %s, %s, %s, %s, 1, %s, %s, %s)
                """,
                (
                    full_name.strip(),
                    clean_email,
                    target_shop,
                    role,
                    pw_hash,
                    TERMS_VERSION,
                    now,
                    now,
                ),
            )
            user_id = cur.lastrowid

            cur.execute(
                """
                INSERT INTO allowed_emails (
                    email, shop_id, permission_status, is_allowed, gmail_permission_granted, granted_at
                ) VALUES (%s, %s, %s, %s, 1, %s)
                ON DUPLICATE KEY UPDATE
                    shop_id = VALUES(shop_id),
                    permission_status = VALUES(permission_status),
                    is_allowed = VALUES(is_allowed),
                    gmail_permission_granted = VALUES(gmail_permission_granted),
                    granted_at = VALUES(granted_at)
                """,
                (clean_email, target_shop, permission_status, 1 if is_allowed else 0, now),
            )
            conn.commit()

            cur.execute(
                """SELECT u.id, u.full_name, u.email, u.shop_id, u.role,
                          u.terms_accepted, u.terms_version, u.created_at,
                          a.permission_status, a.is_allowed, a.gmail_permission_granted
                   FROM users u
                   JOIN allowed_emails a ON a.email = u.email
                   WHERE u.id = %s""",
                (user_id,),
            )
            row = cur.fetchone()
            return _normalize_user_row(row)
        finally:
            cur.close()
    finally:
        conn.close()


def authenticate_user(
    gmail: str,
    password: str,
    device_info: Optional[str] = None,
    ip_address: Optional[str] = None,
) -> dict[str, Any]:
    clean_email = validate_gmail(gmail)
    user = check_login(clean_email, password, device_info=device_info, ip_address=ip_address)
    if user is None:
        # Distinguish pending/revoked Gmail access from bad credentials
        conn = get_connection()
        try:
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute(
                    """SELECT u.password_hash, a.permission_status, a.is_allowed
                       FROM users u
                       JOIN allowed_emails a ON a.email = u.email
                       WHERE u.email = %s""",
                    (clean_email,),
                )
                row = cur.fetchone()
                if row and _verify_bcrypt(password, row["password_hash"]) and not row["is_allowed"]:
                    raise PermissionError(
                        f"Gmail access for {clean_email} is '{row['permission_status']}' — ask the shop owner to allow it."
                    )
            finally:
                cur.close()
        finally:
            conn.close()
        raise ValueError("Invalid Gmail or password.")
    return user


def create_session(user_id: int, device_name: str, ip_address: Optional[str]) -> str:
    token = secrets.token_urlsafe(32)
    now = _utc_now()
    expires = now + timedelta(days=30)
    clean_device = (device_name or "Browser Device").strip()[:80]
    conn = get_connection()
    try:
        cur = conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO sessions (token, user_id, device_name, ip_address, created_at, last_seen_at, expires_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (token, user_id, clean_device, ip_address or "", now, now, expires),
            )
            conn.commit()
        finally:
            cur.close()
    finally:
        conn.close()
    return token


def get_session_user(token: Optional[str]) -> Optional[dict[str, Any]]:
    if not token:
        return None
    now = _utc_now()
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                """
                SELECT u.id, u.full_name, u.email, u.shop_id, u.role,
                       u.terms_accepted, u.terms_version, u.created_at,
                       a.permission_status, a.is_allowed, a.gmail_permission_granted,
                       s.expires_at AS session_expires_at
                FROM sessions s
                JOIN users u ON u.id = s.user_id
                JOIN allowed_emails a ON a.email = u.email
                WHERE s.token = %s
                """,
                (token,),
            )
            row = cur.fetchone()
            if row is None:
                return None
            exp = row["session_expires_at"]
            if isinstance(exp, str):
                exp = datetime.fromisoformat(exp)
            if exp < now:
                cur.execute("DELETE FROM sessions WHERE token = %s", (token,))
                conn.commit()
                return None
            cur.execute("UPDATE sessions SET last_seen_at = %s WHERE token = %s", (now, token))
            conn.commit()
            return _normalize_user_row(row)
        finally:
            cur.close()
    finally:
        conn.close()


def revoke_session(token: str) -> None:
    conn = get_connection()
    try:
        cur = conn.cursor()
        try:
            cur.execute("DELETE FROM sessions WHERE token = %s", (token,))
            conn.commit()
        finally:
            cur.close()
    finally:
        conn.close()


def revoke_user_session_by_prefix(user_id: int, token_prefix: str) -> bool:
    conn = get_connection()
    try:
        cur = conn.cursor()
        try:
            cur.execute(
                "DELETE FROM sessions WHERE user_id = %s AND token LIKE %s",
                (user_id, f"{token_prefix}%"),
            )
            conn.commit()
            return cur.rowcount > 0
        finally:
            cur.close()
    finally:
        conn.close()


def list_user_sessions(user_id: int, current_token: Optional[str]) -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                """
                SELECT token, device_name, ip_address, created_at, last_seen_at
                FROM sessions
                WHERE user_id = %s
                ORDER BY last_seen_at DESC
                """,
                (user_id,),
            )
            rows = cur.fetchall()
            return [
                {
                    "token_prefix": r["token"][:10],
                    "device_name": r["device_name"],
                    "ip_address": r["ip_address"] or "local",
                    "created_at": str(r["created_at"]),
                    "last_seen_at": str(r["last_seen_at"]),
                    "is_current": r["token"] == current_token,
                }
                for r in rows
            ]
        finally:
            cur.close()
    finally:
        conn.close()


def list_login_history(shop_id: str, limit: int = 20) -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                """
                SELECT lh.id, lh.email, lh.success, lh.device_info, lh.ip_address, lh.logged_in_at
                FROM login_history lh
                JOIN users u ON u.email = lh.email
                WHERE u.shop_id = %s
                ORDER BY lh.logged_in_at DESC, lh.id DESC
                LIMIT %s
                """,
                (shop_id, limit),
            )
            rows = cur.fetchall()
            return [
                {
                    "id": r["id"],
                    "email": r["email"],
                    "success": bool(r["success"]),
                    "device_info": r["device_info"] or "",
                    "ip_address": r["ip_address"] or "",
                    "logged_in_at": str(r["logged_in_at"]),
                }
                for r in rows
            ]
        finally:
            cur.close()
    finally:
        conn.close()


def list_shop_users(shop_id: str) -> list[dict[str, Any]]:
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                """
                SELECT u.id, u.full_name, u.email, u.shop_id, u.role,
                       u.terms_accepted, u.terms_version, u.created_at,
                       a.permission_status, a.is_allowed, a.gmail_permission_granted
                FROM users u
                JOIN allowed_emails a ON a.email = u.email
                WHERE u.shop_id = %s
                ORDER BY CASE WHEN u.role = 'owner' THEN 0 ELSE 1 END, u.created_at ASC
                """,
                (shop_id,),
            )
            return [_normalize_user_row(r) for r in cur.fetchall()]
        finally:
            cur.close()
    finally:
        conn.close()


def set_gmail_permission(owner_user: dict[str, Any], target_gmail: str, permission_status: str) -> dict[str, Any]:
    if owner_user["role"] != "owner":
        raise PermissionError("Only the shop owner can manage Gmail access permissions.")
    if permission_status not in ("approved", "read_only", "pending", "revoked"):
        raise ValueError("Invalid permission status.")

    clean_email = validate_gmail(target_gmail)
    is_allowed = permission_status in ("approved", "read_only")

    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                """
                SELECT u.id, u.role, a.email
                FROM users u
                JOIN allowed_emails a ON a.email = u.email
                WHERE u.email = %s AND u.shop_id = %s
                """,
                (clean_email, owner_user["shop_id"]),
            )
            row = cur.fetchone()
            if row is None:
                raise ValueError(f"No user with Gmail {clean_email} found for shop {owner_user['shop_id']}.")
            if row["role"] == "owner" and not is_allowed:
                raise ValueError("Shop owner cannot revoke their own owner access.")

            cur.execute(
                """
                UPDATE allowed_emails
                SET permission_status = %s, is_allowed = %s
                WHERE email = %s
                """,
                (permission_status, 1 if is_allowed else 0, clean_email),
            )
            conn.commit()

            cur.execute(
                """
                SELECT u.id, u.full_name, u.email, u.shop_id, u.role,
                       u.terms_accepted, u.terms_version, u.created_at,
                       a.permission_status, a.is_allowed, a.gmail_permission_granted
                FROM users u
                JOIN allowed_emails a ON a.email = u.email
                WHERE u.id = %s
                """,
                (row["id"],),
            )
            return _normalize_user_row(cur.fetchone())
        finally:
            cur.close()
    finally:
        conn.close()


def get_lan_ips() -> list[str]:
    """Return non-loopback IPv4 addresses for LAN access."""
    ips: list[str] = []
    try:
        hostname = socket.gethostname()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except Exception:
        pass
    return ips


def get_lan_urls(port: int = 8000, scheme: str = "http") -> list[str]:
    """Return local network URLs so other devices on Wi-Fi can open the app."""
    ips = get_lan_ips()
    if not ips:
        return [f"{scheme}://127.0.0.1:{port}"]
    return [f"{scheme}://{ip}:{port}" for ip in ips]


def _normalize_user_row(row: dict[str, Any]) -> dict[str, Any]:
    email = row["email"]
    return {
        "id": row["id"],
        "full_name": row["full_name"],
        "email": email,
        "gmail": email,  # alias for UI compatibility
        "shop_id": row["shop_id"],
        "role": row["role"],
        "permission_status": row.get("permission_status", "approved"),
        "is_allowed": bool(row.get("is_allowed", True)),
        "gmail_permission_granted": bool(row.get("gmail_permission_granted", True)),
        "terms_accepted": bool(row.get("terms_accepted", True)),
        "terms_version": row.get("terms_version"),
        "created_at": str(row.get("created_at", "")),
    }
