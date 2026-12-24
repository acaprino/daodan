"""D06.1. Compare labelled routes, pages and event sites before and after route reconciliation."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1])]

from _meter import load_pins, load_tsv, open_verified_snapshot  # noqa: E402

DEFAULT_SOURCES = {"page": "next", "route": "noir"}


def site(value):
    path, _, suffix = value.rpartition(":")
    return (path, int(suffix)) if suffix.isdecimal() else (value, None)


def key(row):
    path, line = site(row["site"])
    # Next's type generator names the page file. Only event sites need the registration line.
    return (row["kind"], path, line if row["kind"] == "event" else None, row["value"], row["method"])


def observed(row):
    event = row.get("event")
    return {"site": row["site"], "kind": "event" if event else "page" if row.get("page") else "route",
            "value": event or row.get("path"), "method": row.get("method") or "-",
            "symbol": row.get("symbol"), "gap": row.get("gap") or row.get("unbound")}


def _matches_handler(symbol, expected_path, handler):
    if not symbol:
        return False
    want_path, _, want_name = handler.partition("::") if "::" in handler else (expected_path, "::", handler)
    if "::" in symbol:
        sym_path, _, sym_name = symbol.partition("::")
        if sym_path != want_path:
            return False
    else:
        sym_name = symbol
    return sym_name.split(".")[-1] == want_name


def compare(labels, raw, reconciled):
    expected = {key(row): row for row in labels}
    if len(expected) != len(labels):
        raise ValueError("two labels use the same physical entry")
    # Only the explicitly annotated routes, page files and listener lines are scored.
    def selected(rows):
        result = {}
        for source in rows:
            row = observed(source)
            kind, path, line, value, method = key(row)
            if any(path == p and (line == n if k == "event" else k == "page" or value == v)
                   for k, p, n, v, _ in expected):
                result.setdefault((kind, path, line, value, method), []).append(row)
        return result

    before, after = selected(raw), selected(reconciled)
    missing = expected.keys() - after.keys()
    # The only operation between raw and reconciled routes is one_entry. Require a surviving
    # peer of the same path from another module before counting a lost site as a false fusion.
    fused = {k for k in missing if k in before and k[0] == "route" and any(
        p[0] == "route" and p[3:] == k[3:] and expected[p]["module"] != expected[k]["module"]
        for p in expected.keys() & after.keys())}
    details = []
    for k, label in expected.items():
        matches = after.get(k, [])
        state = "found" if matches else "fused" if k in fused else "missing"
        label_path, label_line = site(label["site"])
        handler = label["handler"]
        if handler == "-":
            bound = None
        else:
            bound = any(not r.get("gap") and _matches_handler(r.get("symbol"), label_path, handler) for r in matches)
        deltas = [obs_line - label_line for r in matches
                  if label_line is not None and (obs_line := site(r["site"])[1]) is not None]
        detail = {**label, "state": state, "bound": bound, "observed": matches}
        if deltas:
            detail["line_delta"] = min(deltas, key=abs)
        details.append(detail)
    for k in sorted(after.keys() - expected.keys(), key=str):
        details.append({"state": "nonexistent", "observed": after[k]})
    counts = Counter(row["state"] for row in details)
    return {"counts": {k: counts[k] for k in ("found", "missing", "nonexistent", "fused")},
            "details": details}


def pending_source(kind, record, required=None):
    """Step 6 can have a current cache from a fast scan that deferred the native command."""
    required = required or DEFAULT_SOURCES[kind]
    states = {row["source"].partition("@")[0]: row["state"] for row in record["sources"]}
    if states.get(required) != "ran":
        return f"{required}: {states.get(required, 'absent')}"
    if kind == "page" and not any(row.get("reader") == required for row in record.get("framework_entries", ())):
        if any(gap.get("source", "").partition("@")[0] == required and gap.get("kind") in
               {"model_failed", "model_partial", "model_not_run", "source_failed", "source_unavailable"}
               for gap in record.get("gaps", ())):
            return f"{required}: unavailable validator"
    return None


def measure(case, commit, rows, directory):
    from daodan.core import entries, entry_points

    kinds = {row["kind"] for row in rows}
    if len(kinds) != 1:
        raise ValueError(f"{case}: measure() requires rows of a single entry kind, got {sorted(kinds)}")
    [kind] = kinds
    manifest = directory / case / "manifest.sqlite"
    result = {"case": case, "commit": commit}
    if not manifest.exists():
        return {**result, "pending": "snapshot"}
    with open_verified_snapshot(manifest, commit, dirty=False):
        pass
    if kind == "event":
        candidates = entries._stored_rows(manifest, cached_only=True)
        if candidates is None:
            return {**result, "pending": "event cache"}
        raw = [r for r in candidates if r.get("event")]
        final = raw
    else:
        state = entry_points.state(manifest)["state"]
        if state != "fresh":
            return {**result, "pending": state}
        data = entry_points.read_record(manifest)
        result["sources"] = [(s["source"], s["state"]) for s in data["sources"]]
        required = next((row["source"] for row in rows if row.get("source") and row["source"] != "-"),
                        DEFAULT_SOURCES[kind])
        # Step 6 masks the tool output before truncation. Never retain the raw command streams.
        diagnostics = [{k: g[k] for k in ("kind", "path", "stage", "exit", "detail") if k in g}
                       for g in data.get("gaps", ()) if g.get("source", "").partition("@")[0] == required]
        if diagnostics or kind == "page":
            result["diagnostics"] = diagnostics
        if required == "next":
            from daodan.core import premap, service_registry
            packages = premap.load_record(manifest).get("packages")
            result["next_declarations"] = [
                {"path": path, "version": package.get("version")} for eco, local, path, _, package
                in service_registry.package_declarations(packages)
                if eco == "npm" and (package.get("package_name") or local) == "next"]
        if waiting := pending_source(kind, data, required=required):
            return {**result, "pending": waiting}
        if "bound" not in data:
            return {**result, "pending": "bound routes"}
        raw = data["bound"]["rows"]
        final = entry_points.one_entry(raw)
    return {**result, **compare(rows, raw, final)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stores", type=Path)
    args = parser.parse_args()
    labels = load_tsv("entries.tsv")
    pins = load_pins()
    for case, kind in sorted({(r["case"], r["kind"]) for r in labels}):
        rows = [r for r in labels if r["case"] == case and r["kind"] == kind]
        print(json.dumps(measure(case, pins[case], rows, args.stores)))


if __name__ == "__main__":
    main()
