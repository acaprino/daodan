"""Only find_modules can repair a pre-map. A partial run stays inside its requested bounds."""
import json
import os
import shutil

import pytest

from daodan.core import analysis, dynamic, engine_pass, entry_points, file_inventory, modules, pipeline, premap, resolve_edges
from daodan.core import snapshot, stack_recognition, system_brief, technologies
from daodan.core.pipeline import events


@pytest.fixture
def manifest(tmp_path):
    root = tmp_path / "source"
    root.mkdir()
    (root / "main.py").write_text("value = 1\n", encoding="utf-8")
    manifest = tmp_path / "run" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    pipeline.run(manifest, stop="find_modules", fast_scan=True)
    return manifest


def damage(manifest, state):
    target = premap.path(manifest)
    if state == "missing":
        target.unlink()
    elif state == "corrupt":
        target.write_bytes(b"{")
    else:
        root = manifest.parents[1] / "source"
        (root / "main.py").write_text("value = 2\n", encoding="utf-8")
        snapshot.read_project(root, manifest)


def identity(target):
    if not target.exists():
        return None
    stat = target.stat()
    return stat.st_ino, stat.st_mtime_ns, target.read_bytes()


@pytest.mark.parametrize("state", ["missing", "corrupt", "stale"])
def test_readers_report_the_missing_prerequisite_without_repairing_it(manifest, state):
    damage(manifest, state)
    target = premap.path(manifest)
    before = identity(target)
    assert premap.state(manifest)["state"] == state
    for read in (premap.load_record, entry_points.ensure, technologies.ensure,
                 lambda path: system_brief.brief(path, []), lambda path: dynamic.run(path, events.Bus(), "none")):
        with pytest.raises(ValueError, match=f"{state}.*find_modules"):
            read(manifest)
        assert identity(target) == before
    assert technologies.fresh(manifest) is None
    assert identity(target) == before


@pytest.mark.parametrize("field, bad, state", [
    ("binding", {}, "corrupt"), ("units", [{}], "corrupt"), ("packages", [None], "corrupt"),
    ("packages", [{"ecosystem": "pypi", "name": "demo", "root": "."}], "corrupt"),
    ("starts", [{"root": ".", "argv": 42}], "corrupt"),
    ("inputs_digest", "obsolete", "stale"),
])
def test_invalid_record_never_reaches_a_consumer(manifest, field, bad, state):
    target = premap.path(manifest)
    record = json.loads(target.read_bytes())
    target.write_text(json.dumps({**record, field: bad}), encoding="utf-8")
    before = identity(target)
    assert premap.state(manifest)["state"] == state
    result = pipeline.run(manifest, start="find_entry_points", stop="find_entry_points", fast_scan=True)
    assert state in result["find_entry_points"]["failed"]
    for read in (entry_points.ensure, lambda path: dynamic.run(path, events.Bus(), "none"),
                 lambda path: engine_pass.run_pass(path, path.with_name("report.json")),
                 lambda path: engine_pass.index_stage(engine_pass.ENGINE_LANGUAGES["python"], path,
                                                      path.parents[1] / "source")):
        with pytest.raises(premap.Unavailable, match=state):
            read(manifest)
    assert identity(target) == before
    pipeline.run(manifest, start="find_modules", stop="find_modules", fast_scan=True)
    assert premap.state(manifest)["state"] == "fresh"


def test_an_image_start_without_a_command_is_a_valid_record(manifest):
    """`dockerfile` and `compose` write `argv: None` for a start that is an image."""
    target = premap.path(manifest)
    record = json.loads(target.read_bytes())
    image = {"root": ".", "mode": "image", "runner": "docker", "argv": None, "declared_in": "Dockerfile",
             "port": None, "needs_build": False, "image": {"dockerfile": "Dockerfile", "context": "."}}
    target.write_text(json.dumps({**record, "starts": [image]}), encoding="utf-8")
    assert premap.load_record(manifest)["starts"] == [image]


@pytest.mark.parametrize("key, value", [("inventory_digest", "0" * 64), ("root", "elsewhere")])
def test_the_recorded_stamp_alone_does_not_prove_the_binding(manifest, key, value):
    record = premap.load_record(manifest)
    record["binding"][key] = value
    premap.path(manifest).write_text(json.dumps(record), encoding="utf-8")
    with pytest.raises(ValueError, match="stale.*find_modules"):
        premap.load_record(manifest)


@pytest.mark.parametrize("state", ["missing", "corrupt", "stale"])
def test_partial_runs_refuse_bad_evidence_until_step_four_is_selected(manifest, state, monkeypatch):
    pipeline.run(manifest, start="find_entry_points", stop="find_entry_points", fast_scan=True)
    damage(manifest, state)
    target = premap.path(manifest)
    before = identity(target)
    with monkeypatch.context() as blocked:
        blocked.setattr(premap, "derive", lambda *a, **kw: pytest.fail("reader ran the model sources"))
        for step in ("link_calls", "find_entry_points", "run_and_observe"):
            seen = []
            result = pipeline.run(manifest, [seen.append], start=step, stop=step, run_commands="none")
            assert list(result) == [step]
            assert state in result[step]["failed"] and "find_modules" in result[step]["remedy"]
            assert any(e["kind"] == "step.failed" and e["step"] == step for e in seen)
            assert identity(target) == before
        graph = identity(modules.graph_name(manifest))
        remaining = pipeline.run(manifest, start="assemble_graph")
        assembly = remaining["assemble_graph"]["assembly"]
        assert assembly["state"] == "failed" and state in assembly["reason"] and "find_modules" in assembly["reason"]
        assert "find_modules" in assembly["gaps"][0]["remedy"]
        assert identity(modules.graph_name(manifest)) == graph
        security = remaining["check_dependencies"]
        assert security["state"] == "unavailable" and "find_modules" in security["reason"]
        assert identity(target) == before
    recovered = pipeline.run(manifest, start="find_modules", stop="find_modules", fast_scan=True)
    assert "failed" not in recovered["find_modules"]
    assert premap.state(manifest)["state"] == "fresh"
    before = identity(target)
    resumed = pipeline.run(manifest, start="find_entry_points", fast_scan=True, run_commands="none")
    assert "entry_points" in resumed["find_entry_points"] and "skipped" in resumed["run_and_observe"]
    assert "check_dependencies" in resumed
    assert identity(target) == before


def test_assembly_rechecks_sources_before_reusing_the_graph_and_links(manifest, monkeypatch):
    pipeline.run(manifest, start="assemble_graph", stop="assemble_graph")
    paths = (premap.path(manifest), modules.graph_name(manifest), manifest.with_name("flow-links.json"))
    before = [identity(path) for path in paths]
    assert all(before)
    # The snapshot and the saved graph still match. Only a source version changed.
    monkeypatch.setattr(premap.module_graph, "VERSION", "changed")
    result = pipeline.run(manifest, start="assemble_graph", stop="assemble_graph")["assemble_graph"]
    assert result["assembly"]["state"] == "failed"
    [gap] = result["assembly"]["gaps"]
    assert "stale" in gap["detail"] and "find_modules" in gap["remedy"]
    assert not result["languages"] and "routes" not in result
    assert [identity(path) for path in paths] == before


def test_standalone_index_stage_refuses_a_missing_model_before_indexing(manifest):
    target = premap.path(manifest)
    target.unlink()
    with pytest.raises(ValueError, match="missing.*find_modules"):
        engine_pass.index_stage(engine_pass.ENGINE_LANGUAGES["python"], manifest, manifest.parents[1] / "source")
    assert not target.exists()


def test_stepwise_session_rechecks_the_published_model_before_serving_cached_entries(manifest):
    source = manifest.parents[1] / "source"
    entry_points.ensure(manifest)
    with analysis.Session(source, manifest, discovery_only=True, fast_scan=True) as session:
        while session.request()["step"] != "find_entry_points":
            assert session.run_next()["state"] != "failed"
        assert entry_points.state(manifest)["state"] == "fresh"
        cached = identity(entry_points.path(manifest))
        damage(manifest, "corrupt")
        failed = session.run_next()
        assert failed["state"] == "failed" and not failed["outputs"]
        assert "find_modules" in session.reports["find_entry_points"]["remedy"]
        assert premap.path(manifest).read_bytes() == b"{"
        assert identity(entry_points.path(manifest)) == cached


def test_reads_do_not_replace_a_current_record(manifest, monkeypatch):
    target = premap.path(manifest)
    os.utime(target, (1000, 1000))
    before = identity(target)
    monkeypatch.setattr(premap, "write", lambda *a, **kw: pytest.fail("reader published a model"))
    monkeypatch.setattr(engine_pass, "_launch", lambda *a: ("unavailable", "offline fixture", "install the analyzer", None))
    results = pipeline.run(manifest, start="link_calls", fast_scan=True, run_commands="none")
    assert "check_dependencies" in results and not any("failed" in result for result in results.values())
    assert identity(target) == before


def test_recovery_selects_sources_after_refreshing_a_stale_stack(manifest, monkeypatch):
    damage(manifest, "stale")
    answer = {"found": [], "checkers": [{"checker": "stack-analyser", "state": "ran"}],
              "gaps": [], "ran": ["stack-analyser"]}
    monkeypatch.setattr(stack_recognition, "run", lambda *args: answer)
    pipeline.run(manifest, start="find_modules", stop="find_modules", fast_scan=True)
    assert stack_recognition.fresh(manifest)["tools"] == []
    assert premap.state(manifest)["state"] == "fresh"


def test_output_paths_cannot_replace_the_pre_map(manifest):
    target = premap.path(manifest)
    before = identity(target)
    with pytest.raises(ValueError, match="reserved for find_modules"):
        pipeline.run(manifest, start="link_calls", stop="link_calls", report_path=target)
    for option in ("--out", "--report-out"):
        assert resolve_edges.main([str(manifest), "--engine", "scip-python", option, str(target)]) == 2
    assert identity(target) == before


@pytest.mark.parametrize("project,tool", [
    ("js-npm-workspaces", "npm"), ("py-uv-workspace", "uv"), ("jvm-maven-multi-bom-profile", "maven"),
])
def test_d04_1_workspace_roots_and_owners_survive_recovery(tmp_path, project, tool):
    """Replay the recorded container answers. The Maven invocation selects no optional profiles."""
    from test_findings_premap import BENCH, replay

    fixture = BENCH / "fixtures" / project
    expected = json.loads((fixture / "expected.json").read_text(encoding="utf-8"))
    active = [u for u in expected["units"] if not u.get("config", {}).get("build_tags")]
    root = tmp_path / "source"
    shutil.copytree(fixture, root, ignore=shutil.ignore_patterns("expected.json"))
    manifest = tmp_path / "run" / "manifest.sqlite"
    file_inventory.write(root, manifest)
    pipeline.run(manifest, stop="find_modules", fast_scan=True)
    pending = premap.current(manifest)
    assert any(g["kind"] == "model_not_run" and g["source"].partition("@")[0] == tool for g in pending["gaps"])
    assert not pending["units"]

    def units(rows):
        return sorted((u["root"], u["kind"], u.get("name")) for u in rows)

    for attempt in ("deferred", "corrupt"):
        if attempt == "corrupt":
            damage(manifest, attempt)
        context = pipeline.Context(manifest, events.Bus(), runner=replay(project))
        pipeline.execute(context, (pipeline.FindModules,))
        record = premap.current(manifest)
        assert units(record["units"]) == units(active), (project, tool, attempt, record["gaps"])
        inactive = {u["manifest"] for u in expected["units"] if u not in active}
        assert {g["path"] for g in record["gaps"] if g["kind"] == "model_unit_missing"} == inactive
        graph = modules.load_graph(modules.graph_name(manifest))
        paths = {m["id"]: m["paths"] for m in graph["modules"]}
        for unit in active:
            for item in expected["languages"]:
                path = item["path"]
                if any(path.startswith(folder + "/") for folder in unit["source_roots"]):
                    owners = modules.owners_of(graph, path)
                    assert [paths[key] for key in owners] == [[unit["root"]]], (project, tool, path, owners)
