"""Unified network address and URL guard shared by egress, container proxy, registry pinning, and LLM endpoints.

Single source of truth for deciding whether an IP address is publicly routable on the global Internet (blocking
private, loopback, link-local, CGNAT/Tailscale, multicast, unspecified, reserved, IPv4-mapped IPv6, 6to4, Teredo,
and NAT64 well-known prefix 64:ff9b::/96 addresses), validating outbound URLs, and blocking unsafe HTTP redirects.
Zero regular expressions (`tests/test_codebase_map_patterns.py`).
"""
from __future__ import annotations

import http.client
import urllib.error
import urllib.parse
import urllib.request

from daodan.core.egress_proxy import (
    IPAddress,
    NAT64_WELL_KNOWN,
    connect_public,
    effective_ip,
    is_non_public_ip,
    is_public_ip,
    parse_ip,
)

__all__ = [
    "IPAddress",
    "NAT64_WELL_KNOWN",
    "PublicHTTPHandler",
    "PublicHTTPSHandler",
    "SafeRedirectHandler",
    "dial_public",
    "effective_ip",
    "is_non_public_ip",
    "is_public_ip",
    "parse_ip",
    "safe_opener",
    "url_origin",
    "validate_url",
]


def url_origin(url: str) -> tuple[str, str]:
    """Normalized `(scheme, host[:port])` of `url`, lowercased with default port omitted."""
    parts = urllib.parse.urlsplit(url.strip())
    scheme = parts.scheme.lower()
    host = (parts.hostname or "").lower()
    if ":" in host:
        host = f"[{host}]"
    try:
        port = parts.port
    except ValueError:
        port = None
    default = 443 if scheme == "https" else 80 if scheme == "http" else None
    netloc = f"{host}:{port}" if port is not None and port != default else host
    return scheme, netloc


def validate_url(url: str, *, allow_http: bool = False, allow_local: bool = False) -> urllib.parse.SplitResult:
    """Validate an outbound URL's scheme, hostname, and (when literal) IP address; raises ValueError if unsafe."""
    if not isinstance(url, str) or not url.strip():
        raise ValueError("URL must be a non-empty string")
    parts = urllib.parse.urlsplit(url.strip())
    scheme = parts.scheme.lower()
    allowed_schemes = ("https", "http") if allow_http else ("https",)
    if scheme not in allowed_schemes:
        raise ValueError(f"disallowed URL scheme {scheme!r}: expected {' or '.join(allowed_schemes)}")
    host = parts.hostname
    if not host:
        raise ValueError("URL is missing a hostname")
    if any(ch in url for ch in ("\r", "\n", "\x00")):
        raise ValueError("URL contains control characters")
    if not allow_local:
        if host.lower() in ("localhost", "localhost.") or host.lower().endswith(".localhost"):
            raise ValueError(f"refused local hostname {host!r}")
        if is_non_public_ip(host):
            raise ValueError(f"refused non-public IP address {host!r}")
    return parts


class SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Redirect handler that validates destination schemes/hosts and strips Authorization on cross-origin hops."""

    def __init__(self, *, allow_http: bool = False, allow_local: bool = False):
        super().__init__()
        self._allow_http = allow_http
        self._allow_local = allow_local

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urljoin(req.full_url, newurl)
        src_scheme, src_netloc = url_origin(req.full_url)
        try:
            dst = validate_url(target, allow_http=self._allow_http, allow_local=self._allow_local)
        except ValueError as error:
            raise urllib.error.URLError(f"blocked redirect: {error}") from error
        if src_scheme == "https" and dst.scheme.lower() != "https":
            raise urllib.error.URLError("blocked HTTPS-to-HTTP redirect downgrade")
        redirected = super().redirect_request(req, fp, code, msg, headers, target)
        if redirected is not None and url_origin(target) != (src_scheme, src_netloc):
            for key in list(redirected.headers):
                if key.lower() == "authorization":
                    del redirected.headers[key]
            for key in list(redirected.unredirected_hdrs):
                if key.lower() == "authorization":
                    del redirected.unredirected_hdrs[key]
        return redirected


def dial_public(address: tuple[str, int], timeout: float | None = None, source_address: object = None):
    """Connect only to a publicly routable IP resolved at connect time (blocks DNS rebinding)."""
    sock = connect_public(*address, timeout=30.0 if timeout is None else float(timeout))
    if sock is None:
        raise OSError(f"{address[0]!r} has no public address")
    return sock


class PublicHTTPHandler(urllib.request.HTTPHandler):
    """HTTP handler that pins direct connections to publicly routable IPs while leaving proxy tunnels intact."""

    def __init__(self, dialer=dial_public):
        super().__init__()
        self._dialer = dialer

    def http_open(self, req):
        if req.has_proxy() or getattr(req, "_tunnel_host", None):
            return super().http_open(req)

        def connection(*args, **kwargs):
            client = http.client.HTTPConnection(*args, **kwargs)
            client._create_connection = self._dialer
            return client

        return self.do_open(connection, req)


class PublicHTTPSHandler(urllib.request.HTTPSHandler):
    """HTTPS handler that pins direct connections to publicly routable IPs while leaving proxy tunnels intact."""

    def __init__(self, dialer=dial_public):
        super().__init__()
        self._dialer = dialer

    def https_open(self, req):
        # A configured HTTPS proxy owns DNS for its tunnel. Never replace its transport or trust store.
        if req.has_proxy() or getattr(req, "_tunnel_host", None):
            return super().https_open(req)

        def connection(*args, **kwargs):
            client = http.client.HTTPSConnection(*args, **kwargs)
            # HTTPSConnection has no public dialer argument. This is its stdlib socket factory seam.
            # Keep the original host for TLS certificate checks, SNI and the Host header.
            client._create_connection = self._dialer
            return client

        return self.do_open(connection, req)


def safe_opener(*, allow_http: bool = False, allow_local: bool = False) -> urllib.request.OpenerDirector:
    """Build a `urllib.request.OpenerDirector` enforcing `SafeRedirectHandler` and public-IP connect pinning."""
    handlers: list[urllib.request.BaseHandler] = [
        SafeRedirectHandler(allow_http=allow_http, allow_local=allow_local),
    ]
    if not allow_local:
        handlers.append(PublicHTTPSHandler())
        if allow_http:
            handlers.append(PublicHTTPHandler())
    return urllib.request.build_opener(*handlers)
