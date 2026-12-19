"""Replay the boxes' fallback and measure the native listings in Daodan's engine on Modal."""
from __future__ import annotations

import json
import os
import posixpath
from pathlib import Path
from types import SimpleNamespace

import pytest

from daodan.core import container_runner, premap, snapshot
from daodan.core.delegated_tasks import commands, module_commands, module_graph, runnable
from daodan.core.premap import command_nodes, compose, dockerfile, make, task_commands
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
    assert linked[start["id"]][1] == {native["id"]: "needs"}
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
    assert (nodes[name("justfile") + ":help"]["file"], nodes[name("justfile") + ":help"]["line"]) == (
        name("extra.just"), 1)  # the recipe the dump flattens, cited in the file the justfile imports
    assert not files[name("justfile")]["partial"]
    assert nodes[name("justfile") + ":widget::build"]["call"] == ["just", "widget::build"]
    assert nodes[name("mise.toml") + ":main"]["needs"] == ["verify"]
    included = nodes[name("Taskfile.yml") + ":extra:verify"]
    assert (included["file"], included["line"], included["root"], included["call"]) == (
        name("extra.yml"), 3, folder, ["task", "extra:verify"])
    assert not (project / name("make-read-marker")).exists()


@pytest.mark.skipif(os.environ.get("DAODAN_PREMAP_SMOKE") != "1", reason="requires Daodan's container engine")
@pytest.mark.parametrize("config", [".config/mise/config.toml", "mise/config.toml"])
def test_mise_lists_the_tasks_of_a_configuration_it_reads_from_a_subfolder(tmp_path, config):
    """The snapshot and the container's copy hold `.config` (`file-formats.json`): mise, run in the folder, lists the
    tasks of its configuration there, and each runs in that folder."""
    project = tmp_path / "project"
    manifest = tmp_path / "map" / "manifest.sqlite"
    _write(project, {config: '[tasks.serve]\nrun = "echo serve"\n'})
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(task_commands.mise,), runner=container_runner.runner(manifest))
    assert not [gap for gap in record["gaps"] if gap["kind"] in {"model_failed", "command_origin_missing"}], record
    [listing] = record["command_files"]
    [node] = listing["nodes"]
    assert (listing["path"], node["file"], node["line"], node["root"], node["call"]) == (
        config, config, 1, ".", ["mise", "run", "serve"])


def _answered(stdout: dict | None) -> dict:
    return {"returncode": 0 if stdout is not None else 1, "stdout": json.dumps(stdout or {}),
            "stderr": "" if stdout is not None else 'service "checkout" has neither an image nor a build context',
            "root": "/work"}


@pytest.mark.parametrize("folder", [".", "deploy"])
def test_a_secondary_compose_file_is_layered_over_its_primary_only_where_compose_refuses_it_alone(folder):
    """Two layouts. `compose.full.yaml` adds `accounting` and changes `checkout` of the primary: Compose refuses it
    alone, so its node runs both files, `-f` in Compose's order, and `checkout` stays the primary's node.
    `compose.dev.yml` is a file of its own: Compose reads it alone, and its node names it alone. BuildKit's helper
    reads the layered file with the same files and gives the build node and the build of the service it adds."""
    at = lambda name: posixpath.join(folder, name) if folder != "." else name  # noqa: E731
    files = {at("compose.yaml"): "services:\n  checkout:\n    build: .\n",
             at("compose.full.yaml"): "services:\n  accounting:\n    image: a\n    build:\n      context: ./\n"
                                     "  checkout:\n    environment: [KAFKA_ADDR]\n",
             at("compose.dev.yml"): "services:\n  db:\n    image: postgres\n"}
    context = SimpleNamespace(inventory=SimpleNamespace(files=sorted(files), text=files.get), stated={})
    planned = compose.commands(context)
    assert [command["argv"][1:-3] for command in planned[-4:]] == [
        ["-f", "compose.dev.yml"], ["-f", "compose.yaml", "-f", "compose.dev.yml"],
        ["-f", "compose.full.yaml"], ["-f", "compose.yaml", "-f", "compose.full.yaml"]]
    assert {command["cwd"] for command in planned} == {folder}
    merged = {"services": {"checkout": {"build": {"context": "/work"}}, "accounting": {"build": {"context": "/work"}}}}
    results = [_answered({"services": {"checkout": {}}}) for _ in planned[:-4]]
    results += [_answered({"services": {"db": {}}}), _answered({"services": {"db": {}, "checkout": {}}}),
                _answered(None), _answered(merged)]
    out = compose.read(context, planned, results)
    listings = {listing["path"]: listing["nodes"] for listing in out["facts"]["command_files"]}
    assert [node["call"] for node in listings[at("compose.full.yaml")]] == [
        ["docker", "compose", "-f", "compose.yaml", "-f", "compose.full.yaml", "up", "accounting"]]
    assert [node["call"] for node in listings[at("compose.dev.yml")]] == [
        ["docker", "compose", "-f", "compose.dev.yml", "up", "db"]]
    assert [node["call"] for node in listings[at("compose.yaml")]] == [["docker", "compose", "up", "checkout"]]
    assert not [gap for gap in out.get("gaps") or () if gap["kind"] == "model_failed"]

    context.stated = {"command_files": out["facts"]["command_files"]}
    helper = [command for command in dockerfile.commands(context) if command["argv"][0] == "sh"]
    assert [command["argv"][2].rpartition("--compose ")[2] for command in helper] == [
        "compose.yaml", "compose.dev.yml", "compose.yaml compose.full.yaml"]
    built = lambda service: {"service": service, "dockerfile": "Dockerfile", "context": ".", "args": {},  # noqa: E731
                             "stages": []}
    answer = {"returncode": 0, "stdout": json.dumps({"builds": [built("accounting"), built("checkout")]}),
              "stderr": ""}
    read = dockerfile.read(context, helper[-1:], [answer])
    [listing] = read["facts"]["command_files"]
    assert [(node["id"], node["call"], node["line"]) for node in listing["nodes"]] == [
        (f"{at('compose.full.yaml')}:build:accounting",
         ["docker", "compose", "-f", "compose.yaml", "-f", "compose.full.yaml", "build", "accounting"], 4)]
    # the build of the service it adds is a fact, so no Dockerfile it builds reads as one nobody builds; no start
    assert [(build["dockerfile"], build["declared_in"]) for build in read["facts"]["docker_builds"]] == [
        (at("Dockerfile"), f"{at('compose.full.yaml')}#services.accounting.build")]
    assert "starts" not in read["facts"]
