"""One private cache per updater. WAL readers keep their edition while a writer replaces a source."""
from __future__ import annotations

import os
import sqlite3
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import ExitStack, contextmanager
from pathlib import Path

from daodan.core import confinement
from daodan.core.database_identity import database_stamp
from daodan.core.shared import shared_cache_dir
from daodan.security import sources
from daodan.security.sources import ECOSYSTEMS, FEEDS, SOURCES, key

STALE = 86400
SCHEMA = """
CREATE TABLE IF NOT EXISTS feeds (
    feed TEXT PRIMARY KEY, etag TEXT, checked INTEGER, updated INTEGER, count INTEGER, error TEXT
);
CREATE TABLE IF NOT EXISTS records (feed TEXT NOT NULL, name TEXT NOT NULL, payload TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS lookup ON records(feed,name);
CREATE TABLE IF NOT EXISTS replica (
    id INTEGER PRIMARY KEY CHECK(id=1), public_key TEXT NOT NULL, issued INTEGER NOT NULL
);
"""


def database() -> Path:
    folder = os.getenv("DAODAN_SECURITY_DIR")
    if folder and not Path(folder).is_absolute():
        raise ValueError("DAODAN_SECURITY_DIR must be absolute")
    return (Path(folder) if folder else shared_cache_dir() / "security") / "advisories.sqlite3"


@contextmanager
def connect(path: Path, *, write=False):
    for file in (path, Path(str(path) + "-wal"), Path(str(path) + "-shm"), Path(str(path) + "-journal")):
        confinement.reject_link(file)
    if write:
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        db = sqlite3.connect(path, timeout=30)
    else:
        db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, timeout=2)
    try:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA trusted_schema=OFF")
        if write:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript(SCHEMA)
        else:
            db.execute("BEGIN")
        yield db
    finally:
        db.close()


@contextmanager
def writer(path):
    """Serialize refresh cycles with Daodan's crash-released directory lock, never a SQL transaction across HTTP."""
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with confinement.project_lock(path.parent.resolve(), timeout=0), connect(path, write=True) as db:
        yield db


def is_replica(db):
    """Previous v1 clients recorded content digests before key continuity was persisted."""
    if db.execute("SELECT 1 FROM sqlite_schema WHERE name='replica'").fetchone():
        if db.execute("SELECT 1 FROM replica").fetchone():
            return True
    return db.execute("SELECT 1 FROM feeds WHERE etag LIKE 'sha256:%'").fetchone() is not None


def availability(row):
    checked = row.get("checked")
    if not checked:
        return "missing"
    age = time.time() - checked
    if age > STALE or age < -300:
        return "stale"
    return "error" if row.get("error") else "ready"


def status(db):
    by_feed = {row["feed"]: dict(row) for row in db.execute("SELECT * FROM feeds") if row["feed"] in FEEDS}
    for feed in FEEDS:
        row = by_feed.setdefault(feed, {"feed": feed})
        row["state"] = availability(row)
    return by_feed


def _validate(db):
    if [row[0] for row in db.execute("PRAGMA quick_check")] != ["ok"]:
        raise ValueError("catalog integrity check failed")
    counts = dict(db.execute("SELECT feed, count(*) FROM records GROUP BY feed"))
    for feed, row in status(db).items():
        if counts.get(feed, 0) != (row.get("count") or 0) or (row.get("checked") and not row.get("count")):
            raise ValueError(f"incomplete local feed: {feed}")


# The SQLite reader pins one snapshot. Cache only successful checks bracketed by the same
# database, journal and WAL identity. A writer racing the first read disables reuse.
_validated = {}
_gate = threading.Lock()


@contextmanager
def edition(path):
    path = Path(path)
    with connect(path) as db:
        with _gate:
            before = database_stamp(path)
            db.execute("SELECT count(*) FROM feeds").fetchone()
            stamp = database_stamp(path)
            if not stamp or stamp != before or _validated.get(path) != stamp:
                _validate(db)
                if stamp and before == stamp == database_stamp(path):
                    if len(_validated) >= 8:
                        _validated.clear()
                    _validated[path] = stamp
        yield db


def verify(path):
    """Force an uncached verification for explicit operator checks."""
    with connect(path) as db:
        _validate(db)
        return status(db)


def replace(db, feed, rows):
    """Replace records inside the caller's transaction, including removal of withdrawn entries."""
    db.execute("DELETE FROM records WHERE feed=?", (feed,))
    count = db.executemany("INSERT INTO records VALUES (?,?,?)", sources.encode(feed, rows)).rowcount
    if not count:
        raise ValueError("empty feed")
    return count


def record(db, feed, etag, checked, updated, count, error=None):
    db.execute("INSERT OR REPLACE INTO feeds VALUES (?,?,?,?,?,?)", (feed, etag, checked, updated, count, error))


def _refresh(db, feed, stream, headers, previous):
    stamp = int(time.time())
    with db:
        if headers is None or (previous.get("etag") and previous["etag"] == headers.get("ETag")):
            if not previous.get("checked"):
                raise ValueError("unchanged feed without a previous edition")
            total = db.execute("SELECT count(*) FROM records WHERE feed=?", (feed,)).fetchone()[0]
            if total != previous["count"]:
                db.execute("UPDATE feeds SET etag=NULL,error='incomplete local feed' WHERE feed=?", (feed,))
            else:
                db.execute("UPDATE feeds SET checked=?, error=NULL WHERE feed=?", (stamp, feed))
            return
        count = replace(db, feed, sources.rows(stream, feed))
        record(db, feed, headers.get("ETag"), stamp, stamp, count)


def update(path: Path, *, fetch=None):
    """Fetch concurrently, then validate and commit each source independently on the caller's thread."""
    if fetch is None:
        from daodan.security.transport import download
        fetch = download
    with writer(path) as db, ExitStack() as stack, ThreadPoolExecutor(max_workers=3) as pool:
        if is_replica(db):
            raise ValueError("signed mirror cache: use sync or a separate DAODAN_SECURITY_DIR for public sources")
        previous = status(db)
        pending = {}
        for feed, url in FEEDS.items():
            row = previous[feed]
            if feed in sources.HOURLY and row["state"] == "ready" and time.time() - row["checked"] < 3600:
                continue
            stream = stack.enter_context(tempfile.TemporaryFile())
            pending[pool.submit(fetch, url, stream, row.get("etag"))] = feed, stream
        for future in as_completed(pending):
            feed, stream = pending[future]
            try:
                _refresh(db, feed, stream, future.result(), previous[feed])
            except Exception as error:  # an upstream or its parser must not interrupt unrelated sources
                with db:
                    db.execute("INSERT INTO feeds(feed,error) VALUES (?,?) ON CONFLICT(feed) DO UPDATE SET error=excluded.error",
                               (feed, f"{type(error).__name__}: {error}"[:240]))
            finally:
                stream.close()
        return status(db)


def copy_catalog(source: Path, destination: Path):
    """SQLite's online backup includes committed WAL data. Publish a checked copy without replacing any cache."""
    confinement.reject_link_chain(destination.parent)
    destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with confinement.project_lock(destination.parent.resolve(), timeout=0):
        for suffix in ("", "-wal", "-shm", "-journal"):
            if confinement.reject_link(Path(str(destination) + suffix)) is not None:
                raise ValueError("use a new destination for the catalog copy")
        with tempfile.TemporaryDirectory(dir=destination.parent) as folder:
            temp = Path(folder) / "catalog.sqlite"
            temp.touch(mode=0o600)
            with edition(source) as reader:
                target = sqlite3.connect(temp)
                try:
                    reader.backup(target)
                    target.execute("PRAGMA journal_mode=DELETE")
                    target.row_factory = sqlite3.Row
                    _validate(target)
                    feeds = status(target)
                finally:
                    target.close()
            os.link(temp, destination)
            return feeds
