"""The two modes of the analysis give one model, and the fallback says where its data comes from (punto 17; proofs 2 and 5
of the pipeline's old spec), on the fixtures of the pre-map with the outputs a Linux container gave
(`tests/fixtures/premap/outputs`; `outputs/record.py` records each tool's answers again but those it refuses,
`OWN`).

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_pipeline_modes.py
"""
from __future__ import annotations

import json
from pathlib import Path
from unittest import mock

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core import container  # noqa: E402
from daodan.core import entry_points  # noqa: E402
from daodan.core import engine_pass  # noqa: E402
from daodan.core import modules  # noqa: E402
from daodan.core import pipeline  # noqa: E402
from daodan.core import premap  # noqa: E402
from daodan.core.entry_points import flow_entries  # noqa: E402
from test_codebase_map_container_runner import manifest_of  # noqa: E402

FIXTURES = Path(__file__).with_name("fixtures") / "premap"
PROJECTS = json.loads((FIXTURES / "projects.json").read_text(encoding="utf-8"))
CASES = ("npm_workspace", "uv_workspace")


def replay(name: str):
    """The runner of the recorded outputs of `name`; a command with no recorded output (Noir's, which the store does not keep)
    finds no container, as `container_runner` says it, so both modes meet the same gap."""
    stored = json.loads((FIXTURES / "outputs" / f"{name}.json").read_text(encoding="utf-8"))
    table = {json.dumps(run["command"], sort_keys=True): run["result"] for run in stored["runs"]}

    def run(commands: list[dict]) -> list[dict]:
        keys = [json.dumps(command, sort_keys=True) for command in commands]
        if any(key not in table for key in keys):
            raise container.Gap(f"no recorded output for {commands[0]['tool']}", "record it from a Linux container")
        return [table[key] for key in keys]
    return run


def model(manifest: Path) -> dict:
    """What an analysis leaves of the project: the units of the pre-map, the modules, the rows of the entry points and the
    state of the edges, with the folders of this test written as placeholders."""
    graph = modules.load_graph(Path(modules.graph_state(manifest)["graph"]))
    edges = engine_pass.edge_state(manifest)
    found = {"units": json.loads(premap.path(manifest).read_text(encoding="utf-8"))["units"],
             "modules": graph["modules"],
             "entries": entry_points.rows(json.loads(entry_points.path(manifest).read_text(encoding="utf-8"))),
             "edges": {"state": edges["state"],
                       "languages": {language: entry["state"] for language, entry in edges["languages"].items()}}}
    text = json.dumps(found, sort_keys=True)
    for folder in (manifest.parent, manifest.parents[1] / "proj"):
        text = text.replace(folder.resolve().as_posix(), f"<{folder.name}>")
    return json.loads(text)


def assert_pending_model(manifest, name, record):
    graph = modules.load_graph(modules.graph_name(manifest))
    expected = {
        "npm_workspace": {"package.json", "packages/a/package.json", "packages/b/package.json"},
        "uv_workspace": {"pyproject.toml", "packages/app/pyproject.toml", "packages/core/pyproject.toml"},
    }[name]
    assert record["units"] == []
    assert [(m["provenance"], m["kind"]) for m in graph["modules"]] == [("virtual", "source-tree")]
    for report in (record, graph):
        gaps = [g for g in report["gaps"] if g["kind"] == "model_unit_missing"]
        assert {g["path"] for g in gaps} == expected
        assert all(g["cause"] and g["remedy"] for g in gaps)


@pytest.mark.parametrize("name", CASES)
def test_a_quick_caller_then_the_whole_pipeline_gives_the_model_of_the_whole_pipeline_alone(tmp_path, name):
    """(a) The quick caller (`fast_scan`, discovery and the dependency check, as the hook and the run's creation call it) leaves
    the model commands to do; the whole pipeline after it runs them, and the model is the one the whole pipeline gives alone."""
    runner = replay(name)
    with mock.patch.object(pipeline, "_runner", return_value=runner):
        _, quick = manifest_of(tmp_path / "quick", PROJECTS[name])
        quick_result = pipeline.run(quick, discovery_only=True, fast_scan=True)
        assert list(quick_result)[-1] == "check_dependencies" and "link_calls" not in quick_result
        deferred = json.loads(premap.path(quick).read_text(encoding="utf-8"))
        assert [source for source in deferred["sources"] if source.get("state") == "not_run"]  # the commands wait
        assert_pending_model(quick, name, deferred)
        # A runner is available on resume, but only step 4 can retry deferred build models.
        with mock.patch.object(premap, "write", side_effect=AssertionError("unexpected pre-map write")) as publish:
            partial = pipeline.run(quick, start="find_entry_points", stop="find_entry_points")
            assert "entry_points" in partial["find_entry_points"]
            publish.assert_not_called()
            assert premap.current(quick) == deferred
        pipeline.run(quick)
        _, alone = manifest_of(tmp_path / "alone", PROJECTS[name])
        pipeline.run(alone)
    ran = json.loads(premap.path(quick).read_text(encoding="utf-8"))
    assert not [source for source in ran["sources"] if source.get("state") == "not_run"]
    names = {"npm_workspace": {"mono", "a", "b"}, "uv_workspace": {"ws-app", "ws-core"}}[name]
    graph = modules.load_graph(modules.graph_name(quick))
    assert names <= {u.get("name") for u in ran["units"]}
    assert names <= {m["name"] for m in graph["modules"] if m["provenance"] == "build"}
    assert all(g["kind"] != "model_unit_missing" for report in (ran, graph) for g in report["gaps"])
    assert model(quick) == model(alone)
    assert model(alone)["units"] and model(alone)["modules"]


@pytest.mark.parametrize("name", CASES)
def test_with_no_container_every_fallback_says_where_its_data_comes_from(tmp_path, monkeypatch, name):
    """With DAODAN_CONTAINER=off every deferred tool explains its absence. The npm and frozen uv units
    wait for their models. The entry points available to flows come from the snapshot."""
    monkeypatch.setenv("DAODAN_CONTAINER", "off")
    _, manifest = manifest_of(tmp_path, PROJECTS[name])
    pipeline.run(manifest, stop="find_entry_points", discovery_only=True)
    record = json.loads(premap.path(manifest).read_text(encoding="utf-8"))
    deferred = [source for source in record["sources"] if source.get("state") == "not_run"]
    assert deferred
    said = {gap["source"]: gap for gap in record["gaps"] if gap["kind"] == "model_not_run"}
    for source in deferred:
        gap = said[source["source"]]
        assert (gap["cause"], bool(gap["remedy"])) == (container.OFF_CAUSE, True), source["source"]
    assert_pending_model(manifest, name, record)
    tools, _ = entry_points.rows(json.loads(entry_points.path(manifest).read_text(encoding="utf-8")))
    assert tools == []  # neither Noir nor a framework's tool ran
    rows, gaps = flow_entries.evidence(manifest)
    assert all(row["reader"] == "manifesto" and row["declared_in"] for row in rows)  # each with the file that declares it
    noir = [gap for gap in gaps if gap["source"].startswith("noir@") and gap["kind"] == "model_not_run"]
    assert noir and all(gap["cause"] == container.OFF_CAUSE and gap["remedy"] for gap in noir)
    from daodan.core.pipeline import plan
    actions = {action["id"]: action for action in plan.current(manifest)["actions"]}
    for source in deferred:  # the plan says it as well: the action cannot run here, with why and what to do
        action = actions[f"find_modules:{source['source']}"]
        assert (action["state"], action["gap"], bool(action["cause"]), bool(action["remedy"])) == (
            "not_possible", "model_not_run", True, True)
