"""Staff accounts, managed by managers."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends

from shop_api.deps import get_desk, require, transaction
from shop_api.schemas import StaffIn, StaffOut, StaffPatch
from shop_domain import Desk, InvalidRequest
from shop_store import audit
from shop_store import staff as staff_store
from shop_store.records import Staff

router = APIRouter(prefix="/staff", tags=["staff"])


@router.get("", response_model=list[StaffOut])
def list_staff(
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("staff.read")),
) -> list[StaffOut]:
    return [StaffOut.of(s) for s in staff_store.list_all(conn)]


@router.post("", response_model=StaffOut, status_code=201)
def add_staff(
    body: StaffIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("staff.write")),
) -> StaffOut:
    now = desk.clock.now()
    created = staff_store.create(
        conn,
        username=body.username,
        display_name=body.display_name,
        role=body.role,
        password=body.password,
        now=now,
    )
    audit.write(
        conn,
        actor=member.username,
        action="staff.create",
        entity="staff",
        entity_id=created.id,
        now=now,
        role=body.role,
    )
    return StaffOut.of(created)


@router.patch("/{staff_id}", response_model=StaffOut)
def change_staff(
    staff_id: int,
    body: StaffPatch,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("staff.write")),
) -> StaffOut:
    if staff_id == member.id and (body.active is False or body.role == "clerk"):
        raise InvalidRequest("managers cannot demote or deactivate themselves")
    staff_store.get(conn, staff_id)
    if body.role is not None:
        staff_store.set_role(conn, staff_id, body.role)
    if body.password is not None:
        staff_store.set_password(conn, staff_id, body.password)
    if body.active is False:
        staff_store.deactivate(conn, staff_id)
    elif body.active is True:
        conn.execute("UPDATE staff SET active = 1 WHERE id = ?", (staff_id,))
    audit.write(
        conn,
        actor=member.username,
        action="staff.change",
        entity="staff",
        entity_id=staff_id,
        now=desk.clock.now(),
        role=body.role,
        active=body.active,
        password=body.password is not None,
    )
    return StaffOut.of(staff_store.get(conn, staff_id))
