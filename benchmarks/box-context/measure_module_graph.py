"""Measure the commands box's graph text per module from saved snapshots. No project code or model runs."""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

import cases
from daodan.core.boxes import commands, module_graph
from daodan.core.entry_points import flow_entries
from daodan.core.snapshot_store import open_snapshot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    rows = []
    for case in cases.CASES:
        manifest = cases.manifest(case, args.work)
        graph = commands._graph(manifest)
        if not graph:
            parser.error(f"{case}: missing module graph in {manifest.parent}")
        entries, _ = flow_entries.evidence(manifest)
        with open_snapshot(manifest, expected_format="sqlite") as store:
            if not module_graph.available(store.connection):
                parser.error(f"{case}: snapshot has no import graph or PageRank")
            found = module_graph.collect(store.connection, graph, commands._units(graph), entries)
        sizes = {name: len("\n".join(module_graph.lines(facts))) for name, facts in found.items()}
        row = {"case": case, "modules": sizes}
        rows.append(row)
        print(case, len(sizes), sum(sizes.values()), max(sizes.values(), default=0), flush=True)
    sizes = [size for row in rows for size in row["modules"].values()]
    summary = {"modules": len(sizes), "characters": sum(sizes), "median": statistics.median(sizes),
               "largest": max(sizes), "over": {limit: sum(size > limit for size in sizes)
                                                for limit in (3000, 6000, 12000, 24000)}}
    print(json.dumps(summary))
    if args.out:
        args.out.write_text(json.dumps({"cases": rows, "all": summary}, ensure_ascii=False, indent=2) + "\n",
                            encoding="utf-8")


if __name__ == "__main__":
    main()
