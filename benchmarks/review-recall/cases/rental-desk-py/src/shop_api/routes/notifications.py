"""The outbox, as seen from the desk."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Query

from shop_api.deps import require, transaction
from shop_api.schemas import NotificationOut
from shop_store import notifications
from shop_store.records import Staff

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=list[NotificationOut])
def recent(
    limit: int = Query(default=50, ge=1, le=500),
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("notifications.read")),
) -> list[NotificationOut]:
    return [NotificationOut.of(n) for n in notifications.recent(conn, limit=limit)]


@router.get("/failed", response_model=list[NotificationOut])
def failed(
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("notifications.read")),
) -> list[NotificationOut]:
    return [NotificationOut.of(n) for n in notifications.failed(conn)]


@router.post("/{notification_id}/retry", response_model=NotificationOut)
def retry(
    notification_id: int,
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("notifications.write")),
) -> NotificationOut:
    if not notifications.retry(conn, notification_id):
        raise HTTPException(409, "the message was already sent")
    return NotificationOut.of(notifications.get(conn, notification_id))
