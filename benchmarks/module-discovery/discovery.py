"""One run of Step 4 (`find_modules`) on a checkout, through the pipeline's own API (`snapshot.read_project`, then
`pipeline.run` through `find_modules`), reduced to what `compare.py` scores: the build units and virtual modules of
`modules.json` with their files, the `declares` and `contains` edges, the pre-map's sources, units and gaps, and the
network answers of the analysis. The host launcher (`run.py`) and the Modal launcher (`modal_discovery.py`) both call
`measure`; inside a Modal VM this file is the program (`__main__`), which prints `RESULT <json>`."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

BUILD_EDGES = ("declares", "contains")  # what Step 4 writes; `imports` and `calls` come in Step 8


def checkout(project: Path, source: dict) -> None:
    """The case's repository at its commit (`real_build_tools.checkout_source`: a depth-1 fetch, hooks off)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
    from real_build_tools import checkout_source
    checkout_source(project, source)


def _root(module: dict) -> str:
    folders = [one["path"] for one in module.get("members") or () if one.get("kind") == "directory"]
    return folders[0] if folders else (module.get("paths") or ["."])[0]


def _gap(gap: dict) -> dict:
    keep = ("kind", "path", "source", "unit", "language", "cause", "detail")
    return {key: str(gap[key])[:300] for key in keep if gap.get(key) not in (None, "", [])}


def reduce(out: Path) -> dict:
    """The facts of `modules.json` and `premap.json` beside the snapshot that the scoring reads."""
    graph = json.loads((out / "modules.json").read_text(encoding="utf-8"))
    premap = json.loads((out / "premap.json").read_text(encoding="utf-8"))
    modules = [{"id": one["id"], "name": one.get("name"), "named": one.get("named"), "root": _root(one),
                "provenance": one.get("provenance"), "kind": one.get("kind"),
                "ecosystems": one.get("ecosystems") or [], "manifests": one.get("manifests") or [],
                "files": sorted(one.get("files") or ())}
               for one in graph["modules"] if one.get("provenance") in ("build", "virtual")]
    edges = sorted({(edge["kind"], edge["source"], edge["target"]) for edge in graph.get("edges") or ()
                    if edge.get("kind") in BUILD_EDGES})
    sources = {row["source"]: {"state": row.get("state"), "seconds": row.get("seconds")}
               for row in premap.get("sources") or ()}
    return {"modules": modules, "edges": [list(edge) for edge in edges],
            "module_gaps": [_gap(gap) for gap in graph.get("gaps") or ()],
            "premap": {"sources": sources, "routes": premap.get("routes", {}),
                       "packages": len(premap.get("packages", ())),
                       "units": [{"root": unit.get("root"), "kind": unit.get("kind"), "name": unit.get("name"),
                                  "manifest": unit.get("manifest")} for unit in premap.get("units") or ()],
                       "gaps": [_gap(gap) for gap in premap.get("gaps") or ()]}}


def _answers(out: Path) -> list[dict]:
    """The hosts `allow_all_hosts` answered for this analysis («consenti una volta», AGENTS.md), from the journal's
    closing warning (`pipeline._flagged`)."""
    journal = out / "pipeline-events.jsonl"
    found: list[dict] = []
    if journal.is_file():
        for line in journal.read_text(encoding="utf-8").splitlines():
            event = json.loads(line)
            found = (event.get("data") or {}).get("answers") or found
    return [{key: one.get(key) for key in ("host", "port", "tool", "answer", "by")} for one in found]


def measure(project: Path, out: Path, *, fast_scan: bool) -> dict:
    """Steps 1 to 4 on `project`, the snapshot in `out`. With `fast_scan` the readers run and no model source does
    (`runner=None`); otherwise every public host a model command asks for is allowed once for this analysis."""
    from daodan.core import pipeline, snapshot
    out.mkdir(parents=True, exist_ok=True)
    manifest = out / "manifest.sqlite"
    started = time.monotonic()
    snapshot.read_project(project, manifest)
    read = round(time.monotonic() - started, 1)
    steps = pipeline.run(manifest, stop="find_modules", fast_scan=fast_scan, allow_all_hosts=not fast_scan)
    seconds = {"snapshot": read, "total": round(time.monotonic() - started, 1)}
    failed = {name: step for name, step in steps.items() if isinstance(step, dict) and "failed" in step}
    if failed or not (out / "modules.json").is_file():
        return {"state": "failed", "seconds": seconds, "failed": failed, "network": _answers(out)}
    return {"state": "ran", "seconds": seconds, "network": _answers(out), **reduce(out)}


if __name__ == "__main__":  # in a Modal VM: python discovery.py '<source.json>' full|fast
    source, mode = json.loads(sys.argv[1]), sys.argv[2]
    work = Path("/work")
    try:
        work.mkdir(parents=True, exist_ok=True)
        checkout(work / "project", source)
        result = measure(work / "project", work / "out", fast_scan=mode == "fast")
    except Exception as error:  # the launcher records the cause; the case is not dropped silently
        result = {"state": "blocked", "cause": f"{type(error).__name__}: {error}"[:2000]}
    print("RESULT " + json.dumps(result, ensure_ascii=False), flush=True)
