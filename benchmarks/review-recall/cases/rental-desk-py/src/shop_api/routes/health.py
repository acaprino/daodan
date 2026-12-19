"""Liveness and a short summary for the status bar of the counter CLI."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from shop_api.deps import get_desk
from shop_domain import Desk
from shop_store import items, jobruns, notifications

router = APIRouter(tags=["health"])


@router.get("/health")
def health(desk: Desk = Depends(get_desk)) -> dict[str, object]:
    with desk.db.reading() as conn:
        conn.execute("SELECT 1").fetchone()
        counts = items.count_by_status(conn)
        failed = len(notifications.failed(conn))
        runs = {
            run.job: {"status": run.status, "finished_at": run.finished_at}
            for run in jobruns.latest(conn)
        }
    return {
        "status": "ok",
        "time": desk.clock.now(),
        "shop": desk.settings.shop_name,
        "items": counts,
        "failed_notifications": failed,
        "jobs": runs,
    }
