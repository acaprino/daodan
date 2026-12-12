"""The module graph's `imports` and `calls` edges are no longer `scan`'s (`docs/architecture/steps/08-assemble-graph.md`, «Mechanics»).

They join files `parse` reads to the modules `scan` establishes (`docs/specs/pipeline-contract.md`, «The eight steps»), so `scan` writes the modules and the edges that need no
symbol (`declares`, `contains`, `uses`), reading none, and the first reader of the whole graph (`modules.ensure_graph`, which
every reader and the `union` step call) adds `imports` and `calls` in a second write of the same `modules.json`. The graph
every reader gets is the one of before.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from daodan.core import modules  # noqa: E402
from daodan.core import pipeline  # noqa: E402
from daodan.core import snapshot  # noqa: E402
# Imported before any patch: they take `semantic_reader` by name when first imported, and would keep the patch's raiser.
from daodan.core import store_consumers  # noqa: E402,F401
from daodan.core import store_graph  # noqa: E402,F401
from test_codebase_map_container_runner import manifest_of  # noqa: E402

FILES = {
    "libs/a/package.json": '{"name":"@acme/a","dependencies":{"@acme/b":"1"}}', "libs/a/project.json": '{"name":"a","implicitDependencies":["b"]}',
    "libs/a/index.ts": 'import { b } from "../b/index";\n\nexport function a() {\n  return b();\n}\n',
    "libs/b/package.json": '{"name":"@acme/b"}', "libs/b/project.json": '{"name":"b"}',
    "libs/b/index.ts": "export function b() {\n  return 1;\n}\n",
}
# Scan and the edges in one pass: the standalone Nx project `a` declares and imports `b`. The npm names wait for npm.
BEFORE = {"imports": [["a", "b"]], "declares": [["a", "b"]], "calls": [], "contains": [], "uses": []}


def _kinds(graph: dict) -> set[str]:
    return {edge["kind"] for edge in graph["edges"]}


def _relations(graph: dict) -> dict:
    names = {module["id"]: module["name"] for module in graph["modules"]}
    return {kind: sorted([names.get(e["source"], e["source"]), names.get(e["target"], e["target"])]
                         for e in graph["edges"] if e["kind"] == kind) for kind in BEFORE}


def test_scan_writes_the_modules_reading_no_symbol_and_the_graph_readers_get_is_the_whole_one(tmp_path):
    from daodan.core import semantic_store
    _, manifest = manifest_of(tmp_path / "split", FILES)
    no_symbols = AssertionError("scan read the snapshot's symbols")
    with mock.patch.object(snapshot, "resolved_imports", side_effect=no_symbols), \
            mock.patch.object(semantic_store, "semantic_reader", side_effect=no_symbols):
        result = pipeline.run(manifest, start="find_modules", stop="find_modules", fast_scan=True)
    assert "failed" not in result["find_modules"]
    scanned = json.loads(modules.graph_name(manifest).read_text(encoding="utf-8"))
    assert not {"imports", "calls"} & _kinds(scanned) and "declares" in _kinds(scanned)

    whole = modules.load_graph(Path(modules.ensure_graph(manifest)["graph"]))
    assert _relations(whole) == BEFORE
    assert whole["coverage"]["edges"] == {kind: len(pairs) for kind, pairs in BEFORE.items()}


def test_the_union_step_leaves_the_whole_graph(tmp_path):
    _, manifest = manifest_of(tmp_path, FILES)
    pipeline.run(manifest, start="find_modules", stop="find_modules", fast_scan=True)
    with mock.patch.object(pipeline.LinkCalls, "run", return_value={}), \
            mock.patch.object(pipeline.RunAndObserve, "run", return_value={}):
        pipeline.run(manifest, start="assemble_graph")
    graph = json.loads(modules.graph_name(manifest).read_text(encoding="utf-8"))
    assert "imports" in _kinds(graph)


# A call the names alone do not decide (two `run`), which an analyzer's index ends in `b`; the declared module is
# there because `calls` are derived only beside a module of members (`module_derive._module_edges`).
PROVEN = {
    "codebase-modules.json": json.dumps({"schema": modules.DECLARED_SCHEMA, "modules": [
        {"name": "Runner", "kind": "component", "responsibility": "Run", "members": ["libs/b/index.ts::run"],
         "evidence": ["libs/b/index.ts"]}]}),
    "libs/a/package.json": '{"name":"@acme/a"}', "libs/a/project.json": '{"name":"a"}',
    "libs/a/index.ts": "export function a(dep) {\n  return dep.run();\n}\n",
    "libs/b/package.json": '{"name":"@acme/b"}', "libs/b/project.json": '{"name":"b"}',
    "libs/b/index.ts": "export function run() {\n  return 1;\n}\n",
    "libs/c/package.json": '{"name":"@acme/c"}', "libs/c/project.json": '{"name":"c"}',
    "libs/c/index.ts": "export function run() {\n  return 2;\n}\n",
}


def test_a_whole_graph_gains_the_calls_an_analyzer_proves_after_it_was_completed(tmp_path):
    """The graph's `calls` are of the edge store they were derived with: completed before an analyzer's stage wrote the
    store (a reader during the pass, or a language analysed again after it failed), the graph is no longer whole, and the
    next `ensure_graph` derives its edges again with the analyzer's."""
    from test_codebase_map_edge_view import end, write_answers
    _, manifest = manifest_of(tmp_path, PROVEN)
    pipeline.run(manifest, start="find_modules", stop="find_modules", fast_scan=True)
    first = modules.ensure_graph(manifest)
    assert first["action"] == "completed" and "structure_only" not in first
    assert _relations(modules.load_graph(Path(first["graph"])))["calls"] == []
    assert modules.ensure_graph(manifest)["action"] == "none"

    write_answers(manifest, manifest.with_name("engine-edges.sqlite"),
                  {("libs/a/index.ts", 2): [end("libs/b/index.ts", "run", 1)]}, languages=("typescript",))
    assert modules.graph_state(manifest)["structure_only"] is True
    from daodan.core import engine_pass
    with mock.patch.object(engine_pass, "from_source", return_value=True):  # the stub's entry, read as the pinned analyzer's
        again = modules.ensure_graph(manifest)
    assert again["action"] == "completed" and "structure_only" not in again
    assert _relations(modules.load_graph(Path(again["graph"])))["calls"] == [["a", "b"]]
    assert modules.ensure_graph(manifest)["action"] == "none"
