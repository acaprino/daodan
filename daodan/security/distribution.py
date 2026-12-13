"""One-way, project-independent replication. Only the server holds an Ed25519 signing key.

A signed manifest authenticates the compressed feeds. Unlike copying an open SQLite
file this works across WAL checkpoints, and clients only fetch changed data.
"""
from __future__ import annotations

import gzip
import hashlib
import io
import json
import os
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from daodan.security import catalog

FORMAT = "daodan/security-feed/v1"


def signing_key(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        key = Ed25519PrivateKey.generate()
        with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as stream:
            stream.write(key.private_bytes_raw())
    if path.is_symlink() or (os.name != "nt" and path.stat().st_mode & 0o077):
        raise ValueError("the signing key must be private")
    return Ed25519PrivateKey.from_private_bytes(path.read_bytes())


def _bundle(db, feed):
    stream = io.BytesIO()
    with gzip.GzipFile(fileobj=stream, mode="wb", compresslevel=3, mtime=0) as compressed:
        for name, payload in db.execute("SELECT name,payload FROM records WHERE feed=? ORDER BY name,rowid", (feed,)):
            compressed.write(f"[{json.dumps(name)},{payload}]\n".encode())
    return stream.getvalue()


def publish(path, key, previous):
    """Build a full immutable generation before switching the HTTP handler to it."""
    files, feeds = {}, {}
    with catalog.connect(path) as db:
        for feed, row in catalog.status(db).items():
            if not row.get("checked"):
                continue
            url = f"/v1/{feed}.jsonl.gz"
            token = (row["etag"], row["updated"])
            if row["etag"] and url in previous and previous[url][0] == token:
                files[url] = previous[url]
            else:
                files[url] = token, _bundle(db, feed)
            feeds[feed] = {"sha256": hashlib.sha256(files[url][1]).hexdigest(), "count": row["count"],
                           "checked": row["checked"], "updated": row["updated"], "failed": bool(row["error"])}
    body = json.dumps({"schema": FORMAT, "issued": int(time.time()), "feeds": feeds,
                       "sources": catalog.SOURCES, "notice": Path(__file__).with_name("NOTICE.txt").read_text(encoding="utf-8")},
                      sort_keys=True).encode()
    files["/v1/index.json"] = key.sign(body).hex(), body
    return files


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if not self.server.files:
            self.send_error(503, "Catalog is still being prepared")
            return
        item = self.server.files.get(self.path)
        if not item:
            self.send_error(404)
            return
        token, data = item
        self.send_response(200)
        if self.path == "/v1/index.json":
            self.send_header("X-Daodan-Signature", token)
            self.send_header("Content-Type", "application/json")
        else:
            self.send_header("Content-Type", "application/gzip")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def serve(path, port, interval):
    key = signing_key(path.with_name("signing.key"))
    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        server.files = publish(path, key, {}) if path.exists() else {}
        print(json.dumps({"url": f"http://127.0.0.1:{server.server_port}",
                          "public_key": key.public_key().public_bytes_raw().hex()}), flush=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            while True:
                started = time.monotonic()
                feeds = catalog.update(path)
                server.files = publish(path, key, server.files)
                print(json.dumps(feeds), flush=True)
                time.sleep(max(1, interval - (time.monotonic() - started)))
        finally:
            server.shutdown()


def sync(path, server, public_key, *, fetch=catalog.download):
    parts = urlsplit(server)
    if (parts.scheme != "https" and not (parts.scheme == "http" and parts.hostname in ("localhost", "127.0.0.1"))
            or not parts.hostname or parts.username or parts.query or parts.fragment):
        raise ValueError("use an HTTPS server or loopback HTTP")
    url = server.rstrip("/")
    key = Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_key))
    with tempfile.TemporaryFile() as stream:
        headers = fetch(url + "/v1/index.json", stream)
        body = stream.read(65537)
        if len(body) > 65536:
            raise ValueError("manifest too large")
        key.verify(bytes.fromhex(headers["X-Daodan-Signature"]), body)
    index = json.loads(body)
    if index["schema"] != FORMAT or not -300 <= time.time() - index["issued"] <= catalog.STALE:
        raise ValueError("unsupported, expired or future catalog")
    if not index["feeds"] or not set(index["feeds"]) <= catalog.FEEDS.keys():
        raise ValueError("invalid catalog sources")
    with catalog.connect(path, write=True) as db, db:
        db.execute("BEGIN IMMEDIATE")
        existing = catalog.status(db)
        for feed, row in index["feeds"].items():
            local = existing[feed]
            if row["checked"] < (local.get("checked") or 0) or row["updated"] < (local.get("updated") or 0):
                raise ValueError("catalog rollback refused")
            tag = "sha256:" + row["sha256"]
            if local.get("etag") != tag:
                with tempfile.TemporaryFile() as stream:
                    fetch(f"{url}/v1/{feed}.jsonl.gz", stream)
                    if hashlib.file_digest(stream, "sha256").hexdigest() != row["sha256"]:
                        raise ValueError("invalid feed digest")
                    stream.seek(0)
                    db.execute("DELETE FROM records WHERE feed=?", (feed,))
                    with gzip.GzipFile(fileobj=stream) as raw:
                        count = db.executemany("INSERT INTO records VALUES (?,?,?)", (
                            (feed, name, json.dumps(payload, allow_nan=False))
                            for name, payload in map(json.loads, raw))).rowcount
                    if count < 1 or count != row["count"]:
                        raise ValueError("record count mismatch")
            db.execute("INSERT OR REPLACE INTO feeds VALUES (?,?,?,?,?,?)",
                       (feed, tag, row["checked"], row["updated"], row["count"],
                        "upstream update failed" if row["failed"] else None))
        for feed in catalog.FEEDS.keys() - index["feeds"].keys():
            db.execute("UPDATE feeds SET error='source missing from server' WHERE feed=?", (feed,))
        return catalog.status(db)
