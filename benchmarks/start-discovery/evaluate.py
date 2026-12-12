"""Score the saved discovery runs and source ablations against box-context/needed."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "box-context"))
import cases  # noqa: E402
from score import NEEDED, brings_part, covered_units, covers, folder, scored  # noqa: E402
from daodan.core.delegated_tasks import commands  # noqa: E402

IMPLEMENTED = ("declared", "launcher")


def candidates(path: Path, roots: dict[str, str]) -> list[dict]:
    result = json.loads(path.read_text(encoding="utf-8"))
    found = []
    for row in result["commands"]:
        provenance = row["provenance"][0]
        folders = set(row["modules"])
        found.append({"root": row["cwd"], "argv": row["argv"], "kind": row["kind"] + "s",
                      "place": (provenance["file"], provenance["line"], True),
                      "modules": {unit: [row.get("surface")] for unit, root in roots.items() if folder(root) in folders}})
    return found


def matches(truth: dict, found: list[dict]) -> dict[int, set[str]]:
    return {index: {unit for one in found if covers(one, need)
                    and (not need.get("build") or brings_part(one, need, "build"))
                    for unit in covered_units(one, need)}
            for index, need in enumerate(truth["needs"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    rows = []
    for case in cases.CASES:
        truth = json.loads((NEEDED / f"{case}.json").read_text(encoding="utf-8"))
        graph = commands._graph(cases.manifest(case, args.work))
        if not graph:
            parser.error(f"{case}: missing saved graph")
        names = commands._units(graph)
        roots = {names[one["id"]]: commands._module(one)["root"] for one in commands._physical(graph)}
        first = candidates(args.results / f"{case}.json", roots)
        baseline = matches(truth, first)
        exclusive = {}
        for source in IMPLEMENTED:
            without = candidates(args.results / f"{case}-without-{source}.json", roots)
            remaining = matches(truth, without)
            exclusive[source] = [{**truth["needs"][index], "units": sorted(units - remaining[index])}
                                 for index, units in baseline.items() if units - remaining[index]]
        rows.append({"case": case, **scored(truth, first, roots), "exclusive": exclusive})
    totals = {key: sum(row[key] for row in rows) for key, value in rows[0].items() if isinstance(value, int)}
    by_source = {source: [row["case"] for row in rows if row["exclusive"][source]] for source in IMPLEMENTED}
    print(json.dumps({"all": totals, "exclusive_projects": by_source}))
    args.out.write_text(json.dumps({"cases": rows, "all": totals, "exclusive_projects": by_source,
                                    "threshold_met": {source: len(projects) >= 2 for source, projects in by_source.items()},
                                    "unimplemented": ["entry_point", "framework_default"]},
                                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
