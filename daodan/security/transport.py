"""Outbound policy of the host updater. The scanner has no HTTP dependency.

Only the publisher reads public sources. Clients receive a base URL explicitly and
request fixed resources there. No destination is derived from project evidence.
"""
from __future__ import annotations

import http.client
import random
import socket
import ssl
import time
import urllib.error
import urllib.request
from datetime import date
from email.utils import parsedate_to_datetime
from urllib.parse import urljoin, urlsplit

from daodan.core import network_guard
from daodan.core.egress_proxy import connect_public
from daodan.security.sources import FEEDS

INDEX_LIMIT = 64 << 10
DOWNLOAD_LIMIT = 768 << 20
RETRY_CODES = {408, 429, 500, 502, 503, 504}
LOOPBACK = {"127.0.0.1", "localhost", "::1"}


def mirror(url: str) -> str:
    """Validate a configured mirror once, even when the caller provides its own HTTP client."""
    if not url or not url.isascii() or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url):
        raise ValueError("invalid server URL")
    local = urlsplit(url).hostname in LOOPBACK
    parts = network_guard.validate_url(url, allow_http=local, allow_local=local)
    if (any(c in url for c in "@?#%\\") or parts.port == 0 or parts.netloc.endswith(":")
            or any(p in (".", "..") for p in parts.path.split("/"))):
        raise ValueError("use a plain HTTPS server URL or loopback HTTP")
    return url.rstrip("/")


class _Redirect(network_guard.SafeRedirectHandler):
    """The stable EPSS filename redirects to a dated snapshot. No other redirect is needed."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urljoin(req.full_url, newurl)
        if req.full_url == FEEDS["epss"]:
            stamp = urlsplit(target).path.removeprefix("/epss_scores-").removesuffix(".csv.gz")
            try:
                dated = date.fromisoformat(stamp).isoformat()
            except ValueError:
                dated = ""
            if dated and target == FEEDS["epss"].replace("current", dated):
                return super().redirect_request(req, fp, code, msg, headers, target)
        raise ValueError("redirect outside the approved security resources")


def _dial(address, timeout, source_address=None):
    """Use the proxy's public-address selection at connect time, including after DNS changes."""
    sock = connect_public(*address, timeout=timeout)
    if sock is None:
        raise ValueError("security server has no public address")
    return sock


class _PublicHTTPS(urllib.request.HTTPSHandler):
    def https_open(self, req):
        # A configured HTTPS proxy owns DNS for its tunnel. Never replace its transport or trust store.
        if req.has_proxy() or getattr(req, "_tunnel_host", None):
            return super().https_open(req)

        def connection(*args, **kwargs):
            client = http.client.HTTPSConnection(*args, **kwargs)
            # HTTPSConnection has no public dialer argument. This is its stdlib socket factory seam.
            # Keep the original host for TLS certificate checks, SNI and the Host header.
            client._create_connection = _dial
            return client

        return self.do_open(connection, req)


def _delay(error, attempt):
    if isinstance(error, urllib.error.HTTPError):
        error.close()
        if error.code not in RETRY_CODES:
            return None
        after = error.headers.get("Retry-After") if error.headers else None
        if after:
            try:
                delay = int(after) if after.isdecimal() else parsedate_to_datetime(after).timestamp() - time.time()
            except (TypeError, ValueError, OverflowError):
                return None
            return max(0, delay) if delay <= 30 else None
    elif isinstance(error, urllib.error.URLError):
        if not isinstance(error.reason, OSError) or isinstance(error.reason, ssl.SSLError):
            return None
    elif not isinstance(error, (TimeoutError, ConnectionError, socket.gaierror, http.client.IncompleteRead)):
        return None
    return random.uniform(0.5, 1) * 2 ** attempt


def _copy(response, output, limit, deadline):
    if response.status != 200:
        raise ValueError("unexpected upstream response")
    length = response.headers.get("Content-Length")
    if length is not None and not 0 <= int(length) <= limit:
        raise ValueError("download too large")
    # read1 returns after one buffered read, so slow transfers also reach the deadline check.
    while chunk := response.read1(min(1 << 20, limit + 1 - output.tell())):
        if time.monotonic() > deadline:
            raise TimeoutError("feed transfer deadline exceeded")
        if output.tell() + len(chunk) > limit:
            raise ValueError("download too large")
        output.write(chunk)
    if length is not None and output.tell() != int(length):
        raise http.client.IncompleteRead(b"")
    output.seek(0)
    return response.headers


def _get(url, output, *, limit, etag=None, local=False, token=None):
    network_guard.validate_url(url, allow_local=local, allow_http=local)
    handlers = [urllib.request.ProxyHandler({})] if local else [_PublicHTTPS()]
    opener = urllib.request.build_opener(_Redirect(), *handlers)
    headers = {"User-Agent": "Daodan-security/1"}
    if token is not None:
        if not token or len(token) > 256 or not token.isascii() or not token.isprintable() or " " in token:
            raise ValueError("invalid mirror token")
        headers["Authorization"] = "Bearer " + token
    if etag:
        headers["If-None-Match"] = etag
    deadline = time.monotonic() + 240
    for attempt in range(3):
        output.seek(0)
        output.truncate()
        try:
            request = urllib.request.Request(url, headers=headers)
            with opener.open(request, timeout=45) as response:
                return _copy(response, output, limit, deadline)
        except (OSError, http.client.HTTPException) as error:
            if isinstance(error, urllib.error.HTTPError) and error.code == 304 and etag:
                error.close()
                return None
            delay = _delay(error, attempt)
            if delay is None or attempt == 2 or time.monotonic() + delay >= deadline:
                raise
            time.sleep(delay)


def download(url, output, etag=None):
    if url not in FEEDS.values():
        raise ValueError("unknown security source")
    limit = DOWNLOAD_LIMIT if url.endswith(".zip") else 64 << 20
    return _get(url, output, limit=limit, etag=etag)


def subscriber(base, *, token=None):
    """A downloader bound to the mirror's index and public feeds, including its configured path."""
    root = mirror(base)
    local = urlsplit(root).hostname in LOOPBACK
    index = root + "/v1/index.json"
    files = {f"{root}/v1/{feed}.jsonl.gz" for feed in FEEDS}

    def immutable(url):
        prefix = root + "/v1/by-sha256/"
        if not url.startswith(prefix):
            return False
        digest, _, name = url[len(prefix):].partition("/")
        return (len(digest) == 64 and set(digest) <= set("0123456789abcdef")
                and root + "/v1/" + name in files)

    def fetch(url, stream):
        if url != index and url not in files and not immutable(url):
            raise ValueError("unknown mirror resource")
        return _get(url, stream, limit=INDEX_LIMIT if url == index else DOWNLOAD_LIMIT, local=local, token=token)
    return fetch
