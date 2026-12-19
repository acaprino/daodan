"""Items in service."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends

from shop_api.deps import get_desk, require, transaction
from shop_api.schemas import ItemOut, MaintenanceOut, ServiceDoneIn, ServiceIn
from shop_domain import Desk, service
from shop_store import items, maintenance
from shop_store.records import Staff

router = APIRouter(tags=["maintenance"])


@router.get("/maintenance", response_model=list[MaintenanceOut])
def open_records(
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("maintenance.read")),
) -> list[MaintenanceOut]:
    return [MaintenanceOut.of(m) for m in maintenance.list_open(conn)]


@router.get("/maintenance/due", response_model=list[ItemOut])
def due_for_service(
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("maintenance.read")),
) -> list[ItemOut]:
    return [ItemOut.of(i) for i in items.due_for_service(conn)]


@router.post("/items/{item_id}/service", response_model=MaintenanceOut, status_code=201)
def send_to_service(
    item_id: int,
    body: ServiceIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("maintenance.write")),
) -> MaintenanceOut:
    return MaintenanceOut.of(service.send_to_service(desk, conn, item_id, body.reason, member))


@router.post("/maintenance/{record_id}/done", response_model=MaintenanceOut)
def finish_service(
    record_id: int,
    body: ServiceDoneIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("maintenance.write")),
) -> MaintenanceOut:
    record = service.finish_service(
        desk,
        conn,
        record_id,
        member,
        notes=body.notes,
        cost_cents=body.cost_cents,
        condition=body.condition,
    )
    return MaintenanceOut.of(record)


@router.get("/items/{item_id}/maintenance", response_model=list[MaintenanceOut])
def item_history(
    item_id: int,
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("maintenance.read")),
) -> list[MaintenanceOut]:
    items.get(conn, item_id)
    return [MaintenanceOut.of(m) for m in maintenance.history(conn, item_id)]
