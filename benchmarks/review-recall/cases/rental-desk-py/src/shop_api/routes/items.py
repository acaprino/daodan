"""The catalogue: search, detail, changes, availability and quotes."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query

from shop_api.deps import get_desk, page_limit, require, transaction
from shop_api.schemas import (
    ItemIn,
    ItemOut,
    ItemPage,
    ItemPatch,
    QuoteOut,
    RetireIn,
    RetireOut,
    SlotOut,
)
from shop_domain import Desk, InvalidRequest, availability, booking, catalog
from shop_domain.permissions import ensure_allowed
from shop_store import categories, items
from shop_store.records import Item, Staff

router = APIRouter(prefix="/items", tags=["catalogue"])


@router.get("", response_model=ItemPage)
def search_items(
    q: str = "",
    category: str | None = None,
    status: str | None = None,
    include_retired: bool = False,
    sort: str = "serial",
    limit: int | None = Query(default=None, ge=1),
    offset: int = Query(default=0, ge=0),
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("items.read")),
) -> ItemPage:
    category_id = None
    if category:
        found = categories.get_by_code(conn, category)
        if found is None:
            raise InvalidRequest(f"unknown category {category!r}")
        category_id = found.id
    size = page_limit(desk, limit)
    page = items.search(
        conn,
        text=q,
        category_id=category_id,
        status=status,
        include_retired=include_retired,
        sort=sort,
        limit=size,
        offset=offset,
    )
    return ItemPage(
        items=[ItemOut.of(Item.from_row(r)) for r in page.rows],
        total=page.total,
        limit=page.limit,
        offset=page.offset,
    )


@router.post("", response_model=ItemOut, status_code=201)
def add_item(
    body: ItemIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("items.write")),
) -> ItemOut:
    item = catalog.add_item(
        desk,
        conn,
        serial=body.serial,
        name=body.name,
        category_code=body.category,
        daily_rate_cents=body.daily_rate_cents,
        deposit_cents=body.deposit_cents,
        condition=body.condition,
        notes=body.notes,
        staff=member,
    )
    return ItemOut.of(item)


@router.get("/by-serial/{serial}", response_model=ItemOut)
def item_by_serial(
    serial: str,
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("items.read")),
) -> ItemOut:
    item = items.find_by_serial(conn, serial)
    if item is None:
        raise InvalidRequest(f"no item with serial {serial!r}")
    return ItemOut.of(item)


@router.get("/{item_id}", response_model=ItemOut)
def get_item(
    item_id: int,
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("items.read")),
) -> ItemOut:
    return ItemOut.of(items.get(conn, item_id))


@router.patch("/{item_id}", response_model=ItemOut)
def change_item(
    item_id: int,
    body: ItemPatch,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("items.write")),
) -> ItemOut:
    fields = body.model_dump(exclude_unset=True)
    if "daily_rate_cents" in fields:
        ensure_allowed(member.role, "items.price")
    code = fields.pop("category", None)
    if code is not None:
        found = categories.get_by_code(conn, code)
        if found is None:
            raise InvalidRequest(f"unknown category {code!r}")
        fields["category_id"] = found.id
    if not fields:
        return ItemOut.of(items.get(conn, item_id))
    return ItemOut.of(catalog.change_item(desk, conn, item_id, member, **fields))


@router.post("/{item_id}/retire", response_model=RetireOut)
def retire_item(
    item_id: int,
    body: RetireIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("items.retire")),
) -> RetireOut:
    cancelled = catalog.retire_item(desk, conn, item_id, member, body.reason)
    return RetireOut(item=ItemOut.of(items.get(conn, item_id)), cancelled_reservations=cancelled)


@router.get("/{item_id}/calendar", response_model=list[SlotOut])
def item_calendar(
    item_id: int,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("items.read")),
) -> list[SlotOut]:
    items.get(conn, item_id)
    slots = availability.calendar(conn, item_id, desk.clock.now())
    return [SlotOut(start_at=s.start_at, end_at=s.end_at, kind=s.kind, ref=s.ref) for s in slots]


@router.get("/{item_id}/free", response_model=list[tuple[datetime, datetime]])
def item_free_windows(
    item_id: int,
    start_at: datetime,
    end_at: datetime | None = None,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("items.read")),
) -> list[tuple[datetime, datetime]]:
    if start_at.tzinfo is None:
        raise InvalidRequest("give start_at with its time zone")
    end = end_at or start_at + timedelta(days=14)
    if end.tzinfo is None:
        raise InvalidRequest("give end_at with its time zone")
    items.get(conn, item_id)
    return availability.free_windows(conn, item_id, start_at, end, desk.clock.now())


@router.get("/{item_id}/quote", response_model=QuoteOut)
def item_quote(
    item_id: int,
    start_at: datetime,
    end_at: datetime,
    customer_id: int | None = None,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("items.read")),
) -> QuoteOut:
    if start_at.tzinfo is None or end_at.tzinfo is None:
        raise InvalidRequest("give the times with their time zone")
    if end_at <= start_at:
        raise InvalidRequest("the period must end after it starts")
    quote = booking.quote_for(desk, conn, item_id, customer_id, start_at, end_at)
    return QuoteOut(**quote.__dict__)
