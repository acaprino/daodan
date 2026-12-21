"""D06.1. Compare labelled routes, pages and event sites before and after route reconciliation."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))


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
        handler = label["handler"]
        bound = any(r.get("symbol") and not r.get("gap") and (handler == "-" or
                    r["symbol"].split("::")[-1].split(".")[-1] == handler) for r in matches)
        details.append({**label, "state": state, "bound": bound, "observed": matches})
    for k in sorted(after.keys() - expected.keys(), key=str):
        details.append({"state": "nonexistent", "observed": after[k]})
    counts = Counter(row["state"] for row in details)
    return {"counts": {k: counts[k] for k in ("found", "missing", "nonexistent", "fused")},
            "details": details}


def pending_source(kind, record):
    """Step 6 can have a current cache from a fast scan that deferred the native command."""
    required = {"page": "next", "route": "noir"}[kind]
    states = {row["source"].partition("@")[0]: row["state"] for row in record["sources"]}
    if states.get(required) != "ran":
        return f"{required}: {states.get(required, 'absent')}"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stores", type=Path)
    args = parser.parse_args()
    from daodan.core import entries, entry_points
    from daodan.core.snapshot_store import open_snapshot

    with (HERE / "entries.tsv").open(encoding="utf-8") as file:
        labels = list(csv.DictReader(file, delimiter="\t"))
    with (HERE / "cases.tsv").open(encoding="utf-8") as file:
        pins = {row["case"]: row["commit"] for row in csv.DictReader(file, delimiter="\t")}
    for case in sorted({r["case"] for r in labels}):
        rows = [r for r in labels if r["case"] == case]
        folder = args.stores / case
        manifest = folder / "manifest.sqlite"
        result = {"case": case, "commit": pins[case]}
        if not manifest.exists():
            print(json.dumps({**result, "pending": "snapshot"}))
            continue
        with open_snapshot(manifest) as store:
            git = store.get("git") or {}
            if git.get("commit") != pins[case][:12] or git.get("dirty") is not False:
                raise ValueError(f"{case}: need the clean reference at {pins[case]}")
        if rows[0]["kind"] == "event":
            candidates = entries._stored_rows(manifest, cached_only=True)
            if candidates is None:
                print(json.dumps({**result, "pending": "event cache"}))
                continue
            raw = [r for r in candidates if r.get("event")]
            final = raw
        else:
            state = entry_points.state(manifest)["state"]
            if state != "fresh":
                print(json.dumps({**result, "pending": state}))
                continue
            data = entry_points.read_record(manifest)
            result["sources"] = [(s["source"], s["state"]) for s in data["sources"]]
            if waiting := pending_source(rows[0]["kind"], data):
                print(json.dumps({**result, "pending": waiting}))
                continue
            if "bound" not in data:
                print(json.dumps({**result, "pending": "bound routes"}))
                continue
            raw = data["bound"]["rows"]
            final = entry_points.one_entry(raw)
        print(json.dumps({**result, **compare(rows, raw, final)}))


if __name__ == "__main__":
    main()
