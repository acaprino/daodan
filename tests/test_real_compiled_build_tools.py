"""Verify production build models and execute pinned upstream projects in Daodan's engine."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile

import pytest

from daodan.core import container, container_runner, egress, premap, preparation, snapshot
from daodan.core.dynamic import app, clang as clang_observer, go as go_observer, rust as rust_observer
from daodan.core.snapshot_store import open_snapshot
from real_build_tools import checkout, report


pytestmark = pytest.mark.skipif(os.environ.get("DAODAN_BUILD_TOOLS_SMOKE") != "1",
                                reason="set DAODAN_BUILD_TOOLS_SMOKE=1 to run a real container")
BUILD = f"{preparation.STATE}/coverage-build"
OGG = ("xiph/ogg", "be05b13e98b048f0b5a0f5fa8ce514d56db5f822")
ZLIB = ("madler/zlib", "51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf")  # v1.3.1
OPUS_RELEASE = ("https://downloads.xiph.org/releases/opus/opus-1.4.tar.gz",
                "c9b32b4253be5ae63d1ff16eea06b94b5f0f2951b7a02aceef58e3a3ce49c51f", "opus-1.4.tar.gz")
GTEST = "//googletest/test:gtest_unittest"
CASES = (
    ("go", "google/uuid", "0f11ee6918f41a04c201eceeadf612a377bc7fbc", "go-module", "github.com/google/uuid"),
    ("cargo", "BurntSushi/byteorder", "ec068eefa042d494475db125c4b034bd8e9e34dd", "cargo-crate", "byteorder"),
    ("cmake", *OGG, "cmake-target", "ogg"),
    ("meson", "xiph/opus", "82ac57d9f1aaf575800cf17373348e45b7ce6c0d", "meson-target", "opus"),
    ("bazel", "google/googletest", "063de7e9578f82b369302001269680b4b1553359", "bazel-target", GTEST),
    ("autotools", *OGG, "autotools-project", "libogg"),
)
COMMANDS = {
    "cmake": [
        ("configure", ["cmake", "-S", ".", "-B", BUILD, "-G", "Ninja", "-DBUILD_TESTING=ON"], "execute"),
        ("build", ["cmake", "--build", BUILD, "--parallel", "2"], "execute"),
        ("test", [f"{BUILD}/test_bitwise"], "execute"),
        ("test", [f"{BUILD}/test_framing"], "execute"),
    ],
    "meson": [
        ("configure", ["meson", "setup", "--wrap-mode", "nodownload", BUILD], "execute"),
        ("test", ["meson", "test", "-C", BUILD, "--print-errorlogs", "test_opus_api"], "execute"),
    ],
    "bazel": [
        # Fetch and test share Bazel's private cache and one container user.
        ("restore", ["bazel", "--batch", "fetch", GTEST], "execute"),
        ("test", ["bazel", "--batch", "test", "--test_output=errors", GTEST], "execute"),
    ],
    "autotools": [
        ("configure", ["autoreconf", "-fi"], "execute"),
        ("configure", ["sh", "-c", f'mkdir -p "{BUILD}" && source="$PWD" && cd "{BUILD}" && exec "$source/configure"'],
         "execute"),
        ("test", ["make", "-C", BUILD, "-j2", "check"], "execute"),
    ],
}


def _tail(answer: dict) -> str:
    return "\n".join(filter(None, ((answer.get(key) or "").strip()[-1000:] for key in ("stdout", "stderr"))))


def _opus_release_metadata(project):
    """Recreate the upstream release input lost when copying a checkout without its .git directory."""
    with tarfile.open(preparation.fetched(*OPUS_RELEASE), "r:gz") as archive:
        with archive.extractfile("opus-1.4/package_version") as version:
            (project / "package_version").write_bytes(version.read())
    subprocess.run(["git", "add", "-f", "package_version"], cwd=project, check=True, timeout=30)


def _model(manifest, source, run, repository, commit):
    observed = []

    def captured(commands, toolchains=(), refused=()):
        answers = run(commands, toolchains=toolchains, refused=refused)
        observed.extend(zip(commands, answers))
        return answers

    facts = premap.write(manifest, sources=(source,), runner=captured)
    if not observed:
        return facts
    for command, answer in observed:
        evidence = _tail(answer) if answer["returncode"] else f"{source.NAME} returned its model"
        report(source.NAME, repository, commit, "model", command["argv"], cwd=command["cwd"],
               returncode=answer["returncode"], evidence=evidence)
    return facts


def _observe_tests(tool, repository, commit, project, manifest, facts, out_dir):
    observer = go_observer if tool == "go" else rust_observer
    with open_snapshot(manifest) as store:
        inventory = premap.Context(manifest, store).inventory
        planned = observer.plan(facts, inventory.files, inventory.text)
    measured = observer.observe(project, planned, out_dir)
    runs = measured.get("runs") or []
    gaps = json.dumps([*planned["gaps"], *measured.get("gaps", [])], ensure_ascii=False)
    if not runs:
        report(tool, repository, commit, "test", observer.ARGV, gap=measured.get("cause") or gaps)
        return False
    for run in runs:
        evidence = json.dumps({key: run[key] for key in ("state", "packages", "tests") if key in run})
        report(tool, repository, commit, "test", run["argv"], cwd=run["root"],
               returncode=run["exit_code"], evidence=evidence, gap=gaps if gaps != "[]" else "")
    return all(run["state"] == "ran" and run["exit_code"] == 0 for run in runs)


def _commands(tool, repository, commit, run):
    # Autoreconf and configure use the same buildpack image as the native compiler indexer.
    commands = [{"tool": "make" if tool == "autotools" else tool, "argv": argv, "cwd": ".", "phase": stage}
                for _, argv, stage in COMMANDS[tool]]
    try:
        answers = run(commands)
    except container.Gap as error:
        for phase, argv, _ in COMMANDS[tool]:
            report(tool, repository, commit, phase, argv, gap=error.cause)
        return False
    for (phase, argv, _), answer in zip(COMMANDS[tool], answers, strict=True):
        gaps = answer.get("gaps") or []
        report(tool, repository, commit, phase, argv, returncode=answer["returncode"],
               evidence=_tail(answer), gap=json.dumps(gaps) if gaps else "")
    return all(answer["returncode"] == 0 for answer in answers)


@pytest.mark.parametrize(("tool", "repository", "commit", "kind", "name"), CASES,
                         ids=[case[0] for case in CASES])
def test_compiled_build_tools_on_upstream_projects(tmp_path, tool, repository, commit, kind, name):
    project = tmp_path / "checkout"
    checkout(project, repository, commit)
    if tool == "meson":
        _opus_release_metadata(project)
        url, digest, member = OPUS_RELEASE
        report(tool, repository, commit, "release_input", [], returncode=0,
               evidence=f"package_version from {member}, SHA-256 {digest}, {url}")
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    if tool == "bazel":
        # Approve only the production adapter's fixed public registries, for this disposable analysis.
        for host in container_runner.TOOLS["bazel"]["hosts"]:
            egress.respond(host, egress.name(project), "once")

    run = container_runner.runner(manifest)
    source = premap.autotools.MODEL if tool == "autotools" else getattr(premap, tool)
    facts = _model(manifest, source, run, repository, commit)
    named = [unit for unit in facts["units"] if unit["kind"] == kind and unit["name"] == name]
    evidence = ", ".join(sorted({unit["manifest"] for unit in named})) or json.dumps(facts.get("gaps") or [])
    report(tool, repository, commit, "discovery", [], returncode=0 if named else None,
           evidence=f"{kind} {name}: {evidence}" if named else "", gap="" if named else evidence)
    success = (_observe_tests(tool, repository, commit, project, manifest, facts, tmp_path / "run")
               if tool in {"cargo", "go"} else _commands(tool, repository, commit, run))
    assert named, facts
    assert success


@pytest.mark.parametrize(("manager", "repository", "commit", "example", "binary", "expected"), [
    pytest.param("vcpkg", "MicrosoftDocs/vcpkg-docs", "973c334dbb35771c50d87a294ee177303cbf3c1c",
                 "vcpkg/examples/snippets/manifest-mode-cmake", "fibo", "fib(10) = 55", id="vcpkg"),
    pytest.param("conan", "conan-io/examples2", "0b344688d1add58a6a4ef8d5e5f10c9f90fa1943",
                 "tutorial/consuming_packages/simple_cmake_project", "compressor", "ZLIB VERSION: 1.3.1", id="conan"),
])
def test_native_cmake_package_restore_on_upstream_projects(tmp_path, manager, repository, commit, example, binary,
                                                        expected):
    checkout_root, project = tmp_path / "checkout", tmp_path / "example"
    checkout(checkout_root, repository, commit)
    shutil.copytree(checkout_root / example, project)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    run = container_runner.runner(manifest)
    runtime = [
        ["cmake", "-C", f"{premap.cmake.PREP}/root/init.cmake", "-S", ".", "-B", BUILD, "-G", "Ninja"],
        ["cmake", "--build", BUILD, "--parallel", "2"],
        [f"{BUILD}/{binary}"],
    ]
    results = []

    def captured(commands, toolchains=(), refused=()):
        build = [{"tool": "cmake", "argv": argv, "cwd": ".", "phase": "execute"} for argv in runtime]
        all_commands = [*commands, *build]
        phases = ["restore" if manager in command.get("needs", ()) else "model" for command in commands]
        phases += ["configure", "build", "binary"]
        try:
            answers = run(all_commands, toolchains=toolchains, refused=refused)
        except container.Gap as error:
            for phase, command in zip(phases, all_commands, strict=True):
                report(manager, repository, commit, phase, command["argv"], cwd=example, gap=error.cause)
            raise
        for phase, command, answer in zip(phases, all_commands, answers, strict=True):
            verified = phase != "binary" or expected in answer["stdout"]
            gaps = answer.get("gaps") or []
            report(manager, repository, commit, phase, command["argv"], cwd=example, returncode=answer["returncode"],
                   evidence="CMake codemodel returned" if phase == "model" and answer["returncode"] == 0 else _tail(answer),
                   gap=json.dumps(gaps) if gaps else "" if verified else f"expected {expected!r}", verified=verified)
            results.append(answer["returncode"] == 0 and verified)
        return answers[:len(commands)]

    name = egress.name(project)
    with egress.analysis(name):
        for host in preparation.NEEDS[manager]["hosts"]:
            egress.respond(host, name, "once")
        facts = premap.write(manifest, sources=(premap.cmake,), runner=captured)
    target = next((unit for unit in facts["units"] if unit["kind"] == "cmake-target" and unit["name"] == binary), None)
    report(manager, repository, commit, "discovery", [], cwd=example, returncode=0 if target else None,
           evidence=f"{binary}: {target['manifest']}" if target else "",
           gap="" if target else json.dumps(facts.get("gaps") or []))
    assert target, facts
    assert results and all(results)


@pytest.mark.parametrize(("manager", "repository", "commit", "example", "binary", "expected", "dependency"), [
    pytest.param("vcpkg", "MicrosoftDocs/vcpkg-docs", "973c334dbb35771c50d87a294ee177303cbf3c1c",
                 "vcpkg/examples/snippets/manifest-mode-cmake", "fibo", "fib(10) = 55", "fmt", id="vcpkg"),
    pytest.param("conan", "conan-io/examples2", "0b344688d1add58a6a4ef8d5e5f10c9f90fa1943",
                 "tutorial/consuming_packages/simple_cmake_project", "compressor", "ZLIB VERSION: 1.3.1", "zlib",
                 id="conan"),
])
def test_cmake_package_graph_and_a_debug_start_on_the_restored_dependencies(tmp_path, manager, repository, commit,
                                                                           example, binary, expected, dependency):
    """The pre-map's restore prints what the manager resolved (`premap.cmake.GRAPHS`): the root's `package_graphs`
    entry, an edge from the project to the dependency; the dynamic step restores the root as the analyzer does,
    the project Debug (Conan's dependencies Release, mapped), then configures, builds and starts the program."""
    checkout_root, project = tmp_path / "checkout", tmp_path / "example"
    checkout(checkout_root, repository, commit)
    shutil.copytree(checkout_root / example, project)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    name = egress.name(project)
    with egress.analysis(name):
        for host in preparation.NEEDS[manager]["hosts"]:
            egress.respond(host, name, "once")
        record = premap.write(manifest, sources=(premap.cmake, premap.vcpkg),
                              runner=container_runner.runner(manifest))
    [graph] = record.get("package_graphs") or [None]
    nodes = graph["nodes"] if graph else []
    linked = bool(nodes) and any(nodes[edge["to"]]["name"] == dependency for edge in nodes[0]["dependencies"])
    report(manager, repository, commit, "graph", [], cwd=example, returncode=0 if linked else None, verified=linked,
           evidence=f"{graph['path']}: {nodes[0]['name']} -> "
                    f"{', '.join(nodes[edge['to']]['name'] + ' ' + str(nodes[edge['to']]['version']) for edge in nodes[0]['dependencies'])}"
                    f"; {len(nodes) - 1} packages" if linked else "",
           gap="" if linked else json.dumps(record.get("gaps") or [])[-2000:])
    assert linked, record.get("gaps")
    planned = app.plan(record, project=project)
    assert [one["family"] for one in planned["apps"]] == ["cmake"], planned
    with egress.analysis(name):
        for host in preparation.NEEDS[manager]["hosts"]:
            egress.respond(host, name, "once")
        observed = app.observe(project, planned, tmp_path / "observe")
    said = json.dumps(observed.get("gaps") or [])
    log = (tmp_path / "observe" / "prepare.log")
    prepared = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    ran = bool(observed.get("apps")) and "build_failed" not in said and "restore_failed" not in said \
        and "exited with code 0" in said and "DAODAN-RESTORE-FAILED" not in prepared
    report(manager, repository, commit, "start", [*planned["apps"][0]["build"]["argv"], "&&", *planned["apps"][0]["argv"]],
           cwd=example, returncode=0 if ran else None, verified=ran,
           evidence=f"{manager} restored for Debug in the preparation, configured Debug, built, started {binary}; "
                    "exited with code 0" if ran else "", gap="" if ran else (said + prepared[-1200:])[-2400:])
    assert ran, observed


def test_cmake_s_own_model_declares_the_executables_and_ctest_the_tests_and_daodan_runs_one(tmp_path):
    """zlib: CMake's File API names its executables, CTest lists the tests (`--show-only=json-v1`, no program before
    a build); the dynamic step configures in the preparation, builds and starts the program it picks."""
    project = tmp_path / "checkout"
    checkout(project, *ZLIB)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.cmake,), runner=container_runner.runner(manifest))
    tests = [item for item in record.get("tests") or () if item["runner"] == "ctest"]
    nodes = {node["name"]: node for listed in record.get("command_files") or () for node in listed["nodes"]}
    starts = [item for item in record.get("starts") or () if item["runner"] == "cmake"]
    found = bool(tests and tests[0]["count"] >= 1 and "minigzip" in nodes and "test:example" in nodes and starts)
    report("cmake", *ZLIB, "model", ["cmake", "-S", ".", "-B", "<b>"], returncode=0 if found else None,
           evidence=f"ctest --show-only=json-v1: {tests[0]['count']} tests; command nodes "
                    f"{sorted(nodes)}; starts {[item['argv'][0].rsplit('/', 1)[-1] for item in starts]}"
           if found else "", gap="" if found else json.dumps(record.get("gaps") or [])[-2000:])
    assert found, record.get("gaps")
    assert all(node["file"] == "CMakeLists.txt" and node["line"] for node in nodes.values()), nodes
    planned = app.plan(record, project=project)
    assert [one["family"] for one in planned["apps"]] == ["cmake"], planned
    observed = app.observe(project, planned, tmp_path / "observe")
    [one] = observed.get("apps") or [None]
    said = json.dumps(observed.get("gaps") or [])
    ran = bool(one) and "build_failed" not in said and "exited with code 0" in said  # a program, no port
    report("cmake", *ZLIB, "start", [*planned["apps"][0]["build"]["argv"], "&&", *planned["apps"][0]["argv"]],
           returncode=0 if ran else None, verified=ran,
           evidence=f"configured in the preparation, built, started {planned['apps'][0]['argv'][0].rsplit('/', 1)[-1]};"
                    " exited with code 0 (a program, no port)"
           if ran else "", gap="" if ran else said[-2400:])
    assert ran, observed


def test_real_meson_model_and_callgrind_observe(tmp_path):
    """xiph/opus: `premap.meson` discovers targets, tests (`--tests`) and command_files, and Step 7 observes
    `test_opus_api` under Valgrind Callgrind recording real C call sites."""
    opus_case = ("xiph/opus", "82ac57d9f1aaf575800cf17373348e45b7ce6c0d")
    project = tmp_path / "checkout"
    checkout(project, *opus_case)
    _opus_release_metadata(project)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with egress.analysis(str(project), allow_all_hosts=True):
        record = premap.write(manifest, sources=(premap.meson,), runner=container_runner.runner(manifest))
    meson_tests = [t for t in record.get("tests") or () if t.get("runner") == "meson test"]
    nodes = {n["name"]: n for cf in record.get("command_files") or () for n in cf["nodes"]}
    modeled = bool(meson_tests and meson_tests[0].get("count", 0) >= 1 and "test:test_opus_api" in nodes)
    report("meson", *opus_case, "model-tests", ["meson", "introspect", "--tests"],
           returncode=0 if modeled else None, verified=modeled,
           evidence=f"count={meson_tests[0]['count']}, nodes={len(nodes)}" if modeled else "",
           gap="" if modeled else json.dumps(record.get("gaps") or [])[-1500:])
    assert modeled, (meson_tests, nodes.keys(), record.get("gaps"))

    files = preparation.perimeter_files(project)
    read = lambda rel: (project / rel).read_text(encoding="utf-8", errors="replace") if (project / rel).is_file() else ""
    focused = {**record, "tests": [{"root": ".", "runner": "meson test", "argv": ["meson", "test", "--print-errorlogs", "test_unit_laplace"],
                                    "declared_in": "meson.build", "by": "user"}]}
    planned = clang_observer.plan(focused, files, read)
    with egress.analysis(str(project), allow_all_hosts=True):
        observed = clang_observer.observe(project, planned, tmp_path / "meson-observe")
    ran = bool(observed.get("state") == "ran" and observed.get("runs")
               and observed["runs"][0]["state"] == "ran" and observed["runs"][0]["exit_code"] == 0
               and len(observed.get("sites") or ()) > 0)
    report("meson", *opus_case, "observe", planned["runs"][0]["argv"] if planned["runs"] else [],
           returncode=observed["runs"][0]["exit_code"] if observed.get("runs") else None, verified=ran,
           evidence=f"tests={observed['runs'][0].get('tests')}, sites={len(observed.get('sites') or ())}" if ran else "",
           gap="" if ran else json.dumps(observed.get("gaps") or observed)[-1500:])
    assert ran, observed


def test_real_autotools_model_and_callgrind_observe(tmp_path):
    """xiph/ogg: `autotools.MODEL` discovers `libogg` via `autoconf --trace` + VPATH
    `configure`/`make -pnk`, and Step 7 observes `make check` under Callgrind with `-g -O0` recording real C sites."""
    project = tmp_path / "checkout"
    checkout(project, *OGG)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(premap.autotools, premap.autotools.MODEL),
                          runner=container_runner.runner(manifest))
    units = [u for u in record.get("units") or () if u["kind"] == "autotools-project"]
    nodes = {n["name"]: n for cf in record.get("command_files") or () for n in cf["nodes"]}
    modeled = bool(units and units[0].get("name") == "libogg" and {"all", "check", "install"} <= set(nodes)
                   and "src/bitwise.c" in units[0]["config"]["sources"])
    report("autotools", *OGG, "model-container", ["autoreconf", "-fi", "&&", "configure", "&&", "make", "-pnk"],
           returncode=0 if modeled else None, verified=modeled,
           evidence=f"unit={units[0]['name']}, goals={sorted(nodes)}" if modeled else "",
           gap="" if modeled else json.dumps(record.get("gaps") or [])[-1500:])
    assert modeled, (units, nodes, record.get("gaps"))

    files = preparation.perimeter_files(project)
    read = lambda rel: (project / rel).read_text(encoding="utf-8", errors="replace") if (project / rel).is_file() else ""
    planned = clang_observer.plan(record, files, read)
    observed = clang_observer.observe(project, planned, tmp_path / "autotools-observe")
    ran = bool(observed.get("state") == "ran" and observed.get("runs")
               and observed["runs"][0]["state"] == "ran" and observed["runs"][0]["exit_code"] == 0
               and len(observed.get("sites") or ()) > 0)
    report("autotools", *OGG, "observe", planned["runs"][0]["argv"] if planned["runs"] else [],
           returncode=observed["runs"][0]["exit_code"] if observed.get("runs") else None, verified=ran,
           evidence=f"sites={len(observed.get('sites') or ())}" if ran else "",
           gap="" if ran else json.dumps(observed.get("gaps") or observed)[-1500:])
    assert ran, observed


def test_real_bazel_model_package_graph_and_callgrind_observe(tmp_path):
    """google/googletest: `premap.bazel` emits `package_graphs` (Bzlmod), `command_files` (with BUILD line numbers)
    and `tests`, and Step 7 observes `//googletest/test:gtest_unittest` offline under Callgrind with debug info."""
    gt_case = ("google/googletest", "063de7e9578f82b369302001269680b4b1553359")
    project = tmp_path / "checkout"
    checkout(project, *gt_case)
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    scope = egress.name(project)
    with egress.analysis(scope):
        for host in container_runner.TOOLS["bazel"]["hosts"]:
            egress.respond(host, scope, "once")
        record = premap.write(manifest, sources=(premap.bazel,), runner=container_runner.runner(manifest))
        graphs = record.get("package_graphs") or []
        bz_tests = [t for t in record.get("tests") or () if t.get("runner") == "bazel test"]
        nodes = {n["name"]: n for cf in record.get("command_files") or () for n in cf["nodes"]}
        graph_names = {n["name"] for g in graphs for n in g.get("nodes") or ()}
        modeled = bool(graphs and "abseil-cpp" in graph_names and bz_tests and "test:gtest_unittest" in nodes)
        report("bazel", *gt_case, "model-graph", ["bazel", "mod", "graph", "--output=json"],
               returncode=0 if modeled else None, verified=modeled,
               evidence=f"bzlmod_nodes={len(graph_names)}, test_count={bz_tests[0]['count']}" if modeled else "",
               gap="" if modeled else json.dumps(record.get("gaps") or [])[-1500:])
        assert modeled, (graphs, bz_tests, record.get("gaps"))

        files = preparation.perimeter_files(project)
        read = lambda rel: (project / rel).read_text(encoding="utf-8", errors="replace") if (project / rel).is_file() else ""
        focused = {**record, "tests": [{"root": ".", "runner": "bazel test",
                                        "argv": ["bazel", "test", "--test_output=errors", GTEST],
                                        "declared_in": "MODULE.bazel", "by": "user"}]}
        planned = clang_observer.plan(focused, files, read)
        observed = clang_observer.observe(project, planned, tmp_path / "bazel-observe")
    ran = bool(observed.get("state") == "ran" and observed.get("runs")
               and observed["runs"][0]["state"] == "ran" and observed["runs"][0]["exit_code"] == 0
               and len(observed.get("sites") or ()) > 0)
    report("bazel", *gt_case, "observe", planned["runs"][0]["argv"] if planned["runs"] else [],
           returncode=observed["runs"][0]["exit_code"] if observed.get("runs") else None, verified=ran,
           evidence=f"tests={observed['runs'][0].get('tests')}, sites={len(observed.get('sites') or ())}" if ran else "",
           gap="" if ran else json.dumps(observed.get("gaps") or observed)[-1500:])
    assert ran, observed

