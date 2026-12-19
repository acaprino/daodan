"""Equipment categories."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends

from shop_api.deps import get_desk, require, transaction
from shop_api.schemas import CategoryIn, CategoryOut, CategoryPatch
from shop_domain import Desk
from shop_store import audit, categories
from shop_store.records import Staff

router = APIRouter(prefix="/categories", tags=["catalogue"])


@router.get("", response_model=list[CategoryOut])
def list_categories(
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("items.read")),
) -> list[CategoryOut]:
    return [CategoryOut.of(c) for c in categories.list_all(conn)]


@router.post("", response_model=CategoryOut, status_code=201)
def create_category(
    body: CategoryIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("categories.write")),
) -> CategoryOut:
    now = desk.clock.now()
    category = categories.create(conn, now=now, **body.model_dump())
    audit.write(
        conn,
        actor=member.username,
        action="category.create",
        entity="category",
        entity_id=category.id,
        now=now,
        code=category.code,
    )
    return CategoryOut.of(category)


@router.patch("/{category_id}", response_model=CategoryOut)
def change_category(
    category_id: int,
    body: CategoryPatch,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("categories.write")),
) -> CategoryOut:
    now = desk.clock.now()
    fields = body.model_dump(exclude_none=True)
    category = categories.change(conn, category_id, now, **fields)
    if "rate_multiplier_pct" in fields:
        desk.prices.clear()
    audit.write(
        conn,
        actor=member.username,
        action="category.change",
        entity="category",
        entity_id=category_id,
        now=now,
        **fields,
    )
    return CategoryOut.of(category)


@router.delete("/{category_id}", status_code=204, response_model=None)
def delete_category(
    category_id: int,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("categories.write")),
) -> None:
    categories.delete(conn, category_id)
    audit.write(
        conn,
        actor=member.username,
        action="category.delete",
        entity="category",
        entity_id=category_id,
        now=desk.clock.now(),
    )
