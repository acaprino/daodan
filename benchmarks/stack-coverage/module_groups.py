"""Compare the original inventory, the wider inventory and the new detector on the same pinned sites."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from module_tools import inputs, observe  # noqa: E402


def compare(reports, snapshots):
    raw = (HERE / "recurring-rest-cases.json").read_bytes()
    cases = json.loads(raw)
    pins = json.loads((HERE / "matrix.json").read_bytes())["projects"]
    digest = sha256(raw).hexdigest()
    result = {"cases": digest, "stages": {}, "projects": {}}
    for stage, report in zip(("before", "inventory", "after"), reports, strict=True):
        if report["cases"] != digest or report["projects"].keys() != cases.keys():
            raise ValueError(f"{stage}: case list mismatch")
        result["stages"][stage] = {key: report[key] for key in ("daodan", "version", "archive")}

    for name, checks in cases.items():
        pin = pins[name]["commit"]
        projects = [report["projects"][name] for report in reports]
        if any(project["commit"] != pin for project in projects):
            raise ValueError(f"{name}: revision mismatch")
        samples = [inputs(root, name, project) for root, project in zip(snapshots, projects, strict=True)]
        changes = []
        for (paths, packages, ids), (new, updated, found) in zip(samples, samples[1:]):
            changes.append({"files": len(new), "files_added": len(new - paths), "files_lost": len(paths - new),
                            "packages": updated.total(), "packages_added": (updated - packages).total(),
                            "packages_lost": (packages - updated).total(),
                            "new_ids": sorted(found - ids), "lost_ids": sorted(ids - found)})
        last = projects[-1]
        stack = json.loads((snapshots[-1] / name / "run-1/stack.json").read_bytes())
        hosts = {}
        for item in stack["found"]:
            for sign in item["signs"]:
                if sign["sign"] == "host":
                    hosts.setdefault((item["id"], sign["path"], sign["value"]), []).append(sign["line"])
        rows = []
        for case, *observations in zip(checks, *(p["rows"] for p in projects), strict=True):
            positive = "present" in case
            tech, = case["present" if positive else "absent"]
            site, = case["sites"]
            path = site.rsplit(":", 1)[0]
            key = (case["root"], tech, [site], positive)
            if any((r["root"], r["technology"], r["sites"], r["expected"]) != key for r in observations):
                raise ValueError(f"{name}: mismatched observation for {site}")
            value = case.get("value")
            row = observations[-1]
            rows.append({"group": case["group"], "technology": tech, "site": site,
                         "case": "boundary" if case.get("boundary") else "positive" if positive else "negative",
                         "observations": [observe(p, r, value) for p, r in zip(projects, observations)],
                         "signs": [[s["sign"], s["value"], s["line"]] for s in row["signs"]],
                         "host_lines": hosts.get((tech, path, value), []), "root": case["root"],
                         "assignment": row["assignment"], "recipients": row["recipients"]})
        result["projects"][name] = {
            "commit": pin, "changes": changes, "checks": rows,
            "owners": {m["id"]: {"paths": m["paths"], "evidence": m["evidence"]}
                       for m in last["modules"] if m["evidence"]},
        }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, nargs=3)
    parser.add_argument("--snapshots", type=Path, nargs=3, required=True)
    args = parser.parse_args()
    print(json.dumps(compare([json.loads(p.read_bytes()) for p in args.reports], args.snapshots),
                     indent=2, ensure_ascii=False))
