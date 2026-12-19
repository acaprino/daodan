"""Draining the outbox."""

from __future__ import annotations

import logging

from shop_jobs.base import JobContext
from shop_jobs.mailer import DeliveryError, FolderMailer, Mailer
from shop_store import notifications

log = logging.getLogger(__name__)


def send_pending(ctx: JobContext, mailer: Mailer | None = None) -> int:
    """Send what is due, oldest first; failures are retried on the next run."""
    chosen = mailer or FolderMailer(ctx.jobs.mail_dir)
    sent = 0
    while sent < ctx.jobs.max_send_per_run:
        now = ctx.desk.clock.now()
        with ctx.desk.db.reading() as conn:
            batch = notifications.pending(conn, now, min(ctx.jobs.batch, 100))
        if not batch:
            break
        for message in batch:
            try:
                ref = chosen.send(ctx.settings.shop_email, message)
            except DeliveryError as exc:
                log.warning("message %s to %s failed: %s", message.id, message.recipient, exc)
                with ctx.desk.db.transaction() as conn:
                    notifications.mark_failed(conn, message.id, str(exc))
                continue
            with ctx.desk.db.transaction() as conn:
                notifications.mark_sent(conn, message.id, ctx.desk.clock.now())
            log.debug("message %s delivered as %s", message.id, ref)
            sent += 1
        if len(batch) < min(ctx.jobs.batch, 100):
            break
    return sent
