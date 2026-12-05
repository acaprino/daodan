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
