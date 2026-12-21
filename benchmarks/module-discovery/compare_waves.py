"""Count each project once, preserve all runs and compare their exact missing sets with W1."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compare  # noqa: E402


def first(case):
    return next((run for run in case["runs"] if run["state"] == "ran"), None)


def missing(case):
    gaps = case["deviations"]
    return ({row["unit"] for row in gaps.get("missing", [])},
            {tuple(row["item"]) for field in ("edges_missing_ends_found", "edges_missing_end_absent")
             for row in gaps.get(field, [])})


def counts(run):
    if run is None:
        return None
    return {part: {field: run[part][field] for field in fields} for part, fields in (
        ("units", ("expected", "detected", "correct", "extra", "duplicate")),
        ("edges", ("expected", "detected", "correct")), ("files", ("files", "wrong")))}


def selection(observation):
    if observation["state"] != "ran":
        return None
    facts = observation["premap"]
    routes = facts["routes"]
    sources = facts["sources"]
    return {"by": {name: sorted(k for k, row in routes.items() if row["via"] == name)
                   for name in sorted({r["via"] for r in routes.values()})},
            "ran": sorted(k for k, row in sources.items() if row["state"] == "ran"),
            "unavailable": {k: row["state"] for k, row in sources.items() if row["state"] not in ("ran", "not_needed")},
            "states": dict(Counter(row["state"] for row in sources.values())),
            "declarations": facts.get("packages")}


def summarize(directory):
    before = json.loads((HERE / "results/report.json").read_bytes())["modes"]["full"]["cases"]
    after = compare.report(directory)["modes"]["full"]["cases"]
    raw = compare._rows(directory)["full"]
    if set(before) != set(after):
        raise ValueError("the two waves must cover the same projects")
    for name, old in sorted(before.items()):
        new = after[name]
        rows = {r["run"]: r for r in raw[name]}
        if (len(raw[name]) != 3 or set(rows) != {1, 2, 3} or len({r["daodan"] for r in rows.values()}) != 1
                or any(r["commit"] != old["commit"] for r in rows.values())):
            raise ValueError(f"{name}: require all three observations at the W1 revision")
        summary = {"case": name, "commit": old["commit"], "before": counts(first(old)),
                   "baseline": {"daodan": first(old)["daodan"], "repeatability": old["repeatability"],
                                "signature": first(old)["signature"]} if first(old) else None,
                   "after": counts(first(new)), "repeatability": new["repeatability"]}
        if first(old) and first(new):
            for label, earlier, now in zip(("units", "edges"), missing(old), missing(new), strict=True):
                # Deviation sets include misses from any run, including an intermittent loss.
                summary[label] = {"recovered": sorted(earlier - now), "lost": sorted(now - earlier)}
        profiles, runs = [], []
        for scored in new["runs"]:
            raw_row = rows[scored["run"]]
            profile = selection(raw_row)
            if profile not in profiles:
                profiles.append(profile)
            runs.append({"run": scored["run"], "state": scored["state"], "daodan": scored["daodan"],
                         "signature": scored.get("signature"), "profile": profiles.index(profile),
                         "vm_seconds": scored.get("vm_seconds"), "recovered": bool(raw_row.get("recovered")),
                         "network": dict(Counter(n["answer"] for n in raw_row.get("network", []))),
                         "counts": counts(scored) if scored["state"] == "ran" else None})
        yield {**summary, "profiles": profiles, "runs": runs}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="directory with the original full/ results")
    args = parser.parse_args()
    for item in summarize(args.directory):
        print(json.dumps(item, sort_keys=True))
