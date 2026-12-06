"""Replay the boxes' fallback and measure the native listings in Daodan's engine on Modal."""
from __future__ import annotations

import os
from pathlib import Path

import pytest

from daodan.core import container_runner, premap, snapshot
from daodan.core.boxes import commands, module_commands, module_graph, runnable
from daodan.core.premap import command_nodes, make, task_commands
from daodan.core.snapshot_store import open_snapshot


def _write(root: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        file = root / rel
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")


def _load(manifest: Path, record: dict) -> tuple[dict, list[str]]:
    with commands._read(manifest, {"modules": [], "edges": []}) as (project, *_), open_snapshot(manifest) as store:
        nodes, _, gaps = module_commands._nodes(project, manifest, store, record)
    return {node["id"]: node for node in nodes}, gaps


def test_native_listing_owns_its_invocation_and_falls_back_when_incomplete(tmp_path):
    project = tmp_path / "project"
    manifest = tmp_path / "map" / "manifest.sqlite"
    _write(project, {"Taskfile.yml": "version: '3'\ntasks:\n  inactive:\n    cmds: [echo inactive]\n",
                     "included.yml": "version: '3'\ntasks:\n  run:\n    cmds: [echo run]\n"})
    snapshot.read_project(project, manifest)
    native = command_nodes.tool_node("Taskfile.yml", "included.yml", 3, "extra:run", ["task", "extra:run"])
    listing = {"path": "Taskfile.yml", "nodes": [native], "partial": False}
    record = {"command_files": [listing]}

    nodes, _ = _load(manifest, record)
    assert nodes == {"Taskfile.yml:extra:run": native}
    fallback, _ = _load(manifest, {"command_files": [{**listing, "partial": True}]})
    assert fallback["Taskfile.yml:inactive"]["by"] == "static"
    assert fallback["Taskfile.yml:extra:run"]["by"] == "tool"
    old, _ = _load(manifest, {})
    assert set(old) == {"Taskfile.yml:inactive"}

    graph = {"modules": [{"id": "app", "name": "app", "kind": "project", "paths": ["."],
                          "provenance": "build", "excluded": []}]}
    assert runnable.given(manifest, graph=graph, premap_record=record)["modules"][0]["commands"] == ["extra:run"]
    start = command_nodes.tool_node("Taskfile.yml", "Taskfile.yml", 3, "build", ["task", "build"],
                                    needs=["extra:run"])
    linked = module_graph.links([start, native])
    assert linked[start["id"]][1] == {native["id"]}
    pool = {"nodes": [start, native], "edges": {ident: item[1] for ident, item in linked.items()},
            "own": set(linked), "named": set()}
    text, citable, _ = module_graph.text("app", "{}", [], [], {}, pool, {}, [], 10_000)
    assert "== Taskfile.yml " in text and "extra:run @included.yml:3 [tool]" in text
    assert citable[native["id"]]["declared_in"] == "included.yml:3"
    (project / "included.yml").write_text("version: '3'\ntasks: {}\n", encoding="utf-8")
    stale, gaps = _load(manifest, record)
    assert set(stale) == {"Taskfile.yml:inactive"}
    assert any("has changed or cannot be read" in gap for gap in gaps)


@pytest.mark.skipif(os.environ.get("DAODAN_PREMAP_SMOKE") != "1", reason="requires Daodan's container engine")
@pytest.mark.parametrize("folder", [".", "apps/shop"])
def test_native_compose_services_keep_their_own_calls_and_resolved_dependencies(tmp_path, folder):
    project = tmp_path / "project"
    manifest = tmp_path / "map" / "manifest.sqlite"
    primary = (Path(folder) / "compose.yaml").as_posix()
    override = (Path(folder) / "compose.override.yaml").as_posix()
    _write(project, {primary: "services:\n  cart:\n    image: busybox\n  db:\n    image: postgres\n",
                     override: "services:\n  cart:\n    depends_on: [db]\n"
                               "  debug:\n    image: busybox\n    profiles: [debug]\n"})
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.compose,), runner=container_runner.runner(manifest))
    [listing] = record["command_files"]
    assert listing["path"] == primary
    nodes, _ = _load(manifest, record)
    assert (nodes[f"{primary}:cart"]["by"], nodes[f"{primary}:cart"]["file"], nodes[f"{primary}:cart"]["needs"]) == (
        "tool", override, ["db"])
    assert nodes[f"{primary}:cart"]["call"] == ["docker", "compose", "up", "cart"]
    assert nodes[f"{primary}:db"]["call"] == ["docker", "compose", "up", "db"]
    assert all(nodes[f"{primary}:{name}"]["root"] == folder for name in ("cart", "db"))


@pytest.mark.skipif(os.environ.get("DAODAN_PREMAP_SMOKE") != "1", reason="requires Daodan's container engine")
@pytest.mark.parametrize("folder", [".", "apps/demo"])
def test_native_task_lists_run_in_daodan_container(tmp_path, folder):
    """Run the same decision on two project layouts, including a target Make's static reader cannot resolve."""
    project = tmp_path / "project"
    manifest = tmp_path / "map" / "manifest.sqlite"
    name = lambda file: (Path(folder) / file).as_posix()
    _write(project, {name(file): body for file, body in {
        "Makefile": "TARGET = built\nEVALUATED := $(shell touch make-read-marker)\n\n"
                    ".PHONY: $(TARGET) prepare\n$(TARGET): | prepare\n\t@echo built\nprepare:\n\t@echo prepare\n",
        "justfile": "import 'extra.just'\nmod widget\nmain: help\n    echo main\n",
        "extra.just": "help:\n    echo imported\n",
        "widget.just": "build:\n    echo module\n",
        "mise.toml": '[tasks.main]\nrun = "echo main"\ndepends = ["verify"]\n'
                     '[tasks.verify]\nrun = "echo verify"\n',
        "Taskfile.yml": "version: '3'\nincludes:\n  extra: ./extra.yml\n"
                        "tasks:\n  build:\n    deps: [extra:verify]\n    cmds: [echo main]\n",
        "extra.yml": "version: '3'\ntasks:\n  verify:\n    cmds: [echo imported]\n",
    }.items()})
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(make, *task_commands.SOURCES),
                          runner=container_runner.runner(manifest))
    failures = [gap for gap in record["gaps"] if gap["kind"] in {"model_not_run", "model_failed", "source_failed"}]
    assert not failures, failures
    files = {listing["path"]: listing for listing in record["command_files"]}
    assert set(files) == {name(file) for file in ("Makefile", "justfile", "mise.toml", "Taskfile.yml")}
    nodes, _ = _load(manifest, record)
    assert nodes[name("Makefile") + ":built"]["call"] == ["make", "built"]
    assert nodes[name("Makefile") + ":built"]["needs"] == ["prepare"]
    assert nodes[name("justfile") + ":help"]["by"] == "tool"
    assert nodes[name("justfile") + ":widget::build"]["call"] == ["just", "widget::build"]
    assert nodes[name("mise.toml") + ":main"]["needs"] == ["verify"]
    included = nodes[name("Taskfile.yml") + ":extra:verify"]
    assert (included["file"], included["line"], included["root"], included["call"]) == (
        name("extra.yml"), 3, folder, ["task", "extra:verify"])
    assert not (project / name("make-read-marker")).exists()
