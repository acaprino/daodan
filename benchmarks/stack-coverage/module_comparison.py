"""D03.2b. Compare the same sites across scanner releases, fast scans and a saved Kiri observation."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from module_owners import NATIVE  # noqa: E402


def read(path):
    return json.loads(path.read_bytes())


def site(row):
    return row["root"], row["technology"], row["expected"], tuple(row["sites"])


def index(project):
    rows = {site(row): row for row in project["rows"]}
    if len(rows) != len(project["rows"]):
        raise ValueError("duplicate observation")
    return rows


def native_assignment(project, row):
    """A service may have no directory member. Require the exact Compose manifest and its evidence.

    Ordinary units use their build root. The virtual remainder cannot stand in for a build unit.
    """
    if project["state"] != "ran" or row["scanner"] == "pending":
        return {"assignment": "pending", "reason": "unavailable"}
    files = {path.rsplit(":", 1)[0] for path in row["sites"]}
    units = [m for m in project["owners"] if m["provenance"] == "build"]
    roots = {m["id"] for m in units if row["root"] in m["paths"]}
    manifests = {u["manifest"] for u in project["units"]
                 if u["kind"] == "compose-service" and u["root"] == row["root"]} & files
    services = {m["id"] for m in units if m["kind"] == "compose-service" and manifests.intersection(m["files"])}
    checked = sorted(roots | services)
    if not checked:
        return {"assignment": "pending", "reason": "no build unit"}
    hits = {m["id"]: evidence for m in project["modules"]
            if (evidence := m["evidence"].get(row["technology"]))
            and (m["id"] in roots or m["id"] in services and evidence["path"] in manifests)}
    observed = {"checked": checked, "recipients": hits}
    signs = {s["path"] for s in row["signs"]}
    if not signs and files.intersection(project["excluded"]) and not hits:
        return {**observed, "assignment": "pending", "reason": "excluded inputs"}
    if row["expected"] and hits and not any(e["path"] in signs for e in hits.values()):
        return {**observed, "assignment": "pending", "reason": "different evidence site"}
    return {**observed, "assignment": "confirmed" if bool(hits) == row["expected"] else "contradicted"}


def pin(project):
    return {k: project[k] for k in ("commit", "repo", "fixture") if k in project}


def view(row):
    return {k: row[k] for k in ("scanner", "assignment", "signs", "recipients")}


def compare(name, scans, native):
    first, last = scans["base"], scans["fixed"]
    projects = {**scans, **({"kiri": native} if native else {})}
    indexed = {label: index(project) for label, project in projects.items()}
    expected = indexed["base"]
    for mode, project in projects.items():
        if pin(project) != pin(first) or indexed[mode].keys() != expected.keys():
            raise ValueError(f"{name}: mismatched pin or sites in {mode}")
    rows = []
    for key, original in expected.items():
        row = {k: original[k] for k in ("root", "technology", "expected", "sites")}
        for label in scans:
            sample = indexed[label][key]
            row[label] = view(sample) if label in ("base", "fixed") else {
                k: sample[k] for k in ("scanner", "assignment")}
        if native:
            sample = indexed["kiri"][key]
            row["kiri"] = {"scanner": sample["scanner"], **native_assignment(native, sample)}
        rows.append(row)
    inputs = ("inventory", "excluded", "tools", "sources", "gaps", "modules", "counts")
    base = {k: first[k] for k in inputs}
    delta = {k: last[k] for k in inputs if first[k] != last[k]}
    return {**pin(first), "base": base, "fixed_changes": delta, **({"native": native} if native else {}), "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("base", "fixed", "extra-base", "extra-fixed", "native", "out"):
        parser.add_argument(f"--{key}", required=True, type=Path)
    args = parser.parse_args()
    history = {label: read(HERE / f"module-{label}.json") for label in ("before", "after")}
    current = history["after"]
    report = {"inputs": {}, "projects": {}}
    saved = read(args.native)["projects"] if args.native.is_file() else None
    for filename, runs in (
            ("module-cases.json", {**history, "base": read(args.base), "fixed": read(args.fixed)}),
            ("module-boundaries.json", {"base": read(args.extra_base), "fixed": read(args.extra_fixed)})):
        path = HERE / filename
        cases = read(path)
        report["inputs"][filename] = {}
        for label, run in runs.items():
            if run["cases"] != sha256(path.read_bytes()).hexdigest() or run["projects"].keys() != cases.keys():
                raise ValueError(f"{filename}: changed expectations in {label}")
            if label != "before" and run["archive"] != current["archive"]:
                raise ValueError(f"{filename}: scanner changed in {label}")
            report["inputs"][filename][label] = {k: v for k, v in run.items() if k != "projects"}
        for name in cases:
            native = None
            if name in NATIVE:
                native = saved[name]["native"] if saved else read(args.native / f"{name}.json")
                if native["case"] != name or native["state"] != "ran":
                    raise ValueError(f"{name}: missing native observation")
            scans = {label: run["projects"][name] for label, run in runs.items()}
            report["projects"][name] = compare(name, scans, native)
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
