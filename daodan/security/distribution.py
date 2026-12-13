"""One-way replication. A signed manifest commits to the compressed bytes of each source."""
from __future__ import annotations

import gzip
import hashlib
import io
import json
import os
import stat
import tempfile
import time
import urllib.error
from contextlib import ExitStack
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from daodan.core import confinement
from daodan.security import catalog, sources, transport

FORMAT = "daodan/security-feed/v1"
INDEX = "/v1/index.json"
SIGNATURE = "X-Daodan-Signature"


def signing_key(path: Path):
    """Install a complete, private key once. Never replace an existing trust root."""
    path.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    with confinement.project_lock(path.parent.resolve(), timeout=0):
        info = confinement.reject_link(path)
        if info is None:
            key = Ed25519PrivateKey.generate()
            fd, temp = tempfile.mkstemp(dir=path.parent)
            try:
                with os.fdopen(fd, "wb") as stream:
                    stream.write(key.private_bytes_raw())
                    stream.flush()
                    os.fsync(stream.fileno())
                os.link(temp, path)
            finally:
                Path(temp).unlink(missing_ok=True)
            return key
        if not stat.S_ISREG(info.st_mode) or info.st_size != 32 or (os.name != "nt" and info.st_mode & 0o077):
            raise ValueError("the signing key must be a private, 32-byte file")
        return Ed25519PrivateKey.from_private_bytes(path.read_bytes())


def resource(feed, digest=None):
    prefix = f"by-sha256/{digest}/" if digest else ""
    return f"/v1/{prefix}{feed}.jsonl.gz"


def _bundle(db, feed, expected):
    stream = io.BytesIO()
    rows = db.execute("SELECT name,payload FROM records WHERE feed=? ORDER BY name,rowid", (feed,))
    count = 0
    with gzip.GzipFile(fileobj=stream, mode="wb", compresslevel=3, mtime=0) as compressed:
        for name, payload in rows:
            compressed.write(f"[{json.dumps(name)},{payload}]\n".encode())
            count += 1
    if not count or count != expected:
        raise ValueError(f"incomplete local feed: {feed}")
    return stream.getvalue()


def publish(path, key, previous, *, immutable=False):
    """Build a full immutable generation before switching the HTTP handler to it."""
    files, feeds = {}, {}
    with catalog.edition(path) as db:
        if catalog.is_replica(db):
            raise ValueError("cannot publish a mirror cache")
        for feed, row in catalog.status(db).items():
            if not row.get("checked"):
                continue
            url = resource(feed)
            token = row["etag"], row["updated"], row["count"]
            if row["etag"] and url in previous and previous[url][0] == token:
                files[url] = previous[url]
            else:
                files[url] = token, _bundle(db, feed, row["count"])
            feeds[feed] = {"sha256": hashlib.sha256(files[url][1]).hexdigest(), "count": row["count"],
                           "checked": row["checked"], "updated": row["updated"], "failed": bool(row["error"])}
    if not feeds:
        raise ValueError("no catalog sources available")
    notice = Path(__file__).with_name("NOTICE.txt").read_text(encoding="utf-8")
    index = {"schema": FORMAT, "issued": int(time.time()), "feeds": feeds, "sources": sources.SOURCES, "notice": notice}
    if immutable:
        # Keep the last two generations by reference. Unchanged bytes are shared, legacy paths stay current.
        index["immutable"] = True
        old = json.loads(previous[INDEX][1])["feeds"] if previous else {}
        for feed, row in old.items():
            files[resource(feed, row["sha256"])] = previous[resource(feed)]
        for feed, row in feeds.items():
            files[resource(feed, row["sha256"])] = files[resource(feed)]
    _validate(index)
    body = json.dumps(index, sort_keys=True).encode()
    files[INDEX] = key.sign(body).hex(), body
    return files


def _validate(index):
    if not isinstance(index, dict) or index.get("schema") != FORMAT:
        raise ValueError("unsupported catalog schema")
    issued, feeds = index.get("issued"), index.get("feeds")
    if type(issued) is not int or not -300 <= time.time() - issued <= catalog.STALE:
        raise ValueError("expired or future catalog")
    if not isinstance(feeds, dict) or not feeds or not feeds.keys() <= sources.FEEDS.keys():
        raise ValueError("invalid catalog sources")
    for row in feeds.values():
        if not isinstance(row, dict) or any(type(row.get(k)) is not int for k in ("checked", "updated", "count")):
            raise ValueError("invalid feed metadata")
        digest = row.get("sha256")
        if (not 0 < row["updated"] <= row["checked"] <= issued or not 0 < row["count"] <= 10_000_000
                or type(row.get("failed")) is not bool or not isinstance(digest, str)
                or len(digest) != 64 or not set(digest) <= set("0123456789abcdef")):
            raise ValueError("invalid feed metadata")


def _manifest(fetch, url, key):
    stream = io.BytesIO()
    headers = fetch(url + INDEX, stream)
    body = stream.read(transport.INDEX_LIMIT + 1)
    if len(body) > transport.INDEX_LIMIT:
        raise ValueError("manifest too large")
    key.verify(bytes.fromhex(headers.get(SIGNATURE, "")), body)
    index = json.loads(body)
    _validate(index)
    return index


def _changes(db, index, public_key):
    last = db.execute("SELECT public_key,issued FROM replica").fetchone()
    if not last and not catalog.is_replica(db) and db.execute("SELECT 1 FROM feeds WHERE checked IS NOT NULL").fetchone():
        raise ValueError("use a separate DAODAN_SECURITY_DIR for a signed mirror")
    if last and last["public_key"] != public_key:
        raise ValueError("mirror key changed: provision a separate trusted cache")
    if last and last["issued"] > index["issued"]:
        raise ValueError("catalog rollback refused")
    existing = catalog.status(db)
    for feed, row in index["feeds"].items():
        local = existing[feed]
        if any(row[k] < (local.get(k) or 0) for k in ("checked", "updated")):
            raise ValueError("catalog rollback refused")
        if local.get("etag") == "sha256:" + row["sha256"]:
            if local["count"] != row["count"]:
                raise ValueError("record count mismatch")
            if db.execute("SELECT count(*) FROM records WHERE feed=?", (feed,)).fetchone()[0] == row["count"]:
                continue
        yield feed


def _rows(stream):
    with gzip.GzipFile(fileobj=stream) as raw:
        for line in sources.bounded_lines(raw):
            pair = json.loads(line)
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError("invalid feed row")
            yield pair


class _EditionChanged(ValueError):
    """Only a vanished bundle or digest mismatch warrants reading the signed manifest again."""


def sync(path, server, public_key, *, fetch=None, token=None):
    """Authenticate before parsing. Stage and hash downloads before the single atomic SQL commit."""
    url = transport.mirror(server)
    key = Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_key))
    public_key = key.public_bytes_raw().hex()
    fetch = fetch or transport.subscriber(url, token=token)
    index = _manifest(fetch, url, key)
    with catalog.writer(path) as db:
        try:
            return _apply(db, fetch, url, public_key, index)
        except _EditionChanged:
            fresh = _manifest(fetch, url, key)
            if fresh["feeds"] == index["feeds"] or fresh["issued"] < index["issued"]:
                raise
            return _apply(db, fetch, url, public_key, fresh)


def _apply(db, fetch, url, public_key, index):
    with ExitStack() as stack:
        staged = {}
        for feed in list(_changes(db, index, public_key)):
            stream = stack.enter_context(tempfile.TemporaryFile())
            digest = index["feeds"][feed]["sha256"]
            try:
                fetch(url + resource(feed, digest if index.get("immutable") is True else None), stream)
            except urllib.error.HTTPError as error:
                if error.code != 404:
                    raise
                error.close()
                raise _EditionChanged("feed edition expired") from error
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise _EditionChanged("invalid feed digest")
            stream.seek(0)
            staged[feed] = stream
        _validate(index)
        with db:
            db.execute("BEGIN IMMEDIATE")
            for feed, row in index["feeds"].items():
                if feed in staged and catalog.replace(db, feed, _rows(staged[feed])) != row["count"]:
                    raise ValueError("record count mismatch")
                catalog.record(db, feed, "sha256:" + row["sha256"], row["checked"], row["updated"], row["count"],
                               "upstream update failed" if row["failed"] else None)
            for feed in sources.FEEDS.keys() - index["feeds"].keys():
                db.execute("UPDATE feeds SET error='source missing from server' WHERE feed=?", (feed,))
            db.execute("INSERT OR REPLACE INTO replica VALUES (1,?,?)", (public_key, index["issued"]))
        return catalog.status(db)
