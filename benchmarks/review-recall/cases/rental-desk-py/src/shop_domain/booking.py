"""Reservations made at the desk, on the phone or on the shop's form.

A new reservation is *held* until a deposit confirms it. A held reservation that
nobody picks up within the hold window after its start is let go by the expiry job.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta

from shop_domain import availability, pricing
from shop_domain.context import Desk
from shop_domain.customers import ensure_can_rent
from shop_domain.errors import InvalidRequest, Unavailable
from shop_domain.rentals import Checkout, checkout
from shop_store import audit, customers, items, reservations
from shop_store.records import Reservation, Staff

PAST_TOLERANCE = timedelta(minutes=5)


def hold_until(desk: Desk, start: datetime) -> datetime:
    return start + timedelta(hours=desk.settings.reservation_hold_hours)


def _validate_period(desk: Desk, start: datetime, end: datetime, now: datetime) -> None:
    if end <= start:
        raise InvalidRequest("the reservation must end after it starts")
    if start < now - PAST_TOLERANCE:
        raise InvalidRequest("the reservation starts in the past")
    if end - start > timedelta(days=desk.settings.max_rental_days):
        raise InvalidRequest(f"rentals last at most {desk.settings.max_rental_days} days")


def quote_for(
    desk: Desk,
    conn: sqlite3.Connection,
    item_id: int,
    customer_id: int | None,
    start: datetime,
    end: datetime,
) -> pricing.Quote:
    tier = "standard" if customer_id is None else customers.get(conn, customer_id).tier
    rate = desk.prices.rate_for(conn, item_id)
    return pricing.quote(desk.settings, rate, start, end, tier)


def book(
    desk: Desk,
    conn: sqlite3.Connection,
    *,
    customer_id: int,
    item_id: int,
    start: datetime,
    end: datetime,
    staff: Staff,
    note: str = "",
) -> Reservation:
    now = desk.clock.now()
    _validate_period(desk, start, end, now)
    customer = customers.get(conn, customer_id)
    ensure_can_rent(customer, start.astimezone(desk.settings.zone).date(), desk.settings)
    item = items.get(conn, item_id)
    availability.check_bookable(item)
    clash = availability.find_conflict(conn, item_id, start, end, now=now)
    if clash is not None:
        raise Unavailable(f"item {item.serial} is taken: {clash.describe()}", item_id=item_id)
    quote = quote_for(desk, conn, item_id, customer_id, start, end)
    reservation = reservations.create(
        conn,
        customer_id=customer_id,
        item_id=item_id,
        start_at=start,
        end_at=end,
        hold_until=hold_until(desk, start),
        quote_cents=quote.total_cents,
        now=now,
        note=note,
        created_by=staff.id,
    )
    audit.write(
        conn,
        actor=staff.username,
        action="reservation.create",
        entity="reservation",
        entity_id=reservation.id,
        now=now,
        item=item.serial,
        quote=quote.total_cents,
    )
    return reservation


def confirm(desk: Desk, conn: sqlite3.Connection, reservation_id: int, staff: Staff) -> Reservation:
    now = desk.clock.now()
    reservation = reservations.get(conn, reservation_id)
    if reservation.status != "held":
        raise InvalidRequest(f"reservation {reservation_id} is {reservation.status}")
    reservations.set_status(conn, reservation_id, "confirmed", now)
    audit.write(
        conn,
        actor=staff.username,
        action="reservation.confirm",
        entity="reservation",
        entity_id=reservation_id,
        now=now,
    )
    return reservations.get(conn, reservation_id)


def cancel(
    desk: Desk, conn: sqlite3.Connection, reservation_id: int, staff: Staff, reason: str = ""
) -> Reservation:
    now = desk.clock.now()
    reservation = reservations.get(conn, reservation_id)
    if reservation.status not in reservations.ACTIVE:
        raise InvalidRequest(f"reservation {reservation_id} is {reservation.status}")
    reservations.set_status(conn, reservation_id, "cancelled", now)
    audit.write(
        conn,
        actor=staff.username,
        action="reservation.cancel",
        entity="reservation",
        entity_id=reservation_id,
        now=now,
        reason=reason,
    )
    return reservations.get(conn, reservation_id)


def reschedule(
    desk: Desk,
    conn: sqlite3.Connection,
    reservation_id: int,
    *,
    start: datetime,
    end: datetime,
    staff: Staff,
) -> Reservation:
    now = desk.clock.now()
    reservation = reservations.get(conn, reservation_id)
    if reservation.status not in reservations.ACTIVE:
        raise InvalidRequest(f"reservation {reservation_id} is {reservation.status}")
    _validate_period(desk, start, end, now)
    clash = availability.find_conflict(
        conn, reservation.item_id, start, end, now=now, ignore_reservation_id=reservation_id
    )
    if clash is not None:
        raise Unavailable(f"the new period is taken: {clash.describe()}")
    quote = quote_for(desk, conn, reservation.item_id, reservation.customer_id, start, end)
    reservations.reschedule(
        conn,
        reservation_id,
        start_at=start,
        end_at=end,
        hold_until=hold_until(desk, start),
        quote_cents=quote.total_cents,
        now=now,
    )
    audit.write(
        conn,
        actor=staff.username,
        action="reservation.reschedule",
        entity="reservation",
        entity_id=reservation_id,
        now=now,
        start=start.isoformat(),
        end=end.isoformat(),
    )
    return reservations.get(conn, reservation_id)


def pickup(
    desk: Desk, conn: sqlite3.Connection, reservation_id: int, staff: Staff, method: str = "card"
) -> Checkout:
    """Turn a reservation into a rental when the customer comes to collect."""
    now = desk.clock.now()
    reservation = reservations.get(conn, reservation_id)
    if reservation.status not in reservations.ACTIVE:
        raise InvalidRequest(f"reservation {reservation_id} is {reservation.status}")
    if reservation.status == "held" and now > reservation.hold_until:
        raise InvalidRequest(f"the hold on reservation {reservation_id} has ended")
    if now < reservation.start_at - timedelta(hours=2):
        raise InvalidRequest("the reservation starts later; collect it on the day")
    due_at = max(reservation.end_at, now + timedelta(hours=1))
    return checkout(
        desk,
        conn,
        customer_id=reservation.customer_id,
        item_id=reservation.item_id,
        due_at=due_at,
        staff=staff,
        method=method,
        reservation_id=reservation_id,
    )
