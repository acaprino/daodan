"""Equipment coming back to the counter."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import timedelta

from shop_domain import fees
from shop_domain.context import Desk
from shop_domain.errors import InvalidRequest
from shop_store import audit, categories, damage, items, maintenance, rentals
from shop_store.records import Rental, Staff

CONDITIONS = ("new", "good", "worn", "damaged")


@dataclass(frozen=True)
class ReturnOutcome:
    rental: Rental
    late_hours: int
    late_fee_cents: int
    damage_cents: int
    sent_to_service: bool

    @property
    def charges_cents(self) -> int:
        return self.late_fee_cents + self.damage_cents


def return_item(
    desk: Desk,
    conn: sqlite3.Connection,
    rental_id: int,
    *,
    condition: str,
    staff: Staff,
    damage_cents: int = 0,
    damage_note: str = "",
) -> ReturnOutcome:
    """Close an open rental, work out its late fee and record any damage.

    The deposit is settled by the caller with :func:`shop_domain.deposits.settle`,
    because how it is paid back depends on how it was taken.
    """
    if condition not in CONDITIONS:
        raise InvalidRequest(f"unknown condition {condition!r}")
    if damage_cents < 0:
        raise InvalidRequest("damage cannot be negative")
    if damage_cents and not damage_note.strip():
        raise InvalidRequest("describe the damage that is charged")
    now = desk.clock.now()
    rental = rentals.get(conn, rental_id)
    if not rental.is_open:
        raise InvalidRequest(f"rental {rental_id} is {rental.status}")
    item = items.get(conn, rental.item_id)
    category = categories.get(conn, item.category_id)
    late = fees.late_fee(
        rental.due_at,
        now,
        grace=timedelta(minutes=desk.settings.late_grace_minutes),
        hourly_cents=category.hourly_late_cents,
        daily_cap_cents=category.daily_late_cap_cents,
    )
    closed = rentals.close(
        conn,
        rental_id,
        returned_at=now,
        condition_in=condition,
        late_fee_cents=late.cents,
        damage_cents=damage_cents,
        closed_by=staff.id,
        now=now,
    )
    if damage_cents or damage_note.strip():
        damage.add(
            conn,
            rental_id=rental_id,
            item_id=item.id,
            description=damage_note.strip(),
            cost_cents=damage_cents,
            now=now,
            created_by=staff.id,
        )
    items.change(conn, item.id, now, condition=condition)
    used = items.bump_usage(conn, item.id, now)
    to_service = condition == "damaged"
    if to_service:
        maintenance.open_record(
            conn,
            item_id=item.id,
            reason=f"returned damaged with rental {rental_id}",
            now=now,
            opened_by=staff.id,
        )
        items.set_status(conn, item.id, "maintenance", now)
    else:
        items.set_status(conn, item.id, "available", now)
    audit.write(
        conn,
        actor=staff.username,
        action="rental.return",
        entity="rental",
        entity_id=rental_id,
        now=now,
        late_fee=late.cents,
        damage=damage_cents,
        condition=condition,
        uses=used,
    )
    return ReturnOutcome(
        rental=closed,
        late_hours=late.hours,
        late_fee_cents=late.cents,
        damage_cents=damage_cents,
        sent_to_service=to_service,
    )
