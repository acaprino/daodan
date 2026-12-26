"""The dynamic step: observed sites joined to the snapshot's references, saved in the edge store beside the static
rows, counted apart in the coverage and read by the edge view; then the step itself, its events and its gaps.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_dynamic.py

The tests needing a real recording run on Modal with DAODAN_CONTAINER_SMOKE=1. Daodan's Python observer
collects the fixture's pytest run inside its normal container. The step tests replay the resulting files beside
handwritten static rows. Tests of synthetic records need no container.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core import code_graph  # noqa: E402
from daodan.core import container  # noqa: E402
from daodan.core import dynamic  # noqa: E402
from daodan.core import edge_view  # noqa: E402
from daodan.core import pipeline  # noqa: E402
from daodan.core import resolve_edges as rx  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core.dynamic import python as observer  # noqa: E402
from daodan.core.indexers import python as python_indexer  # noqa: E402

LIB = '''import functools


def trace(fn):
    @functools.wraps(fn)
    def wrapper(*args):
        return fn(*args)
    return wrapper


@trace
def add(a, b):
    return a + b


class Box:
    def __init__(self, v):
        self.v = v

    @property
    def twice(self):
        return self.v * 2

    def get(self):
        return self.v


def build(kind):
    return {"box": Box}[kind](3)


def apply(fn, value):
    return fn(value)


def unused():
    return add(1, 1)
'''
# The tests reach the scripts as Daodan's own do: a path put on sys.path at run time, nothing a reader resolves.
TEST = '''import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import lib  # noqa: E402


def test_add():
    assert lib.add(1, 2) == 3
    box = lib.build("box")
    assert box.get() == 3 and box.twice == 6
    assert lib.apply(lambda v: v + 1, 1) == 2
    assert type(box)(4).get() == 4
'''
FILES = {"scripts/lib.py": LIB, "scripts/idle.py": "def idle():\n    return len('x')\n",
         "tests/test_lib.py": TEST, "tests/conftest.py": ""}
ADD, BOX, GET_ID, TWICE, BUILD, APPLY = (f"scripts/lib.py::{name}" for name in (
    "function@12:0", "class@16:0", "function@24:4", "function@21:4", "function@28:0", "function@32:0"))
LAMBDA = "tests/test_lib.py::function@12:21"
STATIC = f"scip-python@{python_indexer.VERSION}"
RESOLVER = dynamic.resolver(observer)


def write_project(folder: Path, files: dict = FILES) -> tuple[Path, Path]:
    from daodan.core import premap
    project = folder / "project"
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = folder / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    premap.write(manifest)
    return project, manifest


def recorded(project: Path, folder: Path, tests: str = "tests") -> Path:
    """Collect the fixture once via the production observer, including its in-container preparation."""
    if os.environ.get("DAODAN_CONTAINER") == "off":
        pytest.skip("Daodan's container engine is disabled; this test requires a real recording")
    if not os.environ.get("MODAL_TASK_ID") or os.environ.get("DAODAN_CONTAINER_SMOKE") != "1":
        pytest.skip("a real recording requires DAODAN_CONTAINER_SMOKE=1 on Modal")
    try:
        engine = container.find_engine()
    except container.Gap as gap:
        pytest.skip(gap.cause)
    files = sorted(p.relative_to(project).as_posix() for p in project.rglob("*") if p.is_file())
    suite = {"root": ".", "runner": "pytest", "declared_in": (Path(tests) / "conftest.py").as_posix(), "args": [tests]}
    planned = observer.plan({"tests": [suite]}, files, lambda rel: (project / rel).read_text(encoding="utf-8"))
    recording = folder / "recording"
    result = observer.observe(project, planned, recording, engine=engine)
    assert result["state"] == "ran", result
    [receipt] = result["runs"]
    assert receipt["state"] == "ran" and receipt["exit_code"] == 0, result
    assert receipt["python"] == ".".join(map(str, observer.PYTHON))
    out = recording / Path(observer.OUT).name
    assert any(out.glob("observed-0-*.json")), result
    return out


def static_store(manifest: Path, proven: dict | None = None) -> Path:
    """The store a static analyzer leaves: an end where `proven` names one (`{(file, line, name): end}`, an end a
    declaration id or a package), a hole at every other call and read."""
    out = rx.default_edge_store(manifest)
    with code_graph.Snapshot(manifest) as snap:
        callers = {identity: caller for identity, caller in snap.connection.execute(
            "SELECT id, caller FROM sem_references")}
        edges, holes, sites = [], [], []
        for identity, rel, kind, resolution, _target, span, parts, reason in snap.references("python"):
            place = {"reference_id": identity, "file": rel, "language": "python", "kind": kind,
                     "caller": callers[identity], "l0": span[0], "c0": span[1], "resolver": STATIC}
            sites.append({"reference_id": identity, "kind": kind, "site": f"{rel}:{span[0]}",
                          "lexical": resolution == "resolved"})
            end = (proven or {}).get((rel, span[0], parts[-1] if parts else ""))
            if end is None:
                holes.append({**place, "class": "no-occurrence", "reason": reason})
            elif "::" in end:
                edges.append({**place, "verdict": "project-callable", "target_id": end, "symbol": end,
                              "confidence": "confirmed", "external": None, "payload": {"chain": [], "detail": ""}})
            else:
                edges.append({**place, "verdict": "external", "target_id": None, "symbol": f"scip {end}",
                              "confidence": "confirmed", "payload": {"chain": [], "detail": ""},
                              "external": {"manager": "python", "package": end, "version": "3.13"}})
        files = {"snapshot": len(snap.checkout), "indexed": len(snap.checkout), "missing": []}
        coverage = rx.language_coverage(sites, edges, holes, files)
        indexer = {"name": "scip-python", "version": python_indexer.VERSION, "seconds": 0, "peak_mb": None}
        code_graph.write_store(snap, out, {}, STATIC, rows={"python": (edges, holes, coverage, indexer)})
    return out


def observed_rows(manifest: Path, sites: list[dict]) -> tuple[list[dict], dict]:
    with code_graph.Snapshot(manifest) as snap:
        edges, _binding, reason = rx.read_edge_store(rx.default_edge_store(manifest), snap.store)
        assert reason is None
        return dynamic.join(snap, "python", sites, edges, observer)


def ends(rows: list[dict], manifest: Path) -> dict:
    """`{(file, line, last name): {(verdict, target or package)}}` of observed rows."""
    with code_graph.Snapshot(manifest) as snap:
        names = {identity: (rel, span[0], parts[-1] if parts else "")
                 for identity, rel, _kind, _resolution, _target, span, parts, _reason in snap.references("python")}
    out: dict = {}
    for row in rows:
        end = row["target_id"] or (row.get("external") or {}).get("package") or row["symbol"]
        out.setdefault(names[row["reference_id"]], set()).add((row["verdict"], end))
    return out


@pytest.fixture(scope="module")
def case(tmp_path_factory):
    folder = tmp_path_factory.mktemp("dynamic")
    project, manifest = write_project(folder)
    played = recorded(project, folder)
    return played, manifest, observer.sites(played)


def test_an_observed_site_joins_the_reference_at_the_same_name_position(case):
    """What only the run shows: a script reached through sys.path, a decorated function through its wrapper, a
    method and a property on an untyped value, a callee that is a parameter, a computed callee."""
    _played, manifest, sites = case
    static_store(manifest)
    rows, _facts = observed_rows(manifest, sites)
    assert all(row["confidence"] == "observed" and row["resolver"] == RESOLVER and row["language"] == "python"
               for row in rows)
    found = ends(rows, manifest)
    test = "tests/test_lib.py"
    assert found[(test, 9, "add")] == {("project-callable", ADD)}  # the wrapper stands for the function it wraps
    assert found[(test, 10, "build")] == {("project-callable", BUILD)}
    assert found[(test, 11, "get")] == {("project-callable", GET_ID)}
    assert found[(test, 11, "twice")] == {("project-callable", TWICE)}  # a read that runs a property
    assert found[(test, 13, "")] == {("project-callable", BOX)}  # type(box)(4): a class called is its class
    assert found[("scripts/lib.py", 29, "")] == {("project-callable", BOX)}
    assert found[("scripts/lib.py", 33, "fn")] == {("project-callable", LAMBDA)}
    assert found[(test, 4, "str")] == {("external", "python-stdlib")}
    [wrapped] = [row for row in rows if row["target_id"] == ADD and row["file"] == test]
    assert wrapped["payload"]["chain"] == ["wraps"] and "wrapper" in wrapped["payload"]["detail"]
    [outside] = [row for row in rows if row["file"] == test and row["l0"] == 4 and row["symbol"].endswith(".str")]
    assert outside["external"]["manager"] == "python" and outside["external"]["version"].startswith("3.")


def test_the_join_says_what_it_did_not_place_and_what_no_test_executed(case):
    _played, manifest, sites = case
    static_store(manifest)
    _rows, facts = observed_rows(manifest, sites)
    assert facts["recorded"] == len(sites) and facts["joined"] > 0
    # implicit calls have no reference in the snapshot: counted by how they are reached, never dropped in silence
    assert facts["unjoined"]["BINARY_OP"] >= 1 and sum(facts["unjoined"].values()) + facts["placed"] == len(sites)
    assert facts["files"] == {"executed": 2, "not_executed": ["scripts/idle.py"]}  # a file with calls, never run


def test_an_observed_edge_agrees_with_a_proven_one_or_is_a_conflict_never_a_choice(case):
    _played, manifest, sites = case
    test = "tests/test_lib.py"
    static_store(manifest, {(test, 9, "add"): ADD, (test, 10, "build"): APPLY, (test, 4, "str"): "python-stdlib",
                            (test, 11, "get"): "requests"})
    rows, facts = observed_rows(manifest, sites)
    assert facts["agree"] == 2 and facts["conflicts"]["count"] == 2
    by_site = {example["site"]: example for example in facts["conflicts"]["examples"]}
    assert by_site[f"{test}:10 build"] == {"site": f"{test}:10 build", "proven": [APPLY], "observed": [BUILD]}
    assert by_site[f"{test}:11 get"]["proven"] == ["requests"] and by_site[f"{test}:11 get"]["observed"] == [GET_ID]
    flagged = {(row["l0"], row["target_id"]) for row in rows if row["payload"].get("conflict")}
    assert flagged == {(10, BUILD), (11, GET_ID)}


def test_the_store_keeps_observed_edges_apart_and_closes_the_holes_they_answer(case):
    _played, manifest, sites = case
    test = "tests/test_lib.py"
    out = static_store(manifest, {(test, 9, "add"): ADD, (test, 4, "str"): "python-stdlib"})
    with code_graph.Snapshot(manifest) as snap:
        _edges, binding, _reason = rx.read_edge_store(out, snap.store)
        before = binding["languages"]["python"]["coverage"]
        assert "observed" not in before and "observed" not in before["answered"]
        rows, facts = observed_rows(manifest, sites)
        for _again in range(2):  # a second observation takes the place of the first
            coverage = code_graph.write_observed(snap, out, "python", rows, {"resolver": RESOLVER, **facts})
        edges, binding, reason = rx.read_edge_store(out, snap.store)
        assert reason is None and binding["languages"]["python"]["coverage"] == coverage
    holes = rx.read_edge_holes(out)
    assert len([edge for edge in edges if edge["confidence"] == "observed"]) == len(rows)
    assert len(holes) == sum(hole["count"] for hole in before["holes"].values()) + before["answered"]["lexical"]
    closed = coverage["observed"]["closed"]["no-occurrence"]
    assert closed >= 6 and coverage["answered"]["observed"] == closed
    # the static numbers stay comparable: what the analyzer answered is counted as before
    assert {key: value for key, value in coverage["answered"].items() if key != "observed"} == before["answered"]
    assert coverage["holes"]["no-occurrence"]["count"] == before["holes"]["no-occurrence"]["count"] - closed
    assert coverage["sites"] == before["sites"] == sum(coverage["answered"].values()) + sum(
        hole["count"] for hole in coverage["holes"].values())
    assert coverage["observed"]["sites"] == facts["joined"] and coverage["observed"]["edges"] == len(rows)
    assert coverage["observed"]["resolver"] == RESOLVER and coverage["observed"]["files"] == facts["files"]
    assert coverage["state"] == "lower-bound"  # holes are left


def test_the_edge_view_answers_with_an_observed_edge_only_where_nothing_proven_does(case):
    _played, manifest, sites = case
    test = "tests/test_lib.py"
    out = static_store(manifest, {(test, 10, "build"): APPLY})
    with code_graph.Snapshot(manifest) as snap:
        rows, facts = observed_rows(manifest, sites)
        code_graph.write_observed(snap, out, "python", rows, {"resolver": RESOLVER, **facts})
    view = edge_view.load_edge_view(manifest)
    assert view["coverage"]["status"] == "lower-bound" and not view["gaps"]
    calls = {(record["file"], record["span"][0], (record.get("parts") or [""])[-1]): record
             for record in view["references"]}
    reached = calls[(test, 11, "get")]
    assert (reached["target_id"], reached["confidence"], reached["provenance"]) == (GET_ID, "observed", [RESOLVER])
    assert reached["hole"] == "no-occurrence"  # what the static step could not answer stays said
    assert calls[(test, 10, "build")]["target_id"] == APPLY  # the proven edge stands, the conflict is reported
    assert calls[(test, 10, "build")]["confidence"] == "confirmed"
    read = next(record for record in view["reads"] if record["file"] == test and record["span"][0] == 11)
    assert (read["target_id"], read["confidence"]) == (TWICE, "observed")
    lexical = next(record for record in view["reads"] if record["file"] == "scripts/lib.py"
                   and record["span"][0] == 8)  # `return wrapper`, resolved lexically
    assert lexical["confidence"] == "confirmed" and lexical["resolver"] != RESOLVER


def test_a_mock_is_not_a_destination(tmp_path):
    files = {"lib.py": "def real():\n    return 1\n\n\ndef call():\n    return real()\n",
             "test_lib.py": "from unittest import mock\n\nimport lib\n\n\ndef test_call():\n"
                            "    with mock.patch.object(lib, 'real') as fake:\n        lib.call()\n"
                            "    assert fake.called\n",
             "conftest.py": ""}
    project, manifest = write_project(tmp_path, files)
    sites = observer.sites(recorded(project, tmp_path, "."))
    static_store(manifest)
    rows, facts = observed_rows(manifest, sites)
    assert ("lib.py", 6, "real") not in ends(rows, manifest) and facts["mocked"] == 1


# ------------------------------------------------------------------ a library with method calls

BOX_LIB = '''def one(box):
    return 1


class Box:
    def get(self):
        return 1

    def put(self, fn):
        return fn(self)


def use(box):
    return box.get() + box.put(one)


def twice(box):
    return box.get() + box.get()
'''


def frame(name: str, line: int, column: int | None = 0) -> dict:
    """A function of lib.py as a recorder's callee names it: its line from 0, its column when the recorder has it."""
    return {"kind": "project", "file": "lib.py", "line": line, "column": column, "name": name, "type": "function"}


# The exact sites of `use`: `box.get()` and `box.put(one)`, each with its callee.
GET = {"file": "lib.py", "line": 13, "column": 15, "name": "get", "role": "call", "callees": [frame("get", 5, 4)]}
PUT = {"file": "lib.py", "line": 13, "column": 27, "name": "put", "role": "call", "callees": [frame("put", 8, 4)]}


# ------------------------------------------------------------------ the step

class Container:
    """The fake `container.run_in_container`: it plays the recorded run's outputs into the output folder."""

    def __init__(self, played: Path, prepare: str = ""):
        self.played, self.prepare, self.calls = played, prepare, []

    def __call__(self, project, command, **given):
        self.calls.append({"project": project, "command": command, **given})
        out_dir = Path(given["out_dir"])
        shutil.copytree(self.played, out_dir / "out", dirs_exist_ok=True)
        (out_dir / "prepare.log").write_text(self.prepare, encoding="utf-8")
        (out_dir / "execute.log").write_text("DAODAN-DYNAMIC 0 python 3.13.18 1\nDAODAN-DYNAMIC 0 exit 0 7\n",
                                             encoding="utf-8")
        return {"state": "done", "exit_code": 0, "outputs": []}


def step(manifest: Path, box=None, engine=container.Engine("fake", ("fake",)),
         run_commands: str | None = "preselected") -> tuple[dict, list[dict], mock.Mock]:
    """The dynamic step alone, with `box` as the container (none may start without one) and `engine` found; it runs
    each slot's preselection unless told otherwise (`run_commands`; None, nothing said: `dynamic.DEFAULT`)."""
    seen: list[dict] = []
    bus = pipeline.events.Bus()
    bus.subscribe(seen.append)
    box = box or mock.Mock(side_effect=AssertionError("a container started"))
    found = {"side_effect": engine} if isinstance(engine, Exception) else {"return_value": engine}
    with mock.patch.object(container, "find_engine", **found) as asked, \
            mock.patch.object(container, "run_in_container", side_effect=box):
        result = pipeline.RunAndObserve.run(pipeline.Context(manifest, bus, run_commands=run_commands))
    return result, seen, asked


def gaps(seen: list[dict], kind: str) -> list[dict]:
    return [event["data"]["gap"] for event in seen if event["kind"] == "gap" and event["data"]["gap"]["kind"] == kind]


def test_the_step_runs_the_declared_tests_in_the_container_and_saves_what_they_call(case):
    """The owner's example: nothing calls the scripts statically, the tests reach them through sys.path at run
    time, and after the step the script's functions are reached from the test by observed edges."""
    played, manifest, _sites = case
    out = static_store(manifest)
    box = Container(played, prepare=f"DAODAN-DYNAMIC 0 brought pytest {observer.PYTEST}\n")
    result, seen, asked = step(manifest, box)
    assert asked.call_count == 1 and len(box.calls) == 1
    [call] = box.calls
    assert call["out_dir"] == manifest.parent / dynamic.RUNS / observer.NAME  # beside the manifest
    assert "run 0 . " in call["command"][2] and call["command"][2].count("-m pytest tests") == 1
    python = result["languages"]["python"]
    assert python["state"] == "observed" and python["edges"] > 0 and python["closed"] >= 6
    kinds = [(event["kind"], event["analyzer"]) for event in seen if event["kind"].startswith("analyzer.")]
    assert kinds == [("analyzer.started", observer.NAME), ("analyzer.finished", observer.NAME)]
    assert {event["step"] for event in seen} == {"run_and_observe"}
    assert {event["data"].get("phase") for event in seen if event["kind"] == "progress"} >= {"plan", "tests", "join"}
    assert [event["data"]["gap"]["kind"] for event in seen if event["kind"] == "gap"] == [
        "runner_brought", "no_start_command"]
    assert result["requested"] is True and result["outcome"] == "total"  # the only eligible job was pytest
    with code_graph.Snapshot(manifest) as snap:
        edges, binding, reason = rx.read_edge_store(out, snap.store)
    assert reason is None
    reached = {(edge["file"], edge["target_id"]) for edge in edges if edge["confidence"] == "observed"}
    assert {("tests/test_lib.py", ADD), ("tests/test_lib.py", BUILD), ("tests/test_lib.py", GET_ID)} <= reached
    stored = binding["languages"]["python"]["coverage"]["observed"]
    assert stored["resolver"] == RESOLVER and stored["edges"] == python["edges"]
    assert [(test["root"], test["runner"], test["state"], test["python"]) for test in stored["tests"]] == [
        (".", "pytest", "ran", "3.13.18")]
    # an observation holds for its snapshot: the same store is not observed twice
    again, seen, asked = step(manifest)
    assert asked.call_count == 0 and again["languages"]["python"] == python
    assert [event["data"].get("fresh") for event in seen if event["kind"] == "analyzer.finished"] == [True]


def test_without_a_container_engine_the_step_states_the_gap_and_the_pipeline_goes_on(tmp_path, monkeypatch):
    # This path must be testable on a machine that has never started Kiri.
    monkeypatch.setenv("DAODAN_CONTAINER", "off")
    _, manifest = write_project(tmp_path)
    out = static_store(manifest)
    refused = container.unavailable()
    assert refused is not None
    result, seen, asked = step(manifest, engine=refused)
    assert asked.call_count == 1
    [event] = [event for event in seen if event["kind"] == "analyzer.unavailable"]
    assert event["level"] == "warning" and refused.cause in event["data"]["cause"]
    assert event["data"]["remedy"] == refused.remedy and event["analyzer"] == observer.NAME
    assert result["languages"]["python"]["state"] == "unavailable"
    assert result["requested"] is True and result["outcome"] == "none"
    with code_graph.Snapshot(manifest) as snap:
        edges, _binding, _reason = rx.read_edge_store(out, snap.store)
    assert not [edge for edge in edges if edge["confidence"] == "observed"]
    seen = []
    bus = pipeline.events.Bus()
    bus.subscribe(seen.append)
    context = pipeline.Context(manifest, bus)
    context.results["run_and_observe"] = result
    pipeline.AssembleGraph.run(context)
    [gap] = gaps(seen, "not-observed")
    assert gap["remedy"] == refused.remedy
    assert refused.cause in gap["detail"]  # the union says the graph is static only, and why


def test_a_project_that_declares_no_test_command_is_a_gap_and_no_container_starts(tmp_path):
    _project, manifest = write_project(tmp_path, {"lib.py": "def f():\n    return len('x')\n",
                                                  "test_lib.py": "import lib\n\n\ndef test_f():\n    lib.f()\n"})
    static_store(manifest)
    result, seen, asked = step(manifest)
    assert asked.call_count == 0
    assert len(gaps(seen, "no_test_command")) == 1 and result["languages"]["python"]["state"] == "not-run"
    assert result["requested"] is True and result["outcome"] == "none"


def test_a_language_with_a_graph_and_no_observer_is_a_gap(case):
    _played, manifest, _sites = case
    static_store(manifest)
    with mock.patch.object(dynamic, "observers", return_value=[]):
        result, seen, asked = step(manifest)
    [gap] = gaps(seen, "no-observer")
    assert gap["language"] == "python" and asked.call_count == 0
    assert result["languages"]["python"]["state"] == "no-observer"


def test_observed_edges_need_the_static_graph_they_answer(tmp_path):
    _project, manifest = write_project(tmp_path)
    result, seen, asked = step(manifest)  # no analyzer has written python's graph
    [gap] = gaps(seen, "no-static-graph")
    assert gap["language"] == "python" and asked.call_count == 0
    assert result["languages"]["python"]["state"] == "no-static-graph"


def test_with_nothing_said_the_step_runs_the_preselection_until_the_person_chooses(tmp_path):
    """A saved choice restricts future runs to exactly the selected commands."""
    from daodan.core import commands, premap
    from daodan.core.dynamic import app
    project, manifest = write_project(tmp_path, APP_FILES)
    starts = [{"root": root, "mode": "dev", "runner": "npm", "argv": ["npm", "run", "dev"], "surface": "web",
               "declared_in": f"{root}/package.json#scripts.dev", "port": None, "needs_build": False}
              for root in ("web", "api")]
    explored = mock.Mock(return_value={"state": "ran", "apps": [{"root": "api", "state": "ready"}], "kept": 1, "gaps": []})
    assert dynamic.DEFAULT == "chosen"
    with mock.patch.object(premap, "current", return_value={"starts": starts}), \
            mock.patch.object(app, "explore", explored):
        for said in (None, "chosen", "preselected"):
            result, _seen, _asked = step(manifest, run_commands=said)
            assert "skipped" not in result and result["app"]["state"] == "ran"
        offered = dynamic.offered_of(manifest)[dynamic.APP]
        based = dynamic.base_of(manifest)  # beside the alternatives, the preselection as a plan
        assert [(one["type"], one["root"], one["argv"]) for one in based["plan"]] == [
            ("start", "api", ["npm", "run", "dev"]), ("start", "web", ["npm", "run", "dev"])]
        commands.choose(str(project.resolve()), [offered[1]])
        step(manifest, run_commands=None)
    assert [call.kwargs["picked"] for call in explored.call_args_list] == [offered, offered, offered, [offered[1]]]
    assert dynamic.base_of(manifest) == based  # what the person chose to run is no declaration


def test_turned_off_the_step_runs_nothing_and_says_why(tmp_path):
    """An explicit opt-out plans the alternatives without running the project."""
    from daodan.core.dynamic import app
    _project, manifest = write_project(tmp_path, {**FILES, **APP_FILES})
    static_store(manifest)
    with mock.patch.object(app, "explore", side_effect=AssertionError("the app was explored")), \
            mock.patch("daodan.core.egress.preflight", side_effect=AssertionError("a host was asked for")):
        result, seen, asked = step(manifest, run_commands="none")
    assert asked.call_count == 0 and seen == []
    assert result["languages"] == {} and "run_commands=none" in result["skipped"]
    assert result["requested"] is False and "outcome" not in result and "remedy" not in result
    # planning runs nothing: the alternatives are written all the same, for the plan and the App
    found = dynamic.offered_of(manifest)[observer.NAME]
    assert {(one["kind"], one["runner"]) for one in found} == {("tests", "pytest")}
    with pytest.raises(ValueError, match="run_commands"):
        dynamic.run(manifest, pipeline.events.Bus(), "all")


APP_FILES = {"package.json": '{"scripts": {"dev": "vite --port 5173"}}', "src/main.ts": "export const x = 1\n"}


def test_the_step_explores_the_app_the_project_declares_and_says_what_it_could_not(tmp_path):
    from daodan.core.dynamic import app
    _project, manifest = write_project(tmp_path, APP_FILES)
    explored = mock.Mock(return_value={"state": "ran", "apps": [{"state": "ready"}, {"state": "not_started"}], "kept": 1,
                                       "gaps": [{"kind": "explore_cap", "detail": "stopped at 300 presses"}]})
    with mock.patch.object(app, "explore", explored):
        result, seen, _asked = step(manifest)
    [call] = explored.call_args_list
    assert call.args[0] == manifest and call.args[4] == manifest.parent / dynamic.RUNS / dynamic.APP
    assert result["app"] == {"state": "ran", "apps": 2, "kept": 1}
    assert result["outcome"] == "partial"
    assert len(gaps(seen, "explore_cap")) == 1
    [done] = [event for event in seen if event["kind"] == "analyzer.finished" and event["analyzer"] == dynamic.APP]
    assert "1 apps started, 1 explored" in done["message"]


def test_the_calls_a_window_made_until_it_showed_are_observed_edges_of_their_own_run(tmp_path):
    """The sites of the Python windows' starts (`app.observe`'s `sites`) are joined as the tests' are and saved as the
    run `app` (`code_graph.write_observed`): with no test that ran, they make the language observed."""
    from daodan.core.dynamic import app
    files = {**APP_FILES, "main.py": "def build():\n    return len('x')\n\n\nbuild()\n"}
    _project, manifest = write_project(tmp_path, files)
    out = static_store(manifest)
    site = {"file": "main.py", "line": 4, "column": 0, "name": "build", "role": "call", "callees": [
        {"kind": "project", "file": "main.py", "line": 0, "column": 0, "name": "build", "type": "function"}]}
    seen = {"state": "ran", "apps": [{"root": ".", "state": "ready", "startup": 1}], "kept": 0, "gaps": [],
            "sites": [site]}
    with mock.patch.object(app, "explore", return_value=seen):
        result, events, _asked = step(manifest)
    assert "sites" not in result["app"] and result["languages"]["python"]["state"] == "observed"
    with code_graph.Snapshot(manifest) as snap:
        edges, binding, _reason = rx.read_edge_store(out, snap.store)
    [row] = [edge for edge in edges if edge["confidence"] == "observed"]
    assert row["payload"]["run"] == dynamic.APP and row["target_id"] == "main.py::function@1:0"
    assert binding["languages"]["python"]["coverage"]["observed"][dynamic.APP]["joined"] == 1
    assert any("calls of the windows' starts joined" in event["message"] for event in events)
    with mock.patch.object(app, "explore", return_value={**seen, "sites": []}):  # started again, no call recorded
        result, _events, _asked = step(manifest)
    with code_graph.Snapshot(manifest) as snap:
        edges, binding, _reason = rx.read_edge_store(out, snap.store)
    assert not [edge for edge in edges if edge["confidence"] == "observed"]
    assert result["languages"]["python"]["state"] != "observed" and result["languages"]["python"]["fresh"] == [dynamic.APP]


def test_rows_of_the_tests_an_analysis_did_not_run_are_said_earlier_beside_a_fresh_start(tmp_path):
    """The start of a window observed the language in this analysis (`fresh`), the tests did not run: their rows,
    left by an earlier analysis, are said to be earlier, and counted apart from the start's."""
    from daodan.core.dynamic import app
    files = {**APP_FILES, "main.py": "def build():\n    return len('x')\n\n\nbuild()\n"}
    _project, manifest = write_project(tmp_path, files)
    out = static_store(manifest)
    site = {"file": "main.py", "line": 4, "column": 0, "name": "build", "role": "call", "callees": [
        {"kind": "project", "file": "main.py", "line": 0, "column": 0, "name": "build", "type": "function"}]}
    seen = {"state": "ran", "apps": [{"root": ".", "state": "ready", "startup": 1}], "kept": 0, "gaps": [],
            "sites": [site]}
    with mock.patch.object(app, "explore", return_value=seen):
        step(manifest)
    with code_graph.Snapshot(manifest) as snap:
        edges, _binding, _reason = rx.read_edge_store(out, snap.store)
        [row] = [edge for edge in edges if edge["confidence"] == "observed"]
        code_graph.write_observed(snap, out, "python", [{**row, "payload": {}}], {"resolver": RESOLVER, "at": "then"})
    with mock.patch.object(app, "explore", return_value=seen):
        result, _seen, _asked = step(manifest)
    assert result["languages"]["python"]["state"] == "observed" and result["languages"]["python"]["fresh"] == [dynamic.APP]
    said = []
    bus = pipeline.events.Bus()
    bus.subscribe(said.append)
    union = pipeline.AssembleGraph.run(pipeline.Context(manifest, bus, results={pipeline.RunAndObserve.NAME: result}))
    assert union["languages"]["python"]["coverage"]["observed"]["by_run"] == {"app": 1, "tests": 1}
    [earlier] = gaps(said, "observed-earlier")
    assert earlier["at_by_run"] == {"tests": "then"} and earlier["at"] == "then"
    app_time = union["languages"]["python"]["coverage"]["observed"]["app"]["at"]
    with mock.patch.object(app, "explore", return_value={key: seen[key] for key in seen if key != "sites"}):
        result, _seen, _asked = step(manifest)  # neither run this time: the end both saw is one call
    said.clear()
    pipeline.AssembleGraph.run(pipeline.Context(manifest, bus, results={pipeline.RunAndObserve.NAME: result}))
    [earlier] = gaps(said, "observed-earlier")
    assert earlier["at_by_run"] == {"tests": "then", "app": app_time} and earlier["at"] is None
    assert "): 1." in earlier["detail"] and app_time in earlier["detail"]


def test_the_conflicts_of_an_app_s_start_with_a_proven_edge_are_a_gap_of_their_run():
    said = []
    coverage = {"observed": {"sites": 1, "edges": 1, "closed": {}, dynamic.APP: {
        "conflicts": {"count": 1, "examples": [{"site": "main.py:4 build"}]}}}}
    pipeline.AssembleGraph.observed("python", coverage, None, pipeline.events.Bus(), lambda *args: said.append(args), None)
    [(detail, gap, language)] = [one for one in said if one[1]["kind"] == "observed-conflict"]
    assert gap["run"] == dynamic.APP and "of the run app" in detail and language == "python"


def test_an_exploration_that_breaks_is_a_gap_and_the_rest_of_the_step_stays(tmp_path):
    from daodan.core.dynamic import app
    _project, manifest = write_project(tmp_path, APP_FILES)
    with mock.patch.object(app, "explore", side_effect=RuntimeError("engine died")):
        result, seen, _asked = step(manifest)
    assert result["app"]["state"] == "failed" and "engine died" in result["app"]["cause"]
    [gap] = gaps(seen, "explore_failed")
    assert "engine died" in gap["detail"]
    [event] = [event for event in seen if event["kind"] == "analyzer.finished" and event["analyzer"] == dynamic.APP]
    assert event["level"] == "error"


def test_module_checks_remain_individually_visible_when_they_block_a_start(tmp_path):
    from daodan.core.dynamic import app, module_runtime
    _, manifest = write_project(tmp_path, APP_FILES)
    checks = module_runtime.results("DAODAN-MODULE 0 test 0 1\nDAODAN-MODULE 0 test 1 0\n", 0,
                                    [{"path": name} for name in ("unit", "integration", "e2e")])
    seen = {"state": "ran", "apps": [{"root": ".", "state": "not_started", "tests": checks}],
            "kept": 0, "gaps": []}
    with mock.patch.object(app, "explore", return_value=seen):
        result, _, _ = step(manifest)
    assert result["outcome"] == "partial"
    [receipt] = result["work"]
    assert receipt["state"] == "not_started"
    assert receipt["tests"] == [{"path": "unit", "state": "failed", "exit": 1},
                                {"path": "integration", "state": "passed", "exit": 0},
                                {"path": "e2e", "state": "not_run"}]


def test_a_ready_app_whose_exploration_failed_is_partial(tmp_path):
    from daodan.core.dynamic import app
    _, manifest = write_project(tmp_path, APP_FILES)
    seen = {"state": "ran", "apps": [{"root": ".", "state": "ready", "declared_in": "package.json"}],
            "kept": 0, "gaps": [{"kind": "explore_failed", "path": "package.json", "detail": "browser stopped"}]}
    with mock.patch.object(app, "explore", return_value=seen):
        result, _, _ = step(manifest)
    assert result["outcome"] == result["work"][0]["outcome"] == "partial"


def test_an_unread_page_marks_its_own_start_partial_even_when_the_listener_is_ready(tmp_path):
    from daodan.core.dynamic import app
    _, manifest = write_project(tmp_path, APP_FILES)
    one = {"root": ".", "state": "ready", "declared_in": "package.json", "argv": ["npm", "start"]}
    failed = {"kind": "explore_page_failed", "path": "http://localhost:3000/", "detail": "navigation failed"}
    for page, issues in (({"url": "/"}, [failed]), ({"url": "/", "status": "[secret:hidden]"}, [])):
        report = {"pages": [page], "totals": {"pages": 1}, "gaps": issues}
        (tmp_path / "explore-0.json").write_text(json.dumps(report))
        receipt, gaps = app._explore_extra_outcome(one, 0, {}, tmp_path)
        assert receipt["exploration_incomplete"] and "hidden" not in json.dumps(gaps)
        seen = {"state": "ran", "apps": [{**one, **receipt}], "kept": 1, "gaps": gaps}
        with mock.patch.object(app, "explore", return_value=seen):
            result, _, _ = step(manifest)
        assert result["work"][0]["outcome"] == "partial"


def test_an_app_that_cannot_run_for_want_of_an_engine_is_unavailable_with_its_cause_and_remedy(tmp_path):
    from daodan.core.dynamic import app
    _project, manifest = write_project(tmp_path, APP_FILES)
    refused = {"state": "gap", "cause": "no container engine answers", "remedy": "start Docker", "apps": [], "kept": 0,
               "gaps": []}
    with mock.patch.object(app, "explore", return_value=refused):
        result, seen, _asked = step(manifest)
    assert result["app"] == {"state": "gap", "cause": "no container engine answers", "remedy": "start Docker",
                             "apps": 0, "kept": 0}
    [event] = [event for event in seen if event["kind"] == "analyzer.unavailable" and event["analyzer"] == dynamic.APP]
    assert event["level"] == "warning" and event["data"]["remedy"] == "start Docker"


def test_a_project_with_no_app_to_start_says_so_and_starts_nothing(tmp_path):
    _project, manifest = write_project(tmp_path, {"lib.py": "def f():\n    return 1\n"})
    result, seen, asked = step(manifest)  # a container that started would raise
    assert result["app"] == {"state": "ran", "apps": 0, "kept": 0} and len(gaps(seen, "no_start_command")) == 1
    assert not [event for event in seen if event.get("analyzer") == dynamic.APP and event["kind"] != "gap"]


@pytest.mark.parametrize("files,command", [(APP_FILES, ["npm", "run", "dev"]),
                                           ({"web.py": "print('toy')\n"}, ["python", "web.py"])])
@pytest.mark.parametrize("mode", ["none", "chosen", "preselected"])
def test_new_dynamic_step_expires_only_previous_passive_decisions(tmp_path, files, command, mode):
    from daodan.core import observed_entries, premap
    from daodan.core.dynamic import app
    from daodan.core.snapshot_store import logical_digest

    _, manifest = write_project(tmp_path, files)
    with code_graph.Snapshot(manifest) as current:
        digest = logical_digest(current.store)
    ordinary = [{"root": root, "digest": digest, "pages": [{"url": "/home", "controls": []}]}
                for root in (".", "other")]
    observed_entries.write(manifest, [{**ordinary[0], "passive": {"coverage": "complete", "version": "2.17.1", "alerts": []}},
                                      {**ordinary[1], "passive_gap": "passive_scan_not_started"}])
    start = dict(root=".", mode="start", runner=command[0], argv=command, surface="web",
                 declared_in=next(iter(files)), port=None, needs_build=False)
    with mock.patch.object(premap, "current", return_value={"starts": [start]}), \
            mock.patch.object(app, "explore", side_effect=RuntimeError("interrupted")) as launch:
        step(manifest, run_commands=mode)
        assert launch.call_count == int(mode != "none")
        assert observed_entries.apps(manifest, digest) == ordinary
        with mock.patch.object(observed_entries, "write") as write:
            step(manifest, run_commands="none")
            write.assert_not_called()


def test_the_app_starts_only_in_the_folders_chosen_and_with_none_chosen_nothing_is_explored(tmp_path):
    """The app's starts are offered beside the tests, even with `none` (`OFFERED` under `APP`); with `chosen`, none
    ticked explores nothing and says no gap, and the folder ticked is the one the exploration is given."""
    from daodan.core import commands
    from daodan.core import premap
    from daodan.core.dynamic import app
    project, manifest = write_project(tmp_path, APP_FILES)
    starts = [{"root": root, "mode": "dev", "runner": "npm", "argv": ["npm", "run", "dev"], "surface": "web",
               "declared_in": f"{root}/package.json#scripts.dev", "port": None, "needs_build": False}
              for root in ("web", "api")]
    explored = mock.Mock(return_value={"state": "ran", "apps": [{"root": "api", "state": "ready"}], "kept": 1, "gaps": []})
    with mock.patch.object(premap, "current", return_value={"starts": starts}), \
            mock.patch.object(app, "explore", explored):
        step(manifest, run_commands="none")
        offered = dynamic.offered_of(manifest)[dynamic.APP]
        assert [(one["kind"], one["root"], one["source"]) for one in offered] == [
            ("starts", "web", "project"), ("starts", "api", "project")]
        commands.choose(str(project.resolve()), [])  # the button pressed, nothing ticked
        result, seen, _asked = step(manifest, run_commands="chosen")
        assert explored.call_count == 0 and result["app"] == {"state": "ran", "apps": 0, "kept": 0}
        assert not [event for event in seen if event["analyzer"] == dynamic.APP and event["kind"] != "log"]
        commands.choose(str(project.resolve()), [offered[1]])
        step(manifest, run_commands="chosen")
    [call] = explored.call_args_list
    assert call.kwargs["picked"] == [offered[1]]


def test_the_base_plan_is_what_the_declarations_preselect_as_kept_items_and_only_a_declaration_moves_it(tmp_path):
    """`BASE`, written with the alternatives at every run of the step, `none` too: each slot's preselection of the
    project's declarations as the items of a plan of the model (`module_commands.item`), a declared test with the words
    of its FOUND fact. A test comes after the CI steps its job runs first (one with APT packages a packages item), a
    start that needs a build after the build `app.plan` runs; an image start and a CI stage are there too. Its
    revision stays when the person states a command, a build too, or chooses, and moves when a declaration does."""
    from daodan.core import commands, premap
    from daodan.core.delegated_tasks import module_commands
    from daodan.core.dynamic import app
    from daodan.core.dynamic.runner import STAGE_RUNNER
    project, manifest = write_project(tmp_path, {**FILES, **APP_FILES})
    static_store(manifest)
    job = ".github/workflows/ci.yml#jobs.test.steps"
    web = {"root": "web", "mode": "start", "runner": "npm", "argv": ["npm", "start"], "surface": "web", "port": None,
           "declared_in": "web/package.json#scripts.start", "needs_build": True}
    record = {
        "tests": [{"root": ".", "runner": "pytest", "argv": ["pytest", "tests"], "source": "ci",
                   "declared_in": f"{job}.2"},
                  {"root": ".", "runner": STAGE_RUNNER, "source": "ci", "declared_in": f"{job}.3",
                   "image": {"dockerfile": "Dockerfile", "target": "test"}}],
        "ci_steps": [{"declared_in": f"{job}.0", "cwd": ".", "run": ":", "packages": ["libpq-dev"],
                      "tests": f"{job}.2"},
                     {"declared_in": f"{job}.1", "cwd": ".", "run": "make setup", "tests": f"{job}.2"}],
        "starts": [web, {"root": "api", "mode": "image", "runner": "docker", "argv": None, "port": 8000,
                         "declared_in": "api/Dockerfile", "needs_build": False}],
        "builds": [{"root": "web", "mode": "build", "runner": "npm", "argv": ["npm", "run", "build"],
                    "declared_in": "web/package.json#scripts.build"}]}

    def based(given: dict) -> dict:
        with mock.patch.object(premap, "current", return_value=given):
            step(manifest, run_commands="none")  # nothing runs: a container would raise
        return dynamic.base_of(manifest)

    first = based(record)
    plan = first["plan"]
    assert all(module_commands.item(**one) == one for one in plan)  # the form and the id `check` gives a kept item
    assert [(one["type"], one["root"]) for one in plan] == [
        ("packages", "."), ("ci_step", "."), ("test", "."), ("test", "."), ("start", "api"), ("command", "web"),
        ("start", "web")]
    packages, setup, stage, tests, image, build, start = plan  # the tests by their content
    assert (packages["names"], packages["declared_in"]) == (["libpq-dev"], f"{job}.0")
    assert (setup["has"], setup["declared_in"]) == ("make setup", f"{job}.1")
    # a declared test has its FOUND fact's words, not the observer's: the item of a model's plan that names the fact
    facts = module_commands._found(record)
    assert [stage, tests] == [module_commands.item("test", ".", **{field: facts[key][field] for field in (
        "argv", "runner", "declared_in")}) for key in ("tests:1", "tests:0")]
    assert (tests["argv"], stage["runner"], stage["declared_in"]) == (["pytest", "tests"], STAGE_RUNNER, f"{job}.3")
    assert (image["argv"], image["mode"], image["port"], image["declared_in"]) == (
        None, "image", 8000, "api/Dockerfile")
    [planned] = [one for one in app.plan(record, picked=dynamic.offered_of(manifest)[dynamic.APP])["apps"]
                 if one["root"] == "web"]
    assert (build["argv"], build["declared_in"]) == (planned["build"]["argv"], planned["build"]["declared_in"])
    assert (start["argv"], start["needs_build"], "needs_build" in image) == (["npm", "start"], True, False)
    assert first["revision"] == module_commands.identity(plan) == based(record)["revision"]
    # what the person states or chooses is no declaration: their commands are offered, and the base stays
    key = str(project.resolve())
    commands.set(key, {"kind": "tests", "root": ".", "argv": ["pytest", "-x"]}, "user")
    commands.set(key, {"kind": "starts", "root": "web", "argv": ["npm", "run", "dev"]}, "user")
    commands.set(key, {"kind": "builds", "root": "web", "argv": ["npm", "run", "make"]}, "user")
    assert based(record) == first
    offered = dynamic.offered_of(manifest)
    assert {one["source"] for group in offered.values() for one in group} >= {"user"}
    commands.choose(key, [offered[dynamic.APP][0]])
    assert based(record) == first
    changed = based({**record, "starts": [{**web, "argv": ["npm", "run", "serve"]}, *record["starts"][1:]]})
    assert changed["revision"] != first["revision"]


def test_the_base_plan_reads_the_tests_by_their_content_whatever_order_a_stated_command_or_a_proposal_gives(tmp_path):
    """`offered` plans the person's and the model's group first, and their observer's plan gives the tool's other
    conventions of the folder too: the same runs in another order, which the base reads by content, so its revision
    stays. A convention says so in `why` and rests on nothing."""
    from daodan.core import commands
    from daodan.core.delegated_tasks import commands as box
    from daodan.core.dynamic import jvm
    files = ["build.gradle", "pom.xml", "gradlew", "src/test/java/FooTest.java"]
    read = {"src/test/java/FooTest.java": "import org.junit.Test;\nclass FooTest {}\n"}.get
    record = {"units": [{"kind": "gradle-project", "root": "."}, {"kind": "maven-module", "root": "."}]}

    def based(given: dict) -> dict:
        found = {jvm.NAME: dynamic.offered(jvm, given, files, read), dynamic.APP: [], dynamic.STAGES: []}
        return dynamic.base(given, found)

    first = based(record)
    assert [(one["runner"], one["why"], one["rests_on"]) for one in first["plan"]] == [
        ("gradlew", "the gradlew convention", None), ("mvn", "the mvn convention", None)]
    commands.set(str(tmp_path), {"kind": "tests", "root": ".", "argv": ["./gradlew", "test"], "runner": "gradlew"},
                 "user")
    stated = commands.merged(record, str(tmp_path))
    proposed = box.merged(record, {"state": "ran", "output": {"commands": [
        {"kind": "tests", "root": ".", "argv": ["./gradlew", "check"], "runner": "gradlew"}]}})
    for given in (stated, proposed):
        assert [one["runner"] for one in dynamic.offered(jvm, given, files, read)][1:] == ["mvn", "gradlew"]
        assert based(given) == first


def test_a_ci_step_is_in_the_base_plan_once_and_as_what_runs_of_it():
    """The pre-map links a job's step to each test it comes before: the step is one item. A step with APT packages
    is a packages item, and a ci_step too where its text runs more than the `:` left in place of the installation,
    as Kiri runs it."""
    from daodan.core.dynamic import python
    job = ".github/workflows/ci.yml#jobs.test.steps"
    record = {"units": [{"kind": "python-project", "root": "."}],
              "tests": [{"root": ".", "runner": "pytest", "argv": ["pytest", suite], "source": "ci",
                         "declared_in": f"{job}.{at}"} for at, suite in ((2, "unit"), (3, "integration"))],
              "ci_steps": [{"declared_in": f"{job}.{at}", "cwd": ".", "run": run, "tests": f"{job}.{test}", **more}
                           for at, run, more in ((0, ":\nmake db\n", {"packages": ["libpq-dev"]}),
                                                 (1, "make setup", {})) for test in (2, 3)]}
    found = {python.NAME: dynamic.offered(python, record, ["pyproject.toml"], lambda rel: ""), dynamic.APP: [],
             dynamic.STAGES: []}
    assert [(one["type"], one["names"] or one["has"] or one["argv"], one["declared_in"])
            for one in dynamic.base(record, found)["plan"]] == [
        ("packages", ["libpq-dev"], f"{job}.0"), ("ci_step", ":\nmake db\n", f"{job}.0"),
        ("ci_step", "make setup", f"{job}.1"), ("test", ["pytest", "unit"], f"{job}.2"),
        ("test", ["pytest", "integration"], f"{job}.3")]


def test_a_phase_of_the_modules_run_is_an_event_with_its_data_and_no_sentence_of_the_interface(tmp_path):
    """The core is independent of the interface: the run of the modules says each phase and its data on the bus,
    with a technical line as every other step's; the words a person reads are the App's (`viewer/app/notices.ts`)."""
    from daodan.core import premap
    from daodan.core.dynamic import app
    _project, manifest = write_project(tmp_path, APP_FILES)
    start = {"root": "web", "mode": "dev", "runner": "npm", "argv": ["npm", "run", "dev"], "surface": "web",
             "declared_in": "web/package.json#scripts.dev", "port": None, "needs_build": False}
    test = {"root": "web", "path": "web/package.json#scripts.test", "outcome": "passed"}

    def explored(*_args, report, **_options):
        report("prepare")
        report("test", **test)
        return {"state": "ran", "apps": [{"root": "web", "state": "ready"}], "kept": 1, "gaps": []}

    with mock.patch.object(premap, "current", return_value={"starts": [start]}), \
            mock.patch.object(app, "explore", explored):
        _result, seen, _asked = step(manifest)
    said = [(event["kind"], event["message"], event["data"]) for event in seen
            if event.get("analyzer") == dynamic.APP and event["data"].get("phase")]
    assert said == [("analyzer.started", "app: the plan of the starts in Kiri", {"phase": "planning"}),
                    ("log", "prepare", {"phase": "prepare"}),
                    ("log", "test web", {"phase": "test", **test})]


def test_the_union_says_what_was_observed_and_what_stayed_unobserved(case):
    played, manifest, _sites = case
    static_store(manifest, {("tests/test_lib.py", 10, "build"): APPLY})
    result, _seen, _asked = step(manifest, Container(played))
    seen = []
    bus = pipeline.events.Bus()
    bus.subscribe(seen.append)
    union = pipeline.AssembleGraph.run(pipeline.Context(manifest, bus))
    assert not gaps(seen, "not-observed")
    [said] = [event for event in seen if event["kind"] == "log"]
    python = result["languages"]["python"]
    assert said["message"] == f"python: {python['sites']} sites observed in a run, {python['closed']} holes closed"
    [files] = gaps(seen, "files-not-executed")
    assert files["files"] == ["scripts/idle.py"] and "scripts/idle.py" in files["detail"]
    [conflict] = gaps(seen, "observed-conflict")
    assert conflict["count"] == 1 and conflict["examples"][0]["site"] == "tests/test_lib.py:10 build"
    assert union["languages"]["python"]["coverage"]["observed"]["edges"] == python["edges"]
    assert seen[-1]["kind"] == "graph.ready"


def test_a_report_reads_what_the_dynamic_step_observed_from_the_run(case):
    """The final report's runtime coverage (`references/phase-7.md`): per language what the last analysis's
    dynamic step observed, the files its tests executed and did not, how each test run ended, and its gaps."""
    played, manifest, _sites = case
    static_store(manifest, {("tests/test_lib.py", 10, "build"): APPLY})
    manifest.with_name(pipeline.events.JOURNAL).unlink(missing_ok=True)
    assert pipeline.runtime(manifest)["state"] == "not-run"  # no analysis has observed anything yet
    result, _seen, _asked = step(manifest, Container(played))
    pipeline.AssembleGraph.run(pipeline.Context(manifest, pipeline.events.Bus(manifest.with_name(pipeline.events.JOURNAL))))
    said = pipeline.runtime(manifest)
    python, seen = result["languages"]["python"], said["languages"]["python"]
    assert said["state"] == "observed"
    assert (seen["sites"], seen["edges"], seen["closed"]) == (python["sites"], python["edges"], python["closed"])
    assert seen["resolver"] == RESOLVER and seen["files"]["executed"] > 0 and seen["files"]["not_executed"] == 1
    assert [(test["root"], test["runner"], test["state"]) for test in seen["tests"]] == [(".", "pytest", "ran")]
    assert sorted(gap["kind"] for gap in said["gaps"]) == ["files-not-executed", "observed-conflict"]
    assert all(gap["language"] == "python" for gap in said["gaps"])


def test_a_report_says_why_a_run_observed_nothing(case):
    _played, manifest, _sites = case
    static_store(manifest)
    manifest.with_name(pipeline.events.JOURNAL).unlink(missing_ok=True)
    refused = container.Gap("no container engine answers: neither docker nor podman", "start Docker or Podman")
    result, _seen, _asked = step(manifest, engine=refused)
    context = pipeline.Context(manifest, pipeline.events.Bus(manifest.with_name(pipeline.events.JOURNAL)))
    context.results["run_and_observe"] = result
    pipeline.AssembleGraph.run(context)
    said = pipeline.runtime(manifest)
    assert said["state"] == "none" and said["languages"] == {}
    [gap] = said["gaps"]
    assert gap["kind"] == "not-observed" and gap["language"] == "python" and refused.cause in gap["detail"]


def test_the_runtime_coverage_of_a_run_is_one_shell_command(tmp_path, capsys):
    import json
    from daodan.core import mcp_service
    (tmp_path / "src").mkdir()
    (tmp_path / "src/one.py").write_text("def answer():\n    return 7\n", encoding="utf-8")
    mcp_service.MapService(tmp_path).create_run("src", "r", engine=False)
    assert snapshot.cmd_runtime(SimpleNamespace(run_dir=str(tmp_path / ".daodan/map/runs/r"))) == 0
    assert json.loads(capsys.readouterr().out) == {"state": "not-run", "languages": {}, "gaps": []}


def fake(observed: dict, entry: str = "dynamic-fake-python") -> SimpleNamespace:
    """An observer of Python whose run returns `observed`, planned with one run."""
    planned = {"runs": [{"root": ".", "runner": "pytest"}], "gaps": []}
    return SimpleNamespace(NAME=entry, VERSION="1", LANGUAGES=("python",), external=observer.external,
                           plan=lambda record, files, read: planned,
                           observe=lambda project, given, out_dir, engine: observed)


@pytest.mark.parametrize("interrupted", ["timeout", "killed"])
def test_retry_only_the_interrupted_suite_and_keep_its_earlier_edges(tmp_path, interrupted):
    _, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    store = static_store(manifest)
    suites = [{"root": "first", "runner": "pytest"}, {"root": "second", "runner": "playwright"}]
    stub = fake({})
    stub.plan = lambda record, files, read: {"runs": suites, "gaps": []}
    calls = []
    def observe(project, planned, out_dir, engine):
        calls.append([run["root"] for run in planned["runs"]])
        states = ["ran", interrupted] if len(calls) == 1 else ["ran"]
        browser = {"status": "observed", "documents": 1, "observed": 2, "pending": 1}
        entries = [{**test, "state": state, **({"controls": browser} if test["runner"] == "playwright" else {})}
                   for test, state in zip(planned["runs"], states)]
        return {"state": "ran", "sites": [GET if len(calls) == 1 else PUT], "runs": entries[::-1], "gaps": []}
    stub.observe = observe
    with mock.patch.object(dynamic, "observers", return_value=[stub]):
        first, _, _ = step(manifest)
        completed, _, _ = step(manifest)
        hot, _, asked = step(manifest)
    assert calls == [["first", "second"], ["second"]]
    assert first["languages"]["python"]["edges"] == 1
    assert first["requested"] is True and first["outcome"] == "partial"
    assert [(run["root"], run["outcome"], run["state"]) for run in first["work"]] == [
        ("first", "total", "ran"), ("second", "none", interrupted)]
    assert completed["outcome"] == hot["outcome"] == "total"
    assert [run["reused"] for run in completed["work"]] == [True, False]
    assert [run["reused"] for run in hot["work"]] == [True, True]
    assert hot == {**completed, "work": hot["work"]} and not asked.called
    assert hot["languages"]["python"]["edges"] == 2
    assert hot["ui_controls"] == [{"root": "second", "status": "observed", "documents": 2, "observed": 4, "pending": 2}]
    with code_graph.Snapshot(manifest) as snap:
        _, binding, _ = rx.read_edge_store(store, snap.store)
    assert all(test["state"] == "ran" for test in binding["languages"]["python"]["coverage"]["observed"]["tests"])


def test_skipped_alternative_build_tool_is_reused_without_counting_another_test_run():
    from daodan.core.dynamic import execution_cache
    planned = [{"root": "jvm", "tool": tool} for tool in ("gradle", "maven")]
    tests = [None, None]
    receipt = {"root": "jvm", "runner": "maven", "tool": "maven", "state": "ran", "exit_code": 0}
    execution_cache.update_tests(tests, [0, 1], planned, {"runs": [receipt], "equivalent_completed": [0]})
    assert tests == [{"equivalent_completed": True}, receipt]
    assert all(execution_cache.finished(test) for test in tests)


def test_a_suite_that_ran_to_its_end_with_a_failing_test_is_finished_and_an_interrupted_one_is_not():
    """Only an interrupted run, or one a gap of the environment marked, runs again on the same snapshot: a suite
    with a failing test would fail again, an hour at a time, into a new `retry-N` folder."""
    from daodan.core.dynamic import execution_cache
    ran = {"root": ".", "runner": "pytest", "state": "ran", "exit_code": 1}
    assert execution_cache.finished(ran) and execution_cache.finished({**ran, "exit_code": 0})
    assert not execution_cache.finished({**ran, "retried": True})
    for state in ("timeout", "killed", "not_started"):
        assert not execution_cache.finished({**ran, "state": state}), state
    assert not execution_cache.finished(None)


@pytest.mark.parametrize("kind", ["service_unavailable", "ci_step_failed", "ci_step_not_run", "approval_required"])
def test_one_rule_says_a_run_failed_for_the_environment_is_not_reused_and_a_gap_of_its_plan_does_not_count(kind):
    """The owner's decision (28 November 2026, T3.B.36), for the observers and the app alike: the next analysis tries
    the run again; a gap its plan said is said again by the same plan, which the key covers."""
    from daodan.core.dynamic import execution_cache
    said, other = {"kind": kind, "detail": "the environment"}, {"kind": "explore_cap", "detail": "stopped"}
    assert not execution_cache.reusable([other, said]) and execution_cache.reusable([other])
    assert execution_cache.reusable([said, other], [said])
    tests = [{"root": ".", "runner": "pytest", "state": "ran", "exit_code": 0}, None]
    execution_cache.retried(tests, [0, 1], [said])
    assert not any(execution_cache.finished(test) for test in tests)


def test_a_finished_run_that_asked_for_hosts_nobody_answered_runs_again_at_the_next_analysis(tmp_path):
    """A run that went on without hosts the user has yet to answer (`approval_required`) is not reused: after the
    answer the next analysis runs it again, with what the first one observed (T3.B.36)."""
    _, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    asked = {"kind": "approval_required", "hosts": ["cdn.example.com"],
             "detail": "the step ran without hosts the user has not approved: cdn.example.com:443"}
    run = {"root": ".", "runner": "pytest", "state": "ran", "exit_code": 0}
    stub = fake({"state": "ran", "sites": [GET], "runs": [run], "gaps": [asked]})
    stub.observe = mock.Mock(wraps=stub.observe)
    with mock.patch.object(dynamic, "observers", return_value=[stub]):
        first, _, _ = step(manifest)
        again, _, cold = step(manifest)
    assert stub.observe.call_count == 2 and cold.called
    assert again["languages"]["python"]["edges"] == first["languages"]["python"]["edges"] == 1


def test_any_observer_s_finished_run_that_asked_for_hosts_nobody_answered_is_the_approval_gap_and_runs_again(tmp_path):
    """The container's run went on past a refusal and the tests ended (`done`): `container.run_in_container` gives no
    `approval_required` then, and the step gives it for whichever observer ran, from the hosts its runs within
    `container.beside` asked (`Said.asked`): here Daodan's Python observer, whose run is not reused (T3.B.36)."""
    from daodan.core import premap
    _, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    asked = [{"host": "files.example.com", "port": "443", "declared_in": []}]
    (tmp_path / "played").mkdir()
    played = Container(tmp_path / "played")

    def box(project, command, **given):  # `run_in_container` within `container.beside`: the hosts go to its `Said`
        done = played(project, command, **given)
        container.BESIDE.get()[3].asked.extend(asked)
        return {**done, "asked": asked}
    tests = [{"root": ".", "runner": "pytest", "declared_in": "pyproject.toml", "args": ["tests"]}]
    with mock.patch.object(premap, "current", return_value={"tests": tests}), \
            mock.patch.object(dynamic, "observers", return_value=[observer]):
        _result, seen, _asked = step(manifest, box)
        step(manifest, box)
    [gap] = gaps(seen, "approval_required")
    assert gap["hosts"] == ["files.example.com"] and "the step ran without" in gap["detail"]
    assert len(played.calls) == 2


def union(manifest: Path, result: dict) -> list[dict]:
    seen = []
    bus = pipeline.events.Bus()
    bus.subscribe(seen.append)
    context = pipeline.Context(manifest, bus)
    context.results["run_and_observe"] = result
    pipeline.AssembleGraph.run(context)
    return seen


@pytest.mark.parametrize("status", ["observed", "partial"])
def test_runtime_reports_browser_actions_even_when_no_call_edge_was_placed(tmp_path, status):
    _, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    controls = {"status": status, "documents": 1, "observed": 1, "pending": 0}
    run = {"root": ".", "runner": "playwright", "state": "ran", "controls": controls}
    ui_gaps = [{"kind": "ui_controls_partial", "path": ".", "detail": "document interrupted"}] if status == "partial" else []
    stub = fake({"state": "ran", "sites": [], "runs": [run], "gaps": ui_gaps})
    stub.observe = mock.Mock(wraps=stub.observe)
    with mock.patch.object(dynamic, "observers", return_value=[stub]):
        result, _, _ = step(manifest)
        warm, _, asked = step(manifest)
    assert warm == {**result, "work": warm["work"]} and not asked.called and stub.observe.call_count == 1
    assert result["languages"]["python"]["state"] == "not-observed"
    context = pipeline.Context(manifest, pipeline.events.Bus(manifest.with_name(pipeline.events.JOURNAL)))
    for analyzed in (result, warm):
        context.results["run_and_observe"] = analyzed
        pipeline.AssembleGraph.run(context)
        report = pipeline.runtime(manifest)
        assert report["state"] == "observed"
        assert report["ui_controls"] == [{"root": ".", **controls}]
        assert [gap for gap in report["gaps"] if gap["kind"].startswith("ui_controls_")] == ui_gaps


@pytest.mark.parametrize("changed", ["static_adapter", "browser_recorder"])
def test_a_completed_zero_edge_suite_runs_again_if_its_producer_changes(tmp_path, monkeypatch, changed):
    from daodan.core import engine_pass
    from daodan.core.dynamic import execution_cache
    _, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    run = {"root": ".", "runner": "playwright", "state": "ran", "exit_code": 0}
    stub = fake({"state": "ran", "sites": [], "runs": [run], "gaps": []})
    stub.__name__ = "daodan.core.dynamic.javascript"
    stub.observe = mock.Mock(wraps=stub.observe)
    with mock.patch.object(dynamic, "observers", return_value=[stub]):
        first, _, _ = step(manifest)
        assert first["languages"]["python"]["state"] == "not-observed"
        _, _, warm = step(manifest)
        assert not warm.called and stub.observe.call_count == 1
        if changed == "static_adapter":
            monkeypatch.setattr(engine_pass, "adapter_fingerprint", lambda name: f"new-{name}")
            static_store(manifest)
        else:
            read = Path.read_bytes
            monkeypatch.setattr(Path, "read_bytes", lambda path: read(path) + (
                b"// updated DOM reader" if path.name == "control_coverage.js" else b""))
            execution_cache.recorder_fingerprint.cache_clear()
        try:
            again, _, cold = step(manifest)
            _, _, warm = step(manifest)
            assert again == {**first, "work": again["work"]} and cold.called and not warm.called and stub.observe.call_count == 2
        finally:
            execution_cache.recorder_fingerprint.cache_clear()


@pytest.mark.parametrize("program", ["callgrind.py", "callgrind_run.py", "callgrind_sites.py"])
def test_a_change_of_what_native_code_is_recorded_with_records_it_again(monkeypatch, program):
    """`callgrind_run.py` says which failure is the recorder's: an outcome kept by an earlier rule is not one of the new."""
    from daodan.core.dynamic import execution_cache
    read = Path.read_bytes
    names = ("daodan.core.dynamic.rust", "daodan.core.dynamic.clang")
    try:
        before = [execution_cache.recorder_fingerprint(name) for name in names]
        execution_cache.recorder_fingerprint.cache_clear()
        monkeypatch.setattr(Path, "read_bytes", lambda path: read(path) + (b"# another rule" if path.name == program else b""))
        after = [execution_cache.recorder_fingerprint(name) for name in names]
    finally:
        execution_cache.recorder_fingerprint.cache_clear()
    assert all(old != new for old, new in zip(before, after))


def test_one_successful_suite_is_reused_with_evidence_in_only_one_of_its_languages(tmp_path):
    _, manifest = write_project(tmp_path, {"lib.py": BOX_LIB, "ui.js": "export const label = 1;\n"})
    store = static_store(manifest)
    with code_graph.Snapshot(manifest) as snap:
        edges, binding, _ = rx.read_edge_store(store, snap.store)
        binding["languages"]["javascript"] = {"engine": "fixture@1", "state": "fresh", "coverage": {}}
        rx.write_edge_store(store, edges, binding, rx.read_edge_holes(store))
    run = {"root": ".", "runner": "pytest", "state": "ran", "exit_code": 0}
    stub = fake({"state": "ran", "sites": [GET], "runs": [run], "gaps": []})
    stub.LANGUAGES = ("python", "javascript")
    stub.observe = mock.Mock(wraps=stub.observe)
    with mock.patch.object(dynamic, "observers", return_value=[stub]):
        cold, _, _ = step(manifest)
        hot, _, asked = step(manifest)
    assert cold == {**hot, "work": cold["work"]} and stub.observe.call_count == 1 and not asked.called
    assert hot["languages"]["javascript"]["state"] == "not-observed"
    assert hot["languages"]["python"]["edges"] == 1
    for analyzed in (cold, hot):
        context = pipeline.Context(manifest, pipeline.events.Bus(manifest.with_name(pipeline.events.JOURNAL)))
        context.results["run_and_observe"] = analyzed
        pipeline.AssembleGraph.run(context)
        report = pipeline.runtime(manifest)
        assert report["state"] == "observed" and report["languages"]["python"]["edges"] == 1


@pytest.mark.parametrize("runs, broken", [
    ([{"root": ".", "argv": ["go", "test", "./..."], "exit_code": 0}], "runner, state"),
    ([{"root": ".", "runner": "go test", "state": "done"}], "done")])
def test_an_observer_result_that_breaks_the_contract_is_a_gap_naming_the_observer(tmp_path, runs, broken):
    _project, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    out = static_store(manifest)
    observed = {"state": "ran", "sites": [], "runs": runs, "gaps": []}
    with mock.patch.object(dynamic, "observers", return_value=[fake(observed)]):
        result, seen, _asked = step(manifest)
    [gap] = gaps(seen, "observer-malformed")
    assert broken in gap["detail"] and "dynamic-fake-python" in gap["detail"]
    [event] = [event for event in seen if event["kind"] == "analyzer.finished"]
    assert event["level"] == "error" and event["analyzer"] == "dynamic-fake-python" and event["data"]["remedy"]
    assert result["languages"]["python"]["state"] == "failed"
    with code_graph.Snapshot(manifest) as snap:
        edges, _binding, _reason = rx.read_edge_store(out, snap.store)
    assert not [edge for edge in edges if edge["confidence"] == "observed"]
    assert union(manifest, result)[-1]["kind"] == "graph.ready"


def test_a_malformed_plan_fails_only_that_observer_before_execution(tmp_path):
    _, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    broken = fake({})
    broken.plan = lambda *args: {"runs": [{"root": "."}], "gaps": []}
    broken.observe = mock.Mock(side_effect=AssertionError("unexpected execution"))
    with mock.patch.object(dynamic, "observers", return_value=[broken]):
        result, seen, _ = step(manifest)
    broken.observe.assert_not_called()
    assert result["languages"]["python"]["state"] == "failed"
    assert "invalid observation runs" in gaps(seen, "observer-failed")[0]["detail"]


@pytest.mark.parametrize("count", [2, 100])
def test_pressed_controls_share_one_snapshot_scan_without_sharing_destinations(tmp_path, count):
    from daodan.core.dynamic import app

    _, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    controls = [{"state": "pressed", "server_sites": [GET if i % 2 else PUT]} for i in range(count)]
    queries = []
    with code_graph.Snapshot(manifest) as snapshot:
        snapshot.connection.set_trace_callback(queries.append)
        with mock.patch.object(code_graph, "Snapshot", return_value=nullcontext(snapshot)):
            app._join_control_calls(manifest, [{"controls": controls}], "pyproject.toml", "python")
    assert sum("SELECT id, caller FROM sem_references" in query for query in queries) == 1
    assert sum("FROM sem_references r JOIN sem_coverage" in query for query in queries) == 1
    for i, control in enumerate(controls):
        [edge] = control["joined"]
        assert edge["callee_name"] == ("lib.py::get" if i % 2 else "lib.py::put")


def test_node_controls_join_each_language_once_and_keep_different_ends_at_the_same_position(tmp_path):
    from daodan.core.dynamic import app

    source = "function first() {}\nfunction second() {}\nfunction use(fn) { fn(); }\n"
    _, manifest = write_project(tmp_path, {"a.js": source, "b.ts": source})
    controls, expected = [], []
    for i in range(100):
        rel = ("a.js", "b.ts")[i % 2]
        line = i // 2 % 2
        name = ("first", "second")[line]
        end = {**frame(name, line), "file": rel}
        site = {"file": rel, "line": 2, "column": 19, "name": "fn", "callees": [end]}
        controls.append({"state": "pressed", "server_sites": [site]})
        expected.append(f"{rel}::{name}")
    queries = []
    with code_graph.Snapshot(manifest) as snapshot:
        snapshot.connection.set_trace_callback(queries.append)
        with mock.patch.object(code_graph, "Snapshot", return_value=nullcontext(snapshot)):
            app._join_control_calls(manifest, [{"controls": controls}], "package.json", "node")
    assert sum("SELECT id, caller FROM sem_references" in query for query in queries) == 1
    assert sum("FROM sem_references r JOIN sem_coverage" in query for query in queries) == 2
    assert [[edge["callee_name"] for edge in control["joined"]] for control in controls] == [[name] for name in expected]


def test_one_failed_plan_and_one_observed_language_are_partial(tmp_path):
    _, manifest = write_project(tmp_path, {"lib.py": BOX_LIB, "ui.js": "export const label = 1;\n"})
    store = static_store(manifest)
    with code_graph.Snapshot(manifest) as snap:
        edges, binding, _ = rx.read_edge_store(store, snap.store)
        binding["languages"]["javascript"] = {"engine": "fixture@1", "state": "fresh", "coverage": {}}
        rx.write_edge_store(store, edges, binding, rx.read_edge_holes(store))
    good = fake({"state": "ran", "sites": [GET], "runs": [
        {"root": ".", "runner": "pytest", "state": "ran", "exit_code": 0}], "gaps": []})
    broken = fake({}, "dynamic-fake-javascript")
    broken.LANGUAGES = ("javascript",)
    broken.plan = lambda *args: {"runs": [{}], "gaps": []}
    with mock.patch.object(dynamic, "observers", return_value=[good, broken]):
        result, seen, _ = step(manifest)
    assert result["outcome"] == "partial"
    assert result["languages"]["python"]["state"] == "observed"
    assert result["languages"]["javascript"]["state"] == "failed"
    assert {"analyzer": broken.NAME, "root": ".", "state": "not_planned", "outcome": "none"} in result["work"]
    assert gaps(seen, "observer-failed")
    views = {}
    pipeline.RunAndObserve.checked(result, views=views)
    state, outputs = views["run_and_observe"]
    assert state == "partial" and outputs["observed"] == {"languages": 1}


def test_an_observer_that_raises_is_a_failed_language_with_its_cause_and_the_other_observers_run(tmp_path):
    _, manifest = write_project(tmp_path, {"lib.py": BOX_LIB, "ui.js": "export const label = 1;\n"})
    store = static_store(manifest)
    with code_graph.Snapshot(manifest) as snap:
        edges, binding, _ = rx.read_edge_store(store, snap.store)
        binding["languages"]["javascript"] = {"engine": "fixture@1", "state": "fresh", "coverage": {}}
        rx.write_edge_store(store, edges, binding, rx.read_edge_holes(store))
    broken = fake({})
    broken.observe = mock.Mock(side_effect=RuntimeError("the recorder's file is not what it wrote"))
    other = fake({"state": "ran", "sites": [], "runs": [{"root": ".", "runner": "pytest", "state": "ran"}],
                  "gaps": []}, "dynamic-fake-javascript")
    other.LANGUAGES = ("javascript",)
    other.observe = mock.Mock(wraps=other.observe)
    with mock.patch.object(dynamic, "observers", return_value=[broken, other]):
        result, seen, _asked = step(manifest)
    assert broken.observe.call_count == other.observe.call_count == 1
    [gap] = gaps(seen, "observer-failed")
    assert "dynamic-fake-python" in gap["detail"] and "RuntimeError: the recorder's file" in gap["detail"]
    assert result["languages"]["python"]["state"] == "failed"
    assert "RuntimeError" in result["languages"]["python"]["reason"]
    assert result["languages"]["javascript"]["state"] == "not-observed"


def test_the_union_ends_the_run_whatever_one_language_holds(tmp_path):
    """A store an older observer wrote, with a test entry that names no state: the union says it and goes on."""
    _project, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    out = static_store(manifest)
    with code_graph.Snapshot(manifest) as snap:
        code_graph.write_observed(snap, out, "python", [], {"resolver": "old@1", "tests": [{"root": "."}]})
    seen = union(manifest, {"languages": {}})
    [said] = [event for event in seen if event["kind"] == "gap" and event["step"] == "assemble_graph"
              and event["data"]["gap"]["kind"] == "unreadable-language-report"]
    assert said["data"]["language"] == "python" and "KeyError" in said["data"]["gap"]["detail"]
    assert seen[-1]["kind"] == "graph.ready" and seen[-1]["data"]["assembly"]["state"] == "partial"


@pytest.mark.parametrize("observed, state, why", [
    ({"state": "ran", "sites": [], "runs": [], "gaps": [{"kind": "recorder_failed", "detail": "no rewrite"}]},
     "not-run", "no rewrite"),
    ({"state": "ran", "sites": [], "gaps": [{"kind": "tests_not_started", "detail": "npm test: exit 1"}],
      "runs": [{"root": ".", "runner": "npm test", "state": "not_started"}]}, "not-run", "npm test: exit 1"),
    ({"state": "ran", "sites": [], "gaps": [], "runs": [{"root": ".", "runner": "cargo test", "state": "ran"}]},
     "not-observed", "no call")])
def test_a_run_that_ran_no_test_or_recorded_nothing_is_not_observed(tmp_path, observed, state, why):
    """Nothing is kept of it, so the next analysis tries again; the union says the graph is static, and why."""
    _project, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    out = static_store(manifest)
    with mock.patch.object(dynamic, "observers", return_value=[fake(observed)]):
        result, seen, _asked = step(manifest)
    python = result["languages"]["python"]
    assert python["state"] == state and why in python["reason"]
    with code_graph.Snapshot(manifest) as snap:
        _edges, binding, _reason = rx.read_edge_store(out, snap.store)
    assert "observed" not in binding["languages"]["python"]["coverage"]
    [gap] = gaps(union(manifest, result), "not-observed")
    assert why in gap["detail"]


@pytest.mark.parametrize("sites, said", [
    ([], "made no call from a python file of the project; the files with calls, which no test executed: lib.py"),
    ([{**GET, "file": "venv/lib/python3.13/site-packages/lib.py"}],
     "the recorder saw calls in 1 files the snapshot does not hold: venv/lib/python3.13/site-packages/lib.py"),
    ([{**GET, "line": 0, "column": 0, "name": "", "role": "ClassDef"}],
     "saw 1 call sites in python files, none at a reference of the static graph (ClassDef 1)")])
def test_a_run_that_placed_nothing_says_what_its_recorder_saw(tmp_path, sites, said):
    """Tests that call nothing of the project (an import and an assert) leave nothing to place: the reason says
    so, with the files with calls that no test executed, apart from a recorder that saw calls in files the snapshot
    does not hold or at no reference."""
    _project, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    observed = {"state": "ran", "sites": sites, "gaps": [], "runs": [{"root": ".", "runner": "pytest", "state": "ran"}]}
    with mock.patch.object(dynamic, "observers", return_value=[fake(observed)]):
        result, _seen, _asked = step(manifest)
    python = result["languages"]["python"]
    assert python["state"] == "not-observed" and said in python["reason"]


def test_every_observer_reaches_the_hosts_the_project_declares_and_one_that_did_not_answer_is_a_gap(tmp_path):
    """The step gives each plan the hosts the project declares for its dependencies (`preparation.declared`,
    which the observer's preparation reaches), and turns a failed restore whose words name one it could not reach
    into a gap naming the host and the files that declare it, whichever observer ran."""
    _project, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    declared = {"hosts": ("pypi.corp.example",), "where": {"pypi.corp.example": ["requirements.txt"]}}
    failed = {"kind": "restore_failed", "manager": "pip", "path": ".",
              "detail": "error: Request failed | Caused by: Failed to fetch: `https://pypi.corp.example/a/` | "
                        "Caused by: dns error"}
    planned = []
    observed = {"state": "ran", "sites": [], "gaps": [failed],
                "runs": [{"root": ".", "runner": "pytest", "state": "ran"}]}
    module = fake(observed)
    module.observe = lambda project, given, out_dir, engine: planned.append(given) or observed
    from daodan.core import egress
    egress.respond("pypi.corp.example", str(Path(_project).resolve()), "once")  # approved for this analysis
    with mock.patch.object(dynamic, "observers", return_value=[module]), \
            mock.patch("daodan.core.preparation.declared", return_value=declared):
        _result, seen, _asked = step(manifest)
    assert planned[0]["declared"] == declared
    assert egress.WHERE[str(Path(_project).resolve())] == declared["where"]  # the requests of its runs name the files
    [gap] = gaps(seen, "host_unreachable")
    assert gap["host"] == "pypi.corp.example" and gap["declared_in"] == ["requirements.txt"]


def test_a_declared_host_nobody_decided_stops_the_observer_and_after_the_answer_it_runs(tmp_path, monkeypatch):
    """The preventive request: the observer does not start and the step says `approval_required`, naming the file that
    declares the host; the host waits in `egress.pending`; the same step, run again after the answer, observes."""
    from daodan.core import egress
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    monkeypatch.setattr(egress.socket, "getaddrinfo", lambda host, *_, **__: [(0, 0, 0, "", ("93.184.216.34", 0))])
    project, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    key = str(Path(project).resolve())
    declared = {"hosts": ("pypi.corp.example",), "where": {"pypi.corp.example": ["requirements.txt"]}}
    observed = {"state": "ran", "sites": [], "gaps": [], "runs": [{"root": ".", "runner": "pytest", "state": "ran"}]}
    started = []
    module = fake(observed)
    module.observe = lambda project, given, out_dir, engine: started.append(given) or observed
    with mock.patch.object(dynamic, "observers", return_value=[module]), \
            mock.patch("daodan.core.preparation.declared", return_value=declared):
        _result, seen, _asked = step(manifest)
        assert started == []
        [gap] = gaps(seen, "approval_required")
        assert gap["hosts"] == ["pypi.corp.example"] and "did not start" in gap["detail"]
        assert "pypi.corp.example:443 (declared in requirements.txt)" in gap["detail"]
        [request] = egress.pending(key)
        assert (request["host"], request["declared_in"]) == ("pypi.corp.example", ["requirements.txt"])
        egress.respond("pypi.corp.example", key, "once")
        step(manifest)
    assert len(started) == 1 and egress.pending(key) == []


@pytest.mark.parametrize("exit_code, seconds, state", [
    (124, None, "timeout"), (124, 3600, "timeout"),  # `timeout`'s own exit
    (137, 3630, "timeout"),  # the interrupt was not enough: killed after the limit
    (137, 41, "killed"),  # killed before the limit: the container's memory limit, most often
    (137, None, "killed"),  # an observer with no seconds cannot say the limit was reached
    (0, 12, None), (1, 12, None), (None, None, None),
])
def test_one_rule_says_how_a_stopped_run_ended_for_every_observer(exit_code, seconds, state):
    """Every observer reads a tests' exit code the same way: none has a rule of its own for 124 and 137."""
    assert dynamic.stopped(exit_code, seconds, 3600) == state
    import inspect
    for module in dynamic.observers():
        assert "137" not in inspect.getsource(module), module.NAME


def go_record(*tests: dict) -> dict:
    """A pre-map of three Go modules, each with a test file, and `tests` its entries."""
    return {"units": [{"kind": "go-module", "root": root} for root in (".", "lib", "svc")], "tests": list(tests)}


GO_FILES = ["main_test.go", "lib/lib_test.go", "svc/svc_test.go"]
USER = {"root": "svc", "runner": "go test", "argv": ["go", "test", "./pkg/..."], "declared_in": "project.daodan",
        "by": "user", "grade": "confermato", "proposed_by": "assistant"}
ASSISTANT = {"root": "lib", "runner": "go test", "argv": ["go", "test", "-count=1", "./..."],
             "declared_in": "project.daodan", "by": "assistant", "grade": "proposto"}
CI = {"root": "", "runner": "go test", "argv": ["go", "test", "-race", "./..."],
      "declared_in": ".github/workflows/ci.yml#jobs.test.steps.2", "source": "ci"}
PROJECT = {"root": "svc", "runner": "go test", "argv": ["go", "test", "-short", "./..."], "declared_in": "Makefile#test"}


def test_every_command_of_a_slot_is_an_alternative_with_its_source_and_a_record_with_none_costs_one_plan():
    """One `plan` per source of the record's `tests` and one for the tool's convention: each run they make is an
    alternative of its slot, once, with where it comes from and, for a stated command, who stated it."""
    from daodan.core.dynamic import go
    module = SimpleNamespace(plan=mock.Mock(wraps=go.plan))
    found = dynamic.offered(module, go_record(USER, ASSISTANT, CI, PROJECT), GO_FILES, lambda rel: "")
    assert module.plan.call_count == len(dynamic.SOURCES)
    assert [(one["root"], one["source"], one["declared_in"], one["argv"]) for one in found] == [
        (".", "convention", None, go.ARGV), ("lib", "convention", None, go.ARGV),
        ("svc", "user", "project.daodan", USER["argv"]), ("lib", "assistant", "project.daodan", ASSISTANT["argv"]),
        ("svc", "convention", None, go.ARGV), (".", "ci", CI["declared_in"], CI["argv"]),
        ("svc", "project", "Makefile#test", PROJECT["argv"])]
    assert {one["kind"] for one in found} == {"tests"} and {one["runner"] for one in found} == {go.RUNNER}
    assert [{key: one[key] for key in ("by", "grade", "proposed_by") if key in one} for one in found
            if one["source"] in ("user", "assistant")] == [
        {"by": "user", "grade": "confermato", "proposed_by": "assistant"}, {"by": "assistant", "grade": "proposto"}]
    assert all({"by", "grade"}.isdisjoint(one) for one in found if one["source"] not in ("user", "assistant"))
    module.plan.reset_mock()
    alone = dynamic.offered(module, go_record(), GO_FILES, lambda rel: "")
    assert module.plan.call_count == 1
    assert [(one["root"], one["source"]) for one in alone] == [(".", "convention"), ("lib", "convention"),
                                                              ("svc", "convention")]


def test_each_slot_arrives_with_the_user_s_then_the_ci_s_then_the_project_s_then_the_convention_never_a_proposto():
    """The preselection: per slot the first by `SOURCES` that is not the assistant's proposal; per folder, a start's
    `start` script before its `dev` one."""
    from daodan.core.dynamic import go
    found = dynamic.offered(go, go_record(USER, ASSISTANT, CI, PROJECT), GO_FILES, lambda rel: "")
    assert sorted((one["root"], one["source"]) for one in dynamic.preselected(found)) == [
        (".", "ci"), ("lib", "convention"), ("svc", "user")]
    assert [one["source"] for one in dynamic.preselected([one for one in found if one["source"] != "user"])
            if one["root"] == "svc"] == ["project"]
    web = {"kind": "starts", "root": "web", "runner": "npm", "declared_in": "web/package.json#scripts.dev",
           "argv": ["npm", "run", "dev"], "source": "project", "mode": "dev"}
    starts = [web, {**web, "argv": ["npm", "run", "start"], "declared_in": "web/package.json#scripts.start",
                    "mode": "start"},
              {**web, "argv": ["npm", "run", "serve"], "declared_in": "project.daodan", "mode": "start",
               "source": "assistant", "by": "assistant", "grade": "proposto"}]
    assert [one["argv"] for one in dynamic.preselected(starts)] == [["npm", "run", "start"]]
    assert dynamic.preselected(starts[2:]) == []


def test_a_slot_is_the_folder_as_the_pre_map_names_it_and_the_runner_or_the_build_tool():
    assert dynamic.slot({"root": "", "tool": "gradle", "argv": ["gradle"]}) == (".", "gradle")
    assert dynamic.slot({"root": ".", "runner": "pytest"}) == dynamic.slot({"root": "./", "runner": "pytest"})
    assert dynamic.slot({"root": "./svc/", "runner": "go test"}) == ("svc", "go test")
    assert [dynamic.source(entry) for entry in (USER, ASSISTANT, CI, PROJECT, {"root": "", "tool": "maven"})] == [
        "user", "assistant", "ci", "project", "convention"]


def chooser(tmp_path: Path) -> tuple[Path, str, SimpleNamespace, list]:
    """A project whose Go modules `.`, `lib` and `svc` each hold tests (`GO_FILES`), and an observer of its Python
    graph that plans them as the Go observer does and runs, finished, what it is given (`ran`, per container run)."""
    from daodan.core.dynamic import go
    project, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    ran: list = []
    stub = fake({})
    stub.plan = lambda record, files, read: go.plan(record, GO_FILES, read)

    def observe(project, planned, out_dir, engine):
        ran.append(sorted((run["root"], tuple(run["argv"])) for run in planned["runs"]))
        return {"state": "ran", "sites": [], "gaps": [],
                "runs": [{**run, "state": "ran", "exit_code": 0} for run in planned["runs"]]}
    stub.observe = observe
    return manifest, str(project.resolve()), stub, ran


def test_selecting_a_matrix_variant_runs_only_those_arguments_at_the_shared_location(tmp_path):
    from daodan.core import commands, premap
    from daodan.core.dynamic import rust

    manifest, project, stub, ran = chooser(tmp_path)
    member = {**CI, "root": "cart", "runner": "cargo test"}
    variants = [["cargo", "test", "--all-features"], ["cargo", "test", "--no-default-features"]]
    record = {"units": [{"kind": "cargo-crate", "root": "cart"}],
              "workspace": [{"tool": "cargo", "root": ".", "members": ["cart"]}],
              "tests": [{**member, "argv": argv} for argv in variants]}
    stub.plan = lambda given, files, read: rust.plan(given, ["cart/tests/items.rs"], read)
    with mock.patch.object(premap, "current", return_value=record), \
            mock.patch.object(dynamic, "observers", return_value=[stub]):
        step(manifest, run_commands="none")
        options = dynamic.offered_of(manifest)[stub.NAME]
        first, second = [one for one in options if one["source"] == "ci"]
        commands.choose(project, [second])
        step(manifest, run_commands="chosen")
        commands.choose(project, [first])
        step(manifest, run_commands="chosen")
    assert ran == [[("cart", tuple(variants[1]))], [("cart", tuple(variants[0]))]]
    [gap] = dynamic.unplanned([second], {"runs": [first], "gaps": []})
    assert gap["kind"] == "not_planned"


def test_yes_includes_every_suite_even_with_an_override_and_never_approves_a_proposal_implicitly(tmp_path):
    from daodan.core import commands, premap
    manifest, project, stub, ran = chooser(tmp_path)
    with mock.patch.object(premap, "current", return_value=go_record(CI, PROJECT, ASSISTANT)), \
            mock.patch.object(dynamic, "observers", return_value=[stub]):
        step(manifest, run_commands="none")
        offered = dynamic.offered_of(manifest)
        override = next(one for one in offered[stub.NAME] if one["root"] == "." and one["source"] == "convention")
        choices = dynamic.all_commands(offered, [override])
        assert sorted((one["root"], one["source"]) for one in choices) == [
            (".", "convention"), ("lib", "convention"), ("svc", "project")]
        commands.choose(project, choices)
        result, _, _ = step(manifest, run_commands="chosen")
        assert result["requested"] is True and result["outcome"] == "total"
        assert len(result["work"]) == 3 and [root for root, argv in ran[0]] == [".", "lib", "svc"]
        assert all("argv" not in run for run in result["work"])


@pytest.mark.parametrize("mode", ["chosen", "preselected"])
def test_yes_keeps_two_independent_scripts_of_the_same_runner_in_one_folder(tmp_path, mode):
    from daodan.core import commands, premap
    from daodan.core.dynamic import javascript
    from daodan.core.pipeline import plan

    project, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    paths = ["package.json#scripts.test", "package.json#scripts.frontend:test"]
    record = {"tests": [{"root": ".", "runner": "jest", "declared_in": path} for path in paths]}
    stub = fake({})
    stub.plan = javascript.plan
    stub.observe = mock.Mock(side_effect=lambda root, batch, out, engine: {
        "state": "ran", "sites": [], "gaps": [], "runs": [{**run, "state": "ran"} for run in batch["runs"]]})
    with mock.patch.object(premap, "current", return_value=record), \
            mock.patch.object(dynamic, "observers", return_value=[stub]):
        step(manifest, run_commands="none")
        offered = dynamic.offered_of(manifest)
        shown = plan._alternatives(offered[stub.NAME], [], None)
        assert [one.get("suite") for one in shown] == [None, paths[1]]
        assert all(one["preselected"] for one in shown)
        if mode == "chosen":
            commands.choose(str(project.resolve()), dynamic.all_commands(offered, shown))
        result, _, _ = step(manifest, run_commands=mode)
        again, _, _ = step(manifest, run_commands=mode)
    assert [test["declared_in"] for test in stub.observe.call_args.args[1]["runs"]] == paths
    assert [test["declared_in"] for test in result["work"]] == paths
    assert result["outcome"] == "total" and stub.observe.call_count == 1
    assert all(test["reused"] for test in again["work"])


def test_suites_that_ask_different_pythons_are_all_offered_and_each_runs_in_a_container_with_its_own(tmp_path):
    from daodan.core import commands, premap
    from daodan.core.dynamic import python

    project, manifest = write_project(tmp_path, {f"{root}/{name}": text for root in "abc" for name, text in (
        ("requirements.txt", "pytest\n"), ("lib.py", "def f():\n    return 1\n"))})
    static_store(manifest)
    record = {"tests": [{"root": root, "runner": "pytest", "declared_in": f"{root}/requirements.txt"} for root in "abc"],
              "toolchains": [{"tool": "python", "version": version, "declared_in": f"{root}/.python-version"}
                             for root, version in (("a", "3.12"), ("b", "3.13"), ("c", "3.13"))]}
    def observe(root, batch, out, engine):
        container.phase_listener()("execute", None)
        return {"state": "ran", "sites": [], "gaps": [], "runs": [{**run, "state": "ran"} for run in batch["runs"]]}

    stub = fake({})
    stub.plan = python.plan
    stub.observe = mock.Mock(side_effect=observe)
    with mock.patch.object(premap, "current", return_value=record), \
            mock.patch.object(dynamic, "observers", return_value=[stub]):
        step(manifest, run_commands="none")
        offered = dynamic.offered_of(manifest)
        assert [one["root"] for one in offered[stub.NAME]] == ["a", "b", "c"]
        commands.choose(str(project.resolve()), dynamic.all_commands(offered, offered[stub.NAME]))
        result, seen, _ = step(manifest, run_commands="chosen")
    assert result["outcome"] == "total"
    # The step's own count before each container: until the second one opens a phase, nothing says that the first one works.
    said = [event["data"] for event in seen if event["kind"] == "progress" and event.get("analyzer") == stub.NAME]
    assert [data.get("phase") or data["within"] for data in said] == [
        "plan", "tests", {"phase": "execute"}, "tests", {"phase": "execute"}, "join"]
    assert [[(run["root"], [item["version"] for item in run.get("toolchains", ())]) for run in call.args[1]["runs"]]
            for call in stub.observe.call_args_list] == [[("a", ["3.12"])], [("b", ["3.13"]), ("c", ["3.13"])]]


def test_independent_suites_share_neither_custom_values_nor_ci_choices(tmp_path, monkeypatch):
    import json
    from daodan.core import commands
    from daodan.core.pipeline import plan

    monkeypatch.setattr(commands, "shared_cache_dir", lambda: tmp_path / "cache")
    project = str(tmp_path.resolve())
    paths = ["package.json#scripts.test", "package.json#scripts.frontend:test"]
    offers = [{"kind": "tests", "root": ".", "runner": "jest", "source": "project",
               "declared_in": path, "argv": None} for path in paths]
    record = {"ci_steps": [{"declared_in": "ci.yml#seed", "tests": paths[1], "cwd": ".", "run": "echo seed"}]}
    choices = [{**one, "env": {"TOKEN": "user"}, "ci_steps": ["ci.yml#seed"] if i else []}
               for i, one in enumerate(offers)]
    shown = plan._alternatives(offers, [], choices)
    values = commands.set_env_values(project, [{**one, "values": {"TOKEN": f"private-{i}"}}
                                               for i, one in enumerate(shown)])
    listed = plan._listed(shown, choices, {"project": project, "user_values": values, "record": record,
                                            "gaps": [], "examples": {}, "tracked": {}})
    assert [bundle.get("suite") for bundle in listed["variables"]] == [None, paths[1]]
    assert "private-" not in json.dumps(listed)
    for i, one in enumerate(shown):
        context, _ = dynamic._test_context(record, tmp_path, one, choices, values, {}, one.get("suite"))
        assert context["secret_env"] == {"TOKEN": f"private-{i}"}
        assert [row["declared_in"] for row in context["steps"]] == choices[i]["ci_steps"]


def test_the_step_offers_every_alternative_and_runs_only_the_chosen_slots_reusing_what_ran(tmp_path):
    """Planned always, run only what is chosen: nothing chosen runs nothing; one slot runs it alone; a second slot
    chosen later runs only itself, the first's finished run reused; a slot left out reuses too; a slot switched to
    another alternative changes the plan, and its observer's picked runs run again."""
    from daodan.core import commands
    from daodan.core import premap
    from daodan.core.dynamic import go
    manifest, project, stub, ran = chooser(tmp_path)
    with mock.patch.object(premap, "current", return_value=go_record(CI, PROJECT)), \
            mock.patch.object(dynamic, "observers", return_value=[stub]):
        off, seen, _asked = step(manifest, run_commands="none")
        assert off["skipped"] and seen == [] and ran == []  # planned, with nothing said and nothing run
        offered = {(one["root"], one["source"]): one for one in dynamic.offered_of(manifest)[stub.NAME]}
        assert sorted(offered) == [(".", "ci"), (".", "convention"), ("lib", "convention"), ("svc", "convention"),
                                   ("svc", "project")]
        commands.choose(project, [])  # the button pressed, nothing ticked
        result, seen, asked = step(manifest, run_commands="chosen")
        assert ran == [] and asked.call_count == 0 and result["languages"]["python"]["state"] == "not-run"
        assert not [event for event in seen if event["analyzer"] == stub.NAME
                    and event["kind"] in ("analyzer.started", "analyzer.finished", "gap")]  # a quiet note alone
        commands.choose(project, [offered["svc", "project"]])
        step(manifest, run_commands="chosen")
        assert ran == [[("svc", tuple(PROJECT["argv"]))]]
        commands.choose(project, [offered["svc", "project"], offered[".", "ci"]])
        step(manifest, run_commands="chosen")
        assert ran[1:] == [[(".", tuple(CI["argv"]))]]
        commands.choose(project, [offered["svc", "project"]])
        _result, _seen, asked = step(manifest, run_commands="chosen")
        assert len(ran) == 2 and asked.call_count == 0
        commands.choose(project, [offered["svc", "convention"], offered[".", "ci"]])
        step(manifest, run_commands="chosen")
        assert ran[2:] == [[(".", tuple(CI["argv"])), ("svc", tuple(go.ARGV))]]
        assert dynamic.offered_of(manifest)[stub.NAME] == list(offered.values())  # written at every run


def test_changed_project_memory_invalidates_test_results(tmp_path, monkeypatch):
    from daodan.core import commands, premap
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    manifest, project, stub, ran = chooser(tmp_path)
    with mock.patch.object(premap, "current", return_value=go_record(CI, PROJECT)), \
            mock.patch.object(dynamic, "observers", return_value=[stub]):
        step(manifest, run_commands="none")
        offer = next(one for one in dynamic.offered_of(manifest)[stub.NAME] if one["source"] == "project")
        commands.choose(project, [offer])
        for memory in (6, 6, 8):
            commands.set_memory_gb(project, memory)
            step(manifest, run_commands="chosen")
        assert ran == [[("svc", tuple(PROJECT["argv"]))]] * 2


def test_a_chosen_start_the_project_no_longer_offers_is_recorded_as_an_attempt(tmp_path):
    from daodan.core import commands, premap
    from daodan.core.dynamic import recipe
    manifest, project, stub, _ran = chooser(tmp_path)
    commands.choose(project, [{"kind": "starts", "root": "web", "runner": None, "source": "project",
                               "argv": ["npm", "start"], "declared_in": "web/package.json#scripts.start"}])
    with mock.patch.object(premap, "current", return_value=go_record(CI, PROJECT)), \
            mock.patch.object(dynamic, "observers", return_value=[stub]):
        step(manifest, run_commands="chosen")
    predicted, ended = recipe.read(manifest.parent / dynamic.RUNS / dynamic.APP)
    assert (predicted["root"], predicted["state"], ended["causes"]) == ("web", "incomplete", ["chosen_command_gone"])


def test_a_chosen_command_the_project_no_longer_offers_is_a_gap_and_does_not_run(tmp_path):
    from daodan.core import commands
    from daodan.core import premap
    manifest, project, stub, ran = chooser(tmp_path)
    gone = {"kind": "tests", "root": "svc", "runner": "go test", "source": "ci", "argv": ["go", "test", "./..."],
            "declared_in": ".github/workflows/old.yml#jobs.test.steps.1"}
    commands.choose(project, [gone, {"kind": "tests", "root": "lib", "runner": "go test", "source": None}])
    with mock.patch.object(premap, "current", return_value=go_record(CI, PROJECT)), \
            mock.patch.object(dynamic, "observers", return_value=[stub]):
        _result, seen, asked = step(manifest, run_commands="chosen")
    [gap] = gaps(seen, "chosen_command_gone")
    assert (gap["path"], gap["source"], gap["declared_in"]) == ("svc", "ci", gone["declared_in"])
    assert "choose again in the App" in gap["detail"]
    assert ran == [] and asked.call_count == 0
    assert _result["outcome"] == "none"
    assert [one["state"] for one in _result["work"]] == ["no_longer_offered"]
    commands.choose(project, [gone, {**CI, "kind": "tests", "root": "."}])
    with mock.patch.object(premap, "current", return_value=go_record(CI, PROJECT)), \
            mock.patch.object(dynamic, "observers", return_value=[stub]):
        result, _, _ = step(manifest, run_commands="chosen")
    assert result["outcome"] == "partial"
    assert {one["root"]: one["outcome"] for one in result["work"]} == {".": "total", "svc": "none"}


def test_each_test_batch_gets_only_its_command_environment_and_steps(tmp_path):
    from daodan.core import commands, premap

    manifest, project, stub, _ = chooser(tmp_path)
    second = {**PROJECT, "source": "ci", "declared_in": "ci.yml#jobs.svc.steps.2"}
    record = go_record(CI, second)
    steps = [{"tests": run["declared_in"], "declared_in": run["declared_in"].removesuffix("2") + "1",
              "run": "true"} for run in (CI, second)]
    record["ci_steps"] = [*steps, *[{"tests": run["declared_in"], "declared_in": run["declared_in"],
                                   "test": True, "env": {"PROFILE": name}}
                                  for run, name in ((CI, "root"), (second, "svc"))]]
    received = {}
    observe = stub.observe

    def inspect(project, planned, out_dir, engine):
        [run] = planned["runs"]
        _, env, before, _ = container.BESIDE.get()
        _, secret, _ = container.BESIDE_ENV.get()
        received[run["declared_in"]] = (env, secret, [item["declared_in"] for item in before])
        return observe(project, planned, out_dir, engine)

    stub.observe = inspect
    stored = {commands.env_slot_key("tests", ".", "go test"): {"PRIVATE": "test-private-value"}}
    with mock.patch.object(premap, "current", return_value=record), \
            mock.patch.object(commands, "env_values", return_value=stored), \
            mock.patch.object(dynamic, "observers", return_value=[stub]):
        step(manifest, run_commands="none")
        alternatives = dynamic.offered_of(manifest)[stub.NAME]
        root, svc = (next(one for one in alternatives if one["declared_in"] == run["declared_in"])
                     for run in (CI, second))
        commands.choose(project, [{**root, "env": {"PRIVATE": "user"}, "ci_steps": []}, svc])
        step(manifest, run_commands="chosen")

    assert received == {CI["declared_in"]: ({"PROFILE": "root"}, {"PRIVATE": "test-private-value"}, []),
                        second["declared_in"]: ({"PROFILE": "svc"}, {}, [steps[1]["declared_in"]])}


@pytest.mark.parametrize("selection", [{"file_env": {".env": ["URL"]}}, {"env": {"URL": "user"}}])
def test_private_choice_does_not_follow_a_replaced_test(tmp_path, selection):
    from daodan.core import commands

    approved = {"kind": "tests", "source": "user", "declared_in": "project.daodan", "runner": "npm",
                "root": ".", "argv": ["npm", "test"], **selection}
    changed = {**approved, "argv": ["npm", "run", "another"]}
    values = {commands.env_slot_key("tests", ".", "npm"): {"URL": "private-url"}}

    def receives_private(run):
        context, _ = dynamic._test_context({}, tmp_path, run, [approved], values, {})
        return bool(context.get("file_env") or context["secret_env"])

    assert receives_private(approved)
    assert not receives_private(changed)
    assert dynamic.picked([changed], [approved]) == []


@pytest.mark.parametrize("selection", [{"file_env": {".env": ["URL"]}}, {"env": {"URL": "dotenv:.env"}}])
def test_private_choice_for_an_unsupported_test_stage_is_rejected(tmp_path, selection):
    from daodan.core import commands

    with pytest.raises(ValueError, match="BuildKit"):
        commands._choice(str(tmp_path), {"kind": "tests", "runner": "buildkit", "source": "ci", **selection})


def test_stage_builds_follow_saved_test_choices(tmp_path):
    from daodan.core import commands, premap
    from daodan.core.dynamic import runner
    from daodan.core.pipeline import plan

    manifest, project, stub, _ = chooser(tmp_path)
    first = {"root": ".", "runner": "buildkit", "source": "ci", "declared_in": "ci.yml#jobs.test.steps.1",
             "image": {"dockerfile": "Dockerfile", "context": ".", "target": "test"}}
    second = {**first, "declared_in": "ci.yml#jobs.test.steps.2", "image": {**first["image"], "target": "lint"}}
    record = go_record(first, second)
    with mock.patch.object(premap, "current", return_value=record), \
            mock.patch.object(dynamic, "observers", return_value=[stub]), \
            mock.patch.object(runner, "stage_tests", return_value={"runs": [], "gaps": []}) as staged:
        step(manifest, run_commands="none")
        [action] = [item for item in plan.current(manifest)["actions"] if item["id"] == "run_and_observe:stages"]
        assert [item["declared_in"] for item in action["alternatives"]] == [first["declared_in"], second["declared_in"]]
        all_approved = dynamic.all_commands(dynamic.offered_of(manifest), [])
        assert [item["declared_in"] for item in all_approved if item["runner"] == "buildkit"] == [
            first["declared_in"], second["declared_in"]]
        commands.choose(project, all_approved)
        step(manifest, run_commands="chosen")
        assert staged.call_args.args[1]["tests"] == [first, second]
        staged.reset_mock()
        commands.choose(project, [])
        step(manifest, run_commands="chosen")
        staged.assert_not_called()
        commands.choose(project, [action["alternatives"][1]])
        step(manifest, run_commands="chosen")
        assert staged.call_args.args[1]["tests"] == [second]
        staged.reset_mock()
        second["image"]["target"] = "other"
        step(manifest, run_commands="chosen")
        staged.assert_not_called()


SCRIPT = {"root": ".", "runner": "./scripts/check.sh", "argv": ["./scripts/check.sh", "-q"],
          "declared_in": "project.daodan", "by": "user", "grade": "confermato", "author": "ada"}


def scripting(name: str):
    """An observer that records an arbitrary command, the units of a project of its language at the root, its files."""
    from daodan.core.dynamic import clang, go, javascript, jvm, rust
    module, kind, files = {
        "python": (observer, "python-project", ["app.py"]), "javascript": (javascript, "npm-package", ["package.json"]),
        "go": (go, "go-module", ["go.mod"]), "rust": (rust, "cargo-crate", ["Cargo.toml"]),
        "clang": (clang, "cmake-target", ["CMakeLists.txt"]), "maven": (jvm, "maven-module", ["pom.xml"]),
        "gradle": (jvm, "gradle-project", ["build.gradle"])}[name]
    return module, {"units": [{"kind": kind, "root": ".", "name": "fx"}]}, files


SCRIPTING = ("python", "javascript", "go", "rust", "clang", "maven", "gradle")


@pytest.mark.parametrize("name", SCRIPTING)
def test_an_arbitrary_command_goes_to_the_observer_of_its_unit_with_its_source_and_its_grade(name):
    """`https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/any-command`: the languages whose recorder gives a script's rows as the direct command's. The run
    keeps the entry's slot, so its alternative keeps who stated it and its grade: one that is `proposto`, the
    assistant's or another author's, is offered and never preselected. A folder no unit holds has none."""
    module, record, files = scripting(name)

    def offered(test: dict) -> tuple[list[dict], list[dict]]:
        found = dynamic.offered(module, {**record, "tests": [test]}, files, lambda rel: "")
        return found, [one for one in found if one["runner"] == test["runner"]]

    found, [mine] = offered(SCRIPT)
    assert (mine["root"], mine["source"], mine["argv"], mine["grade"], mine["author"]) == (
        ".", "user", SCRIPT["argv"], "confermato", "ada")
    assert mine in dynamic.preselected(found)
    for proposed in ({**SCRIPT, "by": "assistant", "grade": "proposto"}, {**SCRIPT, "grade": "proposto", "author": "bob"}):
        found, [one] = offered(proposed)
        assert (one["source"], one["grade"]) == (proposed["by"], "proposto") and one["author"] == proposed["author"]
        assert one not in dynamic.preselected(found)
        assert dynamic.picked(found, [{**one, "argv": ["./scripts/other.sh"]}]) == []  # chosen with other words
    assert offered({**SCRIPT, "root": "tools"})[1] == []
    assert offered({**SCRIPT, "runner": "dotnet test", "argv": ["dotnet", "test"]})[1] == []  # another observer's


def test_a_command_of_a_folder_of_two_languages_is_one_choice_that_runs_once_per_observer():
    """A folder that is a Python and an npm unit: each language's observer takes the command, under its own recorder, and
    both offer the same alternative of the same slot, so the one choice, none included, holds for both."""
    from daodan.core import commands
    first, record, _files = scripting("python")
    second, other, _files = scripting("javascript")
    both = {"units": [*record["units"], *other["units"]], "tests": [SCRIPT]}
    offered = [[one for one in dynamic.offered(module, both, ["app.py", "package.json"], lambda rel: "")
                if one["runner"] == SCRIPT["runner"]] for module in (first, second)]
    assert len(offered[0]) == 1 and offered[0] == offered[1]
    choice = commands._choice("/project", offered[0][0])
    assert [dynamic.picked(found, [choice]) for found in offered] == offered
    none = commands._choice("/project", {**offered[0][0], "source": None, "declared_in": None, "argv": None})
    assert [dynamic.picked(found, [none]) for found in offered] == [[], []]


def test_an_arbitrary_command_runs_as_written_under_the_recorder_of_its_environment():
    """What the measure ran (`https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/any-command`): Python's environment first on the path, Node's preload, Go's
    rewritten sources, Cargo's runner variable, CMake's emulator on the script's own configure, the JVM's agent; the
    words are the command's own, with none of the options the convention adds."""
    from daodan.core.dynamic import callgrind, clang, go, javascript, jvm, rust
    words = "./scripts/check.sh -q"

    def planned(name: str) -> dict:
        module, record, files = scripting(name)
        plan = module.plan({**record, "tests": [SCRIPT]}, files, lambda rel: "")
        return {**plan, "runs": [run for run in plan["runs"] if run.get("script")]}

    execute = observer.scripts(planned("python"))[1]
    script = execute.split("script() {", 1)[1]
    assert script.index('_daodan_py="$py"') < script.index('export PATH="$VIRTUAL_ENV/bin:$PATH"') < script.index('"$@"')
    assert [line for line in execute.splitlines() if line.startswith("script 0 . ")][0].endswith(f" {words}")
    execute = javascript.scripts(planned("javascript"), [])[1]
    assert f"script 0 . 'exec {words}'" in execute and f'--require {javascript.IN}/' in execute
    assert f"exec timeout -k 30 {go.LIMIT} {words} )" in go.scripts(planned("go"))[1]
    execute = rust.scripts(planned("rust"))[1]
    assert f"export {rust.RUNNER_VARIABLE}=" in execute and f"exec timeout -k 30 {rust.LIMIT} {words} )" in execute
    execute = clang.scripts(planned("clang"), {})[1]
    emulator = ";".join([callgrind.VALGRIND_BIN, *callgrind.OPTIONS])
    assert f"exec timeout -k 30 {clang.LIMIT} env CFLAGS=-g CXXFLAGS=-g" in execute and f"={emulator}' {words} )" in execute
    assert "cmake -S" not in execute and 'cmake "$@"' not in execute  # the script's own configure and build
    for name in ("maven", "gradle"):
        prepare, execute = jvm.scripts(planned(name)["runs"][0])
        assert f"\ntimeout -k 30 {jvm.LIMIT} {words} > $OUT/tests.log" in execute and "JAVA_TOOL_OPTIONS" in execute
        assert words not in prepare  # what the preparation resolves is the convention's, not the command's


def test_an_arbitrary_command_that_ends_well_ran_whatever_it_prints():
    """Its output is its own: exit code 0 is `ran`, where the convention with no line of its runner is `no_tests`."""
    from daodan.core.dynamic import clang, go, jvm, rust
    run = {"root": ".", "runner": SCRIPT["runner"], "argv": SCRIPT["argv"], "tool": "maven"}
    for outcome in (lambda run: go._outcome(run, "0", "", "ended"), lambda run: rust._outcome(run, "0 1", "", "ended"),
                    lambda run: clang._outcome(run, "0 1", "", "ended"),
                    lambda run: jvm._outcome(run, "0", "", "", "ended")):
        assert outcome({**run, "script": True})[0]["state"] == "ran" and outcome({**run, "script": True})[1] == []
        assert outcome(run)[0]["state"] != "ran"
    for outcome in (lambda run: go._outcome(run, "3", "boom", "ended"), lambda run: rust._outcome(run, "3 1", "boom", "ended")):
        entry, [gap] = outcome({**run, "script": True})
        assert entry["state"] == "not_started" and "boom" in gap["detail"]


def test_an_arbitrary_command_no_observer_takes_is_a_gap_and_a_proposal_is_none(tmp_path):
    """The person's command in a folder no unit holds is `runner_not_observed`, naming it and its words: it was dropped
    with nothing said. A proposal runs nowhere until the person confirms it, so nothing is said of it."""
    from daodan.core import premap
    manifest, _project, stub, _ran = chooser(tmp_path)
    record = {**go_record({**SCRIPT, "root": "tools"}, {**SCRIPT, "root": "etc", "by": "assistant", "grade": "proposto"}),
              "units": [{"kind": "go-module", "root": root, "name": root} for root in (".", "lib", "svc")]}
    with mock.patch.object(premap, "current", return_value=record), \
            mock.patch.object(dynamic, "observers", return_value=[stub]):
        _result, seen, _asked = step(manifest)
    [gap] = gaps(seen, "runner_not_observed")
    assert (gap["path"], gap["runner"]) == ("tools", SCRIPT["runner"]) and "./scripts/check.sh -q" in gap["detail"]


def test_a_proposed_command_put_in_the_place_of_the_chosen_one_is_not_chosen():
    """A choice names a command that is `proposto` by its words too: the assistant's, or another author's in a project
    file received from someone, put in the place of the one the person chose runs nothing until they choose again. The
    person's own, the CI's and the project's are named by their file, whatever their words become."""
    from daodan.core import commands
    proposed = {"kind": "tests", **{key: ASSISTANT[key] for key in ("root", "runner", "argv", "declared_in", "by", "grade")},
                "source": "assistant"}
    mine = {"kind": "tests", **{key: USER[key] for key in ("root", "runner", "argv", "declared_in", "by", "grade")},
            "source": "user", "author": "ada"}
    choices = [commands._choice("/project", one) for one in (proposed, mine)]
    assert dynamic.picked([proposed, mine], choices) == [proposed, mine]
    other = ["go", "test", "-exec", "./other", "./..."]
    assert dynamic.picked([{**proposed, "argv": other}], choices) == []
    assert dynamic.picked([{**mine, "argv": other, "grade": "proposto", "author": "bob"}], choices) == []
    assert dynamic.picked([{**mine, "argv": other}], choices) == [{**mine, "argv": other}]


def test_of_the_person_s_and_the_project_s_pytest_for_one_folder_only_the_picked_one_runs(tmp_path):
    """The Python observer plans one run per `tests` entry: of the person's command and the project's for the same
    folder and runner, the step plans the picked one alone, the person's by the preselection."""
    from daodan.core import commands
    from daodan.core import premap
    project, manifest = write_project(tmp_path, {"lib.py": BOX_LIB})
    static_store(manifest)
    mine = {"root": ".", "runner": "pytest", "argv": ["pytest", "-k", "one"], "declared_in": "project.daodan",
            "by": "user", "grade": "confermato"}
    theirs = {"root": ".", "runner": "pytest", "declared_in": "pyproject.toml", "args": ["tests"]}
    given = []
    stub = fake({})
    stub.plan = observer.plan
    stub.observe = lambda project, planned, out_dir, engine: given.append(planned["runs"]) or {
        "state": "ran", "sites": [], "gaps": [], "runs": [{**run, "state": "ran"} for run in planned["runs"]]}
    with mock.patch.object(premap, "current", return_value={"tests": [mine, theirs]}), \
            mock.patch.object(dynamic, "observers", return_value=[stub]):
        step(manifest)
        found = next(one for one in dynamic.offered_of(manifest)[stub.NAME] if one["source"] == "project")
        commands.choose(str(project.resolve()), [found])
        step(manifest, run_commands="chosen")
    assert [[(run["declared_in"], run["argv"][:4]) for run in runs] for runs in given] == [
        [("project.daodan", ["-m", "pytest", "-k", "one"])],
        [("pyproject.toml", ["-m", "pytest", "tests", observer.KEEP_GOING])]]


def test_the_call_panel_needs_the_recorded_column_and_a_resolved_implementation(case, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "benchmarks/minimum-product"))
    import observed_calls

    _, manifest, sites = case
    label = {"language": "python", "scenario": "direct", "file": "tests/test_lib.py", "line": "10",
             "call": "build", "admissible_or_examples": "scripts/lib.py:28"}
    with code_graph.Snapshot(manifest) as graph:
        seen = observed_calls.match(graph, label, observer, "batch-0", sites)
        assert seen["targets"] == ["scripts/lib.py:28"] and seen["line"] == 10
        moved = [{**site, "column": site["column"] + 1} for site in sites]
        assert observed_calls.match(graph, label, observer, "batch-1", moved) is None
        mocked = [{**site, "callees": [{**end, "mock": True} for end in site["callees"]]} for site in sites]
        fake = observed_calls.match(graph, label, observer, "batch-2", mocked)
    summary = observed_calls.summarize
    assert summary(label, [seen], [])["result"] == "confirmed"
    assert summary(label, [fake], [])["result"] == "no-project-target"
    assert summary({**label, "admissible_or_examples": "other.py:4"}, [seen], [])["result"] == "review-target"
    assert summary(label, [], [])["result"] == "no-suite"
    assert summary(label, [], [{"sites": 2}])["result"] == "site-not-observed"


def test_a_start_the_model_revised_is_offered_again_from_the_files_of_the_snapshot(tmp_path):
    """After a revision the alternatives of every observer are read again, with the files as the snapshot has them."""
    from daodan.core.delegated_tasks import module_commands
    from daodan.core.dynamic import app
    _project, manifest = write_project(tmp_path, {**FILES, **APP_FILES})
    static_store(manifest)
    seen = {"state": "ran", "apps": [{"root": ".", "state": "not_started"}], "kept": 0, "gaps": []}
    read, own = {}, dynamic.offered

    def offered(module, record, files=(), reader=None, **more):
        if reader is not None and not more:  # the second time: the first plans the runs
            read.update({file: reader(file) for file in files})
        return own(module, record, files, reader, **more)

    with mock.patch.object(app, "explore", return_value=seen), mock.patch.object(dynamic, "offered", offered), \
            mock.patch.object(module_commands, "revise", return_value={"modules": {}}) as revise:
        step(manifest, Container(lambda *_: None))
    assert revise.call_args.args[1] is seen
    assert read["tests/test_lib.py"] == TEST
