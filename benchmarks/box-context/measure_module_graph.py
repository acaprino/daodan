"""Measure the text the commands box sends for each unit, from saved snapshots. No project code or model runs."""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

import cases
from daodan.core.boxes import module_commands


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
            texts = {name: unit["text"] for name, unit in given["modules"].items()}
        if not texts:
            parser.error(f"{case}: missing module graph in {manifest.parent}")
        if args.show and args.show[0] == case:
            print(texts[args.show[1]])
        sizes = {name: len(text) for name, text in texts.items()}
        row = {"case": case, "modules": sizes}
        rows.append(row)
        print(case, len(sizes), sum(sizes.values()), max(sizes.values(), default=0), flush=True)
    sizes = [size for row in rows for size in row["modules"].values()]
    summary = {"modules": len(sizes), "characters": sum(sizes), "median": statistics.median(sizes),
               "p90": sorted(sizes)[int(len(sizes) * .9)], "largest": max(sizes),
               "over": {limit: sum(size > limit for size in sizes) for limit in (6000, 12000, 24000)}}
    print(json.dumps(summary))
    if args.out:
        args.out.write_text(json.dumps({"cases": rows, "all": summary}, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8")


if __name__ == "__main__":
    main()
