"""Desk staff, their passwords and their API tokens."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import sqlite3
from datetime import datetime, timedelta

from shop_store.db import fetch_all, fetch_one, insert, ts, update
from shop_store.errors import Conflict, NotFound
from shop_store.records import Staff

ROLES = ("clerk", "manager")
_ITERATIONS = 120_000


def hash_password(password: str, salt: str) -> str:
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), _ITERATIONS)
    return digest.hex()


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def get(conn: sqlite3.Connection, staff_id: int) -> Staff:
    row = fetch_one(conn, "SELECT * FROM staff WHERE id = ?", (staff_id,))
    if row is None:
        raise NotFound("staff", staff_id)
    return Staff.from_row(row)


def find(conn: sqlite3.Connection, username: str) -> Staff | None:
    row = fetch_one(conn, "SELECT * FROM staff WHERE username = ?", (username.strip().lower(),))
    return None if row is None else Staff.from_row(row)


def list_all(conn: sqlite3.Connection) -> list[Staff]:
    return [Staff.from_row(r) for r in fetch_all(conn, "SELECT * FROM staff ORDER BY username")]


def create(
    conn: sqlite3.Connection,
    *,
    username: str,
    display_name: str,
    role: str,
    password: str,
    now: datetime,
) -> Staff:
    if role not in ROLES:
        raise ValueError(f"unknown role {role!r}")
    if len(password) < 8:
        raise ValueError("passwords have at least 8 characters")
    salt = secrets.token_hex(16)
    try:
        new_id = insert(
            conn,
            "staff",
            {
                "username": username.strip().lower(),
                "display_name": display_name,
                "role": role,
                "password_hash": hash_password(password, salt),
                "salt": salt,
                "created_at": ts(now),
            },
        )
    except sqlite3.IntegrityError as exc:
        raise Conflict(f"username {username!r} is taken") from exc
    return get(conn, new_id)


def check_password(conn: sqlite3.Connection, username: str, password: str) -> Staff | None:
    row = fetch_one(
        conn, "SELECT * FROM staff WHERE username = ? AND active = 1", (username.strip().lower(),)
    )
    if row is None:
        return None
    expected = hash_password(password, row["salt"])
    if not hmac.compare_digest(expected, row["password_hash"]):
        return None
    return Staff.from_row(row)


def set_password(conn: sqlite3.Connection, staff_id: int, password: str) -> None:
    if len(password) < 8:
        raise ValueError("passwords have at least 8 characters")
    salt = secrets.token_hex(16)
    values = {"password_hash": hash_password(password, salt), "salt": salt}
    if update(conn, "staff", "id", staff_id, values) == 0:
        raise NotFound("staff", staff_id)


def set_role(conn: sqlite3.Connection, staff_id: int, role: str) -> None:
    if role not in ROLES:
        raise ValueError(f"unknown role {role!r}")
    if update(conn, "staff", "id", staff_id, {"role": role}) == 0:
        raise NotFound("staff", staff_id)


def deactivate(conn: sqlite3.Connection, staff_id: int) -> None:
    if update(conn, "staff", "id", staff_id, {"active": 0}) == 0:
        raise NotFound("staff", staff_id)
    revoke_tokens(conn, staff_id)


def revoke_tokens(conn: sqlite3.Connection, staff_id: int) -> int:
    """End every session of a staff member; return how many were open."""
    cursor = conn.execute(
        "UPDATE api_tokens SET revoked = 1 WHERE staff_id = ? AND revoked = 0", (staff_id,)
    )
    return cursor.rowcount


def issue_token(
    conn: sqlite3.Connection, staff_id: int, now: datetime, ttl: timedelta, label: str = ""
) -> str:
    token = secrets.token_urlsafe(32)
    insert(
        conn,
        "api_tokens",
        {
            "token_hash": hash_token(token),
            "staff_id": staff_id,
            "label": label,
            "created_at": ts(now),
            "expires_at": ts(now + ttl),
        },
    )
    return token


def staff_for_token(conn: sqlite3.Connection, token: str, now: datetime) -> Staff | None:
    row = fetch_one(
        conn,
        "SELECT staff.* FROM api_tokens JOIN staff ON staff.id = api_tokens.staff_id "
        "WHERE api_tokens.token_hash = ? AND api_tokens.revoked = 0 "
        "AND api_tokens.expires_at > ? AND staff.active = 1",
        (hash_token(token), ts(now)),
    )
    return None if row is None else Staff.from_row(row)


def revoke_token(conn: sqlite3.Connection, token: str) -> bool:
    cursor = conn.execute(
        "UPDATE api_tokens SET revoked = 1 WHERE token_hash = ?", (hash_token(token),)
    )
    return cursor.rowcount > 0


def purge_expired_tokens(conn: sqlite3.Connection, now: datetime) -> int:
    cursor = conn.execute("DELETE FROM api_tokens WHERE expires_at <= ? OR revoked = 1", (ts(now),))
    return cursor.rowcount
