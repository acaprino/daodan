"""``rentdesk-jobs``: run the background jobs once, or every few minutes."""

from __future__ import annotations

import argparse
import logging
import time
from collections.abc import Sequence

from shop_config import load_settings
from shop_config.logging_setup import configure
from shop_domain import Desk
from shop_jobs import dispatch, expiry, overdue, reminders, totals, upkeep
from shop_jobs.base import JobContext, JobFunction, run_logged
from shop_jobs.config import load_job_settings

log = logging.getLogger("shop_jobs")

JOBS: dict[str, JobFunction] = {
    "expire": expiry.expire_holds,
    "due-soon": reminders.due_soon,
    "overdue": overdue.overdue,
    "pickups": reminders.pickup_tomorrow,
    "send": dispatch.send_pending,
    "totals": totals.close_days,
    "service": upkeep.flag_service,
    "clean": upkeep.clean,
}
# Messages are queued before the outbox is drained, so one run delivers them.
ORDER = ("expire", "due-soon", "overdue", "pickups", "send", "totals", "service", "clean")


def build_context() -> JobContext:
    jobs = load_job_settings()
    settings = load_settings().with_overrides(db_path=jobs.db_path, mail_dir=jobs.mail_dir)
    return JobContext(desk=Desk.open(settings), jobs=jobs)


def run_once(ctx: JobContext, names: Sequence[str]) -> dict[str, int]:
    done: dict[str, int] = {}
    for name in names:
        try:
            done[name] = run_logged(name, JOBS[name], ctx)
        except Exception:  # noqa: BLE001 - one failing job must not stop the others
            done[name] = -1
    return done


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rentdesk-jobs", description=__doc__)
    parser.add_argument("jobs", nargs="*", choices=[*ORDER, "all"], default=["all"])
    parser.add_argument(
        "--every", type=int, default=0, metavar="MINUTES", help="keep running, once every MINUTES"
    )
    parser.add_argument("--log-level", default=None)
    args = parser.parse_args(argv)
    configure(args.log_level)
    names = list(ORDER) if "all" in args.jobs else [n for n in ORDER if n in args.jobs]
    ctx = build_context()
    while True:
        done = run_once(ctx, names)
        failed = [name for name, count in done.items() if count < 0]
        if not args.every:
            return 1 if failed else 0
        time.sleep(args.every * 60)


if __name__ == "__main__":
    raise SystemExit(main())
