"""Reading the audit log."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Query

from shop_api.deps import require, transaction
from shop_api.schemas import AuditOut
from shop_store import audit
from shop_store.records import Staff

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("", response_model=list[AuditOut])
def recent(
    actor: str | None = None,
    action: str | None = None,
    limit: int = Query(default=100, ge=1, le=1000),
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("audit.read")),
) -> list[AuditOut]:
    return [
        AuditOut(**e.__dict__) for e in audit.recent(conn, actor=actor, action=action, limit=limit)
    ]


@router.get("/{entity}/{entity_id}", response_model=list[AuditOut])
def for_entity(
    entity: str,
    entity_id: int,
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("audit.read")),
) -> list[AuditOut]:
    return [AuditOut(**e.__dict__) for e in audit.for_entity(conn, entity, entity_id)]
