"""Loopback publisher. A single worker owns updates, request threads see only immutable bytes."""
from __future__ import annotations

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from daodan.security import catalog, distribution, runtime
from daodan.security.access import Access


class Handler(BaseHTTPRequestHandler):
    timeout = 15

    def do_GET(self):
        files = self.server.files
        if self.path == "/healthz":
            self._send(200, b'{"state":"alive"}')
        elif self.path == "/readyz":
            status, health = self.server.readiness(files)
            self._send(status, json.dumps(health).encode())
        elif self.path == "/metrics":
            metrics = {**self.server.access.metrics(), **self.server.readiness(files)[1]}
            self._send(200, json.dumps(metrics).encode())
        elif not self.path.startswith("/v1/"):
            self._send(404, b'{"state":"unknown"}')
        elif (status := self.server.access.authorize(self.headers.get("Authorization", ""))) != 200:
            self._send(status, b'{"state":"denied"}')
        elif self.path in files:
            token, data = files[self.path]
            self._send(200, data, signature=token if self.path == distribution.INDEX else None,
                       compressed=self.path != distribution.INDEX)
        elif self.path == distribution.INDEX or self.path in map(distribution.resource, catalog.FEEDS):
            self._send(503, b'{"state":"unavailable"}')
        else:
            self._send(404, b'{"state":"unknown"}')

    do_HEAD = do_GET

    def _send(self, status, data, *, signature=None, compressed=False):
        if self.path.startswith("/v1/"):
            self.server.access.record(status)
        self.send_response(status)
        if status == 401:
            self.send_header("WWW-Authenticate", "Bearer")
        elif status == 429:
            self.send_header("Retry-After", str(3600 - int(time.time()) % 3600))
        if signature:
            self.send_header(distribution.SIGNATURE, signature)
        self.send_header("Content-Type", "application/gzip" if compressed else "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)


class Publisher(ThreadingHTTPServer):
    """Bound concurrent transfers. The reverse proxy handles external TLS and customer access."""

    def __init__(self, port, *, access_file=None):
        self.access = Access(access_file)
        self.slots = threading.BoundedSemaphore(16)
        self.files = {}
        self.failed = False
        super().__init__(("127.0.0.1", port), Handler)

    def process_request(self, request, client_address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except BaseException:
            self.slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()

    def readiness(self, files):
        index = json.loads(files[distribution.INDEX][1]) if files else {}
        states = {}
        for feed in catalog.FEEDS:
            row = index.get("feeds", {}).get(feed, {})
            states[feed] = catalog.availability({"checked": row.get("checked"), "error": row.get("failed")})
        ready = not self.failed and all(state == "ready" for state in states.values())
        return (200 if ready else 503), {"state": "ready" if ready else "degraded", "issued": index.get("issued"),
                                         "feeds": states, "refresh_failed": self.failed}

    def refresh(self, path, key, *, cached=False):
        try:
            if not cached:
                catalog.update(path)
            edition = distribution.publish(path, key, self.files, immutable=True)
        except Exception:
            self.failed = True
            raise
        self.files = edition
        self.failed = False
        return self.readiness(edition)[1]


def serve(path, port, interval, *, access_file=None):
    key = distribution.signing_key(path.with_name("signing.key"))
    with Publisher(port, access_file=access_file) as server:
        runtime.emit({"url": f"http://127.0.0.1:{server.server_port}", "public_key": key.public_key().public_bytes_raw().hex()})
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            if path.exists():
                try:
                    server.refresh(path, key, cached=True)
                except Exception as error:
                    runtime.failure(error)
            runtime.repeat(lambda: server.refresh(path, key), interval)
        finally:
            server.shutdown()
