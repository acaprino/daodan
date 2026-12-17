"""Link types: how an asking point and an offering point of the flows meet, with no tool or framework named.

A link type has a role pair (who asks, who offers), a key made of the raw values a rule or a source reads, and a meeting of
two keys. `REST` is the only one: a route reached and a route declared meet by service, method and path schema; whoever
declares the route (a rule, a source of `find_entry_points`) hands its path as text, and the type reads it with no knowledge
of who wrote it. Tables, queues and events have no type of their own: who writes and who reads one meet on the same node
`store:<store>/<key>` the flows give (`flows.link_facts`), so a `STORE` type would repeat that node.

Standard library only.
"""
from __future__ import annotations

import ipaddress
import re
from typing import Callable, NamedTuple
from urllib.parse import urlsplit


class LinkType(NamedTuple):
    """A link type: its name, its role pair (who asks, who offers), how the raw values a rule reads become a
    key (None: a gap) and how an asking key meets an offering one (None: they do not; higher is closer)."""
    name: str
    pair: tuple[str, str]
    key: Callable[..., tuple | None]
    meet: Callable[[tuple, tuple], tuple | None]


def join(link_type: LinkType, asking: list[dict], offering: list[dict]) -> list[tuple[dict, list[dict]]]:
    """Each asking point (a dict with a `key`) with the offering points it meets best: one is a link,
    several an uncertain link, none a single side."""
    candidates = _route_candidates(offering) if link_type is REST and asking else None
    out = []
    for point in asking:
        possible = candidates(point["key"]) if candidates else offering
        met = [(m, o) for o in possible if (m := link_type.meet(point["key"], o["key"])) is not None]
        best = max((m for m, _ in met), default=None)
        out.append((point, [o for m, o in met if m == best]))
    return out


# A route's segment is text with no grammar: the parameter spellings of the frameworks (`<id>`, `{id}`).
_PATH_PARAMETER = re.compile(r"<[^<>/]*>|\{[^{}/]*\}")


def _holes(text: str) -> str | None:
    """The text with every `${...}` as `\\0`; None when one is not closed."""
    out, i = [], 0
    while i < len(text):
        if not text.startswith("${", i):
            out.append(text[i])
            i += 1
            continue
        depth, j = 0, i + 1
        while j < len(text):
            depth += {"{": 1, "}": -1}.get(text[j], 0)
            if depth == 0:
                break
            j += 1
        if depth:
            return None
        out.append("\0")
        i = j + 1
    return "".join(out)


# The top-level names reserved for hosts that are never public (RFC 6761, RFC 6762, ICANN's `.internal`).
_LOCAL_DOMAINS = ("localhost", "local", "internal", "test")


def _public_host(host: str | None) -> bool:
    """Whether a literal host of a base URL names a machine on the public network: a dotted name outside
    `_LOCAL_DOMAINS`, or a global address. A bare name (`localhost`, a Compose service), a loopback or private
    address and a host with an interpolation can be the project's own server."""
    if not host or "\0" in host:
        return False
    try:
        return ipaddress.ip_address(host).is_global
    except ValueError:
        return "." in host.strip(".") and host.strip(".").rsplit(".", 1)[-1] not in _LOCAL_DOMAINS


def _rest_key(service, method, path) -> tuple | None:
    """(service, METHOD, path schema). The query, the fragment and the base URL before the first segment are not
    part of the key, except the literal host of a public machine (`_public_host`), which stays ahead of the path
    (`//api.github.com/users/{}`): the call asks another system, not a route of the project. A parameter,
    interpolated (`${id}`) or declared (`:id`, `<id>`, `{id}`), is `{}`. A path whose first segment is interpolated
    is computed: a gap."""
    text = None if None in (service, method, path) else _holes(path)
    if text is None:
        return None
    head = text.lstrip("\0")
    try:
        split = urlsplit(head)  # the query and the fragment end the path; `//host` or `scheme://host` is the base URL
    except ValueError:  # a host in brackets that never closes
        return None
    # A scheme with no `//` after it (`items:batch`) is no base URL: it stays a segment.
    based = bool(split.netloc) or bool(split.scheme) and head[len(split.scheme) + 1:].startswith("//")
    rest = split.path if based else (head[:len(split.scheme) + 1] if split.scheme else "") + split.path
    if not rest or (based or head != text) and not rest.startswith("/"):
        return None  # an interpolation glued to what follows it, or nothing after the base
    segments = [s for s in rest.split("/") if s]
    if segments and "\0" in segments[0]:
        return None
    segments = ["{}" if s.startswith(":") else _PATH_PARAMETER.sub("{}", s.replace("\0", "{}")) for s in segments]
    # A route declared under `ANY_SERVICE` is the project's own, whatever base its tool writes before it.
    host = split.hostname if based and service != ANY_SERVICE else None
    return str(service), str(method).upper(), (f"//{host}" if _public_host(host) else "") + "/" + "/".join(segments)


def _segment_grade(asked: str, offered: str) -> int | None:
    """2 the same, 1 a literal filling a parameter, 0 a hole glued to a literal that must equal one, None no."""
    if asked == offered:
        return 2
    if offered == "{}":
        return 1
    if "{}" in asked and "{" not in offered:
        # Both texts are Daodan's own, made by `_rest_key`: segments with `{}` for a hole, no grammar.
        pattern = "".join("[^/]*" if part == "{}" else re.escape(part) for part in re.split(r"(\{\})", asked))
        return 0 if re.fullmatch(pattern, offered) else None
    return None


ANY_SERVICE = "*"  # the service of an offered route no rule names (the tool that declares it does not know it): it meets any
ANY_METHOD = "*"  # the method of a declared route whose tool names no HTTP method: meets any when no explicit method does


def _route_candidates(offering: list[dict]):
    """Inverted index of route segments. Only a literal in the request can safely exclude offers.
    Keep the smallest such posting list plus its parameter alternatives, in original order.
    _rest_meet still decides all matches, grades and ties, including service and method wildcards.
    """
    postings = {}
    for number, item in enumerate(offering):
        service, method, path = item["key"]
        parts = path.strip("/").split("/")
        group = (service, method, len(parts))
        postings.setdefault(group, []).append(number)
        for i, part in enumerate(parts):
            postings.setdefault((*group, i, part), []).append(number)

    def candidates(key):
        service, method, path = key
        parts = path.strip("/").split("/")
        found = []
        for target in dict.fromkeys((service, ANY_SERVICE)):
            for verb in dict.fromkeys((method, ANY_METHOD)):
                group = (target, verb, len(parts))
                best, wild = postings.get(group, ()), ()
                for i, part in enumerate(parts):
                    if not best and not wild:
                        break
                    if "{}" in part:
                        continue
                    exact = postings.get((*group, i, part), ())
                    params = postings.get((*group, i, "{}"), ())
                    if len(exact) + len(params) < len(best) + len(wild):
                        best, wild = exact, params
                found.extend(best)
                found.extend(wild)
        return (offering[i] for i in sorted(found))

    return candidates


def _rest_meet(asked: tuple, offered: tuple) -> tuple | None:
    """Same method (or an offered `ANY_METHOD`) and number of segments, every segment meeting, and the same service or
    an offered `ANY_SERVICE` (the asking side names its service: it is never `*`). The service comes first: a route of
    the asked service before one of `*`, so a declared route only fills where no route of a rule meets. Then an explicit
    method before `ANY_METHOD`, then (True, total) when no hole has to equal a literal, the most literal route first;
    (False, 0) otherwise, so loose candidates tie; a route of `*` meets only the first kind: a hole that would have to
    equal one of its literals is no link to a route no rule vouches for. A call that keeps a public host
    (`_rest_key`) meets no route: the project's routes are declared with no host."""
    if asked[2].startswith("//"):
        return None
    if offered[1] not in (asked[1], ANY_METHOD) or offered[0] not in (asked[0], ANY_SERVICE):
        return None
    calls, routes = asked[2].strip("/").split("/"), offered[2].strip("/").split("/")
    grades = [_segment_grade(call, route) for call, route in zip(calls, routes)] if len(calls) == len(routes) else [None]
    if None in grades:
        return None
    exact, exact_method, strict = offered[0] == asked[0], offered[1] == asked[1], min(grades) >= 1
    if not (exact or strict):
        return None
    # shortcut: the service ranks before the literal, so a rule's `/x/{}` beats a declared `/x/search`, when a measured project shows the declared route was the right one
    return (exact, exact_method, strict, sum(grades) if strict else 0)


REST = LinkType("rest", ("rotta", "offre"), _rest_key, _rest_meet)  # the guide's "method and path schema"
