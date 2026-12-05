"""The experimental commands box consumes graph facts and keeps checked commands once."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import boxes  # noqa: E402
from daodan.core.boxes import commands, module_commands, module_graph  # noqa: E402
from test_boxes import PACKAGE, Said, answer, masked  # noqa: E402,F401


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


def _said(**given) -> dict:
    """A command of the v6 schema: every field, null or empty where `given` says nothing."""
    return {"kind": "starts", **_part(), "surface": None, "port": None, "runner": None, "premap_id": None,
            "build": None, "prepare": None, **given}


def _part(**given) -> dict:
    return {"node": None, "args": [], "root": None, "argv": [], "source": "project", "declared_in": None, "has": None,
            "rests_on": [], "why": None, **given}


def _given(tmp_path, *units):
    """A project with a web module below a root Makefile and justfile, and the units `prepared` would give of it."""
    (tmp_path / "apps/web").mkdir(parents=True)
    (tmp_path / "apps/web/package.json").write_text(PACKAGE, encoding="utf-8")
    (tmp_path / "Makefile").write_text("build:\n\t@true\nstart:\n\tdocker compose up\n", encoding="utf-8")
    found = module_commands._found({
        "starts": [{"root": "apps/web", "argv": ["npm", "run", "dev"], "declared_in": "apps/web/package.json#scripts.dev",
                    "needs_build": True}],
        "tests": [{"root": "apps/web", "runner": "vitest", "args": ["run"], "declared_in": "apps/web/package.json"}]})
    nodes = {"Makefile:start": {"root": ".", "call": ["make", "start"], "declared_in": "Makefile:3"},
             "Makefile:build": {"root": ".", "call": ["make", "build"], "declared_in": "Makefile:1"},
             "justfile:run": {"root": ".", "call": ["just", "run"], "declared_in": "justfile:42"},
             "apps/web/package.json:dev": {"root": "apps/web", "call": ["npm", "run", "dev"],
                                           "declared_in": "apps/web/package.json:4", "premap": "starts:0"},
             **{key: {"root": fact["root"], "call": fact["argv"], "declared_in": fact["declared_in"], "premap": key}
                for key, fact in found.items()}}
    unit = lambda name: {"module": {"root": "apps/web"}, "found": found, "text": f"UNIT: {name}", "nodes": nodes,  # noqa: E731
                         "shown": []}
    return {"modules": {name: unit(name) for name in units}, "evidence_partial": None}, commands.project(tmp_path)


def test_a_node_gives_a_command_its_folder_words_and_place_and_one_call_asks_a_unit(tmp_path):
    given, project = _given(tmp_path, "web", "api")
    start = _said(node="Makefile:start", premap_id="starts:0", root="apps/web", argv=["npm", "start"], surface="web",
                  declared_in="apps/web/package.json:9", has="invented", rests_on=["nowhere:1"], why="so",
                  build=_part(node="Makefile:build", root="nowhere", has="invented"))
    engine = Said(json.dumps(answer(start, _said(node="justfile:run", args=["web"]),
                                    _said(kind="tests", node="tests:0"), _said(node="Makefile:deploy", surface="tui"))))
    record = boxes.run(module_commands.BOX, given, engine, project)
    assert sorted(task["prompt"] for task in engine.tasks) == ["UNIT: api", "UNIT: web"]  # one call a unit, its text
    assert not any("FILES:" in task["prompt"] or "LAST" in task["prompt"] for task in engine.tasks)
    made, run, tests = record["output"]["commands"]
    # what the answer wrote of root, argv, place and grounds is not read: the node says them
    assert (made["root"], made["argv"], made["declared_in"], made["source"]) == (".", ["make", "start"], "Makefile:3",
                                                                                "project")
    assert (made["has"], made["rests_on"], made["why"]) == (None, [], None)
    assert made["status"] == "corrected" and made["premap"] == {"starts:0": "corrected"}
    assert made["modules"] == {"api": ["web"], "web": ["web"]} and "node" not in made and "args" not in made
    assert made["build"] == {"root": ".", "argv": ["make", "build"], "source": "project", "declared_in": "Makefile:1",
                             "has": None, "rests_on": [], "why": None}
    assert (run["root"], run["argv"], run["status"], run["premap"]) == (".", ["just", "run", "web"], "added", {})
    # a pre-map test has a runner and arguments and no argv: its words are theirs, and it is confirmed
    assert (tests["argv"], tests["status"], tests["premap"]) == (["vitest", "run"], "confirmed", {"tests:0": "confirmed"})
    assert [(gap["kind"], gap["detail"]) for gap in record["gaps"]] == [
        ("box_commands_dropped", f"{unit}: 'Makefile:deploy' is no node of this module's text") for unit in ("api", "web")]


def test_the_best_grounded_command_of_an_interface_stays_whatever_the_order(tmp_path):
    given, project = _given(tmp_path, "web")
    proposal = _said(root=".", argv=["docker", "compose", "up"], source="proposal", rests_on=["Makefile:4"],
                     why="the Makefile runs it", surface="web")
    cited = _said(root="apps/web", argv=["npm", "run", "dev"], declared_in="apps/web/package.json:4",
                  has='"dev": "vite --port 5173"', surface="web")
    node = _said(node="apps/web/package.json:dev", surface="web")
    for order in ((node, proposal, cited), (proposal, cited, node)):
        output, gaps = module_commands.check(given, {"commands": [{**one, "unit": "web"} for one in order], "gaps": []},
                                             project)
        [kept] = output["commands"]
        # the node's own fact is the one it confirms, with no premap_id in the answer
        assert (kept["argv"], kept["declared_in"], kept["premap"]) == (
            ["npm", "run", "dev"], "apps/web/package.json:4", {"starts:0": "confirmed"}) and not gaps
    other = {**cited, "premap_id": "tests:0"}  # a fact of another kind is none of a start
    output, _ = module_commands.check(given, {"commands": [{**one, "unit": "web"} for one in (proposal, other)],
                                              "gaps": []}, project)
    assert [(one["source"], one["status"], one["premap"]) for one in output["commands"]] == [("project", "added", {})]
    # with a node, a pre-map id of another kind, or of no fact, leaves the node's own fact, else none
    answers = (_said(kind="tests", node="tests:0", premap_id="starts:0"),
               _said(node="apps/web/package.json:dev", premap_id="starts:7", surface="web"),
               _said(node="Makefile:start", premap_id="starts:7", surface="tui"),
               # a build is a start's alone
               _said(kind="tests", node="tests:0", runner="vitest", build=_part(node="Makefile:build")))
    output, gaps = module_commands.check(given, {"commands": [{**one, "unit": "web"} for one in answers], "gaps": []},
                                         project)
    assert [(one["argv"], one["status"], one["premap"]) for one in output["commands"]] == [
        (["vitest", "run"], "confirmed", {"tests:0": "confirmed"}),
        (["npm", "run", "dev"], "confirmed", {"starts:0": "confirmed"}), (["make", "start"], "added", {})]
    assert [gap["detail"] for gap in gaps] == ["web: only a start can have a build"]
