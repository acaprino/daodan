"""Bookkeeping of the background jobs, so the desk can see when they last ran."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime

from shop_store.db import fetch_all, insert, parse_ts, parse_ts_or_none, ts


@dataclass(frozen=True)
class JobRun:
    id: int
    job: str
    started_at: datetime
    finished_at: datetime | None
    status: str
    processed: int
    message: str


def start(conn: sqlite3.Connection, job: str, now: datetime) -> int | None:
    """Record a new run; ``None`` when an earlier run of ``job`` has not finished."""
    try:
        return insert(conn, "job_runs", {"job": job, "started_at": ts(now)})
    except sqlite3.IntegrityError:
        return None


def abandon_stale(conn: sqlite3.Connection, job: str, started_before: datetime) -> int:
    """Give up on runs of ``job`` that started long ago and never reported back."""
    cursor = conn.execute(
        "UPDATE job_runs SET status = 'abandoned', finished_at = started_at "
        "WHERE job = ? AND status = 'running' AND started_at < ?",
        (job, ts(started_before)),
    )
    return cursor.rowcount


def finish(
    conn: sqlite3.Connection,
    run_id: int,
    *,
    status: str,
    processed: int,
    message: str,
    now: datetime,
) -> None:
    conn.execute(
        "UPDATE job_runs SET finished_at = ?, status = ?, processed = ?, message = ? WHERE id = ?",
        (ts(now), status, processed, message[:1000], run_id),
    )


def latest(conn: sqlite3.Connection) -> list[JobRun]:
    rows = fetch_all(
        conn,
        "SELECT * FROM job_runs WHERE id IN (SELECT MAX(id) FROM job_runs GROUP BY job) "
        "ORDER BY job",
    )
    return [
        JobRun(
            id=row["id"],
            job=row["job"],
            started_at=parse_ts(row["started_at"]),
            finished_at=parse_ts_or_none(row["finished_at"]),
            status=row["status"],
            processed=row["processed"],
            message=row["message"],
        )
        for row in rows
    ]
