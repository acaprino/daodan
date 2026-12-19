"""Letting go of reservations nobody collected."""

from __future__ import annotations

from datetime import timedelta

from shop_domain import notices
from shop_jobs.base import JobContext
from shop_store import audit, customers, items, notifications, reservations, ts


def expire_holds(ctx: JobContext) -> int:
    """Let go of held reservations whose hold window has passed.

    Each one is handled in a transaction of its own, so the counter is not kept
    waiting while a long list is worked through.
    """
    now = ctx.desk.clock.now()
    cutoff = now - timedelta(hours=ctx.jobs.reservation_hold_hours)
    with ctx.desk.db.reading() as conn:
        due = reservations.held_starting_before(conn, ts(cutoff))
    expired = 0
    for booking in due:
        with ctx.desk.db.transaction() as conn:
            reservations.set_status(conn, booking.id, "expired", now)
            expired += 1
            audit.write(
                conn,
                actor="jobs",
                action="reservation.expire",
                entity="reservation",
                entity_id=booking.id,
                now=now,
            )
            customer = customers.get(conn, booking.customer_id)
            if not customer.email:
                continue
            item = items.get(conn, booking.item_id)
            message = notices.hold_ended(
                ctx.settings, customer.full_name, item.name, booking.start_at
            )
            notifications.enqueue(
                conn,
                kind="hold_ended",
                dedupe_key=f"hold_ended:{booking.id}",
                recipient=customer.email,
                subject=message.subject,
                body=message.body,
                now=now,
                customer_id=customer.id,
            )
    return expired
