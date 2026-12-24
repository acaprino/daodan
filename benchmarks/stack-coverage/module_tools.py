"""Condense two module_scan.py reports, keeping individual sites and fast module evidence."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
CASES = HERE / "build-tool-cases.json"
BUNDLE_TECHNOLOGIES = frozenset(json.loads((HERE / "review.json").read_bytes()).get("bundle_technologies", ()))
sys.path.insert(0, str(HERE.parents[1]))

from daodan.core.snapshot_store import open_snapshot  # noqa: E402


def inputs(folder, name, project):
    root = folder / name / "run-1"
    with open_snapshot(root / "manifest.sqlite") as store:
        if (store["git"] or {}).get("commit") != project["commit"][:12]:
            raise ValueError(f"{name}: wrong snapshot revision")
        paths = {path for path, _ in store.iter_listed()}
    stack = json.loads((root / "stack.json").read_bytes())
    if stack["tools"] != project["tools"] or stack["checkers"] != project["checkers"]:
        raise ValueError(f"{name}: inconsistent scan")
    packages = Counter(json.dumps(p, sort_keys=True) for p in stack["packages"])
    return paths, packages, {item["id"] for item in stack["found"]}


def observe(project, row, value=None, *, require_line=None):
    path, line = row["sites"][0].rsplit(":", 1)
    if not project["inventory"].get(path):
        return "outside inventory"
    if project["excluded"].get(path) not in (None, "vendored"):
        return "excluded"
    if not any(c["checker"] == "stack-analyser" and c["state"] == "ran" for c in project["checkers"]):
        return "scanner unavailable"
    if not row["signs"]:
        return "miss" if row["expected"] else "correct absence"
    if not row["expected"]:
        return "false positive"
    # One manifest may already identify this technology through a different package.
    if value is not None:
        return "found" if any(s["value"] == value for s in row["signs"]) else "missing value"
    need_line = (row["technology"] not in BUNDLE_TECHNOLOGIES) if require_line is None else require_line
    if need_line and not any(s["line"] == int(line) for s in row["signs"]):
        return "wrong line"
    return "found"


def compare(before, after, snapshots, case_file=CASES):
    cases = json.loads(case_file.read_bytes())
    pins = json.loads((HERE / "matrix.json").read_bytes())["projects"]
    digest = sha256(case_file.read_bytes()).hexdigest()
    result = {"cases": digest, "projects": {}}
    for label, run in (("before", before), ("after", after)):
        if run["cases"] != digest or run["projects"].keys() != cases.keys():
            raise ValueError(f"{label}: case list mismatch")
        result[label] = {key: run[key] for key in ("daodan", "version", "archive")}
    for name, expectations in cases.items():
        a, b = before["projects"][name], after["projects"][name]
        pin = pins[name]["commit"]
        if a["commit"] != pin or b["commit"] != pin:
            raise ValueError(f"{name}: revision mismatch")
        rows = []
        checks = [((case["sites"], tool, key == "present"), case.get("value")) for case in expectations
                  for key in ("present", "absent") for tool in case.get(key, ())]
        for (wanted, value), old, new in zip(checks, a["rows"], b["rows"], strict=True):
            for row in (old, new):
                if len(row["sites"]) != 1 or (row["sites"], row["technology"], row["expected"]) != wanted:
                    raise ValueError(f"{name}: mismatched observation")
            rows.append({"site": wanted[0][0], "tool": wanted[1], "expected": wanted[2],
                         "before": observe(a, old, value), "after": observe(b, new, value),
                         **({"value": value} if value is not None else {}),
                         "lines": [s["line"] for s in new["signs"] if s["line"] is not None]})
        prior, evidence = ({m["id"]: m["evidence"] for m in p["modules"] if m["evidence"]}
                           for p in (a, b))
        old_paths, old_packages, old_ids = inputs(snapshots[0], name, a)
        paths, packages, ids = inputs(snapshots[1], name, b)
        result["projects"][name] = {
            "commit": pin, "checks": rows, "fast_module_evidence": evidence,
            **({"fast_module_evidence_before": prior} if prior else {}),
            "files": {"before": len(old_paths), "after": len(paths), "removed": len(old_paths - paths)},
            "packages": {"before": old_packages.total(), "added": (packages - old_packages).total(),
                         "removed": (old_packages - packages).total()},
            "new_ids": sorted(ids - old_ids), "lost_ids": sorted(old_ids - ids),
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--cases", type=Path, default=CASES)
    parser.add_argument("--snapshots", type=Path, nargs=2, required=True, metavar=("BEFORE", "AFTER"))
    args = parser.parse_args()
    data = compare(json.loads(args.before.read_bytes()), json.loads(args.after.read_bytes()),
                   args.snapshots, args.cases)
    print(json.dumps(data, indent=2, ensure_ascii=False))
