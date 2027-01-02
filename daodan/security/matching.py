"""OSV matching for one installed or resolved coordinate. No storage or project dependencies."""
from __future__ import annotations

from collections import defaultdict

from daodan.core.graph_algorithms import strongly_connected_components
from daodan.core.versions import in_interval, parse_version, release_key


_EVENT_ORDER = {"fixed": 0, "limit": 0, "introduced": 1, "last_affected": 2}


def _intervals(eco, interval):
    """OSV's zero sentinel, inclusive last_affected and exclusive fixed/limit boundaries. An event said twice counts once,
    and a range that one release introduces and fixes is empty: RustSec writes so a series whose first release is safe."""
    events = []
    for place, event in enumerate(interval["events"]):
        [(kind, text)] = event.items()
        if kind not in _EVENT_ORDER:
            raise ValueError("unsupported event")
        value = None if kind == "introduced" and text == "0" else parse_version(eco, text)
        if event not in interval["events"][:place]:
            events.append((value, kind, text, place))
    active = False
    lower = None
    events = iter(sorted(events, key=lambda e: (e[0] is not None, e[0], _EVENT_ORDER[e[1]])))
    for value, kind, text, place in events:
        if kind == "introduced":
            if not active:
                lower = value
            active = True
        elif active:
            yield lower, value, kind == "last_affected", text if kind == "fixed" else None
            active = False
        else:
            opened = next(events, None)
            if opened is None or opened[:2] != (value, "introduced") or opened[3] > place:
                raise ValueError("OSV interval without introduction")
    if active:
        yield lower, None, False, None


def affected(eco, version, advisory):
    """Union of explicit releases and intervals for a selected version. Only its own interval gives a fix."""
    current = parse_version(eco, version)
    matched = version in advisory["versions"]
    unknown = False
    fixes = set()
    if not matched and advisory["versions"]:
        identity = release_key(eco, version)
        for candidate in advisory["versions"]:
            try:
                if identity == release_key(eco, candidate):
                    matched = True
                    break
            except ValueError:
                unknown = True
    for interval in advisory["ranges"]:
        try:
            for lower, upper, inclusive, fix in _intervals(eco, interval):
                if not in_interval(current, lower, upper, inclusive=inclusive):
                    continue
                matched = True
                if fix:
                    fixes.add(fix)
        except (ValueError, TypeError, KeyError):
            unknown = True
    if not matched and (unknown or not (advisory["ranges"] or advisory["versions"])):
        raise ValueError("uncomparable affected versions")
    return matched, sorted(fixes)


def possible(requirement, advisory):
    """Give one published witness when available. An interval overlap does not imply a release exists."""
    unknown = False
    for candidate in advisory["versions"]:
        try:
            if requirement.accepts(candidate):
                return {"version": candidate}
        except (ValueError, TypeError):
            unknown = True
    for interval in advisory["ranges"]:
        try:
            for lower, upper, inclusive, _ in _intervals(requirement.ecosystem, interval):
                if requirement.intersects(lower, upper, inclusive=inclusive):
                    return {"introduced": str(lower) if lower is not None else "0",
                            "last_affected" if inclusive else "before": str(upper) if upper is not None else None}
        except (ValueError, TypeError, KeyError):
            unknown = True
    if unknown or not (advisory["ranges"] or advisory["versions"]):
        raise ValueError("uncomparable affected versions")
    return None


def groups(matches):
    """Collapse overlapping OSV aliases only among records affecting this exact coordinate.

    Alias relationships are symmetric, so each connected component is one finding.
    """
    aliases = defaultdict(set)
    sources = {}
    for advisory, fixes in matches:
        ident = advisory["id"]
        aliases[ident].update(advisory["aliases"])
        for alias in advisory["aliases"]:
            aliases[alias].add(ident)
        source = sources.setdefault(ident, {
            "url": "https://osv.dev/vulnerability/" + ident, "source": advisory["source"],
            "severity": advisory.get("severity"), "modified": advisory["modified"], "fixed": []})
        source["fixed"] = sorted(set(source["fixed"]) | set(fixes))

    for ids in strongly_connected_components(aliases, aliases.__getitem__):
        records = {i: sources[i] for i in ids if i in sources}
        cves = [i for i in ids if i.startswith("CVE-")]
        primary = cves[0] if cves else next((i for i in ids if i.startswith("GHSA-")), next(iter(records)))
        yield primary, cves, records
