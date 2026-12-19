"""The sbt source of the pre-map: sbt's loaded build, recorded once in a Linux container, read into units.

The answers are in `tests/fixtures/premap/sbt/<case>.json`, recorded with the sbt 1.13.1 launcher on Temurin 17
by `tests/fixtures/premap/sbt/record.py`, from the projects beside them (`tests/fixtures/premap/sbt/<case>/`).
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import premap  # noqa: E402
from daodan.core.premap import sbt  # noqa: E402
from daodan.core import snapshot  # noqa: E402

ANSWERS = Path(__file__).with_name("fixtures") / "premap" / "sbt"
LABEL = "sbt@1.13.1"


def replay(name):
    stored = json.loads((ANSWERS / f"{name}.json").read_text(encoding="utf-8"))
    table = {json.dumps(run["command"], sort_keys=True): run["result"] for run in stored["runs"]}
    return lambda commands: [table[json.dumps(command, sort_keys=True)] for command in commands]


def build(tmp_path, name, sources=(sbt,)):
    project = tmp_path / "proj"
    shutil.copytree(ANSWERS / name, project)
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return premap.write(manifest, sources=sources, runner=replay(name))


def test_every_project_the_build_loads_is_a_unit_those_a_plugin_adds_too(tmp_path):
    """`core` and `api` come from an AutoPlugin's `extraProjects`: no `lazy val` of build.sbt names them."""
    record = build(tmp_path, "projects-in-code")
    units = {u["name"]: u for u in record["units"] if u["kind"] == "sbt-project"}
    assert {n: (u["root"], u["manifest"]) for n, u in units.items()} == {
        "root": (".", "build.sbt"), "core": ("modules/core", None), "api": ("modules/api", None)}
    assert units["api"]["depends_on"] == ["core"] and units["core"]["depends_on"] == []
    assert all(u["sources"] == [LABEL] for u in units.values())
    [workspace] = record["workspace"]
    assert (workspace["tool"], workspace["root"], workspace["members"]) == ("sbt", ".", ["modules/api", "modules/core"])
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]


def test_sbt_supplies_the_display_name_and_project_ids_even_for_projects_defined_in_code(tmp_path):
    readers = tuple(s for s in premap.SOURCES if not hasattr(s, "commands"))
    before = build(tmp_path / "a", "projects-in-code", sources=readers)
    after = build(tmp_path / "b", "projects-in-code", sources=(*readers, sbt))
    assert not [u for u in before["units"] if u["kind"] == "sbt-project"]
    projects = {u["name"]: u for u in after["units"] if u["kind"] == "sbt-project"}
    assert projects.keys() == {"root", "core", "api"}
    assert projects["root"]["display_name"] == "shop"
    assert projects["api"]["depends_on"] == ["core"]
    assert all(unit["sources"] == [LABEL] for unit in projects.values())


def test_a_build_that_does_not_load_is_a_gap_and_states_no_unit():
    command = {"tool": "sbt", "argv": ["sh", "-c", sbt.SCRIPT], "cwd": ".", "env": {}, "phase": "prepare"}
    record = sbt.read(None, [command], [{"returncode": 1, "root": "/work", "stdout": "",
                                         "stderr": "[error] Type error in expression"}])
    assert record["facts"] == {} and record["gaps"][0]["kind"] == "model_failed"


def test_commands_load_each_top_build_with_the_registries_open():
    def commands(files):
        class Inventory:
            pass
        Inventory.files = files

        class Context:
            inventory = Inventory()
        return [(c["cwd"], c["phase"], c["argv"][:2]) for c in sbt.commands(Context())]

    assert commands(["build.sbt", "project/build.properties", "tools/build.sbt"]) == [(".", "prepare", ["sh", "-c"])]
    assert commands(["a/build.sbt", "b/project/build.properties"]) == [
        ("a", "prepare", ["sh", "-c"]), ("b", "prepare", ["sh", "-c"])]


def test_sbt_read_emits_command_files_builds_and_tests(tmp_path):
    record = build(tmp_path, "projects-in-code")
    assert [b["argv"] for b in record["builds"]] == [["sbt", "-batch", "-no-colors", "compile"]]
    assert [t["argv"] for t in record["tests"]] == [["sbt", "-batch", "-no-colors", "test"]]
    nodes = {n["name"]: n for cf in record["command_files"] for n in cf["nodes"]}
    assert {"root:compile", "root:test", "core:compile", "api:test"} <= set(nodes)
    assert nodes["api:test"]["call"] == ["sbt", "-batch", "-no-colors", "api/test"]


def test_a_project_of_another_build_is_shown_with_its_build_s_uri(tmp_path):
    """`libcore` is a project of the build in `lib dir/`, which a `ProjectRef` loads beside the root build: `projects`
    lists it under that build's URI and its `show` names that URI, so it is the unit the root project depends on. Its
    command nodes name it from the root build by that build's folder, as sbt resolves a bare id in the root build only,
    encoded as in the URI (`lib%20dir`): sbt's key parser reads no space. sbt's answer to that form, recorded beside the
    runs, is libcore's folder."""
    record = build(tmp_path, "project-ref")
    units = {u["name"]: (u["root"], u["manifest"], u["depends_on"]) for u in record["units"] if u["kind"] == "sbt-project"}
    assert units == {"root": (".", "build.sbt", ["libcore"]), "libcore": ("lib dir", "lib dir/build.sbt", [])}
    [workspace] = record["workspace"]
    assert (workspace["root"], workspace["members"]) == (".", ["lib dir"])
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]
    nodes = {n["name"]: n["call"] for cf in record["command_files"] for n in cf["nodes"]}
    assert (nodes["root:compile"], nodes["libcore:test"]) == (
        ["sbt", "-batch", "-no-colors", "compile"], ["sbt", "-batch", "-no-colors", "{lib%20dir}libcore/test"])
    [shown] = json.loads((ANSWERS / "project-ref.json").read_text(encoding="utf-8"))["nodes"]
    assert (shown["cwd"], shown["argv"], shown["returncode"]) == (
        ".", ["sbt", "-batch", "-no-colors", "show {lib%20dir}libcore/baseDirectory"], 0)
    assert f"[info] /work/{units['libcore'][0]}\n" in shown["stdout"]


def test_a_show_that_fails_keeps_the_projects_sbt_showed_before_it():
    """sbt stops at the first `show` that fails, `libcore`'s here: `root` and `core`, shown before it, stay units, and
    the gap names what sbt did not show."""
    stdout = "\n".join([
        "[info] set current project to shop (in build file:/work/)", "[info] In file:/work/", "[info] \t   core",
        "[info] \t * root", "[info] In file:/work/lib/", "[info] \t   libcore",
        "[info] core / thisProject", "[info] \tProject(id core, base: /work/core, configurations: List(compile))",
        "[info] thisProject", "[info] \tProject(id root, base: /work, dependencies: List(ResolvedClasspathDependency("
        "ProjectRef(file:/work/,core),None)), configurations: List(compile))"])
    command = {"tool": "sbt", "argv": ["sh", "-c", sbt.SCRIPT], "cwd": ".", "env": {}, "phase": "prepare"}
    record = sbt.read(None, [command], [{"returncode": 1, "root": "/work", "stdout": stdout,
                                         "stderr": "[error] Not a valid project ID: libcore"}])
    units = {u["name"]: (u["root"], u["depends_on"], u.get("display_name")) for u in record["facts"]["units"]}
    assert units == {"core": ("core", [], None), "root": (".", ["core"], "shop")}
    [gap] = record["gaps"]
    assert (gap["kind"], gap["path"]) == ("model_partial", ".")
    assert gap["detail"].startswith("sbt showed no thisProject of libcore: ") and "Not a valid" in gap["detail"]
