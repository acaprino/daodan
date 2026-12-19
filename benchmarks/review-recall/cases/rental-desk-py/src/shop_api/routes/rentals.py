"""Rentals: check-out without a reservation, lookup, extension and voiding."""

from __future__ import annotations

import sqlite3
from datetime import timedelta

from fastapi import APIRouter, Depends, Query
from fastapi.responses import PlainTextResponse

from shop_api.deps import get_desk, page_limit, require, transaction
from shop_api.schemas import (
    AccountOut,
    CheckoutIn,
    CheckoutOut,
    ExtendIn,
    PaymentOut,
    QuoteOut,
    RentalOut,
    RentalPage,
    VoidIn,
)
from shop_domain import Desk, InvalidRequest, accounts, receipts
from shop_domain import rentals as desk_rentals
from shop_store import payments, rentals
from shop_store.records import Rental, Staff

router = APIRouter(prefix="/rentals", tags=["rentals"])


@router.get("", response_model=RentalPage)
def search_rentals(
    customer_id: int | None = None,
    item_id: int | None = None,
    status: str | None = None,
    overdue: bool = False,
    limit: int | None = Query(default=None, ge=1),
    offset: int = Query(default=0, ge=0),
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("rentals.read")),
) -> RentalPage:
    if status is not None and status not in ("open", "returned", "void"):
        raise InvalidRequest(f"unknown status {status!r}")
    overdue_at = None
    if overdue:
        overdue_at = desk.clock.now() - timedelta(minutes=desk.settings.late_grace_minutes)
    page = rentals.search(
        conn,
        customer_id=customer_id,
        item_id=item_id,
        status=status,
        overdue_at=overdue_at,
        limit=page_limit(desk, limit),
        offset=offset,
    )
    return RentalPage(
        rentals=[RentalOut.of(Rental.from_row(r)) for r in page.rows],
        total=page.total,
        limit=page.limit,
        offset=page.offset,
    )


@router.post("", response_model=CheckoutOut, status_code=201)
def checkout(
    body: CheckoutIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("rentals.checkout")),
) -> CheckoutOut:
    done = desk_rentals.checkout(
        desk,
        conn,
        customer_id=body.customer_id,
        item_id=body.item_id,
        due_at=body.due_at,
        staff=member,
        method=body.method,
    )
    return CheckoutOut(
        rental=RentalOut.of(done.rental),
        quote=QuoteOut(**done.quote.__dict__),
        deposit_cents=done.deposit_cents,
    )


@router.get("/{rental_id}", response_model=RentalOut)
def get_rental(
    rental_id: int,
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("rentals.read")),
) -> RentalOut:
    return RentalOut.of(rentals.get(conn, rental_id))


@router.get("/{rental_id}/account", response_model=AccountOut)
def rental_account(
    rental_id: int,
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("payments.read")),
) -> AccountOut:
    account = accounts.rental_account(conn, rental_id)
    return AccountOut(
        rental_id=rental_id,
        charged_cents=account.charged_cents,
        paid_cents=account.paid_cents,
        deposit_held_cents=account.deposit_held_cents,
        balance_cents=account.balance_cents,
        payments=[PaymentOut.of(p) for p in payments.for_rental(conn, rental_id)],
    )


@router.get("/{rental_id}/receipt", response_class=PlainTextResponse)
def rental_receipt(
    rental_id: int,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("rentals.read")),
) -> str:
    receipt = receipts.build(conn, rental_id, desk.settings.zone)
    return receipts.render(receipt, desk.settings)


@router.post("/{rental_id}/extend", response_model=RentalOut)
def extend_rental(
    rental_id: int,
    body: ExtendIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("rentals.extend")),
) -> RentalOut:
    updated = desk_rentals.extend(
        desk, conn, rental_id, due_at=body.due_at, staff=member, method=body.method
    )
    return RentalOut.of(updated)


@router.post("/{rental_id}/void", response_model=RentalOut)
def void_rental(
    rental_id: int,
    body: VoidIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("rentals.void")),
) -> RentalOut:
    return RentalOut.of(
        desk_rentals.void_rental(desk, conn, rental_id, staff=member, reason=body.reason)
    )
