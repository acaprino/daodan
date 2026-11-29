"""Unified network address and URL guard shared by egress, container proxy, registry pinning, and LLM endpoints.

Single source of truth for deciding whether an IP address is publicly routable on the global Internet (blocking
private, loopback, link-local, CGNAT/Tailscale, multicast, unspecified, reserved, IPv4-mapped IPv6, 6to4, Teredo,
and NAT64 well-known prefix 64:ff9b::/96 addresses), validating outbound URLs, and blocking unsafe HTTP redirects.
Zero regular expressions (`tests/test_codebase_map_patterns.py`).
"""
from __future__ import annotations

import ipaddress
import socket
import urllib.error
import urllib.parse
import urllib.request

NAT64_WELL_KNOWN = ipaddress.IPv6Network("64:ff9b::/96")
IPAddress = ipaddress.IPv4Address | ipaddress.IPv6Address


def parse_ip(text: str) -> IPAddress | None:
    """Parse an IPv4 or IPv6 literal (stripping optional `[...]` brackets and `%zone` suffix); None if not an IP."""
    if not isinstance(text, str):
        return None
    cleaned = text.strip()
    if cleaned.startswith("[") and cleaned.endswith("]"):
        cleaned = cleaned[1:-1]
    cleaned = cleaned.split("%", 1)[0]
    if not cleaned:
        return None
    try:
        return ipaddress.ip_address(cleaned)
    except ValueError:
        return None


def effective_ip(ip: IPAddress) -> IPAddress:
    """Unwrap embedded IPv4 addresses carried inside IPv6 transition forms (mapped, NAT64, 6to4, Teredo)."""
    if isinstance(ip, ipaddress.IPv6Address):
        if ip.ipv4_mapped is not None:
            return ip.ipv4_mapped
        if ip in NAT64_WELL_KNOWN:
            return ipaddress.IPv4Address(int(ip) & 0xFFFFFFFF)
        if ip.sixtofour is not None:
            return ip.sixtofour
        if ip.teredo is not None:
            return ip.teredo[1]
    return ip


def is_public_ip(text: str) -> bool:
    """True iff `text` is a valid IP address on the public global Internet (never private/loopback/CGNAT/multicast/NAT64)."""
    ip = parse_ip(text)
    if ip is None:
        return False
    target = effective_ip(ip)
    return (
        target.is_global
        and not target.is_private
        and not target.is_loopback
        and not target.is_link_local
        and not target.is_multicast
        and not target.is_reserved
        and not target.is_unspecified
    )


def is_non_public_ip(text: str) -> bool:
    """True iff `text` is a valid IP literal that is NOT publicly routable; invalid text returns False."""
    return parse_ip(text) is not None and not is_public_ip(text)


def url_origin(url: str) -> tuple[str, str]:
    """Normalized `(scheme, netloc)` of `url`, lowercased."""
    parts = urllib.parse.urlsplit(url.strip())
    return parts.scheme.lower(), parts.netloc.lower()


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


def resolve_public(host: str, port: int) -> tuple[str, int] | None:
    """Resolve `host:port` and return the first TCP `(ip, port)` whose address passes `is_public_ip`, else None."""
    cleaned = host.strip("[]")
    if parse_ip(cleaned) is not None:
        return (cleaned, port) if is_public_ip(cleaned) else None
    try:
        infos = socket.getaddrinfo(cleaned, port, type=socket.SOCK_STREAM)
    except OSError:
        return None
    for info in infos:
        candidate = info[4][0]
        if is_public_ip(candidate):
            return info[4][:2]
    return None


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
        if redirected is not None and (dst.scheme.lower(), dst.netloc.lower()) != (src_scheme, src_netloc):
            for key in list(redirected.headers):
                if key.lower() == "authorization":
                    del redirected.headers[key]
            for key in list(redirected.unredirected_hdrs):
                if key.lower() == "authorization":
                    del redirected.unredirected_hdrs[key]
        return redirected


def safe_opener(*, allow_http: bool = False, allow_local: bool = False) -> urllib.request.OpenerDirector:
    """Build a `urllib.request.OpenerDirector` enforcing `SafeRedirectHandler`."""
    return urllib.request.build_opener(SafeRedirectHandler(allow_http=allow_http, allow_local=allow_local))
