"""Measure the text the commands box sends for each unit (its first call), from saved snapshots. No project code or
model runs. Per case and in all: `characters`, the texts' sum; `repeated`, those of them that repeat the root's README
files and the CI already sent with another unit of the project (`module_commands.repeated`, the CI since v7); `before`,
those of the files given whole and of the prose list (README, example environment files, `PROSE`, and since v7 the
CI); `largest`, the longest text; `left`, what a text left out, whatever the cause (since v7 also FOUND facts, nodes,
CI jobs and files past a list). Printed in that order after the case and its units: figures of v6 and v7 differ."""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

import cases
from daodan.core.delegated_tasks import module_commands


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--show", nargs=2, metavar=("CASE", "UNIT"), help="print one unit's text")
    args = parser.parse_args()
    rows = []
    for case in cases.CASES:
        manifest = cases.manifest(case, args.work)
        with module_commands.prepared(manifest) as (given, _project):
            units = given["modules"]
        if not units:
            parser.error(f"{case}: missing module graph in {manifest.parent}")
        if args.show and args.show[0] == case:
            print(units[args.show[1]]["text"])
        sizes = {name: len(unit["text"]) for name, unit in units.items()}
        row = {"case": case, "modules": sizes, "characters": sum(sizes.values()),
               "repeated": module_commands.repeated(given), "before": sum(unit["before"] for unit in units.values()),
               "largest": max(sizes.values()),
               "left": sorted({rel for unit in units.values() for names in unit["left"].values() for rel in names})}
        rows.append(row)
        print(case, len(sizes), *(row[key] for key in ("characters", "repeated", "before", "largest", "left")),
              flush=True)
    sizes = [size for row in rows for size in row["modules"].values()]
    summary = {"modules": len(sizes), **{key: sum(row[key] for row in rows) for key in ("characters", "repeated",
                                                                                         "before")},
               "median": statistics.median(sizes), "p90": sorted(sizes)[int(len(sizes) * .9)], "largest": max(sizes),
               "over": {limit: sum(size > limit for size in sizes) for limit in (12000, 24000, 60000)}}
    summary["not_repeated"] = summary["characters"] - summary["repeated"]
    print(json.dumps(summary))
    if args.out:
        args.out.write_text(json.dumps({"cases": rows, "all": summary}, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8")


if __name__ == "__main__":
    main()
