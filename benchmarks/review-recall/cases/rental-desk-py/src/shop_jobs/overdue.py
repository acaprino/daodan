"""Notices about equipment that has not come back in time."""

from __future__ import annotations

from datetime import timedelta

from shop_domain import notices
from shop_jobs.base import JobContext
from shop_store import categories, customers, items, notifications, rentals, ts


def overdue(ctx: JobContext) -> int:
    """One notice per rental once it is past due and past the grace period."""
    now = ctx.desk.clock.now()
    cutoff = now - timedelta(minutes=ctx.settings.late_grace_minutes)
    queued = 0
    with ctx.desk.db.transaction() as conn:
        for rental in rentals.due_before(conn, str(cutoff)):
            customer = customers.get(conn, rental.customer_id)
            if not customer.email:
                continue
            item = items.get(conn, rental.item_id)
            category = categories.get(conn, item.category_id)
            message = notices.overdue(
                ctx.settings,
                customer.full_name,
                item.name,
                rental.due_at,
                category.hourly_late_cents,
            )
            created = notifications.enqueue(
                conn,
                kind="overdue",
                dedupe_key=f"overdue:{rental.id}:{ts(rental.due_at)}",
                recipient=customer.email,
                subject=message.subject,
                body=message.body,
                now=now,
                customer_id=customer.id,
            )
            queued += created is not None
    return queued
