"""Outbox of messages to customers, filled by the jobs and drained by the dispatcher."""

from __future__ import annotations

import sqlite3
from datetime import datetime

from shop_store.db import fetch_all, fetch_one, insert, ts
from shop_store.errors import NotFound
from shop_store.records import Notification

MAX_ATTEMPTS = 5


def get(conn: sqlite3.Connection, notification_id: int) -> Notification:
    row = fetch_one(conn, "SELECT * FROM notifications WHERE id = ?", (notification_id,))
    if row is None:
        raise NotFound("notification", notification_id)
    return Notification.from_row(row)


def enqueue(
    conn: sqlite3.Connection,
    *,
    kind: str,
    dedupe_key: str,
    recipient: str,
    subject: str,
    body: str,
    now: datetime,
    send_after: datetime | None = None,
    customer_id: int | None = None,
) -> int | None:
    """Queue a message; return its id, or ``None`` when ``dedupe_key`` was queued before."""
    try:
        return insert(
            conn,
            "notifications",
            {
                "customer_id": customer_id,
                "kind": kind,
                "dedupe_key": dedupe_key,
                "recipient": recipient,
                "subject": subject,
                "body": body,
                "created_at": ts(now),
                "send_after": ts(send_after or now),
            },
        )
    except sqlite3.IntegrityError:
        return None


def pending(conn: sqlite3.Connection, now: datetime, limit: int) -> list[Notification]:
    rows = fetch_all(
        conn,
        "SELECT * FROM notifications WHERE sent_at IS NULL AND attempts < ? AND send_after <= ? "
        "ORDER BY send_after, id LIMIT ?",
        (MAX_ATTEMPTS, ts(now), limit),
    )
    return [Notification.from_row(r) for r in rows]


def mark_sent(conn: sqlite3.Connection, notification_id: int, now: datetime) -> None:
    conn.execute(
        "UPDATE notifications SET sent_at = ?, attempts = attempts + 1, last_error = '' "
        "WHERE id = ?",
        (ts(now), notification_id),
    )


def mark_failed(conn: sqlite3.Connection, notification_id: int, error: str) -> None:
    conn.execute(
        "UPDATE notifications SET attempts = attempts + 1, last_error = ? WHERE id = ?",
        (error[:500], notification_id),
    )


def recent(
    conn: sqlite3.Connection, *, customer_id: int | None = None, limit: int = 50
) -> list[Notification]:
    if customer_id is None:
        rows = fetch_all(conn, "SELECT * FROM notifications ORDER BY id DESC LIMIT ?", (limit,))
    else:
        rows = fetch_all(
            conn,
            "SELECT * FROM notifications WHERE customer_id = ? ORDER BY id DESC LIMIT ?",
            (customer_id, limit),
        )
    return [Notification.from_row(r) for r in rows]


def failed(conn: sqlite3.Connection) -> list[Notification]:
    rows = fetch_all(
        conn,
        "SELECT * FROM notifications WHERE sent_at IS NULL AND attempts >= ? ORDER BY id",
        (MAX_ATTEMPTS,),
    )
    return [Notification.from_row(r) for r in rows]


def retry(conn: sqlite3.Connection, notification_id: int) -> bool:
    cursor = conn.execute(
        "UPDATE notifications SET attempts = 0, last_error = '' WHERE id = ? AND sent_at IS NULL",
        (notification_id,),
    )
    return cursor.rowcount > 0


def purge_sent_before(conn: sqlite3.Connection, cutoff: str) -> int:
    cursor = conn.execute(
        "DELETE FROM notifications WHERE sent_at IS NOT NULL AND sent_at < ?", (cutoff,)
    )
    return cursor.rowcount
