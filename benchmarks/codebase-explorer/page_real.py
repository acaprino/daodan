"""The page measure of `modal_page_scale.py` on real graphs, with this machine's Chromium: no Modal, nothing of a project
runs.

    NODE_PATH=<the folder that holds playwright-core> python benchmarks/codebase-explorer/page_real.py \\
        polar+web scale:400 dense [--repeat 3] [--out benchmarks/codebase-explorer/results/page-real.json]
    python benchmarks/codebase-explorer/page_real.py --rank 5

A graph is a case of `examples/` (its `.daodan`, read as the App opens it), a `.daodan` or `visual.json` file,
`scale:<n>`, the synthetic export of `scale.py` with n visible nodes, or `dense`, the archive of `view_scale.py`. The
names after each `+` are the groups to open one after the other. The page's times are the medians of `--repeat` loads.
`--rank` measures nothing: it counts the first graph of every case and prints the densest.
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
from daodan.core import app_view, project_file, project_rows, visual  # noqa: E402

TIMES = ("view_ms", "layout_ms", "painted_ms")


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


def measure(graph: str, groups: list[str], repeat: int) -> dict:
    data = envelope(graph)
    started = time.perf_counter()
    app_view.view(data)
    service_ms = round((time.perf_counter() - started) * 1000, 1)
    with tempfile.TemporaryDirectory(prefix="daodan-page-real-") as folder:
        (Path(folder) / "visual.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        server = visual.make_server(Path(folder), ROOT / "daodan" / "assets" / "viewer", port=0,
                                    routes=visual.export_routes(Path(folder)))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            loads = [json.loads(subprocess.run(
                ["node", str(HERE / "measure.js"), f"http://127.0.0.1:{server.server_address[1]}/", "graph", *groups],
                check=True, stdout=subprocess.PIPE, text=True, encoding="utf-8", timeout=600, env=os.environ).stdout)
                for _ in range(repeat)]
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)
    cases = {}
    for name, last in loads[-1]["cases"].items():
        every = [load["cases"][name] for load in loads]
        cases[name] = {**last, "statuses": [case["status"] for case in every],
                       **{key: statistics.median(times) if (times := [c[key] for c in every if c[key] is not None])
                          else None for key in TIMES}}
    return {"graph": graph, "entities": len(data["entities"]), "relations": len(data["relations"]),
            "service_view_ms": service_ms, "repeat": repeat, "cases": cases,
            "page_errors": [error for load in loads for error in load["page_errors"]],
            **{key: loads[-1][key] for key in ("browser", "cores", "fps")}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("graphs", nargs="*", metavar="graph[+group...]")
    parser.add_argument("--rank", type=int, default=0)
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--out", type=Path)
    asked = parser.parse_args()
    if asked.rank:
        rank(asked.rank)
    results = []
    for graph, *groups in (spec.split("+") for spec in asked.graphs):
        results.append(measure(graph, groups, asked.repeat))
        for name, case in results[-1]["cases"].items():
            print(graph, name, *(f"{key}={case[key]}" for key in ("status", "nodes", "edges", *TIMES)),
                  f"unbounded={case.get('unbounded')}", flush=True)
        if asked.out:
            asked.out.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
