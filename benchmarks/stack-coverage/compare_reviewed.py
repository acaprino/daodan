"""Replay the reviewed W2 stack labels, keeping file detection separate from module assignment."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "minimum-product")]

from _meter import load_pins  # noqa: E402
from module_comparison import index, read, site  # noqa: E402
from module_tools import observe  # noqa: E402


PANELS = ("build-tool", "recurring-1", "recurring-2", "recurring-rest")


def inputs():
    """Use the same byte sequence as the case file passed to each module_scan.py run."""
    cases = {}
    for path in ["module-boundaries.json", *sorted(f"{p}-cases.json" for p in ("module", *PANELS))]:
        for name, rows in read(HERE / path).items():
            cases.setdefault(name, []).extend(rows)
    return {name: json.dumps({name: rows}).encode() for name, rows in cases.items()}


def labels():
    for name, old in read(HERE / "module-comparison.json")["projects"].items():
        for row in old["rows"]:
            yield name, old, "module", row, row["fixed"]["scanner"], row["fixed"]["assignment"]
    for panel in PANELS:
        projects = read(HERE / ("build-tools.json" if panel == "build-tool" else f"{panel}.json"))["projects"]
        for name, cases in read(HERE / f"{panel}-cases.json").items():
            old = projects[name]
            targets = ({**case, "technology": tool, "expected": field == "present"}
                       for case in cases for field in ("present", "absent") for tool in case.get(field, []))
            for row, check in zip(targets, old["checks"], strict=True):
                if check["site"] != row["sites"][0] or check.get("tool", check.get("technology")) != row["technology"]:
                    raise ValueError(f"{name}: mismatched label")
                previous = check["observations"][-1] if "observations" in check else check["after"]
                yield name, old, panel, row, previous, check.get("assignment")


def compare(directory, *, include_excluded=True):
    projects = {}
    expected = inputs()
    in_scope = set(load_pins())
    revision = None
    for name, old, panel, row, previous, assignment in labels():
        if name not in projects:
            report = read(directory / f"{name}.json")
            if report["cases"] != sha256(expected.pop(name)).hexdigest():
                raise ValueError(f"{name}: cases changed")
            pin = (report["daodan"], report["version"], report["archive"])
            if revision and revision != pin:
                raise ValueError(f"{name}: scanner changed")
            revision = pin
            current = report["projects"][name]
            projects[name] = current, index(current)
        if not include_excluded and name not in in_scope:
            continue
        project, rows = projects[name]
        key = "fixture" if "fixture" in old else "commit"
        if project[key] != old[key]:
            raise ValueError(f"{name}: project changed")
        sample = rows[site(row)]
        outcome = sample["scanner"] if panel == "module" else observe(
            project, sample, row.get("value"), require_line=row.get("line_required")
        )
        yield {"project": name, key: old[key], "panel": panel, "technology": row["technology"],
               "root": row["root"], "sites": row["sites"], "positive": row["expected"],
               "boundary": bool(row.get("boundary")), "in_scope": name in in_scope,
               "site": [previous, outcome], "module": [assignment, sample["assignment"]], "daodan": revision[0]}
    if expected:
        raise ValueError(f"missing labels for {sorted(expected)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="one module_scan.py report per project, named <case>.json")
    parser.add_argument("--inputs", action="store_true", help="write the case files to a fresh directory instead")
    parser.add_argument("--in-scope-only", action="store_true", help="emit only projects in MVP scope (cases.tsv)")
    args = parser.parse_args()
    if args.inputs:
        args.directory.mkdir(parents=True)
        for name, content in inputs().items():
            (args.directory / f"{name}.json").write_bytes(content)
    else:
        for item in compare(args.directory, include_excluded=not args.in_scope_only):
            print(json.dumps(item, sort_keys=True))
