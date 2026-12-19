"""Housekeeping: items due for service, old tokens and old messages."""

from __future__ import annotations

from datetime import timedelta

from shop_domain import service
from shop_domain.errors import DomainError
from shop_jobs.base import JobContext, log
from shop_store import categories, items, notifications, ts
from shop_store import staff as staff_store
from shop_store.errors import Conflict


def flag_service(ctx: JobContext) -> int:
    """Send to service every available item that reached its category's rental count."""
    flagged = 0
    with ctx.desk.db.transaction() as conn:
        for item in items.due_for_service(conn):
            category = categories.get(conn, item.category_id)
            reason = f"routine service after {item.rentals_since_service} rentals"
            try:
                service.send_to_service(ctx.desk, conn, item.id, reason, None)
            except (DomainError, Conflict) as exc:
                log.info("item %s not sent to service: %s", item.serial, exc)
                continue
            flagged += 1
            log.info("item %s (%s) sent to service", item.serial, category.code)
    return flagged


def clean(ctx: JobContext) -> int:
    now = ctx.desk.clock.now()
    with ctx.desk.db.transaction() as conn:
        tokens = staff_store.purge_expired_tokens(conn, now)
        cutoff = now - timedelta(days=ctx.jobs.keep_sent_days)
        messages = notifications.purge_sent_before(conn, ts(cutoff))
    return tokens + messages
