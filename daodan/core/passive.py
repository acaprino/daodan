"""Read already sanitised passive observations. No requests, replay or scanner startup here."""
from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

from daodan.core import edge_view


# The link format carries passive diagnostics as reason codes, including when there is no report.
REMEDIES = {
    "passive_scan_not_started": "Read the cause in the run's own gap: the scan may not run on this system or with this "
                                "engine. Otherwise check the application startup and proxy configuration.",
    "passive_scan_not_piloted": "Check the surface and available browser automation before requesting passive coverage.",
    "passive_scan_not_finished": "Check the passive report and repeat the interrupted scan on the same revision.",
    "alert_without_entry": "Verify the request method, path and application root before assigning a handler.",
}


def checked(report: dict) -> dict:
    """Second boundary for the private reader's reduced data. No arbitrary tool fields."""
    version = report["version"]
    if not isinstance(version, str) or not all(p.isascii() and p.isdecimal() for p in version.split(".")):
        raise ValueError("invalid scanner version")
    if report["coverage"] not in ("complete", "passive_scan_not_finished") or not isinstance(report["alerts"], list):
        raise ValueError("invalid passive coverage")
    alerts = []
    for item in report["alerts"]:
        url = item["url"]
        if (not isinstance(item["name"], str) or not item["name"].strip() or not item["name"].isprintable()
                or not isinstance(url, str) or not url.isprintable()
                or not url.startswith("/") or url.startswith("//") or "\\" in url
                or urlsplit(url).path != url or "?" in url or "#" in url or ".." in url.split("/")
                or item["risk"] not in ("Informational", "Low", "Medium", "High")
                or item["confidence"] not in ("False Positive", "Low", "Medium", "High", "Confirmed")
                or not item["method"].isalpha() or not item["method"].isascii()
                or not all(n.isascii() and n.isdecimal() for n in item["rule"].split("-"))
                or type(item["cwe"]) is not int):
            raise ValueError("invalid passive alert")
        alerts.append({key: item[key] for key in ("rule", "name", "risk", "confidence", "method", "url", "cwe")}
                      | {"exact": item.get("exact") is True})
    return {"version": version, "coverage": report["coverage"], "alerts": alerts,
            "counts": dict(Counter(item["risk"] for item in alerts))}


def bind(apps: list[dict], entries: list[dict], gaps: list[dict]) -> list[dict]:
    """Bind only exact literal routes to one handler under one observed application root.

    The private reader marks intact paths. A masked URL is for display only. In particular
    do not infer a handler from a button on the same page or guess among route templates.
    """
    for app in apps:
        if app.get("passive_gap") in ("passive_scan_not_started", "passive_scan_not_piloted"):
            gaps.append({"site": app["root"], "reason": app["passive_gap"]})
    if not any(app.get("passive") for app in apps):
        return []
    roots = Counter(app["root"] for app in apps if app.get("root"))
    candidates = defaultdict(list)
    for entry in entries:
        if not entry.get("symbol") or not entry.get("schema") or entry.get("gap") or edge_view.uncertainty(entry):
            continue
        path = PurePosixPath(entry["symbol"].partition("::")[0])
        owners = [root for root in roots if path.is_relative_to(root)]
        if len(owners) != 1 or roots[owners[0]] != 1 or ".." in path.parts:
            continue
        method = entry.get("method") or ("GET" if entry.get("page") else None)
        candidates[owners[0], method, entry["schema"]].append(entry)

    reports = []
    rejected = set()
    for app in apps:
        if not app.get("passive") or app.get("passive_gap"):
            continue
        root = app.get("root")
        # A duplicate slot has no unique record key. Keep the exploration, reject
        # both verdicts and report the gap once instead of failing the project save.
        if not root or roots[root] != 1:
            if root not in rejected:
                gaps.append({"site": root or ".", "reason": "passive_scan_not_finished"})
                rejected.add(root)
            continue
        try:
            report = checked(app["passive"])
        except (ValueError, KeyError, TypeError, AttributeError):
            gaps.append({"site": root, "reason": "passive_scan_not_finished"})
            continue
        missing = 0
        for i, alert in enumerate(report["alerts"]):
            matches = candidates[root, alert["method"], alert["url"]] if alert.get("exact") is True else []
            if len(matches) != 1:
                missing += 1
                continue
            matches[0].setdefault("passive", []).append({
                "kind": "artifact", "record_key": "zap:" + root, "locator": f"/alerts/{i}",
                "origin": "tool-reported", "alert": alert})
        if missing:
            gaps.append({"site": root, "reason": "alert_without_entry", "count": missing})
        coverage = report["coverage"]
        if coverage != "complete":
            gaps.append({"site": root, "reason": coverage})
        reports.append({**report, "root": root, "alert_without_entry": missing})
    return reports


def held(manifest, changed) -> tuple[list[dict], list[str]]:
    """The alerts `bind` gave each handler of a map run, each with its `handler`, for the reviewer whose files hold
    it, and the gaps of the review. It reads the run's current links only (`flows.read_cached_links`): links not
    current, or a handler's file changed since the run (`changed`), deliver nothing, said in a gap."""
    from daodan.core import flows, observed_entries
    manifest = Path(manifest)
    rules = manifest.with_name("flow-rules.json")
    try:
        kept = flows.read_cached_links(manifest, flows.load_rules(rules) if rules.is_file() else [])
    except (OSError, ValueError, KeyError):
        kept = None
    if kept is None:
        errors = []
        stored = observed_entries.stored(manifest, gaps=errors)
        stale = any(row.get("passive") or row.get("passive_gap") for row in stored)
        reasons = [f"{gap['detail']} {gap['remedy']}" for gap in errors]
        if stale:
            reasons.append("passive alerts withheld: the map run's links are not current")
        return [], reasons
    items, gaps = [], []
    for gap in kept[1].get("source_gaps", ()):
        if gap.get("source") == observed_entries.FILE:
            gaps.append(" ".join(filter(None, (gap.get("detail") or gap["kind"], gap.get("remedy")))))
    # An unstarted or rejected scan has no report from which to recover its coverage.
    reported = {report["root"] for report in kept[1].get("passive") or ()}
    for gap in kept[1].get("gaps", ()):
        reason = gap.get("reason")
        if reason in REMEDIES and gap.get("site") not in reported:
            gaps.append(f"passive scan of {gap['site']}: {reason}. {REMEDIES[reason]}")
    for entry in kept[1].get("entries") or ():
        if not entry.get("passive"):
            continue
        file = entry["symbol"].partition("::")[0]
        if file in changed:
            gaps.append(f"passive alerts withheld for {file}: changed since the map run")
            continue
        items += [{"handler": entry["symbol"], **item} for item in entry["passive"]]
    for report in kept[1].get("passive") or ():
        if report["coverage"] != "complete":
            gaps.append(f"passive scan of {report['root']}: {report['coverage']}")
        if report["alert_without_entry"]:
            gaps.append(f"passive scan of {report['root']}: {report['alert_without_entry']} alerts without a single handler")
    return items, gaps


def alert(report: dict, locator) -> dict | None:
    """The alert `locator` names in `report`, in the only form `bind` writes (`/alerts/<index>`), else None. A
    received project can hold any pointer: the whole record, its counts, a malformed one."""
    from jsonpointer import JsonPointer, JsonPointerException
    try:
        pointer = JsonPointer(locator)
        parts = pointer.parts
        # jsonpointer reads `00` as 0: an index the binder writes has no leading zero.
        index = parts[1] if len(parts) == 2 and parts[0] == "alerts" else ""
        if not (index.isascii() and index.isdecimal()) or (index.startswith("0") and index != "0"):
            return None
        found = pointer.resolve(report, None)
    except (JsonPointerException, TypeError, AttributeError, ValueError):  # ValueError: an index of 4,300+ digits
        return None
    return found if isinstance(found, dict) else None


def present(envelope: dict, nodes: dict) -> None:
    """Resolve the same record for both map inspectors, including offline projects."""
    reports = {report["root"]: report for report in envelope.get("passive", ())}
    if not reports:
        return
    for node in nodes.values():
        if node["kind"] == "applicazione" and (report := reports.get(node.get("root"))):
            node["passive"] = {k: report[k] for k in ("coverage", "counts", "alert_without_entry") if k in report}
            node["alerts"] = report["alerts"]  # includes the alerts without a unique handler
        sites, alerts = [], []
        for item in node.get("evidence", ()):
            if item.get("kind") != "artifact":
                sites.append(item)
                continue
            key = item.get("record_key", "")
            if key.startswith("zap:") and (report := reports.get(key[4:])):
                if (found := alert(report, item.get("locator"))) is not None:
                    alerts.append(found)
        if alerts:
            node["alerts"] = alerts
        node["evidence"] = sites
