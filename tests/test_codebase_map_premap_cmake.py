"""The CMake source of the pre-map: CMake's file API answers, recorded once in a Linux container, read into units.

The answers are in `tests/fixtures/premap/cmake/<case>.json`, of the case beside them or the benchmark fixture of the
same name (`tests/fixtures/benchmarks/project-model/fixtures/`), recorded with CMake 4.4.5 by `record.py` there in
tests/modal_pytest.py's image. Those of conan-profile and sys-cpp-vcpkg-conan come from Daodan's own
(`buildpack-deps:noble`) and an earlier script (`_asked` compares what the commands ask, not the script):
conan-profile's rests on the GitHub host Daodan's preparation keeps closed; sys-cpp-vcpkg-conan's waits for a run of
`record.py` that reaches the source archives on GitHub its vcpkg ports download.
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil

import pytest

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import premap  # noqa: E402
from daodan.core.premap import cmake  # noqa: E402
from daodan.core import snapshot  # noqa: E402

CORPUS = ROOT / "tests/fixtures/benchmarks/project-model/fixtures"
ANSWERS = Path(__file__).with_name("fixtures") / "premap" / "cmake"


def _asked(command) -> str:
    """A command by what it asks (the folder, the phase, the script's arguments), not by the script's own text nor
    by what a newer script prints after it (`graph`)."""
    # The cache directory is derived from cwd and profile. Recorded runs used the old directory names.
    args = command["argv"][3:]
    del args[2 if args[0] == "cmake" else 1]
    return json.dumps({**{k: v for k, v in command.items() if k != "graph"}, "argv": args}, sort_keys=True)


def replay(name, extra=None):
    """The recorded answers; `extra(command, result)` may add to one, as a newer script prints more."""
    stored = json.loads((ANSWERS / f"{name}.json").read_text(encoding="utf-8"))
    table = {_asked(run["command"]): run["result"] for run in stored["runs"]}
    return lambda commands: [(extra or (lambda _c, r: r))(command, dict(table[_asked(command)]))
                             for command in commands]


def build(tmp_path, name, sources=(cmake,), extra=None):
    project = tmp_path / "proj"
    own = ANSWERS / name  # a project written for this source, beside its answers
    shutil.copytree(own if own.is_dir() else CORPUS / name, project, ignore=shutil.ignore_patterns("expected.json"))
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return premap.write(manifest, sources=sources, runner=replay(name, extra))


def targets(record):
    return {u["name"]: u for u in record["units"] if u["kind"] == "cmake-target"}


def test_each_target_is_a_unit_with_its_folder_sources_and_links(tmp_path):
    record = build(tmp_path, "sys-cmake-targets")
    units = targets(record)
    assert set(units) == {"calc_core", "calc"}
    core, app = units["calc_core"], units["calc"]
    assert (core["root"], core["manifest"], core["source_roots"]) == ("core", "core/CMakeLists.txt", ["core/src"])
    assert (app["root"], app["manifest"], app["depends_on"]) == ("app", "app/CMakeLists.txt", ["calc_core"])
    assert core["config"]["type"] == "STATIC_LIBRARY" and app["config"]["type"] == "EXECUTABLE"
    assert core["config"]["sources"] == ["core/src/archive.cpp", "core/src/expr.cpp"]
    assert core["config"]["include_dirs"] == ["core/include", "core/src"]
    assert app["config"]["include_dirs"] == ["core/include"]
    assert core["config"]["build_tags"] == app["config"]["build_tags"] == ["CALC_WITH_ZLIB=1"]
    assert all(u["sources"] == ["cmake@4.4.5"] and u["run"]["executes_project_code"] for u in units.values())
    assert {"tool": "cmake", "version": "3.20", "declared_in": "CMakeLists.txt#cmake_minimum_required",
            "sources": ["cmake@4.4.5"]} in record["toolchains"]
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]


def printed_replies(files: dict) -> str:
    """The reply files as the command prints them."""
    return "".join(f"{cmake.SEPARATOR}{name}\n{json.dumps(data)}\n" for name, data in files.items())


def listing(*tests, cache=()):
    """`extra` for `replay`: CTest's `--show-only=json-v1` listing `tests` in place of the recorded one, and `cache`,
    if any, as the entries of the cache-v2 reply."""
    def extra(command, result):
        if command["phase"] != "execute" or result["returncode"]:
            return result
        files = cmake.replies(result["stdout"])
        if cache:
            index = next(files[name] for name in files if name.startswith("index-"))
            files[next(o["jsonFile"] for o in index["objects"] if o["kind"] == "cache")] = {"entries": list(cache)}
        files[cmake.CTEST] = {"kind": "ctestInfo", "version": {"major": 1, "minor": 0},
                              "backtraceGraph": {"commands": ["add_test"], "files": ["/work/app/CMakeLists.txt"],
                                                 "nodes": [{"file": 0},
                                                           {"command": 0, "file": 0, "line": 4, "parent": 0}]},
                              "tests": list(tests)}
        return {**result, "stdout": printed_replies(files)}
    return extra


def test_an_executable_target_is_a_start_and_each_ctest_test_a_command_node(tmp_path):
    """CMake's own model says what the project runs: an `EXECUTABLE` target is built by its name and started from
    its artifact in the dynamic step's build folder; CTest's listing names the tests and their count."""
    record = build(tmp_path, "sys-cmake-targets", extra=listing(
        {"name": "self check", "command": ["/tmp/tmp.X/app/calc_test", "--all"], "backtrace": 1}))
    built = cmake.build_folder(".")
    [start] = record["starts"]
    assert {key: start[key] for key in ("root", "mode", "runner", "declared_in", "line", "needs_build", "argv")} == {
        "root": "app", "mode": "run", "runner": "cmake", "declared_in": "app/CMakeLists.txt", "line": 1,
        "needs_build": True, "argv": [f"{built}/app/calc"]}
    assert [(b["root"], b["argv"]) for b in record["builds"]] == [("app", ["cmake", "--build", built])]
    assert [(t["root"], t["runner"], t["count"]) for t in record["tests"]] == [(".", "ctest", 1)]
    [listed] = record["command_files"]
    assert listed["path"] == "CMakeLists.txt"
    assert [(n["name"], n["file"], n["line"], n["call"]) for n in listed["nodes"]] == [
        ("calc", "app/CMakeLists.txt", 1, ["cmake", "--build", "build", "--target", "calc"]),
        ("test:self check", "app/CMakeLists.txt", 4, ["ctest", "--test-dir", "build", "-R", "^self\\ check$"])]


def test_a_program_that_qt_s_own_command_adds_is_declared_where_the_project_calls_it(tmp_path):
    """The stack CMake 3.28.3 gives for `qt_add_executable` in `src/CMakeLists.txt`, with Ubuntu 24.04's Qt 6.4.2: the
    innermost calls are in Qt's file, and the first one of the project is the declaration."""
    macros = "/usr/lib/x86_64-linux-gnu/cmake/Qt6Core/Qt6CoreMacros.cmake"
    stack = {"commands": ["add_executable", "_qt_internal_create_executable", "qt6_add_executable", "qt_add_executable"],
             "files": [macros, "app/CMakeLists.txt"],
             "nodes": [{"file": 1}, {"command": 3, "file": 1, "line": 2, "parent": 0},
                       {"command": 2, "file": 0, "line": 711, "parent": 1}, {"command": 1, "file": 0, "line": 548, "parent": 2},
                       {"command": 0, "file": 0, "line": 584, "parent": 3}]}

    def called(stack):
        def extra(command, result):
            if command["phase"] != "execute" or result["returncode"]:
                return result
            files = cmake.replies(result["stdout"])
            files.update({name: {**data, "backtrace": 4, "backtraceGraph": stack} for name, data in files.items()
                          if name.startswith("target-") and data["name"] == "calc"})
            return {**result, "stdout": printed_replies(files)}
        return extra

    [start] = build(tmp_path / "qt", "sys-cmake-targets", extra=called(stack))["starts"]
    assert (start["declared_in"], start["line"]) == ("app/CMakeLists.txt", 2)
    # a stack with no file of the project: the configured folder's own
    [start] = build(tmp_path / "none", "sys-cmake-targets", extra=called({**stack, "files": [macros, macros]}))["starts"]
    assert start["declared_in"] == "CMakeLists.txt" and "line" not in start


def test_a_test_s_own_program_is_no_start_and_no_test_is_a_gap_naming_the_options_left_off(tmp_path):
    record = build(tmp_path, "sys-cmake-targets", extra=listing(
        {"name": "calc", "command": ["/tmp/tmp.X/app/calc"], "backtrace": 1}))
    assert not record.get("starts") and [t["count"] for t in record["tests"]] == [1]
    unbuilt = build(tmp_path / "unbuilt", "sys-cmake-targets", extra=listing({"name": "calc", "backtrace": 1}))
    assert len(unbuilt["starts"]) == 1 and [t["count"] for t in unbuilt["tests"]] == [1]  # CTest names no program
    record = build(tmp_path / "none", "sys-cmake-targets", extra=listing(cache=[
        {"name": "CALC_TESTS", "type": "BOOL", "value": "OFF", "properties": [{"name": "HELPSTRING", "value": "t"}]},
        {"name": "CALC_ON", "type": "BOOL", "value": "ON", "properties": []},
        {"name": "CALC_HIDDEN", "type": "BOOL", "value": "OFF", "properties": [{"name": "ADVANCED", "value": "1"}]},
        {"name": "CMAKE_COLOR_MAKEFILE", "type": "BOOL", "value": "OFF", "properties": []}]))
    assert [t["count"] for t in record["tests"]] == [0]
    [gap] = [g for g in record["gaps"] if g["kind"] == "no_tests"]
    assert gap["path"] == "CMakeLists.txt" and gap["detail"].endswith("the options it declares off: CALC_TESTS")


def test_projects_subdirectories_and_targets_all_come_from_the_file_api(tmp_path):
    project = tmp_path / "proj"
    shutil.copytree(CORPUS / "sys-cmake-targets", project, ignore=shutil.ignore_patterns("expected.json"))
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    sources = (premap.module_graph, cmake)
    pending = premap.write(manifest, sources=sources)
    assert not pending["units"] and not pending.get("workspace")
    assert any(g["kind"] == "model_not_run" and g["source"] == premap.label(cmake) for g in pending["gaps"])
    record = premap.write(manifest, sources=sources, runner=replay("sys-cmake-targets"))
    assert sorted((u["root"], u["name"], u["kind"]) for u in record["units"]) == [
        (".", "calc", "cmake-project"), ("app", "calc", "cmake-target"), ("core", "calc_core", "cmake-target")]
    assert all(u["sources"] == [premap.label(cmake)] for u in record["units"])
    assert record["workspace"] == [{"tool": "cmake", "root": ".", "manifest": "CMakeLists.txt",
                                    "members": ["app", "core"], "sources": [premap.label(cmake)]}]


def test_nested_directories_share_the_configure_root_given_to_clang(tmp_path):
    from daodan.core.indexers import clang

    def nested(command, result):
        replies = cmake.replies(result["stdout"])
        model = next(data for key, data in replies.items() if key.startswith("codemodel-"))
        directories = model["configurations"][0]["directories"]
        top = next(d for d in directories if d["source"] == ".")
        core = next(i for i, d in enumerate(directories) if d["source"] == "core")
        top["childIndexes"].remove(core)
        top["childIndexes"].append(len(directories))
        directories.append({"source": "src", "childIndexes": [core]})
        directories[core]["source"] = "src/core"
        return {**result, "stdout": printed_replies(replies)}

    record = build(tmp_path, "sys-cmake-targets", extra=nested)
    assert record["workspace"][0]["members"] == ["app", "src", "src/core"]
    assert targets(record)["calc_core"]["root"] == "src/core"
    assert clang.configure_roots(record["units"], record["workspace"]) == (["."], [])


def test_an_interface_library_is_a_unit_and_its_users_depend_on_it(tmp_path):
    units = targets(build(tmp_path, "sys-cpp-header-only"))
    assert set(units) == {"ringbuf", "ringbuf_tests"}
    assert units["ringbuf"]["config"]["type"] == "INTERFACE_LIBRARY" and units["ringbuf"]["root"] == "."
    assert units["ringbuf_tests"]["depends_on"] == ["ringbuf"]
    assert units["ringbuf_tests"]["config"]["include_dirs"] == ["include"]


def test_targets_of_folders_below_the_top_keep_their_own_folder(tmp_path):
    units = targets(build(tmp_path, "sys-c-macro-annotations"))
    assert {n: (u["root"], u["depends_on"]) for n, u in units.items()} == {
        "zmini": ("c", []), "zminipp": ("cpp", ["zmini"])}
    assert units["zminipp"]["config"]["include_dirs"] == ["cpp", "include"]


def test_each_configure_preset_is_configured_with_the_compiler_its_toolchain_file_names(tmp_path):
    """`host` builds the driver and the tests; `cortex-m4`'s toolchain file sets arm-none-eabi-gcc, which the
    preparation brings, and defines `sensor_fw`, built only when cross compiling. CMake lists both."""
    record = build(tmp_path, "sys-cmake-presets")
    units = targets(record)
    assert set(units) == {"sensor_driver", "sensor_tests", "sensor_fw"}
    assert units["sensor_fw"]["depends_on"] == ["sensor_driver"] and units["sensor_fw"]["root"] == "firmware"
    assert units["sensor_driver"]["config"]["presets"] == ["cortex-m4", "host"] or \
        sorted(units["sensor_driver"]["config"]["presets"]) == ["cortex-m4", "host"]
    assert units["sensor_tests"]["config"]["presets"] == ["host"]
    assert units["sensor_fw"]["config"]["presets"] == ["cortex-m4"]
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]


def test_the_presets_configured_are_those_cmake_lists_and_presets_it_cannot_read_are_a_gap(tmp_path):
    """CMake's own listing (`cmake --list-presets=configure`): `x64-debug` inherits a condition false on Linux and is
    not configured, `from-include` comes from the file `include` names; `tools/gen`'s presets file has a trailing
    comma, which CMake refuses, and the plain configure of that folder still gives its target."""
    record = build(tmp_path, "presets-conditions")
    units = targets(record)
    assert sorted(units["cond"]["config"]["presets"]) == ["from-include", "linux-debug", "with space"]
    assert "presets" not in units["gen"]["config"] and units["gen"]["root"] == "tools/gen"
    [gap] = [g for g in record["gaps"] if g["kind"] == "manifest_unreadable"]
    assert gap["path"] == "tools/gen/CMakePresets.json" and "CMakePresets.json:1: Syntax error" in gap["detail"]
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]


STAND_IN = """#!/bin/sh
[ "$1" = --list-presets=configure ] && exec printf '%s\\n' 'Available configure presets:' '' \\
  '  "small"  - Small "one"' '  "big"' '  "after"'
while [ $# -gt 0 ]; do case "$1" in -B) b="$2"; shift;; big) kill -9 $$;; esac; shift; done
mkdir -p "$b/.cmake/api/v1/reply" && echo '{}' > "$b/.cmake/api/v1/reply/index-0.json"
"""


def test_a_preset_configure_the_memory_limit_kills_is_the_status_of_the_listing_command(tmp_path):
    """Each preset's answer stands on its own, after its name and status; a configure killed (137) is the command's
    status, the one `premap._killed` reads as the memory limit, and the presets after it are still configured. The
    stand-ins for `cmake` and `ctest` are shaped by hand: CMake's listing as it prints it, a kill no real one makes."""
    import subprocess
    for name, text in (("cmake", STAND_IN), ("ctest", "#!/bin/sh\nexit 1\n")):
        (tmp_path / name).write_text(text, encoding="utf-8")
        (tmp_path / name).chmod(0o755)
    command = {"tool": "cmake", "argv": ["sh", "-c", cmake.LISTED, "presets", "root"], "cwd": ".", "env": {},
               "phase": "execute"}
    done = subprocess.run(command["argv"], cwd=tmp_path, capture_output=True, text=True,
                          env={"PATH": f"{tmp_path}:/usr/bin:/bin"})
    assert done.returncode == 137
    gaps = []
    listed = cmake._listed(command, {"returncode": done.returncode, "stdout": done.stdout, "stderr": done.stderr}, gaps)
    assert [(c["argv"][4], r["returncode"]) for c, r in listed] == [("small", 0), ("big", 137), ("after", 0)]
    assert not gaps and all(c["argv"][2:4] == [cmake.SCRIPT, "cmake"] for c, _ in listed)
    assert "index-0.json" in cmake.replies(listed[0][1]["stdout"])


def test_a_project_below_the_top_that_no_one_adds_is_configured_on_its_own(tmp_path):
    record = build(tmp_path, "nested-project")
    units = targets(record)
    assert {n: (u["root"], u["manifest"]) for n, u in units.items()} == {
        "core": ("core", "core/CMakeLists.txt"), "gen": ("tools/gen", "tools/gen/CMakeLists.txt")}
    assert {"tool": "cmake", "version": "3.20", "declared_in": "tools/gen/CMakeLists.txt#cmake_minimum_required",
            "sources": ["cmake@4.4.5"]} in record["toolchains"]
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]


def printed(manager, answers):
    """`extra` for `replay`: the resolution `cmake.GRAPHS[manager]` prints after the install, as the tool prints it."""
    said = "".join(f"{cmake.SEPARATOR}{name}\n{json.dumps(answer)}\n" for name, answer in answers.items())
    return lambda command, result: {**result, "stdout": (result.get("stdout") or "") + said} \
        if command.get("graph") == manager else result


# `vcpkg list --x-json` and `vcpkg x-package-info --x-installed --x-json` of the fixture's install (vcpkg 2026.03)
VCPKG_LIST = {"fmt:x64-linux": {"package_name": "fmt", "triplet": "x64-linux", "version": "10.1.1", "port_version": 2,
                                "features": [], "desc": ["{fmt} is an open-source formatting library"]},
              "vcpkg-cmake:x64-linux": {"package_name": "vcpkg-cmake", "triplet": "x64-linux", "version": "2024-04-23",
                                        "port_version": 0, "features": [], "desc": [""]},
              "zlib:x64-linux": {"package_name": "zlib", "triplet": "x64-linux", "version": "1.3.1", "port_version": 0,
                                 "features": [], "desc": ["A compression library"]}}
VCPKG_INFO = {"results": {"fmt:x64-linux": {"version-string": "10.1.1", "port-version": 2, "triplet": "x64-linux",
                                            "dependencies": ["vcpkg-cmake:x64-linux"]},
                          "vcpkg-cmake:x64-linux": {"version-date": "2024-04-23", "triplet": "x64-linux"},
                          "zlib:x64-linux": {"version": "1.3.1", "triplet": "x64-linux",
                                             "dependencies": ["vcpkg-cmake:x64-linux"]}}}


def test_vcpkg_installs_the_manifest_before_the_configure_and_wins_over_conan(tmp_path):
    """vcpkg.json and conanfile.txt both declared, no preset naming one: vcpkg, with a `choice` gap; what it
    installed (its installed tree, `vcpkg list` and `x-package-info`) is the root's `package_graphs` entry."""
    record = build(tmp_path, "sys-cpp-vcpkg-conan",
                   extra=printed("vcpkg", {"vcpkg-list": VCPKG_LIST, "vcpkg-info": VCPKG_INFO}))
    [imgtool] = targets(record).values()
    assert (imgtool["name"], imgtool["root"], imgtool["config"]["sources"]) == ("imgtool", "src", ["src/main.cpp"])
    [choice] = [g for g in record["gaps"] if g["kind"] == "choice"]
    assert "vcpkg prepares" in choice["detail"]
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]
    [graph] = record["package_graphs"]
    assert (graph["ecosystem"], graph["path"]) == ("vcpkg", "vcpkg.json")
    assert [(node["name"], node["version"], [edge["to"] for edge in node["dependencies"]]) for node in graph["nodes"]] == [
        ("imgtool", "0.4.0", [1, 3]), ("fmt", "10.1.1#2", [2]), ("vcpkg-cmake", "2024-04-23", []),
        ("zlib", "1.3.1", [2])]
    assert graph["nodes"][0]["manifest"] == "vcpkg.json"


def test_a_restore_that_prints_no_resolution_is_a_partial_model_of_its_root(tmp_path):
    record = build(tmp_path, "sys-cpp-vcpkg-conan", extra=printed("vcpkg", {"vcpkg-list": VCPKG_LIST}))
    assert "package_graphs" not in record
    [gap] = [g for g in record["gaps"] if g["kind"] == "model_partial" and "installed" in g.get("detail", "")]
    assert gap["path"] == "." and "vcpkg installed the dependencies" in gap["detail"]


def test_conan_installs_the_lockfile_before_the_configure(tmp_path):
    """Conan's graph at the install's settings is the root's `package_graphs` entry: an edge to each direct
    requirement, a tool requirement's node in the `build` context."""
    record = build(tmp_path, "conan-only")
    [imgtool] = targets(record).values()
    assert (imgtool["name"], imgtool["root"]) == ("imgtool", "src")
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_") or g["kind"] == "choice"]
    [graph] = record["package_graphs"]
    assert (graph["ecosystem"], graph["path"], graph["nodes"][0]["manifest"]) == (
        "conan", "conanfile.txt", "conanfile.txt")
    assert [(node["name"], node["version"], node.get("context"), [e["to"] for e in node["dependencies"]])
            for node in graph["nodes"]] == [
        ("proj", None, None, [1, 2, 3]), ("fmt", "10.2.1", None, []), ("zlib", "1.3.1", None, []),
        ("cmake", "3.28.1", "build", [])]


def test_conan_s_restore_for_the_dynamic_step_builds_the_project_debug_on_release_dependencies():
    """ConanCenter has Release binaries; the dynamic step's configure is Debug: the project's own build type is
    Debug (`&:`), for which CMakeDeps writes the dependencies' files, on their Release binaries."""
    assert cmake.CONAN == cmake.conan("Release") and "&:" not in cmake.CONAN
    debug = cmake.conan("Debug")
    assert '-s build_type=Release -s "&:build_type=Debug"' in debug
    assert 'set(CMAKE_BUILD_TYPE Debug CACHE STRING' in debug and "MAP_IMPORTED" not in debug


def test_a_preset_whose_compiler_no_need_brings_is_a_gap_naming_it(tmp_path):
    """The preset's toolchain file names a compiler no need brings: CMake's error names it; the plain configure
    still gives its target."""
    record = build(tmp_path, "unknown-compiler")
    assert set(targets(record)) == {"probe"}
    [gap] = [g for g in record["gaps"] if g["kind"] == "model_failed"]
    assert gap["preset"] == "riscv" and "riscv64-unknown-elf-gcc" in gap["detail"]


def test_commands_prepare_the_dependencies_and_the_compilers_first():
    texts = {"CMakeLists.txt": "project(a)\n", "vcpkg.json": "{}", "conanfile.txt": "[requires]\n",
             "CMakePresets.json": json.dumps({"configurePresets": [
                 {"name": "base", "hidden": True, "toolchainFile": "${sourceDir}/cmake/arm.cmake"},
                 {"name": "m4", "inherits": "base"}, {"name": "host", "toolchainFile": "cmake/host.cmake"},
                 {"name": "conan", "cacheVariables": {"CMAKE_TOOLCHAIN_FILE": "build/conan_toolchain.cmake"}}]}),
             "cmake/arm.cmake": 'SET(CMAKE_C_COMPILER\n  "arm-none-eabi-gcc")\n', "lib/conanfile.py": "",
             "cmake/host.cmake": "# set(CMAKE_C_COMPILER arm-none-eabi-gcc)\n"
                                 'message("set(CMAKE_CXX_COMPILER arm-none-eabi-g++)")\n',
             "lib/CMakeLists.txt": "project(l)\n"}

    class Inventory:
        files = list(texts)
        headers = dict.fromkeys(texts)
        text = staticmethod(texts.__getitem__)

    class Context:
        inventory = Inventory()

    commands = cmake.commands(Context())
    first, *configures = [c for c in commands if c["cwd"] == "."]
    assert (first["argv"][3], first["phase"], first["needs"]) == ("prepare", "prepare", ["conan"])
    assert "conan prepares" in first["choice"]
    assert [(c["argv"][3], c.get("needs")) for c in configures] == [("cmake", None), ("presets", ["arm-none-eabi"])]
    lib = [c for c in commands if c["cwd"] == "lib"]
    assert lib[0]["needs"] == ["conan"] and "choice" not in lib[0]


def test_commands_configure_the_tops_the_projects_below_them_and_the_presets_cmake_lists():
    texts = {"CMakeLists.txt": "project(a)\nadd_subdirectory(lib)\n", "lib/CMakeLists.txt": "add_library(l l.c)\n",
             "doc/CMakeLists.txt": "#[[\nproject(comment)\n]]\nmessage(\"\nproject(string)\n\")\n",
             "macro/CMakeLists.txt": "function(example)\nproject(example)\nendfunction()\n",
             "tools/gen/CMakeLists.txt": "cmake_minimum_required(VERSION 3.20)\n  Project (gen C)\n",
             "CMakePresets.json": '{"configurePresets": [{"name": "base", "hidden": true}, {"name": "dev"}]}',
             "tools/gen/labels.desktop": "[Desktop Entry]\nType=Application\nExec=labels %f\n",
             "server.desktop": "[Desktop Entry]\nType=Application\nExec=server --all\n"}

    class Inventory:
        files = [*texts, "src/a.c"]
        headers = dict.fromkeys(texts)
        text = staticmethod(texts.__getitem__)

    class Context:
        inventory = Inventory()

    commands = cmake.commands(Context())
    assert [(c["cwd"], c["argv"][3]) for c in commands] == [(".", "cmake"), (".", "presets"), ("tools/gen", "cmake")]
    assert {c["phase"] for c in commands} == {"execute"} and {c["tool"] for c in commands} == {"cmake"}
    # the program of the menu that the runner looks for in what each folder builds
    assert [c.get("opens") for c in commands] == [["labels"], None, ["labels"]]


@pytest.mark.parametrize("presets", [
    '{"configurePresets": [{"name": "dev"},]}', "[]", '{"configurePresets": ["dev"]}',
    '{"configurePresets": [{"displayName": "dev"}]}'], ids=["trailing-comma", "list", "names", "no-name"])
def test_a_presets_file_that_is_no_json_leaves_the_plain_configure_and_the_restore_to_plan(presets):
    """A trailing comma in CMakePresets.json, or JSON of another shape than presets: CMake refuses its presets (its
    listing is the file's gap), never `cmake -S . -B`, which does not read it. The top keeps its plain configure and its
    restore (vcpkg, both managers declared and no preset read); the other top is planned as before."""
    texts = {"CMakeLists.txt": "project(a)\n", "vcpkg.json": "{}", "conanfile.txt": "[requires]\n",
             "CMakePresets.json": presets, "tools/CMakeLists.txt": "project(t)\n",
             "tools/CMakePresets.json": '{"configurePresets": [{"name": "dev"}]}'}

    class Inventory:
        files = list(texts)
        headers = dict.fromkeys(texts)
        text = staticmethod(texts.__getitem__)

    class Context:
        inventory = Inventory()

    commands = cmake.commands(Context())
    assert [(c["cwd"], c["argv"][3]) for c in commands] == [
        (".", "prepare"), (".", "cmake"), (".", "presets"), ("tools", "cmake"), ("tools", "presets")]
    assert commands[0]["needs"] == ["vcpkg"] and not [c for c in commands if c.get("gaps")]


def test_a_restore_that_fails_is_a_gap_naming_the_manager_and_the_reason():
    """The prepare command's answer is shaped by hand: a real vcpkg failure needs a port that does not build."""
    prepare = {"tool": "cmake", "argv": ["sh", "-c", "x", "prepare", "root"], "cwd": ".", "env": {},
               "phase": "prepare", "needs": ["vcpkg"]}
    failed = {"returncode": 1, "stdout": "", "root": "/work",
              "stderr": "error: building fmt:x64-linux failed with: BUILD_FAILED\n"}
    record = cmake.read(None, [prepare], [failed])
    [gap] = [g for g in record["gaps"] if g["kind"] == "restore_failed"]
    assert (gap["manager"], gap["path"]) == ("vcpkg", ".") and "BUILD_FAILED" in gap["detail"]


CORTEX = """include(default)

[settings]
os=baremetal
arch=armv7
build_type=Release

[conf]
tools.build:compiler_executables={"c": "arm-none-eabi-gcc", "cpp": "arm-none-eabi-g++"}
"""


def test_commands_prepare_each_conan_profile_of_the_project_with_its_compilers():
    """A `profiles` folder holds Conan profiles: each is its own install (`-pr:h`) and its own configure; a profile's
    compilers come with it; a file without a `[settings]` section is no profile."""
    texts = {"CMakeLists.txt": "project(a)\n", "conanfile.txt": "[requires]\n", "profiles/cortex-m4": CORTEX,
             "profiles/debug": "[settings]\nbuild_type=Debug\n[runenv]\nCC=arm-none-eabi-gcc\n"
                               '# {"c": "arm-none-eabi-gcc"}\n', "profiles/README": "# [settings]\n",
             "conan/profiles/clang": "[settings]\ncompiler=clang\n[buildenv]\nCC=clang-19\nCXX=clang++-19\n"}

    class Inventory:
        files = list(texts)
        headers = dict.fromkeys(texts)
        text = staticmethod(texts.__getitem__)

    class Context:
        inventory = Inventory()

    commands = cmake.commands(Context())
    prepares = [c for c in commands if c["argv"][3] == "prepare"]
    assert [(c["argv"][5:], c["needs"]) for c in prepares] == [
        ([], ["conan"]),
        (["conan/profiles/clang"], ["conan"]),
        (["profiles/cortex-m4"], ["conan", "arm-none-eabi"]),
        (["profiles/debug"], ["conan"])]
    assert all(c["phase"] == "prepare" for c in prepares)
    configures = [c for c in commands if c["argv"][3] == "cmake"]
    keys = [c["argv"][4] for c in prepares]
    assert len(set(keys)) == len(prepares)
    assert [c["argv"][5] for c in configures] == keys
    assert [(c.get("profile"), c.get("needs")) for c in configures] == [
        (None, None), ("conan/profiles/clang", None),
        ("profiles/cortex-m4", ["arm-none-eabi"]), ("profiles/debug", None)]


def test_cmake_build_folders_do_not_alias_other_source_paths():
    paths = [".", "root", "a/b", "a__b"]
    assert len({cmake.build_folder(path) for path in paths}) == len(paths)


def test_a_profile_install_that_fails_is_a_gap_naming_the_profile():
    """The answers are shaped by hand: what matters is where the profile lands in the gaps."""
    prepare = {"tool": "cmake", "argv": ["sh", "-c", "x", "prepare", "root--p", "profiles/p"], "cwd": ".",
               "env": {}, "phase": "prepare", "needs": ["conan"]}
    configure = {"tool": "cmake", "argv": ["sh", "-c", "x", "cmake", "", "root--p"], "cwd": ".", "env": {},
                 "phase": "execute", "profile": "profiles/p"}
    failed = {"returncode": 1, "stdout": "", "root": "/work", "stderr": "ERROR: Invalid setting 'os=Nope'\n"}
    unconfigured = {"returncode": 1, "stdout": "", "root": "/work", "stderr": "CMake Error at CMakeLists.txt:9\n"}
    record = cmake.read(None, [prepare, configure], [failed, unconfigured])
    [restore] = [g for g in record["gaps"] if g["kind"] == "restore_failed"]
    assert (restore["manager"], restore["profile"]) == ("conan", "profiles/p")
    assert restore["detail"] == "ERROR: Invalid setting 'os=Nope'"
    [model] = [g for g in record["gaps"] if g["kind"] == "model_failed"]
    assert model["profile"] == "profiles/p" and "preset" not in model


def test_a_profile_whose_packages_have_no_binary_is_a_gap_naming_it_and_the_source_host(tmp_path):
    """`profiles/debug` asks fmt as Debug: ConanCenter has no such binary, so Conan builds it from the sources its
    recipe names on GitHub, a host the preparation does not open. The project's own configure still gives
    imgtool; the profile is a gap with Conan's error, and its configure fails without fmt."""
    record = build(tmp_path, "conan-profile")
    [imgtool] = targets(record).values()
    assert "conan_profiles" not in imgtool["config"]
    [restore] = [g for g in record["gaps"] if g["kind"] == "restore_failed"]
    assert (restore["manager"], restore["profile"]) == ("conan", "profiles/debug")
    assert restore["detail"].startswith("ERROR: fmt/10.2.1") and "403 Forbidden" in restore["detail"]
    [model] = [g for g in record["gaps"] if g["kind"] == "model_failed"]
    assert model["profile"] == "profiles/debug" and "fmt" in model["detail"]


def test_the_snapshot_records_the_profiles_a_profiles_folder_holds(tmp_path):
    from daodan.core import source_files
    (tmp_path / "profiles").mkdir()
    for name in ("profiles/debug", "profiles/notes.md", "other/debug"):
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).write_text("[settings]\n", encoding="utf-8")
    found = {p.relative_to(tmp_path).as_posix() for p in source_files.iter_files(tmp_path)}
    assert "profiles/debug" in found and "other/debug" not in found


def test_unknown_nested_projects_and_dynamic_compilers_leave_actionable_gaps():
    texts = {"CMakeLists.txt": "project(base)\n", "broken/CMakeLists.txt": "project(\n",
             "conanfile.txt": "[requires]\n",
             "profiles/computed": "[settings]\n[conf]\ntools.build:compiler_executables={{ tools }}\n",
             "CMakePresets.json": '{"configurePresets": [{"name": "cross", "toolchainFile": "target.cmake"}]}',
             "target.cmake": 'set(CMAKE_C_COMPILER "${prefix}gcc")\n'}

    class Inventory:
        files = list(texts)
        headers = dict.fromkeys(texts)
        text = staticmethod(texts.__getitem__)

    class Context:
        inventory = Inventory()

    commands = cmake.commands(Context())
    assert all(c["cwd"] == "." for c in commands)
    failed = {"returncode": 1, "stdout": "", "stderr": "unable to configure"}
    result = cmake.read(Context(), commands, [failed] * len(commands))
    gaps = {g["path"]: g["detail"] for g in result["gaps"] if g["kind"] == "model_partial" and g["remedy"]}
    assert "nested CMake projects" in gaps["broken/CMakeLists.txt"]
    assert "CMAKE_C_COMPILER" in gaps["target.cmake"]
    assert "Conan" in gaps["profiles/computed"]


def test_unreadable_file_api_project_keeps_its_targets_and_explains_the_missing_project(tmp_path):
    def missing_project(command, result):
        replies = cmake.replies(result["stdout"])
        model = next(data for key, data in replies.items() if key.startswith("codemodel-"))
        model["configurations"][0]["projects"] = []
        return {**result, "stdout": printed_replies(replies)}

    record = build(tmp_path, "sys-cmake-targets", extra=missing_project)
    assert set(targets(record)) == {"calc_core", "calc"}
    assert not any(u["kind"] == "cmake-project" for u in record["units"])
    assert any(g["kind"] == "model_partial" and "top directory" in g["detail"] and g["remedy"]
               for g in record["gaps"])


def test_the_packages_the_configure_lacked_are_an_installation_of_each_start_and_of_the_tests(tmp_path):
    """The container installed them before the configure passed (`container_runner`): step 7 installs them again for each
    folder that has a command, and the dependencies of the module have them once, at the CMakeLists.txt of the top."""
    record = build(tmp_path, "sys-cmake-targets", extra=lambda _, result: {**result, "packages": ["qt6-base-dev"]})
    steps = record["ci_steps"]
    assert {step["cwd"] for step in steps} == {".", *(start["root"] for start in record["starts"])} and len(steps) > 1
    assert all(step["packages"] == ["qt6-base-dev"] and step["needed"] and step["site"] == "CMakeLists.txt" for step in steps)
    assert [(p["ecosystem"], p["name"], p["root"], p["declared_in"]) for p in record["packages"] if p["ecosystem"] == "apt"] == [
        ("apt", "qt6-base-dev", ".", "CMakeLists.txt")]


def test_a_configure_that_still_fails_says_what_was_installed_for_it(tmp_path):
    failed = {"returncode": 1, "stdout": "", "stderr": "CMake Error: no Lua", "packages": ["qt6-base-dev"]}
    record = build(tmp_path, "sys-cmake-targets", extra=lambda *_: failed)
    [gap] = [g for g in record["gaps"] if g["kind"] == "model_failed"]
    assert gap["installed"] == ["qt6-base-dev"] and not record.get("ci_steps")
    ci = {"packages": [{"ecosystem": "apt", "name": name, "root": ".", "declared_in": "ci.yml#jobs.a"}
                       for name in ("qt6-base-dev", "liblua5.4-dev")]}
    [said] = premap._prerequisites(ci, [gap], {gap["source"]})
    assert said["packages"] == ["liblua5.4-dev"]  # the CI's others: that one was there
