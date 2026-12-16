"""The experimental commands box consumes graph facts and keeps checked commands once."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import delegated_tasks, mcp_service  # noqa: E402
from daodan.core.delegated_tasks import commands, module_commands, module_graph  # noqa: E402
from daodan.core.snapshot_store import resolve_run_snapshot  # noqa: E402
from test_boxes import PACKAGE, Said, masked  # noqa: E402,F401
from test_codebase_map_dynamic_javascript import write  # noqa: E402


def answer(*said, read=(), gaps=()) -> dict:
    return {"commands": list(said), "gaps": list(gaps), "read": list(read)}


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
    monkeypatch.setattr(module_graph, "NODE_CHARS", 60)  # of the folders above: the unit's own nodes are outside it
    text, citable, shown = module_graph.text(
        "web", "{}", ["apps/web/package.json:2| \"name\": \"web\","],
        ["apps/web/package.json:5 script dev", "apps/web/main.ts:1 bin"], found, pool, variables, ["apps/web/main.ts"],
        60_000)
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
    text, _, _ = module_graph.text("web", "{}", [], [], {}, pool, variables, [], 60_000)
    assert text.endswith("VARS:\n== Makefile\n 1| RUN ?= $(BIN) run\n 2| BIN := npm")
    # a node of the unit's own file has every line, whole; one of a folder above keeps its cut
    long = "x" * (module_graph.LINE_CHARS + 40)
    runs = [[line, f"{long}{line}"] for line in range(2, 9)]
    nodes = [_command("apps/web/Makefile", 1, "all", ["make", "all"], runs), _command("Makefile", 1, "all", ["make", "all"], runs)]
    monkeypatch.setattr(module_graph, "NODE_CHARS", 400)
    pool = module_graph.subgraph(nodes, module_graph.links(nodes), graph["modules"][0], graph, {"w": "web", "r": "root"})
    text, _, shown = module_graph.text("web", "{}", [], [], {}, pool, {}, [], 60_000)
    assert text.splitlines()[3:] == [
        "== apps/web/Makefile | make <name> | root apps/web | static | in UNIT", " all @1",
        *(f"   {line}| {long}{line}" for line in range(2, 9)),
        "== Makefile | make <name> | root . | static", " all @1", f"   2| {long[:module_graph.LINE_CHARS]}", "   +6"]
    assert shown == ["apps/web/Makefile:all", "Makefile:all"]
    # the call's room bounds the unit's own nodes too: one past it is a name, as one of a folder above past its own
    own = sum(len(line) + 1 for line in text.splitlines()[4:12])
    rest = len("UNIT: web\n{}\n") + module_graph.VAR_CHARS
    text, citable, shown = module_graph.text("web", "{}", [], [], {}, pool, {}, [], rest + own - 1)
    assert text.splitlines()[3:5] == ["== apps/web/Makefile | make <name> | root apps/web | static | in UNIT",
                                      " also: all"]
    assert shown == ["Makefile:all"] and "apps/web/Makefile:all" in citable
    # the unit's own nodes are laid out first: a folder above has what they leave, NODE_CHARS at most
    assert module_graph.text("web", "{}", [], [], {}, pool, {}, [], rest + own)[2] == ["apps/web/Makefile:all"]


def test_a_node_of_a_file_no_module_holds_is_the_system_unit_s_own():
    """A node whose file no module holds belongs to the unit "" (`module_commands.SYSTEM_UNIT`), in a folder of none
    above a module (dropped from every unit before) or at the root; a module keeps reading the root's from above."""
    graph = {"modules": [{"id": "w", "name": "web", "paths": ["apps/web"], "excluded": [], "provenance": "build"},
                         {"id": "a", "name": "api", "paths": ["apps/api"], "excluded": [], "provenance": "build"}]}
    nodes = [_command("ops/justfile", 1, "deploy", ["just", "deploy"], [[2, "echo deploy"]]),
             _command("Makefile", 1, "up", ["make", "up"], [[2, "cd apps/web && npm run dev"]]),
             _command("apps/web/package.json", 4, "dev", ["npm", "run", "dev"], [[4, "vite"]])]
    linked, units = module_graph.links(nodes), {"w": "web", "a": "api", "": ""}
    system = module_graph.subgraph(nodes, linked, module_commands.SYSTEM_UNIT, graph, units)
    assert [node["id"] for node in system["nodes"]] == ["ops/justfile:deploy", "Makefile:up"]
    assert system["own"] == {"ops/justfile:deploy", "Makefile:up"} and not system["named"]
    web = module_graph.subgraph(nodes, linked, graph["modules"][0], graph, units)
    assert [node["id"] for node in web["nodes"]] == ["apps/web/package.json:dev", "Makefile:up"]
    assert web["own"] == {"apps/web/package.json:dev"} and web["named"] == {"Makefile:up"}
    api = module_graph.subgraph(nodes, linked, graph["modules"][1], graph, units)
    assert [node["id"] for node in api["nodes"]] == ["Makefile:up"] and not api["own"]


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
    (tmp_path / "README.md").write_text("# Shop\n\nRun it:\n\n    ./manage.py runserver\n", encoding="utf-8")
    (tmp_path / "GUIDE.md").write_text("".join(f"line {number}\n" for number in range(1, 301)), encoding="utf-8")
    (tmp_path / "apps/web/main.js").write_text("".join(f"// {number}\n" for number in range(1, 301)), encoding="utf-8")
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
                         "shown": [], "readable": {"GUIDE.md": True, "Makefile": True, "apps/web/main.js": False},
                         "left": [], "prefix": 0}
    return {"modules": {name: unit(name) for name in units}, "evidence_partial": None}, commands.project(tmp_path)


def test_a_node_gives_a_command_its_folder_words_and_place_and_one_call_asks_a_unit(tmp_path):
    given, project = _given(tmp_path, "web", "api")
    start = _said(node="Makefile:start", premap_id="starts:0", root="apps/web", argv=["npm", "start"], surface="web",
                  declared_in="apps/web/package.json:9", has="invented", rests_on=["nowhere:1"], why="so",
                  build=_part(node="Makefile:build", root="nowhere", has="invented"))
    engine = Said(json.dumps(answer(start, _said(node="justfile:run", args=["web"]),
                                    _said(kind="tests", node="tests:0"), _said(node="Makefile:deploy", surface="tui"))))
    record = delegated_tasks.run(module_commands.TASK, given, engine, project)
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


class Asking:
    """An engine that answers each call with what `say(prompt)` gives, and keeps the prompts."""
    NAME = "asking"

    def __init__(self, say):
        self.say, self.prompts = say, []

    def run(self, task, say=lambda kind, **data: None, cancelled=lambda: False):
        self.prompts.append(task["prompt"])
        return {"state": "done", "text": json.dumps(self.say(task["prompt"])), "session": None, "cause": None}


def test_a_unit_has_one_call_and_a_second_one_only_where_its_answer_asks_to_read(tmp_path):
    given, project = _given(tmp_path, "web", "api")
    first = _said(node="Makefile:start", surface="web")
    cited = _said(root=".", argv=["./manage.py", "runserver"], declared_in="README.md:5", has="./manage.py runserver",
                  surface="web")
    asks = [{"path": "GUIDE.md", "from": 2, "to": 3}, {"path": "apps/web/main.js", "from": 10, "to": None},
            {"path": "apps/web/package.json", "from": None, "to": None}, {"path": "../etc/passwd", "from": 1, "to": 2},
            {"path": "Makefile", "from": 9, "to": 12}, {"path": "apps/web/main.js", "from": 250, "to": 260},
            {"path": "GUIDE.md", "from": 3, "to": 4}, {"path": "GUIDE.md", "from": 2, "to": 4}]

    def say(prompt: str) -> dict:
        if "\nREAD:\n" in prompt:  # the second answer: it replaces the first, and what it asks is not followed
            return answer(cited, read=[{"path": "GUIDE.md", "from": None, "to": None}])
        return answer(first, read=asks if prompt.startswith("UNIT: web") else ())
    engine = Asking(say)
    record = delegated_tasks.run(module_commands.TASK, given, engine, project)
    web, api = (sorted(prompt for prompt in engine.prompts if prompt.startswith(f"UNIT: {unit}")) for unit in ("web", "api"))
    assert api == ["UNIT: api"]  # nothing asked to read: one call
    last = 10 + module_commands.SOURCE_LINES - 1
    # the same text, the lines asked (each once), the first answer: no third call
    assert web == ["UNIT: web", "UNIT: web\nREAD:\n=== GUIDE.md ===\n2| line 2\n3| line 3\n=== apps/web/main.js ===\n"
                   + "".join(f"{number}| // {number}\n" for number in range(10, last + 1))
                   + "=== GUIDE.md ===\n4| line 4\nSO FAR: starts Makefile:start"]
    # a README line cited with no node is a command; the unit that asked has the second answer alone
    kept = {tuple(one["argv"]): one for one in record["output"]["commands"]}
    assert kept[("./manage.py", "runserver")]["modules"] == {"web": ["web"]}
    assert kept[("./manage.py", "runserver")]["declared_in"] == "README.md:5"
    assert kept[("make", "start")]["modules"] == {"api": ["web"]}
    assert [(gap["kind"], gap["detail"]) for gap in record["gaps"]] == [
        ("box_read_dropped", f"web: apps/web/main.js: a source file is read {module_commands.SOURCE_LINES} lines a "
                             f"call, to line {last}"),
        ("box_read_dropped", "web: 'apps/web/package.json' is no file this module's text offers to read"),
        ("box_read_dropped", "web: '../etc/passwd' is no file this module's text offers to read"),
        ("box_read_dropped", "web: Makefile: no lines 9 to 12"),
        # the lines of a source file are of the call, not of a request; a line given is not given again
        ("box_read_dropped", f"web: apps/web/main.js: a source file is read {module_commands.SOURCE_LINES} lines a "
                             "call, not lines 250 to 260"),
        ("box_read_dropped", "web: GUIDE.md: no lines 2 to 4 but those given already")]
    # a command cited from a README has the words its lines write: other words on a true line are dropped
    invented = {**cited, "argv": ["./manage.py", "flush", "--noinput"], "unit": "web"}
    output, gaps = module_commands.check(given, {"commands": [invented], "gaps": []}, project)
    assert not output["commands"] and [gap["detail"] for gap in gaps] == [
        "web: 'README.md:5' does not write './manage.py flush --noinput'"]


def test_a_request_that_gives_nothing_asks_no_second_call_and_the_call_s_limit_cuts_with_a_gap(tmp_path, monkeypatch):
    given, project = _given(tmp_path, "web")
    calls = []

    def ask(system, schema, text):
        calls.append(text)
        return answer(_said(node="Makefile:start"), read=[{"path": "nowhere.md", "from": None, "to": None}])
    output = module_commands.asked(given, ask, project)
    assert calls == ["UNIT: web"] and output["unread"] == ["web: 'nowhere.md' is no file this module's text offers to read"]
    assert [one["node"] for one in output["commands"]] == ["Makefile:start"]  # the first answer stays
    monkeypatch.setattr(module_commands, "CALL_CHARS", len("UNIT: web") + commands.FOUND_CHARS + 40)
    more, notes = module_commands._requested(given["modules"]["web"], [{"path": "GUIDE.md", "from": None, "to": None},
                                                                       {"path": "Makefile", "from": None, "to": None}],
                                             project.text)
    assert more == "=== GUIDE.md ===\n1| line 1\n2| line 2\n"
    assert notes == [f"GUIDE.md: over the {module_commands.CALL_CHARS} characters of a call, cut",
                     f"Makefile: over the {module_commands.CALL_CHARS} characters of a call, left out"]
    # what a unit's text left out is a gap of the record, with why, each name in one however many there are
    names = [f"starts:{index}" for index in range(60)]
    given["modules"]["web"]["left"] = {"past the 60000 characters of a call": ["README.md"],
                                       "past the 20 facts of FOUND": names}
    _, gaps = module_commands.check(given, {"commands": [], "gaps": []}, project)
    assert {gap["kind"] for gap in gaps} == {"box_evidence_partial"} and len(gaps) > 2
    assert gaps[0]["detail"] == "web: not in its text, past the 60000 characters of a call: README.md"
    said = [name for gap in gaps[1:] for name in gap["detail"].split(": ", 2)[2].split(", ")]
    assert said == names and all(len(gap["detail"]) <= delegated_tasks.GAP_TEXT for gap in gaps)


def test_the_prose_around_a_unit_is_whole_the_root_s_first_and_the_rest_a_list(monkeypatch):
    files = {"README.md": "# Shop\nmake start\n", "apps/README.rst": "Apps\n", "apps/web/README": "web",
             "CONTRIBUTING.md": "x" * 30, "apps/web/package.json": "{}", "apps/web/notes.txt": "n", "LICENSE": "MIT"}
    assert sorted(filter(module_commands._prose, files)) == [
        "CONTRIBUTING.md", "LICENSE", "README.md", "apps/README.rst", "apps/web/README", "apps/web/notes.txt"]
    documents = {}
    for rel in sorted(filter(module_commands._prose, files)):
        documents.setdefault(rel.rpartition("/")[0] or ".", []).append(rel)
    environment = {".": [(".env", None), (".env.example", "PORT=3000\nKEY=\n")]}
    sizes = {rel: len(body) for rel, body in files.items()}
    around = module_commands._around([".", "apps", "apps/web"], documents, environment, sizes, files.get, 10_000)
    root = "=== README.md ===\n1| # Shop\n2| make start\n"
    assert around["text"] == (
        root + "=== apps/README.rst ===\n1| Apps\n=== apps/web/README ===\n1| web\n"
        f"ENV: .env {module_commands.UNREAD}\n=== .env.example ===\n1| PORT=3000\n2| KEY=\n"
        "PROSE:\n CONTRIBUTING.md 30\n LICENSE 3\n apps/web/notes.txt 1\n")
    assert around["prefix"] == len(root) and around["left"] == []
    assert around["whole"] == ["README.md", "apps/README.rst", "apps/web/README", ".env.example"]
    assert list(around["listed"]) == ["CONTRIBUTING.md", "LICENSE", "apps/web/notes.txt"]
    # what the call's limit does not hold is left out, told, and still a file the answer may ask
    tight = module_commands._around([".", "apps"], documents, {}, sizes, files.get, len(root) + 5)
    assert tight["text"].startswith(root + "PROSE:\n apps/README.rst 5\n") and tight["left"] == ["apps/README.rst"]
    assert tight["prefix"] == len(root) and "apps/README.rst" in tight["listed"]
    # the root's README is of every unit, whatever room its own text leaves: the call's limit alone leaves it out
    none = module_commands._around([".", "apps"], documents, {}, sizes, files.get, -500)
    assert none["text"].startswith(root + "PROSE:") and none["prefix"] == len(root) and none["left"] == ["apps/README.rst"]
    monkeypatch.setattr(module_commands, "CALL_CHARS", len(root) - 1)
    for room in (10_000, 5):
        assert module_commands._around([".", "apps"], documents, {}, sizes, files.get, room)["prefix"] == 0


def test_an_example_environment_file_is_read_whole_and_a_true_one_never(tmp_path):
    import os
    import subprocess
    write(tmp_path, {".env": "API_KEY=realsecret123\n", ".env.production": "KEY=prod\n", ".env.example": "API_KEY=\n",
                     "sub/.env.local.sample": "PORT=3000\n", "sub/template.env": "A=1\n", "sub/service.env": "B=2\n",
                     "sub/environment.py": "", "sub/env.txt": "C=3\n"})
    os.symlink(tmp_path / ".env", tmp_path / "sub/.env.example")  # an example by name that leads to a true file
    assert module_commands._environment(tmp_path) == ({}, "environment files not found: no Git work tree holds the "
                                                           "project: the files it tracks are not known")
    for words in (["init", "-q"], ["add", "-A"]):
        subprocess.run(["git", *words], cwd=tmp_path, check=True)
    assert module_commands._environment(tmp_path) == ({
        ".": [(".env", None), (".env.example", "API_KEY=\n"), (".env.production", None)],
        "sub": [("sub/.env.local.sample", "PORT=3000\n"), ("sub/service.env", None), ("sub/template.env", "A=1\n")]},
        None)


def test_an_environment_file_is_recognised_by_its_name_and_an_example_by_a_word_of_it():
    from daodan import secrets
    names = {".env": False, ".ENV.docker": False, ".env.example": True, ".env.local.sample": True,
             ".env.example.local": False,  # of an `.env.*` name the last part alone says it
             ".env-prod": False, ".env-example": True, ".env_local": False, ".env_example": True,
             ".flaskenv": False, ".flaskenv.example": True,
             "docker-compose.env": False, "template.env": True, "TEMPLATE.config.prod.env": True,
             "sample_base.env": False}  # a word is a part between dots
    assert {name: secrets.is_env_example(name) for name in names if secrets.is_env_file(name)} == names
    assert not any(map(secrets.is_env_file, ("env.txt", "environment.py", ".envrc", "env")))
    assert not secrets.is_env_example("example.txt")


def test_the_root_readme_is_the_same_head_of_every_unit_s_text_of_a_project(tmp_path):
    """On a snapshot, after the static steps: the root's README, each line after its number, opens every unit's text;
    a module's own README follows it, and a line of it can be cited."""
    from daodan.core import modules, pipeline, premap
    from model_answers import answered, npm_package
    readme = "# Shop\n\nStart it with `npm run dev`.\n"
    root = PACKAGE.replace('"name": "shop",', '"name": "shop",\n  "workspaces": ["apps/*"],')
    project = write(tmp_path / "shop", {
        "package.json": root, "src/main.js": "console.log(1)\n", "README.md": readme, "CONTRIBUTING.md": "Be kind.\n",
        "apps/web/package.json": PACKAGE.replace("shop", "web"), "apps/web/src/main.js": "console.log(2)\n",
        "apps/web/README.md": "# Web\n"})
    service = mcp_service.MapService(project)
    with answered(premap.npm, [npm_package(".", "shop"), npm_package("apps/web", "web")]):
        service.create_run(".", "r1", engine=False)
        manifest = resolve_run_snapshot(
            project / ".daodan/map/runs/r1",
            json.loads((project / ".daodan/map/runs/r1/state.json").read_text(encoding="utf-8")))
        pipeline.run(manifest, stop="find_entry_points", discovery_only=True, fast_scan=True)
    modules.ensure_graph(manifest)
    with module_commands.prepared(manifest) as (given, read):
        units = given["modules"]
        head = "=== README.md ===\n1| # Shop\n2| \n3| Start it with `npm run dev`.\n"
        assert len(units) == 2 and all(unit["text"].startswith(head) and unit["prefix"] == len(head)
                                       for unit in units.values())
        assert module_commands.repeated(given) == len(head)  # sent once, repeated with the other unit
        name, web = next(item for item in units.items() if item[1]["module"]["root"] == "apps/web")
        assert web["text"].startswith(head + "=== apps/web/README.md ===\n1| # Web\nPROSE:\n CONTRIBUTING.md 9\nUNIT: ")
        assert web["whole"] == ["README.md", "apps/web/README.md"] and web["readable"]["CONTRIBUTING.md"] is True
        cited = _said(root=".", argv=["npm", "run", "dev"], declared_in="README.md:3", has="npm run dev", surface="web")
        output, gaps = module_commands.check(given, {"commands": [{**cited, "unit": name}], "gaps": []}, read)
        assert [(one["declared_in"], one["status"]) for one in output["commands"]] == [("README.md:3", "added")]
        assert not [gap for gap in gaps if gap["kind"] == "box_commands_dropped"]


def test_found_skips_image_plans_without_argv_and_keeps_premap_indices():
    found = module_commands._found({
        "starts": [
            {"root": ".", "mode": "image", "runner": "docker", "argv": None, "declared_in": "compose.yaml#services.web"},
            {"root": "apps/web", "mode": "dev", "runner": "npm", "argv": ["npm", "run", "dev"],
             "declared_in": "apps/web/package.json#scripts.dev"},
            {"root": ".", "mode": "image", "runner": "docker", "argv": ["docker", "compose", "up", "web"],
             "declared_in": "compose.yaml#services.web"},
        ],
        "tests": [{"root": "apps/web", "runner": "vitest", "args": ["run"], "declared_in": "apps/web/package.json"}],
    })
    assert list(found) == ["starts:1", "starts:2", "tests:0"]
    assert found["starts:1"]["argv"] == ["npm", "run", "dev"]
    assert found["starts:2"]["argv"] == ["docker", "compose", "up", "web"]
    assert found["tests:0"]["argv"] == ["vitest", "run"]


def test_a_build_file_no_reader_turns_into_nodes_is_listed_and_read_only_where_an_answer_asks(tmp_path):
    """A manifest of the unit's files with no shown node: a module's manifest of the graph, or a build file by its
    name (`deps.edn`, `build.zig`); a source file, and a command file whose nodes are shown, are not. Asked, it is
    read whole; one the list does not name is dropped as any request outside the text."""
    files = {"deps.edn": 120, "libs/demo/deps.edn": 80, "Makefile": 30, "src/core.clj": 500, "tools/x/Cargo.toml": 10,
             "zig/build.zig": 70}
    assert module_commands._manifests(files, {"tools/x/Cargo.toml"}, {"Makefile"}) == {
        "deps.edn": 120, "libs/demo/deps.edn": 80, "tools/x/Cargo.toml": 10, "zig/build.zig": 70}
    assert module_commands._manifests(files, set(), set(files)) == {}
    write(tmp_path, {"libs/demo/deps.edn": '{:aliases\n {:demo {:main-opts ["-m" "demo"]}}}\n'})
    given, project = _given(tmp_path, "web")
    given["modules"]["web"]["readable"]["libs/demo/deps.edn"] = True
    more, notes = module_commands._requested(given["modules"]["web"], [
        {"path": "libs/demo/deps.edn", "from": None, "to": None}, {"path": "deps.edn", "from": None, "to": None}],
        project.text)
    assert more == '=== libs/demo/deps.edn ===\n1| {:aliases\n2|  {:demo {:main-opts ["-m" "demo"]}}}\n'
    assert notes == ["'deps.edn' is no file this module's text offers to read"]


def test_a_root_command_that_runs_a_node_naming_the_unit_is_marked_with_it():
    """The root's scripts of a workspace: one names the unit's package (`yarn workspace`), one names it as an option's
    value (`--scope=`), one runs the first by a pattern of names (`npm-run-all`), one runs that by name. All are the
    unit's commands (`*`, with their lines); a script that runs none of them is not."""
    graph = {"modules": [{"id": "w", "name": "@shop/web", "paths": ["apps/web"], "excluded": [], "provenance": "build"},
                         {"id": "r", "name": "shop", "paths": ["."], "excluded": [], "provenance": "build"}]}
    nodes = [
        _command("package.json", 2, "start", ["yarn", "run", "start"], [[2, "yarn start:browser"]]),
        _command("package.json", 3, "start:browser", ["yarn", "run", "start:browser"],
                 [[3, "npm-run-all --parallel 'start:browser-*'"]]),
        _command("package.json", 4, "start:browser-frontend", ["yarn", "run", "start:browser-frontend"],
                 [[4, "yarn workspace @shop/web start"]]),
        _command("package.json", 5, "build:web", ["yarn", "run", "build:web"], [[5, "yarn build --scope=@shop/web"]]),
        _command("package.json", 6, "lint", ["yarn", "run", "lint"], [[6, "eslint ."]]),
    ]
    linked = module_graph.links(nodes)
    assert linked["package.json:start"][1] == {"package.json:start:browser"}  # a name of its file
    assert linked["package.json:start:browser"][1] == {"package.json:start:browser-frontend"}  # a pattern of names
    pool = module_graph.subgraph(nodes, linked, graph["modules"][0], graph, {"w": "@shop/web", "r": "shop"})
    assert pool["named"] == {"package.json:start", "package.json:start:browser", "package.json:start:browser-frontend",
                             "package.json:build:web"}
    text, _, _ = module_graph.text("@shop/web", "{}", [], [], {}, pool, {}, [], 60_000)
    assert " start @2 needs start:browser *" in text.splitlines() and " lint @6" in text.splitlines()


def test_a_prepare_that_does_not_hold_is_dropped_alone_and_a_build_that_does_not_drops_its_start(tmp_path):
    given, project = _given(tmp_path, "web")
    wrong = _part(root=".", argv=["cp", ".env.example", ".env"], declared_in="README.md:5", has="cp .env.example .env")
    answers = (_said(node="Makefile:start", surface="web", prepare=wrong),
               _said(node="justfile:run", surface="tui", build=_part(node="Makefile:deploy")))
    output, gaps = module_commands.check(given, {"commands": [{**one, "unit": "web"} for one in answers], "gaps": []},
                                         project)
    [kept] = output["commands"]
    assert (kept["argv"], kept["prepare"]) == (["make", "start"], None)
    unprepared, unbuilt = gaps
    assert unprepared["kind"] == unbuilt["kind"] == "box_commands_dropped"
    assert unprepared["detail"].startswith("web: prepare: ")
    assert unprepared["detail"].endswith("; the starts command stays without it")
    assert unbuilt["detail"] == "web: build: 'Makefile:deploy' is no node of this module's text"
