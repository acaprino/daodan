"""Reservations: book, confirm, move, cancel and collect."""

from __future__ import annotations

import sqlite3
from datetime import datetime

from fastapi import APIRouter, Depends, Query

from shop_api.deps import get_desk, page_limit, require, transaction
from shop_api.schemas import (
    CancelIn,
    CheckoutOut,
    PickupIn,
    QuoteOut,
    RentalOut,
    RescheduleIn,
    ReservationIn,
    ReservationOut,
    ReservationPage,
)
from shop_domain import Desk, InvalidRequest, booking
from shop_store import reservations
from shop_store.records import Reservation, Staff

router = APIRouter(prefix="/reservations", tags=["reservations"])


@router.get("", response_model=ReservationPage)
def search_reservations(
    customer_id: int | None = None,
    item_id: int | None = None,
    status: str | None = None,
    from_at: datetime | None = None,
    to_at: datetime | None = None,
    limit: int | None = Query(default=None, ge=1),
    offset: int = Query(default=0, ge=0),
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("reservations.read")),
) -> ReservationPage:
    for bound in (from_at, to_at):
        if bound is not None and bound.tzinfo is None:
            raise InvalidRequest("give times with their time zone")
    if status is not None and status not in reservations.STATUSES:
        raise InvalidRequest(f"unknown status {status!r}")
    page = reservations.search(
        conn,
        customer_id=customer_id,
        item_id=item_id,
        status=status,
        from_at=from_at,
        to_at=to_at,
        limit=page_limit(desk, limit),
        offset=offset,
    )
    return ReservationPage(
        reservations=[ReservationOut.of(Reservation.from_row(r)) for r in page.rows],
        total=page.total,
        limit=page.limit,
        offset=page.offset,
    )


@router.post("", response_model=ReservationOut, status_code=201)
def create_reservation(
    body: ReservationIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("reservations.write")),
) -> ReservationOut:
    reservation = booking.book(
        desk,
        conn,
        customer_id=body.customer_id,
        item_id=body.item_id,
        start=body.start_at,
        end=body.end_at,
        staff=member,
        note=body.note,
    )
    return ReservationOut.of(reservation)


@router.get("/{reservation_id}", response_model=ReservationOut)
def get_reservation(
    reservation_id: int,
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("reservations.read")),
) -> ReservationOut:
    return ReservationOut.of(reservations.get(conn, reservation_id))


@router.get("/{reservation_id}/quote", response_model=QuoteOut)
def reservation_quote(
    reservation_id: int,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    _: Staff = Depends(require("reservations.read")),
) -> QuoteOut:
    found = reservations.get(conn, reservation_id)
    quote = booking.quote_for(
        desk, conn, found.item_id, found.customer_id, found.start_at, found.end_at
    )
    return QuoteOut(**quote.__dict__)


@router.post("/{reservation_id}/confirm", response_model=ReservationOut)
def confirm_reservation(
    reservation_id: int,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("reservations.write")),
) -> ReservationOut:
    return ReservationOut.of(booking.confirm(desk, conn, reservation_id, member))


@router.post("/{reservation_id}/reschedule", response_model=ReservationOut)
def reschedule_reservation(
    reservation_id: int,
    body: RescheduleIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("reservations.write")),
) -> ReservationOut:
    moved = booking.reschedule(
        desk, conn, reservation_id, start=body.start_at, end=body.end_at, staff=member
    )
    return ReservationOut.of(moved)


@router.post("/{reservation_id}/cancel", response_model=ReservationOut)
def cancel_reservation(
    reservation_id: int,
    body: CancelIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("reservations.write")),
) -> ReservationOut:
    return ReservationOut.of(booking.cancel(desk, conn, reservation_id, member, body.reason))


@router.post("/{reservation_id}/pickup", response_model=CheckoutOut, status_code=201)
def pickup_reservation(
    reservation_id: int,
    body: PickupIn,
    desk: Desk = Depends(get_desk),
    conn: sqlite3.Connection = Depends(transaction),
    member: Staff = Depends(require("rentals.checkout")),
) -> CheckoutOut:
    done = booking.pickup(desk, conn, reservation_id, member, body.method)
    return CheckoutOut(
        rental=RentalOut.of(done.rental),
        quote=QuoteOut(**done.quote.__dict__),
        deposit_cents=done.deposit_cents,
    )
