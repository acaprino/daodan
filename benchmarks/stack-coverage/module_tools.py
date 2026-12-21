"""Condense two module_scan.py reports, keeping individual sites and fast module evidence."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
CASES = HERE / "build-tool-cases.json"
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

def observe(project, row):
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
    # Xcode's evidence is the project bundle path itself.
    if row["technology"] != "xcode" and not any(s["line"] == int(line) for s in row["signs"]):
        return "wrong line"
    return "found"


def compare(before, after, snapshots):
    cases = json.loads(CASES.read_bytes())
    pins = json.loads((HERE / "matrix.json").read_bytes())["projects"]
    digest = sha256(CASES.read_bytes()).hexdigest()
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
        checks = [(case["sites"], tool, key == "present") for case in expectations
                  for key in ("present", "absent") for tool in case.get(key, ())]
        for wanted, old, new in zip(checks, a["rows"], b["rows"], strict=True):
            for row in (old, new):
                if len(row["sites"]) != 1 or (row["sites"], row["technology"], row["expected"]) != wanted:
                    raise ValueError(f"{name}: mismatched observation")
            rows.append({"site": wanted[0][0], "tool": wanted[1], "expected": wanted[2],
                         "before": observe(a, old), "after": observe(b, new),
                         "lines": [s["line"] for s in new["signs"] if s["line"] is not None]})
        evidence = {m["id"]: m["evidence"] for m in b["modules"] if m["evidence"]}
        old_paths, old_packages, old_ids = inputs(snapshots[0], name, a)
        paths, packages, ids = inputs(snapshots[1], name, b)
        result["projects"][name] = {
            "commit": pin, "checks": rows, "fast_module_evidence": evidence,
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
    parser.add_argument("--snapshots", type=Path, nargs=2, required=True, metavar=("BEFORE", "AFTER"))
    args = parser.parse_args()
    data = compare(json.loads(args.before.read_bytes()), json.loads(args.after.read_bytes()), args.snapshots)
    print(json.dumps(data, indent=2, ensure_ascii=False))
