"""The experimental commands box consumes graph facts and keeps checked commands once."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import boxes  # noqa: E402
from daodan.core.boxes import commands, module_commands, module_graph  # noqa: E402
from test_boxes import PACKAGE, Said, answer, command, masked  # noqa: E402,F401


def test_module_graph_retains_rank_and_reaches_only_within_the_module():
    graph = {"modules": [
        {"id": "p", "paths": ["pkg"], "excluded": [], "provenance": "build"},
        {"id": "l", "paths": ["lib"], "excluded": [], "provenance": "build"},
    ], "edges": [{"kind": "imports", "source": "p", "target": "l"}]}
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE sem_rank(node, score)")
        db.executemany("INSERT INTO sem_rank VALUES (?, ?)",
                       [("pkg/main.py", 0.1), ("pkg/config.py", 0.4), ("pkg/worker.py", 0.3), ("lib/api.py", 0.2)])
        db.execute("CREATE TABLE sem_edges(source, target)")
        db.executemany("INSERT INTO sem_edges VALUES (?, ?)",
                       [("pkg/main.py", "pkg/worker.py"), ("pkg/worker.py", "lib/api.py")])
        facts = module_graph.collect(db, graph, {"p": "app", "l": "lib"}, [{"site": "pkg/main.py:4"}])
    assert facts["app"] == {"ranked": ["pkg/config.py", "pkg/worker.py", "pkg/main.py"],
                            "unimported": ["pkg/config.py", "pkg/main.py"], "roots": ["pkg/main.py"],
                            "entries": {"pkg/main.py": ["pkg/worker.py"]}, "uses": ["lib"], "used_by": []}
    assert facts["lib"]["used_by"] == ["app"]


def _command(file, line, name, call, runs, **more):
    return {"id": f"{file}:{name}", "by": "static", "file": file, "line": line, "name": name, "params": [],
            "root": file.rpartition("/")[0] or ".", "call": call, "runs": runs, "needs": [], "open": [], **more}


def test_a_unit_text_shows_its_nodes_then_what_runs_them_and_cuts_the_rest_to_names(monkeypatch):
    graph = {"modules": [{"id": "w", "name": "web", "paths": ["apps/web"], "excluded": [], "provenance": "build"},
                         {"id": "r", "name": "root", "paths": ["."], "excluded": [], "provenance": "build"}]}
    nodes = [
        _command("Makefile", 3, "lint", ["make", "lint"], [[4, "@ruff check ."]]),
        _command("Makefile", 6, "up", ["make", "up"], [[7, "@$(RUN) dev"], [8, "echo up"]], needs=["lint"], open=["RUN"]),
        _command("Makefile", 9, "serve", ["make", "serve"], [[10, "cd apps/web && npm run dev"]]),
        _command("apps/web/package.json", 5, "dev", ["npm", "run", "dev"], [[5, "vite"]]),
        _command("apps/web/package.json", 6, "all", ["npm", "run", "all"], [[6, "npm run dev -- --host"]]),
        _command("other/Makefile", 1, "x", ["make", "x"], [[2, "true"]]),
    ]
    linked = module_graph.links(nodes)
    assert linked["apps/web/package.json:all"][1] == {"apps/web/package.json:dev"}  # calls, from the same folder
    assert linked["Makefile:up"][1] == {"Makefile:lint"} and not linked["Makefile:serve"][1]  # needs; another folder
    pool = module_graph.subgraph(nodes, linked, graph["modules"][0], graph, {"w": "web", "r": "root"})
    assert [node["id"] for node in pool["nodes"]] == [
        "apps/web/package.json:dev", "apps/web/package.json:all", "Makefile:serve", "Makefile:lint", "Makefile:up"]
    assert pool["named"] == {"Makefile:serve"}  # a path inside the unit's folder; `other/Makefile` is in no pool
    variables = {"Makefile": {"RUN": [(1, "RUN ?= $(BIN) run", ["BIN"])], "BIN": [(2, "BIN := npm", [])],
                              "UNUSED": [(11, "UNUSED = 1", [])]}}
    found = {"starts:0": {"root": "apps/web", "argv": ["npm", "run", "dev"], "kind": "starts", "needs_build": True,
                          "declared_in": "apps/web/package.json#scripts.dev"},
             "tests:0": {"root": ".", "argv": ["pytest"], "kind": "tests", "declared_in": "pytest.ini"}}
    monkeypatch.setattr(module_graph, "NODE_CHARS", 150)
    text, citable, shown = module_graph.text(
        "web", "{}", ["apps/web/package.json:2| \"name\": \"web\","],
        ["apps/web/package.json:5 script dev", "apps/web/main.ts:1 bin"], found, pool, variables, ["apps/web/main.ts"])
    assert text.splitlines() == [
        "UNIT: web", "{}", 'apps/web/package.json:2| "name": "web",', "ENTRY: apps/web/main.ts:1 bin",
        "FOUND:", " tests:0 | pytest | root . | pytest.ini",
        "NODES:",
        "== apps/web/package.json | npm run <name> | root apps/web | static | in UNIT",
        " dev @5 [starts:0 needs_build]", "   5| vite", " all @6 needs dev", "   6| npm run dev -- --host",
        "== Makefile | make <name> | root . | static",
        " serve @9 *", "   10| cd apps/web && npm run dev", " also: lint up",
        "SKELETON:", "apps/web/main.ts"]
    assert shown == ["apps/web/package.json:dev", "apps/web/package.json:all", "Makefile:serve"]
    assert citable["Makefile:up"] == {"root": ".", "call": ["make", "up"], "declared_in": "Makefile:6"}  # by name
    assert citable["apps/web/package.json:dev"]["premap"] == "starts:0" and citable["tests:0"]["call"] == ["pytest"]
    monkeypatch.setattr(module_graph, "NODE_CHARS", 6000)
    text, _, _ = module_graph.text("web", "{}", [], [], {}, pool, variables, [])
    assert text.endswith("VARS:\n== Makefile\n 1| RUN ?= $(BIN) run\n 2| BIN := npm")


def test_step_two_accepts_a_shared_start_and_grounds_its_build(tmp_path):
    (tmp_path / "package.json").write_text(PACKAGE, encoding="utf-8")
    (tmp_path / "Makefile").write_text("build:\n\t@true\n", encoding="utf-8")
    premap = {"starts:0": {"root": ".", "kind": "starts", "argv": ["npm", "run", "dev"],
                           "declared_in": "package.json#scripts.dev"}}
    unit = {"module": {"root": "web"}, "entries": [], "found": premap, "files": {},
            "graph": {"uses": [], "used_by": [], "entries": {}, "unimported": [], "ranked": []}}
    given = {"modules": {"web": unit, "api": unit}, "evidence_partial": None}
    build = {"root": ".", "argv": ["make", "build"], "source": "project", "declared_in": "Makefile:1",
             "has": "build:", "rests_on": [], "why": None}
    picked = command(status="confirmed", premap_id="starts:0", declared_in="package.json#scripts.dev",
                     build=build, prepare=None)
    wrong = command(premap_id=None, argv=["npm", "run", "other"], declared_in="package.json#scripts.dev",
                    build=None, prepare=None)
    wrong_line = command(premap_id=None, argv=["npm", "run", "other"], declared_in="package.json:5",
                         build=None, prepare=None)
    engine = Said(json.dumps(answer(picked, wrong, wrong_line)))
    record = boxes.run(module_commands.BOX, given, engine, commands.project(tmp_path))
    [start] = record["output"]["commands"]
    assert start["modules"] == {"api": ["web"], "web": ["web"]}
    assert start["premap"] == {"starts:0": "confirmed"}
    assert start["build"] == build
    assert [gap["kind"] for gap in record["gaps"]] == ["box_commands_dropped"] * 4
    assert all("FOUND starts:0:" in task["prompt"] for task in engine.tasks)
