"""How far a tool in a container is (`daodan/core/tool_progress.py`): the readers beside the tools, the line they leave
and what the host believes of it.

    python -B -m pytest -q -p no:cacheprovider tests/test_tool_progress.py

No container: the shell functions run in this machine's `sh`, and pytest and Gradle, where they are, on projects written
here. To try another version put its Gradle first on PATH, or give the Python that has its pytest:

    DAODAN_TRY_PYTHON=<python> python -B -m pytest -q -p no:cacheprovider tests/test_tool_progress.py -k pytest

The last test runs each tool in a real container, on Modal:

    modal run tests/modal_engine_pytest.py --smoke CONTAINER --args "tests/test_tool_progress.py -k real_container -q"
"""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from daodan.core import container, dynamic, tool_progress
from daodan.core.dynamic import app, clang, jvm, module_runtime, pytest_progress, python, runner
from daodan.core.indexers import rust
from daodan.core.mcp_service import MapService
from daodan.core.pipeline import events
from daodan.core.preparation import jvm as jvm_prep

SHELL = shutil.which("sh")
posix = pytest.mark.skipif(os.name == "nt" or not SHELL, reason="the script of a Linux container")
GRADLE = shutil.which("gradle")
PYTHON = os.environ.get("DAODAN_TRY_PYTHON", sys.executable)


def lacks(module: str):
    """The mark of a test that asks PYTHON for a plugin of pytest."""
    missing = subprocess.run([PYTHON, "-c", f"import {module}"], capture_output=True).returncode != 0
    return pytest.mark.skipif(missing, reason=f"no {module}")


def script(tmp_path: Path, *lines: str, shell: str = "sh", every: float = 0.1, **env) -> subprocess.CompletedProcess:
    """The lines after the functions, in a folder of the test's and with less than two seconds between two values."""
    text = "\n".join([tool_progress.FUNCTIONS, *lines]).replace(f"sleep {tool_progress.EVERY}", f"sleep {every}")
    text = text.replace(tool_progress.FILE, f"{tmp_path}/said").replace(tool_progress.READERS, f"{tmp_path}/readers")
    return subprocess.run([shell, "-uc", text], capture_output=True, text=True, timeout=120, cwd=tmp_path,
                          env={**os.environ, **env})


# -- the line -----------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize(("line", "read"), [
    ("DAODAN-PROGRESS 0 tests 612 1840", (0, {"unit": "tests", "done": 612, "total": 1840})),
    ("DAODAN-PROGRESS 3 targets 142 -", (3, {"unit": "targets", "done": 142})),
    ("DAODAN-PROGRESS 0 percent 33 100", (0, {"unit": "percent", "done": 33, "total": 100})),
    ("DAODAN-PROGRESS 0 tests 0 1", (0, {"unit": "tests", "done": 0, "total": 1})),
    ("DAODAN-PROGRESS 2 -", (2, {})),
    ("DAODAN-PROGRESS 0 percent 33 -", None),  # a percentage is of a hundred
    ("DAODAN-PROGRESS 0 percent 1 3", None),
    ("DAODAN-PROGRESS 0 tests 2 1", None),
    ("DAODAN-PROGRESS 0 tests 0 0", None),
    ("DAODAN-PROGRESS 0 passwords 1 2", None),
    ("DAODAN-PROGRESS x tests 1 2", None),
    ("DAODAN-PROGRESS x -", None),
    ("DAODAN-PROGRESS 0 tests -1 2", None),
    ("DAODAN-PROGRESS 0 tests 1 2 invented", None),
    ("DAODAN-PROGRESS 0 tests 1", None),
    ("DAODAN-PROGRESS 0 tests 1 " + "9" * 16, None),
    ("DAODAN-PROGRESS 0 tests ١ 2", None),
    ("DAODAN-MODULE 0 test 0", None),
])
def test_a_line_is_believed_only_in_its_form(line, read):
    assert tool_progress.mark(line) == read


def test_the_log_keeps_the_tool_s_words_alone():
    said = "Compiling\nDAODAN-PROGRESS 0 targets 1 -\nerror: no\nDAODAN-PROGRESS 0 -\n"
    assert tool_progress.unmarked(said) == "Compiling\nerror: no\n"
    assert tool_progress.unmarked("a\r\nb") == "a\r\nb"


# -- in the container --------------------------------------------------------------------------------------------------

@posix
@pytest.mark.parametrize("shell", [name for name in ("sh", "bash") if shutil.which(name)])
def test_a_watched_tool_says_how_far_it_is_and_then_that_it_says_it_no_more(tmp_path, shell):
    """The tool's own output goes to its log; the count goes to the phase's, once per value; the exit code is the tool's."""
    ended = script(tmp_path, tool_progress.watch(4),
                   f'( for n in 1 2 2; do echo "tasks $n 2" >> "${tool_progress.VARIABLE}"; sleep 0.4; done; exit 7 )'
                   " > tool.log 2>&1; c=$?",
                   tool_progress.UNWATCH, f'echo "code $c ${{{tool_progress.VARIABLE}:-none}}"', shell=shell)
    assert ended.stdout.splitlines() == ["DAODAN-PROGRESS 4 tasks 1 2", "DAODAN-PROGRESS 4 tasks 2 2",
                                         "DAODAN-PROGRESS 4 -", "code 7 none"]
    assert ended.stderr == ""


@posix
def test_a_tool_that_says_nothing_has_no_count_and_a_broken_reader_stops_nothing(tmp_path):
    ended = script(tmp_path, tool_progress.watch(0), "sleep 0.3", tool_progress.UNWATCH,
                   tool_progress.watch(1, "exit 3"), "sleep 0.3; c=$?", tool_progress.UNWATCH, 'echo "code $c"')
    assert ended.stdout.splitlines() == ["DAODAN-PROGRESS 0 -", "DAODAN-PROGRESS 1 -", "code 0"]


@posix
@pytest.mark.skipif(not shutil.which("awk"), reason="the reader's own program")
def test_ninja_s_status_line_is_the_count_until_the_build_ends(tmp_path):
    """The output of Ninja 1.11.1, whole and cut in a line; then Meson's tests, which write in the same file."""
    log = tmp_path / "tests-0.log"

    reader = tool_progress.ninja(str(log)).replace(tool_progress.FILE, f"{tmp_path}/said")

    def read(text: str) -> str:
        log.write_text(text, encoding="utf-8")
        return subprocess.run([SHELL, "-c", reader], capture_output=True, text=True).stdout.strip()
    building = ("The Meson build system\n[0/1] Regenerating build files\n[1/12] Compiling C object a.o\n"
                "../a.c:3:5: warning: unused variable 'x' [-Wunused-variable]\n[2/12] Compiling C object b.o\n[3/")
    assert read(building) == "steps 2 12"
    assert read(building + "12] Linking target shop\n") == "steps 3 12"
    assert read(building + "12] Linking\n[12/12] Linking target tests\n1/4 cart OK 0.1s\n") == ""
    assert read("The Meson build system\n") == ""
    # A test that stands still writes nothing: its log is not read again, or the reader would be what moves.
    assert read(building) == "steps 2 12"
    os.utime(log, (0, 0))
    log.chmod(0)
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin" / "awk").write_text("#!/bin/sh\necho read again\n", encoding="utf-8")
    (tmp_path / "bin" / "awk").chmod(0o755)
    again = subprocess.run([SHELL, "-c", reader], capture_output=True, text=True,
                           env={**os.environ, "PATH": f"{tmp_path}/bin:{os.environ['PATH']}"})
    assert again.stdout == "steps 2 12\n"


SUITE = '''
import time
import pytest

@pytest.mark.parametrize("n", range(12))
def test_cart(n):
    time.sleep(0.1)

@pytest.mark.skip
def test_later():
    pass

def test_total():
    assert 1 == 2
'''


@posix
@pytest.mark.parametrize("workers", ["", pytest.param("-n 2", marks=lacks("xdist"))])
def test_pytest_says_how_many_of_the_tests_it_runs_have_ended(tmp_path, workers):
    """What the project deselects is not in the total; a test that fails or is skipped has ended; pytest's own exit code.
    When pytest ends there is no count any more: what the command runs after it says nothing."""
    (tmp_path / "test_shop.py").write_text(SUITE, encoding="utf-8")
    run = (f'( PYTHONPATH={tool_progress.READERS} "{PYTHON}" -m pytest {workers} -q -p no:cacheprovider --deselect'
           ' "test_shop.py::test_cart[0]" ) > tool.log 2>&1; c=$?')
    ended = script(tmp_path, tool_progress.pytest_plugin(str(tool_progress.PYTEST)), tool_progress.watch(0), run,
                   "sleep 0.3", tool_progress.UNWATCH, 'echo "code $c"')
    said = [tool_progress.mark(line) for line in ended.stdout.splitlines()]
    counts = [how for run_, how in filter(None, said) if how]
    assert {how["unit"] for how in counts} == {"tests"} and {how["total"] for how in counts} == {13}
    assert len(counts) > 2 and [how["done"] for how in counts] == sorted(how["done"] for how in counts)
    assert said[-3:-1] == [(0, {}), (0, {})] and ended.stdout.splitlines()[-1] == "code 1"
    assert (tmp_path / "said").read_text(encoding="utf-8").endswith("tests 13 13\n\n")


@posix
@lacks("pytest_cov")
def test_the_reader_of_pytest_is_not_in_the_project_s_coverage(tmp_path):
    """A project that covers all of its code keeps its threshold, with no `source` that leaves other files out and an
    `exclude_lines` of its own, which takes the place of coverage.py's `pragma: no cover`."""
    (tmp_path / "test_shop.py").write_text("def test_cart():\n    assert True\n", encoding="utf-8")
    (tmp_path / ".coveragerc").write_text(
        "[report]\nfail_under = 100\nexclude_lines =\n    raise NotImplementedError\n", encoding="utf-8")
    ended = script(tmp_path, tool_progress.pytest_plugin(str(tool_progress.PYTEST)),
                   f"export PYTHONPATH={tool_progress.READERS}",
                   tool_progress.watch(0), f'"{PYTHON}" -m pytest -q --cov 2>&1; c=$?', tool_progress.UNWATCH,
                   f'cat {tool_progress.FILE}; echo "code $c"',
                   tool_progress.watch(1), f'"{PYTHON}" -m coverage run -m pytest -q 2>&1; c=$?', tool_progress.UNWATCH,
                   f'cat {tool_progress.FILE}; "{PYTHON}" -m coverage report; echo "code $c $?"')
    assert ended.stdout.splitlines().count("tests 1 1") == 2, ended.stdout
    assert re.findall("^code .*", ended.stdout, re.M) == ["code 0", "code 0 0"], ended.stdout


@posix
def test_a_pytest_started_by_a_test_counts_nothing(tmp_path):
    (tmp_path / "inner").mkdir()
    (tmp_path / "inner" / "test_inner.py").write_text("def test_a(): pass\ndef test_b(): pass\n", encoding="utf-8")
    (tmp_path / "test_outer.py").write_text(
        "import subprocess, sys\n\ndef test_it():\n"
        "    assert subprocess.run([sys.executable, '-m', 'pytest', '-q', 'inner']).returncode == 0\n", encoding="utf-8")
    ended = script(tmp_path, tool_progress.pytest_plugin(str(tool_progress.PYTEST)), tool_progress.watch(0),
                   f'PYTHONPATH={tool_progress.READERS} "{PYTHON}" -m pytest -q test_outer.py > tool.log 2>&1',
                   tool_progress.UNWATCH, f"cat {tool_progress.FILE}")
    assert "1 passed" in (tmp_path / "tool.log").read_text(encoding="utf-8")
    assert [line for line in ended.stdout.splitlines() if line.startswith("tests")] == ["tests 0 1", "tests 1 1"]


def test_a_test_tried_again_is_counted_once(tmp_path):
    said = tmp_path / "said"
    said.touch()
    counted = pytest_progress.Count(str(said))
    counted.pytest_xdist_node_collection_finished(["cart", "total"])
    for nodeid in ("cart", "cart", "total"):
        counted.pytest_runtest_logfinish(nodeid)
    assert said.read_text(encoding="utf-8").splitlines() == ["tests 0 2", "tests 1 2", "tests 1 2", "tests 2 2"]


@posix
@pytest.mark.skipif(not GRADLE, reason="no Gradle on this machine")
@pytest.mark.parametrize("option", ["", "--configuration-cache"], ids=["configured", "cached"])  # the second from 8.1
def test_gradle_says_how_many_of_its_tasks_have_ended(tmp_path, option):
    """The init script beside the build: the tasks the graph runs, those of a selection, also where they come from the
    configuration cache of the run before, and nothing outside a watched step. Those of an included build are no part of
    the graph. Before 6.9.4 no count, and the build ends as it did."""
    version = subprocess.run([GRADLE, "--version"], capture_output=True, text=True).stdout
    counts = tuple(map(int, re.search(r"^Gradle ([\d.]+)", version, re.M)[1].split("."))) >= (6, 9, 4)
    home, project = tmp_path / "gradle-home", tmp_path / "project"
    (home / "init.d").mkdir(parents=True)
    (home / "init.d" / "daodan-progress.gradle").write_text(jvm_prep.GRADLE_PROGRESS, encoding="utf-8")
    (home / "daodan-progress.gradle").write_text(jvm_prep.GRADLE_TASKS, encoding="utf-8")
    chain = ("def before = null\n(1..4).each { n -> def last = before\n"
             "  before = tasks.register(\"part$n\") { if (last) dependsOn last; doLast { Thread.sleep(300) } } }\n")
    for folder, settings, build in (
            (project / "stock", "rootProject.name = 'stock'\n", chain),
            (project, "rootProject.name = 'shop'\nincludeBuild 'stock'\n",
             chain + "tasks.named('part1') { dependsOn gradle.includedBuild('stock').task(':part4') }\n")):
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "settings.gradle").write_text(settings, encoding="utf-8")
        (folder / "build.gradle").write_text(build, encoding="utf-8")
    run = f'"{GRADLE}" -g "{home}" -p "{project}" --offline --no-daemon {option}'
    watched = 2 if option else 1
    ended = script(tmp_path, tool_progress.watch(0), *[f"{run} part3 >> tool.log 2>&1; c=$?"] * watched, "sleep 0.3",
                   f"cat {tool_progress.FILE}", tool_progress.UNWATCH, ": > said",
                   f'{run} part1 >> tool.log 2>&1; echo "$c $?"', f"cat {tool_progress.FILE}")
    log = (tmp_path / "tool.log").read_text(encoding="utf-8")
    told = "tasks 1 3\ntasks 2 3\ntasks 3 3\n\n" * watched if counts else ""
    said = ended.stdout.replace(tool_progress.MARK + " 0 -\n", "")
    assert re.sub(rf"{tool_progress.MARK} .*\n", "", said) == told + "0 0\n", log
    assert (f"{tool_progress.MARK} 0 tasks 2 3\n" in said) is counts
    assert log.count("Reusing configuration cache") == watched - 1


@posix
def test_cargo_s_messages_are_a_count_with_no_total(tmp_path):
    """The reader of `cargo check --message-format=json`, on its messages: one for each unit it compiled."""
    line = next(line for line in rust.scripts(["."], [])[1].splitlines() if line.startswith("daodan_watch "))
    (tmp_path / "check-0.json").write_text(
        '{"reason":"compiler-artifact","package_id":"a"}\n{"reason":"compiler-message","message":{}}\n'
        '{"reason":"build-script-executed"}\n{"reason":"compiler-artifact","package_id":"b"}\n{"reason":"compiler-art',
        encoding="utf-8")
    ended = script(tmp_path, f"OUT={tmp_path}", line, "sleep 0.3", tool_progress.UNWATCH)
    assert ended.stdout.splitlines() == ["DAODAN-PROGRESS 0 targets 2 -", "DAODAN-PROGRESS 0 -"]


def test_the_scripts_watch_the_tools_that_say_how_far_they_are():
    """Each integration by its own script: a watch is always ended."""
    meson = {"root": ".", "argv": ["meson", "test"], "runner": "meson", "build": "meson"}
    gradle = {"root": "shop", "tool": "gradle", "runner": "gradle", "argv": ["gradle", "test"]}
    suites = [{"root": ".", "runner": "pytest", "argv": ["-m", "pytest"], "env": None, "manager": None, "install": False},
              {"root": "api", "runner": "tox", "argv": ["tox"], "env": None, "manager": None, "install": False}]
    built = {"root": "web", "argv": ["npm", "start"], "runner": "npm", "mode": "start", "declared_in": "package.json",
             "surface": "web", "port": 3000, "build": {"argv": ["npm", "run", "build"], "runner": "npm"}}
    linked = {"root": "till", "argv": ["till"], "runner": "meson", "mode": "start", "declared_in": "meson.build",
              "surface": "cli", "build": {"argv": ["meson", "compile", "-C", "build"], "runner": "meson"}}
    prepared, tested = jvm.scripts(gradle, 2)
    texts = {"cargo": rust.scripts([".", "api"], [])[1], "gradle": tested,
             "meson": clang.scripts({"runs": [meson]}, {})[1],
             "modules": "\n".join(module_runtime.test_lines({"root": ".", "verify": [{"path": "t", "argv": ["pytest"]}]},
                                                            1, {}, "/out")),
             "builds": runner.build_scripts({"apps": [built, linked]}, [])[1],
             "pytest": python.scripts({"runs": suites, "gaps": []})[1]}
    for name, text in texts.items():
        lines = [line.strip() for line in text.splitlines()]
        watched = [line for line in lines if line.startswith("daodan_watch ")]
        assert watched and len(watched) == lines.count(tool_progress.UNWATCH), name
    assert "daodan_watch 1 " in texts["cargo"] and "daodan_watch 2 " in tested and "DAODAN_RUN=2" in prepared
    assert tool_progress.watch(1, tool_progress.ninja(f"{runner.OUT}/build-1.log")) in texts["builds"]
    assert jvm_prep.GRADLE_TASKS in jvm_prep.HEAD and tool_progress.FUNCTIONS in jvm_prep.HEAD


def test_the_preparation_of_a_module_counts_for_that_module(tmp_path):
    """Its number is the one the modules' own marks have: a count of a module the container does not run is dropped."""
    build = {"root": "shop", "jdk": None, "toolchains": []}
    apps = [{"root": "web", "_index": 3}, {"root": "shop/cart", "_index": 4, "family": "gradle", "jvm": build},
            {"root": "shop/till", "_index": 5, "family": "gradle", "jvm": build}]
    line, = jvm_prep.plan(tmp_path, {"apps": apps})["jvm"]
    assert "\nDAODAN_RUN=4\n" in line


# -- on the host -------------------------------------------------------------------------------------------------------

class Clock:
    now = 100.0

    def monotonic(self):
        return self.now


@pytest.fixture
def clock(monkeypatch):
    given = Clock()
    monkeypatch.setattr(module_runtime, "time", given)
    return given


APPS = [{"root": "api", "verify": [{"path": "api/pyproject.toml"}]}, {"root": "."}]


def test_the_count_is_the_phase_under_way_again(clock):
    said = []
    progress = module_runtime.Progress(APPS, lambda phase, **data: said.append((phase, data)))
    progress("execute", None)
    progress("execute", b"DAODAN-MODULE 0 test 0\nDAODAN-PROGRESS 0 tests 1 40\nDAODAN-PROGRESS 0 tests 2 40\nDAODAN-PRO")
    clock.now += 2
    progress("execute", b"GRESS 0 tests 5 40\n")
    progress("execute", b"DAODAN-PROGRESS 0 tests 6 40\n")  # less than a second after
    clock.now += 2
    progress("execute", b"DAODAN-PROGRESS 7 tests 9 40\nDAODAN-PROGRESS 0 tests 41 40\n")  # no such module, no such count
    progress("execute", b"DAODAN-PROGRESS 0 -\nDAODAN-PROGRESS 0 -\n")
    progress("execute", b"DAODAN-PROGRESS 0 -\n")  # it had already ended
    clock.now += 2
    progress("execute", b"DAODAN-PROGRESS 0 tests 7 40\nDAODAN-MODULE 1 start -\n")  # the next phase is newer
    asked = {"root": "api", "path": "api/pyproject.toml", "outcome": "running"}
    assert said == [
        ("execute", {}),
        ("test", asked), ("test", {**asked, "unit": "tests", "done": 2, "total": 40}),
        ("test", {**asked, "unit": "tests", "done": 5, "total": 40}),
        ("test", {**asked, "unit": None}),
        ("start", {"root": "."}),
    ]


def test_an_observer_s_count_names_its_folder_and_an_analyzer_s_has_none(clock):
    """The folder goes with the count: the next suite of the same container can be one that has none."""
    said = []
    report = lambda phase, **data: said.append((phase, data))
    for runs in ([{"root": "api"}, {"root": ""}], []):
        clock.now += 2
        progress = module_runtime.Progress(runs, report)
        progress("execute", None)
        progress("execute", b"DAODAN-PROGRESS 1 tasks 3 9\n")
        progress("execute", b"DAODAN-PROGRESS 1 -\n")
    assert said == [("execute", {}), ("execute", {"root": ".", "unit": "tasks", "done": 3, "total": 9}),
                    ("execute", {"unit": None}),
                    ("execute", {}), ("execute", {"unit": "tasks", "done": 3, "total": 9}), ("execute", {"unit": None})]


def test_a_container_that_is_made_ends_what_the_last_one_said(clock):
    """The two builds of one observer: the first was killed at its time limit, and no line said that its count ended."""
    said = []
    progress = module_runtime.Progress([{"root": "web"}, {"root": "api"}],
                                       lambda phase, **data: said.append((phase, data)))
    progress("prepare", None)
    progress("prepare", b"DAODAN-PROGRESS 0 tasks 41 126\n")
    assert said == [("prepare", {}), ("prepare", {"root": "web", "unit": "tasks", "done": 41, "total": 126})]
    progress("own", None)
    assert said[2:] == [("prepare", {})]
    for phase in ("tools", "prepare", "execute"):
        progress(phase, None)
    assert said[3:] == [("execute", {})]


def test_the_state_has_the_last_count_of_the_action_under_way(tmp_path):
    bus = events.Bus(tmp_path / events.JOURNAL)

    def told():
        """`within`, its `moved` left out once it is checked: only a count has it, the time of the event that said it."""
        said, _ = events.read(tmp_path / events.JOURNAL)
        within = MapService._progress(said).get("within")
        assert (within or {}).pop("moved", None) == (said[-1]["at"] if "unit" in (within or {}) else None)
        return within
    bus.progress("dynamic", 0, 2, analyzer="python")
    within = bus.within("dynamic", "python")
    within("execute")
    opened = told()["at"]
    within("execute", root="api", unit="tests", done=612, total=1840)
    assert told() == {"at": opened, "phase": "execute", "root": "api", "unit": "tests", "done": 612, "total": 1840}
    within("execute", root="api", unit=None)
    assert told() == {"at": opened, "phase": "execute", "root": "api"}  # it still works, and says no more how far it is
    within("execute", unit="targets", done=142)
    assert told() == {"at": opened, "phase": "execute", "unit": "targets", "done": 142}
    # A module's phase is in the chronicle: beside the step's count, which names no analyzer, there is only how far its
    # tool is.
    bus.progress("dynamic", 2, 2)
    bus.emit("log", "test api", step="dynamic", analyzer="app", phase="test", root="api")
    assert told() is None
    within("test", root="api", unit="tests", done=3, total=9)
    assert (told()["phase"], told()["done"], told()["total"]) == ("test", 3, 9)
    within("test", root="api", unit=None)
    assert told() is None
    within("test", root="api", unit="tests", done=4, total=9)
    bus.emit("log", "start api", step="dynamic", analyzer="app", phase="start", root="api")
    assert told() is None
    bus.progress("dynamic", 2, 2)
    assert told() is None


def test_a_phase_s_log_has_no_count_and_who_listens_heard_it(monkeypatch, tmp_path):
    """The one place where a phase's log is written: the count reached the listener as it came."""
    heard = []

    def attached(engine, box, handle, timeout, paused=None, output=None):
        chunk = b"compiling\nDAODAN-PROGRESS 0 targets 3 -\nerror: no such crate\nDAODAN-PROGRESS 0 -\n"
        handle.write(chunk)
        output(chunk)
        return 1
    monkeypatch.setattr(container, "attached", attached)
    monkeypatch.setattr(container, "cli", lambda *a, **k: subprocess.CompletedProcess(a, 0, b"", b""))
    monkeypatch.setattr(container, "hold_phase", lambda *a: None)
    token = container.RUN_OUTPUT.set(container.RunOutput(tmp_path, {}, None, [], False))
    try:
        with container.phase_reporting(lambda phase, chunk: heard.append(chunk)):
            container.phase(container.Engine(["none"], "test"), "execute", image="i", command=["true"], network="n",
                            env={}, limits={"memory": 1, "pids": 1}, timeout=5, copy=None, outputs=(), out_dir=tmp_path)
    finally:
        container.RUN_OUTPUT.reset(token)
    assert any(b"targets 3" in chunk for chunk in heard if chunk)
    assert (tmp_path / "execute.log").read_text(encoding="utf-8") == "compiling\nerror: no such crate\n"


# -- in a real container -----------------------------------------------------------------------------------------------

def crate(name: str, before: str, wait: float) -> dict:
    """A crate that waits for the one before it, and whose build script takes `wait` seconds."""
    needs = f'[dependencies]\n{before} = {{ path = "../{before}" }}\n' if before else ""
    return {f"{name}/Cargo.toml": f'[package]\nname = "{name}"\nversion = "1.0.0"\nedition = "2021"\n{needs}',
            f"{name}/build.rs": f"fn main() {{ std::thread::sleep(std::time::Duration::from_secs_f64({wait})) }}\n",
            f"{name}/src/lib.rs": "pub fn total() -> u32 { 1 }\n"}


SHOPS = {  # each step takes longer than the time between two values
    "pytest": {"requirements.txt": "pytest\n", "tests/test_cart.py":
               "import time\nimport pytest\n\n\n@pytest.mark.parametrize('n', range(6))\ndef test_cart(n):\n"
               "    time.sleep(2.5)\n"},
    "gradle": {"settings.gradle": "rootProject.name = 'shop'\n", "build.gradle":
               "plugins { id 'java' }\nrepositories { mavenCentral() }\n"
               "dependencies { testImplementation 'junit:junit:4.13.2' }\n"
               "(1..3).each { n -> tasks.register(\"part$n\") { doLast { Thread.sleep(2500) } } }\n"
               "tasks.named('test') { dependsOn 'part1', 'part2', 'part3' }\n",
               "src/test/java/CartTest.java":
               "import org.junit.Test;\n\npublic class CartTest {\n"
               "    @Test public void sums() throws Exception { Thread.sleep(2500); }\n}\n"},
    "meson": {"cart.c": "int main(void) { return 0; }\n", "meson.build":
              "project('shop', 'c')\nbefore = []\nforeach n : ['1', '2', '3', '4']\n"
              "  before = custom_target('part' + n, output: 'part' + n, depends: before, build_by_default: true,\n"
              "    command: ['sh', '-c', 'sleep 2.5; touch \"$1\"', 'sh', '@OUTPUT@'])\nendforeach\n"
              "test('cart', executable('cart', 'cart.c'))\n"},
    "cargo": {"Cargo.toml": '[workspace]\nmembers = ["cart", "till", "shop", "stock"]\nresolver = "2"\n',
              **crate("cart", "", 2.5), **crate("till", "cart", 5.0), **crate("shop", "till", 7.5),
              **crate("stock", "shop", 10.0)},
}


def ran(tool: str, project: Path, files: dict, out: Path, report) -> tuple[bool, dict]:
    """The tool in the container of its own integration: whether it ended well there, and what the integration read."""
    if tool == "cargo":  # step 5
        with container.phase_reporting(module_runtime.Progress([], report)):
            seen = rust.index(project, out, roots={"."}, boxes=["."])
        return [run["returncode"] for run in seen["runs"]] == [0] and not seen.get("gaps"), seen  # a failed check is one
    suite = {"root": ".", "runner": "pytest", "args": ["tests"], "declared_in": "tests/test_cart.py"}
    if tool == "module":  # step 7, the check before a start
        started = {"root": ".", "mode": "start", "runner": "python", "port": None, "needs_build": False,
                   "argv": ["python", "-m", "http.server", "0", "--bind", "127.0.0.1"],
                   "declared_in": "package.json#scripts.start"}
        planned = app.plan({"units": [{"root": ".", "kind": "python-project", "name": "shop"}], "starts": [started],
                            "tests": [suite]}, project=project, verify=True)
        seen = app.observe(project, planned, out, report=report)
        return [test["state"] for one in seen["apps"] for test in one["tests"]] == ["passed"], seen
    observer, record = {  # step 7, the tests under their observer
        "pytest": (python, {"tests": [suite]}),
        "gradle": (jvm, {"units": [{"kind": "gradle-project", "root": ".", "name": ":"}]}),
        "meson": (clang, {"units": [{"kind": "meson-target", "root": ".", "name": "cart",
                                     "config": {"sources": ["cart.c"]}}]}),
    }[tool]
    planned = observer.plan(record, sorted(files), files.get)
    seen, _ = dynamic._observe_tests(observer, project, project, planned, [], {"env": {}}, out, None, report)
    return [run.get("exit_code") for run in seen.get("runs", ())] == [0], seen


@pytest.mark.skipif(os.environ.get("DAODAN_CONTAINER_SMOKE") != "1", reason="requires Kiri in a Modal VM")
@pytest.mark.parametrize(("tool", "unit", "total"), [
    ("pytest", "tests", 6), ("module", "tests", 6), ("gradle", "tasks", 10), ("meson", "steps", 6),
    ("cargo", "targets", None)])
def test_from_a_real_container_the_count_reaches_the_journal_while_the_tool_works(tmp_path, tool, unit, total):
    """The whole way, from the tool in Daodan's own Kiri to the events the page reads. The counts are printed for the
    record."""
    files, project, journal = SHOPS["pytest" if tool == "module" else tool], tmp_path / "shop", tmp_path / events.JOURNAL
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    well, seen = ran(tool, project, files, tmp_path / "out", events.Bus(journal).within("dynamic", tool))
    logs = {path.name: path.read_text(encoding="utf-8", errors="replace") for path in (tmp_path / "out").rglob("*.log")}
    counts = [[]]  # one list for each count, from its first value to the phase that comes after it
    for within in (event["data"]["within"] for event in events.read(journal)[0]):
        if within.get("unit"):
            counts[-1].append((within["unit"], within["done"], within.get("total")))
        elif counts[-1]:
            counts.append([])
    print("COUNTS", tool, counts, flush=True)
    assert well, ({key: seen.get(key) for key in ("state", "cause", "reason", "runs", "apps", "gaps")},
                  {name: log[-1500:] for name, log in logs.items()})
    assert not counts[-1]  # the last one ended
    longest = max(counts, key=len)
    assert {(said, whole) for said, _, whole in longest} == {(unit, total)}
    done = [value for _, value, _ in longest]
    assert len(done) >= 3 and done == sorted(set(done))
    assert logs and not [name for name, log in logs.items() if tool_progress.MARK in log]
