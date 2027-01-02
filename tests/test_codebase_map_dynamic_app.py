"""Starting the app the project declares in the container, waiting for its port, stopping it (plan task 11.2).

The planning and the reading of the outcome run here, the container played by a double (as the observer's tests do).
The driver, `dynamic/app.cjs`, starts code, so its tests run only on Modal (`tests/modal_pytest.py`).

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_dynamic_app.py
"""
from __future__ import annotations

import json
import os
import shlex
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path
from unittest import mock

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import container  # noqa: E402
from daodan.core import dynamic  # noqa: E402
from daodan.core import preparation  # noqa: E402
from daodan.core.premap import make as premap_make  # noqa: E402
from daodan.core.dynamic import app, recipe  # noqa: E402
from daodan.core.dynamic import runner as runner_module  # noqa: E402
from test_codebase_map_dynamic_javascript import Played, write  # noqa: E402


def start(root: str, mode: str, script: str | None = None, runner: str = "npm", port=None, needs_build=False) -> dict:
    """A `starts` entry as `premap/npm_start.py` writes it: no surface, its module's decides it."""
    return {"root": root, "mode": mode, "runner": runner, "argv": [runner, "run", script or mode],
            "declared_in": f"{root}/package.json#scripts.{script or mode}"
            if root != "." else f"package.json#scripts.{script or mode}", "port": port, "needs_build": needs_build}


def build(root: str, runner: str = "npm") -> dict:
    return {"root": root, "runner": runner, "argv": [runner, "run", "build"],
            "declared_in": f"{root}/package.json#scripts.build" if root != "." else "package.json#scripts.build"}


def test_selected_modules_prepare_distinct_node_and_pnpm_and_verify_before_start():
    from daodan.core.preparation import node_runtime

    record = {
        "starts": [start("web", "start", runner="pnpm", needs_build=True), start("docs", "start", runner="pnpm")],
        "builds": [build("web", "pnpm")],
        "toolchains": [
            {"tool": "node", "version": "22.14.0", "declared_in": "web/.node-version"},
            {"tool": "node", "version": "20.19.0", "declared_in": "docs/.node-version"},
        ],
        "tests": [
            {"root": "web", "runner": "node:test", "declared_in": "web/package.json#scripts.test"},
            {"root": "web", "runner": "node:test", "declared_in": "web/package.json#scripts.check",
             "argv": ["pnpm", "run", "check"]},
            {"root": "cli", "runner": "node:test", "declared_in": "cli/package.json#scripts.test"},
        ],
    }
    planned = app.plan(record, verify=True)
    manifests = {
        "web/package.json": '{"engines":{"pnpm":"9.15.9"}}',
        "web/pnpm-lock.yaml": "lockfileVersion: '9.0'\n",
        "docs/package.json": "{}",
        "docs/pnpm-lock.yaml": "lockfileVersion: '6.0'\n",
    }
    restored = preparation.node_prepare(manifests, manifests.__getitem__, runtime_roots=["web", "docs"],
                                        toolchains=planned["node_toolchains"])
    runtime = restored["runtime"]
    docs, web = (runtime["scopes"][root] for root in ("docs", "web"))
    assert docs["bin"] != web["bin"]
    assert docs["pnpm"] == {"version": "9"}  # the newest that reads the lockfile's format
    assert web["pnpm"] == {"version": "9.15.9", "declared_in": "web/package.json#engines.pnpm"}
    assert all(any(node_runtime.prefix(scope) in line for line in restored[key])
               for scope in (docs, web) for key in ("lines", "generate"))
    assert any("node@20.19.0" in line for line in runtime["lines"])
    assert any("node@22.14.0" in line for line in runtime["lines"])
    own = {"setup": [], "lines": [], "paths": {}, "jvm": [], "node": runtime}
    _, execute = app.scripts(planned, restored["lines"], own)
    assert execute.index("pnpm run build") < execute.index("pnpm run test") < execute.index("pnpm run check")
    assert execute.index("pnpm run check") < execute.index("DAODAN-MODULE 1 start -")
    assert f"{node_runtime.prefix(web)}timeout" in execute
    assert "DAODAN_VERIFY_HTTP=1" in execute and "cli/" not in execute


def test_module_start_respects_an_alternative_and_keeps_independent_suites():
    record = {"starts": [start(".", "start")], "tests": [
        {"root": ".", "runner": "jest", "argv": ["npm", "test"], "declared_in": "package.json#scripts.test"},
        {"root": ".", "runner": "jest", "argv": ["npm", "run", "frontend:test"],
         "declared_in": "package.json#scripts.frontend:test"},
        {"root": ".", "runner": "jest", "argv": ["jest", "--watch"], "declared_in": "project.daodan", "by": "user"}]}
    selected = [{**one, "kind": "tests", "source": "project"} for one in record["tests"][:2]]
    [checked] = app.plan(record, choices=selected, verify=True)["apps"]
    assert [test["argv"] for test in checked["verify"]] == [["npm", "test"], ["npm", "run", "frontend:test"]]


def test_only_the_selected_model_test_gates_the_module_start():
    from daodan.core import commands
    proposal = {"root": ".", "runner": "node:test", "argv": ["node", "--test"], "by": "assistant",
                "grade": commands.GRADES["assistant"], "declared_in": "commands-box.json#commands.1"}
    record = {"starts": [start(".", "start")], "tests": [proposal]}
    choice = {**proposal, "kind": "tests", "source": dynamic.source(proposal)}
    assert app.plan(record, verify=True)["apps"][0]["verify"] == []
    assert app.plan(record, choices=[dict(choice, argv=["node", "-v"])], verify=True)["apps"][0]["verify"] == []
    [suite] = app.plan(record, choices=[choice], verify=True)["apps"][0]["verify"]
    assert suite["argv"] == ["node", "--test"]


def test_a_failed_module_check_stops_no_start_and_the_module_is_not_verified(tmp_path):
    log = ("DAODAN-MODULE 0 test 0\nDAODAN-MODULE 0 test 0 1\nDAODAN-MODULE 0 test 1 0\nDAODAN-MODULE 0 start -\n"
           "DAODAN-APP 0 exit 0 4\n")
    played = Played({"app-0.json": result()}, {"execute.log": log})
    checked = [{"path": "package.json#scripts.test", "argv": ["npm", "test"]},
               {"path": "package.json#scripts.check", "argv": ["npm", "run", "check"]}]
    seen = observe(tmp_path, played, apps=[{**start(".", "start"), "verify": checked}])
    [one] = seen["apps"]
    assert one["state"] == "not_verified" and one["address"] == "http://localhost:5173/"  # it started all the same
    assert [test["state"] for test in one["tests"]] == ["failed", "passed"]
    assert seen["gaps"] == [{"kind": "module_test_failed", "path": "package.json#scripts.test", "root": ".",
                             "detail": ".: the test exited with code 1; see verify-0-0.log"}]  # `root`: the start's folder
    execute = played.given["command"][2]  # a test's exit code is printed, and is no condition of the start
    assert 'echo "DAODAN-MODULE 0 test 0 $t"' in execute and "c=$t" not in execute
    # a start that fails after a failed test has its own gap after the test's
    failed = Played({}, {"execute.log": log})
    seen = observe(tmp_path / "failed", failed, apps=[{**start(".", "start"), "verify": checked}])
    assert seen["apps"][0]["state"] == "not_started"
    assert [gap["kind"] for gap in seen["gaps"]] == ["module_test_failed", "app_not_started"]
    assert "its required test" not in seen["gaps"][1]["detail"]


def test_a_required_test_that_does_not_end_in_time_is_said_as_such_on_the_test(tmp_path):
    from daodan.core.dynamic import module_runtime
    log = f"DAODAN-MODULE 0 test 0\nDAODAN-MODULE 0 test 0 {module_runtime.TIMED_OUT}\n"
    played = Played({}, {"execute.log": log})
    checked = [{"path": "package.json#scripts.test", "argv": ["npm", "test"]}]
    seen = observe(tmp_path, played, apps=[{**start(".", "start"), "verify": checked}])
    gap, _start = seen["gaps"]  # the test's gap, then the start's own: this run brought no result of the start back
    assert gap["kind"] == "module_test_failed" and gap["remedy"].startswith("choose a test command that ends")
    assert f"did not end within {module_runtime.TEST_TIMEOUT} s" in gap["detail"]
    assert _start["kind"] == "app_not_started" and "required test" not in _start["detail"]


@pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1", reason="set DAODAN_MODULE_RUNTIME_SMOKE=1 to run a real container")
def test_real_kiri_restores_each_python_before_its_tests_and_web_start(tmp_path):
    files, record = {}, {"starts": [], "tests": [], "units": []}
    for root, version in (("older", "3.11"), ("newer", "3.12")):
        files.update({f"{root}/.python-version": version, f"{root}/requirements.txt": "pip==24.3.1" if root == "newer" else "",
                      f"{root}/check.py": "import subprocess, sys\n"
                                         f"assert sys.version.startswith('{version}.')\n"
                                         "subprocess.run([sys.executable, '-I', '-m', 'pip', '--version'], check=True)\n",
                      f"{root}/test_version.py": "import sys, unittest\nclass TestVersion(unittest.TestCase):\n"
                                                 "    def test_version(self):\n"
                                                 f"        self.assertTrue(sys.version.startswith('{version}.'))\n"})
        record["units"].append({"root": root, "kind": "python-project", "name": root})
        record["starts"].append({**start(root, "start", runner="python"),
                                 "argv": ["python", "-m", "http.server", "0", "--bind", "127.0.0.1"]})
        record["tests"].append({"root": root, "runner": "python", "argv": ["python", "check.py"],
                                "declared_in": f"{root}/check.py"})
        record["tests"].append({"root": root, "runner": "unittest", "args": ["discover"],
                                "declared_in": f"{root}/test_version.py"})
    project = write(tmp_path / "proj", files)
    seen = app.observe(project, app.plan(record, project=project, verify=True), tmp_path / "runs")
    assert [row["root"] for row in seen["apps"]] == ["newer", "older"], seen
    for row in seen["apps"]:
        assert row["state"] == "ready" and row["port_source"] == "process", seen
        assert len(row["tests"]) == 2 and all(test["state"] == "passed" for test in row["tests"]), row
        assert row["versions"]["python"].startswith(files[f"{row['root']}/.python-version"] + ".")
        assert row["versions"]["pip"]
    assert seen["apps"][0]["versions"]["pip"] == "24.3.1"


@pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1", reason="set DAODAN_MODULE_RUNTIME_SMOKE=1 to run a real container")
def test_real_kiri_says_a_test_the_kernel_killed_at_the_memory_the_person_set(tmp_path):
    """The kernel's own count read in a real container (`module_runtime.MEMORY_FUNCTION`): a test that takes memory
    without end is killed at the limit kept for the project, and the run says that, not an exit code; one that passes
    beside it stays passed, and it passes only on the CPUs of a CI's runner (the pin of `runner.build_scripts`)."""
    from daodan.core import commands

    project = write(tmp_path / "proj", {
        ".python-version": "3.12", "requirements.txt": "",
        "eat.py": "held = []\nwhile True:\n    held.append(b'x' * 2**26)\n",
        # the CPUs a step is given, as each way of counting sees them: the affinity (Python, Node's
        # `availableParallelism`) follows the pin, the machine's count (`os.cpu_count`, Node's `os.cpus`) does not
        "fine.py": "import os, subprocess\nown = len(os.sched_getaffinity(0))\nassert own <= 4, own\n"
                   f"node = subprocess.run(['{preparation.T}/node/bin/node', '-p', "
                   "'os.availableParallelism() + \" \" + os.cpus().length'], capture_output=True, text=True)\n"
                   "print('COUNTS', own, os.cpu_count(), node.stdout.strip() or node.stderr.strip()[-200:])\n"})
    commands.set_memory_gb(str(project.resolve()), 2)  # in the VM's own cache: Kiri takes no shared folder under /tmp
    record = {"units": [{"root": ".", "kind": "python-project", "name": "proj"}],
              "starts": [{**start(".", "start", runner="python"),
                          "argv": ["python", "-m", "http.server", "0", "--bind", "127.0.0.1"]}],
              "tests": [{"root": ".", "runner": "python", "argv": ["python", name], "declared_in": name}
                        for name in ("eat.py", "fine.py")]}
    seen = app.observe(project, app.plan(record, project=project, verify=True), tmp_path / "runs")
    marks = [line for log in (tmp_path / "runs").rglob("execute.log")
             for line in log.read_text(encoding="utf-8", errors="replace").splitlines() if line.startswith("DAODAN-")]
    counts = [line for log in (tmp_path / "runs").rglob("verify-*.log")
              for line in log.read_text(encoding="utf-8", errors="replace").splitlines() if line.startswith("COUNTS")]
    print("MEMORY_KILL_RESULT", json.dumps({"state": seen["state"], "apps": seen["apps"], "gaps": seen["gaps"],
                                            "marks": marks, "counts": counts}), flush=True)
    assert len(seen["apps"]) == 1, seen
    [row] = seen["apps"]
    assert sorted((test["path"], test["state"]) for test in row["tests"]) == [("eat.py", "failed"), ("fine.py", "passed")], seen
    [gap] = [gap for gap in seen["gaps"] if gap["path"] == "eat.py"]
    assert gap["kind"] == "memory_limit_reached" and "(2 GB)" in gap["detail"], seen
    [given, machine] = [int(word) for line in marks if line.startswith("DAODAN-CPUS") for word in line.split()[1:]]
    assert given <= 4 and given <= machine, marks
    assert ("CPUs this machine shows" in gap["detail"]) == (machine > given), seen
    [own, python_machine, node_own, node_machine] = [int(word) for word in counts[0].split()[1:]]
    assert (own, node_own) == (given, given) and node_machine >= given and python_machine >= given, counts


def test_module_progress_uses_only_known_markers_even_when_a_chunk_breaks_mid_line():
    from daodan.core.dynamic.module_runtime import Progress

    events = []
    app_info = {"root": "api", "verify": [{"path": "api/package.json#scripts.test"}]}
    progress = Progress([app_info], lambda phase, **data: events.append((phase, data)))
    progress("prepare", None)
    progress("prepare", b"actual prepare log\nDAODAN-PREPARE dependencies\n")
    progress("execute", None)
    progress("execute", b"unrelated log\nDAODAN-MODULE 0 te")
    progress("execute", b"st 0\nDAODAN-MODULE 99 test 0 0\nDAODAN-MODULE 0 test 0 0\nDAODAN-MODULE 0 start -\n")
    progress("execute", b"DAODAN-VERSION 0 python 3.11.9\nDAODAN-ENVIRONMENT 0 fai")
    progress("execute", b"led\n")
    assert [phase for phase, _ in events] == [
        "prepare", "dependencies", "execute", "test", "test", "start", "version", "environment_failed"]
    assert events[-2][1] == {"root": "api", "tool": "python", "version": "3.11.9"}
    path = "api/package.json#scripts.test"  # a phase and its data, no sentence: the words are the interface's
    assert [data for phase, data in events if phase == "test"] == [
        {"root": "api", "path": path, "outcome": "running"}, {"root": "api", "path": path, "outcome": "passed"}]
    assert [data for phase, data in events if phase in ("prepare", "start")] == [{}, {"root": "api"}]


def test_a_status_line_of_the_modules_is_believed_only_with_each_word_in_its_bounds():
    """The script's status lines are read word by word, no regular expression: a module of at most five ASCII
    digits, a known step or tool, an exit code of at most three digits, a version of at most sixty plain characters."""
    from daodan.core.dynamic import module_runtime

    assert module_runtime.module_mark("DAODAN-MODULE 3 test 2 137") == (3, "test", 2, 137)
    assert module_runtime.module_mark("DAODAN-MODULE 3 test 2") == (3, "test", 2, None)
    assert module_runtime.module_mark("DAODAN-MODULE 0 build -") == (0, "build", None, None)
    for line in ("DAODAN-MODULE 3 test 2 1370", "DAODAN-MODULE 123456 test 2", "DAODAN-MODULE 3 run 2",
                 "DAODAN-MODULE 3 test x", "DAODAN-MODULE 3 test 2 ", " DAODAN-MODULE 3 test 2",
                 "DAODAN-MODULE \uff13 test 2"):
        assert module_runtime.module_mark(line) is None, line
    assert module_runtime.version_mark("DAODAN-VERSION 1 node 22.1.0+x-y") == (1, "node", "22.1.0+x-y")
    for line in ("DAODAN-VERSION 1 ruby 3", "DAODAN-VERSION 1 node a/b", "DAODAN-VERSION 1 node ",
                 "DAODAN-VERSION 1 node " + "1" * 61):
        assert module_runtime.version_mark(line) is None, line
    log = "x\nDAODAN-ENVIRONMENT 0 failed\nDAODAN-ENVIRONMENT 7 failed \nDAODAN-ENVIRONMENT 2 failed\n"
    assert module_runtime.failed_environments(log) == {0, 2}
    assert module_runtime.versions("DAODAN-VERSION 1 node 22\nDAODAN-VERSION 2 node 20\n", 1) == {"node": "22"}
    assert module_runtime.results("DAODAN-MODULE 1 test 0\nDAODAN-MODULE 1 test 0 1\nDAODAN-MODULE 2 test 1 0\n", 1,
                                  [{"path": "a"}, {"path": "b"}]) == [
        {"path": "a", "state": "failed", "exit": 1}, {"path": "b", "state": "not_run"}]


def test_java_start_uses_the_same_exact_jdk_as_preparation(tmp_path):
    record = {"starts": [{**start("api", "start"), "runner": "mvn", "argv": ["mvn", "spring-boot:run"]}],
              "units": [{"root": "api", "kind": "maven-module"}],
              "toolchains": [{"tool": "java", "version": "17.0.14", "declared_in": "api/.java-version"},
                             {"tool": "java", "version": "21", "declared_in": "worker/.java-version"}]}
    planned = app.plan(record, verify=True)
    [one] = planned["apps"]
    assert one["jvm"]["jdk"] == record["toolchains"][0]
    prepare, execute = app.scripts(planned, [], app._restored(tmp_path, planned))
    assert "install java@17.0.14" in prepare
    assert "DAODAN_JAVA=17.0.14" in execute and "java@21" not in prepare


def test_maven_verification_keeps_failed_tests_visible_in_its_exit_code(tmp_path):
    from daodan.core.dynamic import jvm, module_runtime

    project = write(tmp_path / "proj", {"pom.xml": "<project/>"})
    one = {"root": ".", "family": "maven", "jvm": {"root": "."}}
    run = {"root": ".", "tool": "maven", "runner": "mvn", "argv": jvm.MAVEN_TEST}
    with mock.patch.object(jvm, "plan", return_value={"runs": [run]}):
        [selected] = module_runtime.tests({}, one, project)
    assert selected["argv"][-1] == "test"
    assert "-Dmaven.test.failure.ignore=true" not in selected["argv"]


def test_source_starts_use_native_node_requirements_before_docker_image_tags():
    from daodan.core.preparation import node_runtime

    image = {"tool": "node", "version": "lts-alpine", "declared_in": "Containerfile"}
    native = {"tool": "node", "version": ">=22", "declared_in": "package.json#engines.node"}
    child = {"tool": "node", "version": "lts/*", "declared_in": "docs/.nvmrc"}
    for declarations in ([image, native, child], [child, native, image]):
        assert node_runtime.toolchains_at(declarations, ".") == [native]
        assert node_runtime.toolchains_at(declarations, "docs/guide") == [child]
    assert node_runtime.toolchains_at([image], ".") == [image]


def test_an_image_tag_installs_nothing_in_its_node_scope_and_the_same_name_in_a_version_file_below_does():
    """A Dockerfile's `node:lts` names no release mise is given (`preparation._imaged`): its folder runs on Daodan's
    Node, which `verify` checks is an LTS; the same `lts` in an `.nvmrc` below is mise's, installed for that folder."""
    from daodan.core.preparation import node_runtime

    image = {"tool": "node", "version": "lts", "declared_in": "Dockerfile"}
    nvmrc = {"tool": "node", "version": "lts", "declared_in": "web/.nvmrc"}
    runtime = node_runtime.plan([".", "web"], {}, {}, None, [image, nvmrc])
    top, web = runtime["scopes"]["."], runtime["scopes"]["web"]
    assert (top["bin"], top["required"], top["conflict"]) == ("", [], False)
    assert "process.release.lts" in node_runtime.verify(top) and web["required"] == ["node"]
    assert any(" install node@lts " in line for line in runtime["lines"])


def node_of(version, declared_in, tool="node", **more):
    return {"tool": tool, "version": version, "declared_in": declared_in, **more}


NVMRC, ENGINES, CI = node_of("lts/hydrogen", ".nvmrc"), node_of(">=16", "package.json#engines.node"), ".github/workflows/ci.yml"
WEB = node_of("lts/hydrogen", "web/.nvmrc")


@pytest.mark.parametrize("root, stated, installed, asked", [
    # Shop's `.nvmrc` names the line of Node 18 and its CI sets Node 20 up: 20 is installed and no line is asked of it
    (".", [NVMRC, ENGINES, node_of("20", CI + "#jobs.a.steps.1"), node_of("20", CI + "#jobs.b.steps.1")], "node@20",
     [">=16 of package.json", "20 of " + CI]),
    (".", [node_of("20", CI), NVMRC], "node@20", ["20 of " + CI]),
    # a version that only the resolver can settle with a range is a version all the same
    (".", [NVMRC, node_of(">=20.1.7 <20.2", "package.json"), node_of("20", CI)], 'node@"$v"',
     [">=20.1.7 <20.2 of package.json", "20 of " + CI]),
    # the name was chosen, alone or with a range: it is asked
    (".", [NVMRC], "node@lts/hydrogen", ["lts/hydrogen of .nvmrc"]),
    (".", [NVMRC, ENGINES], 'node@"$v"', ["lts/hydrogen of .nvmrc", ">=16 of package.json"]),
    # a folder's own files and the CI job that works there, a folder with a name of its own, one that takes the root's
    ("web", [WEB, node_of("20", CI, root="web")], "node@20", ["20 of " + CI]),
    ("web", [WEB, node_of("20", CI)], "node@lts/hydrogen", ["lts/hydrogen of web/.nvmrc"]),
    ("web/admin", [NVMRC, node_of("20", CI)], "node@20", ["20 of " + CI]),
    # an image's tag names no release to install: beside another image's version it is not asked either
    (".", [node_of("lts", "Dockerfile"), node_of("23", "Dockerfile.dev")], "node@23", ["23 of Dockerfile.dev"]),
    # nothing tells offline whether a release is the newest: these names are not asked, chosen or not
    *((".", [node_of(name, ".nvmrc"), node_of("20", CI)], "node@20", ["20 of " + CI]) for name in ("node", "stable", "current")),
    (".", [node_of("stable", ".nvmrc")], "node@latest", []),
    (".", [node_of("latest", ".bun-version", "bun"), node_of("1.2.3", "mise.toml", "bun")], "bun@1.2.3", ["1.2.3 of mise.toml"]),
])
def test_the_check_before_a_restore_asks_for_the_declarations_the_choice_kept(root, stated, installed, asked):
    """A version goes before the name of a channel and a name before a range (`preparation._requests`): the check
    before the installation of the packages asks for what that choice kept, and names the files that state it."""
    from daodan.core.preparation import node_runtime

    runtime = node_runtime.plan([root], {}, {}, None, stated)
    check = node_runtime.verify(runtime["scopes"][root])
    assert runtime["gaps"] == [] and any(f" install {installed} " in line for line in runtime["lines"])
    assert [part.split("'")[0] for part in check.split(" does not meet ")[1:]] == asked
    assert check.count("process.release.lts") == sum(one.startswith("lts") for one in asked)


def test_ci_steps_use_only_their_folders_prepared_tools_without_overwriting_explicit_settings():
    scope = {"bin": "/tools/version/bin", "pnpm": {"version": "9.15.9"}}
    scopes = {"web": scope, "admin": {**scope, "conflict": True}}
    step = {"cwd": "./web", "run": "bun install\npnpm run build", "shell": "bash"}
    untouched = [{"cwd": "web", "packages": ["libfoo"]}, {"run": "node tool.js"},
                 {**step, "cwd": "admin"}, {**step, "cwd": "web/other"},
                 *({**step, "env": {key: "explicit"}} for key in ("PATH", "COREPACK_HOME", "COREPACK_DEFAULT_TO_LATEST"))]
    bound, *others = preparation.node.scoped_steps([step, *untouched], scopes)
    assert bound == {**step, "run": "export " + preparation.node.prefix(scope).rstrip() + "\n" + step["run"]}
    assert others == untouched
    assert step["run"] == "bun install\npnpm run build"
    # APT's names are installed apart: the rest of their step gets the same tools
    [mixed] = preparation.node.scoped_steps([{**step, "packages": ["libvips-dev"]}], scopes)
    assert mixed == {**bound, "packages": ["libvips-dev"]}


@pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1", reason="set DAODAN_MODULE_RUNTIME_SMOKE=1 to run a real container")
def test_real_kiri_runs_the_selected_node_modules_with_their_own_tools_and_passed_tests(tmp_path):
    files, record = {}, {"starts": [], "tests": [], "toolchains": [], "units": []}
    for root, node, pnpm, lock, port in [
        ("legacy", "20.19.0", "8.15.9", "6.0", 5101),
        ("current", "22.14.0", "9.15.9", "9.0", 5102),
    ]:
        files.update({
            f"{root}/package.json": json.dumps({"name": root, "version": "1.0.0", "engines": {"pnpm": pnpm},
                                                "scripts": {"test": "node verify.cjs", "start": "node server.cjs"}}),
            f"{root}/pnpm-lock.yaml": f"lockfileVersion: '{lock}'\n"
            "settings:\n  autoInstallPeers: true\n  excludeLinksFromLockfile: false\n",
            f"{root}/.node-version": f"{node}\n",
            f"{root}/verify.cjs": (
                f"const assert = require('node:assert/strict'); assert.equal(process.version, 'v{node}');\n"
                f"assert.equal(require('node:fs').readFileSync('ci-tools', 'utf8').trim(), 'v{node}\\n{pnpm}');\n"
                f"assert.ok(process.env.npm_config_user_agent.startsWith('pnpm/{pnpm} '));\n"
                "require('node:child_process').execFileSync('mise', ['--version']);\n"
                "require('node:fs').writeFileSync('verified', 'yes');\n"
            ),
            f"{root}/server.cjs": (
                "require('node:fs').accessSync('verified');\n"
                f"require('node:http').createServer((req, res) => res.end('ok')).listen({port});\n"
            ),
        })
        record["starts"].append(start(root, "start", runner="pnpm", port=port))
        record["tests"].append({"root": root, "runner": "node:test", "declared_in": f"{root}/package.json#scripts.test"})
        record.setdefault("ci_steps", []).append({
            "declared_in": f"ci.yml#jobs.{root}.steps.1", "tests": f"{root}/package.json#scripts.test",
            "cwd": root, "run": "node --version > ci-tools\npnpm --version >> ci-tools",
        })
        lts = "lts/iron" if root == "legacy" else "lts/*"
        files[f"{root}/.nvmrc"] = lts
        files[f"{root}/Dockerfile"] = "FROM node:lts-alpine\n"
        record["toolchains"].extend([
            {"tool": "node", "version": node, "declared_in": f"{root}/.node-version"},
            {"tool": "node", "version": lts, "declared_in": f"{root}/.nvmrc"},
            {"tool": "node", "version": "lts-alpine", "declared_in": f"{root}/Dockerfile"},
        ])
        record["units"].append({"root": root, "kind": "npm-package", "name": root})
    project = write(tmp_path / "proj", files)
    planned = app.plan(record, project=project, verify=True)
    planned["roots"] = ["legacy", "current"]
    seen = app.observe(project, planned, tmp_path / "runs")
    assert seen["state"] == "ran", seen
    assert [(row["root"], row["state"], row["versions"]) for row in seen["apps"]] == [
        ("current", "ready", {"node": "v22.14.0", "npm": "10.9.2", "pnpm": "9.15.9"}),
        ("legacy", "ready", {"node": "v20.19.0", "npm": "10.8.2", "pnpm": "8.15.9"}),
    ], seen
    assert all(row["tests"][0]["state"] == "passed" for row in seen["apps"]), seen
    assert not any(gap["kind"] == "app_not_stopped" for gap in seen["gaps"]), seen
    assert not any((project / root / "verified").exists() for root in ("legacy", "current"))


@pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1", reason="set DAODAN_MODULE_RUNTIME_SMOKE=1 to run a real container")
@pytest.mark.parametrize("name", ["solid-hackernews", "spring-petclinic"])
def test_real_kiri_reports_the_run_of_a_catalog_module(tmp_path, name):
    from daodan.core import container_runner, premap, snapshot
    from real_build_tools import checkout

    source = json.loads((SCRIPTS.parents[1] / "examples" / name / "source.json").read_text(encoding="utf-8"))
    project = tmp_path / "proj"
    checkout(project, source["repo"].removeprefix("https://github.com/").removesuffix(".git"), source["commit"])
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    # npm supplies the package roots the runtime needs to restore the project's own lockfile.
    sources = (premap.module_graph, premap.npm_lock, premap.npm_tests, premap.npm_start, premap.mercury_manifests, premap.npm)
    if name == "spring-petclinic":
        sources = (premap.jvm_files, premap.mercury_manifests, premap.maven)
    record = premap.write(manifest, sources=sources, runner=container_runner.runner(manifest))
    # The smoke test expects a web service. Its limited source list has no UI discovery.
    ui = {"state": "ran", "targets": [{"root": ".", "surface": "web"}]}
    planned = app.plan(record, project=project, verify=True, ui_record=ui)
    assert planned["apps"], planned["gaps"]
    assert all(one.get("requires_http") for one in planned["apps"])
    if name == "solid-hackernews":
        assert planned["roots"] == [""], record["gaps"]
    seen = app.observe(project, planned, tmp_path / "runs")
    print("CATALOG_MODULE_RESULT", json.dumps({
        "project": name, "commit": source["commit"], "state": seen["state"],
        "apps": seen["apps"], "gaps": seen["gaps"],
    }), flush=True)
    assert seen["state"] == "ran" and seen["apps"], seen
    assert all(test["state"] == "passed" for row in seen["apps"] for test in row["tests"]), seen
    if name == "solid-hackernews":
        # At this pinned commit the start backgrounds the HTTP server and Rollup fails to load its ESM config.
        assert all(row["state"] == "not_started" for row in seen["apps"]), seen
        assert any(gap["kind"] == "app_not_started" and "RollupError" in gap["detail"] for gap in seen["gaps"]), seen
        assert any(gap["kind"] == "test_script_placeholder" for gap in seen["gaps"])
    else:
        assert all(row["state"] == "ready" and row["versions"].get("java") for row in seen["apps"]), seen


# --- the plan --------------------------------------------------------------------------------------------------

@pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1", reason="set DAODAN_MODULE_RUNTIME_SMOKE=1 to run a real container")
def test_real_kiri_web_presses_keep_separate_responses_without_query_or_body(tmp_path):
    from daodan.core import egress, observed_entries
    project = write(tmp_path / "site", {
        ".python-version": "3.12", "requirements.txt": "",
        "index.html": """<!doctype html>
          <button onclick="fetch('/ok?value=PRIVATE-A')">Read</button>
          <button onclick="fetch('/missing?value=PRIVATE-B')">Missing</button>""",
        "ok": "PRIVATE-BODY",
    })
    entry = {**start(".", "start", runner="python"), "declared_in": "requirements.txt",
             "surface": "web", "argv": ["python", "-m", "http.server", "0", "--bind", "127.0.0.1"]}
    selected = {**entry, "kind": "starts", "source": "project"}
    record = {"starts": [entry], "units": [{"root": ".", "kind": "python-project", "name": "site"}]}
    manifest = tmp_path / "manifest.sqlite"
    with egress.analysis(str(project), allow_all_hosts=True):
        seen = app.explore(manifest, project, record, "site", tmp_path / "runs", picked=[selected], choices=[selected])
        print("WEB_PRESS_ANSWERS", json.dumps(egress.answered(str(project))), flush=True)
    assert seen["state"] == "ran" and seen["kept"] == 1, seen["state"]
    saved, = observed_entries.apps(manifest, "site")
    assert "PRIVATE-" not in json.dumps((saved, seen))
    controls = saved["pages"][0]["controls"]
    assert len({c["run_id"] for c in controls}) == 1 and len({c["press_id"] for c in controls}) == 2
    assert all(c["state"] == "pressed" and c["effect"] == "same_page" for c in controls)
    assert {(c["name"], r["path"], r["status"]) for c in controls for r in c["requests"]} == {
        ("Read", "/ok", 200), ("Missing", "/missing", 404)}


@pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1", reason="set DAODAN_MODULE_RUNTIME_SMOKE=1 to run a real container")
def test_real_kiri_visits_a_process_app_behind_zap_with_no_service_in_a_pod_of_its_own(tmp_path):
    from daodan.core import egress, observed_entries
    project = write(tmp_path / "toy", {
        ".python-version": "3.12", "requirements.txt": "",
        "index.html": """<!doctype html><button onclick="document.title='done'">Click</button>""",
    })
    entry = {**start(".", "start", runner="python"), "declared_in": "requirements.txt",
             "surface": "web", "argv": ["python", "-m", "http.server", "0", "--bind", "127.0.0.1"]}
    selected = {**entry, "kind": "starts", "source": "project"}
    record = {"starts": [entry], "units": [{"root": ".", "kind": "python-project", "name": "toy"}]}
    manifest = tmp_path / "manifest.sqlite"
    out = tmp_path / "runs"
    with egress.analysis(str(project), allow_all_hosts=True):
        seen = app.explore(manifest, project, record, "toy", out, picked=[selected],
                           choices=[{**selected, "passive_scan": True}])
        print("ZAP_PROCESS_ANSWERS", json.dumps(egress.answered(str(project))), flush=True)
    print("ZAP_PROCESS_RESULT", json.dumps({"state": seen["state"], "apps": seen["apps"], "gaps": seen["gaps"]}),
          flush=True)
    assert seen["state"] == "ran" and seen["kept"] == 1, seen
    row, = seen["apps"]
    assert row["state"] == "ready" and row["explored"]["pressed"] == 1, seen
    assert not [g for g in seen["gaps"] if g["kind"].startswith("passive_scan")], seen
    saved, = observed_entries.apps(manifest, "toy")
    print("ZAP_PROCESS_SAVED", json.dumps({k: saved.get(k) for k in ("passive", "passive_gap")}), flush=True)
    assert "passive_gap" not in saved and saved["passive"]["coverage"] == "complete", saved
    assert not (out / "explore.json").exists() and not list(out.glob("served-*"))


@pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1", reason="set DAODAN_MODULE_RUNTIME_SMOKE=1 to run a real container")
def test_real_kiri_visits_an_image_app_behind_zap_and_keeps_only_the_checked_report(tmp_path):
    from daodan.core import egress, observed_entries
    marker = "PRIVATE-ZAP-QUERY"
    project = write(tmp_path / "toy", {
        "Dockerfile": f"FROM {container.PROXY_IMAGE}\nCOPY index.html /srv/\nEXPOSE 8000\n"
                      'CMD ["python3", "-m", "http.server", "8000", "--directory", "/srv"]\n',
        "index.html": f"<!doctype html><button onclick=\"fetch('/index.html?token={marker}');"
                      "document.title='done'\">Click</button>"})
    entry = {**image_start(".", service=None, port=8000), "surface": "web"}
    chosen = dict(entry, kind="starts", source="project", passive_scan=True)
    manifest, out = tmp_path / "manifest.sqlite", tmp_path / "runs"
    # A public host Kiri asks for is answered "once" for this analysis alone, and recorded (AGENTS.md, Kiri tests).
    with egress.analysis(str(project), allow_all_hosts=True):
        seen = app.explore(manifest, project, {"starts": [entry]}, "toy", out, picked=[chosen], choices=[chosen])
        print("ZAP_IMAGE_ANSWERS", json.dumps(egress.answered(str(project))), flush=True)
    print("ZAP_IMAGE_RESULT", json.dumps({"state": seen["state"], "apps": seen["apps"], "gaps": seen["gaps"]}),
          flush=True)
    assert seen["state"] == "ran" and seen["kept"] == 1, seen
    assert seen["apps"][0]["explored"]["pressed"] == 1, seen
    saved, = observed_entries.apps(manifest, "toy")
    print("ZAP_IMAGE_SAVED", json.dumps({k: saved.get(k) for k in ("passive", "passive_gap")}), flush=True)
    for found in out.rglob("passive-*.json"):
        print("ZAP_IMAGE_VERDICT", found.read_text(encoding="utf-8"), flush=True)
    for found in out.rglob(container.RECORD_NAME):
        for row in map(json.loads, found.read_text(encoding="utf-8").splitlines()):
            if row.get("phase", "").startswith(("probe", "browser", "reader", "zap", "router", "edge", "relay")):
                print("ZAP_IMAGE_PHASE", json.dumps({k: row.get(k) for k in (
                    "phase", "outcome", "exit_code", "cause", "seconds", "network")}), flush=True)
    assert "passive_gap" not in saved and saved["passive"]["coverage"] == "complete", saved
    assert saved["passive"]["alerts"] and all(a["url"].startswith("/") for a in saved["passive"]["alerts"])
    kept = [*out.rglob("*"), *tmp_path.glob("manifest.sqlite*"), manifest.with_name(observed_entries.FILE)]
    assert not [str(path) for path in kept if path.is_file() and marker.encode() in path.read_bytes()]
    assert not list(out.rglob("passive-*.json.tmp")) and not list(out.rglob("reader-*.log"))


@pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1", reason="set DAODAN_MODULE_RUNTIME_SMOKE=1 to run a real container")
@pytest.mark.parametrize("runner", ["python", "node"])
def test_real_kiri_fetches_only_named_outputs_for_a_passive_request(tmp_path, runner):
    from daodan.core import egress, observed_entries
    from daodan.core.dynamic import passive_run
    # The press sends a synthetic secret in a query; both servers log the request line, as they do by default.
    marker = "PRIVATE-KIRI-QUERY"
    html = f"<!doctype html><button onclick=\"fetch('/ping?token={marker}');document.title='done'\">Click</button>"
    if runner == "python":
        files = {".python-version": "3.12", "requirements.txt": "", "index.html": html,
                 "web.py": """from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
out = Path('/daodan/out')
(out / 'session').mkdir()
(out / 'session/raw.json').write_text('{}')
(out / 'traffic.har').write_text('synthetic')
ThreadingHTTPServer(('127.0.0.1', 0), SimpleHTTPRequestHandler).serve_forever()
"""}
        argv, declared, unit = ["python", "web.py"], "requirements.txt", "python-project"
    else:
        files = {"package.json": '{"name":"toy","scripts":{"start":"node web.js"}}',
                 "web.js": """const fs = require('fs');
fs.mkdirSync('/daodan/out/session');
fs.writeFileSync('/daodan/out/session/raw.json', '{}');
fs.writeFileSync('/daodan/out/traffic.har', 'synthetic');
require('http').createServer((req, res) => {
  console.log(req.method, req.url);
  res.setHeader('content-type', 'text/html');
  res.end(`""" + html + """`);
}).listen(0, '127.0.0.1');
"""}
        argv, declared, unit = ["npm", "start"], "package.json#scripts.start", "npm-package"
    project = write(tmp_path / "toy", files)
    entry = {**start(".", "start", runner=argv[0]), "declared_in": declared, "surface": "web", "argv": argv}
    chosen = dict(entry, kind="starts", source="project", passive_scan=True)
    record = {"starts": [entry], "units": [{"root": ".", "kind": unit, "name": "toy"}]}
    manifest, out = tmp_path / "manifest.sqlite", tmp_path / "runs"
    with mock.patch.object(container, "fetch", wraps=container.fetch) as fetched, \
            egress.analysis(str(project), allow_all_hosts=True):
        seen = app.explore(manifest, project, record, "toy", out, picked=[chosen], choices=[chosen])
    print("ZAP_PROCESS_RESULT", runner, json.dumps({"state": seen["state"], "apps": seen["apps"], "gaps": seen["gaps"]}),
          flush=True)
    assert seen["state"] == "ran" and seen["kept"] == 1, seen
    assert seen["apps"][0]["explored"]["pressed"] == 1
    saved, = observed_entries.apps(manifest, "toy")
    print("ZAP_PROCESS_SAVED", runner, json.dumps({k: saved.get(k) for k in ("passive", "passive_gap")}), flush=True)
    assert "passive_gap" not in saved and saved["passive"]["coverage"] == "complete", saved
    assert not (out / "out" / "traffic.har").exists() and not (out / "out" / "session").exists()
    [request] = [r for page in saved["pages"] for control in page["controls"] for r in control.get("requests", ())]
    assert (request["method"], request["path"]) == ("GET", "/ping")
    kept = [*out.rglob("*"), *tmp_path.glob("manifest.sqlite*"), manifest.with_name(observed_entries.FILE)]
    assert not [str(path) for path in kept if path.is_file() and marker.encode() in path.read_bytes()]
    assert marker not in json.dumps(seen)
    # the execution brings back nothing of the app, its served phase only its record, its driver's log and its
    # build's log, and the browser's phase only its own folder (which `passive_run` empties into the driver's)
    copied = {call.args[2] for call in fetched.call_args_list if call.args[3] == out / "out"}
    browsed = {call.args[2] for call in fetched.call_args_list if call.args[3] == out}
    served = {call.args[2] for call in fetched.call_args_list if "served-0" in str(call.args[3])}
    assert not copied and browsed == {passive_run.INSIDE}, (copied, browsed)
    assert served == {f"{app.OUT}/{name}" for name in ("app-0.json", "driver-0.log", "build-0.log")}, served


@pytest.fixture
def without_zap():
    """Where ZAP's isolated path is not available (`zap.platform`): a requested web app keeps its planned gap."""
    with mock.patch.object(app.zap, "platform", return_value=False):
        yield


def test_only_the_precise_approved_web_exploration_reports_missing_isolation(without_zap):
    from daodan.core.dynamic import execution_cache
    entry = start("web", "dev")
    selected = {**entry, "kind": "starts", "source": "project"}
    yes = {**selected, "passive_scan": True}

    def planned(choices, picks=(selected,), explore=True, **extra):
        return app.plan({"starts": [{**entry, **extra}]}, explore=explore, picked=picks, choices=choices)

    ordinary = planned([selected])
    requested = planned([yes])
    assert ordinary["apps"] == requested["apps"] and len(requested["apps"]) == 1
    assert app._browser_run_options(requested)["replay_execution"] is False
    assert "outputs" not in app._browser_run_options(ordinary)
    gap, = [g for g in requested["gaps"] if g["kind"].startswith("passive_scan")]
    assert gap["kind"] == "passive_scan_not_started" and gap["root"] == "web"
    assert not execution_cache.reusable([gap])
    assert not execution_cache.reusable([{"kind": "passive_scan_not_finished"}])
    unsupported = planned([yes], surface="desktop")
    assert any(g["kind"] == "passive_scan_not_piloted" for g in unsupported["gaps"])
    for plan in (ordinary, planned(None, None, passive_scan=True), planned([yes], []), planned([yes], explore=False),
                 planned([yes], None), planned([{**yes, "argv": ["npm", "changed"]}]), planned([yes, selected]),
                 planned([yes], surface="web", grade="proposto"),
                 planned([{**yes, "kind": "tests"}])):
        assert not any(g["kind"].startswith("passive_scan") for g in plan["gaps"])
        assert "passive_requested" not in plan


@pytest.mark.parametrize("linux", [True, False])
def test_every_web_app_goes_behind_zap_after_the_execution_and_a_process_app_is_served_again(tmp_path, linux):
    from daodan.core.dynamic import passive_run
    image = {**image_start("web", service=None, port=8080), "surface": "web"}  # no `argv`: its Dockerfile is its words
    process = {**start("site", "dev"), "surface": "web"}
    picked = [{**one, "kind": "starts", "source": "project"} for one in (image, process)]
    with mock.patch.object(app.zap, "platform", return_value=linux):
        planned = app.plan({"starts": [image, process]}, explore=True, picked=picked,
                           choices=[{**one, "passive_scan": True} for one in picked])
    gaps = {g["root"]: g["detail"] for g in planned["gaps"] if g["kind"] == "passive_scan_not_started"}
    behind = {one["root"]: one for one in planned["apps"] if one.get("passive")}
    if not linux:
        assert not behind and "Kiri on Linux" in gaps["web"] and "Kiri on Linux" in gaps["site"]
        assert "after_execute" not in app._browser_run_options(planned)
        return
    assert set(behind) == {"web", "site"} and not gaps
    numbers = {root: one.get("_index", planned["apps"].index(one)) for root, one in behind.items()}
    options = app._browser_run_options(planned)
    visits = options["after_execute"]
    assert isinstance(visits, passive_run.Visits) and options["in_pod"] is True
    assert visits.apps[numbers["web"]]["port"] == 8080 and "serve" not in visits.apps[numbers["web"]]
    assert visits.apps[numbers["site"]]["serve"] is True and visits.apps[numbers["site"]]["recorded"] is True
    outputs = app._ordinary_outputs(planned)
    assert not {f"app-{n}.json" for n in numbers.values()} & set(outputs)
    _, execute = runner_module.build_scripts(planned, [])
    web, site = numbers["web"], numbers["site"]
    assert f"echo 'DAODAN-PASSIVE {web}'" in execute and f"driver-{web}.log" not in execute
    # the process app: the execution only marks its turn; the same script with DAODAN_SERVE=<n> starts it alone
    assert f'if [ -z "${{DAODAN_SERVE:-}}" ] || [ "$DAODAN_SERVE" = {site} ]; then' in execute
    assert f'if [ -z "${{DAODAN_SERVE:-}}" ] || [ "$DAODAN_SERVE" = {web} ]' not in execute
    assert (f'if [ -n "${{DAODAN_SERVE:-}}" ]; then' in execute and f"2> {app.OUT}/driver-{site}.log" in execute
            and f"else echo 'DAODAN-PASSIVE {site}'; fi" in execute and "DAODAN_SERVE_SECONDS=" in execute)
    assert "DAODAN_VERIFY_HTTP" not in execute  # served as it starts in the execution: an HTTP answer only with verify
    assert passive_run.marked(f"DAODAN-PASSIVE {web}\nDAODAN-PASSIVE x\n") == {web}
    chosen = {**picked[0], "passive_scan": True}
    assert dynamic.passive_requested(image, [chosen])
    assert not dynamic.passive_requested(image, [{**chosen, "mode": "dev"}])  # another start at the same place
    assert not dynamic.passive_requested(image, [{**chosen, "declared_in": "other/Dockerfile"}])


@pytest.mark.parametrize("written,expected", [
    (None, {"passive_gap": "passive_scan_not_started"}),
    ('{"gap": "passive_scan_not_started", "detail": "route"}', {"passive_gap": "passive_scan_not_started"}),
    ('{"gap": "passive_scan_not_finished"}', {"passive": {"version": "2.17.1", "coverage": "passive_scan_not_finished",
                                                          "alerts": [], "counts": {}}}),
    ('{"passive": {"version": "2.17.1", "coverage": "complete", "alerts": [{"url": "/?q=raw"}]}}',
     {"passive_gap": "passive_scan_not_started"}),
    ('{"passive": {"version": "2.17.1", "coverage": "complete", "withheld": 1, "alerts": [{"rule": "10038", '
     '"name": "CSP", "risk": "Medium", "confidence": "High", "method": "GET", "url": "/", "cwe": 693, "raw": "x"}]}}',
     {"passive": {"version": "2.17.1", "coverage": "complete", "counts": {"Medium": 1}, "alerts": [
         {"rule": "10038", "name": "CSP", "risk": "Medium", "confidence": "High", "method": "GET", "url": "/",
          "cwe": 693, "exact": False}]}}),
])
def test_the_record_takes_zap_s_verdict_only_through_the_second_boundary(tmp_path, written, expected):
    if written is not None:
        (tmp_path / "passive-0.json").write_text(written, encoding="utf-8")
    assert app._passive_verdict(tmp_path, 0) == expected


def test_requested_outputs_cover_the_whole_execution_and_preserve_original_module_numbers():
    planned = {"passive_requested": True, "explore": True, "apps": [
        {"_index": 1, "build": build("a"), "verify": [{"argv": ["npm", "test"]}, {}]},
        {"_index": 3, "surface": "desktop", "image": "built", "build": build("c")},
        {"_index": 4, "explore": False},
    ]}
    assert app._browser_run_options(planned)["outputs"] == {app.OUT: [
        "app-1.json", "driver-1.log", "explore-1.json", "build-1.log", "verify-1-0.log", "verify-1-1.log",
        "app-3.json", "driver-3.log", "window-3.json", "app-4.json", "driver-4.log",  # a window's reading
    ]}


def test_the_plan_starts_each_module_by_its_start_script_else_its_dev_script():
    record = {"starts": [start(".", "dev"), start(".", "start"), start("web", "dev", port=5000)]}
    planned = app.plan(record)
    assert [(one["root"], one["mode"], one["port"]) for one in planned["apps"]] == [(".", "start", None),
                                                                                    ("web", "dev", 5000)]
    assert planned["gaps"] == []


def test_a_start_that_needs_a_build_runs_the_modules_build_first():
    record = {"starts": [start("a", "start", needs_build=True), start("b", "dev")], "builds": [build("a")]}
    one, other = app.plan(record)["apps"]
    assert one["build"]["declared_in"] == "a/package.json#scripts.build" and "build" not in other


def test_where_two_tools_build_in_a_folder_a_start_runs_the_build_of_its_own():
    """**Example.** The folder has a Cargo.toml and a meson.build. The program Meson installs starts after `meson
    compile`, not after `cargo build`. A build the person set goes first all the same."""
    cargo = {**build("."), "runner": "cargo", "argv": ["cargo", "build"], "declared_in": "Cargo.toml"}
    meson = {**build("."), "runner": "meson", "argv": ["meson", "compile", "-C", "/b"], "declared_in": "meson.build"}
    till = {**start(".", "run", runner="meson"), "needs_build": True, "declared_in": "meson.build#shop-till"}
    assert app.build_of({"builds": [cargo, meson]}, till, ".") is meson
    assert app.build_of({"builds": [cargo, meson]}, {**till, "runner": "npm"}, ".") is cargo
    own = {**cargo, "by": "user"}
    assert app.build_of({"builds": [meson, own]}, till, ".") is own
    assert app.build_of({"builds": [meson]}, till, "till") is None


def test_two_net_projects_of_a_folder_are_built_each_before_its_own_start():
    """As `premap/dotnet.py` writes them: the project file declares both the start and its build. A proposal has the words
    of its start, with the port the README gives (`commands._proposed`), and another tool's start has neither build."""
    till, admin = ({"root": ".", "runner": "dotnet", "argv": ["dotnet", "run", "--project", f"{name}.csproj"],
                    "declared_in": f"{name}.csproj"} for name in ("Till", "Admin"))
    builds = [{**one, "argv": ["dotnet", "build", one["declared_in"]]} for one in (admin, till)]
    page = start(".", "start", needs_build=True)
    record = {"starts": [till, admin, page], "builds": builds}
    proposed = {**till, "port": 5000, "declared_in": "commands-box.json#a", "grade": "proposto"}
    assert [app.build_of(record, one, ".") for one in (admin, till, proposed)] == [*builds, builds[1]]
    assert app.build_of(record, page, ".") is None
    assert app.build_of({**record, "builds": [*builds, build(".")]}, page, ".") == build(".")
    own = {**builds[0], "by": "user"}  # the person's goes first, whatever file it names
    assert app.build_of({**record, "builds": [*builds, own]}, page, ".") is own


def test_a_start_that_names_its_build_runs_that_one_whatever_its_grade():
    """A start of a model's plan after a command of its folder names that build (`built_by`,
    `module_commands.merged`) and, picked, runs it, `proposto` as both are: choosing the start chose the pair. Any
    other start runs the module's (`build_of`), never a proposed one, even one that names it; and a chosen start whose
    build the record does not hold does not run, and says so."""
    proposed = {"by": "assistant", "grade": "proposto"}
    built = {**build("a"), "argv": ["npm", "run", "build:prod"], "declared_in": "commands-box.json#b", **proposed}
    named = {**start("a", "start", "preview", needs_build=True), "declared_in": "commands-box.json#s",
             "built_by": built["declared_in"], **proposed}
    preselected = {**start("a", "start", needs_build=True), "built_by": built["declared_in"]}
    record = {"starts": [preselected, named], "builds": [built, build("a")]}
    assert [one["build"] for one in app.plan(record)["apps"]] == [build("a")]
    picked = [one for one in dynamic.offered(None, record) if one["declared_in"] == named["declared_in"]]
    [one] = app.plan(record, picked=picked)["apps"]
    assert one["argv"] == ["npm", "run", "preview"] and one["build"] == built
    planned = app.plan({**record, "builds": [build("a")]}, picked=picked)
    assert planned["apps"] == [] and [(gap["kind"], gap["path"]) for gap in planned["gaps"]] == [
        ("build_command_missing", named["declared_in"])]


def test_a_start_that_needs_a_build_nobody_declares_does_not_run_and_says_why():
    record = {"starts": [start(".", "start", needs_build=True)],
              "gaps": [{"kind": "build_command_missing", "path": "package.json", "detail": "no build", "source": "x"}]}
    planned = app.plan(record)
    assert planned["apps"] == [] and [gap["kind"] for gap in planned["gaps"]] == ["build_command_missing"]


def test_pnpm_yarn_and_node_s_own_programs_run_and_a_runner_with_no_preparation_is_a_gap_with_its_name():
    """Node's own programs and the managers corepack runs as the restores do (`preparation.RESTORES`' `before`) have
    their preparation; a program none prepares is `start_runner_not_supported`, naming it."""
    assert set(app.COREPACK) == {"pnpm", "yarn"}
    user = {**start("api", "start", runner="node"), "argv": ["node", "server.js"], "declared_in": "project.daodan"}
    planned = app.plan({"starts": [start(".", "dev", runner="pnpm"), start("web", "dev", runner="yarn"), user,
                                   start("deno", "dev", runner="deno")]})
    assert [(one["root"], one["argv"]) for one in planned["apps"]] == [
        (".", ["pnpm", "run", "dev"]), ("api", ["node", "server.js"]), ("web", ["yarn", "run", "dev"])]
    assert [(gap["kind"], gap["runner"], gap["path"]) for gap in planned["gaps"]] == [
        ("start_runner_not_supported", "deno", "deno/package.json#scripts.dev")]
    assert "no preparation" in planned["gaps"][0]["detail"]


def test_bun_honors_declarations_and_is_runnable_without_one():
    """mise installs Bun at the version the project states (`preparation.toolchains`; a range as its newest
    release), never one it would pick."""
    record = {"starts": [start(".", "start", runner="bun")]}
    for version, at in (("1.2.2", ".bun-version"), (">=1.1", "package.json#engines")):
        stated = app.plan({**record, "toolchains": [{"tool": "bun", "version": version, "declared_in": at}]})
        assert [one["argv"] for one in stated["apps"]] == [["bun", "run", "start"]] and stated["gaps"] == []
        assert stated["toolchains"] == [{"tool": "bun", "version": version, "declared_in": at}]
    planned = app.plan({**record, "toolchains": []})
    assert [one["runner"] for one in planned["apps"]] == ["bun"]
    assert planned["toolchains"] == [] and not planned["gaps"]


def test_a_build_whose_runner_has_no_preparation_keeps_its_start_from_running():
    record = {"starts": [start(".", "start", needs_build=True)], "builds": [build(".", runner="deno")]}
    planned = app.plan(record)
    assert planned["apps"] == []
    assert [(gap["kind"], gap["path"]) for gap in planned["gaps"]] == [
        ("start_runner_not_supported", "package.json#scripts.build")]


# --- the other families: Cargo, Go, .NET and Python --------------------------------------------------------------

CARGO = {"root": "cli", "mode": "run", "runner": "cargo", "argv": ["cargo", "run", "--bin", "cli"],
         "declared_in": "cli/src/main.rs", "port": None, "needs_build": True}  # as `premap/cargo.py` writes them
CARGO_BUILD = {"root": "cli", "runner": "cargo", "argv": ["cargo", "build"], "declared_in": "cli/Cargo.toml"}
GO = {"root": ".", "mode": "run", "runner": "go", "argv": ["go", "run", "./cmd/api"],
      "declared_in": "go.mod#example.com/app/cmd/api", "port": None, "needs_build": False}
DOTNET = {"root": "src/Api", "mode": "run", "runner": "dotnet", "argv": ["dotnet", "run", "--project", "Api.csproj"],
          "declared_in": "src/Api/Api.csproj", "port": None, "needs_build": False}
SCRIPT = {"root": "py", "mode": "run", "runner": "serve", "argv": ["serve"], "declared_in": "py/pyproject.toml#project.scripts.serve",
          "port": None, "needs_build": False}  # a script of `[project.scripts]` (`premap/python_build.py`)
PYTHON = {"root": "py", "kind": "python-project", "manifest": "py/pyproject.toml"}


def test_each_family_of_the_restores_is_prepared_and_a_runner_of_none_is_a_gap_with_its_name():
    """The runner's manager names the family (`preparation.RESTORES`); a program of a Python folder's environment is Python's; a
    program of no family is `start_runner_not_supported`, as before."""
    odd = {**SCRIPT, "root": "elsewhere", "runner": "uvicorn", "argv": ["uvicorn", "main:app"], "declared_in": "project.daodan"}
    planned = app.plan({"starts": [CARGO, GO, DOTNET, SCRIPT, odd], "builds": [CARGO_BUILD], "units": [PYTHON]})
    assert {one["root"]: (one["family"], one["argv"]) for one in planned["apps"]} == {
        "cli": ("cargo", CARGO["argv"]), ".": ("go", GO["argv"]), "src/Api": ("dotnet", DOTNET["argv"]),
        "py": ("python", SCRIPT["argv"])}
    assert [one["build"]["argv"] for one in planned["apps"] if one.get("build")] == [["cargo", "build"]]  # before `cargo run`
    assert [(gap["kind"], gap["runner"]) for gap in planned["gaps"]] == [("start_runner_not_supported", "uvicorn")]
    assert planned["roots"] == []  # no Node start: the project's Node restore does not run, Node is only the driver's


def test_a_go_program_with_a_window_is_built_before_its_start_and_waited_for_by_its_window():
    """As `premap/go.py` writes it: the toolkit's C code compiles in the build's time, not in the start's wait."""
    window = {**GO, "needs_build": True, "surface": "desktop", "reaches": {"chain": ["cmd/api"], "tech": "fyne"}}
    build_of_it = {"root": ".", "runner": "go", "argv": ["go", "build", "-o", "/dev/null", "./cmd/api"],
                   "declared_in": "go.mod"}
    planned = app.plan({"starts": [window], "builds": [build_of_it]})
    [one] = planned["apps"]
    assert (one["family"], one["surface"], one["build"]) == ("go", "desktop", build_of_it) and app.runner.by_window(one)
    prepare, execute = app.scripts(planned, [], app._restored(Path("/nowhere"), planned))
    assert " xorg-dev" in prepare and "xvfb-run" in execute
    assert execute.index("timeout -k 30 900 go build -o /dev/null ./cmd/api") < execute.index("go run ./cmd/api")
    assert app.plan({"starts": [GO], "builds": [build_of_it]})["apps"][0].get("build") is None  # a start with no window


def test_a_family_runs_on_the_toolchain_the_pre_map_states_for_its_folder():
    """As the observers: the rustup file of the crate's folder (a `rust-version` is a minimum, never installed), Go's go.mod, the
    .NET SDK of global.json."""
    stated = [{"tool": "rust", "version": "1.80", "declared_in": "cli/Cargo.toml"},
              {"tool": "rust", "version": "1.85.0", "declared_in": "cli/rust-toolchain"},
              {"tool": "go", "version": "1.24.0", "declared_in": "go.mod"},
              {"tool": "dotnet", "version": "8.0.404", "declared_in": "global.json"}]
    planned = app.plan({"starts": [CARGO, GO, DOTNET], "builds": [CARGO_BUILD], "toolchains": stated})
    assert planned["toolchains"] == [stated[2], stated[1], stated[3]]  # by the apps' folders: `.`, `cli`, `src/Api`
    assert app.plan({"starts": [GO], "toolchains": stated})["toolchains"] == [stated[2]]


def test_the_starts_of_the_other_families_are_alternatives_of_the_list_with_their_source_and_file():
    offered = dynamic.offered(None, {"starts": [start(".", "dev"), CARGO, SCRIPT]})  # the list of the commands (`T3.B.23`)
    assert [(one["root"], one["source"], one["declared_in"], one["argv"]) for one in offered] == [
        (".", "project", "package.json#scripts.dev", ["npm", "run", "dev"]),
        ("cli", "project", "cli/src/main.rs", CARGO["argv"]), ("py", "project", SCRIPT["declared_in"], SCRIPT["argv"])]


def test_each_family_s_toolchain_and_restore_run_in_the_preparation_and_the_declared_words_in_the_execution():
    planned = app.plan({"starts": [CARGO, GO, DOTNET], "builds": [CARGO_BUILD]})
    own = app._restored(Path("/nowhere"), planned)
    prepare, execute = app.scripts(planned, [], own)
    assert all(f" latest {name}" in prepare for name in ("rust", "go", "dotnet"))
    assert preparation.rust.STD_SETUP not in prepare and preparation.rust.RUST_STD not in own["files"]
    assert preparation.restore("cargo", ["cli"]) in prepare and preparation.restore("go", ["."]) in prepare
    assert preparation.restore("dotnet", ["src/Api"]) in prepare
    assert prepare.index(preparation.setup(["node"])["lines"][0]) < prepare.index("cd /work")  # Node: the driver's
    assert "( cd /work/cli && timeout -k 30 900 cargo build )" in execute
    assert "'cargo run --bin cli'" in execute and "'go run ./cmd/api'" in execute
    assert "'dotnet run --project Api.csproj'" in execute
    stated = app.plan({"starts": [DOTNET], "toolchains": [{"tool": "dotnet", "version": "8.0.404", "declared_in": "global.json"}]})
    assert app._restored(Path("/nowhere"), stated)["setup"] == []  # the stated SDK, installed by mise, in place of Daodan's


def test_a_make_goal_is_a_start_and_a_build_of_the_make_family_with_the_configure_in_the_preparation(tmp_path):
    """A start and a build the commands box takes from GNU Make's nodes (`make <goal>`): the image's Make and
    compilers, nothing restored; where a configure of the project's own writes the folder's Makefile from its
    Makefile.in (`premap.make.own_configure`, asked of the folder whatever Makefile it tracks), it runs in the
    preparation first; Autotools' configure is not one, nor a folder without one."""
    record = {"starts": [{"root": "srv", "mode": "start", "runner": "make", "argv": ["make", "run"], "port": 8080,
                          "declared_in": "srv/Makefile.in:20", "needs_build": True}],
              "builds": [{"root": "srv", "runner": "make", "argv": ["make", "server"],
                          "declared_in": "srv/Makefile.in:12"}]}
    planned = app.plan(record)
    [one] = planned["apps"]
    assert (one["family"], one["build"]["argv"]) == ("make", ["make", "server"]) and planned["gaps"] == []
    (tmp_path / "srv").mkdir()
    for name in ("Makefile.in", "configure", "Makefile"):
        (tmp_path / "srv" / name).write_text("", encoding="utf-8")
    own = app._restored(tmp_path, planned)
    prepare, execute = app.scripts(planned, [], own)
    assert f"( cd /work/srv && {premap_make.CONFIGURE} )" in prepare and prepare.count(premap_make.CONFIGURE) == 1
    assert "( cd /work/srv && timeout -k 30 900 make server )" in execute and "'make run'" in execute
    (tmp_path / "srv" / "configure.ac").write_text("", encoding="utf-8")  # Autotools' configure: written apart
    assert premap_make.CONFIGURE not in app.scripts(planned, [], app._restored(tmp_path, planned))[0]
    assert premap_make.CONFIGURE not in app.scripts(planned, [], app._restored(tmp_path / "srv", planned))[0]


def test_a_mise_task_is_a_start_and_a_build_of_the_mise_family_on_the_toolchains_its_configuration_states():
    """`mise run <task>` from mise's nodes: mise at Daodan's pin on `PATH`, the exact toolchains the folder's mise
    configuration states installed in the preparation (`toolchains()`), and the execution offline with no install."""
    stated = [{"tool": "zig", "version": "0.16.0", "declared_in": "web/.config/mise/config.toml"},
              {"tool": "python", "version": "3.12.4", "declared_in": "other/mise.toml"}]
    record = {"starts": [{"root": "web", "mode": "start", "runner": "mise", "argv": ["mise", "run", "demo:start"],
                          "port": 8765, "declared_in": "web/.config/mise/config.toml:23", "needs_build": True}],
              "builds": [{"root": "web", "runner": "mise", "argv": ["mise", "run", "build"],
                          "declared_in": "web/.config/mise/config.toml:5"}], "toolchains": stated}
    planned = app.plan(record)
    [one] = planned["apps"]
    assert one["family"] == "mise" and planned["gaps"] == [] and planned["toolchains"] == stated[:1]
    own = app._restored(Path("/nowhere"), planned)
    prepare, execute = app.scripts(planned, [], own)
    assert all(line in prepare for line in preparation.setup(["mise"])["lines"])
    assert "mise install zig@0.16.0" in prepare and "python@3.12.4" not in prepare
    assert runner_module.MISE_ENV in execute and "MISE_TASK_RUN_AUTO_INSTALL=false" in runner_module.MISE_ENV
    assert "( cd /work/web && timeout -k 30 900 mise run build )" in execute and "'mise run demo:start'" in execute


def test_a_mise_task_takes_the_toolchains_of_the_folders_above_and_of_tool_versions_the_nearest_winning():
    """mise merges the configurations of the task's folder and of the folders above it, `.tool-versions` among them;
    for a tool stated twice the nearest folder's version runs; a sibling folder's configuration is not read."""
    stated = [{"tool": "node", "version": "20.11.1", "declared_in": ".tool-versions"},
              {"tool": "python", "version": "3.11.9", "declared_in": "mise.toml"},
              {"tool": "python", "version": "3.12.4", "declared_in": "apps/.mise.toml"},
              {"tool": "zig", "version": "0.16.0", "declared_in": "apps/web/mise.toml"},
              {"tool": "go", "version": "1.22.0", "declared_in": "apps/api/mise.toml"},
              {"tool": "ruby", "version": "3.3.0", "declared_in": "apps/web/Gemfile"}]
    assert runner_module.stated_toolchains({"toolchains": stated}, {"family": "mise", "root": "apps/web"}) == [
        stated[0], stated[2], stated[3]]


@pytest.mark.parametrize(("runner", "file"), [("just", "justfile"), ("task", "Taskfile.yml")])
def test_a_just_recipe_or_a_task_is_a_start_and_a_build_of_its_runner_s_family(runner, file):
    """`just <recipe>` and `task <name>` from their runners' nodes: the runner at Daodan's pin (`preparation.NEEDS`,
    the pre-map's own) unpacked on `PATH` in the preparation, the build then the start in the execution."""
    record = {"starts": [{"root": "web", "mode": "start", "runner": runner, "argv": [runner, "serve"], "port": 8000,
                          "declared_in": f"web/{file}:9", "needs_build": True}],
              "builds": [{"root": "web", "runner": runner, "argv": [runner, "build"], "declared_in": f"web/{file}:3"}]}
    planned = app.plan(record)
    assert [one["family"] for one in planned["apps"]] == [runner] and planned["gaps"] == []
    own = app._restored(Path("/nowhere"), planned)
    prepare, execute = app.scripts(planned, [], own)
    assert f" latest {runner}" in prepare
    assert preparation.NEEDS[runner]["files"][0] not in own["files"]
    assert f"( cd /work/web && timeout -k 30 900 {runner} build )" in execute and f"'{runner} serve'" in execute


def test_a_cmake_executable_is_configured_in_the_preparation_then_built_and_started_from_its_build_folder():
    """`premap.cmake`'s start and build of an `EXECUTABLE` target: CMake at Daodan's pin, the top folder configured
    where the registries are open (FetchContent), the build and the artifact in the execution."""
    from daodan.core.premap import cmake
    built = cmake.build_folder(".")
    record = {"starts": [{"root": "app", "mode": "run", "runner": "cmake", "declared_in": "app/CMakeLists.txt",
                          "line": 1, "port": None, "needs_build": True, "argv": [f"{built}/app/calc"]}],
              "builds": [{"root": "app", "runner": "cmake", "argv": ["cmake", "--build", built],
                          "declared_in": "CMakeLists.txt"}]}
    planned = app.plan(record)
    [one] = planned["apps"]
    assert one["family"] == "cmake" and planned["gaps"] == []
    own = app._restored(Path("/nowhere"), planned)
    prepare, execute = app.scripts(planned, [], own)
    assert " latest cmake" in prepare
    assert f"( cd /work && cmake -S . -B {built} -DCMAKE_BUILD_TYPE=Debug )" in prepare
    assert f"( cd /work/app && timeout -k 30 900 cmake --build {built} )" in execute
    assert f" {built}/app/calc > " in execute  # the artifact, as the driver's command


def test_a_cmake_app_whose_top_folder_declares_conan_is_restored_as_the_analyzer_restores_it(tmp_path):
    """A top folder with a conanfile: its restore is the analyzer's (`indexers.clang.restores`), Debug on Release
    dependencies, before the configure, which reads the initial cache naming Conan's toolchain."""
    from daodan.core.indexers import clang as clang_index
    from daodan.core.premap import cmake
    built = cmake.build_folder(".")
    (tmp_path / "conanfile.txt").write_text("[requires]\nfmt/10.2.1\n", encoding="utf-8")
    record = {"starts": [{"root": "app", "mode": "run", "runner": "cmake", "declared_in": "app/CMakeLists.txt",
                          "line": 1, "port": None, "needs_build": True, "argv": [f"{built}/app/calc"]}],
              "builds": [{"root": "app", "runner": "cmake", "argv": ["cmake", "--build", built],
                          "declared_in": "CMakeLists.txt"}]}
    planned = app.plan(record)
    own = app._restored(tmp_path, planned)
    prepare, _execute = app.scripts(planned, [], own)
    [restore] = clang_index.restores(tmp_path, ["."], "Debug").values()
    assert " latest cmake" in prepare and prepare.index(" latest conan") < prepare.index(restore["line"])
    after_restore = prepare.partition(restore["line"])[2]
    assert after_restore.index(restore["init"]) < after_restore.index(f'cmake "$@" -S . -B {built}')
    assert '-s "&:build_type=Debug"' in restore["line"]


@pytest.mark.parametrize(("version", "declared_in", "installed"), [
    ("1.16", "go.mod", None),
    ("go1.22.4", "go.work", None),
    ("go99.1.0", "go.work", "99.1.0"),
    ("1.22.4", ".go-version", "1.22.4"),
])
def test_go_start_prepares_one_toolchain_for_the_project_requirement(version, declared_in, installed):
    planned = app.plan({"starts": [GO], "toolchains": [
        {"tool": "go", "version": version, "declared_in": declared_in}]})
    own = app._restored(Path("/nowhere"), planned)
    prepare, execute = app.scripts(planned, [], own)
    assert (preparation.GO in own["files"]) == (installed is None)
    assert preparation.restore("go", ["."]) in prepare
    assert "'go run ./cmd/api'" in execute
    if installed:
        assert f"install go@{installed}" in prepare
    else:
        assert "install go@" not in prepare


def test_a_python_app_runs_in_the_environment_of_its_folder_with_the_project_installed_and_its_programs_first(tmp_path):
    played = Played({"app-0.json": result()}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    project = write(tmp_path / "proj", {"py/pyproject.toml": '[build-system]\nrequires = ["setuptools"]\n[project]\nname = "p"\n'
                                                            'version = "1"\n[project.scripts]\nserve = "p.web:main"\n',
                                        "py/uv.lock": "version = 1\n", "py/p/__init__.py": ""})
    planned = app.plan({"starts": [SCRIPT], "units": [PYTHON]})
    with mock.patch.object(container, "run_in_container", played), \
            mock.patch.object(container, "free_memory", return_value=64 * 2**30), \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        app.observe(project, planned, tmp_path / "runs")
        inputs = played.given["inputs"]()
    prepare, execute = played.given["prepare"][2], played.given["command"][2]
    venv = f"{preparation.python.venv('py')}/bin/python"
    assert preparation.restore("uv", ["py"]) in prepare and f"uv pip install -q --python {venv} --no-deps -e /work/py" in prepare
    assert f'_daodan_py={venv}' in execute and 'export PATH="$VIRTUAL_ENV/bin:$PATH"' in execute
    assert 'export UV_PROJECT_ENVIRONMENT="$VIRTUAL_ENV"' in execute and " serve > " in execute
    assert f"{app.IN}/mise" in inputs and f"{app.IN}/node.tar.gz" in inputs  # Node for the driver
    assert f"{app.IN}/uv.tar.gz" not in inputs and prepare.index(" latest uv") < prepare.index("uv sync")
    assert set(container.REGISTRIES) <= set(played.given["registries"])
    assert "npm ci" not in prepare and "npm install --ignore-scripts" not in prepare  # no Node restore of the project


def test_a_project_s_containers_get_the_memory_the_person_set_for_it_else_what_the_host_gives_now(tmp_path, monkeypatch):
    """`runner.shape`: the container that builds, tests and starts the project gets the memory the person kept for it
    on this machine (`commands.set_memory_gb`) with the CPUs of a CI's runner; without one, what the host gives as the
    run starts: a CI runner's shape, or as many CPUs as its free memory carries (`container.shape`). The script takes
    its CPUs from the run (`runner.CPUS_ENV`)."""
    from daodan.core import commands
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    played = Played({"app-0.json": result()}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    project = write(tmp_path / "proj", {"py/pyproject.toml": '[build-system]\nrequires = ["setuptools"]\n[project]\nname = "p"\n'
                                                            'version = "1"\n[project.scripts]\nserve = "p.web:main"\n',
                                        "py/uv.lock": "version = 1\n", "py/p/__init__.py": ""})
    planned, given = app.plan({"starts": [SCRIPT], "units": [PYTHON]}), []
    for kept, free in ((None, 64), (8, 64), (None, 9), (None, 1), (None, None)):
        with mock.patch.object(container, "run_in_container", played), \
                mock.patch.object(container, "free_memory", return_value=free and free * 2**30), \
                mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
            commands.set_memory_gb(str(project), kept)
            app.observe(project, planned, tmp_path / "runs")
            given.append((played.given["env"][runner_module.CPUS_ENV], played.given["memory"] / 2**30))
    assert given == [("4", 16), ("4", 8), ("3", 7.5), ("1", 2.5), ("4", 16)]
    assert played.given["memory_exact"] is True  # the run sized itself, memory with CPUs: the container adds nothing
    assert "PYTHON_CPU_COUNT" in played.given["workers"]["variables"]


GRADLE = {"root": "shop/api", "mode": "start", "runner": "gradle", "argv": ["gradle", ":api:bootRun"], "port": None,
          "needs_build": False, "declared_in": "shop/api/build.gradle.kts#plugins.org.springframework.boot"}
MAVEN = {"root": "billing", "mode": "start", "runner": "mvn", "argv": ["mvn", "-pl", "com.acme:billing", "spring-boot:run"],
         "port": None, "needs_build": False, "declared_in": "billing/pom.xml#build.plugins.spring-boot-maven-plugin"}
WRAPPED = {**MAVEN, "runner": "./mvnw", "argv": ["./mvnw", "spring-boot:run"], "port": 8080, "by": "user",
           "grade": "confermato", "declared_in": "project.daodan"}  # a person's command, with its port
JVM = {"units": [{"root": "shop", "kind": "gradle-project"}, {"root": "shop/api", "kind": "gradle-project"},
                 {"root": "billing", "kind": "maven-module"}],
       "toolchains": [{"tool": "java", "version": "21", "declared_in": "shop/api/build.gradle.kts#java.toolchain"},
                      {"tool": "java", "version": "17.0.9", "declared_in": ".java-version"}]}


def test_a_gradle_or_maven_start_is_an_app_of_its_build_with_the_jdk_the_build_states():
    """As its tests (`dynamic/jvm.py`): the build is the outermost unit of the tool that holds the start's folder, the JDK the
    one stated above the image's; the program or its wrapper, as a person's command has it. No JDK is one of the plan's
    toolchains, which mise would install as they are, the image's own too."""
    planned = app.plan({"starts": [GRADLE, MAVEN], **JVM})
    assert [(gap["kind"], gap.get("runner")) for gap in planned["gaps"]] == []
    found = {one["root"]: (one["family"], one["jvm"]["root"], (one["jvm"]["jdk"] or {}).get("version")) for one in planned["apps"]}
    assert found == {"shop/api": ("gradle", "shop", "21"), "billing": ("maven", "billing", None)}
    assert planned["toolchains"] == [] and planned["roots"] == []
    [one] = app.plan({"starts": [WRAPPED], **JVM})["apps"]
    assert (one["family"], one["port"], one["argv"], one["jvm"]["root"]) == ("maven", 8080, WRAPPED["argv"], "billing")
    [alone] = app.plan({"starts": [{**GRADLE, "root": "."}]})["apps"]  # no unit holds it: its own folder
    assert alone["jvm"] == {"root": "", "jdk": None, "toolchains": []}


def test_a_jvm_start_runs_under_the_head_of_its_tests_with_its_own_words(tmp_path):
    """The preparation is a script of its own (`jvm.script`): the build tool, the JDK, the tool's restore in the build's
    folder, the compile. The execution runs the declared words, not offline, under the same head: the build tool on the
    path, the JVM's home at HOME, Gradle's daemon off. The other families' lines are not under it."""
    import shlex
    from daodan.core.indexers import jvm
    planned = app.plan({"starts": [GRADLE, MAVEN, GO], **JVM})
    own = app._restored(tmp_path, planned)
    prepare, execute = app.scripts(planned, [], own)
    maven, gradle = [shlex.split(line)[2] for line in own["jvm"]]  # by folder
    for script, tool, root, jdk in ((gradle, "gradle", "shop", 21), (maven, "maven", "billing", jvm.JDK)):
        assert f"DAODAN_JDK={jdk}\nDAODAN_ROOT={root}\n" in script and preparation.UNPACK_JDK in script
        assert preparation.restore(tool, ["."]) in script and f"step compile {app.COMPILE[tool]}" in script
    assert "java@21" in gradle and "java@" not in maven
    assert own["jvm"][0] in prepare and own["jvm"][1] in prepare and "cd /work || exit 70" in prepare
    started = [line for line in execute.splitlines() if "node " in line]
    assert "gradle :api:bootRun" in execute and "mvn -pl com.acme:billing spring-boot:run" in execute
    assert "--offline" not in execute and execute.count("-Dorg.gradle.daemon=false") == 2  # the JVM apps', not Go's
    assert jvm.ON_PATH.splitlines()[0] in execute and "-Duser.home=$HOME" in execute
    assert "proxyHost" not in prepare + execute  # no program is told a proxy: the run's network leads to the gateway
    assert f"DAODAN_OUT={app.OUT} bash -c " in execute and any("go run ./cmd/api" in line for line in started)


def test_a_jvm_app_carries_the_jdk_and_its_own_build_tool_alone_and_gets_the_jvm_s_limits_and_hosts(tmp_path):
    from daodan.core.indexers import jvm
    played = Played({"app-0.json": result()}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    project = write(tmp_path / "proj", {"pom.xml": "<project/>", "build.gradle": ""})
    record = {"starts": [{**MAVEN, "root": ".", "argv": ["mvn", "spring-boot:run"]}],
              "units": [{"root": ".", "kind": "maven-module"}, {"root": ".", "kind": "gradle-project"}]}
    with mock.patch.object(container, "run_in_container", played), \
            mock.patch.object(container, "free_memory", return_value=64 * 2**30), \
            mock.patch.object(jvm, "fetched", lambda url, target, digest, **more: target), \
            mock.patch.object(preparation.jvm, "fetched", lambda url, target, digest, **more: target), \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        app.observe(project, app.plan(record), tmp_path / "runs")
        inputs = played.given["inputs"]()
    assert f"{preparation.IN}/mise" in inputs and not any("apache-maven-" in path for path in inputs)
    assert "latest maven" in played.given["prepare"][2] and "latest java" in played.given["prepare"][2]
    assert not any("gradle" in path or path.startswith(jvm.LIB) for path in inputs)  # its tool alone, no scip-java
    assert played.given["pids"] == jvm.PIDS
    assert set(jvm.READ_ONLY) <= set(played.given["registries"])
    assert "proxy.golang.org" not in played.given["registries"]  # the JVM's read-only hosts, not every registry


ELECTRON = {"root": "desk", "mode": "start", "runner": "npm", "argv": ["npm", "exec", "electron", "."], "port": None,
            "needs_build": False, "declared_in": "desk/package.json#main", "surface": "webview", "pilot": "electron"}


def test_an_electron_app_is_launched_by_its_pilot_on_a_screen_of_its_own_and_the_others_are_not():
    """`T3.B.16.1`: the package's own installer brings the binary in the preparation, through the proxy; the execution has
    an X server; the explorer gets the pilot, and waits for no port. A web app of the same run has none of it."""
    planned = app.plan({"starts": [ELECTRON, start("web", "start", port=3000)]}, explore=True)
    assert [(one["root"], one["surface"], one.get("pilot"), one["family"]) for one in planned["apps"]] == [
        ("desk", "webview", "electron", "node"), ("web", "web", None, "node")]
    prepare, execute = app.scripts(planned, ["RESTORE"])
    assert "electron/install.js" in prepare and "cd /work/desk" in prepare and "xvfb" in prepare and "libwebkit2gtk" not in prepare
    assert prepare.index("RESTORE") < prepare.index("electron/install.js")
    assert "Xvfb :99" in execute and "export DISPLAY=:99" in execute
    [desk, web] = [line for line in execute.splitlines() if "explore.cjs" in line]
    assert " electron >" in desk and " electron >" not in web
    alone = app.scripts(app.plan({"starts": [start("web", "start", port=3000)]}, explore=True), [])
    assert not any("Xvfb" in script or "electron" in script for script in alone)


def test_a_window_with_no_exploration_still_installs_its_x_server_from_the_archives(tmp_path):
    """The preparation installs Xvfb with apt whenever an app has a pilot, but the archives were open and the
    preparation kept only with a browser: on actual and electron-fiddle (Kiri corpus, run 48558041954), started with
    no exploration, apt had 403 from the proxy and the window had no screen. A web app alone opens neither."""
    played = Played({"app-0.json": result()}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    observe(tmp_path, played, apps=[{**ELECTRON, "family": "node"}], explore=False)
    assert played.given["keep_root"] is True and "xvfb" in played.given["prepare"][2]
    assert set(app.javascript.ARCHIVES) <= set(played.given["registries"])
    played = Played({"app-0.json": result()}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    observe(tmp_path, played, explore=False)
    assert played.given["keep_root"] is False and not set(app.javascript.ARCHIVES) & set(played.given["registries"])


def test_an_electron_start_without_exploration_disables_sandbox_and_waits_for_its_window(tmp_path):
    """Without browser exploration, an Electron start still runs in Kiri's root container: it exports
    ELECTRON_DISABLE_SANDBOX=1 (read before Electron's uid==0 fatal check), installs python3-xlib,
    and waits for its window on DISPLAY=:99 via app.cjs instead of timing out looking for a TCP port."""
    planned = app.plan({"starts": [ELECTRON, start("web", "start", port=3000)]}, explore=False)
    prepare, execute = app.scripts(planned, ["RESTORE"])
    assert "python3-xlib" in prepare and "xvfb" in prepare and "electron/install.js" in prepare
    assert "export ELECTRON_DISABLE_SANDBOX=1" in execute
    [desk, web] = [line for line in execute.splitlines() if "app.cjs" in line]
    assert "DAODAN_READY_WINDOW=1 " in desk and "DAODAN_READY_WINDOW=1 " not in web
    assert "explore.cjs" not in execute

    tauri_execute = app.scripts(app.plan({"starts": [TAURI]}, explore=False), [])[1]
    assert "ELECTRON_DISABLE_SANDBOX" not in tauri_execute and "DAODAN_READY_WINDOW=1 " in tauri_execute

    explored_plan = app.plan({"starts": [ELECTRON]}, explore=True)
    [explored_line] = [line for line in app.scripts(explored_plan, [])[1].splitlines() if "explore.cjs" in line]
    assert "DAODAN_READY_WINDOW=1 " not in explored_line
    assert "window-0.json" not in app._ordinary_outputs(explored_plan)
    assert "window-0.json" in app._ordinary_outputs(app.plan({"starts": [ELECTRON]}, explore=False))

    played = Played({"app-0.json": result(address=None, port=None, window={"id": "0x1", "title": "Caprine"})},
                    {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    seen = observe(tmp_path, played, apps=[{**ELECTRON, "family": "node"}], explore=False)
    assert f"{app.IN}/{app.runner.WINDOW_PROBE.name}" in played.inputs
    assert seen["apps"][0]["state"] == "ready" and seen["apps"][0]["window"] == {"id": "0x1", "title": "Caprine"}
    assert seen["gaps"] == []


TAURI = {"root": "desk", "mode": "dev", "runner": "npm", "argv": ["npm", "run", "tauri", "--", "dev", "--no-watch"], "port": None,
         "needs_build": False, "declared_in": "desk/package.json#scripts.tauri", "surface": "webview", "pilot": "tauri"}


def test_a_tauri_app_gets_webkitgtk_its_crates_and_the_time_to_compile(tmp_path):
    """`T3.B.16.4`: the packages Tauri asks for on Debian beside the X server; Cargo's restore in `src-tauri` with the Rust
    the pre-map states there, else Daodan's; the pilot waits for a compile, the others do not."""
    planned = app.plan({"starts": [TAURI, start("web", "start", port=3000)], "toolchains": [
        {"tool": "rust", "version": "1.90.0", "declared_in": "desk/src-tauri/rust-toolchain.toml"}]}, explore=True)
    assert [(one["root"], one.get("pilot"), one["family"]) for one in planned["apps"]] == [("desk", "tauri", "node"), ("web", None, "node")]
    assert [item["tool"] for item in planned["toolchains"]] == ["rust"]
    project = write(tmp_path / "proj", {"desk/package.json": "{}", "desk/src-tauri/Cargo.toml": "[package]\n"})
    own = app._restored(project, planned)
    assert any("cargo fetch" in line and "desk/src-tauri" in line for line in own["lines"])
    prepare, execute = app.scripts(planned, ["RESTORE"], own)
    assert "libwebkit2gtk-4.1-dev" in prepare and "xvfb" in prepare and "electron/install.js" not in prepare
    [desk, web] = [line for line in execute.splitlines() if "explore.cjs" in line]
    assert f" {app.T}/node/bin/node " in desk  # Daodan's Node, whatever the project states
    assert f" {app.READY + app.BUILD} " in desk and desk.split(" > ")[0].endswith(" tauri") and f" {app.READY} " in web
    planned = app.plan({"starts": [TAURI]}, explore=True)
    assert "latest rust" in app.scripts(planned, [], app._restored(project, planned))[0]
    assert not planned["toolchains"]


def test_the_drivers_of_the_exploration_are_all_carried_into_the_container_and_key_its_reuse(tmp_path):
    """Each module the explorer requires beside itself is an input of the run and part of its reuse key."""
    required = [line.split("'")[1] for line in app.EXPLORER.read_text(encoding="utf-8").splitlines() if "require('./" in line for line in [line[line.index("require('./"):]]]
    assert {Path(name).name for name in required} <= {path.name for path in app.DRIVERS}


def test_an_electron_app_that_opens_no_window_is_not_started_with_what_it_said(tmp_path):
    played = Played({"app-0.json": json.dumps({"state": "not_launched", "address": None, "port": None, "seconds": 3,
                                               "stopped": "exited", "left": [], "tail": "Error: no window"})}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    project = write(tmp_path / "proj", {"desk/package.json": "{}"})
    with mock.patch.object(container, "run_in_container", played), \
            mock.patch.object(container, "free_memory", return_value=64 * 2**30), \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        seen = app.observe(project, app.plan({"starts": [ELECTRON]}, explore=True), tmp_path / "runs")
    [gap] = [gap for gap in seen["gaps"] if gap["kind"] == "app_not_started"]
    assert gap["detail"] == "npm exec electron . in desk opened no window: Error: no window"
    assert not [name for name in played.given["env"] if "PROXY" in name.upper()]  # Electron's download is told none


def test_the_chosen_start_of_a_folder_is_the_user_s_then_the_assistant_s_then_the_project_s_start_before_dev():
    mine = {**start("web", "start"), "argv": ["npm", "run", "serve"], "by": "assistant", "declared_in": "project.daodan"}
    found = app.chosen({"starts": [start("web", "dev"), start("web", "start"), mine, start("api", "dev")]})
    assert {root: entry["argv"] for root, entry in found.items()} == {
        "web": ["npm", "run", "serve"], "api": ["npm", "run", "dev"]}


def test_the_assistant_s_proposal_is_never_the_chosen_start_until_the_user_confirms_it():
    proposed = {**start("web", "start"), "argv": ["npm", "run", "serve"], "by": "assistant", "grade": "proposto",
                "declared_in": "project.daodan"}
    assert app.chosen({"starts": [start("web", "dev"), proposed]})["web"]["argv"] == ["npm", "run", "dev"]
    assert app.chosen({"starts": [proposed]}) == {}
    confirmed = {**proposed, "by": "user", "grade": "confermato", "proposed_by": "assistant"}
    assert app.chosen({"starts": [start("web", "dev"), confirmed]})["web"]["argv"] == ["npm", "run", "serve"]


def test_a_project_declaring_no_start_is_a_gap_and_nothing_runs():
    planned = app.plan({"gaps": [{"kind": "no_start_command", "path": "t/package.json", "detail": "only tests",
                                  "source": "x"}]})
    assert planned["apps"] == []
    assert [gap["kind"] for gap in planned["gaps"]] == ["no_start_command", "no_start_command"]


def surfaced(deferred: bool) -> tuple[str, str]:
    """A technology whose registry entry decides a surface the exploration runs (`deferred` False) or does not run yet,
    and that surface, its only one: read from the registry, never named here. Not one a start must state (`STATED`)."""
    from daodan.core import service_registry
    return next((entry["id"], entry["surface"]) for entry in service_registry.load()["entries"]
                if isinstance(entry.get("surface"), str) and entry["surface"] not in app.STATED
                and (entry["surface"] not in app.ACTIVE) is deferred)


def test_a_desktop_toolkit_of_a_module_is_no_start_s_surface_until_a_start_states_it():
    """A toolkit among a module's technologies (an import is enough) says its files use it: a start that states no
    surface stays on `web`, with the gap that no start states `desktop`; one that states it runs there, with none.
    The module still shows the surface to who asks what it shows."""
    from daodan.core import service_registry
    toolkit = next(ident for ident, held in service_registry.surfaces().items() if held == ["desktop"])
    units = [module("app", toolkit)]
    assert app.surfaces(units) == {"app": []} and app.surfaces(units, shown=True) == {"app": ["desktop"]}
    planned = app.plan({"starts": [start("app", "dev")]}, units=units)
    assert [(one["root"], one["surface"]) for one in planned["apps"]] == [("app", "web")]
    [gap] = planned["gaps"]
    assert (gap["kind"], gap["root"], gap["technology"], gap["remedy"]) == (
        "ui_execution_deferred:desktop", "app", toolkit, app.STATED_REMEDY)
    assert "no start of the folder states the desktop surface" in gap["detail"]
    stated = app.plan({"starts": [{**start("app", "dev"), "surface": "desktop"}]}, units=units)
    assert [(one["root"], one["surface"]) for one in stated["apps"]] == [("app", "desktop")] and stated["gaps"] == []
    detected = {"state": "ran", "targets": [{"root": "app", "surface": "desktop"}]}
    assert app.surfaces(units, ui_record=detected) == {"app": ["desktop"]}  # the UI detector states it for the folder


def test_a_program_for_windows_alone_is_named_once_with_the_reason_it_does_not_start():
    """**Example.** `src/Admin` is a WPF program and `src/Till` opens on Linux too. Daodan starts Till, and one gap names
    `Admin.csproj` and says that it is for Windows alone; its technology, WPF, adds no second one."""
    from daodan.core import service_registry
    toolkit = next(ident for ident, held in service_registry.surfaces().items() if held == ["windows"])
    admin = {**start("src/Admin", "run", runner="dotnet"), "declared_in": "src/Admin/Admin.csproj", "surface": "windows"}
    till = {**start("src/Till", "run", runner="dotnet"), "surface": "desktop"}
    planned = app.plan({"starts": [admin, till]}, units=[module("src/Admin", toolkit)])
    assert [one["root"] for one in planned["apps"]] == ["src/Till"]
    [gap] = planned["gaps"]
    assert (gap["kind"], gap["root"], gap["path"]) == ("ui_execution_deferred:windows", "src/Admin", "src/Admin/Admin.csproj")
    assert "for Windows alone, and Daodan's container is Linux" in gap["detail"]
    # a start of the same folder that runs here goes before it, a container image too
    image = {**start("src/Admin", "image", runner="docker"), "declared_in": "src/Admin/Dockerfile"}
    for starts in ([admin, image], [image, admin]):
        assert app.chosen({"starts": starts}) == {"src/Admin": image}


def test_a_surface_daodan_infers_does_not_put_a_command_after_its_container_image():
    """**Example.** The command `stock` reaches Textual, so Daodan infers a terminal surface, which `ui.json` can take away.
    It stays before the Dockerfile's image, as a command with no surface does."""
    stock = {**start("tool", "run", runner="python"), "surface": "tui", "reaches": {"tech": "textual"}}
    image = {**start("tool", "image", runner="docker"), "declared_in": "tool/Dockerfile"}
    for starts in ([stock, image], [image, stock]):
        assert app.chosen({"starts": starts}) == {"tool": stock}


def test_a_window_that_opened_where_the_exploration_was_asked_is_the_gap_that_nothing_read_it(tmp_path):
    one = {**start("app", "run", runner="python"), "surface": "desktop"}
    (tmp_path / "app-0.json").write_text(json.dumps({
        "state": "ready", "window": {"id": "0x200001", "title": "Shop"}, "seconds": 1, "stopped": "term", "left": []}),
        encoding="utf-8")
    entry, [gap] = app._outcome(one, 0, None, "0", tmp_path, explore=True)
    assert entry["state"] == "ready" and entry["window"]["title"] == "Shop"
    assert gap["kind"] == app.WINDOW_GAP and "The window reader returned no result" in gap["detail"]
    assert app._outcome(one, 0, None, "0", tmp_path) == (entry, [])  # not asked: no gap
    # what the accessibility bus gave of the window (`window-<n>.json`, the window reader): its controls are counted
    # on the app. An empty reading says nothing about which toolkit drew the window.
    save = {"role": "push button", "name": "Save", "actions": ["Press"], "path": [0, 0, 1]}
    redacted = {**save, "name": "a" * 115 + "[redacted]"}
    for reading, counted, said in [
        ({"apps": 1, "nodes": 7, "cut": False, "roles": {"push button": 1}, "controls": [save]},
         {"read": 7, "controls": 1}, "1 with an action. Presses require a Python app under the call recorder."),
        ({"apps": 2, "nodes": 2, "controls": [save]},
         {"read": 2, "controls": 1}, "AT-SPI returned 2 elements, 1 with an action. Presses require"),
        ({"apps": 1, "nodes": 2, "controls": [redacted]},
         {"read": 2, "controls": 1}, "AT-SPI returned 2 elements, 1 with an action. Presses require"),
        # Tk's own reading (`window_tk.py`): a control's path is the application, the widget and a menu's index
        ({"by": "tk", "apps": 1, "nodes": 4, "controls": [{**save, "actions": ["invoke"], "path": ["tk", ".m", 2]}]},
         {"read": 4, "controls": 1}, "Tk returned 4 elements, 1 with an action. Presses require"),
        # a Tk window with nothing in it answered all the same: it is Tk that gave it, not a toolkit that gave none
        ({"by": "tk", "apps": 1, "nodes": 1, "controls": []},
         {"read": 1, "controls": 0}, "Tk returned 1 element, 0 with an action."),
        ({"apps": 0, "nodes": 0, "controls": []}, {"read": 0, "controls": 0},
         "AT-SPI returned 0 elements, 0 with an action. No Tk application answered."),
        ({"apps": 1, "nodes": 1, "controls": []}, {"read": 1, "controls": 0}, "AT-SPI returned 1 element, 0 with an action."),
        ({"apps": 0, "nodes": 0, "controls": [], "tk_failed": "Killed"}, {"read": 0, "controls": 0},
         "AT-SPI returned 0 elements, 0 with an action. The Tk reader failed (Killed)."),
        ({"failed": "no display"}, {}, "returned no result (no display)"),
        ({"apps": 1, "nodes": 2, "controls": [{"role": "push button"}]}, {}, "returned no result"),  # not the reader's
    ]:
        (tmp_path / "window-0.json").write_text(json.dumps(reading), encoding="utf-8")
        read, [gap] = app._outcome(one, 0, None, "0", tmp_path, explore=True)
        assert read == {**entry, **counted} and gap["kind"] == app.WINDOW_GAP and said in gap["detail"], gap
        assert "toolkit" not in gap["detail"] and "Kivy" not in gap["detail"]


PY_WINDOW = {"root": ".", "mode": "run", "runner": "python", "argv": ["python", "main.py"], "declared_in": "main.py#L2",
             "port": None, "needs_build": False, "surface": "desktop"}
SITE = {"file": "main.py", "line": 1, "column": 0, "name": "build", "role": "call",
        "callees": [{"kind": "project", "file": "main.py", "line": 0, "column": 0, "name": "build", "type": "function"}]}


def test_a_python_window_starts_under_the_recorder_and_gives_the_calls_made_until_it_showed(tmp_path):
    """Without the exploration too, a Python start on the desktop surface runs with the call recorder, and `app.cjs`
    marks its calls once the window shows (`startup-<n>.json`): the run's `sites`, the count on the app. A site that is
    not the recorder's is left out; an Electron window has no Python recorder."""
    planned = app.plan({"starts": [PY_WINDOW]})
    [one] = planned["apps"]
    assert not planned["explore"] and app._window_recorded(one) and not app._window_recorded({**ELECTRON, "family": "node"})
    _prepare, execute = app.scripts(planned, [])
    assert f"{app.IN}/{app.python_tests.RECORDER.name} site {app.PY_SITE}" in execute
    [line] = [line for line in execute.splitlines() if "app.cjs" in line]
    assert "DYN_INTERVAL_DIR" in line and "DAODAN_READY_WINDOW=1" in line and "explore.cjs" not in execute
    played = Played({"app-0.json": result(address=None, port=None, window={"id": "0x1", "title": "Shop"}),
                     "startup-0.json": json.dumps({"sites": [SITE, {"file": "main.py", "line": "1"}]})},
                    {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    seen = observe(tmp_path, played, planned["apps"])
    assert seen["sites"] == {".": [SITE]} and seen["apps"][0]["startup"] == 1 and seen["gaps"] == []
    assert f"{app.IN}/{app.python_tests.RECORDER.name}" in played.inputs
    # where the exploration is asked the driver also presses what the window reader read, with the time for it, and
    # writes a page's exploration: its totals are on the app, its gaps the run's, and no gap says nothing was pressed
    asked = {**planned, "explore": True}
    [line] = [line for line in app.scripts(asked, [])[1].splitlines() if "app.cjs" in line]
    assert f"DAODAN_PRESS_WINDOW=1 DAODAN_READY_WINDOW=1 timeout -k 30 {2 * app.READY + app.WINDOW_PRESS + 60} " in line
    assert "explore-0.json" in app._ordinary_outputs(asked) and "explore-0.json" not in app._ordinary_outputs(planned)
    save = {"role": "push button", "name": "Save", "actions": ["click"], "path": [0, 0, 1]}
    pressed = {"role": "push button", "name": "Save", "occurrence": 0, "state": "pressed", "action": "click",
               "server_sites": [SITE]}
    totals = {"pages": 1, "controls": 1, "pressed": 1, "skipped": 0, "failed": 0, "recorded": 1}
    closed = {"kind": app.WINDOW_GAP, "controls": 2, "detail": "the press of \"Quit\" (push button) ended the app"}
    files = {"app-0.json": result(address=None, port=None, window={"id": "0x1", "title": "Shop"}),
             "startup-0.json": json.dumps({"sites": [SITE], "answered": True}),
             "window-0.json": json.dumps({"apps": 1, "nodes": 7, "controls": [save]})}
    for explored, fields, gaps in [
        ({"pages": [{"url": "window:/", "title": "Shop", "controls": [pressed]}], "totals": totals, "gaps": [closed]},
         {"explored": totals}, [{"path": "main.py#L2", "root": ".", **closed}]),
        ({"pages": [{"url": "window:/", "controls": []}], "totals": {**totals, "controls": 0, "pressed": 0}, "gaps": []},
         {"explored": {**totals, "controls": 0, "pressed": 0}}, "No control qualified for a press."),
        (None, {}, "The driver returned no result for the presses."),
    ]:
        played = Played({**files, **({"explore-0.json": json.dumps(explored)} if explored else {})},
                        {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
        seen = observe(tmp_path, played, planned["apps"], explore=True)
        assert {key: seen["apps"][0].get(key) for key in ("read", "controls", *fields)} == {"read": 7, "controls": 1, **fields}
        if isinstance(gaps, str):
            [gap] = seen["gaps"]
            assert gap["kind"] == app.WINDOW_GAP and gaps in gap["detail"], gap
        else:
            assert seen["gaps"] == gaps


@pytest.mark.parametrize("said, why", [({"sites": [], "answered": False, "waited": 90}, "did not answer in 90 s"),
                                       ({"sites": [], "answered": True, "waited": 1}, "no Python code"),
                                       ('{"sites": [], "x": ' + "[" * 100_000 + "]" * 100_000 + "}", "no readable startup record"),
                                       ('{"sites": [', "no readable startup record")])
def test_a_python_window_whose_recorder_gave_no_call_is_said_with_why(tmp_path, said, why):
    """A recorder that answered with no call gives its folder empty `sites`, which replace the calls of an earlier
    start; one that did not answer, or a file no recorder wrote (nested past what the parser descends), gives none,
    and those calls stay."""
    text = said if isinstance(said, str) else json.dumps(said)
    played = Played({"app-0.json": result(address=None, port=None, window={"id": "0x1", "title": "Shop"}),
                     "startup-0.json": text}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    planned = app.plan({"starts": [PY_WINDOW]})
    _prepare, execute = app.scripts(planned, [])
    [line] = [line for line in execute.splitlines() if "app.cjs" in line]
    assert f"timeout -k 30 {2 * app.READY + 60} " in line  # the calls may take as long as the window
    seen = observe(tmp_path, played, planned["apps"], explore=True)
    answered = isinstance(said, dict) and said["answered"]
    assert seen.get("sites", "none") == ({".": []} if answered else "none") and seen["apps"][0]["startup"] == 0
    assert [gap["kind"] for gap in seen["gaps"]] == [app.WINDOW_GAP, app.UNRECORDED] and why in seen["gaps"][1]["detail"]


@pytest.mark.parametrize("sites", [[SITE], []])
def test_a_window_whose_recorded_processes_did_not_all_answer_says_so_and_replaces_no_earlier_call(tmp_path, sites):
    said = {"sites": sites, "answered": True, "waited": 2, "unanswered": 1}
    played = Played({"app-0.json": result(address=None, port=None, window={"id": "0x1", "title": "Shop"}),
                     "startup-0.json": json.dumps(said)}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    seen = observe(tmp_path, played, app.plan({"starts": [PY_WINDOW]})["apps"])
    assert "sites" not in seen and [gap["kind"] for gap in seen["gaps"]] == [app.UNRECORDED]
    assert "1 of its recorded processes did not answer in 2 s" in seen["gaps"][0]["detail"]


def test_each_window_s_start_calls_replace_only_those_the_same_start_gave(tmp_path):
    """`startup` keeps the calls by folder for a snapshot: a folder whose recorder answered replaces its own, even with
    none; a folder not run now, or whose recorder did not answer, keeps its; another snapshot keeps nothing."""
    other = {**SITE, "file": "b/main.py"}
    assert app.startup(tmp_path, "d", {".": [SITE]}) == [SITE]
    assert app.startup(tmp_path, "d", {"b": [other]}) == app.python_tests.merged([SITE, other])
    assert app.startup(tmp_path, "d", {".": []}) == [other]
    assert app.startup(tmp_path, "e", {".": [SITE]}) == [SITE]
    # Corrupt JSON or malformed cached folder entries recover cleanly instead of raising TypeError.
    (tmp_path / "startup.json").write_text("{bad", encoding="utf-8")
    assert app.startup(tmp_path, "e", {".": [SITE]}) == [SITE]
    (tmp_path / "startup.json").write_text(
        json.dumps({"digest": "e", "starts": {"bad": "not-a-list", "x": [{"bad": 1}]}}), encoding="utf-8")
    assert app.startup(tmp_path, "e", {".": [SITE]}) == [SITE]


class FakeGLibError(Exception):
    """`GLib.Error`, as libatspi raises it for a node or an app that left the bus."""


class FakeStates:
    def __init__(self, held):
        self._held = set(held)

    def contains(self, kind):
        return kind in self._held


class FakeNode:
    """An accessible as `window_reader` asks it: `actions` holds a name, or an error raised when it is asked."""

    def __init__(self, role: str, name: str, actions=(), children=(), fail_desc=False, states=("ENABLED", "SHOWING"),
                 done=True):
        self._role, self._name, self._actions, self._children, self._fail_desc = role, name, actions, children, fail_desc
        self._states, self._done, self.asked = states, done, 0

    def get_child_count(self):
        return len(self._children)

    def get_child_at_index(self, index):
        return self._children[index]

    def get_action_iface(self):
        return bool(self._actions)

    def get_n_actions(self):
        return len(self._actions)

    def get_action_name(self, index):
        if isinstance(self._actions[index], Exception):
            raise self._actions[index]
        return self._actions[index]

    def get_role_name(self):
        if self._fail_desc:
            raise FakeGLibError("gone")
        return self._role

    def get_name(self):
        return self._name

    def get_state_set(self):
        return None if self._states is None else FakeStates(self._states)

    def do_action(self, _index):
        self.asked += 1
        if isinstance(self._done, Exception):
            raise self._done
        return self._done


class FakeDesktop:
    def __init__(self, apps, fail_second=False):
        self._apps, self._fail_second, self.cleared = apps, fail_second, 0

    def clear_cache(self):
        self.cleared += 1

    def get_child_count(self):
        return len(self._apps)

    def get_child_at_index(self, index):
        if self._fail_second and index > 0:
            raise AssertionError("outer loop continued querying apps after NODES cut")
        return self._apps[index]


def fake_bus(monkeypatch, **atspi):
    """`gi.repository` with `GLib.Error` and libatspi's state names, for a reader run without a bus."""
    import types
    fake_gi = types.ModuleType("gi")
    fake_repo = types.ModuleType("gi.repository")
    fake_repo.GLib = types.SimpleNamespace(Error=FakeGLibError)
    kinds = types.SimpleNamespace(ENABLED="ENABLED", SENSITIVE="SENSITIVE", SHOWING="SHOWING", DEFUNCT="DEFUNCT")
    fake_repo.Atspi = types.SimpleNamespace(StateType=kinds, **atspi)
    fake_gi.repository = fake_repo
    fake_gi.require_version = lambda *_args: None
    monkeypatch.setitem(sys.modules, "gi", fake_gi)
    monkeypatch.setitem(sys.modules, "gi.repository", fake_repo)
    return fake_repo


def test_window_reader_caps_truncates_and_retries_glib_errors(tmp_path, monkeypatch, capsys):
    """`window_reader` caps role/name/actions at LETTERS, halts both loops at NODES, respects DEPTH,
    validates against `app.WINDOW_READING`, and retries transient `GLib.Error` until deadline."""
    import types
    from daodan.core.dynamic import window_reader

    fake_repo = fake_bus(monkeypatch)

    long_node = FakeNode("r" * 200, "n" * 200, actions=["a" * 200, ""])
    assert window_reader.described(long_node) == ("r" * window_reader.LETTERS, "n" * window_reader.LETTERS, ["a" * window_reader.LETTERS])
    assert window_reader.described(FakeNode("btn", "x", fail_desc=True)) is None

    deep_leaf = FakeNode("label", "too-deep")
    child_ok = FakeNode("push button", "Save", actions=["Press"], children=[deep_leaf])
    app0 = FakeNode("application", "app", children=[child_ok, FakeNode("push button", "Extra", actions=["Press"]), FakeNode("label", "cut")])
    desktop = FakeDesktop([app0, FakeNode("application", "second")], fail_second=True)
    monkeypatch.setattr(window_reader, "NODES", 3)
    monkeypatch.setattr(window_reader, "DEPTH", 2)
    reading = window_reader.read(desktop)
    assert reading["cut"] is True and reading["nodes"] == 3 and desktop.cleared == 1
    assert [c["name"] for c in reading["controls"]] == ["Save", "Extra"]
    # «Save» is at DEPTH and has a child: its branch is unread, and with the cut the reading is not complete
    assert (reading["unread"], reading["complete"]) == (1, False)
    assert reading["controls"][0]["states"] == {"enabled": "yes", "showing": "yes"}
    out_file = tmp_path / "window-0.json"
    out_file.write_text(json.dumps(reading), encoding="utf-8")
    assert runner_module.checked_json(out_file, app.WINDOW_READING) == reading

    monkeypatch.setattr(window_reader, "NODES", 3000)
    monkeypatch.setattr(window_reader.time, "sleep", lambda _s: None)
    ready_desktop = FakeDesktop([FakeNode("application", "app", children=[FakeNode("push button", "Save", actions=["Press"])])])
    attempts = [0]

    def get_desktop(_idx):
        attempts[0] += 1
        if attempts[0] == 1:
            raise FakeGLibError("bus starting")
        return ready_desktop

    fake_repo.Atspi.get_desktop = get_desktop
    assert window_reader.main(5.0) == 0
    said = json.loads(capsys.readouterr().out)
    assert attempts[0] == 2 and said["nodes"] == 2 and said["controls"][0]["name"] == "Save"
    assert (said["unread"], said["complete"]) == (0, True)

    fake_repo.Atspi.get_desktop = lambda _idx: (_ for _ in ()).throw(FakeGLibError("bus gone"))
    assert window_reader.main(0.0) == 0
    assert json.loads(capsys.readouterr().out) == {"failed": "bus gone"}
    # a press with no bus to ask sent nothing
    assert window_reader.pressing("{}") == 0
    assert json.loads(capsys.readouterr().out) == {"pressed": False, "reason": "bus gone", "delivery": "not_delivered"}


def test_window_reader_tells_states_and_what_it_left_unread(tmp_path, monkeypatch):
    """`window_reader.read`: each control says whether it is enabled and shown, in three values; a node that left the
    bus and a control past `CONTROLS` make the reading not complete, and the rest of it is still read."""
    from daodan.core.dynamic import window_reader

    fake_bus(monkeypatch)
    press = ["click"]
    gtk4 = FakeNode("push button", "Gtk4", press, states=("SENSITIVE", "SHOWING"))  # GTK 4 never sets ENABLED
    off = FakeNode("push button", "Off", press, states=("SHOWING",))
    hidden = FakeNode("push button", "Hidden", press, states=("ENABLED",))
    assert [window_reader.states(one) for one in (gtk4, off, hidden)] == [
        {"enabled": "yes", "showing": "yes"}, {"enabled": "no", "showing": "yes"}, {"enabled": "yes", "showing": "no"}]
    unknown = {"enabled": "unknown", "showing": "unknown"}
    assert window_reader.states(FakeNode("push button", "Left", press, states=("DEFUNCT", "SHOWING"))) == unknown
    assert window_reader.states(FakeNode("push button", "None", press, states=None)) == unknown
    # GTK 4 counts the actions of a disabled widget's label and names none: the node is read, with no action
    label = FakeNode("label", "Off", [FakeGLibError("No action with index 0"), "menu.popup"])
    assert window_reader.described(label) == ("label", "Off", ["menu.popup"])

    gone = FakeNode("push button", "Gone", press, fail_desc=True)
    window = FakeNode("frame", "Shop", children=[gtk4, gone, off, label])
    reading = window_reader.read(FakeDesktop([FakeNode("application", "shop", children=[window])]))
    assert [(one["name"], one["states"]["enabled"]) for one in reading["controls"]] == [
        ("Gtk4", "yes"), ("Off", "no"), ("Off", "yes")]  # a disabled control is still a control: told, not left out
    assert (reading["nodes"], reading["cut"], reading["unread"], reading["complete"]) == (5, False, 1, False)
    out_file = tmp_path / "window-0.json"
    out_file.write_text(json.dumps(reading), encoding="utf-8")
    assert runner_module.checked_json(out_file, app.WINDOW_READING) == reading

    whole = FakeDesktop([FakeNode("application", "shop", children=[FakeNode("frame", "Shop", children=[gtk4, off])])])
    assert (window_reader.read(whole)["unread"], window_reader.read(whole)["complete"]) == (0, True)
    monkeypatch.setattr(window_reader, "CONTROLS", 1)
    dropped = window_reader.read(whole)
    assert (len(dropped["controls"]), dropped["cut"], dropped["unread"], dropped["complete"]) == (1, False, 0, False)


def test_window_reader_s_press_says_whether_it_was_delivered_and_how_its_wait_ended(monkeypatch):
    """`window_reader.press` and `settled`: only a press that asked nothing of the app, or that the app refused, is
    `not_delivered`; a bus error while the action was asked is `uncertain`. The wait ends when the app is silent for
    `QUIET` and then answers at once, goes on after an app that was busy or spoke, and stops at `LIMIT`."""
    from daodan.core.dynamic import window_reader

    fake_bus(monkeypatch)

    def tree(**button):
        save = FakeNode("push button", "Save", ["click"], **button)
        return save, FakeDesktop([FakeNode("application", "shop", children=[FakeNode("frame", "Shop", children=[save])])])

    control = {"path": [0, 0, 0], "role": "push button", "name": "Save"}
    save, desktop = tree()
    waits = []
    assert window_reader.press(desktop, control, lambda node: waits.append(node) or {"events": 2, "ended": "quiet"}) == {
        "pressed": True, "action": "click", "delivery": "delivered", "events": 2, "ended": "quiet"}
    assert waits == [save] and save.asked == 1
    assert window_reader.press(desktop, control) == {"pressed": True, "action": "click", "delivery": "delivered"}
    gone = {"pressed": False, "reason": "not_found_again", "delivery": "not_delivered"}
    for other in ({**control, "name": "Saved"}, {**control, "path": [0, 0, 5]}):
        assert window_reader.press(desktop, other, waits.append) == gone
    assert len(waits) == 1 and save.asked == 2  # nothing was asked of the app, and nothing waited for
    refused, desktop = tree(done=False)
    assert window_reader.press(desktop, control, waits.append) == {
        "pressed": False, "reason": "refused", "delivery": "not_delivered"}
    lost, desktop = tree(done=FakeGLibError("Did not receive a reply"))
    assert window_reader.press(desktop, control, waits.append) == {
        "pressed": False, "reason": "Did not receive a reply", "delivery": "uncertain"}
    assert len(waits) == 1 and (refused.asked, lost.asked) == (1, 1)

    monkeypatch.setattr(window_reader, "QUIET", 0.5)
    monkeypatch.setattr(window_reader, "LIMIT", 2.0)

    def wait(events=(), answers=()):
        """The wait on a clock of the test's: `events` come at their times, each answer takes `(seconds, came)`."""
        now, heard, pumps, coming, replies = [0.0], [], [], sorted(events), list(answers)

        def pump(seconds):
            pumps.append(seconds)
            now[0] += seconds
            while coming and coming[0] <= now[0]:
                heard.append(coming.pop(0))

        def free():
            took, came = replies.pop(0) if replies else (0.0, True)
            now[0] += took
            return came

        return window_reader.settled(heard, pump, free, lambda: now[0]), pumps

    # no event and a free app: the pause it replaces, and no longer
    assert wait() == ({"events": 0, "waited": 0.5, "ended": "silent"}, [0.5, 0])
    # an event restarts the quiet time
    assert wait([0.25])[0] == {"events": 1, "waited": 0.75, "ended": "quiet"}
    # an app that took its time to answer was busy (a slow handler): the wait goes on after it, and hears what it did
    assert wait([1.0], [(0.75, True)])[0] == {"events": 1, "waited": 1.75, "ended": "quiet"}
    assert wait(answers=[(0.75, True)])[0] == {"events": 0, "waited": 1.75, "ended": "silent"}
    # an app that never falls quiet, or is still busy when the question gives up, ends at the limit
    assert wait([0.25 * step for step in range(1, 12)])[0] == {"events": 8, "waited": 2.0, "ended": "limit"}
    assert wait(answers=[(2.0, False)])[0] == {"events": 0, "waited": 2.5, "ended": "limit"}
    # no answer at once: the press ended the app, and the wait ends with what it heard
    assert wait(answers=[(0.0, False)])[0] == {"events": 0, "waited": 0.5, "ended": "silent"}
    assert wait([0.25], [(0.0, False)])[0] == {"events": 1, "waited": 0.75, "ended": "quiet"}


class TkApp:
    """A Tk application as `window_tk.Asker` asks it: each widget's class, children and what Tk says of it."""

    error = KeyError  # an unknown widget or option, as `TclError`

    def __init__(self, widgets: dict):
        self.widgets, self.told, self.grab = widgets, [], ""

    def apps(self):
        return ["shop"]

    def words(self, value):
        return list(value)

    def tell(self, app, *words):
        self.told.append(words)

    def ask(self, app, *words):
        if words[:2] == ("winfo", "exists"):
            return "1" if words[2] in self.widgets else "0"
        if words[:2] == ("winfo", "children") and self.widgets[words[2]].get("children", ()) is None:
            raise KeyError(words[2])  # its children went while they were asked
        if words[0] == "winfo":
            return {"class": lambda w: w["class"], "children": lambda w: w.get("children", ()),
                    "viewable": lambda w: w.get("viewable", "1")}[words[1]](self.widgets[words[2]])
        if words[0] == "grab":
            return self.grab
        widget, command, *rest = words
        one = self.widgets[widget]
        if command == "cget":
            return one.get(rest[0], "normal") if rest[0] == "-state" else one[rest[0]]
        if command == "instate":
            return "1" if one.get("state") == rest[0] else "0"
        if command == "index":
            return one.get("end", len(one["entries"]) - 1)
        if command == "entrycget" and rest[1] == "-state":
            return (*one["entries"][rest[0]], "normal")[2]
        return one["entries"][rest[0]][0 if command == "type" else 1]


def test_the_tk_reader_takes_what_tk_says_a_control_is_and_presses_it_only_where_it_still_is(monkeypatch):
    """`window_tk`: a widget with `invoke` and a menu's entries are controls, when the window shows them and Tk does
    not say them disabled; a clone menu is not entered; the reading is the window reader's object, and a press is
    told to the app only for the control that was read, where no other window holds the grab."""
    import jsonschema
    from daodan.core.dynamic import window_tk
    shop = TkApp({
        ".": {"class": "Tk", "children": (".save", ".hidden", ".label", ".menu", ".#menu", ".empty",
                                          ".off", ".toff", ".gone", ".go", ".pick", ".long", "." + "p" * 1001)},
        # `.gone` was destroyed while the window was read, and so were the children of `.pick`
        ".long": {"class": "Button", "-text": "x" * 300},
        "." + "p" * 1001: {"class": "Button", "-text": "Far"},  # a path the reading's schema would refuse
        ".save": {"class": "TButton", "-text": "Save"},
        ".hidden": {"class": "Button", "-text": "Hidden", "viewable": "0"},
        ".off": {"class": "Button", "-text": "Off", "-state": "disabled"},  # Tk ignores the invoke of a disabled one
        ".toff": {"class": "TCheckbutton", "-text": "TOff", "state": "disabled"},
        ".go": {"class": "Button", "-text": "Go"},
        ".pick": {"class": "Radiobutton", "-text": "Pick", "children": None},
        ".label": {"class": "Label", "-text": "Open"},  # no `invoke`: whatever the app bound to it, no control
        # a menu is not viewable until posted: its entries are read all the same
        ".menu": {"class": "Menu", "-type": "normal", "children": (".menu.file",), "viewable": "0",
                  "entries": [("tearoff", ""), ("cascade", "File"), ("checkbutton", "Wrap"),
                              ("command", "Undo", "disabled")]},
        ".menu.file": {"class": "Menu", "-type": "normal", "viewable": "0",
                       "entries": [("command", "Quit"), ("separator", ""), ("radiobutton", "Big")]},
        ".#menu": {"class": "Menu", "-type": "menubar", "children": (".#menu.file",), "entries": [("command", "Twice")]},
        ".#menu.file": {"class": "Menu", "-type": "normal", "entries": [("command", "Twice")]},
        ".empty": {"class": "Menu", "-type": "normal", "end": "none", "entries": []},
    })
    reading = window_tk.read(shop)
    assert jsonschema.Draft202012Validator(app.WINDOW_READING).is_valid(reading)
    assert (reading["by"], reading["apps"], reading["nodes"], reading["cut"]) == ("tk", 1, 14, False)  # not `.#menu.file`
    # `.gone`, the children of `.pick` and the widget at a path past `PATH` were not read: not complete
    assert (reading["unread"], reading["complete"]) == (3, False)
    assert reading["roles"] == {"Button": 5, "Label": 1, "Menu": 4, "Radiobutton": 1, "TButton": 1, "TCheckbutton": 1,
                                "Tk": 1}
    assert [(one["role"], one["name"], one["actions"], one["path"][1:]) for one in reading["controls"]] == [
        ("push button", "Save", ["invoke"], [".save"]),
        ("check menu item", "Wrap", ["invoke"], [".menu", 2]), ("menu item", "Quit", ["invoke"], [".menu.file", 0]),
        ("radio menu item", "Big", ["invoke"], [".menu.file", 2]),
        ("push button", "Go", ["invoke"], [".go"]), ("radio button", "Pick", ["invoke"], [".pick"]),
        ("push button", "x" * window_tk.LETTERS, ["invoke"], [".long"])]  # and not the one at a path past `PATH`
    save, wrap, quit_, *_others = reading["controls"]
    pressed = {"pressed": True, "action": "invoke", "delivery": "delivered"}
    assert window_tk.press(shop, save) == pressed
    assert window_tk.press(shop, wrap) == pressed
    assert shop.told == [(".save", "invoke"), (".menu", "invoke", 2)]
    shop.told.clear()
    # a window that holds the grab (a modal dialog, a posted menu) keeps the press from the others
    shop.grab = ".menu.file"
    held = {"pressed": False, "reason": "grabbed by .menu.file", "delivery": "not_delivered"}
    assert [window_tk.press(shop, one) for one in (save, wrap)] == [held] * 2 and shop.told == []
    assert window_tk.press(shop, quit_) == pressed
    shop.grab = "."
    assert window_tk.press(shop, save)["pressed"] is True
    shop.grab = ""
    shop.told.clear()
    gone = {"pressed": False, "reason": "not_found_again", "delivery": "not_delivered"}
    shop.widgets[".save"]["-text"] = "Saved"  # another control at its place
    assert [window_tk.press(shop, one) for one in (save, {**wrap, "path": ["other", ".menu", 2]},
                                                   {**wrap, "path": ["shop", ".menu", 1]})] == [gone] * 3
    assert shop.told == []
    shop.widgets[".go"]["-state"] = "disabled"  # disabled since it was read
    assert window_tk.press(shop, _others[1]) == gone and shop.told == []
    # a send that failed may have left the press with the app: not sent again
    shop.tell = lambda *_words: (_ for _ in ()).throw(KeyError("send failed"))
    assert window_tk.press(shop, quit_) == {"pressed": False, "reason": "'send failed'", "delivery": "uncertain"}
    monkeypatch.setattr(window_tk, "CONTROLS", 3)
    few = window_tk.read(shop)
    assert (len(few["controls"]), few["cut"], few["complete"]) == (3, False, False)
    monkeypatch.setattr(window_tk, "NODES", 2)
    cut = window_tk.read(shop)
    assert (cut["nodes"], cut["cut"]) == (2, True)


def test_app_plan_passes_source_builds_and_explore_busts_cache_on_window_reader_change(tmp_path, monkeypatch):
    record = {
        "starts": [PY_WINDOW],
        "packages": [{"ecosystem": "pypi", "name": "PyGObject", "declared_in": "pyproject.toml#L4"}],
    }
    planned = app.plan(record)
    assert planned["source_builds"] == [{"name": "pygobject", "declared_in": "pyproject.toml#L4"}]

    reader, tk_reader = tmp_path / "window_reader.py", tmp_path / "window_tk.py"
    reader.write_bytes(runner_module.WINDOW_READER.read_bytes())
    tk_reader.write_bytes(runner_module.WINDOW_TK.read_bytes())
    monkeypatch.setattr(runner_module, "WINDOW_READER", reader)
    monkeypatch.setattr(runner_module, "WINDOW_TK", tk_reader)
    calls = [0]

    def fake_observe(*_args, **_kwargs):
        calls[0] += 1
        return {"state": "ran", "apps": [{"state": "ready"}], "gaps": []}

    with mock.patch.object(app, "observe", fake_observe):
        first = app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "snap", tmp_path / "runs")
        second = app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "snap", tmp_path / "runs")
        assert calls[0] == 1 and not first.get("reused") and second.get("reused") is True
        reader.write_text("# changed window reader\n", encoding="utf-8")
        third = app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "snap", tmp_path / "runs")
        assert calls[0] == 2 and not third.get("reused")
        tk_reader.write_text("# changed Tk reader\n", encoding="utf-8")
        fourth = app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "snap", tmp_path / "runs")
        assert calls[0] == 3 and not fourth.get("reused")


MARK = """const [driver, dir] = process.argv.slice(-2);
const { makeRecorder } = require(driver);
const { spawn } = require('child_process');
const child = spawn('sleep', ['60'], { detached: true });
if (process.env.STALE_RECORD) require('node:fs').writeFileSync(dir + '/ready-' + child.pid, '');
const app = { child, text: '', ended: null };
child.on('exit', (code, signal) => { app.ended = { code, signal }; });
setTimeout(async () => {
  const started = Date.now();
  const marked = await makeRecorder(app, dir).mark(20000);
  await new Promise(resolve => setTimeout(resolve, 100));
  console.log(JSON.stringify({ ok: marked.ok, ms: Date.now() - started, ended: app.ended }));
  child.kill();
}, 300);
"""


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
@pytest.mark.parametrize("stale", ["", "1"], ids=["missing", "stale"])
def test_a_long_mark_gives_up_at_once_where_no_recorder_said_it_was_ready(tmp_path, stale):
    """A ready file can outlive the signal handler, for instance after exec."""
    done = subprocess.run(["node", "-e", MARK, "--", str(app.DRIVER), str(tmp_path)], capture_output=True, text=True,
                          timeout=30, check=True, env={**os.environ, "STALE_RECORD": stale})
    said = json.loads(done.stdout.strip().splitlines()[-1])
    assert not said["ok"] and said["ms"] < 2000 and said["ended"] is None


PRESSES = """const { pressWindow, readWindow } = require(process.argv.at(-1));
const control = (role, name, path) => ({ role, name, actions: ['click'], path });
const reading = { controls: [control('frame', 'Shop', [0, 0]), control('push button', 'Save', [0, 0, 0]),
  control('push button', 'Save', [0, 0, 1]), control('menu item', 'Gone', [0, 0, 2]), control('button', 'Quit', [0, 0, 3]),
  control('check box', 'Remember', [0, 0, 4])] };
const app = { ended: null }, marks = [];
const recorder = { mark: async () => { marks.push(marks.length); return app.ended ? { ok: false, sites: [] }
  : { ok: true, python: '3.13', sites: marks.length === 2 ? [{ file: 'main.py', line: 1 }] : [] }; } };
const readers = [];
const ask = async ([, asked], _limit, reader) => {
  if (reader === 'window_probe.py') return { id: '0x1' };
  readers.push(reader);
  const { name, path } = JSON.parse(asked);
  if (name === 'Gone') return { pressed: false, reason: 'not_found_again' };
  if (name === 'Quit') app.ended = { code: 0, signal: null };
  return { pressed: true, action: 'click', path };
};
// which reader answers: Tk where a Tk application shows controls, else the bus; the one that read presses
const asked = [];
const answers = (tk, bus = []) => async (args, _limit, reader) => { asked.push([reader, args[0]]);
  return reader === 'window_tk.py' ? tk : { apps: 1, nodes: 3, controls: bus }; };
const save = control('push button', 'Save', ['tk', '.save']);
(async () => {
  const found = await pressWindow(reading, recorder, app, 'Shop', ask, undefined, '0x1');
  const byTk = await readWindow(7, answers({ by: 'tk', apps: 1, nodes: 2, controls: [save] }));
  const bare = await readWindow(7, answers({ by: 'tk', apps: 1, nodes: 1, controls: [] }));
  const hybrid = await readWindow(7, answers({ by: 'tk', apps: 1, nodes: 1, controls: [] }, [save]));
  const byBus = await readWindow(7, answers({ by: 'tk', apps: 0, nodes: 0, controls: [] }));
  const noTk = await readWindow(7, answers({ failed: 'No module named tkinter' }));
  app.ended = null;
  await pressWindow({ by: 'tk', controls: [save] }, recorder, app, 'Shop', ask);
  console.log(JSON.stringify({ ...found, readers: [...new Set(readers.slice(0, -1))], last: readers.at(-1),
    read: [byTk.by, bare.by, hybrid.by, byBus.by, noTk.nodes, noTk.tk_failed], asked }));
})();
"""


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
def test_the_driver_presses_the_read_controls_between_two_marks_until_one_ends_the_app():
    """`pressWindow` (`app.cjs`), with a recorder and a reader of the test's: only the roles a press is the use of,
    each between two marks, the same name twice told apart; a control that is gone is `failed`, the press that ends
    the app says so and the controls after it are `skipped`. The result is a page of an exploration."""
    import jsonschema
    done = subprocess.run(["node", "-e", PRESSES, "--", str(app.DRIVER)], capture_output=True, text=True, timeout=30,
                          check=True)
    found = json.loads(done.stdout.strip().splitlines()[-1])
    assert jsonschema.Draft202012Validator(app.EXPLORATION).is_valid(
        {key: found[key] for key in ("pages", "totals", "limits", "gaps")})
    [page] = found["pages"]
    assert (page["url"], page["title"]) == ("window:/", "Shop")
    assert [(one["name"], one["occurrence"], one["state"], one.get("reason")) for one in page["controls"]] == [
        ("Save", 0, "pressed", None), ("Save", 1, "pressed", None), ("Gone", 0, "failed", "not_found_again"),
        ("Quit", 0, "pressed", None), ("Remember", 0, "skipped", "app_closed")]
    first, _second, gone, quit_, last = page["controls"]
    assert first["server_sites"] == [{"file": "main.py", "line": 1}] and first["server_python"] == "3.13"
    # a reader that does not say whether a failed press was sent leaves it uncertain; one not asked has no delivery
    assert (first["delivery"], gone["delivery"], "delivery" in last) == ("delivered", "uncertain", False)
    assert quit_["closed_the_app"] is True and "server_sites" not in quit_
    assert found["totals"] == {"pages": 1, "controls": 5, "pressed": 3, "skipped": 1, "failed": 1, "recorded": 1}
    [gap] = found["gaps"]
    assert gap["kind"] == app.WINDOW_GAP and gap["controls"] == 1 and 'the press of "Quit"' in gap["detail"]
    # a reading of the bus is pressed through the bus, Tk's through Tk. Tk is asked first and its reading is the
    # window's where it has controls; with none (a bare Tk window, a Qt app that keeps a hidden Tk root) the bus is
    # asked and its controls win; where no Tk application answers the bus's reading stands, with why Tk's reader gave
    # none where it failed
    assert (found["readers"], found["last"]) == (["window_reader.py"], "window_tk.py")
    assert found["read"] == ["tk", "tk", None, None, 3, "No module named tkinter"]
    tk, bus = ["window_tk.py", "read"], ["window_reader.py", "7"]
    assert found["asked"] == [tk, tk, bus, tk, bus, tk, bus, tk, bus]


RECORDED = """const fs = require('fs'), path = require('path'), dir = process.argv[1];
process.on('SIGUSR2', () => { if (process.env.ANSWER) fs.writeFileSync(path.join(dir,
  `interval-${fs.readFileSync(path.join(dir, 'seq'), 'utf8')}-${process.pid}.json`), '{"sites": []}'); });
fs.writeFileSync(path.join(dir, `ready-${process.pid}`), '');
setInterval(() => {}, 1000);
"""
GROUP = """const { spawn } = require('child_process'), [script, dir] = process.argv.slice(1);
for (const answer of ['1', '']) spawn(process.execPath, ['-e', script, dir], { env: { ...process.env, ANSWER: answer },
                                                                              stdio: 'inherit' });
setInterval(() => {}, 1000);
"""
SILENT = """const [driver, dir, group, script] = process.argv.slice(-4);
const { makeRecorder } = require(driver), fs = require('fs');
const { spawn } = require('child_process');
const child = spawn(process.execPath, ['-e', group, script, dir], { detached: true, stdio: 'inherit' });
const app = { child, text: '', ended: null };
const ready = () => fs.readdirSync(dir).filter(name => name.startsWith('ready-')).length === 2;
const poll = setInterval(async () => {
  if (!ready()) return;
  clearInterval(poll);
  const marked = await makeRecorder(app, dir).mark(1500);
  process.kill(-child.pid, 'SIGKILL');
  console.log(JSON.stringify({ ok: marked.ok, unanswered: marked.unanswered }));
}, 50);
"""


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
def test_a_mark_counts_a_recorded_process_that_did_not_answer_while_another_did(tmp_path):
    done = subprocess.run(["node", "-e", SILENT, "--", str(app.DRIVER), str(tmp_path), GROUP, RECORDED],
                          capture_output=True, text=True, timeout=30, check=True)
    assert json.loads(done.stdout.strip().splitlines()[-1]) == {"ok": True, "unanswered": 1}


def test_a_desktop_start_of_a_sibling_image_has_no_display_and_is_the_display_specialist_s_reason():
    entry = {**start("app", "image", runner="docker"), "surface": "desktop", "image": {"image": "shop"}}
    assert runner_module.unprepared(entry, [], "image") == "the sibling image has no shared X11 display"
    assert runner_module.unprepared({**entry, "surface": "web"}, [], "image") is None


def module(root: str, *idents: str) -> dict:
    """A physical module of the stack record (`technologies.derive`), in `root`, declaring `idents` in its manifest."""
    return {"id": f"m@{root}", "name": f"m-{root}", "paths": [root], "technologies": list(idents),
            "technology_evidence": {ident: {"path": f"{root}/package.json", "line": 3} for ident in idents}}


def test_the_active_surfaces_are_of_the_registry_and_the_others_wait():
    from daodan.core import registry_build
    assert set(app.ACTIVE) < set(registry_build.SURFACES)
    assert "ios" in registry_build.SURFACES and "ios" not in app.ACTIVE


# A Tk window with each kind of control `window_tk.py` reads (a button, a menu's entry), a label the app bound to
# the pointer (no control), a disabled button, and a button whose handler opens a modal dialog before the last one.
TK_WINDOW = """import tkinter as tk
from tkinter import messagebox
root = tk.Tk()
root.title('Daodan Tk test')


def note():
    return 1


def save():
    note()


def ask():
    note()
    messagebox.showinfo('Daodan', 'saved')


tk.Button(root, text='Save', command=save, name='save all').pack()  # a path with a space is one word of a question
label = tk.Label(root, text='Open')
label.pack()
label.bind('<Button-1>', lambda event: save())
menu = tk.Menu(root)
file = tk.Menu(menu, tearoff=0)
file.add_command(label='About', command=save)
menu.add_cascade(label='File', menu=file)
root.config(menu=menu)
tk.Button(root, text='Off', command=save, state='disabled').pack()
tk.Button(root, text='Ask', command=ask).pack()
tk.Button(root, text='After', command=save).pack()
root.mainloop()
"""


@pytest.mark.skipif(not os.environ.get("DAODAN_STACK_ANALYSER"), reason="requires the pinned release in Modal")
@pytest.mark.parametrize(("script", "title"), [
    (TK_WINDOW, "Daodan Tk test"),
    ("from PyQt5.QtWidgets import QApplication, QWidget\napp = QApplication([])\nwindow = QWidget()\n"
     "window.setWindowTitle('Daodan Qt test')\nwindow.show()\napp.exec()\n", "Daodan Qt test"),
])
def test_python_gui_from_import_to_selected_command_and_visible_window(tmp_path, monkeypatch, script, title):
    from daodan.core import delegated_tasks, premap, script_discovery, snapshot, stack_analyser, stack_recognition
    from daodan.core.delegated_tasks import commands
    from test_boxes import Said, answer, command

    project = write(tmp_path / "project", {"main.py": script})
    manifest = tmp_path / "scan" / "manifest.sqlite"
    monkeypatch.setattr(stack_analyser, "cli", lambda: Path(os.environ["DAODAN_STACK_ANALYSER"]))
    monkeypatch.setattr(stack_analyser, "node", lambda _project: Path(shutil.which("node")))
    snapshot.read_project(project, manifest)
    stack_recognition.ensure(manifest)
    record = premap.write(manifest, sources=(premap.python_build,))
    launch = command(argv=["python", "main.py"], runner="python", surface="desktop", port=None, source="proposal",
                     declared_in=None, has=None, rests_on=["main.py:2"], why="The script creates a GUI at startup.")
    delegate = Said(json.dumps(answer(launch)))
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: text)
    assert commands.ensure(manifest, premap_record=record, engine=delegate, environment={})["state"] == "ran"
    assert any('GUI_IMPORT: {"path":"main.py"' in call["prompt"] for call in delegate.tasks)
    record = script_discovery.proposed(manifest, record)
    [choice] = dynamic.offered(None, record)
    assert choice["grade"] == "proposto" and not dynamic.preselected([choice])
    planned = app.plan(record, picked=[choice], explore=True)
    [one] = planned["apps"]
    assert (one["family"], one["surface"], one["argv"]) == ("python", "desktop", ["python", "main.py"])
    prepare, execute = app.scripts(planned, [])
    assert "python3-tk" in prepare and "playwright" not in prepare
    assert (f"DAODAN_PRESS_WINDOW=1 DAODAN_READY_WINDOW=1 timeout -k 30 {2 * app.READY + app.WINDOW_PRESS + 60}"
            f" {preparation.display.PRIVATE_SCREEN} ") in execute
    # a session bus of its own, and Qt told to put its windows on the accessibility bus
    assert preparation.display.PRIVATE_SCREEN.startswith(
        f"env {preparation.display.ACCESSIBLE} dbus-run-session -- xvfb-run ")
    assert {"dbus-daemon", "at-spi2-core", "python3-gi", "gir1.2-atspi-2.0", "python3-tk"} <= set(prepare.split())
    out, site = tmp_path / "out", tmp_path / "site"
    # the call recorder, as `app.scripts` puts it before the start, in the interpreter of the start: the image's own
    # Python 3.13 with tkinter and PyQt5 (modal_pytest.py), since sys.monitoring needs 3.12+
    python = sys.executable
    subprocess.run([python, str(app.python_tests.RECORDER), "site", str(site)], check=True)
    recorded = sys.version_info >= (3, 12)
    recorder = {"PYTHONPATH": str(site), "DYN_ROOT": str(project), "DYN_INTERVAL_DIR": str(out / "intervals-0")}
    subprocess.run([*shlex.split(preparation.display.PRIVATE_SCREEN), "node", str(app.DRIVER), str(out), "0",
                    str(project), "-", "10", shlex.join([python, *one["argv"][1:]])],
                   env={**os.environ, "DAODAN_READY_WINDOW": "1", "DAODAN_PRESS_WINDOW": "1",
                        "DAODAN_APP_ENV": json.dumps(recorder)},
                   check=True, timeout=90)
    result, gaps = app._outcome(one, 0, None, "0", out, explore=True)
    by_tk, kinds = title == "Daodan Tk test", [gap["kind"] for gap in gaps]
    # Tk opens a dialog with one pending action from the original window.
    # PyQt5's wheel puts no control on the accessibility bus: its window stays unexplored
    if recorded:
        assert kinds == [app.WINDOW_GAP], gaps
        if by_tk:
            assert gaps[0]["controls"] == 1 and "more than one window" in gaps[0]["detail"]
        else:
            assert not result.get("explored", {}).get("pressed")
    else:
        assert app.UNRECORDED in kinds, gaps
    assert result["state"] == "ready" and result["port"] is None, result
    assert result["window"]["title"] == title and result["stopped"] == "term"
    # a reader ran: Tk's own `send` for the Tk window, the session bus for Qt's (the Tk reader, which is on the
    # display too while it asks, is no Tk application of it)
    assert "read" in result, result
    reading = json.loads((out / "window-0.json").read_text(encoding="utf-8"))
    assert reading.get("by") == ("tk" if by_tk else None), reading
    if by_tk:  # the bound label and the disabled button are no controls, the menu bar's clone is not read twice
        assert [(c["role"], c["name"], c["actions"]) for c in reading["controls"]] == [
            ("push button", "Save", ["invoke"]), ("menu item", "About", ["invoke"]),
            ("push button", "Ask", ["invoke"]), ("push button", "After", ["invoke"])], reading
        assert result["controls"] == 4 and result["read"] == reading["nodes"] > 4, result
    if not recorded:  # said, not passed: the part below is what this test is for
        pytest.skip("this Python is before 3.12: the calls of the start are not recorded")
    # Qt waits in C: the recorder's thread answers, not the signal's handler
    first = {"Daodan Tk test": "Tk", "Daodan Qt test": "QApplication"}[title]  # the script's first call
    assert first in {one["name"] for one in app._startup(out, 0)}, result
    if by_tk:
        # each press ran the project's handler, which calls `note`: a button's `invoke`, a menu's, and one that
        # opens a modal dialog and does not return. The batch stops before dispatching the button after it.
        visit = json.loads((out / "explore-0.json").read_text(encoding="utf-8"))
        *pressed, after = visit["pages"][0]["controls"]
        assert any(gap["kind"] == app.WINDOW_GAP and gap["controls"] == 1 and
                   gap["detail"] == "Pressed 3 of 4 eligible controls. Skipped 1 because more than one window is visible."
                   for gap in visit["gaps"])
        assert [(one["name"], one["state"], one["action"]) for one in pressed] == [
            ("Save", "pressed", "invoke"), ("About", "pressed", "invoke"), ("Ask", "pressed", "invoke")], pressed
        assert all("note" in {site["name"] for site in one["server_sites"]} for one in pressed), pressed
        assert (after["state"], after["reason"], after["delivery"]) == ("skipped", "multiple_windows", "not_delivered")
        assert {key: result["explored"][key] for key in ("pressed", "recorded", "failed", "skipped")} == {
            "pressed": 3, "recorded": 3, "failed": 0, "skipped": 1}, result


@pytest.mark.skipif(not os.environ.get("DAODAN_STACK_ANALYSER"), reason="requires the X11 tools in Modal")
@pytest.mark.parametrize(("script", "detail"), [
    ("import sys\nsys.exit(7)\n", "exited with code 7"),
    ("import tkinter as tk\nr = tk.Tk()\nr.withdraw()\nr.mainloop()\n", "no visible window"),
])
def test_native_start_requires_a_visible_window(tmp_path, script, detail):
    project = write(tmp_path / "project", {"main.py": script})
    out = tmp_path / "out"
    subprocess.run([*shlex.split(preparation.display.PRIVATE_SCREEN), "node", str(app.DRIVER), str(out), "0",
                    str(project), "-", "2", "/usr/bin/python3 main.py"],
                   env={**os.environ, "DAODAN_READY_WINDOW": "1"}, check=True, timeout=20)
    result, [gap] = app._outcome(start(".", "run", runner="python"), 0, None, "0", out)
    assert result["state"] == "not_started" and detail in gap["detail"], gap


# Stands in for the X11 probe: the window is there once the program wrote `shown`.
SHOWN = """import json, pathlib, sys, time
until = time.monotonic() + float(sys.argv[1])
while time.monotonic() < until:
    if pathlib.Path("shown").exists():
        sys.exit(print(json.dumps({"id": "0x1", "title": "Till"})))
    time.sleep(0.05)
sys.exit(2)
"""


@pytest.mark.skipif(not shutil.which("node") or not Path("/proc/self/stat").exists(), reason="needs Node and Linux's /proc")
@pytest.mark.parametrize(("command", "state", "said"), [
    ("(sleep 0.5; touch shown; exec sleep 30) & exit 0", "ready", {"stopped": "term", "left": []}),
    ("(sleep 0.5) & exit 0", "exited", {"exit": 0, "stopped": "exited"}),
    ("(exec sleep 30) & exit 0", "not_launched", {"stopped": "term", "left": []}),
    ("(sleep 0.5; touch shown; exec sleep 30) & exit 3", "exited", {"exit": 3, "stopped": "term", "left": []}),
    ("exit 0", "exited", {"exit": 0, "stopped": "exited"}),
])
def test_a_start_with_a_window_ends_with_the_last_of_its_processes(tmp_path, command, state, said):
    """**Example.** The shop's editor starts itself again with `--wait` and ends, to give the terminal back. Its window is
    the second process's: Daodan waits for it, and stops that process at the end."""
    driver = tmp_path / "in" / app.DRIVER.name
    write(driver.parent, {driver.name: app.DRIVER.read_text(encoding="utf-8"), "window_probe.py": SHOWN})
    (tmp_path / "work").mkdir()
    subprocess.run(["node", str(driver), str(tmp_path / "out"), "0", str(tmp_path / "work"), "-", "2", command],
                   env={**os.environ, "DAODAN_READY_WINDOW": "1"}, cwd=tmp_path / "work", check=True, timeout=30)
    record = json.loads((tmp_path / "out" / "app-0.json").read_text(encoding="utf-8"))
    assert (record["state"], {key: record.get(key) for key in said}) == (state, said), record


@pytest.mark.skipif(not shutil.which("node") or not Path("/proc/self/stat").exists(), reason="needs Node and Linux's /proc")
def test_a_program_that_ends_well_after_its_window_has_ended_whatever_it_leaves(tmp_path):
    """**Example.** The shop's till starts a helper for its printer and shows its window. A press of «Quit» ends the till:
    Daodan says so at once, without a wait for the helper."""
    driver = tmp_path / "in" / app.DRIVER.name
    write(driver.parent, {driver.name: app.DRIVER.read_text(encoding="utf-8"), "window_probe.py": SHOWN})
    (tmp_path / "work").mkdir()
    done = subprocess.run(["node", "-e", """const { run } = require(process.argv[1]);
        run(process.argv.slice(2), async (ready, out, name, app) => {
          await new Promise(resolve => app.child.once('exit', () => setTimeout(resolve, 300)));
          console.log(JSON.stringify([ready.state, app.ended])); }).then(() => process.exit(0));""", str(driver),
                           str(tmp_path / "out"), "0", str(tmp_path / "work"), "-", "5",
                           "(exec sleep 30) & touch shown; sleep 1; exit 0"],
                          env={**os.environ, "DAODAN_READY_WINDOW": "1"}, cwd=tmp_path / "work", check=True, timeout=30,
                          capture_output=True, text=True)
    assert json.loads(done.stdout) == ["ready", {"code": 0, "signal": None}]


@pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1", reason="set DAODAN_MODULE_RUNTIME_SMOKE=1 to run a real container")
def test_real_kiri_starts_a_tkinter_script_without_a_manifest(tmp_path):
    project = write(tmp_path / "project", {"main.py": "import tkinter as tk\nr = tk.Tk()\n"
                           "r.title('Kiri Tk test')\nr.mainloop()\n"})
    entry = {**start(".", "run", runner="python"), "argv": ["python", "main.py"],
             "surface": "desktop", "declared_in": "main.py#L2"}
    planned = app.plan({"starts": [entry]}, project=project, explore=True, verify=True)
    seen = app.observe(project, planned, tmp_path / "runs")
    [row] = seen["apps"]
    assert row["state"] == "ready" and row["window"]["title"] == "Kiri Tk test", seen
    assert row["read"] == 1, row  # Tk's reader was carried into the container and ran there: the window, nothing in it
    assert row["port"] is None and row["stopped"] == "term"


def test_tauri_mobile_targets_emit_deferred_gaps_while_desktop_webview_still_runs():
    """Owner decision (28-29 Nov 2026): a Tauri app keeps its active `webview`/`web` exploration in the container and
    emits one `ui_execution_deferred:<surface>` gap per declared mobile target (`android`, `ios`) with its declaring file."""
    targets = [
        {"root": "desk", "surface": "android", "technology": "tauri", "declared_in": "desk/src-tauri/tauri.android.conf.json"},
        {"root": "desk", "surface": "ios", "technology": "tauri", "declared_in": "desk/src-tauri/tauri.ios.conf.json"},
    ]
    record = {"starts": [TAURI], "targets": targets}
    planned = app.plan(record, units=[module("desk", "tauri")])
    assert [(one["root"], one["surface"], one.get("pilot")) for one in planned["apps"]] == [("desk", "webview", "tauri")]
    assert [(gap["kind"], gap["root"], gap["module"], gap["technology"], gap["path"]) for gap in planned["gaps"]] == [
        ("ui_execution_deferred:android", "desk", "m@desk", "tauri", "desk/src-tauri/tauri.android.conf.json"),
        ("ui_execution_deferred:ios", "desk", "m@desk", "tauri", "desk/src-tauri/tauri.ios.conf.json"),
    ]
    assert all(gap["remedy"] for gap in planned["gaps"])
    left_out = app.plan(record, units=[module("desk", "tauri")], picked=[])
    assert left_out["apps"] == [] and left_out["gaps"] == []


def test_a_module_on_a_surface_not_run_yet_and_with_no_start_is_a_gap_with_the_technology_and_its_file():
    ident, surface = surfaced(deferred=True)
    planned = app.plan({"starts": [start("web", "dev")]}, units=[module("mobile", ident)])
    assert [one["root"] for one in planned["apps"]] == ["web"]  # the other app still starts
    (gap,) = planned["gaps"]
    assert {key: gap[key] for key in ("kind", "root", "module", "technology", "path", "line")} == {
        "kind": f"ui_execution_deferred:{surface}", "root": "mobile", "module": "m@mobile", "technology": ident,
        "path": "mobile/package.json", "line": 3}
    assert ident in gap["detail"] and surface in gap["detail"] and gap["remedy"]


def test_a_module_whose_folder_starts_on_an_active_surface_or_whose_surface_runs_is_no_gap():
    deferred, _ = surfaced(deferred=True)
    active, _ = surfaced(deferred=False)
    planned = app.plan({"starts": [{**start("web", "dev"), "surface": "web"}]},  # stated: the module's waits
                       units=[module("web", deferred), module("desk", active), module("lib", "no-such-technology")])
    assert [one["root"] for one in planned["apps"]] == ["web"] and planned["gaps"] == []


def test_a_start_that_states_no_surface_takes_its_module_s_and_where_it_decides_none_is_web():
    """The module of its exact folder (`unit_root`): a start there runs on the active surface its technologies decide
    (the registry's), and on `web` where they decide none or no module holds its folder."""
    active, surface = surfaced(deferred=False)
    planned = app.plan({"starts": [start("desk", "dev"), start("web", "dev"), start("api", "dev")]},
                       units=[module("desk", active), module("web", "no-such-technology")])
    assert [(one["root"], one["surface"]) for one in planned["apps"]] == [
        ("api", "web"), ("desk", surface), ("web", "web")]
    assert planned["gaps"] == []


def test_a_start_that_states_no_surface_in_a_module_of_surfaces_not_run_yet_does_not_start_and_is_its_gap():
    """Only surfaces not run yet in the module of its folder: the start does not run, and the gap is the module's,
    with the technology and its file, once; the other folder starts."""
    ident, surface = surfaced(deferred=True)
    planned = app.plan({"starts": [start("mobile", "dev"), start("web", "dev")]}, units=[module("mobile", ident)])
    assert [one["root"] for one in planned["apps"]] == ["web"]
    assert [(gap["kind"], gap["root"], gap["technology"], gap["path"]) for gap in planned["gaps"]] == [
        (f"ui_execution_deferred:{surface}", "mobile", ident, "mobile/package.json")]


def test_a_start_that_states_no_surface_runs_on_the_active_one_of_its_module_and_the_other_stays_a_gap():
    deferred, surface = surfaced(deferred=True)
    active, on = surfaced(deferred=False)
    planned = app.plan({"starts": [start("app", "dev")]}, units=[module("app", deferred, active)])
    assert [(one["root"], one["surface"]) for one in planned["apps"]] == [("app", on)]
    assert [(gap["kind"], gap["root"], gap["technology"]) for gap in planned["gaps"]] == [
        (f"ui_execution_deferred:{surface}", "app", deferred)]
    left_out = app.plan({"starts": [start("app", "dev")]}, units=[module("app", deferred, active)], picked=[])
    assert left_out["apps"] == [] and left_out["gaps"] == []  # a folder left out that could start: no gap of it


def test_a_capacitor_module_explores_its_page_and_keeps_android_a_gap_and_a_react_native_one_explores_none():
    """The registry's surfaces (`registry-additions.json`): Capacitor targets `web` and `android` (a page wrapped),
    React Native only `android`, React none. The `dev` script of the first serves the page; of the second, no page."""
    planned = app.plan({"starts": [start("hybrid", "dev"), start("mobile", "dev")]},
                       units=[module("hybrid", "capacitorjs", "react"), module("mobile", "react-native", "react")])
    assert [(one["root"], one["surface"]) for one in planned["apps"]] == [("hybrid", "web")]
    assert [(gap["kind"], gap["root"], gap["technology"]) for gap in planned["gaps"]] == [
        ("ui_execution_deferred:android", "hybrid", "capacitorjs"),
        ("ui_execution_deferred:android", "mobile", "react-native")]


def test_a_technology_with_several_surfaces_gives_its_module_each_of_them():
    with mock.patch.object(app, "_surfaces", return_value={"kit": ["android", "web"], "shell": ["webview"]}):
        assert app.surfaces([module("a", "kit"), module("b", "kit", "shell"), module("c", "other")]) == {
            "a": ["web", "android"], "b": ["web", "webview", "android"], "c": []}


def test_a_start_on_a_surface_not_run_yet_does_not_start_whatever_its_runner():
    _, surface = surfaced(deferred=True)
    stated = {**start("mobile", "start", runner="flutter"), "surface": surface, "declared_in": "project.daodan"}
    planned = app.plan({"starts": [stated]})
    assert planned["apps"] == []
    assert [(gap["kind"], gap["root"], gap["path"]) for gap in planned["gaps"]] == [
        (f"ui_execution_deferred:{surface}", "mobile", "project.daodan")]


def test_with_no_start_picked_nothing_starts_and_a_folder_left_out_is_no_gap():
    """The step plans the starts picked (`dynamic.picked`): none picked starts nothing, and a folder left out gives no
    gap for it, not its start's surface nor its module's; the project's own gaps stay."""
    ident, surface = surfaced(deferred=True)
    mobile = {**start("mobile", "start", runner="flutter"), "surface": surface, "declared_in": "project.daodan"}
    record = {"starts": [{**start("web", "dev"), "surface": "web"}, start("api", "start"), mobile],
              "gaps": [{"kind": "no_start_command", "path": "t/package.json", "detail": "only tests"}]}
    planned = app.plan(record, picked=[], units=[module("web", ident)])
    assert planned["apps"] == [] and planned["beside"]["services"] == []
    assert [(gap["kind"], gap.get("path")) for gap in planned["gaps"]] == [("no_start_command", "t/package.json")]


def test_one_picked_folder_starts_alone_with_the_start_picked_there():
    """The starts are alternatives as the tests' are (`dynamic.offered`, kind `starts`); the preselection plans what
    `chosen` does, and a choice as the App keeps it (`commands`, no runner) starts its folder alone, `dev` too."""
    from daodan.core import commands
    record = {"starts": [start("web", "dev"), start("web", "start", port=3000), start("api", "dev")]}
    offered = dynamic.offered(None, record)
    assert [(one["kind"], one["root"], one["source"], one["mode"], one["surface"], one["port"]) for one in offered] == [
        ("starts", "web", "project", "dev", None, None), ("starts", "web", "project", "start", None, 3000),
        ("starts", "api", "project", "dev", None, None)]  # stated by none: its module's decides (`app.surface`)
    assert offered[0]["argv"] == ["npm", "run", "dev"] and offered[0]["declared_in"] == "web/package.json#scripts.dev"
    assert app.plan(record, picked=dynamic.picked(offered, None))["apps"] == app.plan(record)["apps"]
    choice = commands._choice("/project", offered[0])
    planned = app.plan(record, picked=dynamic.picked(offered, [choice]))
    assert [(one["root"], one["mode"]) for one in planned["apps"]] == [("web", "dev")]


def test_the_starts_of_gradle_maven_and_angular_are_alternatives_with_their_file_and_angular_s_runs_on_node_s_npx():
    """The `starts` entries as `premap/gradle.py`, `premap/maven.py` and `premap/angular_workspace.py` write them: each is
    the alternative of its folder, from the project's file that declares it, and each folder arrives with it preselected.
    The Angular CLI runs through Node's own `npx` (`app.NODE_PROGRAMS`), so a choice of it plans its folder alone."""
    from daodan.core import commands
    fixed = {"mode": "start", "port": None, "needs_build": False}
    record = {"starts": [
        {**fixed, "root": "api", "runner": "gradle", "argv": ["gradle", ":api:bootRun"],
         "declared_in": "api/build.gradle.kts#plugins.org.springframework.boot"},
        {**fixed, "root": "billing", "runner": "mvn", "argv": ["mvn", "-f", "..", "-pl", "com.acme:billing", "spring-boot:run"],
         "declared_in": "billing/pom.xml#build.plugins.spring-boot-maven-plugin"},
        {**fixed, "root": "projects/shop", "mode": "dev", "runner": "npx", "port": 4300,
         "argv": ["npx", "--no", "ng", "serve", "--project", "shop"], "declared_in": "angular.json#projects.shop.targets.serve"}]}
    offered = dynamic.offered(None, record)
    assert [(one["kind"], one["root"], one["source"], one["declared_in"], one["argv"][0], one["mode"], one["port"])
            for one in offered] == [
        ("starts", "api", "project", "api/build.gradle.kts#plugins.org.springframework.boot", "gradle", "start", None),
        ("starts", "billing", "project", "billing/pom.xml#build.plugins.spring-boot-maven-plugin", "mvn", "start", None),
        ("starts", "projects/shop", "project", "angular.json#projects.shop.targets.serve", "npx", "dev", 4300)]
    assert [one["root"] for one in dynamic.preselected(offered)] == ["api", "billing", "projects/shop"]
    planned = app.plan(record, picked=dynamic.picked(offered, [commands._choice("/project", offered[2])]))
    assert [(one["root"], one["argv"], one["port"]) for one in planned["apps"]] == [
        ("projects/shop", ["npx", "--no", "ng", "serve", "--project", "shop"], 4300)]


def test_the_pages_nextjs_declares_under_an_apps_folder_are_its_seeds():
    record, pages = {"starts": [start("web", "dev")]}, [
        {"shape": "AppPageConfig", "page": True, "schema": "/about", "site": "web/app/about/page.tsx", "path": "/about"},
        {"shape": "AppPageConfig", "page": True, "schema": "/{}", "site": "web/app/[id]/page.tsx", "path": "/[id]"},  # a pattern: no page to open
        {"shape": "RouteHandlerConfig", "schema": "/api/x", "site": "web/app/api/x/route.ts", "path": "/api/x"},  # an endpoint, not a page
        {"shape": "AppPageConfig", "page": True, "schema": "/other", "site": "other/app/page.tsx", "path": "/other"}]  # another app's
    planned = app.plan(record, explore=True, pages=pages)
    assert planned["apps"][0]["seeds"] == ["/about"]
    assert "'[\"/about\"]'" in app.scripts(planned, [])[1] or '["/about"]' in app.scripts(planned, [])[1]


# --- the scripts: the command is the declared one --------------------------------------------------------------

def test_the_execution_runs_the_declared_command_and_never_one_of_ours():
    planned = {"apps": [{**start("web", "dev", port=5173), "build": build("web")}, start(".", "start")],
               "gaps": [], "roots": ["web"], "toolchains": []}
    prepare, execute = app.scripts(planned, ["npm ci"])
    assert "npm ci" in prepare and "set -u" in execute
    assert "npm run build" in execute and "npm run dev" in execute and "npm run start" in execute
    assert execute.index("npm run build") < execute.index("npm run dev")
    assert "--host" not in execute and "--port" not in execute  # the declared command is not changed
    assert "5173" in execute  # the declared port is the driver's to wait on
    assert "corepack" not in prepare and "corepack" not in execute  # npm's: nothing of corepack


def test_pnpm_and_yarn_get_corepack_s_shims_and_their_manager_fetched_while_the_preparation_has_the_network():
    """The declared words run as written (`pnpm run dev`, never `corepack pnpm …`): corepack's shims are on the path,
    each folder's manager is fetched in the preparation, and the execution, with no network, does not prompt."""
    planned = {"apps": [{**start("web", "start", runner="pnpm", needs_build=True), "build": build("web", "pnpm")},
                        start("docs", "dev", runner="yarn"), start(".", "dev")], "gaps": [], "roots": [], "toolchains": []}
    prepare, execute = app.scripts(planned, ["corepack pnpm install"])
    assert preparation.COREPACK_INSTALL in prepare
    assert f"corepack enable --install-directory {app.T}/bin pnpm yarn" in prepare
    assert "( cd /work/web && pnpm --version )" in prepare and "( cd /work/docs && yarn --version )" in prepare
    assert prepare.index("corepack pnpm install") < prepare.index("corepack enable")
    assert preparation.COREPACK in execute
    assert "pnpm run build" in execute and "'pnpm run start'" in execute and "'yarn run dev'" in execute
    assert "corepack pnpm" not in execute


# --- the outcome, read back ------------------------------------------------------------------------------------

def observe(tmp_path, played: Played, apps: list[dict] | None = None, **more) -> dict:
    project = write(tmp_path / "proj", {"package.json": json.dumps({"scripts": {"dev": "vite"}})})
    planned = {"apps": apps if apps is not None else [start(".", "dev")], "gaps": [], "roots": [""], "toolchains": [],
               **more}
    with mock.patch.object(container, "run_in_container", played), \
            mock.patch.object(container, "free_memory", return_value=64 * 2**30), \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        seen = app.observe(project, planned, tmp_path / "runs")
        if isinstance(played, Played) and played.given:  # the files carried in, read while nothing is downloaded
            played.inputs = played.given["inputs"]()
        return seen


def result(**more) -> str:
    return json.dumps({"state": "ready", "address": "http://localhost:5173/", "port": 5173, "seconds": 1,
                       "stopped": "term", "left": [], "tail": "", **more})


def test_an_app_that_answered_and_stopped_is_ready_with_its_address(tmp_path):
    played = Played({"app-0.json": result()}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    seen = observe(tmp_path, played)
    assert seen["state"] == "ran" and seen["gaps"] == []
    assert seen["apps"] == [{"root": ".", "mode": "dev", "declared_in": "package.json#scripts.dev", "state": "ready",
                             "address": "http://localhost:5173/", "port": 5173, "seconds": 1, "stopped": "term"}]
    assert played.given["command"][:2] == ["sh", "-c"] and played.given["prepare"][:2] == ["sh", "-c"]
    assert "blind" not in played.given and "block_network" not in played.given  # the default: no network


def test_each_gap_of_a_start_carries_its_folder_which_two_starts_of_one_file_do_not_share(tmp_path):
    typed = [{**start(root, "start"), "declared_in": "project.daodan"} for root in ("api", "api-gateway")]
    played = Played({f"app-{number}.json": result(state="exited", address=None, port=None, exit=1, tail="boom")
                     for number in (0, 1)}, {"execute.log": "DAODAN-APP 0 exit 0 2\nDAODAN-APP 1 exit 0 2\n"})
    seen = observe(tmp_path, played, typed)
    assert [(gap["kind"], gap["path"], gap["root"]) for gap in seen["gaps"]] == [
        ("app_not_started", "project.daodan", "api"), ("app_not_started", "project.daodan", "api-gateway")]
    apart = observe(tmp_path, played, typed, beside={"per_app": [{"unavailable": "no settings"}] * 2})  # each run stops whole
    assert [(gap["kind"], gap["root"], gap["detail"]) for gap in apart["gaps"]] == [
        ("app_not_started", "api", "api: no settings"), ("app_not_started", "api-gateway", "api-gateway: no settings")]


def test_an_app_that_exits_before_its_port_answers_is_a_gap_with_the_log(tmp_path):
    played = Played({"app-0.json": result(state="exited", address=None, port=None, exit=1,
                                          tail="Error: Cannot find module 'vite'")},
                    {"execute.log": "DAODAN-APP 0 exit 0 2\n"})
    seen = observe(tmp_path, played)
    [gap] = seen["gaps"]
    assert gap["kind"] == "app_not_started" and "exited with code 1" in gap["detail"]
    assert "Cannot find module 'vite'" in gap["detail"] and gap["path"] == "package.json#scripts.dev"
    assert seen["apps"][0]["state"] == "not_started"


def test_a_port_that_never_answers_is_not_ready_and_one_never_told_is_not_declared(tmp_path):
    played = Played({"app-0.json": result(state="not_ready", address=None, tail="compiling..."),
                     "app-1.json": result(state="no_address", address=None, port=None, tail="listening")},
                    {"execute.log": "DAODAN-APP 0 exit 0 90\nDAODAN-APP 1 exit 0 90\n"})
    planned = app.plan({"starts": [start(".", "dev", port=5173), {**start("b", "start"), "surface": "web"}]})
    seen = observe(tmp_path, played, planned["apps"])
    assert [gap["kind"] for gap in seen["gaps"]] == ["not_ready", "port_not_declared"]
    assert "compiling..." in seen["gaps"][0]["detail"] and "5173" in seen["gaps"][0]["detail"]


# --- a step killed at the container's memory limit says so, with what raises the limit ----------------------------

def test_the_kernel_s_count_of_kills_names_the_steps_that_ran_out_of_memory():
    """`module_runtime.memory_kills`: the script prints the kernel's count (cgroup v2 `memory.events`, `oom_kill`)
    where it begins and after each step; a step that ends with a higher count had a process killed for memory. Where
    the kernel gives no count (`-`), or the line is not the script's, nothing is said."""
    from daodan.core.dynamic import module_runtime
    log = ("DAODAN-MEMORY - begin - 0\nDAODAN-MEMORY 0 build - 0\nDAODAN-MEMORY 0 test 0 2\nDAODAN-MEMORY 0 test 1 2\n"
           "DAODAN-MEMORY 1 build - 3\nDAODAN-MEMORY 1 start - 3\nDAODAN-MEMORY 2 start - x\nDAODAN-MEMORY 2 run - 9\n")
    assert module_runtime.memory_kills(log) == {(0, "test", 0), (1, "build", None)}
    assert module_runtime.memory_kills("DAODAN-MEMORY - begin - -\nDAODAN-MEMORY 0 build - -\n") == set()  # cgroup v1
    assert module_runtime.memory_kills("DAODAN-MEMORY 0 build - 4\n") == set()  # no count before it to compare with
    assert module_runtime.memory_line(3, "test", 1) == "daodan_memory 3 test 1"
    assert "/sys/fs/cgroup/memory.events" in module_runtime.MEMORY_FUNCTION


def test_a_test_killed_at_the_memory_limit_is_said_as_such_with_the_remedy_and_another_stays_a_failed_test(tmp_path):
    log = ("DAODAN-MEMORY - begin - 0\nDAODAN-MODULE 0 test 0\nDAODAN-MEMORY 0 test 0 1\nDAODAN-MODULE 0 test 0 137\n"
           "DAODAN-MODULE 0 test 1\nDAODAN-MEMORY 0 test 1 1\nDAODAN-MODULE 0 test 1 1\n")
    played = Played({}, {"execute.log": log})
    checked = [{"path": "package.json#scripts.test", "argv": ["npm", "test"]},
               {"path": "package.json#scripts.check", "argv": ["npm", "run", "check"]}]
    seen = observe(tmp_path, played, apps=[{**start(".", "start"), "verify": checked}])
    memory, failed, _start = seen["gaps"]  # each test's gap, then the start's own
    assert memory == {"kind": "memory_limit_reached", "path": "package.json#scripts.test", "root": ".",
                      "detail": ".: the kernel killed a process of the test at the container's memory limit (16 GB); "
                                "see verify-0-0.log",
                      "remedy": "give the project's containers more memory, or free some on this machine, then run the "
                                "commands again"}
    assert failed["kind"] == "module_test_failed" and "exited with code 1" in failed["detail"]
    assert _start["kind"] == "app_not_started" and "required test" not in _start["detail"]
    execute = played.given["command"][2]  # the script defines the reader and marks the start of the count
    assert "daodan_memory() {" in execute and "daodan_memory - begin -" in execute
    assert "daodan_memory 0 test 0" in execute and "daodan_memory 0 start -" in execute
    assert played.given["workers"]["count"] == int(played.given["env"][runner_module.CPUS_ENV])


def test_a_build_or_a_start_killed_at_the_memory_limit_is_said_as_such_and_a_kill_in_a_step_that_ended_well_is_not(tmp_path):
    from daodan.core.dynamic import module_runtime
    built = Played({"build-0.log": "Killed\n"},
                   {"execute.log": "DAODAN-MEMORY - begin - 0\nDAODAN-CPUS 4 20\nDAODAN-MEMORY 0 build - 1\n"
                                   "DAODAN-APP 0 build 137 7\n"})
    seen = observe(tmp_path / "built", built, [{**start(".", "start", needs_build=True), "build": build(".")}])
    [gap] = seen["gaps"]
    assert gap["kind"] == "memory_limit_reached" and "of the build" in gap["detail"] and "build-0.log" in gap["detail"]
    # the machine shows more CPUs than the step was given (chakra-ui's site: Next.js 16.4.6 counted the machine's)
    assert gap["detail"].endswith("; the step had 4 of the 20 CPUs this machine shows, and a tool that counts the "
                                  "machine's starts more workers than this memory holds")
    assert module_runtime.CPUS_LINE in built.given["command"][2]
    assert module_runtime.cpus_seen("x\nDAODAN-CPUS 4 20\nDAODAN-CPUS 2 8\n") == (4, 20)
    assert [module_runtime.cpus_seen(log) for log in ("", "DAODAN-CPUS 4\n", "DAODAN-CPUS x 20\n", "DAODAN-CPUS 0 20\n")] == [None] * 4
    started = Played({"app-0.json": result(state="exited", exit=None, signal="SIGKILL")},
                     {"execute.log": "DAODAN-MEMORY - begin - 0\nDAODAN-APP 0 exit 0 9\nDAODAN-MEMORY 0 start - 1\n"})
    seen = observe(tmp_path / "started", started)
    [gap] = seen["gaps"]
    assert (gap["kind"], gap["path"]) == ("memory_limit_reached", "package.json#scripts.dev") and "of the start" in gap["detail"]
    ready = Played({"app-0.json": result()},
                   {"execute.log": "DAODAN-MEMORY - begin - 0\nDAODAN-APP 0 exit 0 4\nDAODAN-MEMORY 0 start - 1\n"})
    seen = observe(tmp_path / "ready", ready)  # a worker was killed and the app answered: the start is what it is
    assert seen["gaps"] == [] and seen["apps"][0]["state"] == "ready"


def test_module_progress_says_a_step_that_ran_out_of_memory_as_it_ends():
    from daodan.core.dynamic.module_runtime import Progress
    events = []
    app_info = {"root": "api", "verify": [{"path": "api/package.json#scripts.test"}]}
    progress = Progress([app_info], lambda phase, **data: events.append((phase, data)))
    progress("execute", b"DAODAN-MEMORY - begin - 0\nDAODAN-MEMORY 0 build - 0\nDAODAN-MEMORY 0 test 0 1\n"
                        b"DAODAN-MEMORY 0 start - 2\nDAODAN-MEMORY 9 start - 3\n")
    assert events == [("memory", {"root": "api", "during": "test", "path": "api/package.json#scripts.test"}),
                      ("memory", {"root": "api", "during": "start"})]


def test_a_process_that_survives_the_stop_is_a_gap(tmp_path):
    played = Played({"app-0.json": result(stopped="left", left=["4242 node server.js"])},
                    {"execute.log": "DAODAN-APP 0 exit 0 14\n"})
    seen = observe(tmp_path, played)
    assert [gap["kind"] for gap in seen["gaps"]] == ["app_not_stopped"] and seen["apps"][0]["state"] == "ready"
    assert "4242 node server.js" in seen["gaps"][0]["detail"]


def test_a_failed_build_is_a_gap_with_the_log_and_the_app_does_not_start(tmp_path):
    played = Played({"build-0.log": "error TS2304: Cannot find name 'x'\n"},
                    {"execute.log": "DAODAN-APP 0 build 2 7\n"})
    seen = observe(tmp_path, played, [{**start(".", "start", needs_build=True), "build": build(".")}])
    [gap] = seen["gaps"]
    assert gap["kind"] == "build_failed" and "TS2304" in gap["detail"] and "exited with code 2" in gap["detail"]
    assert seen["apps"][0]["state"] == "not_started"


def test_the_preparation_reaches_the_hosts_of_the_manager_corepack_fetches(tmp_path):
    played = Played({"app-0.json": result()}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    observe(tmp_path, played, [start(".", "dev", runner="yarn")])
    assert set(preparation.RESTORES["yarn"]["hosts"]) <= set(played.given["registries"])


def test_a_host_the_proxy_refused_and_nobody_answered_is_the_approval_gap_of_a_run_that_went_on(tmp_path):
    """The browser's or mise's download outside the canonical hosts asks (`egress`): the run goes on without it, and the
    gap names the host to answer in the app, not only the browser that is missing."""
    asked = [{"host": "storage.googleapis.com", "port": "443", "declared_in": []}]
    played = Played({"app-0.json": result()}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"},
                    {"state": "done", "exit_code": 0, "outputs": [], "asked": asked})
    seen = observe(tmp_path, played)
    [gap] = [gap for gap in seen["gaps"] if gap["kind"] == "approval_required"]
    assert gap["hosts"] == ["storage.googleapis.com"] and "storage.googleapis.com:443" in gap["detail"]


# --- what the project's CI gives the tests of the app's folder ---------------------------------------------------

POSTGRES = {"name": "postgres", "image": "postgres:16-alpine", "declared_in": "ci.yml#jobs.test.services.postgres",
            "host": "localhost", "env": {"POSTGRES_PASSWORD": "postgres"}, "ports": ["5432:5432"],
            "options": "--health-cmd pg_isready", "job_env": {"DATABASE_URL": "postgres://localhost:5432/shelf"}}
CI_TESTS = [{"root": ".", "runner": "node:test", "declared_in": "package.json#scripts.test", "args": []},
            {"root": ".", "runner": "jest", "declared_in": "jest.config.js", "args": []},  # no job of the CI runs it
            {"root": "web", "runner": "vitest", "declared_in": "web/package.json#scripts.test", "args": []}]
CI_STEPS = [{"declared_in": "ci.yml#jobs.test.steps.2", "tests": "package.json#scripts.test", "name": "Seed", "cwd": ".",
             "run": "node db/seed.js"},
            {"declared_in": "ci.yml#jobs.test.steps.3", "tests": "package.json#scripts.test", "test": True,
             "env": {"NODE_ENV": "test", "TOKEN": "${{ secrets.TOKEN }}"}},
            {"declared_in": "ci.yml#jobs.web.steps.1", "tests": "web/package.json#scripts.test", "cwd": "web",
             "run": "npm run fixtures"}]


def test_the_app_keeps_the_service_and_setup_without_the_test_steps_environment():
    """The job supplies the service URL. The test step's NODE_ENV is private to the test."""
    record = {"starts": [start(".", "start")], "services": [POSTGRES], "tests": CI_TESTS, "ci_steps": CI_STEPS}
    planned = app.plan(record)
    assert planned["beside"] == {"services": dynamic.services(record)["services"],
                                 "env": {"DATABASE_URL": "postgres://localhost:5432/shelf"},
                                 "steps": [{"declared_in": "ci.yml#jobs.test.steps.2", "name": "Seed", "cwd": ".",
                                            "run": "node db/seed.js"}],
                                 "paths": {"postgres": "ci.yml#jobs.test.services.postgres"}}
    [gap] = planned["gaps"]
    assert gap["kind"] == "ci_step_incomplete" and "TOKEN" in gap["detail"] and "tests_not_in_ci" not in str(planned)
    alone = app.plan({**record, "starts": []})
    assert alone["beside"] == {"services": [], "env": {}, "steps": [], "paths": {}}
    assert [gap["kind"] for gap in alone["gaps"]] == ["no_start_command"]


def test_the_app_s_run_starts_within_what_the_ci_gives_and_says_a_service_and_a_step_that_did_not_run(tmp_path):
    """The container run is `container.run_in_container` within `container.beside`, as an observer's: a service that did
    not start and a step that failed in it are the app's gaps; a run with no container says neither."""
    record = {"starts": [start(".", "dev")], "services": [POSTGRES], "tests": CI_TESTS, "ci_steps": CI_STEPS}
    beside = app.plan(record)["beside"]
    given = {}

    def run(project, command, **options):
        services, env, steps, said = container.BESIDE.get()
        given.update(services=services, env=env, steps=steps)
        said.services.append({"name": "postgres", "image": "postgres:16-alpine", "outcome": "failed",
                              "cause": "pull access denied"})
        said.ci_steps.append({"declared_in": "ci.yml#jobs.test.steps.2", "name": "Seed", "outcome": "exited",
                              "exit_code": 1, "duration_seconds": 1, "cause": "it exited with code 1: ECONNREFUSED"})
        write(Path(options["out_dir"]), {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
        write(Path(options["out_dir"]) / "out", {"app-0.json": result()})
        return {"state": "done", "exit_code": 0, "outputs": []}
    seen = observe(tmp_path / "a", run, beside=beside)
    assert given == {key: beside[key] for key in ("services", "env", "steps")} and container.BESIDE.get() is None
    service, step = seen["gaps"]
    assert (service["kind"], service["path"]) == ("service_unavailable", "ci.yml#jobs.test.services.postgres")
    assert "pull access denied" in service["detail"] and service["detail"].endswith("the app ran without it")
    assert (step["kind"], step["path"]) == ("ci_step_failed", "ci.yml#jobs.test.steps.2")
    assert "ECONNREFUSED" in step["detail"] and step["detail"].endswith("the app ran after it")
    assert seen["apps"][0]["state"] == "ready"
    unrun = observe(tmp_path / "b", lambda *args, **options: {"state": "gap", "cause": "no engine", "remedy": "start one"},
                    beside=beside)
    assert unrun["state"] == "gap" and unrun["gaps"] == []


def test_a_driver_that_wrote_nothing_is_a_gap_not_a_silence(tmp_path):
    seen = observe(tmp_path, Played({}, {"execute.log": ""}))
    assert [gap["kind"] for gap in seen["gaps"]] == ["app_not_started"]
    timed = observe(tmp_path / "timeout", Played({}, {"execute.log": "DAODAN-APP 0 exit 124 1050\n"}))
    assert "driver timeout, exit 124" in timed["gaps"][0]["detail"]


# --- the exploration: the browser in the preparation, the exploring driver in the execution ---------------------

def test_exploring_adds_the_browser_to_the_preparation_and_the_exploring_driver_to_the_execution():
    """The browser is the one Daodan carries in, unpacked where Playwright's registry looks: the preparation installs
    only its system libraries, with Playwright's own `install-deps`, and downloads no browser (plan step T3.B.32)."""
    planned = {"apps": [start(".", "dev")], "gaps": [], "roots": [""], "toolchains": [], "explore": True,
               "seeds": ["/admin"]}
    prepare, execute = app.scripts(planned, [])
    assert f"playwright-core@{app.PLAYWRIGHT}" in prepare
    assert f"unzip -q -o {app.IN}/{app.BROWSER[2]} -d {app.SHELL}" in prepare and app.SHELL.startswith(app.BROWSERS)
    assert "cli.js install-deps chromium" in prepare and " install --with-deps" not in prepare
    assert f"DAODAN-MISSING chromium-headless-shell@{app.CHROME}" in prepare
    assert "s|http://|https://|g" not in prepare  # apt as the image's sources name it, plain HTTP through the proxy's apt path
    assert "explore.cjs" in execute and "DAODAN_PLAYWRIGHT=" in execute and '["/admin"]' in execute
    prepare, execute = app.scripts({**planned, "explore": False}, [])
    assert "playwright" not in prepare and "explore.cjs" not in execute and "app.cjs" in execute


def test_the_counts_and_the_gaps_of_the_exploration_come_back_with_the_app(tmp_path):
    totals = {"pages": 2, "controls": 5, "pressed": 3, "skipped": 2, "failed": 0}
    explored = json.dumps({"totals": totals, "pages": [], "gaps": [{"kind": "explore_cap", "detail": "stopped"}]})
    played = Played({"app-0.json": result(), "explore-0.json": explored}, {"execute.log": "DAODAN-APP 0 exit 0 40\n"})
    seen = observe(tmp_path, played, explore=True)
    assert seen["apps"][0]["explored"] == totals and [gap["kind"] for gap in seen["gaps"]] == ["explore_cap"]
    assert played.given["keep_root"] is True  # the browser's system packages are the preparation's, kept for the run
    registries = set(played.given["registries"])  # the archive of the system libraries, and no browser's host
    assert "http://archive.ubuntu.com" in registries
    assert not registries & {"storage.googleapis.com", "cdn.playwright.dev"}
    assert "archive.ubuntu.com" not in registries  # apt over plain HTTP, the proxy's apt path: no CONNECT at 443
    assert Path(played.inputs.get(f"{app.IN}/explore.cjs")).name == "explore.cjs"
    assert played.inputs[f"{app.IN}/{app.BROWSER[2]}"] == Path(app.BROWSER[2])  # carried in, as `fetched` gives it
    assert played.given["env"]["PLAYWRIGHT_BROWSERS_PATH"] == app.BROWSERS
    assert f"{app.IN}/app.cjs" in played.inputs
    assert f"{app.IN}/login_wall.cjs" in played.inputs  # the explorer requires it beside itself


def test_an_exploration_that_wrote_nothing_is_a_gap_with_the_drivers_reason(tmp_path):
    played = Played({"app-0.json": result(between_error="Error: browserType.launch: missing")},
                    {"execute.log": "DAODAN-APP 0 exit 0 40\n"})
    seen = observe(tmp_path, played, explore=True)
    assert [gap["kind"] for gap in seen["gaps"]] == ["explore_failed"] and "missing" in seen["gaps"][0]["detail"]
    assert "explored" not in seen["apps"][0]


@pytest.mark.parametrize("given", ["false", "2", "en", "es", "us", "it", "de"])
def test_a_short_private_value_leaves_the_driver_s_counters_and_words_in_its_record(tmp_path, given):
    """The mask of what a run brings back (`container.scrubbed`) leaves the numbers, the booleans and the driver's own
    keys (the schema's and `app.EXPLORATION_WORDS`) in its records: every text, and a key that came from elsewhere, is
    still replaced."""
    def explored(word: str) -> dict:
        seen = {"role": "link", "name": f"Home {word}", "occurrence": 0}
        control = {"role": "button", "name": f"Paga {word}", "state": "skipped", "occurrence": 2, "press_id": 2,
                   "arrival": {"url": f"http://localhost:3000/{word}/paid", "login": False, "controls": [seen]},
                   "requests": [{"method": "GET", "url": "http://localhost:3000/api", "status": 200, "failed": False}]}
        return {"pages": [{"url": f"http://localhost:3000/{word}/cart", "title": f"Carrello {word}", "controls": [control]}],
                "totals": {"pages": 1, "controls": 1, "pressed": 0}, f"said {word}": 2, "limits": {"depth": 2},
                "gaps": [{"kind": "explore_cap", "caps": [], "detail": f"stopped at {word}"}]}

    def window(word: str) -> dict:
        return {"apps": 1, "nodes": 2, "cut": False, "complete": True, f"said {word}": 2,
                "controls": [{"role": "button", "name": f"Paga {word}", "actions": ["click"], "path": [0, 2]}]}

    values = {"user": {"SHOP_SETTING": given}}
    written = {"explore-0.json": explored(given), "window-0.json": window(given), "report.json": explored(given)}
    for name, record in written.items():
        (tmp_path / name).write_text(json.dumps(record), encoding="utf-8")
    # in a folder brought back whole a file of the driver's name is whatever a program wrote: the rule of every output
    whole = tmp_path / "whole"
    whole.mkdir()
    (whole / "explore-0.json").write_text(json.dumps({"count": 2, "on": False, given: 1}), encoding="utf-8")
    container.scrubbed([str(whole / "explore-0.json")], container.masker(values), values, tmp_path)
    assert json.loads((whole / "explore-0.json").read_text(encoding="utf-8")) != {"count": 2, "on": False, given: 1}
    _, gaps = container.scrubbed([str(tmp_path / name) for name in written], container.masker(values), values, tmp_path,
                                 asked=True)
    label = "[user:SHOP_SETTING]"
    assert gaps == []
    assert app._exploration(tmp_path, 0) == explored(label)
    assert runner_module.checked_json(tmp_path / "window-0.json", app.WINDOW_READING) == window(label)
    # an output that is no record of the driver's keeps the rule of every output
    assert json.loads((tmp_path / "report.json").read_text(encoding="utf-8")) != explored(label)


@pytest.mark.parametrize("written, why", [("[]", "explore-0.json is not"), (None, "no explore-0.json came back")])
def test_an_exploration_dropped_with_no_word_of_the_driver_says_what_became_of_its_record(tmp_path, written, why):
    files = {"app-0.json": result(), **({"explore-0.json": written} if written else {})}
    seen = observe(tmp_path, Played(files, {"execute.log": "DAODAN-APP 0 exit 0 40\n"}), explore=True)
    assert [gap["kind"] for gap in seen["gaps"]] == ["explore_failed"] and why in seen["gaps"][0]["detail"], seen["gaps"]


def test_an_app_not_explored_carries_no_browser(tmp_path):
    played = Played({"app-0.json": result()}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    observe(tmp_path, played)
    assert f"{app.IN}/{app.BROWSER[2]}" not in played.inputs
    assert "PLAYWRIGHT_BROWSERS_PATH" not in played.given["env"]


# --- the driver, on Modal only: it starts code -----------------------------------------------------------------

MODAL = pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="starts code: Modal only (tests/modal_pytest.py)")


@MODAL
def test_on_modal_the_carried_browser_is_the_one_playwright_s_own_registry_names(tmp_path):
    """`BROWSER` and `SHELL` against the pinned `playwright-core` itself: its `install --dry-run` (which downloads
    nothing) names the same address and the same folder under `PLAYWRIGHT_BROWSERS_PATH`."""
    browsers = tmp_path / "browsers"
    subprocess.run(["npm", "install", "--prefix", str(tmp_path / "npm"), "--no-audit", "--no-fund", "--ignore-scripts",
                    f"playwright-core@{app.PLAYWRIGHT}"], check=True, timeout=600)
    said = subprocess.run(["node", str(tmp_path / "npm/node_modules/playwright-core/cli.js"), "install", "--dry-run",
                           "--only-shell", "chromium"], env={**os.environ, "PLAYWRIGHT_BROWSERS_PATH": str(browsers)},
                          capture_output=True, text=True, check=True, timeout=120)
    lines = {" ".join(line.split()) for line in said.stdout.splitlines()}
    folder = app.SHELL.replace(app.BROWSERS, str(browsers), 1)
    assert f"Install location: {folder}" in lines and f"Download url: {app.BROWSER[0]}" in lines, said.stdout


LISTEN = ("const http = require('http');\n"
          "const server = http.createServer((q, r) => r.end('ok')).listen({port}, '127.0.0.1', () => {announce});\n")


def drive(tmp_path, files: dict, port: int | None = None, limit: int = 20, command: str = "node server.js",
          *, verify_http: bool = False) -> dict:
    project = write(tmp_path / "proj", files)
    out = tmp_path / "out"
    out.mkdir()
    done = subprocess.run(["node", str(SCRIPTS / "dynamic/app.cjs"), str(out), "0", str(project),
                           str(port or "-"), str(limit), command], capture_output=True, text=True, timeout=limit + 60,
                          env={**os.environ, "DAODAN_VERIFY_HTTP": "1" if verify_http else "0"})
    assert done.returncode == 0, done.stderr[-1500:]
    return json.loads((out / "app-0.json").read_text(encoding="utf-8"))


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def _cmdline(pid: str) -> bytes:
    try:
        return Path(f"/proc/{pid}/cmdline").read_bytes()
    except OSError:
        return b""


def closed(port: int) -> bool:
    with socket.socket() as probe:
        probe.settimeout(1)
        return probe.connect_ex(("127.0.0.1", port)) != 0


@MODAL
def test_on_modal_a_declared_port_is_waited_for_and_the_app_is_stopped_with_its_children(tmp_path):
    port = free_port()
    server = (LISTEN.format(port=port, announce="{}") +
              "require('child_process').spawn('sleep', ['300'], {stdio: 'ignore'});\n")  # a child of the app
    found = drive(tmp_path, {"server.js": server}, port=port)
    assert found["state"] == "ready" and found["port"] == port and found["stopped"] == "term"
    assert found["address"].endswith(f":{port}/") and found["left"] == []
    assert closed(port)
    assert not [pid for pid in os.listdir("/proc") if pid.isdigit() and b"sleep\x00300" in _cmdline(pid)]


@MODAL
def test_on_modal_the_address_the_app_prints_is_used_verbatim_when_no_port_is_declared(tmp_path):
    port = free_port()
    server = LISTEN.format(port=port, announce=f"console.log('  Local: http://localhost:{port}/')")
    found = drive(tmp_path, {"server.js": server})
    assert found["state"] == "ready" and found["address"] == f"http://localhost:{port}/" and found["port"] == port
    assert closed(port)


@MODAL
def test_on_modal_an_unannounced_socket_is_checked_by_owner_without_scanning_ports(tmp_path):
    port = free_port()
    found = drive(tmp_path, {"server.js": LISTEN.format(port=port, announce="{}")}, limit=6)
    assert found["state"] == "ready" and found["port"] == port and found["port_source"] == "process"
    assert "probe" not in found
    assert closed(port)


@MODAL
@pytest.mark.parametrize("command", ["node app.js", "python3 app.py"])
@pytest.mark.parametrize("verify_http", [False, True])
def test_verified_web_module_cannot_select_another_service_by_printing_its_address(tmp_path, command, verify_http):
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from threading import Thread

    requests = []

    class Other(BaseHTTPRequestHandler):
        def do_GET(self):
            requests.append(self.path)
            self.send_response(200)
            self.end_headers()

    with ThreadingHTTPServer(("127.0.0.1", 0), Other) as sidecar:
        thread = Thread(target=sidecar.serve_forever, daemon=True)
        thread.start()
        try:
            address = f"http://127.0.0.1:{sidecar.server_port}/"
            files = {"app.js": f"console.log('{address}'); setInterval(() => {{}}, 1000)",
                     "app.py": f"import time\nprint('{address}', flush=True)\ntime.sleep(30)"}
            found = drive(tmp_path, files, command=command, limit=3, verify_http=verify_http)
            assert requests == []
            assert found["state"] == "not_ready" and found["port"] == sidecar.server_port
            assert found["stopped"] == "term" and not found["left"]
            result, gaps = app._outcome(start(".", "start"), 0, None, "done", tmp_path / "out")
            assert result["state"] == "not_started" and "address" not in result
            assert gaps[0]["kind"] == "not_ready" and "a process of the start" in gaps[0]["detail"]
        finally:
            sidecar.shutdown()
            thread.join(timeout=5)


@MODAL
def test_verified_web_module_follows_its_processes_into_a_process_group_of_their_own(tmp_path):
    """pnpm 12 runs a script without a terminal in a process group of its own (`process_group(0)` in its executor's
    `process_tracker.rs`): the listener stays in the session the start leads, is verified, and is stopped."""
    port = free_port()
    server = ("import http.server, os\nos.setpgid(0, 0)\n"
              f"print('http://127.0.0.1:{port}/', flush=True)\n"
              f"http.server.ThreadingHTTPServer(('127.0.0.1', {port}), http.server.SimpleHTTPRequestHandler).serve_forever()\n")
    found = drive(tmp_path, {"server.py": server}, command="python3 server.py & wait", verify_http=True)
    assert found["state"] == "ready" and found["port"] == port, found
    assert found["stopped"] == "term" and found["left"] == [] and closed(port)


@MODAL
def test_verified_web_module_can_name_one_of_its_own_listeners(tmp_path):
    port = free_port()
    server = LISTEN.format(port=port, announce=f"console.log('http://127.0.0.1:{port}/')")
    server += "http.createServer().listen(0, '127.0.0.1');"
    found = drive(tmp_path, {"server.js": server}, verify_http=True)
    assert found["state"] == "ready" and found["port"] == port and closed(port)


@MODAL
def test_verified_web_module_uses_its_own_listener_when_no_url_is_declared(tmp_path):
    with socket.socket() as other:
        other.bind(("127.0.0.1", 0))
        other.listen()
        found = drive(tmp_path, {"server.js": LISTEN.format(port=0, announce="{}")}, verify_http=True)
        assert found["state"] == "ready" and found["port_source"] == "process"
        assert found["port"] != other.getsockname()[1] and closed(found["port"])


@MODAL
def test_verified_web_module_with_two_listeners_needs_an_explicit_address(tmp_path):
    server = LISTEN.format(port=0, announce="{}") + "http.createServer().listen(0, '127.0.0.1');"
    found = drive(tmp_path, {"server.js": server}, limit=2, verify_http=True)
    assert found["state"] == "no_address"


@MODAL
def test_verified_web_module_ignores_outbound_url_when_it_owns_its_own_listener(tmp_path):
    """A service that binds its own port while logging an outbound peer URL (e.g. Eureka or qBittorrent) must use its
    own listener instead of failing with `unverified_listener` on the unowned URL."""
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from threading import Thread

    other_hits = []

    class Other(BaseHTTPRequestHandler):
        def do_GET(self):
            other_hits.append(self.path)
            self.send_response(200)
            self.end_headers()

    with ThreadingHTTPServer(("127.0.0.1", 0), Other) as sidecar:
        thread = Thread(target=sidecar.serve_forever, daemon=True)
        thread.start()
        try:
            port = free_port()
            server = LISTEN.format(
                port=port,
                announce=f"console.log('listening on :{port} (upstream: http://127.0.0.1:{sidecar.server_port}/)')",
            )
            found = drive(tmp_path, {"server.js": server}, limit=6, verify_http=True)
            assert other_hits == []
            assert found["state"] == "ready" and found["port"] == port and found["port_source"] == "process", found
            assert found["stopped"] == "term" and found["left"] == [] and closed(port)
        finally:
            sidecar.shutdown()
            thread.join(timeout=5)


@MODAL
def test_verified_web_module_follows_detached_setsid_child_listener(tmp_path):
    """A launcher that spawns the server in a new session (`setsid` / Node `detached: true`) keeps the listening child
    in its process tree: the listener is verified as owned and stopped without orphans."""
    port = free_port()
    launcher = (
        "const { spawn } = require('node:child_process');\n"
        "const child = spawn(process.execPath, ['server.js'], { detached: true, stdio: 'inherit' });\n"
        "child.on('exit', code => process.exit(code ?? 0));\n"
        "process.on('SIGTERM', () => {});\n"
    )
    server = LISTEN.format(port=port, announce=f"console.log('Local: http://localhost:{port}/')")
    found = drive(
        tmp_path, {"launcher.js": launcher, "server.js": server},
        port=port, command="node launcher.js", limit=6, verify_http=True,
    )
    assert found["state"] == "ready" and found["port"] == port, found
    assert found["left"] == [] and closed(port)


@MODAL
def test_on_modal_an_app_that_exits_at_once_is_exited_with_its_code_and_its_last_lines(tmp_path):
    found = drive(tmp_path, {"server.js": "console.error('Error: no config'); process.exit(3);\n"}, port=free_port())
    assert found["state"] == "exited" and found["exit"] == 3 and "Error: no config" in found["tail"]


@MODAL
def test_on_modal_an_app_that_throws_names_its_variable_above_the_stack_frames(tmp_path):
    thrown = "const name = 'SHOP_JWT_SECRET';\nfunction read() { throw new Error(`${name} is not set`); }\nread();\n"
    found = drive(tmp_path, {"server.js": thrown}, port=free_port())
    assert found["state"] == "exited" and "names" not in found  # the host reads them, after its mask (`runner.outcome`)
    assert "SHOP_JWT_SECRET" in container.names_in((tmp_path / "out/app-0.log").read_text(encoding="utf-8").splitlines())


@MODAL
def test_on_modal_a_port_nobody_opens_is_not_ready_after_the_limit(tmp_path):
    started = time.monotonic()
    found = drive(tmp_path, {"server.js": "console.log('compiling'); setInterval(() => {}, 1000);\n"},
                  port=free_port(), limit=5)
    assert found["state"] == "not_ready" and "compiling" in found["tail"] and time.monotonic() - started < 40


@MODAL
def test_on_modal_the_http_probe_requires_a_response_below_500(tmp_path):
    port = free_port()
    server = LISTEN.format(port=port, announce="{}")
    found = drive(tmp_path / "healthy", {"server.js": server}, port=port, verify_http=True)
    assert found["state"] == "ready" and closed(port)
    found = drive(tmp_path / "unhealthy", {"server.js": server.replace("r.end('ok')", "r.writeHead(503).end('wait')")},
                  port=port, limit=2, verify_http=True)
    assert found["state"] == "not_ready" and closed(port)
    found = drive(tmp_path / "discovered-unhealthy", {
        "server.js": LISTEN.format(port=0, announce="{}").replace("r.end('ok')", "r.writeHead(503).end('wait')"),
    }, limit=3, verify_http=True)
    assert found["state"] == "not_ready" and found["port_source"] == "process" and closed(found["port"])


@MODAL
def test_a_web_server_that_exits_after_one_success_is_not_ready(tmp_path):
    server = ("require('http').createServer((req, res) => { res.end('ok'); "
              "setTimeout(() => process.exit(0), 150); }).listen(0, '127.0.0.1');")
    found = drive(tmp_path, {"server.js": server}, limit=4, verify_http=True)
    assert found["state"] == "exited" and found["exit"] == 0


@MODAL
def test_on_modal_an_app_that_ignores_sigterm_is_killed_and_nothing_is_left(tmp_path):
    port = free_port()
    server = ("process.on('SIGTERM', () => {});\n" +
              LISTEN.format(port=port, announce="{}"))
    found = drive(tmp_path, {"server.js": server}, port=port)
    assert found["state"] == "ready" and found["stopped"] == "kill" and found["left"] == []
    assert closed(port)


@MODAL
def test_on_modal_the_vite_fixture_starts_with_its_declared_command_and_stops_clean(tmp_path):
    """`js-vite-react-ts` with its real dependencies (the restore's `npm install`, here with the network Modal's
    test container has): `npm run dev` prints its address, the driver takes it, and nothing of the app is left."""
    fixture = SCRIPTS.parents[1] / "tests/fixtures/benchmarks/project-model/fixtures/js-vite-react-ts"
    project = tmp_path / "proj"
    shutil.copytree(fixture, project, ignore=shutil.ignore_patterns("node_modules", "expected.json"))
    subprocess.run([shutil.which("npm"), "install", "--ignore-scripts", "--no-audit", "--no-fund"], cwd=project,
                   check=True, capture_output=True, timeout=600)
    out = tmp_path / "out"
    out.mkdir()
    done = subprocess.run(["node", str(SCRIPTS / "dynamic/app.cjs"), str(out), "0", str(project), "-", "90",
                           "npm run dev"], capture_output=True, text=True, timeout=150)
    assert done.returncode == 0, done.stderr[-1500:]
    found = json.loads((out / "app-0.json").read_text(encoding="utf-8"))
    assert found["state"] == "ready" and found["address"].startswith("http://localhost:") and found["left"] == []
    assert closed(found["port"]) and found["stopped"] in ("term", "kill")


def test_the_pages_the_exploration_saw_are_kept_beside_the_manifest_for_the_entries(tmp_path):
    from daodan.core import observed_entries
    pages = [{"url": "http://localhost:5173/", "controls": [{"role": "button", "name": "Save", "state": "pressed"}]}]
    # A project can write a file in its own output. That cannot forge a trusted tool report.
    played = Played({"app-0.json": result(), "explore-0.json": json.dumps({"totals": {}, "pages": pages, "gaps": [],
                                                                         "passive": {"coverage": "complete"}})},
                    {"execute.log": "DAODAN-APP 0 exit 0 40\n"})
    observe(tmp_path, played, explore=True)
    manifest = tmp_path / "manifest.sqlite"
    planned = {"apps": [start(".", "dev")]}
    assert app.record(manifest, planned, tmp_path / "runs", "d") == 1
    assert json.loads((tmp_path / observed_entries.FILE).read_text(encoding="utf-8"))["apps"] == [
        {"root": ".", "digest": "d", "declared_in": "package.json#scripts.dev", "pages": pages}]
    assert app.record(tmp_path / "none" / "manifest.sqlite", planned, tmp_path / "nowhere", "d") == 0


def test_a_run_after_an_answer_keeps_the_pages_of_a_start_it_did_not_explore(tmp_path):
    from daodan.core import observed_entries
    manifest, planned = tmp_path / "manifest.sqlite", {"apps": [start(".", "dev")]}
    seen = [{"root": ".", "digest": "d", "declared_in": "package.json#scripts.dev", "pages": [{"url": "/", "controls": []}]}]
    observed_entries.write(manifest, seen)  # what the run as a visitor explored
    nowhere = tmp_path / "nowhere"  # the run with the person's values left no exploration: it did not start
    assert app.record(manifest, planned, nowhere, "d", again=True) == 0
    assert app.record(manifest, planned, nowhere, "d", read=False, again=True) == 0
    assert observed_entries.stored(manifest) == seen
    assert app.record(manifest, planned, nowhere, "other", again=True) == 0  # another snapshot's pages are not this one's
    assert observed_entries.stored(manifest) == []
    observed_entries.write(manifest, seen)
    assert app.record(manifest, planned, nowhere, "d") == 0  # a first run that explores nothing keeps none
    assert observed_entries.stored(manifest) == []


@pytest.mark.parametrize("surface,reason", [("web", "passive_scan_not_started"),
                                            ("desktop", "passive_scan_not_piloted")])
@pytest.mark.parametrize("output", [None, '{"pages": [', '{"passive": {"coverage": "complete"}}',
                                     '{"pages": [null], "totals": {}}', '{"pages": [], "gaps": [null]}',
                                     "[" * 100000, '{"pages": [{"url": "/", "controls": "x"}], "totals": {}}',
                                     '{"pages": [{"url": "/", "controls": [{"role": "button", "name": "Go", '
                                     '"state": "pressed", "requests": [{}]}]}], "totals": {}}',
                                     '{"pages": [{"url": "/", "controls": [{"role": "button", "name": "Go", '
                                     '"state": "pressed", "handler": {"url": "/a.js", "line": 1}}]}], "totals": {}}'])
def test_interrupted_output_keeps_only_the_planned_passive_gap(tmp_path, surface, reason, output, without_zap):
    from daodan.core import observed_entries, passive
    manifest = tmp_path / "manifest.sqlite"
    entry = {**start("client", "dev"), "surface": surface}
    selected = {**entry, "kind": "starts", "source": "project"}
    planned = app.plan({"starts": [entry]}, explore=True, picked=[selected],
                       choices=[{**selected, "passive_scan": True}])
    assert any(g["kind"] == reason for g in planned["gaps"])
    observed_entries.write(manifest, [{"digest": "same", "root": "client", "pages": [{"url": "/old"}],
                                      "passive": {"coverage": "complete"}}])
    if output is not None:
        back = tmp_path / Path(app.OUT).name
        back.mkdir()
        (back / "explore-0.json").write_text(output, encoding="utf-8")
    fields, errors = app._explore_extra_outcome(entry, 0, {}, tmp_path / Path(app.OUT).name)
    assert fields == {} and errors[0]["kind"] == "explore_failed"
    assert app.record(manifest, planned, tmp_path, "same") == 0
    apps = observed_entries.apps(manifest, "same")
    gaps = []
    assert passive.bind(apps, [], gaps) == []
    assert gaps == [{"site": "client", "reason": reason}]
    assert apps[0]["pages"] == [] and "passive" not in apps[0]
    assert app.record(manifest, {"apps": [entry]}, tmp_path, "same") == 0
    assert not observed_entries.apps(manifest, "same")


@pytest.mark.parametrize("written", ["[]", "[" * 100000, result(left=[1]), result(state="port_in_use", port=None),
                                     result(state="exited", exit=1, tail=["x"])])
def test_a_malformed_driver_record_is_no_result(tmp_path, written):
    # The project shares the output folder with the driver: what it writes there is no record of a start.
    seen = observe(tmp_path, Played({"app-0.json": written}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"}))
    assert seen["state"] == "ran" and [gap["kind"] for gap in seen["gaps"]] == ["app_not_started"], seen


@pytest.mark.parametrize("family,name,site", [
    ("python", "a.py", {}), ("python", "a.py", {"callees": [{"kind": "project", "name": "f"}]}),
    ("python", "a.py", {"line": None, "callees": []}), ("node", "a.js", {"callees": [{"kind": "package", "name": "f"}]})])
def test_a_malformed_server_site_is_left_out_of_a_valid_exploration(tmp_path, family, name, site):
    # One site the recorder contract (`dynamic.well_formed`) refuses neither voids the pages nor stops the join.
    import jsonschema
    from daodan.core import snapshot
    project = write(tmp_path / "proj", {name: "def g():\n    f()\n\ndef f():\n    pass\n" if family == "python"
                                        else "function g() {\n  f();\n}\nfunction f() {}\n"})
    manifest = tmp_path / "run" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    sites = [{"file": name, "line": 1, "column": 4 if family == "python" else 2, "name": "f", "role": "call", **site}]
    pages = [{"url": "/", "controls": [{"role": "button", "name": "Go", "state": "pressed", "server_sites": sites}]}]
    assert jsonschema.Draft202012Validator(app.EXPLORATION).is_valid({"pages": pages, "totals": {}})
    joined = app._join_control_calls(manifest, pages, "pyproject.toml" if family == "python" else "package.json", family)
    [control] = joined[0]["controls"]
    # a package callee without its module is the reader's `unknown` package; the other sites are left out
    assert [row["callee"].split()[:2] for row in control.get("joined", ())] == ([["npm", "unknown"]] if family == "node" else [])


def test_a_refused_named_copy_keeps_no_pages_but_the_planned_gap(tmp_path, without_zap):
    from daodan.core import observed_entries, passive
    record = {"starts": [start(".", "dev")]}
    selected = dynamic.preselected(dynamic.offered(None, record))
    choices = [{**selected[0], "passive_scan": True}]
    calls = []

    def refused(project, planned, out_dir, engine=None):
        explorer(calls)(project, planned, out_dir, engine)  # the file arrived before a later copy was refused
        return {"state": "failed", "apps": [], "gaps": [{"kind": "container_failed", "detail": "copy refused"}]}

    with mock.patch.object(app, "observe", refused):
        seen = app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "snapshot", tmp_path / "runs",
                           picked=selected, choices=choices)
    assert seen["kept"] == 0 and len(calls) == 1
    rows = observed_entries.apps(tmp_path / "manifest.sqlite", "snapshot")
    assert [(row["pages"], row["passive_gap"]) for row in rows] == [([], "passive_scan_not_started")]
    gaps = []
    assert passive.bind(rows, [], gaps) == [] and gaps == [{"site": ".", "reason": "passive_scan_not_started"}]


def test_the_exploration_gives_the_step_the_calls_of_every_window_s_start_kept_for_its_snapshot(tmp_path):
    from daodan.core import observed_entries
    record = {"starts": [PY_WINDOW]}
    seen = {"state": "ran", "apps": [{"state": "ready"}], "gaps": [], "sites": {".": [SITE]}}
    with mock.patch.object(app, "observe", lambda *args, **kwargs: dict(seen)):
        explored = app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "snapshot", tmp_path / "runs",
                               picked=dynamic.preselected(dynamic.offered(None, record)))
    assert explored["sites"] == [SITE]
    held = json.loads((tmp_path / "runs" / "startup.json").read_text(encoding="utf-8"))
    assert held == {"digest": observed_entries.exploration_digest("snapshot", record), "starts": {".": [SITE]}}


def test_a_requested_start_that_is_not_started_keeps_its_passive_gap(tmp_path):
    from daodan.core import observed_entries, passive
    entry = {**start("client", "dev"), "surface": "mobile"}
    selected = {**entry, "kind": "starts", "source": "project"}
    planned = app.plan({"starts": [entry]}, explore=True, picked=[selected],
                       choices=[{**selected, "passive_scan": True}])
    assert not planned["apps"] and any(g["kind"] == "passive_scan_not_piloted" for g in planned["gaps"])
    manifest = tmp_path / "manifest.sqlite"
    assert app.record(manifest, planned, tmp_path, "same") == 0
    gaps = []
    assert passive.bind(observed_entries.apps(manifest, "same"), [], gaps) == []
    assert gaps == [{"site": "client", "reason": "passive_scan_not_piloted"}]
    assert app.record(manifest, {"apps": [], "gaps": []}, tmp_path, "same") == 0
    assert not observed_entries.apps(manifest, "same")


def test_a_run_that_explored_nothing_takes_away_the_pages_of_another_snapshot(tmp_path):
    from daodan.core import observed_entries
    (tmp_path / observed_entries.FILE).write_text('{"apps": [{"root": "web", "digest": "old", "pages": []}]}',
                                                  encoding="utf-8")
    assert app.record(tmp_path / "manifest.sqlite", {"apps": [start(".", "dev")]}, tmp_path / "nowhere", "d") == 0
    assert not (tmp_path / observed_entries.FILE).exists()  # another snapshot's controls are not this one's


# --- the step: plan, explore, keep, and reuse on the same snapshot ----------------------------------------------

def explorer(calls: list):
    """`app.observe` as a double: it explores one page and counts the runs."""
    def observe(project, planned, out_dir, engine=None):
        calls.append(planned)
        back = Path(out_dir) / Path(app.OUT).name
        back.mkdir(parents=True, exist_ok=True)
        pages = [{"url": "http://localhost:5173/", "controls": [{"role": "button", "name": "Save", "state": "pressed"}]}]
        (back / "explore-0.json").write_text(json.dumps({"pages": pages}), encoding="utf-8")
        return {"state": "ran", "apps": [{"state": "ready"}], "gaps": [{"kind": "explore_cap", "detail": "stopped"}]}
    return observe


def test_an_explicit_passive_request_never_reuses_a_visit_or_supplies_the_next_ordinary_one(tmp_path, without_zap):
    from daodan.core import observed_entries, passive
    entry = start(".", "dev")
    record = {"starts": [entry]}
    selected = dynamic.preselected(dynamic.offered(None, record))
    choices = [{**selected[0], "passive_scan": True}]
    calls = []

    def run(choice=None):
        return app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "snapshot", tmp_path / "runs",
                           picked=selected, choices=choice)
    with mock.patch.object(app, "observe", explorer(calls)):
        run()
        assert run()["reused"]
        assert not run(choices).get("reused")
        assert not run(choices).get("reused")
        gaps = []
        assert passive.bind(observed_entries.apps(tmp_path / "manifest.sqlite", "snapshot"), [], gaps) == []
        assert gaps == [{"site": ".", "reason": "passive_scan_not_started"}]
        assert not run().get("reused")
        assert run()["reused"]
        rows = observed_entries.apps(tmp_path / "manifest.sqlite", "snapshot")
        assert rows and "passive_gap" not in rows[0]
    assert len(calls) == 4
    assert [any(g["kind"] == "passive_scan_not_started" for g in p["gaps"]) for p in calls] == [False, True, True, False]


def test_preselected_pipeline_start_verifies_native_suites(tmp_path):
    record = {"starts": [start(".", "start")], "tests": [
        {"root": ".", "runner": "node:test", "argv": ["node", "--test"], "declared_in": "package.json#scripts.test"}]}
    selected = dynamic.preselected(dynamic.offered(None, record))
    calls = []
    with mock.patch.object(app, "observe", explorer(calls)):
        app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "snapshot", tmp_path / "runs", picked=selected)
    assert calls[0]["apps"][0]["verify"][0]["argv"] == ["node", "--test"]


def test_the_step_explores_keeps_the_pages_and_reuses_them_while_the_snapshot_and_the_plan_stay(tmp_path):
    from daodan.core import observed_entries
    record = {"starts": [start(".", "dev")], "builds": []}
    manifest, calls = tmp_path / "manifest.sqlite", []
    with mock.patch.object(app, "observe", explorer(calls)):
        first = app.explore(manifest, tmp_path, record, "digest-1", tmp_path / "runs")
        again = app.explore(manifest, tmp_path, record, "digest-1", tmp_path / "runs")
        later = app.explore(manifest, tmp_path, record, "digest-2", tmp_path / "runs")
    assert (first["state"], first["kept"], first.get("reused")) == ("ran", 1, None) and len(calls) == 2
    assert again["reused"] is True and [gap["kind"] for gap in again["gaps"]] == ["explore_cap"]  # the gaps are said again
    assert later.get("reused") is None and (tmp_path / observed_entries.FILE).is_file()
    assert calls[0]["explore"] is True


@pytest.mark.parametrize("change", ["observer", "implementation", "adapter_digest", "options_digest"])
def test_exploration_reuses_only_the_same_observer_and_graph(tmp_path, monkeypatch, change):
    from daodan.core.dynamic import execution_cache, javascript

    calls = []
    monkeypatch.setattr(app, "observe", explorer(calls))
    graphs = {"javascript": {"engine": "test", "state": "fresh", "adapter_digest": "1", "options_digest": "a"}}
    record = {"starts": [start(".", "dev")], "builds": []}

    def explore():
        return app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "snapshot", tmp_path / "runs", graphs=graphs)

    assert explore()["kept"] == 1
    graphs["javascript"]["coverage"] = {"observed": {"edges": 1}}
    assert explore()["reused"]
    if change == "observer":
        monkeypatch.setattr(javascript, "VERSION", "changed")
    elif change == "implementation":
        monkeypatch.setattr(execution_cache, "recorder_fingerprint", lambda module: "changed")
    else:
        graphs["javascript"][change] = "changed"
    assert not explore().get("reused") and len(calls) == 2
    assert explore()["reused"]


def test_a_later_run_that_explores_fewer_folders_keeps_what_the_earlier_one_saw_in_the_others(tmp_path):
    """The pages are kept per folder: a run that picks one folder replaces its pages alone, the other folder's stay
    while the snapshot does; on another snapshot only what this run saw is kept."""
    from daodan.core import observed_entries
    record = {"starts": [start("web", "dev"), start("api", "dev")], "builds": []}
    manifest, calls = tmp_path / "manifest.sqlite", []

    def observe(project, planned, out_dir, engine=None):
        calls.append([one["root"] for one in planned["apps"]])
        back = Path(out_dir) / Path(app.OUT).name
        back.mkdir(parents=True, exist_ok=True)
        for number, one in enumerate(planned["apps"]):
            pages = [{"url": f"http://localhost/{one['root']}/{len(calls)}", "controls": []}]
            (back / f"explore-{number}.json").write_text(json.dumps({"pages": pages}), encoding="utf-8")
        return {"state": "ran", "apps": [{"state": "ready"} for _ in planned["apps"]], "gaps": []}

    def kept() -> dict:
        held = json.loads((tmp_path / observed_entries.FILE).read_text(encoding="utf-8"))["apps"]
        return {one["root"]: one["pages"][0]["url"] for one in held}
    api = [one for one in dynamic.offered(None, record) if one["root"] == "api"]
    with mock.patch.object(app, "observe", observe):
        app.explore(manifest, tmp_path, record, "digest-1", tmp_path / "runs")
        assert kept() == {"api": "http://localhost/api/1", "web": "http://localhost/web/1"}
        fewer = app.explore(manifest, tmp_path, record, "digest-1", tmp_path / "runs", picked=api)
        assert fewer["kept"] == 1 and calls[1:] == [["api"]]
        assert kept() == {"api": "http://localhost/api/2", "web": "http://localhost/web/1"}
        app.explore(manifest, tmp_path, record, "digest-2", tmp_path / "runs", picked=api)
        assert kept() == {"api": "http://localhost/api/3"}


def test_a_run_that_asked_for_hosts_nobody_answered_is_not_kept_so_the_next_analysis_runs_again(tmp_path):
    """The gap's remedy is to answer in the app and analyze again: the same snapshot and plan run again, not the run
    that went without the hosts."""
    record = {"starts": [start(".", "dev")], "builds": []}
    calls = []
    asking = explorer(calls)

    def observe(project, planned, out_dir, engine=None):
        seen = asking(project, planned, out_dir, engine)
        return {**seen, "gaps": [{"kind": "approval_required", "hosts": ["storage.googleapis.com"], "detail": "ask"}]}
    with mock.patch.object(app, "observe", observe):
        first = app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "digest-1", tmp_path / "runs")
        again = app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "digest-1", tmp_path / "runs")
    assert len(calls) == 2 and first.get("reused") is None and again.get("reused") is None


@pytest.mark.parametrize("kind", ["service_unavailable", "ci_step_failed", "ci_step_not_run"])
def test_a_run_without_a_service_or_a_step_of_the_ci_is_not_kept_so_the_next_analysis_runs_again(tmp_path, kind):
    """The owner's decision (28 November 2026, T3.B.36): the rule of the observers' runs (`execution_cache.reusable`),
    for a service that did not start and a step of the CI that failed or did not run in the app's run."""
    record = {"starts": [start(".", "dev")], "builds": []}
    calls = []
    exploring = explorer(calls)

    def observe(project, planned, out_dir, engine=None):
        seen = exploring(project, planned, out_dir, engine)
        return {**seen, "gaps": [{"kind": kind, "path": "ci.yml#jobs.test", "detail": "the app ran without it"}]}
    with mock.patch.object(app, "observe", observe):
        first = app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "digest-1", tmp_path / "runs")
        again = app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "digest-1", tmp_path / "runs")
    assert len(calls) == 2 and first.get("reused") is None and again.get("reused") is None


def test_a_run_kept_for_reuse_is_made_again_when_the_person_changes_the_memory_of_the_project(tmp_path, monkeypatch):
    """The memory is in the key of the kept run: what was killed at one limit is tried again at another."""
    from daodan.core import commands
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    record = {"starts": [start(".", "dev")], "builds": []}
    manifest, calls = tmp_path / "manifest.sqlite", []
    with mock.patch.object(app, "observe", explorer(calls)):
        app.explore(manifest, tmp_path, record, "digest-1", tmp_path / "runs")
        commands.set_memory_gb(str(tmp_path), 8)
        raised = app.explore(manifest, tmp_path, record, "digest-1", tmp_path / "runs")
        again = app.explore(manifest, tmp_path, record, "digest-1", tmp_path / "runs")
    assert len(calls) == 2 and raised.get("reused") is None and again["reused"] is True


def test_a_step_of_the_ci_the_plan_does_not_run_keeps_the_run_for_reuse(tmp_path):
    """A step Daodan does not run (an action) is a gap of the plan, which `observe` says among the run's: the same
    plan says it again, so the run is kept."""
    record = {"starts": [start(".", "dev")], "builds": [], "tests": CI_TESTS[:1], "ci_steps": [
        {"declared_in": "ci.yml#jobs.test.steps.1", "tests": "package.json#scripts.test", "name": "Cache",
         "cause": "it uses actions/cache@v4: Daodan runs no action"}]}
    calls = []
    exploring = explorer(calls)

    def observe(project, planned, out_dir, engine=None):  # as `app.observe`: the plan's gaps first
        seen = exploring(project, planned, out_dir, engine)
        return {**seen, "gaps": [*planned["gaps"], *seen["gaps"]]}
    with mock.patch.object(app, "observe", observe):
        app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "digest-1", tmp_path / "runs")
        again = app.explore(tmp_path / "manifest.sqlite", tmp_path, record, "digest-1", tmp_path / "runs")
    assert [gap["kind"] for gap in calls[0]["gaps"]] == ["ci_step_not_run"]
    assert len(calls) == 1 and again["reused"] is True


def test_a_project_with_no_app_to_start_runs_nothing_and_leaves_no_pages(tmp_path):
    with mock.patch.object(container, "run_in_container", side_effect=AssertionError("no container")):
        seen = app.explore(tmp_path / "manifest.sqlite", tmp_path, {"starts": [], "builds": []}, "d", tmp_path / "runs")
    assert seen["state"] == "ran" and seen["kept"] == 0 and [g["kind"] for g in seen["gaps"]] == ["no_start_command"]
    assert not (tmp_path / "observed-controls.json").exists()


def test_the_step_takes_the_modules_of_the_stack_record_beside_the_manifest(tmp_path):
    from daodan.core import technologies
    ident, surface = surfaced(deferred=True)
    manifest = tmp_path / "manifest.sqlite"
    technologies.path(manifest).write_text(json.dumps({"schema": technologies.SCHEMA, "technologies": [],
                                                       "units": [module("mobile", ident)]}), encoding="utf-8")
    with mock.patch.object(container, "run_in_container", side_effect=AssertionError("no container")):
        seen = app.explore(manifest, tmp_path, {"starts": [], "builds": []}, "d", tmp_path / "runs")
    assert [g["kind"] for g in seen["gaps"]] == ["no_start_command", f"ui_execution_deferred:{surface}"]


# --- the example `.env` files the project publishes are the app's test values --------------------------------------

def test_a_star_exports_every_variable_of_an_example_file_and_a_name_only_its_own():
    values = {"web/.env.example": {"A": "1", "B": "2"}, "other/.env": {"C": "3", "D": "4"}}
    assert container.exported([("*", "web/.env.example"), ("C", "other/.env")], values) == {
        "A": "1", "B": "2", "C": "3"}
    assert container.exported([("*", "none/.env.example")], values) == {}


def tracked_project(tmp_path, files: dict) -> Path:
    import subprocess
    project = write(tmp_path / "proj", files)
    for command in (["init", "-q"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x"]):
        subprocess.run(["git", *command], cwd=project, check=True)
    return project


def test_the_app_gets_the_values_of_the_example_env_files_git_tracks_in_its_own_folder(tmp_path):
    project = tracked_project(tmp_path, {
        "package.json": "{}", ".env.example": "ROOT=1\n", "web/package.json": "{}", "web/.env.example": "VITE_KEY=test\n",
        "web/.env.development": "SECRET=real\n", "web/.env.local.sample": "SAMPLE=1\n", "api/.env.example": "API=1\n"})
    played = Played({"app-0.json": result()}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    planned = app.plan({"starts": [start("web", "dev")]}, project=project)
    compose = container.dotenv_program(container._platform())  # only the application's tool downloads are mocked
    with mock.patch.object(container, "run_in_container", played), \
            mock.patch.object(container, "free_memory", return_value=64 * 2**30), \
            mock.patch.object(container, "dotenv_program", return_value=compose), \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        app.observe(project, planned, tmp_path / "runs")
    assert played.given["dotenv_env"] == [("*", "web/.env.example"), ("*", "web/.env.local.sample")]  # never `.env.development`


def test_a_project_outside_git_gets_none(tmp_path):
    write(tmp_path, {".env.example": "PORT=1\n"})
    assert app.plan({"starts": [start(".", "dev")]}, project=tmp_path)["beside"]["dotenv_env"] == []


def test_selected_file_and_user_values_are_separate_for_each_start_and_never_given_to_builds(tmp_path, monkeypatch):
    from daodan.core import commands
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    roots = ("api", "web")
    project = tracked_project(tmp_path, {f"{root}/.env": f"URL=private-{root}\n" for root in roots})
    record = {"starts": [start(root, "start", needs_build=True) for root in roots],
              "builds": [build(root) for root in roots]}
    commands.set_env_values(str(project), [{"kind": "starts", "root": root, "values": {"URL": f"override-{root}"}}
                                           for root in roots])
    choices = commands.choose(str(project), [
        {"kind": "starts", "root": one["root"], "source": "project", "declared_in": one["declared_in"],
         "env": {"URL": "user"}, "file_env": {one["root"] + "/.env": ["URL"]}} for one in record["starts"]])
    assert choices == commands.chosen(str(project))
    planned = app.plan(record, project=project, choices=choices, verify=True)
    assert "private-" not in json.dumps(planned) and "override-" not in json.dumps(planned)
    with mock.patch.object(container, "run_in_container", return_value={"state": "done"}) as run, \
            mock.patch.object(container, "free_memory", return_value=64 * 2**30), \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        app.observe(project, planned, tmp_path / "runs")
    assert run.call_count == 2
    for call, root in zip(run.call_args_list, roots):
        assert call.kwargs["file_env"] == {root + "/.env": ["URL"]}
        assert call.kwargs["secret_env"] == {"URL": f"override-{root}"}
        assert "npm run build" in call.kwargs["before_start"][-1]
        assert "npm run build" not in call.args[1][-1] and "app.cjs" in call.args[1][-1]
        assert "app.cjs" not in call.kwargs["before_start"][-1]


def test_selected_file_choice_rejects_wildcards_and_non_environment_files(tmp_path):
    from daodan.core import commands
    for files in ({"../outside.env": ["URL"]}, {"package.json": ["URL"]}, {".env": ["*"]}, {".env": "URL"}):
        with pytest.raises(ValueError):
            commands._choice(str(tmp_path), {"kind": "starts", "root": ".", "file_env": files})


def test_selected_file_only_survives_the_command_plan_without_a_process_default(tmp_path):
    from daodan.core.pipeline import plan

    choice = {"kind": "starts", "root": ".", "source": "project", "declared_in": "package.json#scripts.start",
              "file_env": {".env": ["URL"]}}
    shown = plan._listed([{**choice, "chosen": True}], [choice],
                         {"record": {}, "user_values": {}, "project": None, "tracked": {}, "examples": {}, "gaps": []})
    bundle, = shown["variables"]
    context = dynamic.resolve_env(bundle, {})
    assert context["file_env"] == {".env": ["URL"]}
    assert not context["dotenv_env"] and not context["secret_env"] and not context["env"]
    assert dynamic._env_cache_token(**context) != dynamic._env_cache_token(**{**context, "file_env": None})
    wrong = {**choice, "argv": ["npm", "run", "another"]}
    planned = app.plan({"starts": [start(".", "start")]}, project=tmp_path, choices=[wrong])
    with mock.patch.object(container, "run_in_container", side_effect=AssertionError("not authorised")):
        assert app.observe(tmp_path, planned, tmp_path / "out")["state"] == "gap"


def test_private_choice_for_a_suite_blocks_a_shared_pre_start_verification(tmp_path):
    suite = {"runner": "jest", "root": ".", "argv": ["npm", "test"], "declared_in": "package.json#scripts.test"}
    record = {"starts": [start(".", "start")], "tests": [suite]}
    choice = {**suite, "kind": "tests", "source": "project", "file_env": {".env": ["DB"]}}
    planned = app.plan(record, project=tmp_path, choices=[choice], verify=True)
    assert planned["apps"][0]["verify"]
    with mock.patch.object(container, "run_in_container", return_value={"state": "done"}) as run, \
            mock.patch.object(container, "free_memory", return_value=64 * 2**30), \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        seen = app.observe(tmp_path, planned, tmp_path / "out")
    assert seen["state"] == "gap" and "verification" in seen["cause"]
    run.assert_not_called()
    blocked, other = recipe.Needs(record, tmp_path, [choice]).together(
        [*planned["apps"], start("web", "start")])["per_app"]
    assert "verification" in blocked["unavailable"] and "unavailable" not in other


@pytest.mark.parametrize("profile", ["ci", "example"])
def test_selected_file_suppresses_only_implicit_process_defaults_for_that_key(tmp_path, profile):
    project = tracked_project(tmp_path, {".env.example": "URL=example-default\nLABEL=public-label\n",
                                         ".env": "URL=private-url\n"})
    record = {"services": [{**POSTGRES, "job_env": {"URL": "ci-default", "LABEL": "ci-label"}}]}
    choice = {"file_env": {".env": ["URL"]}, "env_profile": profile}

    def resolved(options):
        return dynamic.resolve_env(dynamic.variables_of(record, project, "starts", ".", choice=options), record)

    result = resolved(choice)
    if profile == "example":
        assert result["dotenv_env"] == [("LABEL", ".env.example")]
    else:
        assert result["env"] == {"LABEL": "ci-label"}
    assert result["file_env"] == {".env": ["URL"]}
    explicit = resolved({**choice, "env": {"URL": "example:.env.example"}})
    assert explicit["dotenv_env"] == [("*" if profile == "example" else "URL", ".env.example")]


def test_explored_node_and_python_apps_carry_their_interval_recorders_without_affecting_pilots():
    """`T3.B.17`: explored Node and Python web apps pass their recorder in `DAODAN_APP_ENV`, while desktop pilots and Bun do not."""
    py_start = {"root": "api", "mode": "start", "runner": "uvicorn", "argv": ["uvicorn", "app.main:app"],
                "port": 8000, "needs_build": False, "declared_in": "api/pyproject.toml#project.scripts.api", "family": "python"}
    bun_start = {"root": "edge", "mode": "dev", "runner": "bun", "argv": ["bun", "run", "dev"],
                 "port": 3001, "needs_build": False, "declared_in": "edge/package.json#scripts.dev", "family": "node"}
    planned = {"apps": [start("web", "dev", port=3000), py_start, bun_start, ELECTRON],
               "gaps": [], "roots": ["web"], "toolchains": [], "explore": True}
    prepare, execute = app.scripts(planned, [])
    assert f"@babel/core@{app.javascript.BABEL}" in prepare
    assert f"{app.python_tests.RECORDER.name} site {app.PY_SITE}" in execute
    lines = [line for line in execute.splitlines() if "explore.cjs" in line]
    web_line, py_line, bun_line, desk_line = lines
    assert "DAODAN_APP_ENV=" in web_line and "javascript_record.js" in web_line and "DYN_INTERVAL_DIR" in web_line
    assert "DAODAN_APP_ENV=" in py_line and app.PY_SITE in py_line and "DYN_INTERVAL_DIR" in py_line
    assert "DAODAN_APP_ENV=" not in bun_line and "DAODAN_APP_ENV=" not in desk_line


def test_ci_profile_wins_over_example_env_and_user_choice_overrides_profile_or_single_variables(tmp_path, monkeypatch):
    """`T3.B.35`: when both CI and `.env.example` define `DATABASE_URL`, CI wins by default (`.env.example` placeholder
    does not clobber CI). Switching to `example`, overriding a single variable, enabling an other-folder CI pre-step or
    supplying a local user secret (kept out of `.daodan` and hashed in cache keys) all take effect cleanly."""
    from daodan.core import commands
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    project = tracked_project(tmp_path, {
        "package.json": '{"scripts":{"start":"node server.js"}}\n',
        ".env.example": "DATABASE_URL=postgres://placeholder.invalid/wrong\nAPP_LABEL=from-example\n",
        "backend/test.py": "def test_ok(): pass\n",
    })
    record = {
        "starts": [start(".", "start")],
        "tests": [
            {"root": ".", "runner": "node:test", "declared_in": "package.json#scripts.test"},
            {"root": "backend", "runner": "pytest", "declared_in": "backend/pyproject.toml#pytest"},
        ],
        "services": [POSTGRES],
        "ci_steps": [
            {"declared_in": "ci.yml#jobs.test.steps.2", "tests": "package.json#scripts.test",
             "name": "Seed root", "cwd": ".", "run": "node db/seed.js"},
            {"declared_in": "ci.yml#jobs.backend.steps.1", "tests": "backend/pyproject.toml#pytest",
             "name": "Seed backend", "cwd": "backend", "run": "python seed.py"},
            {"declared_in": "ci.yml#jobs.backend.steps.2", "tests": "backend/pyproject.toml#pytest",
             "test": True, "env": {"BACKEND_ONLY": "from-backend-ci"}},
        ],
    }
    # 1. Default (CI profile): CI's DATABASE_URL wins; `.env.example` placeholder is NOT exported; backend CI is not preselected.
    planned_ci = app.plan(record, project=project)
    assert planned_ci["beside"]["env"] == {"DATABASE_URL": "postgres://localhost:5432/shelf"}
    assert planned_ci["beside"]["dotenv_env"] == []
    assert [s["declared_in"] for s in planned_ci["beside"]["steps"]] == ["ci.yml#jobs.test.steps.2"]

    # 2. Switch profile to `example`: `.env.example` runs as `("*", ".env.example")` and CI DATABASE_URL is omitted.
    choices_ex = [{"kind": "starts", "root": ".", "runner": None, "source": "project",
                   "declared_in": "package.json#scripts.start", "argv": None, "env_profile": "example"}]
    planned_ex = app.plan(record, project=project, choices=choices_ex)
    assert planned_ex["beside"]["env"] == {}
    assert planned_ex["beside"]["dotenv_env"] == [("*", ".env.example")]

    # 3. Per-variable choice: CI DATABASE_URL + example APP_LABEL + other-folder BACKEND_ONLY + local user secret + backend step.
    proj_key = str(project.resolve())
    commands.set_env_values(proj_key, [{"kind": "starts", "root": ".", "runner": None,
                                        "values": {"API_TOKEN": "user-secret-9876"}}])
    choices_mix = [{"kind": "starts", "root": ".", "runner": None, "source": "project",
                    "declared_in": "package.json#scripts.start", "argv": None, "env_profile": "ci",
                    "env": {"APP_LABEL": "example:.env.example", "BACKEND_ONLY": "ci:ci.yml#jobs.backend.steps.2",
                            "API_TOKEN": "user"},
                    "ci_steps": ["ci.yml#jobs.test.steps.2", "ci.yml#jobs.backend.steps.1"]}]
    planned_mix = app.plan(record, project=project, choices=choices_mix)
    assert planned_mix["beside"]["env"] == {"DATABASE_URL": "postgres://localhost:5432/shelf",
                                            "BACKEND_ONLY": "from-backend-ci"}
    assert planned_mix["beside"]["dotenv_env"] == [("APP_LABEL", ".env.example")]
    assert planned_mix["beside"]["user_vars"] == [(".", "API_TOKEN")]
    assert "user-secret-9876" not in json.dumps(planned_mix)
    assert [s["declared_in"] for s in planned_mix["beside"]["steps"]] == [
        "ci.yml#jobs.backend.steps.1", "ci.yml#jobs.test.steps.2"]

    # observe() passes resolved secret_env and dotenv_env cleanly to container.run_in_container.
    played = Played({"app-0.json": result()}, {"execute.log": "DAODAN-APP 0 exit 0 4\n"})
    with mock.patch.object(container, "run_in_container", played), \
            mock.patch.object(container, "free_memory", return_value=64 * 2**30), \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        app.observe(project, planned_mix, tmp_path / "runs")
    assert played.given["dotenv_env"] == [("APP_LABEL", ".env.example")]
    assert played.given["secret_env"] == {"API_TOKEN": "user-secret-9876"}


# --- T3.B.25: app started from its image (BuildKit + pod) -----------------------------------------------------

def image_start(root: str = ".", service: str | None = "api", port: int | None = 8000,
                dockerfile: str = "Dockerfile", siblings: list[dict] | None = None,
                env: dict[str, str] | None = None) -> dict:
    decl = f"docker-compose.yml#services.{service}" if service else (dockerfile if root == "." else f"{root}/{dockerfile}")
    img = {"dockerfile": dockerfile if root == "." else f"{root}/{dockerfile}", "context": root, "args": {},
           **({"compose_service": service, "compose_file": "docker-compose.yml"} if service else {}),
           **({"env": env} if env else {}),
           **({"services": siblings} if siblings else {})}
    return {"root": root, "mode": "image", "runner": "docker", "argv": None, "declared_in": decl, "port": port,
            "needs_build": False, "image": img}


def test_image_starts_rank_after_native_starts_and_prefer_compose_with_port():
    """`T3.B.25`: a native project start stays preselected when present; alone in a folder an image start is
    preselected, with Compose + port preferred over worker without port and standalone Dockerfile."""
    api = image_start(".", service="api", port=8000)
    worker = image_start(".", service="worker", port=None)
    alone = image_start(".", service=None, port=8000)
    assert app.chosen({"starts": [worker, alone, api]})["."]["declared_in"] == "docker-compose.yml#services.api"
    assert dynamic.preselected(dynamic.offered(None, {"starts": [worker, alone, api]}))[0]["declared_in"] == (
        "docker-compose.yml#services.api")
    # Native script (`dev` or `run`) beats `image` in the same folder
    for native in (start(".", "dev"), GO, CARGO):
        rec = {"starts": [api, {**native, "root": "."}]}
        assert app.chosen(rec)["."]["declared_in"] == native["declared_in"]
        assert dynamic.preselected(dynamic.offered(None, rec))[0]["declared_in"] == native["declared_in"]


@pytest.mark.parametrize("port", [8000, None])
def test_an_app_that_is_also_a_dependency_runs_just_once_even_without_a_port(tmp_path, port):
    api = image_start("api", "api", port=port)
    api["image"]["healthcheck"] = {"test": ["CMD", "ping"]}
    dependency = {"name": "api", "image": "", "declared_in": "docker-compose.yml.services.api",
                  "build": api["image"], "healthcheck": api["image"]["healthcheck"]}
    web = image_start("web", "web", port=8080, siblings=[dependency])
    web["image"]["after"] = {"api": "service_healthy"}
    planned = {"apps": [web, api]}
    beside = dynamic.services({"services": [dependency]})
    images = []
    with mock.patch.object(container, "build_image", side_effect=[
            {"state": "built", "image": "local-web"}, {"state": "built", "image": "local-api"}]) as build:
        _, _, services, _, _, _ = runner_module._build_images(tmp_path, planned, tmp_path / "out", beside, None, images)
    assert len(services) == len(images) == build.call_count == 2
    web, api = sorted(services, key=lambda svc: svc["image"], reverse=True)
    assert web["after"] == {"api": "service_healthy"}
    assert api["aliases"] == ["api"] and "--health-cmd" in api["args"]
    assert api["image"] == "local-api" and api["local_image"]


def test_image_app_builds_starts_in_pod_with_siblings_and_cleans_up(tmp_path):
    """`T3.B.25`: `app.plan` gives an image start `family == 'image'` without project restores; `app.observe` builds
    it via `container.build_image`, places Compose siblings + local image in the pod, runs `--pod` exploration, and
    removes the temporary built image in `finally`."""
    siblings = [
        {"name": "db", "image": "postgres:16", "declared_in": "docker-compose.yml.services.db", "host": "db",
         "aliases": ["db"], "wait": "ports", "env": {"POSTGRES_PASSWORD": "orders"}},
        {"name": "cache", "image": "redis:7", "declared_in": "docker-compose.yml.services.cache", "host": "cache",
         "aliases": ["cache"], "wait": "ports"},
    ]
    entry = image_start(".", service="api", port=None, siblings=siblings,
                        env={"DATABASE_URL": "postgresql+psycopg://orders:orders@db:5432/orders"})
    planned = app.plan({"starts": [entry]}, explore=True)
    assert planned["gaps"] == [] and planned["roots"] == []
    assert planned["apps"][0]["family"] == "image"

    project = write(tmp_path / "proj", {"Dockerfile": "FROM python:3.12-slim\nEXPOSE 8000\n"})
    seen_services: list[dict] = []
    removed: list[tuple] = []
    fake_eng = container.Engine("fake", ("fake",))

    def fake_run(proj, cmd, **kwargs):
        beside_ctx = container.BESIDE.get()
        seen_services.extend(beside_ctx[0])
        beside_ctx[3].services.extend([{"name": s["name"], "image": s["image"], "outcome": "ready"} for s in beside_ctx[0]])
        out_dir = Path(kwargs["out_dir"])
        (out_dir / "out").mkdir(parents=True, exist_ok=True)
        (out_dir / "out" / "app-0.json").write_text(result(port=8000), encoding="utf-8")
        (out_dir / "out" / "explore-0.json").write_text(
            json.dumps({"origin": "http://localhost:8000", "pages": [], "totals": {"pages": 1, "controls": 0, "pressed": 0, "skipped": 0, "failed": 0}, "gaps": []}),
            encoding="utf-8",
        )
        (out_dir / "execute.log").write_text("DAODAN-APP 0 exit 0 3\n", encoding="utf-8")
        return {"state": "done", "exit_code": 0, "outputs": [], "gaps": []}

    with mock.patch.object(container, "build_image", return_value={
        "state": "built", "image": "daodan-app-0123456789ab", "exposed_ports": [8000],
        "registry_entry": str(tmp_path / "reg.json"), "gaps": [],
    }) as build_mock, \
            mock.patch.object(container, "remove_image", side_effect=lambda e, tag, reg: removed.append((tag, reg))), \
            mock.patch.object(container, "run_in_container", side_effect=fake_run) as run_mock, \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        out = app.observe(project, planned, tmp_path / "runs", engine=fake_eng)

    assert out["state"] == "ran"
    assert [g["kind"] for g in out["gaps"]] == [app.FRONTIERS_GAP] and out["gaps"][0]["services"] == ["cache", "db"]
    assert out["apps"][0]["state"] == "ready" and out["apps"][0]["port"] == 8000
    assert build_mock.call_count == 1
    assert "--pod" in run_mock.call_args.args[1][2]  # app.cjs probes already-running pod container
    by_name = {s["name"]: s for s in seen_services}
    assert set(by_name) == {"db", "cache", "daodan-app-0"}
    assert by_name["daodan-app-0"]["local_image"] is True and by_name["daodan-app-0"]["proxied"] is True
    assert by_name["daodan-app-0"]["ports"] == ["8000"]
    assert by_name["daodan-app-0"]["after"] == {"db": "service_healthy", "cache": "service_healthy"}
    assert by_name["daodan-app-0"]["env"]["DATABASE_URL"].startswith("postgresql")
    assert removed == [("daodan-app-0123456789ab", str(tmp_path / "reg.json"))]


def test_an_image_start_that_does_not_answer_says_what_its_program_printed(tmp_path):
    project = write(tmp_path / "proj", {"Dockerfile": "FROM python:3.12-slim\n"})
    planned = app.plan({"starts": [image_start(".", service="web", port=8080)]}, explore=True)
    given = {}

    def fake_run(proj, cmd, **kwargs):
        beside_ctx = container.BESIDE.get()
        beside_ctx[3].services.extend([{"name": s["name"], "image": s["image"], "outcome": "ready"} for s in beside_ctx[0]])
        out_dir = Path(kwargs["out_dir"])
        (out_dir / "out").mkdir(parents=True, exist_ok=True)
        if given["state"]:
            (out_dir / "out" / "app-0.json").write_text(result(state=given["state"], port=8080, tail=""), encoding="utf-8")
        (out_dir / "execute.log").write_text("DAODAN-APP 0 exit 0 3\n", encoding="utf-8")
        given.update(ports=kwargs["shown_ports"], silent=kwargs["unanswered"]())
        return {"state": "done", "exit_code": 0, "outputs": [], "gaps": [],
                "service_logs": {name: "no credentials | Worker failed to boot." for name in given["silent"]}}

    def played(state):
        given["state"] = state
        with mock.patch.object(container, "build_image", return_value={
                "state": "built", "image": "daodan-app-0123456789ab", "exposed_ports": [], "registry_entry": "x", "gaps": []}), \
                mock.patch.object(container, "remove_image"), \
                mock.patch.object(container, "run_in_container", side_effect=fake_run), \
                mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
            return app.observe(project, planned, tmp_path / "runs", engine=container.Engine("fake", ("fake",)))

    [gap] = [gap for gap in played("not_ready")["gaps"] if gap["kind"] == "not_ready"]
    assert given["silent"] == ["daodan-app-0"] and given["ports"] == (8080,)
    assert gap["detail"].endswith("readiness check failed on port 8080 after 90 s: no credentials | Worker failed to boot.")
    assert played("ready")["apps"][0]["state"] == "ready" and given["silent"] == []
    played(None)  # its driver wrote nothing: whether it answered is not known
    assert given["silent"] == []


def test_image_app_emits_image_build_failed_image_port_missing_and_approval_required(tmp_path):
    """`T3.B.25` gaps: failing Dockerfile emits `image_build_failed` with file and line; missing port emits
    `image_port_missing` and removes the built image; pending registry host emits `approval_required` without
    blaming the Dockerfile."""
    project = write(tmp_path / "proj", {"Dockerfile": "FROM alpine:3.21\n"})
    fake_eng = container.Engine("fake", ("fake",))

    # 1. Build failure -> `image_build_failed` with line number; no Playwright container starts
    planned = app.plan({"starts": [image_start(".", service="api", port=3000)]}, explore=True)
    with mock.patch.object(container, "build_image", return_value={
        "state": "failed", "dockerfile": "Dockerfile", "line": 4, "cause": '"/package-lock.json": not found', "gaps": [],
    }), mock.patch.object(container, "run_in_container") as run_mock:
        out = app.observe(project, planned, tmp_path / "runs1", engine=fake_eng)
    assert out["state"] == "ran" and out["apps"][0]["state"] == "not_started"
    assert run_mock.call_count == 0
    assert out["gaps"] == [{"kind": "image_build_failed", "path": "Dockerfile", "line": 4, "root": ".",
                            "detail": 'Dockerfile:4: image build failed: "/package-lock.json": not found'}]

    # 2. Built image with no Compose port and no EXPOSE -> `image_port_missing`, built image cleaned up
    planned_noport = app.plan({"starts": [image_start(".", service=None, port=None)]}, explore=True)
    removed = []
    with mock.patch.object(container, "build_image", return_value={
        "state": "built", "image": "daodan-app-abcdef012345", "exposed_ports": [],
        "registry_entry": str(tmp_path / "r2.json"), "gaps": [],
    }), mock.patch.object(container, "remove_image", side_effect=lambda e, t, r: removed.append(t)), \
            mock.patch.object(container, "run_in_container") as run_mock:
        out2 = app.observe(project, planned_noport, tmp_path / "runs2", engine=fake_eng)
    assert out2["apps"][0]["state"] == "not_started" and run_mock.call_count == 0
    assert [g["kind"] for g in out2["gaps"]] == ["image_port_missing"]
    assert removed == ["daodan-app-abcdef012345"]

    # 3. Pending registry host refusal -> `approval_required`, NOT `image_build_failed`
    with mock.patch.object(container, "build_image", return_value={
        "state": "failed", "dockerfile": "Dockerfile", "line": None, "cause": "403 Forbidden",
        "asked": [{"host": "registry-1.docker.io", "port": "443"}],
        "gaps": [{"kind": "approval_required", "hosts": ["registry-1.docker.io"], "detail": "approve registry"}],
    }), mock.patch.object(container, "run_in_container") as run_mock:
        out3 = app.observe(project, planned, tmp_path / "runs3", engine=fake_eng)
    assert [g["kind"] for g in out3["gaps"]] == ["approval_required"] and run_mock.call_count == 0


def test_an_image_whose_module_has_tests_starts_without_them_and_is_not_verified(tmp_path):
    """The image runs no test of its module (healthchecks: a test the model adds to the folder of the Compose image).
    The start is tried all the same; the tests are `not_run` and the module `not_verified`, with the gap that says
    why."""
    suite = {"path": ".github/workflows/tests.yml#jobs.test.steps.6", "argv": ["python", "manage.py", "test"]}
    planned = app.plan({"starts": [image_start(".", service="web", port=8000)]}, explore=True)
    planned["apps"][0] = {**planned["apps"][0], "verify": [suite]}
    project = write(tmp_path / "proj", {"Dockerfile": "FROM python:3.12-slim\nEXPOSE 8000\n"})

    def fake_run(proj, cmd, **kwargs):
        beside_ctx = container.BESIDE.get()
        beside_ctx[3].services.extend([{"name": s["name"], "image": s["image"], "outcome": "ready"} for s in beside_ctx[0]])
        out_dir = Path(kwargs["out_dir"])
        (out_dir / "out").mkdir(parents=True, exist_ok=True)
        (out_dir / "out" / "app-0.json").write_text(result(port=8000), encoding="utf-8")
        (out_dir / "execute.log").write_text("DAODAN-APP 0 exit 0 3\n", encoding="utf-8")
        return {"state": "done", "exit_code": 0, "outputs": [], "gaps": []}

    with mock.patch.object(container, "build_image", return_value={
        "state": "built", "image": "daodan-app-0123456789ab", "exposed_ports": [8000],
        "registry_entry": str(tmp_path / "reg.json"), "gaps": [],
    }) as build_mock, mock.patch.object(container, "remove_image"), \
            mock.patch.object(container, "run_in_container", side_effect=fake_run) as run_mock, \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        out = app.observe(project, planned, tmp_path / "runs", engine=container.Engine("fake", ("fake",)))

    assert build_mock.call_count == 1 and run_mock.call_count == 1  # built and started, as with no test
    assert "manage.py" not in run_mock.call_args.args[1][2]  # its test is no line of the run: the image has no runner
    [one] = out["apps"]
    assert one["state"] == "not_verified" and one["port"] == 8000
    assert one["tests"] == [{"path": suite["path"], "state": "not_run"}]
    [gap] = [gap for gap in out["gaps"] if gap["kind"] == "module_tests_need_image_runner"]
    assert gap["path"] == "docker-compose.yml#services.web" and gap["detail"].endswith("it is started without them")
    assert [(voice["voice"], voice["state"]) for voice in one["voices"]] == [
        ("environment", "not_run"), ("test:0", "not_run"), ("start", "passed")]

def test_a_masked_reply_stays_unavailable_in_the_revealed_control(tmp_path):
    request = {"method": "GET", "url": "https://example.test/", "status": "[private: masked]"}
    menu = {"role": "button", "name": "Menu"}
    child = {"role": "button", "name": "Read", "requests": [request, {**request, "status": 200}]}
    page = {"url": "/", "controls": [{**menu, "revealed": [child]}]}
    (tmp_path / "explore-0.json").write_text(json.dumps({"pages": [page]}), encoding="utf-8")
    saved = app._exploration(tmp_path, 0)
    replies = saved["pages"][0]["controls"][0]["revealed"][0]["requests"]
    assert [r["status"] for r in replies] == ["withheld", 200]
    assert [gap["kind"] for gap in saved["gaps"]] == ["output_withheld"]


def test_playwright_verify_suite_prepares_browsers_and_activates_unambiguous_python_without_gating_node(tmp_path):
    from daodan.core.dynamic import javascript

    project = write(tmp_path / "paperless", {
        "pyproject.toml": '[build-system]\nrequires = ["setuptools"]\n[project]\nname = "paperless"\nversion = "1.0"\n',
        "uv.lock": "version = 1\n",
        "src-ui/package.json": json.dumps({
            "name": "paperless-ui",
            "scripts": {"start": "ng serve", "e2e": "playwright test --project=chromium"},
        }),
        "src-ui/pnpm-lock.yaml": "lockfileVersion: '9.0'\n",
    })
    record = {
        "units": [
            {"root": ".", "kind": "python-project", "name": "paperless"},
            {"root": "src-ui", "kind": "npm-package", "name": "paperless-ui"},
        ],
        "starts": [start("src-ui", "start", runner="pnpm", port=4200)],
        "tests": [{"root": "src-ui", "runner": "playwright", "declared_in": "src-ui/package.json#scripts.e2e"}],
    }
    planned = app.plan(record, project=project, verify=True, explore=False)
    [ui_app] = planned["apps"]
    assert ui_app["verify"][0]["browser_args"] == ["--project", "chromium"]

    captured = {}

    def fake_run(_proj, cmd, **kwargs):
        captured["execute"] = cmd[2]
        captured["prepare"] = kwargs["prepare"][2]
        captured["keep_root"] = kwargs["keep_root"]
        captured["registries"] = kwargs["registries"]
        captured["inputs"] = kwargs["inputs"]()
        out_dir = Path(kwargs["out_dir"])
        (out_dir / "out").mkdir(parents=True, exist_ok=True)
        (out_dir / "out" / "app-0.json").write_text(result(port=4200), encoding="utf-8")
        (out_dir / "execute.log").write_text(
            "DAODAN-ENVIRONMENT 0 passed\nDAODAN-MODULE 0 test 0\nDAODAN-MODULE 0 test 0 0\n"
            "DAODAN-MODULE 0 start -\nDAODAN-APP 0 exit 0 3\n",
            encoding="utf-8",
        )
        return {"state": "done", "exit_code": 0, "outputs": [], "gaps": []}

    with mock.patch.object(container, "run_in_container", side_effect=fake_run), \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        seen = app.observe(project, planned, tmp_path / "runs", engine=container.Engine("fake", ("fake",)))

    assert seen["apps"][0]["state"] == "ready"
    assert seen["apps"][0]["tests"] == [{"path": "src-ui/package.json#scripts.e2e", "state": "passed", "exit": 0}]
    assert captured["keep_root"] is True
    assert set(javascript.BROWSER_HOSTS) <= set(captured["registries"])
    assert f"{app.IN}/{javascript.PLAYWRIGHT_PREPARE.name}" in captured["inputs"]
    assert f"{app.IN}/{javascript.PLAYWRIGHT_PREPARE.name}" in captured["prepare"]
    assert "uv sync --locked" in captured["prepare"]
    assert captured["prepare"].index("uv sync --locked") < captured["prepare"].index(javascript.PLAYWRIGHT_PREPARE.name)
    assert "export UV_PROJECT_ENVIRONMENT=" in captured["execute"]
    assert "if [ -f /work/uv.lock ]; then export UV_FROZEN=1; fi" in captured["execute"]
    assert "DAODAN-VERSION 0 python" not in captured["execute"]
    # Python failure markers never gate a Node module's own DAODAN-ENVIRONMENT check.
    assert preparation.python.plan(project, planned)["checks"] == {}

    # Sibling single unambiguous Python (`frontend` + `backend`) activates `backend`'s venv, whereas ambiguous
    # multi-Python (`svc-a` + `svc-b`) or pure-Node projects leave Python out.
    sibling = write(tmp_path / "fullstack", {
        "backend/pyproject.toml": '[project]\nname = "api"\nversion = "1.0"\n',
        "backend/uv.lock": "version = 1\n",
        "frontend/package.json": json.dumps({"name": "web", "scripts": {"dev": "vite", "e2e": "playwright test"}}),
    })
    sib_plan = app.plan({
        "units": [{"root": "frontend", "kind": "npm-package", "name": "web"}],
        "starts": [start("frontend", "dev", port=5173)],
        "tests": [{"root": "frontend", "runner": "playwright", "declared_in": "frontend/package.json#scripts.e2e"}],
    }, project=sibling, verify=True, explore=False)
    sib_py = preparation.python.plan(sibling, sib_plan)
    assert "if [ -f /work/backend/uv.lock ]; then export UV_FROZEN=1; fi" in sib_py["module_setup"]["frontend"]
    assert sib_py["checks"] == {}

    pure_node = write(tmp_path / "pure", {
        "package.json": json.dumps({"name": "web", "scripts": {"dev": "vite", "e2e": "playwright test"}}),
    })
    pure_plan = app.plan({
        "units": [{"root": ".", "kind": "npm-package", "name": "web"}],
        "starts": [start(".", "dev", port=5173)],
        "tests": [{"root": ".", "runner": "playwright", "declared_in": "package.json#scripts.e2e"}],
    }, project=pure_node, verify=True, explore=False)
    assert preparation.python.plan(pure_node, pure_plan) == {}

    ambiguous = write(tmp_path / "multi", {
        "svc-a/pyproject.toml": '[project]\nname = "a"\nversion = "1.0"\n',
        "svc-b/pyproject.toml": '[project]\nname = "b"\nversion = "1.0"\n',
        "frontend/package.json": json.dumps({"name": "web", "scripts": {"dev": "vite", "e2e": "playwright test"}}),
    })
    assert preparation.python.plan(ambiguous, sib_plan) == {}


def test_join_control_calls_filters_uncertain_and_unexecuted_externals_and_paths_walks_revealed(tmp_path):
    """Regression for A1 and A6:
    - `_join_control_calls` must not inject uncertain/dead-end edges or unexecuted static `external` edges into
      `control['joined']`, and must preserve `confidence` on kept edges;
    - `passive_run.Visits.paths` must include requests from nested `revealed` controls so ZAP keeps their alerts.
    """
    from daodan.core import code_graph, edge_store, snapshot
    from daodan.core.dynamic import passive_run

    project = write(tmp_path / "proj", {
        "app.py": (
            "def on_click(flag, ext):\n"
            "    helper()\n"
            "    if flag:\n"
            "        ext.send()\n\n"
            "def helper():\n"
            "    return 1\n"
        ),
    })
    manifest = tmp_path / "run" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    out = edge_store.default_edge_store(manifest)
    with code_graph.Snapshot(manifest) as snap:
        decls = dict(snap.connection.execute("SELECT name, id FROM sem_declarations WHERE file='app.py'"))
        refs = {
            last_name: (ref_id, caller, l0, c0)
            for ref_id, caller, l0, c0, last_name in snap.connection.execute(
                "SELECT id, caller, l0, c0, last_name FROM sem_references WHERE kind='call' AND file='app.py'"
            )
        }
        helper_ref, helper_caller, h_l0, h_c0 = refs["helper"]
        ext_ref, ext_caller, e_l0, e_c0 = refs["send"]
        rows = [
            {"reference_id": helper_ref, "file": "app.py", "language": "python", "kind": "call",
             "caller": helper_caller, "l0": h_l0, "c0": h_c0, "verdict": "project-callable",
             "target_id": decls["helper"], "symbol": decls["helper"], "resolver": "stub@1",
             "confidence": "confirmed", "payload": {}},
            {"reference_id": helper_ref, "file": "app.py", "language": "python", "kind": "call",
             "caller": helper_caller, "l0": h_l0, "c0": h_c0, "verdict": "project-callable",
             "target_id": decls["on_click"], "symbol": decls["on_click"], "resolver": "stub@1",
             "confidence": "uncertain", "payload": {}},
            {"reference_id": ext_ref, "file": "app.py", "language": "python", "kind": "call",
             "caller": ext_caller, "l0": e_l0, "c0": e_c0, "verdict": "external",
             "target_id": None, "symbol": "scip-python python ext 1 ext/Client#send().", "resolver": "stub@1",
             "confidence": "confirmed", "payload": {}},
        ]
        cov = edge_store.language_coverage(code_graph._sites(snap, "python"), rows, [],
                                           {"snapshot": 1, "indexed": 1, "missing": [], "unread": []})
        binding = edge_store.store_binding(
            snap.store, manifest, snap.store.metadata["parser_fingerprint"],
            {"python": {"engine": "stub@1", "state": "fresh", "coverage": cov}}, {},
        )
        edge_store.write_edge_store(out, rows, binding, [])

    pages = [{
        "url": "http://127.0.0.1:8000/",
        "controls": [{
            "role": "button", "name": "Run", "state": "pressed",
            "handler": {"name": "on_click", "source": "/app.py", "line": 1},
            "calls": [
                {"source": "app.py", "line": 2, "name": "on_click", "count": 1},
                {"source": "app.py", "line": 6, "name": "helper", "count": 1},
            ],
        }],
    }]
    joined_pages = app._join_control_calls(manifest, pages, "pyproject.toml", "python")
    joined = joined_pages[0]["controls"][0].get("joined") or []
    assert [(item["callee"], item.get("confidence")) for item in joined] == [(decls["helper"], "confirmed")]

    # A6: passive_run.Visits.paths walks nested `revealed` controls.
    out_dir = tmp_path / "out"
    (out_dir / Path(passive_run.OUT).name).mkdir(parents=True)
    (out_dir / Path(passive_run.OUT).name / "explore-0.json").write_text(json.dumps({
        "pages": [{
            "url": "http://127.0.0.1:8000/home",
            "controls": [{
                "role": "button", "name": "Menu", "state": "pressed",
                "requests": [{"url": "http://127.0.0.1:8000/api/menu"}],
                "revealed": [{
                    "role": "button", "name": "Checkout", "state": "pressed",
                    "requests": [{"url": "http://127.0.0.1:8000/api/checkout"}],
                }],
            }],
        }],
    }), encoding="utf-8")
    assert passive_run.Visits({}, 5).paths({"out_dir": str(out_dir)}, 0) == ["/api/checkout", "/api/menu", "/home"]
