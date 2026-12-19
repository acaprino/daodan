"""Messages about equipment due back soon and reservations about to start."""

from __future__ import annotations

from datetime import timedelta

from shop_domain import notices
from shop_jobs.base import JobContext
from shop_store import customers, items, notifications, rentals, reservations, ts


def due_soon(ctx: JobContext) -> int:
    """One reminder per rental, sent the day before it is due."""
    now = ctx.desk.clock.now()
    horizon = now + timedelta(hours=ctx.jobs.reminder_lead_hours)
    queued = 0
    with ctx.desk.db.transaction() as conn:
        for rental in rentals.due_between(conn, ts(now), ts(horizon)):
            customer = customers.get(conn, rental.customer_id)
            if not customer.email:
                continue
            item = items.get(conn, rental.item_id)
            message = notices.due_soon(ctx.settings, customer.full_name, item.name, rental.due_at)
            created = notifications.enqueue(
                conn,
                kind="due_soon",
                dedupe_key=f"due_soon:{rental.id}:{ts(rental.due_at)}",
                recipient=customer.email,
                subject=message.subject,
                body=message.body,
                now=now,
                customer_id=customer.id,
            )
            queued += created is not None
    return queued


def pickup_tomorrow(ctx: JobContext) -> int:
    """Tell customers their reservation is ready, the day before it starts."""
    now = ctx.desk.clock.now()
    horizon = now + timedelta(hours=ctx.jobs.reminder_lead_hours)
    queued = 0
    with ctx.desk.db.transaction() as conn:
        for booking in reservations.starting_between(conn, ts(now), ts(horizon)):
            customer = customers.get(conn, booking.customer_id)
            if not customer.email:
                continue
            item = items.get(conn, booking.item_id)
            message = notices.pickup_tomorrow(
                ctx.settings, customer.full_name, item.name, booking.start_at
            )
            created = notifications.enqueue(
                conn,
                kind="pickup",
                dedupe_key=f"pickup:{booking.id}:{ts(booking.start_at)}",
                recipient=customer.email,
                subject=message.subject,
                body=message.body,
                now=now,
                customer_id=customer.id,
            )
            queued += created is not None
    return queued
