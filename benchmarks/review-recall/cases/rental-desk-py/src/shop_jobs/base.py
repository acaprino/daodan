"""What every job receives, and the bookkeeping around a run."""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import timedelta

from shop_config import Settings
from shop_domain import Desk
from shop_jobs.config import JobSettings
from shop_store import jobruns

log = logging.getLogger("shop_jobs")


@dataclass
class JobContext:
    desk: Desk
    jobs: JobSettings

    @property
    def settings(self) -> Settings:
        return self.desk.settings


JobFunction = Callable[[JobContext], int]


def run_logged(name: str, job: JobFunction, ctx: JobContext) -> int:
    """Run ``job``, record the run, and return how many things it handled.

    The scheduler and a manual run may meet; the second one leaves the job alone.
    """
    now = ctx.desk.clock.now()
    with ctx.desk.db.transaction() as conn:
        jobruns.abandon_stale(conn, name, now - timedelta(minutes=ctx.jobs.run_timeout_minutes))
        run_id = jobruns.start(conn, name, now)
    if run_id is None:
        log.info("job %s is still running; skipped", name)
        return 0
    try:
        processed = job(ctx)
    except Exception as exc:
        log.exception("job %s failed", name)
        with ctx.desk.db.transaction() as conn:
            jobruns.finish(
                conn,
                run_id,
                status="failed",
                processed=0,
                message=repr(exc),
                now=ctx.desk.clock.now(),
            )
        raise
    with ctx.desk.db.transaction() as conn:
        jobruns.finish(
            conn, run_id, status="ok", processed=processed, message="", now=ctx.desk.clock.now()
        )
    log.info("job %s handled %d", name, processed)
    return processed
