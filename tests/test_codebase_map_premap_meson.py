"""The Meson source of the pre-map: `meson introspect` answers, recorded once in a Linux container, read into units.

The answers are in `tests/fixtures/premap/meson/<case>.json`, captured with Meson 1.13.1 in tests/modal_pytest.py's
image (`tests/fixtures/premap/meson/record.py`) from the project beside them (`tests/fixtures/premap/meson/<case>/`),
else the benchmark fixture of the same name (`tests/fixtures/benchmarks/project-model/fixtures/`).
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import premap  # noqa: E402
from daodan.core.premap import meson  # noqa: E402
from daodan.core import snapshot  # noqa: E402

CORPUS = ROOT / "tests/fixtures/benchmarks/project-model/fixtures"
ANSWERS = Path(__file__).with_name("fixtures") / "premap" / "meson"
LABEL = "meson@1.12.1"


def replay(name, change=None):
    stored = json.loads((ANSWERS / f"{name}.json").read_text(encoding="utf-8"))
    table = {json.dumps(run["command"], sort_keys=True): (change or (lambda c, r: r))(run["command"], run["result"])
             for run in stored["runs"]}
    return lambda commands: [table[json.dumps(command, sort_keys=True)] for command in commands]


def build(tmp_path, name, change=None):
    project = tmp_path / "proj"
    own = ANSWERS / name  # a project written for this source, beside its answers
    shutil.copytree(own if own.is_dir() else CORPUS / name, project, ignore=shutil.ignore_patterns("expected.json"))
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return premap.write(manifest, sources=(meson,), runner=replay(name, change))


def targets(record):
    return {u["name"]: u for u in record["units"] if u["kind"] == "meson-target"}


def test_each_configured_target_is_a_unit_with_its_build_file_sources_and_links(tmp_path):
    record = build(tmp_path, "sys-meson")
    units = targets(record)
    assert set(units) == {"imgconv", "img", "roundtrip"}
    app, lib, test = units["imgconv"], units["img"], units["roundtrip"]
    assert (app["root"], app["manifest"], app["source_roots"]) == (".", "meson.build", ["src"])
    assert (lib["root"], lib["manifest"], lib["source_roots"]) == ("libimg", "libimg/meson.build", ["libimg"])
    assert (test["root"], test["manifest"]) == ("tests", "tests/meson.build")
    assert app["depends_on"] == test["depends_on"] == ["img"] and lib["depends_on"] == []
    assert app["config"]["type"] == "executable" and lib["config"]["type"] == "static library"
    assert app["config"]["sources"] == ["src/main.c"] and lib["config"]["sources"] == ["libimg/img.c"]
    # what the compiler is given, Meson's own folders of each target included (`implicit_include_directories`)
    assert lib["config"]["include_dirs"] == ["libimg", "libimg/include"]
    assert app["config"]["include_dirs"] == [".", "libimg/include"]
    assert lib["config"]["build_tags"] == ["IMG_MAX_SIDE=4096", "_FILE_OFFSET_BITS=64"]
    assert all(u["sources"] == [LABEL] and u["run"]["executes_project_code"] for u in units.values())
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]
    # Meson's registered test runs roundtrip (`--tests`): the test binary is no start of the project
    assert [(t["root"], t["declared_in"], t["count"]) for t in record["tests"]] == [(".", "meson.build", 1)]
    assert [s["argv"] for s in record["starts"]] == [[f"{meson.build_folder('.')}/imgconv"]]


def test_a_meson_build_is_named_by_whether_the_configure_read_it_not_by_its_targets(tmp_path):
    """`data/meson.build`, which `subdir('data')` reads to install a file, declares no target, yet it is among the build
    files Meson's recorded configure read (`--buildsystem-files`): no gap names it, while `examples/meson.build`, which
    declares one and no `subdir()` reaches, has one alone."""
    record = build(tmp_path, "data-subdir")
    assert set(targets(record)) == {"viewer"}
    assert [g["path"] for g in record["gaps"] if g["kind"] == "model_partial"] == ["examples/meson.build"]


def test_a_failed_setup_falls_back_to_the_source_tree_answer_with_a_gap(tmp_path):
    """`meson setup` fails (a dependency it cannot find, a wrap it may not download): the targets come from
    `meson introspect meson.build`, which reads the build files without configuring, and a gap says so."""
    def fail_setup(command, result):
        setup = "setup" in " ".join(command["argv"])
        return {**result, "returncode": 1, "stdout": "", "stderr": "ERROR: Dependency \"zlib\" not found"} \
            if setup else result
    record = build(tmp_path, "sys-meson", fail_setup)
    units = targets(record)
    assert set(units) == {"imgconv", "img", "roundtrip"}
    assert units["img"]["root"] == "libimg" and units["img"]["config"]["sources"] == ["libimg/img.c"]
    [gap] = [g for g in record["gaps"] if g["kind"] == "model_partial"]
    assert gap["path"] == "." and "zlib" in gap["detail"]


def test_commands_configure_each_top_meson_folder_with_the_network_closed():
    class Inventory:
        files = ["meson.build", "lib/meson.build", "subprojects/zlib.wrap", "src/a.c"]

    class Context:
        inventory = Inventory()

    commands = meson.commands(Context())
    assert {c["cwd"] for c in commands} == {"."} and {c["phase"] for c in commands} == {"execute"}
    assert {c["tool"] for c in commands} == {"meson"} and len(commands) == 2


def test_each_cross_file_is_configured_with_the_compiler_it_names_and_its_targets_say_so(tmp_path):
    """`firmware` exists only when cross compiling; the Arm cross file's compiler comes from the preparation, the
    RISC-V one's from nowhere: its configure is a gap naming the compiler, and the host configure still counts."""
    record = build(tmp_path, "cross-file")
    units = targets(record)
    assert set(units) == {"driver", "host_tests", "firmware"}
    assert units["firmware"]["depends_on"] == ["driver"]
    assert units["firmware"]["config"]["cross_files"] == ["cross/arm-none-eabi.txt"]
    assert units["driver"]["config"]["cross_files"] == ["cross/arm-none-eabi.txt"]
    assert "cross_files" not in units["host_tests"]["config"]
    [gap] = [g for g in record["gaps"] if g["kind"] == "model_failed"]
    assert gap["cross_file"] == "cross/riscv.ini" and "riscv64-unknown-elf-gcc" in gap["detail"]
    assert [g["path"] for g in record["gaps"] if g["kind"] == "no_tests"] == ["meson.build"]


def test_commands_configure_each_cross_file_with_the_needs_of_its_compilers():
    texts = {"meson.build": "project('a', 'c')\n",
             "cross/arm.txt": "[binaries]\nc = 'arm-none-eabi-gcc'\n[host_machine]\nsystem = 'none'\n",
             "native.ini": "[binaries]\nc = 'gcc'\n# [host_machine]\n", "doc/notes.txt": "x",
             "cross/second.ini": "[host_machine]\nsystem = 'none'\n[binaries]\ncpp = ['arm-none-eabi-g++', '-v']",
             "cross/other.ini": "[constants]\nc = 'arm-none-eabi-gcc'\n[host_machine]\nsystem = 'none'"}

    class Inventory:
        files = list(texts)
        headers = dict.fromkeys(texts)
        text = staticmethod(texts.__getitem__)

    class Context:
        inventory = Inventory()

    commands = meson.commands(Context())
    cross = [c for c in commands if "--cross-file" in c["argv"][2]]
    assert [(c["argv"][-1], c.get("needs")) for c in cross] == [
        ("cross/arm.txt", ["arm-none-eabi"]), ("cross/other.ini", None), ("cross/second.ini", ["arm-none-eabi"])]


def test_a_computed_cross_compiler_leaves_setup_to_meson_and_reports_the_preparation_gap():
    class Inventory:
        files = ["meson.build", "target.ini", "malformed.ini"]
        text = staticmethod({"target.ini": "[host_machine]\n[binaries]\nc = prefix + 'gcc'",
                             "malformed.ini": "[host_machine]\nbroken"}.__getitem__)

    class Context:
        inventory = Inventory()

    commands = meson.commands(Context())
    assert commands[-1]["argv"][-1] == "target.ini" and "needs" not in commands[-1]
    result = {"returncode": 0, "stdout": '{"targets": []}', "stderr": ""}
    # A runner can reuse identical results. Successful setup still owns the introspection.
    gaps = meson.read(Context(), commands, [result] * len(commands))["gaps"]
    assert [gap["path"] for gap in gaps] == ["malformed.ini", "target.ini"]
    malformed, computed = gaps
    assert malformed["path"] == "malformed.ini" and "INI" in malformed["detail"] and malformed["remedy"]
    assert computed["path"] == "target.ini" and "[binaries] c" in computed["detail"] and computed["remedy"]


def test_meson_read_emits_tests_starts_builds_and_command_files():
    class Inventory:
        files = ["meson.build", "src/main.c", "tests/t.c"]
        headers = dict.fromkeys(files, {})
        text = staticmethod(lambda _rel: "")

    class Context:
        inventory = Inventory()

    cmds = meson.commands(Context())
    payload = {
        "projectinfo": {"descriptive_name": "demo"},
        "targets": [
            {"name": "demo", "id": "demo@exe", "type": "executable", "defined_in": "/work/meson.build",
             "filename": ["/tmp/b/demo"], "target_sources": [{"sources": ["/work/src/main.c"], "parameters": []}]},
            {"name": "t_demo", "id": "t_demo@exe", "type": "executable", "defined_in": "/work/meson.build",
             "filename": ["/tmp/b/t_demo"], "target_sources": [{"sources": ["/work/tests/t.c"], "parameters": []}]},
        ],
        "tests": [{"name": "unit", "cmd": ["/tmp/b/t_demo"], "depends": ["t_demo@exe"]}],
    }
    read = meson.read(Context(), cmds, [
        {"returncode": 0, "stdout": json.dumps(payload), "stderr": "", "root": "/work"},
        {"returncode": 0, "stdout": json.dumps(payload), "stderr": "", "root": "/work"},
    ])
    facts = read["facts"]
    assert facts["tests"] == [{"root": ".", "runner": "meson test", "declared_in": "meson.build", "count": 1}]
    assert [s["argv"] for s in facts["starts"]] == [[f"{meson.build_folder('.')}/demo"]]
    assert [b["argv"] for b in facts["builds"]] == [["meson", "compile", "-C", meson.build_folder(".")]]
    names = {n["name"] for cf in facts["command_files"] for n in cf["nodes"]}
    assert names == {"demo", "t_demo", "test:unit"}


def test_a_meson_build_no_configure_read_is_a_partial_model_of_its_own():
    """`subdir('examples')` behind an option that is off: Meson's list of the build files it read (`--buildsystem-files`)
    leaves `examples/meson.build` out, so its targets are unknown and a gap names it; `firmware/meson.build`, read by the
    cross configure alone, is read."""
    texts = {"meson.build": "", "examples/meson.build": "", "firmware/meson.build": "",
             "cross/arm.txt": "[host_machine]\nsystem = 'none'\n"}

    class Inventory:
        files = list(texts)
        headers = dict.fromkeys(texts, {})
        text = staticmethod(texts.__getitem__)

    class Context:
        inventory = Inventory()

    def answer(*files):
        return {"returncode": 0, "stderr": "", "root": "/work", "stdout": json.dumps(
            {"targets": [], "projectinfo": {}, "tests": [], "buildsystem_files": [f"/work/{f}" for f in files]})}
    commands = meson.commands(Context())
    assert [c["argv"][-1] for c in commands][-1] == "cross/arm.txt"
    read = meson.read(Context(), commands, [answer("meson.build"), {**answer(), "stdout": '{"targets": []}'},
                                            answer("meson.build", "firmware/meson.build")])
    [gap] = [g for g in read["gaps"] if g["kind"] == "model_partial"]
    assert (gap["path"], gap["detail"]) == ("examples/meson.build",
                                            "no configure read this meson.build: its targets are unknown")
    assert "subdir()" in gap["remedy"]


def test_the_packages_the_setup_lacked_are_an_installation_of_each_command(tmp_path):
    """The container installed them before `meson setup` passed (`container_runner`)."""
    def given(command, result):
        return {**result, "packages": ["libgtk-4-dev"]} if command["argv"][0] == "sh" else result
    record = build(tmp_path, "sys-meson", given)
    [step] = record["ci_steps"]  # the start and the tests are of the same folder
    assert step["packages"] == ["libgtk-4-dev"] and step["needed"] and (step["cwd"], step["site"]) == (".", "meson.build")
    assert [p["name"] for p in record["packages"] if p["ecosystem"] == "apt"] == ["libgtk-4-dev"]


def test_a_program_meson_installs_and_a_desktop_entry_opens_is_a_start_of_the_installed_file(tmp_path):
    """**Example.** Meson installs `shop-till`, a Python script, and `shop-stock`, a link to a JavaScript one, in
    `/usr/bin`, and a `.desktop` file opens each: they are starts with a window, beside `shop-scale`, a compiled target
    with its own entry. `shop-export` has no entry, `shop-report` writes in a terminal and `shop-watch` is installed
    outside the programs: none is a start."""
    record = build(tmp_path, "installed-programs")
    folder = meson.build_folder(".")
    assert {one["declared_in"]: (one["argv"], one.get("surface"), one.get("surface_declared_in")) for one in record["starts"]} == {
        "meson.build#shop-scale": ([f"{folder}/shop-scale"], "desktop", "data/com.example.scale.desktop"),
        "meson.build#shop-stock": (["/usr/bin/shop-stock"], "desktop", "data/com.example.stock.desktop"),
        "meson.build#shop-till": (["/usr/bin/shop-till"], "desktop", "data/com.example.till.desktop")}
    # the folder the installation reads is built once, whichever of its programs starts
    assert [(one["root"], one["argv"]) for one in record["builds"]] == [(".", ["meson", "compile", "-C", folder])]


def test_a_project_that_only_installs_scripts_is_built_before_its_start():
    """A GNOME program in Python has no executable target: its build is still what writes the script and its resources."""
    declared, gaps = meson._declared("till", {"targets": [], "installed": {"/work/till/b/shop-till": "/usr/bin/shop-till"}},
                                     lambda path, base: path, True, {"shop-till": "till/till.desktop"})
    [start], [built] = declared["starts"], declared["builds"]
    assert start["needs_build"] and (start["root"], start["argv"]) == ("till", ["/usr/bin/shop-till"]) and not gaps
    assert (built["root"], built["argv"]) == ("till", ["meson", "compile", "-C", meson.build_folder("till")])


def test_an_installed_program_is_no_start_where_the_configure_failed(tmp_path):
    """The source tree's answer has no installed files: nothing says which programs the project installs."""
    record = build(tmp_path, "installed-programs", lambda command, result: (
        {**result, "returncode": 1, "stdout": "", "stderr": "ERROR: Python too old"} if command["argv"][0] == "sh" else result))
    assert {one["declared_in"] for one in record["starts"]} <= {"meson.build#shop-scale"}
    assert [gap["kind"] for gap in record["gaps"] if gap["kind"].startswith("model_")]
