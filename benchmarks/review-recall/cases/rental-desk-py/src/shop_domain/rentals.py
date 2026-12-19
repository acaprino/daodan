"""Taking equipment out, extending and voiding a rental."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta

from shop_domain import availability, deposits, pricing
from shop_domain.context import Desk
from shop_domain.customers import ensure_can_rent
from shop_domain.errors import InvalidRequest, NotEligible, Unavailable
from shop_store import audit, categories, customers, items, payments, rentals, reservations
from shop_store.records import Rental, Staff


@dataclass(frozen=True)
class Checkout:
    rental: Rental
    quote: pricing.Quote
    deposit_cents: int


def _check_length(desk: Desk, start: datetime, end: datetime) -> None:
    if end <= start:
        raise InvalidRequest("the rental must end after it starts")
    if end - start > timedelta(days=desk.settings.max_rental_days):
        raise InvalidRequest(f"rentals last at most {desk.settings.max_rental_days} days")


def checkout(
    desk: Desk,
    conn: sqlite3.Connection,
    *,
    customer_id: int,
    item_id: int,
    due_at: datetime,
    staff: Staff,
    method: str = "card",
    reservation_id: int | None = None,
) -> Checkout:
    """Hand an item over to a customer now, taking the rental price and the deposit."""
    now = desk.clock.now()
    customer = customers.get(conn, customer_id)
    ensure_can_rent(customer, now.astimezone(desk.settings.zone).date(), desk.settings)
    if len(rentals.open_for_customer(conn, customer_id)) >= desk.settings.max_open_rentals:
        raise NotEligible(
            f"customers may have at most {desk.settings.max_open_rentals} rentals open",
            customer_id=customer_id,
        )
    _check_length(desk, now, due_at)
    item = items.get(conn, item_id)
    if item.status != "available":
        raise Unavailable(f"item {item.serial} is {item.status}", item_id=item_id)
    clash = availability.find_conflict(
        conn, item_id, now, due_at, now=now, ignore_reservation_id=reservation_id
    )
    if clash is not None:
        raise Unavailable(f"item {item.serial} is booked: {clash.describe()}", item_id=item_id)

    rate = desk.prices.rate_for(conn, item_id)
    quote = pricing.quote(desk.settings, rate, now, due_at, customer.tier)
    category = categories.get(conn, item.category_id)
    deposit = deposits.deposit_for(item, category)
    rental = rentals.create(
        conn,
        customer_id=customer_id,
        item_id=item_id,
        start_at=now,
        due_at=due_at,
        rate_cents=rate,
        quote_cents=quote.total_cents,
        deposit_cents=deposit,
        condition_out=item.condition,
        now=now,
        reservation_id=reservation_id,
        created_by=staff.id,
    )
    items.set_status(conn, item_id, "out", now)
    payments.record(
        conn,
        customer_id=customer_id,
        rental_id=rental.id,
        kind="rental",
        amount_cents=quote.total_cents,
        method=method,
        staff_id=staff.id,
        now=now,
    )
    if deposit:
        payments.record(
            conn,
            customer_id=customer_id,
            rental_id=rental.id,
            kind="deposit",
            amount_cents=deposit,
            method=method,
            staff_id=staff.id,
            now=now,
        )
    if reservation_id is not None:
        reservations.set_status(conn, reservation_id, "picked_up", now)
    audit.write(
        conn,
        actor=staff.username,
        action="rental.checkout",
        entity="rental",
        entity_id=rental.id,
        now=now,
        item=item.serial,
        quote=quote.total_cents,
        deposit=deposit,
    )
    return Checkout(rental=rental, quote=quote, deposit_cents=deposit)


def extend(
    desk: Desk,
    conn: sqlite3.Connection,
    rental_id: int,
    *,
    due_at: datetime,
    staff: Staff,
    method: str = "card",
) -> Rental:
    """Move the due time of an open rental later and charge the difference."""
    now = desk.clock.now()
    rental = rentals.get(conn, rental_id)
    if not rental.is_open:
        raise InvalidRequest(f"rental {rental_id} is {rental.status}")
    if due_at <= rental.due_at:
        raise InvalidRequest("an extension moves the due time later")
    _check_length(desk, rental.start_at, due_at)
    clash = availability.find_conflict(
        conn, rental.item_id, rental.due_at, due_at, ignore_rental_id=rental.id
    )
    if clash is not None:
        raise Unavailable(f"the item is booked after this rental: {clash.describe()}")
    customer = customers.get(conn, rental.customer_id)
    quote = pricing.quote(desk.settings, rental.rate_cents, rental.start_at, due_at, customer.tier)
    difference = quote.total_cents - rental.quote_cents
    updated = rentals.extend(conn, rental_id, due_at, quote.total_cents, now)
    if difference > 0:
        payments.record(
            conn,
            customer_id=rental.customer_id,
            rental_id=rental_id,
            kind="rental",
            amount_cents=difference,
            method=method,
            staff_id=staff.id,
            now=now,
        )
    audit.write(
        conn,
        actor=staff.username,
        action="rental.extend",
        entity="rental",
        entity_id=rental_id,
        now=now,
        due_at=due_at.isoformat(),
        charged=difference,
    )
    return updated


def void_rental(
    desk: Desk, conn: sqlite3.Connection, rental_id: int, *, staff: Staff, reason: str
) -> Rental:
    """Cancel a rental entered by mistake and give back everything taken for it.

    Voiding needs the ``rentals.void`` permission; the request handlers check it
    before calling, as they do for every permission.
    """
    now = desk.clock.now()
    if not reason.strip():
        raise InvalidRequest("say why the rental is voided")
    rental = rentals.void(conn, rental_id, reason.strip(), staff.id, now)
    items.set_status(conn, rental.item_id, "available", now)
    paid = payments.sum_by_kind(conn, rental_id)
    if paid["rental"]:
        payments.record(
            conn,
            customer_id=rental.customer_id,
            rental_id=rental_id,
            kind="adjustment",
            amount_cents=-paid["rental"],
            method="cash",
            staff_id=staff.id,
            now=now,
            reference="void",
        )
    if paid["deposit"]:
        payments.record(
            conn,
            customer_id=rental.customer_id,
            rental_id=rental_id,
            kind="deposit_refund",
            amount_cents=-paid["deposit"],
            method="cash",
            staff_id=staff.id,
            now=now,
            reference="void",
        )
    audit.write(
        conn,
        actor=staff.username,
        action="rental.void",
        entity="rental",
        entity_id=rental_id,
        now=now,
        reason=reason,
    )
    return rental


def overdue(desk: Desk, conn: sqlite3.Connection, limit: int = 100) -> list[Rental]:
    now = desk.clock.now()
    grace = timedelta(minutes=desk.settings.late_grace_minutes)
    page = rentals.search(conn, overdue_at=now - grace, limit=limit)
    return [Rental.from_row(r) for r in page.rows]
