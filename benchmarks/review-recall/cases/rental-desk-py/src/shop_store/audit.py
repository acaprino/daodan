"""Append-only log of what staff did."""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from shop_store.db import fetch_all, insert, parse_ts, ts


@dataclass(frozen=True)
class AuditEntry:
    id: int
    at: datetime
    actor: str
    action: str
    entity: str
    entity_id: int | None
    detail: dict[str, Any]


def write(
    conn: sqlite3.Connection,
    *,
    actor: str,
    action: str,
    entity: str,
    entity_id: int | None,
    now: datetime,
    **detail: Any,
) -> None:
    insert(
        conn,
        "audit_log",
        {
            "at": ts(now),
            "actor": actor,
            "action": action,
            "entity": entity,
            "entity_id": entity_id,
            "detail": json.dumps(detail, sort_keys=True, default=str),
        },
    )


def _from_row(row: sqlite3.Row) -> AuditEntry:
    return AuditEntry(
        id=row["id"],
        at=parse_ts(row["at"]),
        actor=row["actor"],
        action=row["action"],
        entity=row["entity"],
        entity_id=row["entity_id"],
        detail=json.loads(row["detail"]),
    )


def for_entity(conn: sqlite3.Connection, entity: str, entity_id: int) -> list[AuditEntry]:
    rows = fetch_all(
        conn,
        "SELECT * FROM audit_log WHERE entity = ? AND entity_id = ? ORDER BY id",
        (entity, entity_id),
    )
    return [_from_row(r) for r in rows]


def recent(
    conn: sqlite3.Connection,
    *,
    actor: str | None = None,
    action: str | None = None,
    limit: int = 100,
) -> list[AuditEntry]:
    clauses: list[str] = []
    params: list[Any] = []
    if actor:
        clauses.append("actor = ?")
        params.append(actor)
    if action:
        clauses.append("action LIKE ?")
        params.append(f"{action}%")
    where = f" WHERE {' AND '.join(clauses)}" if clauses else ""
    rows = fetch_all(
        conn, f"SELECT * FROM audit_log{where} ORDER BY id DESC LIMIT ?", [*params, limit]
    )
    return [_from_row(r) for r in rows]
