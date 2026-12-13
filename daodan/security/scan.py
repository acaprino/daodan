"""Join evidence owned by Daodan to a single local edition, without project I/O or network calls."""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

from daodan.security import catalog


def _version(eco, value):
    if eco == "pypi":
        from packaging.version import Version
        return Version(value)
    from semver import Version
    return Version.parse(value)


def affected(eco, version, advisory):
    """Match OSV's union of explicit versions and intervals. The version libraries own ordering;
    neither implements OSV's introduced sentinel, last_affected, limit or reintroduction events.
    A fix is the upper boundary of a matching interval, never a promise that an upgrade is safe.
    """
    exact = version in advisory["versions"]
    current = _version(eco, version)
    unknown = False
    matched, fixes = exact, set()
    for interval in advisory["ranges"]:
        try:
            events = []
            for event in interval["events"]:
                [(kind, text)] = event.items()
                if kind not in ("introduced", "fixed", "limit", "last_affected"):
                    raise ValueError("unsupported event")
                value = None if kind == "introduced" and text == "0" else _version(eco, text)
                events.append((value, kind, text))
            active = False
            for value, kind, text in sorted(events, key=lambda e: (e[0] is not None, e[0])):
                if kind == "introduced":
                    if value is not None and current < value:
                        break
                    active = True
                elif current < value or (kind == "last_affected" and current == value):
                    if active and kind == "fixed":
                        fixes.add(text)
                    break
                else:
                    active = False
            matched |= active
        except (ValueError, TypeError, KeyError):
            unknown = True
    if not matched and (unknown or not (advisory["ranges"] or advisory["versions"])):
        raise ValueError("uncomparable affected versions")
    return matched, sorted(fixes)


def inventory(stack, facts, environment, gaps):
    """Preserve distinct modules, markers and evidence kinds. Declarations alone do not prove installation."""
    locks = {(Path(row["path"]).with_name("package.json").as_posix(), row["location"].removeprefix("node_modules/"))
             for unit in facts.get("node_declarations", ()) for row in unit.get("locked", ())}
    for module in stack.get("modules", ()):
        resolved = module.get("resolved_libraries", ())
        seen = set()
        for row in resolved:
            eco, name = row["ecosystem"], row["name"]
            seen.add((eco, catalog.key(eco, name)))
            yield eco, name, row["version"], {
                "kind": "resolved", "module": module["id"],
                **{k: row[k] for k in ("path", "direct", "marker", "sources") if k in row}}
        for row in module.get("libraries", ()):
            if row["ecosystem"] == "npm" and (row.get("path"), row["name"]) in locks:
                continue
            if (row["ecosystem"], catalog.key(row["ecosystem"], row["name"])) not in seen:
                gaps["declarations_without_resolution"] += 1
    for declaration in facts.get("node_declarations", ()):
        for row in declaration.get("locked", ()):
            yield "npm", row["name"], row["version"], {
                "kind": "locked", "path": row["path"], "location": row["location"]}
        gaps["ignored_lock_entries"] += declaration.get("ignored_lock_entries", 0)
    for root, packages in (environment or {}).get("packages", {}).items():
        for name, version in packages.items():
            yield "pypi", name, version, {"kind": "installed", "root": root, "source": environment["source"]}


def _lookup(db, feed, name):
    return [json.loads(row[0]) for row in db.execute(
        "SELECT payload FROM records WHERE feed=? AND name=?", (feed, name))]


def _match(db, eco, name, version, evidence, gaps):
    groups = {}
    for advisory in _lookup(db, eco, name):
        try:
            hit, fixes = affected(eco, version, advisory)
        except ValueError:
            gaps["uncomparable_advisories"] += 1
            continue
        if not hit:
            continue
        ids = sorted({advisory["id"], *advisory["aliases"]})
        cves = [i for i in ids if i.startswith("CVE-")]
        primary = next(iter(cves), next((i for i in ids if i.startswith("GHSA-")), advisory["id"]))
        entry = groups.setdefault(primary, {"id": primary, "ecosystem": eco, "name": name, "version": version,
                                            "evidence": evidence, "sources": {}, "malware": False, "kev": {}, "epss": {}})
        entry["malware"] |= advisory["source"] == "MAL"
        for cve in cves:
            for feed in ("kev", "epss"):
                if data := _lookup(db, feed, cve):
                    entry[feed][cve] = data[0]
        record = entry["sources"].setdefault(advisory["id"], {
            "url": "https://osv.dev/vulnerability/" + advisory["id"], "source": advisory["source"],
            "severity": advisory["severity"], "modified": advisory["modified"], "fixed": []})
        record["fixed"] = sorted(set(record["fixed"]) | set(fixes))
    return groups.values()


def _release(db, purl, eco, version, evidence):
    """Match only numeric cycles published for this exact package URL. No inference from product labels."""
    for product in _lookup(db, "cycles", purl):
        for row in sorted(product["cycles"], key=lambda r: len(r["cycle"]), reverse=True):
            cycle = row["cycle"]
            if not all(n.isdecimal() for n in cycle.split(".")) or not (version + ".").startswith(cycle + "."):
                continue
            try:
                newer = bool(row["latest"]) and _version(eco, row["latest"]) > _version(eco, version)
            except (TypeError, ValueError):
                newer = False
            if row["eol"] or newer:
                yield {**row, "version": version, "purl": purl, "evidence": evidence,
                       "url": "https://endoflife.date/" + product["product"], "newer": newer}
            break


def report(path: Path, stack: dict, facts: dict, environment=None) -> dict:
    gaps = Counter()
    packages = defaultdict(list)
    for eco, name, version, site in inventory(stack, facts, environment, gaps):
        if eco not in catalog.ECOSYSTEMS:
            gaps["unsupported_ecosystem"] += 1
            continue
        try:
            _version(eco, version)
        except (ValueError, TypeError):
            gaps["unresolved_version"] += 1
            continue
        packages[eco, catalog.key(eco, name), version].append(site)
    findings, releases = [], []
    checked = 0
    with catalog.connect(path) as db:
        feeds = catalog.status(db)
        for tool in facts.get("toolchains", ()):
            if tool.get("tool") in ("node", "python") and isinstance(tool.get("version"), str):
                version = tool["version"]
                if len(version.split(".")) == 3 and all(x.isdecimal() for x in version.split(".")):
                    releases.extend(_release(db, "pkg:generic/" + tool["tool"],
                                             "npm" if tool["tool"] == "node" else "pypi", version,
                                             [{"kind": "toolchain", "declared_in": tool["declared_in"]}]))
        for (eco, name, version), sites in sorted(packages.items()):
            kind = "cargo" if eco == "crates" else eco
            releases.extend(_release(db, f"pkg:{kind}/{quote(name)}", eco, version, sites))
            if feeds[eco]["state"] == "missing":
                gaps["missing_feed"] += 1
                continue
            checked += 1
            findings.extend(_match(db, eco, name, version, sites, gaps))
    if not packages:
        gaps["no_resolved_packages"] += 1
    gaps = dict(+gaps)
    findings.sort(key=lambda f: (not f["malware"], not f["kev"], f["name"], f["version"], f["id"]))
    return {"schema": "daodan/security/v1", "checked": checked,
            "state": "partial" if gaps or any(f["state"] != "ready" for f in feeds.values()) else "ready",
            "inputs_digest": stack.get("inputs_digest"), "premap_digest": facts.get("inputs_digest"),
            "feeds": feeds, "attribution": catalog.SOURCES,
            "gaps": gaps, "findings": findings, "releases": releases}


def run(manifest, stack, facts, environment=None):
    """Scan even on a module cache hit. Fail independently of graph construction."""
    from daodan.core.run_store import _write_json_atomic
    target = Path(manifest).with_name("security.json")
    try:
        path = catalog.database()
        if not path.is_file():
            if not target.exists():
                return None
            result = {"state": "unavailable", "reason": "catalog missing"}
        elif not isinstance(stack, dict) or "modules" not in stack:
            result = {"state": "unavailable", "reason": "module evidence missing"}
        else:
            result = report(path, stack, facts, environment)
    except Exception as error:
        result = {"state": "unavailable", "reason": f"{type(error).__name__}: {error}"}
    try:
        _write_json_atomic(target, result)
    except (OSError, ValueError) as error:
        return {"state": "unavailable", "reason": str(error)}
    return {**{k: result[k] for k in ("state", "checked", "reason") if k in result},
            "findings": len(result.get("findings", ())), "releases": len(result.get("releases", ())),
            "path": str(target)}


def snapshot(manifest: Path):
    """Refresh the verdict against current feeds, never re-run the build or the indexers."""
    if not catalog.database().is_file():
        return {"state": "unavailable", "reason": "run daodan security update or sync first", "findings": []}
    from daodan.core import confinement, flows, premap, technologies
    for target in (manifest, technologies.path(manifest), manifest.with_name("flow-rules.json"),
                   manifest.with_name("flow-links.json"), manifest.with_name("engine-edges.sqlite")):
        confinement.reject_link_chain(target)
    facts = premap.load_record(manifest)
    if not premap.binding_matches(manifest, facts["binding"]) or technologies.state(manifest, facts=facts) != "fresh":
        raise ValueError("stale dependency evidence, refresh the snapshot first")
    stack = technologies.recorded(manifest)
    environment = None
    if manifest.with_name("engine-edges.sqlite").is_file():
        source = manifest.with_name("flow-rules.json")
        links = flows.cached_links(manifest, flows.load_rules(source) if source.is_file() else [])
        environment = links.get("environments", {}).get("python")
    return report(catalog.database(), stack, facts, environment)
