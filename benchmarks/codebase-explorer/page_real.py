"""The page measure of `modal_page_scale.py` on real graphs, with this machine's Chromium: no Modal, nothing of a project
runs.

    NODE_PATH=<the folder that holds playwright-core> python benchmarks/codebase-explorer/page_real.py \\
        polar+web tududi+all scale:400 [--repeat 5] [--out benchmarks/codebase-explorer/results/page-real.json]
    python benchmarks/codebase-explorer/page_real.py --rank 5
    python benchmarks/codebase-explorer/page_real.py --part scale:400 dense \\
        [--out benchmarks/codebase-explorer/results/part.json]
    NODE_PATH=<the same folder> python benchmarks/codebase-explorer/page_real.py --press scale:400 "dense+componente 1" \\
        [--out benchmarks/codebase-explorer/results/part-page.json]

A graph is a case of `examples/` (its `.daodan`, read as the App opens it), a `.daodan` or `visual.json` file,
`scale:<n>`, the synthetic export of `scale.py`, whose first graph shows 0.9 n nodes, or `dense`, the archive of
`view_scale.py`. The names after each `+` are the groups to open one after the other; `+all` alone serves the first
graph with every group of it already open. The page's times and the p95 of its selections are the medians of `--repeat`
loads, the service's time that of as many calls. `--rank` measures nothing: it counts the first graph of every case and
prints the densest. `--part` measures without a browser how long ELK takes for the parts the page draws in place of a
graph too large to lay out (`part.mjs`, with the packages of `viewer`). `--press` draws them in the page: it opens the
groups, presses «Mostra una parte del grafo» and goes on from thing to thing.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tests" / "fixtures" / "benchmarks" / "codebase-explorer")]

import scale  # noqa: E402
import view_scale  # noqa: E402
from daodan.core import app_view, project_file, project_rows, service_registry, visual  # noqa: E402

TIMES = ("view_ms", "layout_ms", "painted_ms", "selection_p95_ms", "unbounded_ms")


def envelope(graph: str) -> dict:
    if graph == "dense":
        return view_scale.envelope()
    if graph.startswith("scale:"):
        return scale.envelope(int(graph.removeprefix("scale:")))
    path = Path(graph) if Path(graph).is_file() else ROOT / "examples" / graph / f"{graph}.daodan"
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    db = project_file.open_project(path)
    try:
        return project_rows.to_envelope(db)
    finally:
        db.close()


def rank(shown: int) -> None:
    sizes = []
    for path in sorted((ROOT / "examples").glob("*/*.daodan")):
        view = app_view.view(envelope(str(path)))
        sizes.append((len(view["edges"]), len(view["nodes"]), path.stem))
    for at in (0, 1):
        print(("edges", "nodes")[at], "median", statistics.median(size[at] for size in sizes), "of", len(sizes))
    for edges, nodes, name in sorted(sizes, reverse=True)[:shown]:
        print(name, f"nodes={nodes}", f"edges={edges}")


def opening(data: dict) -> tuple[str, ...]:
    """The nodes of the first graph that open: the view refuses the others."""
    found = []
    for node in app_view.view(data)["nodes"]:
        try:
            app_view.view(data, (node["id"],))
            found.append(node["id"])
        except ValueError:
            continue
    return tuple(found)


def measured(case: dict) -> dict:
    alone = case.get("unbounded") or {}  # a layout that does not end counts as the time it was given
    return {**case, "selection_p95_ms": (case["selection_ms"] or {}).get("p95"),
            "unbounded_ms": alone.get("ms") or alone.get("over_ms")}


def loads_of(data: dict, opened: tuple[str, ...], mode: str, groups: list[str], repeat: int) -> list[dict]:
    """What `measure.js` reads in `repeat` loads of the committed page on `data`."""
    marks = service_registry.Marks()
    with tempfile.TemporaryDirectory(prefix="daodan-page-real-") as folder:
        (Path(folder) / "visual.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        routes = visual.export_routes(Path(folder))
        if opened:
            routes["/api/view"] = lambda query: app_view.view(data, opened)
        server = visual.make_server(Path(folder), ROOT / "daodan" / "assets" / "viewer", port=0, routes=routes,
                                    files=visual.mark_files(marks))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            return [json.loads(subprocess.run(
                ["node", str(HERE / "measure.js"), f"http://127.0.0.1:{server.server_address[1]}/", mode, *groups],
                check=True, stdout=subprocess.PIPE, text=True, encoding="utf-8", timeout=600, env=os.environ).stdout)
                for _ in range(repeat)]
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)
            marks.close()


def measure(graph: str, groups: list[str], repeat: int) -> dict:
    data = envelope(graph)
    opened = opening(data) if groups == ["all"] else ()
    service = []
    for _ in range(repeat):
        started = time.perf_counter()
        app_view.view(data, opened)
        service.append((time.perf_counter() - started) * 1000)
    loads = loads_of(data, opened, "graph", [] if opened else groups, repeat)
    cases = {}
    for name in loads[-1]["cases"]:
        every = [measured(load["cases"][name]) for load in loads]
        last = every[-1]
        cases[name] = {**last, "loads": [{key: case[key] for key in ("status", *TIMES)} for case in every],
                       **{key: statistics.median(times) if (times := [c[key] for c in every if c[key] is not None])
                          else None for key in TIMES}}
    return {"graph": graph, "entities": len(data["entities"]), "relations": len(data["relations"]),
            "opened": len(opened), "service_view_ms": round(statistics.median(service), 1), "repeat": repeat, "cases": cases,
            "page_errors": [error for load in loads for error in load["page_errors"]],
            **{key: loads[-1][key] for key in ("browser", "cores", "fps")}}


def part(graph: str, groups: list[str]) -> dict:
    data = envelope(graph)
    view = app_view.view(data, opening(data) if groups == ["all"] else tuple(groups))
    done = subprocess.run(["node", str(HERE / "part.mjs")], input=json.dumps(view), check=True, stdout=subprocess.PIPE,
                          text=True, encoding="utf-8", timeout=300, env=os.environ)
    return {"graph": "+".join([graph, *groups]), **json.loads(done.stdout)}


def pressed(graph: str, groups: list[str]) -> dict:
    return {"graph": "+".join([graph, *groups]), **loads_of(envelope(graph), (), "part", groups, 1)[0]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("graphs", nargs="*", metavar="graph[+group...]")
    parser.add_argument("--rank", type=int, default=0)
    parser.add_argument("--part", action="store_true")
    parser.add_argument("--press", action="store_true")
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--out", type=Path)
    asked = parser.parse_args()
    if asked.rank:
        rank(asked.rank)
    results = []
    for graph, *groups in (spec.split("+") for spec in asked.graphs):
        results.append(part(graph, groups) if asked.part else pressed(graph, groups) if asked.press
                       else measure(graph, groups, asked.repeat))
        if asked.part or asked.press:
            print(json.dumps(results[-1]), flush=True)
        for name, case in results[-1].get("cases", {}).items():
            print(graph, name, f"opened={results[-1]['opened']}", f"drawn={sum(load['status'] == 'painted' for load in case['loads'])}/{asked.repeat}",
                  *(f"{key}={case[key]}" for key in ("nodes", "edges", *TIMES)), flush=True)
        if asked.out:
            asked.out.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
