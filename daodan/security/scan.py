"""Join evidence owned by Daodan to a single local edition, without project I/O or network calls."""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote

from daodan.core import confinement, versions
from daodan.core.versions import parse_version
from daodan.security import catalog, matching
from daodan.security.coverage import coverage_gaps
from daodan.security.inventory import inventory
from daodan.security.matching import affected


def _lookup(db, feed, name):
    return [json.loads(row[0]) for row in db.execute(
        "SELECT payload FROM records WHERE feed=? AND name=?", (feed, name))]


def match_package(db, eco, name, version, evidence, gaps):
    matches = []
    for advisory in _lookup(db, eco, name):
        try:
            hit, fixes = affected(eco, version, advisory)
        except ValueError:
            gaps["uncomparable_advisories"] += 1
            continue
        if hit:
            matches.append((advisory, fixes))
    for primary, cves, records in matching.groups(matches):
        entry = {"id": primary, "ecosystem": eco, "name": name, "version": version,
                 "evidence": evidence, "sources": records, "kev": {}, "epss": {},
                 "malware": any(r["source"] == "MAL" for r in records.values())}
        for cve in cves:
            for feed in ("kev", "epss"):
                if data := _lookup(db, feed, cve):
                    entry[feed][cve] = data[0]
        yield entry


def _release(db, purl, eco, version, evidence):
    """Match only numeric cycles published for this exact package URL. No inference from product labels."""
    for product in _lookup(db, "cycles", purl):
        for row in sorted(product["cycles"], key=lambda r: len(r["cycle"]), reverse=True):
            cycle = row["cycle"]
            if not versions.in_cycle(eco, version, cycle):
                continue
            try:
                newer = bool(row["latest"]) and parse_version(eco, row["latest"]) > parse_version(eco, version)
            except (TypeError, ValueError):
                newer = False
            if row["eol"] or newer:
                yield {**row, "version": version, "purl": purl, "evidence": evidence,
                       "url": "https://endoflife.date/" + product["product"], "newer": newer}
            break


def _uncertain(db, feeds, eco, name, request, site, gaps):
    """Indicate which declarations deserve investigation without upgrading them to confirmed matches."""
    item = {"ecosystem": eco, "name": name, "evidence": site, "candidates": []}
    if not request:
        return {**item, "reason": "missing_version"}
    try:
        constraint = versions.requirement(eco, request)
    except (ValueError, TypeError, OverflowError):
        # Unparsed text can contain registry credentials or a local path.
        return {**item, "reason": "unsupported_version"}
    item["requirement"] = request
    if feeds[eco]["state"] == "missing":
        return {**item, "reason": "missing_feed"}
    for record in _lookup(db, eco, name):
        try:
            overlap = matching.possible(constraint, record)
        except ValueError:
            gaps["uncomparable_advisories"] += 1
            continue
        if overlap:
            item["candidates"].append({"id": record["id"], "malware": record["source"] == "MAL", **overlap})
    item["candidates"].sort(key=lambda row: (not row["malware"], row["id"]))
    return {**item, "reason": "possible_match" if item["candidates"] else "not_resolved"}


def report(path: Path, stack: dict, facts: dict, environment=None, *, references=()) -> dict:
    missing = list(coverage_gaps(stack, facts))
    gaps = Counter(row["kind"] for row in missing)
    packages = defaultdict(list)
    reported = {}
    uncertain = []
    for eco, name, version, site in inventory(stack, facts, environment, gaps, references):
        if eco not in catalog.ECOSYSTEMS:
            gaps["unsupported_ecosystem"] += 1
            missing.append({**site, "kind": "unsupported_ecosystem", "ecosystem": eco, "name": name})
            continue
        name = catalog.key(eco, name)
        if site["kind"] == "declared":
            gaps["declarations_without_resolution"] += 1
            uncertain.append((eco, name, version, site))
            continue
        try:
            coordinate = (eco, name, versions.release_key(eco, version))
        except (ValueError, TypeError):
            gaps["unresolved_version"] += 1
            uncertain.append((eco, name, version, site))
            continue
        packages[coordinate].append(site)
        if coordinate not in reported or site["kind"] == "installed":
            reported[coordinate] = version
    findings, releases, tags = [], [], []
    checked = 0
    with catalog.edition(path) as db:
        feeds = catalog.status(db)
        unresolved = [_uncertain(db, feeds, *row, gaps) for row in uncertain]
        for tree in facts.get("node_installations", ()):
            for row in tree["installed"]:
                if "tag" not in row:
                    continue
                name = catalog.key("npm", row["name"])
                site = {"kind": "registry", "tag": row["tag"], "root": tree["root"],
                        "observed_at": tree["observed_at"], **({"alias": row["alias"]} if "alias" in row else {})}
                available = row.get("available")
                candidate = {**site, "name": name, "ecosystem": "npm", "version": available,
                             "installed_version": row["version"], "findings": []}
                same = versions.admits("npm", row["tag"], row["version"], dist_tags={row["tag"]: available})
                if same is None:
                    gaps["unresolved_tag"] += 1
                elif not same and feeds["npm"]["state"] != "missing":
                    candidate["findings"] = list(match_package(db, "npm", name, available, [site], gaps))
                tags.append(candidate)
        for tool in facts.get("toolchains", ()):
            kind = tool.get("tool")
            if kind not in ("node", "python"):
                continue
            try:
                selected = parse_version(kind, tool.get("version"))
            except ValueError:
                continue
            if kind == "python" and len(selected.release) != 3:
                continue
            releases.extend(_release(db, "pkg:generic/" + kind, kind, str(selected),
                                     [{"kind": "toolchain", "declared_in": tool.get("declared_in")}]))
        for coordinate, sites in sorted(packages.items()):
            eco, name, _ = coordinate
            version = reported[coordinate]
            kind = "cargo" if eco == "crates" else eco
            releases.extend(_release(db, f"pkg:{kind}/{quote(name)}", eco, version, sites))
            if feeds[eco]["state"] == "missing":
                gaps["missing_feed"] += 1
                missing.append({"kind": "missing_feed", "ecosystem": eco, "name": name, "version": version})
                continue
            checked += 1
            findings.extend(match_package(db, eco, name, version, sites, gaps))
    if not packages:
        gaps["no_resolved_packages"] += 1
    gaps = dict(+gaps)
    findings.sort(key=lambda f: (not f["malware"], not f["kev"], f["name"], f["version"], f["id"]))
    return {"schema": "daodan/security/v1", "checked": checked,
            "state": "partial" if gaps or any(f["state"] != "ready" for f in feeds.values()) else "ready",
            "inputs_digest": stack.get("inputs_digest"), "premap_digest": facts.get("inputs_digest"),
            "feeds": feeds, "attribution": catalog.SOURCES,
            "coverage_gaps": missing, "gaps": gaps, "tags": tags, "unresolved": unresolved, "findings": findings, "releases": releases}


def _unavailable(reason):
    return {"schema": "daodan/security/v1", "state": "unavailable", "reason": reason,
            "tags": [], "unresolved": [], "findings": [], "releases": []}


def _analyze(path, manifest, stack, facts):
    if not isinstance(stack, dict) or "modules" not in stack:
        return _unavailable("module evidence missing")
    from daodan.core import engine_pass
    environment, references, missing = engine_pass.indexed_dependencies(manifest)
    result = report(path, stack, facts, environment, references=references)
    if missing:
        result["gaps"]["installed_evidence_unavailable"] = 1
        result["state"] = "partial"
    return result


def run(manifest: Path) -> dict:
    """Publish a single snapshot check. Replace old findings even when coverage is unavailable."""
    from daodan.core.run_store import _write_json_atomic
    target = manifest.with_name("security.json")
    result = snapshot(manifest)
    try:
        _write_json_atomic(target, result)
    except (OSError, ValueError) as error:
        return {"state": "unavailable", "reason": str(error)}
    return {**{k: result[k] for k in ("state", "checked", "reason", "gaps") if k in result},
            "oldest_check": min((f["checked"] for f in result.get("feeds", {}).values() if f.get("checked")), default=None),
            "registry": sum(len(tag["findings"]) for tag in result["tags"]),
            "findings": len(result["findings"]), "releases": len(result["releases"]),
            "alerts": [{key: finding[key] for key in ("ecosystem", "name", "version", "id", "malware")}
                       for finding in result["findings"][:5]],
            "possible": sum(bool(item["candidates"]) for item in result["unresolved"]), "path": str(target)}


def snapshot(manifest: Path):
    """Recheck only existing, current evidence. A cache miss must never start another analyzer."""
    try:
        path = catalog.database()
        if not path.is_file():
            return _unavailable("run daodan security update or sync first")
        confinement.reject_link_chain(manifest)
        if not manifest.is_file():
            return _unavailable("snapshot missing")
        from daodan.core import premap, technologies
        confinement.reject_link_chain(technologies.path(manifest))
        confinement.reject_link_chain(premap.path(manifest))
        facts = premap.load_record(manifest)
        if not premap.binding_matches(manifest, facts["binding"]) or technologies.state(manifest, facts=facts) != "fresh":
            return _unavailable("stale dependency evidence, refresh the snapshot first")
        return _analyze(path, manifest, technologies.recorded(manifest), facts)
    except Exception as error:
        return _unavailable(f"{type(error).__name__}: {error}")
