"""The pass's states and events say what happened: no language is fresh without a file indexed, no build's
failure is dropped, no language of the snapshot goes without a state or a gap.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_honest_state.py
"""
from __future__ import annotations

import contextlib
import io
import os
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core import container  # noqa: E402
from daodan.core import pipeline  # noqa: E402
from daodan.core import premap  # noqa: E402
from daodan.core import resolve_edges  # noqa: E402
from daodan.core import engine_pass  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core.pipeline import events  # noqa: E402
from model_answers import answered, go_module  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures/code-graph"
POM = ("<project><modelVersion>4.0.0</modelVersion><groupId>g</groupId><artifactId>a</artifactId>"
       "<version>1</version></project>\n")
INDEXER = {"name": "scip-go", "version": "v0.2.9", "seconds": 1.0, "peak_mb": None}


def _project(tmp_path, extra: dict | None = None, fixture: str | None = "go") -> tuple[Path, Path]:
    project = tmp_path / "project"
    if fixture:
        shutil.copytree(FIXTURES / fixture, project, ignore=shutil.ignore_patterns("index.scip", "expected.json"))
    for rel, text in (extra or {}).items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    pipeline.run(manifest, stop="find_modules", fast_scan=True)
    return project, manifest


def _contract(**outcome) -> dict:
    return {"indexes": [[str(FIXTURES / "go" / "index.scip"), ""]], "runs": [], "indexer": INDEXER, **outcome}


@contextlib.contextmanager
def _go_pass(index, languages=("go",), **fields):
    """The pass with scip-go alone, serving `languages` (and the spec's other `fields`), its stage run in this
    process and `index` standing in for the indexer."""
    from daodan.core.indexers import go
    spec = next(spec for spec in resolve_edges.ENGINES if spec.name == "scip-go")._replace(languages=languages,
                                                                                           **fields)
    real = subprocess.run

    def stage(command, **options):
        if command[1:2] != ["--engine"]:
            return real(command, **options)
        # Its build runs only in a container: the stage is handed the engine the pass found.
        with contextlib.redirect_stdout(io.StringIO()), \
                mock.patch.dict(os.environ, options.get("env") or {}), \
                mock.patch("daodan.core.container.find_engine", return_value=container.Engine("the engine", ())):
            resolve_edges.main(command)
        return subprocess.CompletedProcess(command, 0)

    with mock.patch.object(engine_pass, "ENGINES", (spec,)), \
            mock.patch.object(engine_pass, "ENGINE_LANGUAGES", dict.fromkeys(languages, spec)), \
            mock.patch.object(engine_pass, "stage_command", side_effect=lambda spec, manifest, path:
                              [str(manifest), "--engine", spec.name, "--report-out", str(path)]), \
            mock.patch.object(subprocess, "run", side_effect=stage), \
            mock.patch.object(go, "index", side_effect=index), \
            mock.patch.object(engine_pass, "free_memory", return_value=64 * 2**30):
        yield spec


def _run(manifest: Path, index, languages=("go",), fields=None, **options) -> tuple[dict, list[dict]]:
    seen = []
    with _go_pass(index, languages, **(fields or {})):
        result = pipeline.run(manifest, listeners=[seen.append], start="link_calls", **options)
    return result, seen


def _gaps(seen: list[dict], step: str, kind: str) -> list[dict]:
    return [e["data"]["gap"] for e in seen if e["kind"] == "gap" and e["step"] == step
            and e["data"]["gap"]["kind"] == kind]


def test_a_language_with_no_file_in_the_index_is_failed_with_the_commonest_reason(tmp_path):
    """The indexer wrote an index that holds none of the language's files: the language is not fresh, the store
    holds no entry for it, and the reason counts the files and gives the commonest cause."""
    _project_dir, manifest = _project(tmp_path)
    empty = tmp_path / "empty.scip"
    empty.write_bytes(b"")
    result, seen = _run(manifest, lambda project_dir, work_dir, files=None, **given:
                        _contract(indexes=[[str(empty), ""]]))
    outcome = result["link_calls"]["languages"]["go"]
    assert outcome["state"] == "failed"
    assert "none of the 2 go files" in outcome["reason"] and "no document in the index (2)" in outcome["reason"]
    assert result["link_calls"]["available"] is False
    assert resolve_edges.edge_state(manifest)["languages"]["go"]["state"] == "failed"
    finished = [e for e in seen if e["kind"] == "analyzer.finished"]
    assert [e["level"] for e in finished] == ["error"] and "no document in the index" in finished[0]["data"]["cause"]
    assert result["assemble_graph"]["languages"]["go"]["state"] == "failed"


def test_a_language_without_a_fresh_graph_is_a_gap_of_the_union_and_the_report_says_how_the_run_ended(tmp_path):
    """The union skips no language in silence: one whose analysis failed is its `no-graph` gap, with the state and the
    cause `link_calls` left, and the report holds the steps that failed and the state of the module graph."""
    import json
    _project_dir, manifest = _project(tmp_path)
    empty = tmp_path / "empty.scip"
    empty.write_bytes(b"")
    result, seen = _run(manifest, lambda project_dir, work_dir, files=None, **given:
                        _contract(indexes=[[str(empty), ""]]))
    [gap] = _gaps(seen, "assemble_graph", "no-graph")
    assert (gap["language"], gap["state"]) == ("go", "failed") and "no document in the index" in gap["detail"]
    [event] = [e for e in seen if e["kind"] == "gap" and e["data"]["gap"]["kind"] == "no-graph"]
    assert event["data"]["language"] == "go" and event["message"] == gap["detail"]
    assert result["assemble_graph"]["module_graph"] == "fresh"
    report = json.loads(manifest.with_name(resolve_edges.REPORT_NAME).read_text(encoding="utf-8"))
    assert report["languages"]["go"]["state"] == "failed"
    assert (report["failed_steps"], report["module_graph"], report["pipeline_complete"]) == ({}, "fresh", True)


def test_one_language_of_a_stage_without_a_file_indexed_is_failed_beside_the_fresh_one(tmp_path):
    """An analyzer of two languages whose index holds files of one only: that one is fresh, the other failed with
    its cause, and the stage says so on the bus."""
    _project_dir, manifest = _project(tmp_path, {"native/b.c": "int b(void) { return 1; }\n"})
    result, seen = _run(manifest, lambda project_dir, work_dir, files=None, **given: _contract(), ("go", "c"))
    languages = result["link_calls"]["languages"]
    assert languages["go"]["state"] == "fresh" and result["link_calls"]["available"] is True
    assert languages["c"]["state"] == "failed" and "none of the 1 c files" in languages["c"]["reason"]
    [gap] = _gaps(seen, "link_calls", "language_not_indexed")
    assert gap["language"] == "c" and gap["detail"] == languages["c"]["reason"]
    state = resolve_edges.edge_state(manifest)["languages"]
    assert (state["go"]["state"], state["c"]["state"]) == ("fresh", "failed")


def test_a_language_no_build_compiles_is_unavailable_not_failed(tmp_path):
    """None of a language's files is in the index because no build compiles one (the adapter's `nothing_failed`
    says so of each file's reason, `indexers/clang.py`): nothing failed for it, so it is `unavailable`, with the
    same reason and gap, beside the language that is fresh; and so is a stage whose every language is so."""
    from daodan.core.indexers import go
    _project_dir, manifest = _project(tmp_path, {"native/b.c": "int b(void) { return 1; }\n"})
    unbuilt = mock.patch.object(go, "nothing_failed", lambda reason: reason == "no build compiles it", create=True)
    missing = mock.patch.object(go, "missing", lambda index, rels, *extra: dict.fromkeys(rels, "no build compiles it"),
                                create=True)
    with unbuilt, missing:
        result, seen = _run(manifest, lambda project_dir, work_dir, files=None, **given: _contract(), ("go", "c"))
    languages = result["link_calls"]["languages"]
    assert languages["go"]["state"] == "fresh"
    assert languages["c"]["state"] == "unavailable" and "none of the 1 c files" in languages["c"]["reason"]
    [gap] = _gaps(seen, "link_calls", "language_not_indexed")
    assert gap["language"] == "c" and gap["detail"] == languages["c"]["reason"]
    empty = tmp_path / "empty.scip"
    empty.write_bytes(b"")
    _project_dir, manifest = _project(tmp_path / "alone")
    with unbuilt, missing:
        result, _seen = _run(manifest, lambda project_dir, work_dir, files=None, **given:
                             _contract(indexes=[[str(empty), ""]]))
    assert result["link_calls"]["languages"]["go"]["state"] == "unavailable"


def test_the_files_the_index_does_not_hold_are_a_gap_of_the_union(tmp_path):
    """One file of three is not in the index: the language is fresh, a lower bound, and the union says how many
    files are missing and why."""
    _project_dir, manifest = _project(tmp_path, {"tools/tool.go": "package tools\n"})
    result, seen = _run(manifest, lambda project_dir, work_dir, files=None, **given: _contract())
    assert result["assemble_graph"]["languages"]["go"]["state"] == "fresh"
    [gap] = _gaps(seen, "assemble_graph", "files-missing")
    assert (gap["files"], gap["of"]) == (1, 3) and gap["reasons"] == {"no document in the index": 1}
    [event] = [e for e in seen if e["kind"] == "gap" and e["data"]["gap"]["kind"] == "files-missing"]
    assert event["data"]["language"] == "go" and "1 of 3" in event["message"]


def test_a_build_that_gave_no_index_is_a_gap_of_the_stage_beside_the_one_that_did(tmp_path):
    """Two builds, one failed and one indexed: the language is partial because one build gave no index, and the
    other's cause is a gap of the stage's report, said on the bus."""
    _project_dir, manifest = _project(tmp_path)
    builds = [{"root": "", "state": "done"},
              {"root": "legacy", "state": "failed", "reason": "scip-java wrote no index (exit code 1): boom"}]
    result, seen = _run(manifest, lambda project_dir, work_dir, files=None, **given: _contract(builds=builds))
    assert result["link_calls"]["languages"]["go"]["state"] == "partial"
    [gap] = _gaps(seen, "link_calls", "build_not_indexed")
    assert gap["path"] == "legacy" and gap["state"] == "failed" and "boom" in gap["detail"]
    assert result["link_calls"]["engines"]["scip-go"]["gaps"] == [gap]


def test_a_unit_or_a_run_that_gave_no_index_is_a_gap_of_the_stage(tmp_path):
    """Clang's units and the runs of an indexer without builds: each one without an index is a gap; the probe run
    at a root that holds no manifest is not."""
    _project_dir, manifest = _project(tmp_path)
    units = [{"root": "lib", "state": "indexed"},
             {"root": "app", "state": "unavailable", "kind": "not-cmake", "cause": "built with make"}]
    _result, seen = _run(manifest, lambda project_dir, work_dir, files=None, **given: _contract(units=units))
    [gap] = _gaps(seen, "link_calls", "build_not_indexed")
    assert (gap["path"], gap["state"]) == ("app", "unavailable") and "built with make" in gap["detail"]

    _project_dir, manifest = _project(tmp_path / "runs", {"tools/go.mod": "module example.com/tools\n\ngo 1.21\n",
                                                          "tools/tool.go": "package tools\n"})
    runs = [{"prefix": "", "returncode": 0, "index": "x.scip"},
            {"prefix": "tools", "returncode": 1, "index": None, "stderr_tail": "warning\npanic: no packages\n"}]
    _result, seen = _run(manifest, lambda project_dir, work_dir, files=None, **given: _contract(runs=runs))
    [gap] = _gaps(seen, "link_calls", "build_not_indexed")
    assert gap["path"] == "tools" and "exit code 1" in gap["detail"] and "panic: no packages" in gap["detail"]

    probe = [{"prefix": "", "returncode": 1, "index": None, "stderr_tail": "no go.mod"},
             {"prefix": "tools", "returncode": 0, "index": "x.scip"}]
    with answered(premap.go, [go_module("tools", "example.com/tools")]):  # the go command names the module's folder
        _project_dir, manifest = _project(tmp_path / "probe", {"tools/go.mod": "module example.com/tools\n\ngo 1.21\n",
                                                               "tools/tool.go": "package tools\n"}, fixture=None)
        _result, seen = _run(manifest, lambda project_dir, work_dir, files=None, **given: _contract(runs=probe))
    assert not _gaps(seen, "link_calls", "build_not_indexed")


def test_an_indexer_reaches_the_hosts_the_project_declares_and_one_it_could_not_reach_is_a_gap(tmp_path):
    """The stage hands an indexer that builds in a container (`needs_container`) the hosts the project declares
    for its dependencies (`preparation.declared`), which its preparation reaches; one that does not build gets
    none. A failed restore whose words name a declared host it could not reach is a gap naming the host and the
    files that declare it."""
    declared = {"hosts": ("proxy.corp.example",), "where": {"proxy.corp.example": ["go.mod"]}}
    failed = {"kind": "restore_failed", "manager": "go", "path": ".",
              "detail": "go: example.com/x: Get \"https://proxy.corp.example/x/@v/list\": dial tcp: lookup "
                        "proxy.corp.example: no such host"}
    for builds in (True, False):
        _project_dir, manifest = _project(tmp_path / str(builds))  # a fresh store: the pass runs the stage again
        key = str(Path(_project_dir).resolve())
        given, seen_where = {}, {}
        from daodan.core import egress

        def index(project_dir, work_dir, files=None, **options):
            given.update(options)
            seen_where.update(egress.WHERE)
            return _contract(gaps=[failed])
        egress.respond("proxy.corp.example", key, "once")  # approved for the pass
        with mock.patch("daodan.core.preparation.declared", return_value=declared), \
                mock.patch("daodan.core.container.find_engine", return_value=container.Engine("the engine", ())):
            result, seen = _run(manifest, index, fields={"needs_container": builds})
        assert given.get("declared") == (declared if builds else None)
        assert [v for k, v in seen_where.items() if k.startswith(key)] == [declared["where"]]
        assert not any(k.startswith(key) for k in egress.WHERE)
        [gap] = _gaps(seen, "link_calls", "host_unreachable")
        assert gap["host"] == "proxy.corp.example" and gap["declared_in"] == ["go.mod"]
        assert result["link_calls"]["languages"]["go"]["state"] == "partial"
        assert result["assemble_graph"]["assembly"]["state"] == "partial"
        assert _gaps(seen, "assemble_graph", "partial-graph")
        assert not _gaps(seen, "assemble_graph", "no-graph")


def test_a_declared_host_nobody_decided_stops_the_stage_before_its_build_and_after_the_answer_it_builds(tmp_path,
                                                                                                     monkeypatch):
    """The preventive request: an indexer that builds in a container does not start while a host the project declares
    waits for an answer; the pass says `approval_required` with the file that declares it, and the same pass, after the
    answer, builds."""
    from daodan.core import egress
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    monkeypatch.setattr(egress.socket, "getaddrinfo", lambda host, *_, **__: [(0, 0, 0, "", ("93.184.216.34", 0))])
    declared = {"hosts": ("proxy.corp.example",), "where": {"proxy.corp.example": ["go.mod"]}}
    built = []

    def index(project_dir, work_dir, files=None, **options):
        built.append(options)
        return _contract()
    with mock.patch("daodan.core.preparation.declared", return_value=declared), \
            mock.patch("daodan.core.container.find_engine", return_value=container.Engine("the engine", ())), \
            answered(premap.go, [go_module(".", "example.com/fx")]):  # a module to build: the request comes first
        project_dir, manifest = _project(tmp_path)
        key = str(project_dir.resolve())
        result, seen = _run(manifest, index, fields={"needs_container": True})
        assert built == [] and result["link_calls"]["languages"]["go"]["state"] in ("failed", "unavailable")
        [gap] = _gaps(seen, "link_calls", "approval_required")
        assert gap["hosts"] == ["proxy.corp.example"] and "did not start" in gap["detail"]
        assert "proxy.corp.example:443 (declared in go.mod)" in gap["detail"]
        assert [(row["host"], row["declared_in"]) for row in egress.pending(key)] == [("proxy.corp.example", ["go.mod"])]
        egress.respond("proxy.corp.example", key, "once")  # between two passes: the next one is served by it
        _result, seen = _run(manifest, index, fields={"needs_container": True})
    assert len(built) == 1 and not _gaps(seen, "link_calls", "approval_required")
    assert egress.pending(key) == [] and egress.session(key) == egress.new_session()  # the pass ended: forgotten


def test_a_snapshot_of_a_folder_below_the_root_asks_and_is_answered_under_the_root(tmp_path, monkeypatch):
    """One project, one name: the store's root, whatever folder the snapshot targets. The stage asks under it, the app
    answers under it (its checkout's folder) and the next analysis is served by that answer."""
    from daodan.core import egress
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    monkeypatch.setattr(egress.socket, "getaddrinfo", lambda host, *_, **__: [(0, 0, 0, "", ("93.184.216.34", 0))])
    root = tmp_path / "repo"
    shutil.copytree(FIXTURES / "go", root / "sub", ignore=shutil.ignore_patterns("index.scip", "expected.json"))
    for argv in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm",
                                                 "one"]):
        subprocess.run(["git", "-C", str(root), *argv], check=True, capture_output=True)
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root / "sub", manifest)
    key, below = str(root.resolve()), str((root / "sub").resolve())
    assert egress.project_of(manifest) == key
    declared = {"hosts": ("proxy.corp.example",), "where": {"proxy.corp.example": ["sub/go.mod"]}}
    built = []

    def index(project_dir, work_dir, files=None, **options):
        built.append(project_dir)
        return _contract()
    with mock.patch("daodan.core.preparation.declared", return_value=declared), \
            mock.patch("daodan.core.container.find_engine", return_value=container.Engine("the engine", ())), \
            answered(premap.go, [go_module("sub", "example.com/fx")]):  # the store's paths start at the root
        pipeline.run(manifest, stop="find_modules", fast_scan=True)
        _run(manifest, index, fields={"needs_container": True})
        assert built == [] and egress.pending(below) == []
        assert [(row["host"], row["declared_in"]) for row in egress.pending(key)] == [
            ("proxy.corp.example", ["sub/go.mod"])]
        egress.respond("proxy.corp.example", key, "once")
        _result, seen = _run(manifest, index, fields={"needs_container": True})
    assert [Path(folder).resolve() for folder in built] == [Path(key)]  # the stage builds from the store's root, matching sub/go.mod
    assert not _gaps(seen, "link_calls", "approval_required")


def test_a_wanted_language_the_stage_does_not_report_is_missing(tmp_path):
    _project_dir, manifest = _project(tmp_path)
    stage = {"available": True, "engine": "scip-go@v0.2.9", "languages": {}}
    with _go_pass(None), mock.patch.object(engine_pass, "_launch", return_value=(None, None, None, stage)):
        report = engine_pass.run_pass(manifest, manifest.with_name(engine_pass.REPORT_NAME), bus=events.Bus())
    assert report["languages"]["go"]["state"] == "missing" and "scip-go" in report["languages"]["go"]["reason"]
    assert report["available"] is False


def test_without_a_container_an_analyzer_with_nothing_to_build_says_that(tmp_path):
    """Java files and no Gradle or Maven build: the cause is the missing build, which no container changes."""
    project, manifest = _project(tmp_path, {"src/A.java": "class A { void a() {} }\n"}, fixture=None)
    spec = next(spec for spec in resolve_edges.ENGINES if spec.name == "scip-java")
    report = engine_pass.index_stage(spec, manifest, project)
    assert report["available"] is False and "no Gradle or Maven build" in report["reason"]
    assert "container" not in report["reason"] and "declare the build" in report["install"]
    with_build = _project(tmp_path / "built", {"src/A.java": "class A {}\n", "pom.xml": "<project/>\n"}, fixture=None)
    report = engine_pass.index_stage(spec, with_build[1], with_build[0])
    assert "Daodan's container" in report["reason"]  # Maven's model, which names the units, runs only there
    assert report["install"] == premap.module_graph.REMEDIES["not_run"] and report["install"] not in report["reason"]


def test_an_analyzer_with_no_unit_takes_the_cause_of_its_build_model_s_gap():
    """Where Maven did not run or failed, the Java analyzer's cause is that, not a project that declares no build."""
    from daodan.core.indexers import java, rust
    failed = {"kind": "model_failed", "source": "maven@3.10.0", "path": ".", "detail": "mvn: exit code 1"}
    record = {"gaps": [{"kind": "model_not_run", "source": "cargo@1.99.1", "cause": "deferred", "detail": "x"}, failed]}
    assert engine_pass._model_cause(java, record) is failed
    assert engine_pass._model_cause(rust, record)["cause"] == "deferred"
    assert engine_pass._model_cause(java, {"gaps": [{"kind": "model_failed", "source": "npm@1", "detail": "x"}]}) is None


def test_an_analyzer_with_no_unit_says_its_build_model_s_failure_and_stays_unavailable(tmp_path):
    project, manifest = _project(tmp_path, {"src/A.java": "class A {}\n"}, fixture=None)
    spec = next(spec for spec in resolve_edges.ENGINES if spec.name == "scip-java")
    record = premap.load_record(manifest)
    failed = {"kind": "model_failed", "source": "maven@3.10.0", "path": ".", "detail": "mvn: the POM does not parse",
              "remedy": "fix the POM"}
    with mock.patch.object(premap, "load_record", return_value={**record, "gaps": [*record["gaps"], failed]}):
        report = engine_pass.index_stage(spec, manifest, project)
    assert (report["available"], report["reason"], report["install"]) == (False, failed["detail"], "fix the POM")


def test_a_language_with_no_parsed_file_is_unavailable_in_the_pass_with_the_reason(tmp_path):
    """A host without the grammar leaves a language's files `lexical`: the pass still names the language, starts
    no stage for it and says why, in its report, its state and on the bus."""
    _project_dir, manifest = _project(tmp_path)
    with contextlib.closing(sqlite3.connect(manifest)) as database:
        database.execute("UPDATE sem_coverage SET status='lexical' WHERE language='go'")
        database.commit()
    started = []
    result, seen = _run(manifest, lambda *given, **options: started.append(1) or _contract())
    assert not started
    outcome = result["link_calls"]["languages"]["go"]
    assert outcome["state"] == "unavailable" and "none of the 2 go files" in outcome["reason"]
    assert "lexical" in outcome["reason"] and outcome["install"]
    [event] = [e for e in seen if e["kind"] == "analyzer.unavailable"]
    assert event["data"]["languages"] == ["go"] and event["data"]["cause"] == outcome["reason"]
    state = resolve_edges.edge_state(manifest)
    assert state["languages"]["go"]["state"] == "unavailable" and state["state"] == "unavailable"


def test_the_union_names_the_languages_no_analyzer_serves(tmp_path):
    """PL/SQL and SQL are in the snapshot and no analyzer lists them: one gap each with its files, in the union's
    result and in the pass's state; a stylesheet, which an analyzer reads by its own name, is not one."""
    _project_dir, manifest = _project(tmp_path, {"db/a.sql": "select 1;\n", "db/b.sql": "select 2;\n",
                                                 "db/p.pkb": "create package body p as end p;\n",
                                                 "s.scss": "a { b: c }\n"})
    seen = []
    result = pipeline.AssembleGraph.run(pipeline.Context(manifest, _bus(seen)))
    assert result["no_analyzer"] == {"plsql": 1, "sql": 2}
    gaps = {gap["language"]: gap for gap in _gaps(seen, "assemble_graph", "no-analyzer")}
    assert set(gaps) == {"plsql", "sql"} and gaps["sql"]["files"] == 2 and "2 sql files" in gaps["sql"]["detail"]
    assert resolve_edges.edge_state(manifest)["no_analyzer"] == {"plsql": 1, "sql": 2}
    assert "no_analyzer" not in resolve_edges.edge_state(_project(tmp_path / "go")[1])


def test_the_union_says_calls_across_two_analyzers_are_not_resolved(tmp_path):
    """Go and C in one snapshot (cgo): each analyzer reads its own index, and the union says so; Go alone, and C
    with C++ (one index), say nothing."""
    _project_dir, manifest = _project(tmp_path, {"native/b.c": "int b(void) { return 1; }\n",
                                                 "native/c.cpp": "int c() { return 1; }\n"})
    seen = []
    result = pipeline.AssembleGraph.run(pipeline.Context(manifest, _bus(seen)))
    [gap] = _gaps(seen, "assemble_graph", "not-joined")
    assert gap["languages"] == ["go", "c"] and "not resolved" in gap["detail"]
    assert result["not_joined"] == [["go", "c"]]
    seen = []
    result = pipeline.AssembleGraph.run(pipeline.Context(_project(tmp_path / "go")[1], _bus(seen)))
    assert not _gaps(seen, "assemble_graph", "not-joined") and "not_joined" not in result


def _bus(seen: list) -> events.Bus:
    bus = events.Bus()
    bus.subscribe(seen.append)
    return bus
