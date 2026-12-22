"""Pair reader evidence with the historical W1 graph and the first complete W2 graph per pin."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_waves import HERE, compare, first, selection  # noqa: E402


def assignments(row, graph, scope):
    units, expected, _ = compare.reference(graph)
    found, edges = compare.detected(row)
    matched, *_ = compare.match(units, found)
    files = {path for one in found for path in one.files}
    scored = compare.ownership(units, found, matched, scope, samples=None)
    wrong = {path: group["detected"] for group in scored["wrong"] for path in group["sample"]}
    links = compare.edge_score(units, expected, found, edges, matched)
    return files, wrong, {tuple(edge) for k in ("extra", "extra_other_relation") for edge in links[k]}


def attempt(row):
    return {**{k: row.get(k) for k in ("run", "state", "vm_seconds", "cause")},
            "network": dict(Counter(item["answer"] for item in row.get("network", []))),
            "signature": compare.signature(row) if row["state"] == "ran" else None}


def paired(before, after, baseline, readers):
    name = before["case"]
    graph = json.loads((compare.REPO / "examples" / name / "graph.json").read_bytes())
    scope = compare.daodan_families()
    a, b = selection(before), selection(after)
    if compare.signature(before) != baseline["signature"] or before["daodan"] != baseline["daodan"]:
        raise ValueError(f"{name}: W1 replay differs from the original map")
    if sum(map(len, b["by"].values())) != readers or sum(a["states"].values()) > readers:
        raise ValueError(f"{name}: inconsistent reader count")
    ran_a, ran_b = ({key.partition("@")[0] for key in p["ran"]} for p in (a, b))
    old, wrong, extra = assignments(before, graph, scope)
    new, errors, more = assignments(after, graph, scope)
    fixed = (wrong.keys() & new) - errors.keys()
    return {"case": name, "commit": before["commit"], "before": before["daodan"], "after": after["daodan"],
            "w1": a, "w2_run": after["run"],
            "skipped": [readers - sum(a["states"].values()), len(b["by"].get("skipped", []))],
            "ran": [len(a["ran"]), len(b["ran"])], "added": sorted(ran_b - ran_a), "lost": sorted(ran_a - ran_b),
            "corrected_by_previous_owner": dict(Counter(wrong[path] for path in fixed)),
            "regressed": sorted((errors.keys() & old) - wrong.keys()),
            "files_added": {path: errors.get(path) for path in sorted(new - old)},
            "files_removed": {path: wrong.get(path) for path in sorted(old - new)},
            "extra_matched_links_removed": sorted(extra - more), "extra_matched_links_added": sorted(more - extra)}


def summarize(w1, w2, readers, w1_retry=None, w2_retry=None):
    ref = json.loads((HERE / "results/report.json").read_bytes())["modes"]["full"]["cases"]
    base, final = (compare._rows(path)["full"] for path in (w1, w2))
    old, new = (compare._rows(path)["full"] if path else {} for path in (w1_retry, w2_retry))
    if set(base) != set(ref) or set(final) != set(ref) or (old.keys() | new.keys()) - ref.keys():
        raise ValueError("the panel must cover exactly the W1 cases")
    for name in sorted(ref):
        rows = base[name] + old.get(name, [])
        runs = final[name]
        retry = new.get(name, [])
        for group in (rows, runs + retry):
            if len({r["daodan"] for r in group}) != 1 or any(r["commit"] != ref[name]["commit"] for r in group):
                raise ValueError(f"{name}: project or scanner changed within a wave")
        before = first({"runs": rows})
        after = first({"runs": runs})
        if not before or not after:
            raise ValueError(f"{name}: require a complete map on each side before comparing")
        result = paired(before, after, first(ref[name]), readers)
        yield {**result, "replay": list(map(attempt, rows)), "w2_retry": list(map(attempt, retry))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("w1", type=Path)
    parser.add_argument("w2", type=Path)
    parser.add_argument("--readers", type=int, required=True, help="size of the shared reader inventory")
    parser.add_argument("--w1-retry", type=Path)
    parser.add_argument("--w2-retry", type=Path)
    for result in summarize(**vars(parser.parse_args())):
        print(json.dumps(result, sort_keys=True))
