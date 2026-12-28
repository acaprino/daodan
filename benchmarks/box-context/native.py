"""Measure native command discovery on the pinned corpus, without asking a model.

The historical worker used Daodan's Kiri container. The pipeline stops before it
chooses or executes project start and test commands. Use a fresh work folder
for a new measurement. The folder retains the snapshots for replay.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import time

import cases
import reach
import score

from daodan.core import container
from daodan.core.delegated_tasks import commands, runnable


def measure(case: str, work: Path) -> dict:
    started = time.monotonic()
    source = json.loads((cases.EXAMPLES / case / "source.json").read_text(encoding="utf-8"))
    truth = json.loads((score.NEEDED / f"{case}.json").read_text(encoding="utf-8"))
    if source["commit"] != truth["commit"]:
        raise ValueError(f"{case}: labels and checkout name different commits")

    manifest = cases.analysed(case, work, fast_scan=False)
    graph, record = commands._graph(manifest), commands._premap(manifest)
    if not graph or not record:
        raise ValueError(f"{case}: missing module graph or pre-map")
    project = manifest.parents[1] / "project"
    given = runnable.given(manifest, graph=graph, premap_record=record)
    roots = {row["unit"]: row["root"] for row in given["modules"]}
    counts = score.scored(truth, score.premap_commands(record, project), roots)
    starts = record.get("starts", ())
    return {
        "case": case,
        "commit": source["commit"],
        **counts,
        "label_problems": score.problems(truth, roots, project),
        "units": roots,
        "sources": record["sources"],
        "gaps": record["gaps"],
        "start_details": {
            "modes": dict(Counter(start["mode"] for start in starts)),
            "without_argv": dict(Counter(start["mode"] for start in starts if not start.get("argv"))),
            "image_declarations": [
                {"declared_in": start.get("declared_in"), "service": (start.get("image") or {}).get("compose_service")}
                for start in starts if start.get("mode") == "image"
            ],
        },
        "reach": reach.reached(case, work),
        "seconds": round(time.monotonic() - started, 2),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("names", nargs="*")
    parser.add_argument("--out", type=Path, required=True)
    # Daodan's engine runs one operation at a time (`engine.lock`): cases side by side find it busy, the pre-map's
    # commands do not run, and the modules fall back to the unit `project`.
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--control", action="store_true", help="run the same benchmark with the engine disabled")
    args = parser.parse_args()
    names = args.names or cases.CASES
    unknown = set(names) - set(cases.CASES)
    if unknown:
        parser.error(f"not in the benchmark corpus: {', '.join(sorted(unknown))}")
    if len(set(names)) != len(names) or args.jobs < 1:
        parser.error("select unique cases and at least one job")
    if args.control:
        os.environ["DAODAN_CONTAINER"] = "off"
        engine = "off"
    else:
        engine = container.find_engine().name
    work = args.work.resolve()

    def one(case: str) -> dict:
        try:
            row = measure(case, work)
        except Exception as error:  # noqa: BLE001 - record each case and continue the measurement
            row = {"case": case, "error": f"{type(error).__name__}: {error}"}
        outcome = row["error"] if "error" in row else f"measured, {len(row['label_problems'])} label problems"
        print(f"{case}: {outcome}", flush=True)
        return row

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        rows = list(pool.map(one, names))
    measured = [row for row in rows if "error" not in row]
    totals = (
        {key: sum(row[key] for row in measured) for key, value in measured[0].items() if type(value) is int}
        if measured else {}
    )
    valid = len(measured) == len(rows) and all(not row["label_problems"] for row in measured)
    report = {
        "given": "premap-control" if args.control else "premap-native",
        "container": engine,
        "near": score.NEAR,
        "valid": valid,
        "cases": rows,
        "all": totals,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(totals), flush=True)
    return 0 if valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
