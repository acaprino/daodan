"""The plan (`docs/architecture/services/pipeline-orchestration.md`, «The adapter graph of steps 2, 5 and 7 (`plan.plan`)»): the choice of adapters in one function, executed by the steps.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_plan.py
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from unittest import mock

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core import container  # noqa: E402
from daodan.core import dynamic  # noqa: E402
from daodan.core import engine_pass  # noqa: E402
from daodan.core import pipeline  # noqa: E402
from daodan.core import resolve_edges  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core.dynamic import go as dynamic_go, python as dynamic_python  # noqa: E402
from daodan.core.languages import _treesitter  # noqa: E402
from daodan.core.pipeline import events  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"
GRAPHS = sorted(path for base in ("code-graph", "css-graph") for path in (FIXTURES / base).iterdir() if path.is_dir())
GO = "package billing\n\nfunc Pay(amount int) int {\n\treturn amount\n}\n"
PY = "def pay(amount):\n    return amount\n"


def _planning():
    from daodan.core.pipeline import plan
    return plan


def _project(root: Path, files: dict[str, str]) -> Path:
    root.mkdir(parents=True)
    for rel, text in files.items():
        (root / rel).write_text(text, encoding="utf-8", newline="")
    return root


def _without(*ids: str):
    """`pipeline.plan.plan` as it is, minus the nodes `ids`: a plan that leaves an adapter out."""
    real = _planning().plan

    def plan(rows):
        planned = real(rows)
        return {**planned, "nodes": [node for node in planned["nodes"] if node["id"] not in ids]}
    return plan


def _parse_without(*ids: str):
    """`pipeline.plan.parse_nodes`, which the reading takes its nodes from, minus the nodes `ids`."""
    real = _planning().parse_nodes
    return lambda rows: [node for node in real(rows) if node["id"] not in ids]


# ---------------------------------------------------------------------------------------------------------------
# The function


def test_the_plan_names_each_adapter_on_what_it_runs_on_and_what_it_needs():
    planning = _planning()
    rows = [("a.py", {"language": "python"}), ("b.py", {"language": "python"}), ("c.go", {"language": "go"}),
            ("README", {"language": None}), ("q.sql", {"language": "sql"})]
    planned = planning.plan(rows)
    nodes = {node["id"]: node for node in planned["nodes"]}
    assert {"read_code:python", "read_code:go", "read_code:file-level", "read_code:sql", "link_calls:scip-python", "link_calls:scip-go",
            "run_and_observe:dynamic-record-python", "run_and_observe:dynamic-record-go"} == set(nodes)
    assert nodes["read_code:python"]["on"] == {"languages": ["python"], "files": 2} and not nodes["read_code:python"]["needs"]
    assert nodes["read_code:file-level"]["on"] == {"languages": [], "files": 1}
    resolve = nodes["link_calls:scip-go"]
    assert (resolve["step"], resolve["adapter"], resolve["container"], resolve["needs"]) == (
        "link_calls", "scip-go", True, ["read_code:go"])
    assert resolve["on"] == {"languages": ["go"], "files": 1, "unit_kinds": ["go-module"]} and resolve["version"]
    observe = nodes["run_and_observe:dynamic-record-go"]
    assert (observe["needs"], observe["on"]["languages"], observe["container"]) == (["link_calls:scip-go"], ["go"], True)
    assert "version" not in nodes["read_code:go"]  # only an adapter that declares one has it
    assert [planning.node_of(row) for _path, row in rows] == [
        "read_code:python", "read_code:python", "read_code:go", "read_code:file-level", "read_code:sql"]
    assert {(gap["kind"], gap["language"], gap["files"]) for gap in planned["gaps"]} == {("no-analyzer", "sql", 1)}


def test_a_language_with_an_analyzer_and_no_observer_is_a_gap_and_a_resolver_is_the_first_to_list_it():
    planning = _planning()
    planned = planning.plan([("a.rs", {"language": "rust"}), ("b.c", {"language": "c"}), ("b.h", {"language": "c"})])
    gaps = {(gap["kind"], gap["language"]): gap for gap in planned["gaps"]}
    assert ("no-observer", "rust") not in gaps and ("no-observer", "c") not in gaps  # both have an observer
    planned = planning.plan([("a.css", {"language": "css"}), ("a.rb", {"language": "ruby"})])
    assert [(gap["kind"], gap["language"]) for gap in planned["gaps"] if gap["kind"] == "no-observer"] == [
        ("no-observer", "stylesheet")]
    assert "link_calls:stylesheet" in {node["id"] for node in planned["nodes"]}  # a graph of other languages' files
    nodes = [node for node in planned["nodes"] if node["step"] == "link_calls"]
    languages = [language for node in nodes for language in node["on"]["languages"]]
    assert len(languages) == len(set(languages))  # a language has one resolver


def test_a_node_whose_need_failed_is_blocked_per_language_and_says_which_need():
    planning = _planning()
    planned = planning.plan([("a.c", {"language": "c"}), ("a.cpp", {"language": "cpp"})])
    clang = next(node for node in planned["nodes"] if node["id"] == "link_calls:scip-clang")
    assert planning.blocked(clang, {}) == {}
    assert planning.blocked(clang, {"read_code:c": "no c file was parsed"}) == {"c": ("read_code:c", "no c file was parsed")}
    watcher = next(node for node in planned["nodes"] if node["step"] == "run_and_observe" and "cpp" in node["on"]["languages"])
    failed = {"link_calls:scip-clang": {"cpp": "no graph of cpp"}}
    assert planning.blocked(watcher, failed) == {"cpp": ("link_calls:scip-clang", "no graph of cpp")}


def test_a_row_may_stand_for_a_group_of_files_and_the_parse_part_needs_no_adapter_registry():
    planning = _planning()
    single = [(f"f{n}", {"language": "python", "status": "ast"}) for n in range(3)] + [
        ("x", {"language": "go", "status": "excluded"}), ("y", {"language": None, "status": "lexical"})]
    grouped = [("", {"language": "python", "status": "ast", "files": 3}),
               ("", {"language": "go", "status": "excluded", "files": 1}),
               ("", {"language": None, "status": "lexical", "files": 1})]
    assert planning.plan(grouped) == planning.plan(single)
    ids = {node["id"] for node in planning.plan(single)["nodes"]}
    assert "read_code:go" not in ids and not {"link_calls:scip-go", "run_and_observe:dynamic-record-go"} & ids  # all excluded
    assert planning.parse_nodes(single) == [node for node in planning.plan(single)["nodes"] if node["step"] == "read_code"]


def test_the_stylesheet_graph_is_built_from_its_own_parsers_so_no_parse_node_blocks_it():
    planning = _planning()
    nodes = {node["id"]: node for node in planning.plan([("a.css", {"language": "css"}),
                                                         ("b.vue", {"language": "vue"})])["nodes"]}
    sheet = nodes["link_calls:stylesheet"]
    assert sheet["needs"] == [] and nodes["link_calls:scip-typescript"]["needs"] == ["read_code:vue"]
    assert planning.blocked(sheet, {"read_code:stylesheet": "x", "read_code:css": "x", "read_code:vue": "x"}) == {}
    assert planning.blocked(nodes["link_calls:scip-typescript"], {"read_code:vue": "x"}) == {"vue": ("read_code:vue", "x")}


# ---------------------------------------------------------------------------------------------------------------
# Proof 3: the plan covers everything, and nothing runs outside it


@pytest.mark.parametrize("fixture", GRAPHS, ids=lambda path: f"{path.parent.name}/{path.name}")
def test_every_file_of_the_inventory_is_in_a_parse_node(tmp_path, fixture):
    planning = _planning()
    root, manifest = tmp_path / "project", tmp_path / "out" / "manifest.sqlite"
    shutil.copytree(fixture, root)
    snapshot.read_project(root, manifest)
    with open_snapshot(manifest) as store:
        rows = list(store.iter_inventory())
        entries = {path: entry for path, entry in store.iter_files(semantic=False)}
    planned = planning.plan(rows)
    parse = {node["id"]: node for node in planned["nodes"] if node["step"] == "read_code"}
    assert rows and sum(node["on"]["files"] for node in parse.values()) == len(rows)
    assert {path for path, _row in rows} == set(entries)
    assert all(planning.node_of(row) in parse for _path, row in rows)
    assert all(planning.node_of(entry) in parse for entry in entries.values())  # the snapshot's own entries


def test_no_parser_runs_outside_the_plan(tmp_path):
    root = _project(tmp_path / "project", {"billing.go": GO, "pay.py": PY})
    parsed = []
    real = snapshot.get_adapter
    with mock.patch.object(_planning(), "parse_nodes", _parse_without("read_code:go")), \
            mock.patch.object(snapshot, "get_adapter", side_effect=lambda name: parsed.append(name) or real(name)):
        snapshot.read_project(root, tmp_path / "out" / "manifest.sqlite")
    assert "python" in parsed and "go" not in parsed  # the spy sees the adapter that is in the plan


def test_a_file_in_no_parse_node_keeps_its_row_and_says_why(tmp_path):
    root = _project(tmp_path / "project", {"billing.go": GO, "pay.py": PY})
    manifest = tmp_path / "out" / "manifest.sqlite"
    with mock.patch.object(_planning(), "parse_nodes", _parse_without("read_code:go")):
        written = snapshot.read_project(root, manifest)
    with open_snapshot(manifest) as store:
        assert [path for path, _row in store.iter_inventory()] == ["billing.go", "pay.py"]
        entry = store.get_file("billing.go")
        assert (store.file_count, written["file_count"]) == (2, 2)
    assert entry["status"] == "file-level" and entry["symbols"] == {}
    assert entry["parser_notes"] == ["no parse node in the plan"]
    assert entry["language"] == "go"  # the inventory's fact: not read, still a Go file


def test_no_resolver_runs_outside_the_plan(tmp_path):
    from daodan.core import premap
    root = _project(tmp_path / "project", {"billing.go": GO, "pay.py": PY})
    manifest, launched = tmp_path / "out" / "manifest.sqlite", []
    snapshot.read_project(root, manifest)
    premap.write(manifest)

    def launch(spec, wanted, path):
        launched.append(spec.name)
        return None, None, None, {"available": True, "engine": spec.name,
                                  "languages": {language: {"state": "fresh"} for language in wanted}}

    with mock.patch.object(_planning(), "plan", _without("link_calls:scip-go")), \
            mock.patch.object(engine_pass, "_launch", side_effect=launch), \
            mock.patch.object(engine_pass, "free_memory", return_value=64 * 2**30):
        report = engine_pass.run_pass(manifest, tmp_path / "out" / "report.json")
    assert launched == ["scip-python"] and "go" not in report["languages"]


@pytest.mark.parametrize("dropped, seen", [("run_and_observe:dynamic-record-go", "python"),
                                           ("run_and_observe:dynamic-record-python", "go")])
def test_no_observer_runs_outside_the_plan(tmp_path, dropped, seen):
    root = _project(tmp_path / "project", {"billing.go": GO, "pay.py": PY})
    manifest, asked = tmp_path / "out" / "manifest.sqlite", []
    snapshot.read_project(root, manifest)
    pipeline.run(manifest, stop="find_modules", fast_scan=True)
    graphs = {"manifest_digest": "d", "parser_fingerprint": "p", "resolver_version": 1,
              "languages": {language: {"state": "fresh", "engine": "x", "coverage": {}}
                            for language in ("go", "python")}}
    with mock.patch.object(_planning(), "plan", _without(dropped)), \
            mock.patch.object(resolve_edges, "read_edge_store", return_value=([], graphs, None)), \
            mock.patch.object(dynamic_go, "plan", side_effect=lambda *a: asked.append("go") or {"runs": [], "gaps": []}), \
            mock.patch.object(dynamic_python, "plan",
                              side_effect=lambda *a: asked.append("python") or {"runs": [], "gaps": []}):
        dynamic.run(manifest, events.Bus(), "preselected")
    assert asked == [seen]


# ---------------------------------------------------------------------------------------------------------------
# Proof 4: a failed need stops only what needs it


@pytest.fixture
def no_go_grammar():
    _treesitter.get_parser.cache_clear()
    with mock.patch.object(_treesitter, "place_grammars", lambda *args: "download failed: no network"), \
            mock.patch.object(_treesitter, "_GRAMMAR_MODULES", {}):
        _treesitter.get_parser.cache_clear()
        yield
    _treesitter.get_parser.cache_clear()


def _chain(tmp_path):
    """parse, resolve and observe of a Go and a Python file, end to end: the stage stub reports its languages
    fresh, and the store's graphs are the languages it reported, so a stopped resolver leaves its observer no graph."""
    root = _project(tmp_path / "project", {"billing.go": GO, "pay.py": PY})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    pipeline.run(manifest, stop="find_modules", fast_scan=True)
    launched, asked, seen, fresh = [], [], [], {}

    def launch(spec, wanted, path):
        launched.append(spec.name)
        fresh.update({language: {"state": "fresh", "engine": spec.name, "coverage": {}} for language in wanted})
        return None, None, None, {"available": True, "engine": spec.name,
                                  "languages": {language: {"state": "fresh"} for language in wanted}}

    def graphs(*args):
        return [], {"manifest_digest": "d", "parser_fingerprint": "p", "resolver_version": 1,
                    "languages": dict(fresh)}, None

    with mock.patch.object(engine_pass, "_launch", side_effect=launch), \
            mock.patch.object(engine_pass, "free_memory", return_value=64 * 2**30), \
            mock.patch.object(resolve_edges, "read_edge_store", side_effect=graphs), \
            mock.patch.object(dynamic_go, "plan", side_effect=lambda *a: asked.append("go") or {"runs": [], "gaps": []}), \
            mock.patch.object(dynamic_python, "plan",
                              side_effect=lambda *a: asked.append("python") or {"runs": [], "gaps": []}):
        results = pipeline.run(manifest, listeners=[seen.append], start="link_calls", stop="run_and_observe",
                               run_commands="preselected")
    return results, launched, asked, seen


def test_a_stylesheet_and_a_page_are_read_without_a_syntax_tree_and_a_missing_grammar_is_still_said(tmp_path, no_go_grammar):
    """Their own reader gives no syntax tree: that is how they are read, not a parser that is missing."""
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(_project(tmp_path / "project", {
        "a.css": ".a { color: red; }\n", "index.html": "<style>.b { color: red; }</style>\n", "billing.go": GO}), manifest)
    with open_snapshot(manifest) as store:
        assert set(engine_pass.unparsed(store.connection)) == {"go"}
    plan = _planning().current(manifest)
    states = {action["id"]: action["state"] for action in plan["actions"]}
    assert [states[f"read_code:{language}"] for language in ("css", "markup", "go")] == ["done", "done", "failed"]
    assert plan["steps"][1]["outcome"] == "partial"
    saved = _planning().current(manifest, history=True)
    assert saved["steps"][1]["outcome"] == "partial"
    assert {one["id"]: one["outcome"] for one in saved["steps"][1]["actions"]} == {
        "read_code:css": "total", "read_code:markup": "total", "read_code:go": "none"}
    assert "outcome" not in saved["steps"][-1]


def test_a_parser_that_is_missing_stops_the_resolver_and_the_observer_of_its_language_only(tmp_path, no_go_grammar):
    results, launched, asked, seen = _chain(tmp_path)
    assert launched == ["scip-python"]  # scip-go does not start, with its parser missing
    languages = results["link_calls"]["languages"]
    assert languages["go"]["state"] == "unavailable" and languages["go"]["need"] == "read_code:go"
    assert "none of the 1 go files was parsed" in languages["go"]["reason"] and languages["python"]["state"] == "fresh"
    unavailable = [event for event in seen if event["kind"] == "analyzer.unavailable"]
    assert [(event["analyzer"], event["data"]["need"]) for event in unavailable] == [("scip-go", "read_code:go")]
    assert asked == ["python"]  # the go observer does not plan its runs
    observed = results["run_and_observe"]["languages"]
    assert (observed["go"]["state"], observed["go"]["need"]) == ("no-static-graph", "link_calls:scip-go")
    assert observed["python"]["state"] == "not-run"
    saved = _planning().current(tmp_path / "out" / "manifest.sqlite", recorded=seen, history=True)
    link, observe = (next(one for one in saved["steps"] if one["id"] == name) for name in ("link_calls", "run_and_observe"))
    assert link["outcome"] == "partial"
    assert {one["id"]: one["outcome"] for one in link["actions"]} == {
        "link_calls:scip-go": "none", "link_calls:scip-python": "total"}
    assert observe["requested"] is True and observe["outcome"] == "none"
    blocked = next(one for one in observe["actions"] if one["id"] == "run_and_observe:dynamic-record-go")
    assert blocked["state"] == "not_possible" and blocked["outcome"] == "none"


def test_with_its_parser_the_same_chain_reaches_the_observer_of_each_language(tmp_path):
    results, launched, asked, _seen = _chain(tmp_path)
    assert sorted(launched) == ["scip-go", "scip-python"] and sorted(asked) == ["go", "python"]
    assert {language: outcome["state"] for language, outcome in results["run_and_observe"]["languages"].items()} == {
        "go": "not-run", "python": "not-run"}


def test_the_plan_of_the_stored_rows_is_the_plan_the_pass_runs(tmp_path):
    """One row source (`plan.stored`): the plan has the pass's gaps, the astro code no analyzer serves too."""
    root = _project(tmp_path / "project", {
        "a.sql": "select 1;\n", "pay.py": PY, "page.html": '<p class="x">x</p>\n',
        "Page.astro": '---\nimport { f } from "./f";\nf();\n---\n<p class="x">x</p>\n<style>\n.x { color: red }\n</style>\n'})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    with open_snapshot(manifest) as store:
        said = _planning().plan(_planning().stored(store))
        planned = engine_pass.snapshot_plan(store.connection)
        assert engine_pass.no_analyzer(store.connection) == {gap["language"]: gap["files"] for gap in planned["gaps"]
                                                            if gap["kind"] == "no-analyzer"} == {"astro": 1, "sql": 1}
    assert said == planned


# ---------------------------------------------------------------------------------------------------------------
# The one plan (`plan.current`): the steps, the policy, the actions and the gaps, from their owners


def test_an_analyzer_that_lacked_memory_gives_its_action_the_two_numbers():
    from daodan.core.pipeline import plan as planning
    lacked = {"free": 2**30, "needed": 3 * 2**30}
    event = {"kind": "analyzer.finished", "level": "error", "data": {"cause": "c", "remedy": "r", "memory": lacked}}
    assert planning._analyzer_state(event) == {"state": "failed", "cause": "c", "remedy": "r", "memory": lacked}


@pytest.fixture
def shared(tmp_path, monkeypatch):
    from daodan.core import egress
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    egress.PENDING.clear()
    yield tmp_path / "shared"
    egress.PENDING.clear()


def _states(planned: dict, of: str = "steps") -> dict:
    return {entry["id"]: entry["state"] for entry in planned[of]}


def test_the_plan_of_no_snapshot_has_the_nine_steps_to_do_the_policy_and_the_download_gap(tmp_path, shared):
    from daodan.core import container
    planning = _planning()
    planned = planning.current(tmp_path / "out" / "manifest.sqlite")
    assert [step["id"] for step in planned["steps"]] == list(pipeline.IDS)
    assert set(_states(planned).values()) == {"pending"}
    assert {step["id"]: (step["executes"], step["stops"]) for step in planned["steps"]} == {
        "list_files": ("no", True), "read_code": ("no", True), "recognize_stack": ("no", False),
        "find_modules": ("container", True), "find_entry_points": ("container", False), "link_calls": ("container", True),
        "run_and_observe": ("container", False), "assemble_graph": ("no", True), "check_dependencies": ("no", False)}
    assert [(action["id"], action["kind"], action["state"]) for action in planned["actions"]] == [
        ("recognize_stack", "recognize", "pending"), ("find_modules", "model", "pending"),
        ("find_entry_points", "entries", "pending"), ("assemble_graph", "assemble", "pending"),
        ("check_dependencies", "security", "pending")]
    assert planned["gaps"] == [planning.DOWNLOADS]
    network = planned["policy"]["network"]
    assert network == {"canonical": list(container.REGISTRIES), "approved": [], "blocked": [], "other": "ask",
                       "answered_in": "app"}
    assert planned["policy"]["container"]["engine"] == "off" and planned["policy"]["container"]["remedy"]
    memory = planned["policy"]["memory_gb"]  # no project yet: what this host gives now, a CI runner's at most
    assert memory["kept"] is None and 2.5 <= memory["default"] <= 16


def test_the_policy_says_the_memory_the_person_set_for_the_project_s_containers_and_what_the_host_gives(tmp_path, shared):
    from daodan.core import commands, container
    planning = _planning()
    commands.set_memory_gb(str(tmp_path), 8)
    with mock.patch.object(container, "free_memory", return_value=9 * 2**30):  # three processes fit: 7.5 GB
        assert planning._policy(str(tmp_path))["memory_gb"] == {"kept": 8, "default": 7.5}
        assert planning._policy(str(tmp_path / "other"))["memory_gb"] == {"kept": None, "default": 7.5}
    with mock.patch.object(container, "free_memory", return_value=64 * 2**30):
        assert planning._policy(str(tmp_path))["memory_gb"]["default"] == 16


def test_the_policy_names_daodan_s_engine_on_windows_and_no_engine_with_the_cause_elsewhere(monkeypatch):
    """The plan's engine is what `container.unavailable` says, never the user's: Daodan's Kiri on Windows and on
    Linux as root, and elsewhere none with the cause and remedy; the plan looks for no engine to say it."""
    monkeypatch.delenv("DAODAN_CONTAINER", raising=False)
    policy = {}
    cases = (
        ("windows", "nt", "win32", 0),
        ("linux-root", "posix", "linux", 0),
        ("linux-user", "posix", "linux", 1000),
        ("macos", "posix", "darwin", 0),
    )
    with mock.patch.object(container, "find_engine", side_effect=AssertionError("an engine was looked for")), \
            mock.patch.object(container, "free_memory", return_value=None):  # the host's, not the played system's
        _planning()._policy(None)  # imports plan, egress and project_file first: no Path is made under the patch
        for label, system, platform_name, euid in cases:
            with mock.patch.object(container.os, "name", system), \
                    mock.patch.object(container.sys, "platform", platform_name), \
                    mock.patch.object(container.os, "geteuid", return_value=euid, create=True):
                policy[label] = _planning()._policy(None)["container"]
    cause, remedy = container.NO_KIRI_HERE
    user_cause, user_remedy = container.NO_KIRI_LINUX_USER
    assert policy == {
        "windows": {"engine": "daodan"},
        "linux-root": {"engine": "daodan"},
        "linux-user": {"engine": "off", "cause": user_cause, "remedy": user_remedy},
        "macos": {"engine": "off", "cause": cause, "remedy": remedy},
    }


def test_the_plan_says_the_steps_and_actions_of_the_last_analysis(tmp_path, shared):
    """The steps to `find_entry_points` are done, the store is read, the nodes wait for the steps after; an approved host
    is in the policy, and an analysis started again leaves the steps after it to do."""
    from daodan.core import egress
    planning = _planning()
    root = _project(tmp_path / "project", {"billing.go": GO, "pay.py": PY})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    pipeline.run(manifest, stop="find_entry_points", discovery_only=True, fast_scan=True)
    with mock.patch.object(egress, "project_file_of", return_value=tmp_path / "project.daodan"):  # the project's lists
        egress.respond("git.example.com", egress.project_of(manifest), "always")
        planned = planning.current(manifest)
    assert _states(planned) == {"list_files": "done", "read_code": "done", "recognize_stack": "done",
                                "find_modules": "done", "find_entry_points": "done", "link_calls": "pending",
                                "run_and_observe": "pending", "assemble_graph": "pending", "check_dependencies": "pending"}
    actions = {action["id"]: action for action in planned["actions"]}
    assert {action["kind"] for action in planned["actions"]} <= set(planning.ACTIONS)
    assert all(set(action) >= {"id", "step", "kind", "target", "project_code", "container", "state"}
               for action in planned["actions"])
    assert (actions["read_code:go"]["state"], actions["read_code:go"]["container"]) == ("done", False)
    assert "needs" not in actions["read_code:go"]
    assert actions["link_calls:scip-go"]["state"] == "pending" and actions["link_calls:scip-go"]["target"]["languages"] == ["go"]
    assert actions["link_calls:scip-go"]["needs"] == ["read_code:go"]
    assert actions["run_and_observe:dynamic-record-python"]["needs"] == ["link_calls:scip-python"]
    assert all(not action["project_code"] or action["container"] for action in planned["actions"])
    assert "find_modules" not in actions and "recognize_stack" not in actions  # their fresh records stand for the steps
    assert actions["recognize_stack:stack-analyser"]["state"] in ("done", "failed")
    assert planned["policy"]["network"]["approved"] == ["git.example.com"]
    with open_snapshot(manifest) as store:
        assert [gap for gap in planned["gaps"] if gap is not planning.DOWNLOADS] == planning.plan(planning.stored(store))["gaps"]
    bus = events.Bus(manifest.with_name(events.JOURNAL))
    bus.emit("step.started", "recognize_stack", step="recognize_stack")
    assert _states(planning.current(manifest))["find_modules"] == "pending"  # of the analysis before


def test_history_and_live_plan_count_the_same_readers(tmp_path, shared, monkeypatch):
    from daodan.core import premap
    manifest, _ = _offered(tmp_path)
    model = tmp_path / "model.json"
    model.write_text(json.dumps({"sources": [
        {"source": "npm", "rank": "model", "state": "ran"},
        {"source": "python-tests", "rank": "reader", "state": "failed", "reason": "reader failed"}]}))
    monkeypatch.setattr(premap, "state", lambda _: {"state": "fresh"})
    monkeypatch.setattr(premap, "load_record", lambda _: json.loads(model.read_bytes()))
    recorded = [events.Bus().emit("step.finished", "done", step="find_modules")]
    live = _planning().current(manifest, recorded=recorded)
    saved = _planning().current(manifest, recorded=recorded, history=True)
    assert live["steps"][3]["outcome"] == saved["steps"][3]["outcome"] == "partial"
    assert [a["outcome"] for a in saved["steps"][3]["actions"]] == ["total", "none"]


def test_a_step_carries_its_times_from_the_journal_a_running_one_only_its_start(tmp_path, shared):
    """A step done has `started_at` and `ended_at` from its events, one running only `started_at`, one to do neither;
    `list_files` and `read_code` have no events, so no times."""
    planning = _planning()
    root = _project(tmp_path / "project", {"billing.go": GO, "pay.py": PY})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    pipeline.run(manifest, stop="find_entry_points", discovery_only=True, fast_scan=True)
    recorded = events.read(manifest.with_name(events.JOURNAL))[0]
    steps = {step["id"]: step for step in planning.current(manifest)["steps"]}
    done = steps["find_modules"]
    assert done["state"] in ("done", "skipped") and done["started_at"] <= done["ended_at"]
    assert done["started_at"] == next(event["at"] for event in reversed(recorded) if event.get("step") == "find_modules"
                                      and event["kind"] in ("step.started", "step.skipped"))
    assert not {"started_at", "ended_at"} & (set(steps["list_files"]) | set(steps["link_calls"]))
    bus = events.Bus(manifest.with_name(events.JOURNAL))
    bus.emit("step.started", "recognize_stack", step="recognize_stack")
    steps = {step["id"]: step for step in planning.current(manifest)["steps"]}
    assert steps["recognize_stack"]["state"] == "running" and steps["recognize_stack"]["started_at"]
    assert "ended_at" not in steps["recognize_stack"]
    assert not {"started_at", "ended_at"} & set(steps["find_modules"])  # of the analysis before


def test_an_action_carries_the_times_of_its_analyzer_and_one_that_never_started_has_none():
    """An analyzer that started gives its action `started_at`, and `ended_at` once it ended; one already fresh never
    started and has neither; an event of the analysis before does not count; a request that waits keeps the start."""
    planning = _planning()

    def event(kind, analyzer, at, level="info", **data):
        return {"kind": kind, "step": "link_calls", "analyzer": analyzer, "at": at, "level": level, "data": data}

    journal = [event("analyzer.started", "scip-java", "T-9"),  # of the analysis before
               {"kind": "step.started", "step": "link_calls", "at": "T0"},
               event("analyzer.started", "scip-go", "T1"),
               event("analyzer.finished", "scip-python", "T2", fresh=True),
               event("analyzer.started", "scip-rust", "T3"),
               event("analyzer.finished", "scip-go", "T4"),
               event("analyzer.started", "scip-typescript", "T5"),
               event("analyzer.finished", "scip-typescript", "T6", level="error", cause="c", remedy="r")]

    def seen(analyzer, recorded=journal):
        return planning._events("link_calls", analyzer, {"link_calls": 1}, recorded)

    assert seen("scip-go") == {"state": "done", "started_at": "T1", "ended_at": "T4"}
    assert seen("scip-rust") == {"state": "running", "started_at": "T3"}
    assert seen("scip-typescript") == {"state": "failed", "cause": "c", "remedy": "r", "started_at": "T5", "ended_at": "T6"}
    assert seen("scip-python") == {"state": "skipped"}
    assert seen("scip-java") == {"state": "pending"}
    again = [*journal, event("analyzer.started", "scip-go", "T7")]  # started again in the same step: the last run's
    assert seen("scip-go", again) == {"state": "running", "started_at": "T7"}
    waits = {"state": "awaiting_approval", "hosts": ["proxy.golang.org"]}
    assert planning._waiting(waits, seen("scip-rust")) == {**waits, "started_at": "T3"}
    assert planning._waiting(None, seen("scip-go")) == seen("scip-go")


def test_the_plan_gives_a_resolver_s_action_its_times_from_the_journal(tmp_path, shared, no_go_grammar):
    planning = _planning()
    _chain(tmp_path)
    manifest = tmp_path / "out" / "manifest.sqlite"
    bus = events.Bus(manifest.with_name(events.JOURNAL))
    bus.emit("step.started", "link_calls", step="link_calls")
    began = bus.emit("analyzer.started", "scip-python for python", step="link_calls", analyzer="scip-python")
    action = {one["id"]: one for one in planning.current(manifest)["actions"]}["link_calls:scip-python"]
    assert (action["state"], action["started_at"]) == ("running", began["at"]) and "ended_at" not in action
    ended = bus.emit("analyzer.finished", "scip-python: python", step="link_calls", analyzer="scip-python")
    action = {one["id"]: one for one in planning.current(manifest)["actions"]}["link_calls:scip-python"]
    assert (action["state"], action["started_at"], action["ended_at"]) == ("done", began["at"], ended["at"])


def test_an_action_is_not_possible_with_the_cause_and_remedy_of_its_need_and_a_fresh_one_is_skipped(tmp_path, shared,
                                                                                                    no_go_grammar):
    planning = _planning()
    _results, _launched, _asked, _seen = _chain(tmp_path)
    planned = planning.current(tmp_path / "out" / "manifest.sqlite")
    actions = {action["id"]: action for action in planned["actions"]}
    assert actions["read_code:go"]["state"] == "failed" and "none of the 1 go files" in actions["read_code:go"]["cause"]
    go = actions["link_calls:scip-go"]
    assert go["state"] == "not_possible" and "none of the 1 go files" in go["cause"] and go["remedy"]
    assert actions["link_calls:scip-python"]["state"] == "done"
    # steps 3-4 ran first in the chain (the pre-map is step 4's); the step after the stop never ran
    assert _states(planned)["link_calls"] == "done" and _states(planned)["recognize_stack"] == "done"
    assert _states(planned)["assemble_graph"] == "pending"
    bus = events.Bus((tmp_path / "out" / "manifest.sqlite").with_name(events.JOURNAL))
    bus.emit("step.started", "link_calls", step="link_calls")
    bus.emit("analyzer.finished", "scip-python: already fresh", step="link_calls", analyzer="scip-python", fresh=True)
    planned = planning.current(tmp_path / "out" / "manifest.sqlite")
    assert _states(planned, "actions")["link_calls:scip-python"] == "skipped"
    assert _states(planned)["link_calls"] == "running"
    assert _states(planned, "actions")["link_calls:scip-go"] == "not_possible"  # its parser is still missing


def test_a_request_of_gradle_waits_for_its_model_action_alone_and_a_no_makes_it_not_possible(tmp_path, shared):
    """The sources of the pre-map are actions of `find_modules`, with the tools and the network their commands name: a
    request `egress.pending` holds for gradle (the tool `egress.asking` named, as `container_runner` asks) puts its action
    alone in `awaiting_approval`, with the hosts only; the user's "no" makes it `not_possible` with `host_denied`."""
    from daodan.core import container
    from daodan.core import egress
    from daodan.core import premap
    from daodan.core.premap import go as premap_go, gradle as premap_gradle
    planning = _planning()
    root = _project(tmp_path / "project", {"settings.gradle": "rootProject.name = 'shop'\n", "build.gradle": "\n",
                                           "go.mod": "module example.com/billing\n\ngo 1.22\n", "billing.go": GO})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    project = egress.project_of(manifest)

    def runner(commands):  # as `container_runner` asks: gradle's host nobody decided stops it, the others find no engine
        with egress.asking(commands[0]["tool"]):
            if commands[0]["tool"] == "gradle":
                _waiting, said = egress.preflight(project, ("repo.example.com",))
                raise container.Gap(said[0]["detail"], "answer in the app, then analyze again", said)
        raise container.Gap(*container.NO_KIRI_HERE)

    looked = lambda rows, *args, **kwargs: [{**row, "address": None, "network": False} for row in rows]  # noqa: E731
    with mock.patch.object(egress, "resolve", side_effect=looked):
        premap.write(manifest, runner=runner)  # every source: the record is fresh for the plan
    gradle, go = premap.label(premap_gradle), premap.label(premap_go)
    actions = {action["id"]: action for action in planning.current(manifest)["actions"]}
    waiting = actions[f"find_modules:{gradle}"]
    assert (waiting["state"], waiting["hosts"], waiting["tools"], waiting["phases"]) == (
        "awaiting_approval", ["repo.example.com"], ["gradle"], ["prepare"])
    assert set(waiting) == {"id", "step", "kind", "target", "project_code", "container", "state", "hosts", "tools", "phases"}
    assert waiting["kind"] == "model" and waiting["project_code"] and waiting["container"]
    assert [action["id"] for action in actions.values() if action["state"] == "awaiting_approval"] == [f"find_modules:{gradle}"]
    assert (actions[f"find_modules:{go}"]["state"], actions[f"find_modules:{go}"]["gap"]) == ("not_possible", "model_not_run")
    assert "find_modules" not in actions  # the record's sources stand for the step
    egress.reply(project, ["repo.example.com"], "no")
    refused = {action["id"]: action for action in planning.current(manifest)["actions"]}[f"find_modules:{gradle}"]
    assert (refused["state"], refused["gap"], refused["hosts"]) == ("not_possible", "host_denied", ["repo.example.com"])
    assert refused["cause"] and refused["remedy"]


def test_a_running_step_whose_connection_waits_for_the_person_is_awaiting_approval(tmp_path, shared):
    """`T1.F.3`: in the app a run stops at a held connection (`container.Asked`). While its step runs and has no record
    yet, the step's own action is `awaiting_approval` with the hosts its held requests name (`egress.collect`'s `waits`);
    a request of before, not held, does not stop it, and the answer takes it out."""
    from daodan.core import egress
    planning = _planning()
    root = _project(tmp_path / "project", {"settings.gradle": "rootProject.name = 'shop'\n"})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    project = egress.project_of(manifest)
    events.Bus(manifest.with_name(events.JOURNAL)).emit("step.started", "find_modules", step="find_modules")
    looked = lambda rows, *args, **kwargs: [{**row, "address": None, "network": False} for row in rows]  # noqa: E731
    with mock.patch.object(egress, "resolve", side_effect=looked), egress.asking("gradle"):
        egress.collect(project, [{"host": "old.example.com", "port": "443"}])  # asked before, not held
        action = {a["id"]: a for a in planning.current(manifest)["actions"]}["find_modules"]
        assert action["state"] == "running" and "hosts" not in action
        egress.collect(project, [{"host": "repo.example.com", "port": "443"}], waits=True)
    action = {a["id"]: a for a in planning.current(manifest)["actions"]}["find_modules"]
    assert (action["state"], action["hosts"]) == ("awaiting_approval", ["repo.example.com"])
    egress.reply(project, ["repo.example.com"], "once")
    assert {a["id"]: a for a in planning.current(manifest)["actions"]}["find_modules"]["state"] == "running"


def test_a_request_of_the_exploration_waits_for_its_explore_action_alone(tmp_path, shared):
    """The exploration's run asks under its own name (`dynamic.APP`, as an observer's under its own, `egress.asking`): a
    host the proxy refused it and nobody answered puts the `explore` action of the app in `awaiting_approval`, with the
    hosts, and no other action; the answer takes it out."""
    from daodan.core import egress
    from daodan.core import premap
    from daodan.core.dynamic import app
    planning = _planning()
    root = _project(tmp_path / "project", {"package.json": '{"scripts": {"start": "node server.js"}}\n',
                                           "server.js": "require('http').createServer().listen(3000);\n"})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    premap.write(manifest)  # no runner: the readers' facts, the `starts` among them; no command runs
    project = egress.project_of(manifest)

    def observe(folder, planned, out_dir, engine=None, *, report=None):  # the run's end, as `container.run_in_container` collects it
        asked, _ = egress.collect(egress.name(folder), [{"host": "storage.googleapis.com", "port": "443"}])
        return {"state": "ran", "apps": [{"state": "ready"}], "gaps": egress.approval_gap(asked, "ran")}
    looked = lambda rows, *args, **kwargs: [{**row, "address": None, "network": False} for row in rows]  # noqa: E731
    with mock.patch.object(app, "observe", observe), mock.patch.object(egress, "resolve", side_effect=looked), \
            mock.patch.object(resolve_edges, "read_edge_store", return_value=([], {"languages": {}}, None)):
        dynamic.run(manifest, events.Bus(), "preselected")  # no static graph: no observer runs, the app is explored
    assert [group["tool"] for group in egress.groups([project])] == [dynamic.APP]
    actions = {action["id"]: action for action in planning.current(manifest)["actions"]}
    waiting = actions[f"run_and_observe:{dynamic.APP}:."]
    assert (waiting["state"], waiting["hosts"], waiting["target"]["root"]) == (
        "awaiting_approval", ["storage.googleapis.com"], ".")
    assert [key for key, action in actions.items() if action["state"] == "awaiting_approval"] == [waiting["id"]]
    egress.reply(project, ["storage.googleapis.com"], "once")
    answered = {action["id"]: action for action in planning.current(manifest)["actions"]}[waiting["id"]]
    assert answered["state"] != "awaiting_approval" and "hosts" not in answered


def test_the_command_line_prints_the_plan_the_app_and_mcp_show(tmp_path, shared, capsys):
    """`daodan snapshot plan MANIFEST` prints `plan.current` as JSON: one plan for app, MCP and command line."""
    import json
    planning = _planning()
    root = _project(tmp_path / "project", {"billing.go": GO, "pay.py": PY})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    pipeline.run(manifest, stop="find_entry_points", discovery_only=True, fast_scan=True)
    capsys.readouterr()
    assert snapshot.main(["plan", str(manifest)]) == 0
    assert json.loads(capsys.readouterr().out) == planning.current(manifest)


def test_the_plan_of_the_viewer_s_tests_has_the_server_s_ids_states_kinds_and_keys(tmp_path, shared):
    """`viewer/test/plan.json`, the plan the app's tests read, stays in the server's form: the nine ids in order, the
    states, kinds and keys of `plan.STATES`, `ACTION_STATES`, `ACTIONS` and `_action`, and the policy's keys."""
    import json
    planning = _planning()
    fixture = json.loads((Path(__file__).resolve().parents[1] / "viewer/test/plan.json").read_text(encoding="utf-8"))
    real = planning.current(tmp_path / "out" / "manifest.sqlite")
    assert set(fixture) == set(real)
    assert [step["id"] for step in fixture["steps"]] == list(pipeline.IDS)
    assert {step["state"] for step in fixture["steps"]} <= set(planning.STATES)
    assert all({"id", "state", "executes", "stops"} <= set(step) <= {"id", "state", "executes", "stops", "cause", "remedy",
                                                                     "started_at", "ended_at"} for step in fixture["steps"])
    base = set(planning._action("x", "x", "read", {}, False, False, {"state": "pending"}))
    assert all(base <= set(action) <= base | {"tools", "phases", "hosts", "gap", "cause", "remedy", "by", "grade",
                                              "alternatives", "none_chosen", "variables", "memory", "needs",
                                              *planning.TIMES}
               for action in fixture["actions"])
    fixture_ids = {action["id"] for action in fixture["actions"]}
    assert all(isinstance(action["needs"], list) and action["needs"] and set(action["needs"]) <= fixture_ids
               for action in fixture["actions"] if "needs" in action)
    assert {action["state"] for action in fixture["actions"]} <= set(planning.ACTION_STATES)
    assert {action["kind"] for action in fixture["actions"]} <= set(planning.ACTIONS)
    assert all(action["step"] == planning.KINDS[action["kind"]][0] for action in fixture["actions"])
    assert set(fixture["policy"]["network"]) == set(real["policy"]["network"])
    assert {"kind", "detail"} <= set(fixture["gaps"][-1]) and fixture["gaps"][-1] == planning.DOWNLOADS


def test_an_app_the_person_or_the_assistant_starts_is_an_explore_action_with_who_said_it_and_its_grade(tmp_path, shared,
                                                                                                    monkeypatch):
    """The apps of the fresh pre-map and those a command of the user or the assistant starts (`commands`) are the
    `explore` actions of `run_and_observe`, their target the root with the words, the surface and the place of the start
    that runs there; one whose start is a stated command carries its `by` and `grade`. The assistant's proposal does not
    run (`app.chosen`): its folder shows the project's start, with no `by`."""
    import json
    from daodan.core import commands
    from daodan.core import entry_points
    from daodan.core import premap
    from daodan.core import stack_recognition
    planning = _planning()
    record = tmp_path / "premap.json"
    record.write_text(json.dumps({"sources": [], "starts": [
        {"root": root, "mode": "start", "runner": "npm", "argv": ["npm", "run", "start"], "surface": "web",
         "declared_in": f"{root}/package.json#scripts.start", "port": None, "needs_build": False}
        for root in ("api", "web")]}), encoding="utf-8")
    monkeypatch.setattr(premap, "state", lambda manifest: {"state": "fresh"})
    monkeypatch.setattr(premap, "load_record", lambda manifest: json.loads(record.read_bytes()))
    monkeypatch.setattr(entry_points, "state", lambda manifest: {"state": "stale"})
    monkeypatch.setattr(stack_recognition, "fresh", lambda manifest: None)
    project = tmp_path / "project"
    (project / "api").mkdir(parents=True)
    (project / "web").mkdir()
    key = str(project.resolve())
    commands.set(key, {"kind": "starts", "root": "api", "argv": ["npm", "run", "serve"]}, "assistant")
    commands.set(key, {"kind": "starts", "root": "web", "argv": ["npm", "run", "dev"]}, "user")
    found = planning._found(tmp_path / "manifest.sqlite", {}, {}, [], lambda tools, hosts=(): None, key)
    assert [(action["id"], action["state"], action.get("by"), action.get("grade")) for action in found["explore"]] == [
        ("run_and_observe:app:api", "pending", None, None),
        ("run_and_observe:app:web", "pending", "user", "confermato")]
    assert [action["target"] for action in found["explore"]] == [
        {"root": "api", "argv": ["npm", "run", "start"], "surface": "web",
         "declared_in": "api/package.json#scripts.start"},
        {"root": "web", "argv": ["npm", "run", "dev"], "surface": "web", "declared_in": commands.FILE}]
    alone = planning._found(tmp_path / "manifest.sqlite", {}, {}, [], lambda tools, hosts=(): None, None)
    assert [(action["target"], "by" in action) for action in alone["explore"]] == [
        ({"root": root, "argv": ["npm", "run", "start"], "surface": "web",
          "declared_in": f"{root}/package.json#scripts.start"}, False) for root in ("api", "web")]


def test_a_folder_on_a_surface_not_run_yet_is_an_explore_action_not_possible_with_its_gap(tmp_path, shared,
                                                                                         monkeypatch):
    """A module whose technology has a surface the exploration does not run yet (its registry entry's), with no start of
    its folder, and a start the user states on such a surface: their `explore` actions are `not_possible` with
    `ui_execution_deferred:<surface>`, whatever the app's events say; the other app keeps its state."""
    import json
    from daodan.core import commands
    from daodan.core import entry_points
    from daodan.core import premap
    from daodan.core import service_registry
    from daodan.core import stack_recognition
    from daodan.core import technologies
    from daodan.core.dynamic import app
    planning = _planning()
    ident, surface = next((entry["id"], entry["surface"]) for entry in service_registry.load()["entries"]
                          if isinstance(entry.get("surface"), str) and entry["surface"] not in app.ACTIVE)
    manifest = tmp_path / "manifest.sqlite"
    record = tmp_path / "premap.json"
    record.write_text(json.dumps({"sources": [], "starts": [
        {"root": "web", "mode": "start", "runner": "npm", "argv": ["npm", "run", "start"], "surface": "web",
         "declared_in": "web/package.json#scripts.start", "port": None, "needs_build": False}]}), encoding="utf-8")
    technologies.path(manifest).write_text(json.dumps({"schema": technologies.SCHEMA, "technologies": [], "units": [
        {"id": "mobile", "name": "mobile", "paths": ["mobile"], "technologies": [ident],
         "technology_evidence": {ident: {"path": "mobile/manifest.file"}}}]}), encoding="utf-8")
    monkeypatch.setattr(premap, "state", lambda manifest: {"state": "fresh"})
    monkeypatch.setattr(premap, "load_record", lambda manifest: json.loads(record.read_bytes()))
    monkeypatch.setattr(entry_points, "state", lambda manifest: {"state": "stale"})
    monkeypatch.setattr(stack_recognition, "fresh", lambda manifest: None)
    project = tmp_path / "project"
    (project / "api").mkdir(parents=True)
    key = str(project.resolve())
    commands.set(key, {"kind": "starts", "root": "api", "argv": ["npm", "run", "phone"], "surface": surface}, "user")
    journal = [{"kind": "step.started", "step": "run_and_observe"},
               {"kind": "analyzer.started", "step": "run_and_observe", "analyzer": "app", "at": "T1"},
               {"kind": "analyzer.finished", "step": "run_and_observe", "analyzer": "app", "at": "T2"}]
    found = planning._found(manifest, {}, {"run_and_observe": 0}, journal, lambda tools, hosts=(): None, key)
    actions = {action["target"]["root"]: action for action in found["explore"]}
    assert {root: (action["state"], action.get("gap")) for root, action in actions.items()} == {
        "api": ("not_possible", f"ui_execution_deferred:{surface}"),
        "mobile": ("not_possible", f"ui_execution_deferred:{surface}"), "web": ("done", None)}
    # the app that ran carries the exploration's times; a folder that was not run has none
    assert {root: (action.get("started_at"), action.get("ended_at")) for root, action in actions.items()} == {
        "api": (None, None), "mobile": (None, None), "web": ("T1", "T2")}
    assert ident in actions["mobile"]["cause"] and "mobile/manifest.file" in actions["mobile"]["cause"]
    assert actions["mobile"]["remedy"] and (actions["api"]["by"], actions["api"]["grade"]) == ("user", "confermato")
    assert actions["mobile"]["target"] == {"root": "mobile"}  # no start declared there: nothing more to say
    assert (actions["api"]["target"]["surface"], actions["web"]["target"]["surface"]) == (surface, "web")


def test_a_start_that_states_no_surface_shows_its_module_s_and_waits_only_where_none_is_run(tmp_path, monkeypatch):
    """A pre-map start states no surface (`premap/npm_start.py`): its target shows the one its module decides
    (`app.surface`); a module of surfaces not run yet makes its action `not_possible` with the module's gap, one with an
    active surface too keeps the app's state."""
    import json
    from daodan.core import entry_points
    from daodan.core import premap
    from daodan.core import service_registry
    from daodan.core import stack_recognition
    from daodan.core import technologies
    from daodan.core.dynamic import app
    planning = _planning()
    entries = service_registry.load()["entries"]
    deferred, surface = next((e["id"], e["surface"]) for e in entries
                             if isinstance(e.get("surface"), str) and e["surface"] not in app.ACTIVE)
    active, on = next((e["id"], e["surface"]) for e in entries
                      if e.get("surface") in app.ACTIVE and e["surface"] not in app.STATED)  # one no start must state
    manifest = tmp_path / "manifest.sqlite"
    record = tmp_path / "premap.json"
    record.write_text(json.dumps({"sources": [], "starts": [
        {"root": root, "mode": "dev", "runner": "npm", "argv": ["npm", "run", "dev"],
         "declared_in": f"{root}/package.json#scripts.dev", "port": None, "needs_build": False}
        for root in ("app", "mobile")]}), encoding="utf-8")
    technologies.path(manifest).write_text(json.dumps({"schema": technologies.SCHEMA, "technologies": [], "units": [
        {"id": root, "name": root, "paths": [root], "technologies": idents,
         "technology_evidence": {ident: {"path": f"{root}/package.json"} for ident in idents}}
        for root, idents in (("app", [deferred, active]), ("mobile", [deferred]))]}), encoding="utf-8")
    monkeypatch.setattr(premap, "state", lambda manifest: {"state": "fresh"})
    monkeypatch.setattr(premap, "load_record", lambda manifest: json.loads(record.read_bytes()))
    monkeypatch.setattr(entry_points, "state", lambda manifest: {"state": "stale"})
    monkeypatch.setattr(stack_recognition, "fresh", lambda manifest: None)
    found = planning._found(manifest, {}, {}, [], lambda tools, hosts=(): None, None)
    actions = {action["target"]["root"]: action for action in found["explore"]}
    assert {root: (action["state"], action.get("gap"), action["target"]["surface"])
            for root, action in actions.items()} == {
        "app": ("pending", None, on), "mobile": ("not_possible", f"ui_execution_deferred:{surface}", surface)}
    assert deferred in actions["mobile"]["cause"] and "mobile/package.json" in actions["mobile"]["cause"]
    assert [(one["root"], one["surface"]) for action in actions.values() for one in action["alternatives"]] == [
        ("app", on), ("mobile", surface)]  # the App shows the surface each start runs on


# The alternatives of the `observe` and `explore` actions (`plan._alternatives`), which the App lists for the person


def _offered(tmp_path) -> tuple[Path, str]:
    """A read snapshot whose last `run_and_observe` offered the Python observer three runs (`dynamic.OFFERED`): the
    CI's and the convention's in `api`, a module of the map, and the assistant's proposal in `tools`, which no module
    holds; with the snapshot's project."""
    import json
    from daodan.core import commands
    from daodan.core import egress
    from daodan.core import technologies
    root = _project(tmp_path / "project", {"pay.py": PY})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    ci = {"kind": "tests", "root": "api", "runner": "pytest", "source": "ci", "declared_in": ".github/workflows/ci.yml",
          "argv": ["pytest", "-q"]}
    convention = {**ci, "source": "convention", "declared_in": None, "argv": None}
    proposed = {"kind": "tests", "root": "tools", "runner": "pytest", "source": "assistant",
                "declared_in": commands.FILE, "argv": ["pytest"], "by": "assistant", "grade": "proposto"}
    (manifest.parent / dynamic.RUNS).mkdir(parents=True, exist_ok=True)
    (manifest.parent / dynamic.RUNS / dynamic.OFFERED).write_text(
        json.dumps({dynamic_python.NAME: [ci, convention, proposed]}), encoding="utf-8")
    technologies.path(manifest).write_text(json.dumps({"schema": technologies.SCHEMA, "technologies": [], "units": [
        {"id": "unit-api", "name": "api", "paths": ["api"]}]}), encoding="utf-8")
    return manifest, egress.project_of(manifest)


def _observed(planned: dict) -> list[dict]:
    return {action["id"]: action for action in planned["actions"]}[f"run_and_observe:{dynamic_python.NAME}"][
        "alternatives"]


def test_an_observe_action_lists_the_runs_the_step_offered_with_source_preselection_and_module(tmp_path, shared):
    """The plan plans no observer (it is asked every 1.5 s): an `observe` action carries the alternatives the last run
    of the step wrote, each with its source, the map's module of its exact folder (None where none holds it) and whether
    it arrives chosen, the CI's before the convention and never the assistant's proposal; none is `chosen` before the
    person presses the button."""
    planning = _planning()
    manifest, _ = _offered(tmp_path)
    planned = planning.current(manifest)
    api = {"id": "unit-api", "name": "api"}
    assert [(one["root"], one["source"], one["argv"], one["unit"], one["preselected"], one["chosen"])
            for one in _observed(planned)] == [
        ("api", "ci", ["pytest", "-q"], api, True, False), ("api", "convention", None, api, False, False),
        ("tools", "assistant", ["pytest"], None, False, False)]
    assert _observed(planned)[2]["grade"] == "proposto"
    assert all("alternatives" not in action for action in planned["actions"] if action["kind"] != "observe")
    assert dynamic.base_of(manifest) is None  # a step that wrote no base plan: the alternatives are all the same


def test_a_stored_choice_marks_the_alternative_the_person_chose(tmp_path, shared):
    """The person's choice (`commands.choose`) marks its alternative `chosen`; the preselection stays where it was, and
    a slot they chose nothing for has none chosen."""
    from daodan.core import commands
    planning = _planning()
    manifest, project = _offered(tmp_path)
    commands.choose(project, [{"kind": "tests", "root": "api", "runner": "pytest", "source": "convention",
                               "declared_in": None}])
    assert [(one["source"], one["preselected"], one["chosen"]) for one in _observed(planning.current(manifest))] == [
        ("ci", True, False), ("convention", False, True), ("assistant", False, False)]


def test_a_slot_stored_as_none_is_said_so_and_a_slot_left_out_is_not(tmp_path, shared):
    """A slot the person chose none for (`source` None in `commands.chosen`) is in the action's `none_chosen`, so the
    App shows it «Nessuno» after a reload; a slot the stored choice leaves out (`tools`) is not, and arrives with its
    preselection; a slot no alternative of the action fills (`lib`) is not said."""
    from daodan.core import commands
    planning = _planning()
    manifest, project = _offered(tmp_path)
    assert {action["id"]: action for action in planning.current(manifest)["actions"]}[
        f"run_and_observe:{dynamic_python.NAME}"]["none_chosen"] == []
    commands.choose(project, [{"kind": "tests", "root": root, "runner": "pytest", "source": None}
                              for root in ("api", "lib")])
    action = {action["id"]: action for action in planning.current(manifest)["actions"]}[
        f"run_and_observe:{dynamic_python.NAME}"]
    assert action["none_chosen"] == [{"kind": "tests", "root": "api", "runner": "pytest"}]
    assert [(one["root"], one["preselected"], one["chosen"]) for one in action["alternatives"]] == [
        ("api", True, False), ("api", False, False), ("tools", False, False)]


def test_an_explore_action_lists_the_starts_of_its_folder(tmp_path, shared, monkeypatch):
    """An `explore` action carries the starts of its folder, the pre-map's and the commands stated for it, each with its
    source, mode and module: `start` before `dev` arrives chosen, never the assistant's proposal. The starts the last
    run of the step offered (`dynamic.OFFERED`, `kind` `starts`) take their place."""
    import json
    from daodan.core import commands
    from daodan.core import entry_points
    from daodan.core import premap
    from daodan.core import stack_recognition
    from daodan.core import technologies
    planning = _planning()
    manifest = tmp_path / "manifest.sqlite"
    record = tmp_path / "premap.json"
    record.write_text(json.dumps({"sources": [], "starts": [
        {"root": "web", "mode": mode, "runner": "npm", "argv": ["npm", "run", mode], "surface": "web",
         "declared_in": f"web/package.json#scripts.{mode}", "port": None, "needs_build": False}
        for mode in ("dev", "start")]}), encoding="utf-8")
    technologies.path(manifest).write_text(json.dumps({"schema": technologies.SCHEMA, "technologies": [], "units": [
        {"id": "unit-web", "name": "web", "paths": ["web"]}]}), encoding="utf-8")
    monkeypatch.setattr(premap, "state", lambda manifest: {"state": "fresh"})
    monkeypatch.setattr(premap, "load_record", lambda manifest: json.loads(record.read_bytes()))
    monkeypatch.setattr(entry_points, "state", lambda manifest: {"state": "stale"})
    monkeypatch.setattr(stack_recognition, "fresh", lambda manifest: None)
    project = tmp_path / "project"
    (project / "web").mkdir(parents=True)
    key = str(project.resolve())
    commands.set(key, {"kind": "starts", "root": "web", "argv": ["npm", "run", "serve"]}, "assistant")
    found = planning._found(manifest, {}, {}, [], lambda tools, hosts=(): None, key)
    shown = found["explore"][0]["alternatives"]
    web = {"id": "unit-web", "name": "web"}
    assert [(one["kind"], one["source"], one["argv"], one["mode"], one["unit"], one["preselected"], one["chosen"])
            for one in shown] == [
        ("starts", "assistant", ["npm", "run", "serve"], "start", web, False, False),
        ("starts", "project", ["npm", "run", "dev"], "dev", web, False, False),
        ("starts", "project", ["npm", "run", "start"], "start", web, True, False)]
    assert (shown[0]["grade"], shown[2]["declared_in"], shown[2]["surface"]) == (
        "proposto", "web/package.json#scripts.start", "web")
    # every start says what it lacks before it is approved, the proposal and the one not preselected included
    assert [(one["readiness"]["state"], [why["kind"] for why in one["readiness"]["reasons"]]) for one in shown] == [
        ("to_verify", [why]) for why in ("served_address", "process_port", "process_port")]
    (tmp_path / dynamic.RUNS).mkdir()
    (tmp_path / dynamic.RUNS / dynamic.OFFERED).write_text(json.dumps({dynamic.APP: [
        {"kind": "starts", "root": "web", "runner": "npm", "source": "project", "argv": ["npm", "run", "start"],
         "declared_in": "web/package.json#scripts.start", "mode": "start"}]}), encoding="utf-8")
    found = planning._found(manifest, {}, {}, [], lambda tools, hosts=(): None, key)
    assert [(one["argv"], one["preselected"]) for one in found["explore"][0]["alternatives"]] == [
        (["npm", "run", "start"], True)]
    assert dynamic.base_of(manifest) is None
    for held in ("{", "[]"):  # one that cannot be read, or that holds no plan: the same
        (tmp_path / dynamic.RUNS / dynamic.BASE).write_text(held, encoding="utf-8")
        assert dynamic.base_of(manifest) is None
    # the port the person gave the folder stands beside the one each start declares, and settles what its state says
    commands.choose(key, [{"kind": "starts", "root": "web", "source": "project", "argv": ["npm", "run", "start"],
                           "declared_in": "web/package.json#scripts.start", "port": 4173}])
    [action] = planning._found(manifest, {}, {}, [], lambda tools, hosts=(): None, key)["explore"]
    assert [(one.get("port"), one["given_port"], one["chosen"], one["readiness"]) for one in action["alternatives"]] == [
        (None, 4173, True, {"state": "ready", "reasons": []})]


def test_tauri_mobile_targets_keep_an_active_desktop_action_runnable_and_defer_a_mobile_only_folder(tmp_path, monkeypatch):
    """In `plan._found`, a Tauri folder with an active web/webview start stays runnable despite its declared mobile targets,
    while a Tauri folder declaring only mobile targets and no active start becomes `not_possible` with `ui_execution_deferred`."""
    import json
    from daodan.core import entry_points
    from daodan.core import premap
    from daodan.core import stack_recognition
    from daodan.core import technologies
    planning = _planning()
    manifest = tmp_path / "manifest.sqlite"
    record = tmp_path / "premap.json"
    record.write_text(json.dumps({
        "sources": [],
        "starts": [{"root": "desk", "mode": "dev", "runner": "npm", "argv": ["npm", "run", "tauri", "--", "dev", "--no-watch"],
                    "surface": "webview", "pilot": "tauri", "declared_in": "desk/package.json#scripts.tauri",
                    "port": None, "needs_build": False}],
        "targets": [
            {"root": "desk", "surface": "ios", "technology": "tauri", "declared_in": "desk/src-tauri/tauri.ios.conf.json"},
            {"root": "mob", "surface": "android", "technology": "tauri", "declared_in": "mob/src-tauri/tauri.android.conf.json"},
        ],
    }), encoding="utf-8")
    technologies.path(manifest).write_text(json.dumps({"schema": technologies.SCHEMA, "technologies": [], "units": []}), encoding="utf-8")
    monkeypatch.setattr(premap, "state", lambda manifest: {"state": "fresh"})
    monkeypatch.setattr(premap, "load_record", lambda manifest: json.loads(record.read_bytes()))
    monkeypatch.setattr(entry_points, "state", lambda manifest: {"state": "stale"})
    monkeypatch.setattr(stack_recognition, "fresh", lambda manifest: None)
    actions = {action["target"]["root"]: action for action in planning._found(manifest, {}, {}, [], lambda *_: None)["explore"]}
    assert actions["desk"]["state"] != "not_possible" and actions["desk"]["target"]["surface"] == "webview"
    assert (actions["mob"]["state"], actions["mob"]["gap"]) == ("not_possible", "ui_execution_deferred:android")


def test_plan_retries_only_the_timed_out_example(tmp_path, shared, monkeypatch):
    from daodan.core import container, dynamic
    files = {".env.example": "OK=demo", ".env.sample": "LATE=123"}
    for path, text in files.items():
        (tmp_path / path).write_text(text, encoding="utf-8")
    monkeypatch.setattr(container, "tracked", lambda project: files)
    calls = []

    def parse(text):
        calls.append(text)
        if text == files[".env.sample"] and len(calls) == 2:
            raise TimeoutError
        return {"OK": "demo"} if text == files[".env.example"] else {"LATE": "123"}

    monkeypatch.setattr(container, "parse_dotenv", parse)
    dynamic.prepare_examples(str(tmp_path))
    dynamic.prepare_examples(str(tmp_path))
    assert calls == ["OK=demo", "LATE=123", "LATE=123"]


def test_plan_does_not_mark_no_ui_when_ui_record_ran_with_zero_targets():
    """DR-D23: an empty `ran` `ui.json` never marks folders `no_ui` in `app.plan` or `plan._alternatives`,
    and `app.plan` records an explicit `ui_no_targets` gap."""
    from daodan.core.dynamic import app

    planning = _planning()
    start = {"kind": "starts", "root": "web", "mode": "start", "runner": "npm", "source": "project",
             "argv": ["npm", "run", "start"], "declared_in": "web/package.json#scripts.start",
             "port": 3000, "needs_build": False}
    ran_empty = {"schema": "daodan/ui/v1", "state": "ran", "targets": [], "gaps": []}

    planned = app.plan({"starts": [start]}, explore=True, ui_record=ran_empty)
    assert "no_ui" not in planned
    assert [one["root"] for one in planned["apps"]] == ["web"]
    assert any(g["kind"] == app.UI_NO_TARGETS_GAP for g in planned["gaps"])

    [shown] = planning._alternatives([start], [], None, ui_record=ran_empty)
    assert shown["surface"] == "web"



def test_plan_lists_command_variables_with_all_sources_hides_secrets_and_never_preselects_other_folders(tmp_path, shared, monkeypatch):
    """`T3.B.35`: `plan._found` attaches per-slot `variables` showing CI, `.env.example`, hidden tracked `.env`
    (`compose_env.placeholder`, value None) and user custom values (`has_value: True`, value None — never leaked in the plan);
    CI variables and pre-steps from another folder appear with `other_folder: True` and are never preselected."""
    import json
    import subprocess
    from daodan.core import commands
    from daodan.core import entry_points
    from daodan.core import premap
    from daodan.core import stack_recognition
    from daodan.core import technologies
    planning = _planning()
    project = tmp_path / "proj"
    project.mkdir()
    (project / "package.json").write_text('{"scripts":{"dev":"node server.js"}}\n', encoding="utf-8")
    (project / ".env.example").write_text("DATABASE_URL=postgres://placeholder.invalid/db\nAPP_NAME=demo\n", encoding="utf-8")
    (project / ".env").write_text("SECRET_TOKEN=super-secret-value\n", encoding="utf-8")
    for cmd in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x"]):
        subprocess.run(["git", *cmd], cwd=project, check=True)
    key = str(project.resolve())
    commands.set_env_values(key, [{"kind": "starts", "root": ".", "runner": None, "values": {"USER_SECRET": "top-secret-42"}}])
    manifest = tmp_path / "manifest.sqlite"
    record = tmp_path / "premap.json"
    record.write_text(json.dumps({
        "sources": [],
        "starts": [{"root": ".", "mode": "dev", "runner": "npm", "argv": ["npm", "run", "dev"], "surface": "web",
                    "declared_in": "package.json#scripts.dev", "port": 3000, "needs_build": False}],
        "tests": [{"root": "backend", "runner": "pytest", "declared_in": "backend/pyproject.toml#pytest"}],
        "services": [
            {"name": "db", "image": "postgres:16", "declared_in": "ci.yml#jobs.backend.services.db", "host": "localhost",
             "job_env": {"DATABASE_URL": "postgres://localhost:5432/backend"}, "dotenv": {"SECRET_TOKEN": ".env"}},
        ],
        "ci_steps": [
            {"declared_in": "ci.yml#jobs.backend.steps.1", "tests": "backend/pyproject.toml#pytest",
             "name": "Seed backend", "cwd": "backend", "run": "python seed.py"},
            {"declared_in": "ci.yml#jobs.backend.steps.2", "tests": "backend/pyproject.toml#pytest",
             "test": True, "env": {"BACKEND_FLAG": "1"}},
        ],
    }), encoding="utf-8")
    technologies.path(manifest).write_text(json.dumps({"schema": technologies.SCHEMA, "technologies": [], "units": []}), encoding="utf-8")
    monkeypatch.setattr(premap, "state", lambda m: {"state": "fresh"})
    monkeypatch.setattr(premap, "load_record", lambda m: json.loads(record.read_bytes()))
    monkeypatch.setattr(entry_points, "state", lambda m: {"state": "stale"})
    monkeypatch.setattr(stack_recognition, "fresh", lambda m: None)

    from daodan.core import container, dynamic
    from unittest.mock import patch
    with patch.object(container, "dotenv_program", side_effect=AssertionError("status launched Compose")):
        cold = planning._env_context(manifest, key)
        planning._found(manifest, {}, {}, [], lambda *_: None, key, env_ctx=cold)
        assert [gap["path"] for gap in cold["gaps"]] == [".env.example"]
    dynamic.prepare_examples(key)
    assert "super-secret-value" not in (shared / dynamic.example_store(key)).read_text(encoding="utf-8")
    with patch.object(container, "parse_dotenv", side_effect=AssertionError("status launched Compose")):
        found = planning._found(manifest, {}, {}, [], lambda *_: None, key)
        # the same is said of what the person picks and types and did not send: nothing is kept, and a value stays in the page
        choice = {"kind": "starts", "root": ".", "source": "project", "declared_in": "package.json#scripts.dev",
                  "argv": ["npm", "run", "dev"], "env": {"SECRET_TOKEN": "user", "USER_SECRET": None}}
        for typed, said in (([], ("incomplete", [("value_missing", "SECRET_TOKEN")])),
                            ([{"root": ".", "names": ["SECRET_TOKEN"]}], ("ready", []))):
            [one] = planning.foresee(manifest, key, [choice], typed)
            assert (one["root"], one["state"], [(why["kind"], why["about"]) for why in one["reasons"]]) == (".", *said)
        assert commands.chosen(key) is None and [*commands.env_values(key).values()] == [{"USER_SECRET": "top-secret-42"}]
        (project / ".env.example").write_text("CHANGED=value\n", encoding="utf-8")
        stale = planning._env_context(manifest, key)
        changed = planning._found(manifest, {}, {}, [], lambda *_: None, key, env_ctx=stale)
        assert stale["gaps"][0]["remedy"] and "placeholder.invalid" not in json.dumps(changed)
    [explore_action] = found["explore"]
    [bundle] = explore_action["variables"]
    # said with the examples already checked: the live plan launches nothing (`parse_dotenv` above)
    assert explore_action["alternatives"][0]["readiness"] == {"state": "to_verify", "reasons": [
        {"kind": "variable_not_selected", "state": "to_verify", "about": name, "settled_by": "start_without_it"}
        for name in ("SECRET_TOKEN", "USER_SECRET")]}
    # Exact-folder CI has no values (backend/ is another folder), so default profile is `example`.
    assert bundle["default_profile"] == "example" and bundle["profile"] == "example"
    by_name = {item["name"]: item for item in bundle["items"]}
    # DATABASE_URL has both exact-folder `.env.example` (preselected) and other-folder CI (never preselected).
    assert by_name["DATABASE_URL"]["preselected"] == "example:.env.example"
    ci_opt = next(o for o in by_name["DATABASE_URL"]["options"] if o["kind"] == "ci")
    assert ci_opt["other_folder"] is True and ci_opt["folder"] == "backend"
    # Other-folder CI test step variable and pre-step appear with other_folder=True and are never preselected.
    assert by_name["BACKEND_FLAG"]["preselected"] is None
    assert by_name["BACKEND_FLAG"]["options"][0]["other_folder"] is True
    assert bundle["ci_steps"] == [{"declared_in": "ci.yml#jobs.backend.steps.1", "name": "Seed backend",
                                   "cwd": "backend", "folder": "backend", "other_folder": True,
                                   "preselected": False, "chosen": False}]
    # Tracked `.env` secret and user-written secret NEVER expose their values in the plan.
    assert by_name["SECRET_TOKEN"]["options"] == [{"id": "dotenv:.env", "kind": "dotenv", "source": ".env",
                                                   "value": None, "hidden": True, "other_folder": False}]
    assert by_name["USER_SECRET"]["options"] == [{"id": "user", "kind": "user", "source": "persona",
                                                  "value": None, "hidden": True, "has_value": True, "other_folder": False}]
    dumped = json.dumps(found)
    assert "super-secret-value" not in dumped and "top-secret-42" not in dumped
