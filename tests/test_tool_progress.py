"""How far a tool in a container is (`daodan/core/tool_progress.py`): the readers beside the tools, the line they leave
and what the host believes of it.

    python -B -m pytest -q -p no:cacheprovider tests/test_tool_progress.py

No container: the shell functions run in this machine's `sh`, and pytest, unittest, Gradle, Go, Cargo and Node, where they
are, on projects written here. To try another version put its program first on PATH, or give the Python that has its
pytest, with pytest-xdist and pytest-cov, or its Django.
Vitest, Jest and Playwright need a folder that has them (`npm i --prefix <folder> vitest jest @playwright/test`),
Maven, JUnit and .NET the leave to fetch the packages that are not there:

    DAODAN_TRY_PYTHON=<python> python -B -m pytest -q -p no:cacheprovider tests/test_tool_progress.py -k "pytest or unittest or django"
    DAODAN_TRY_NODE=<folder> python -B -m pytest -q -p no:cacheprovider tests/test_tool_progress.py -k node
    DAODAN_TRY_JVM=1 python -B -m pytest -q -p no:cacheprovider tests/test_tool_progress.py -k jvm
    DAODAN_TRY_DOTNET=1 python -B -m pytest -q -p no:cacheprovider tests/test_tool_progress.py -k dotnet

The last test runs each tool in a real container, with Daodan's own Kiri: on Windows with WSL 2, or on Linux as root.

    DAODAN_CONTAINER_SMOKE=1 python -B -m pytest -q -s -p no:cacheprovider tests/test_tool_progress.py -k real_container
"""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from daodan.core import container, dynamic, egress, tool_progress
from daodan.core.dynamic import app, clang, dotnet, go, javascript, jvm, module_runtime, python, python_progress, runner
from daodan.core.dynamic import rust as rust_tests
from daodan.core.indexers import rust
from daodan.core.mcp_service import MapService
from daodan.core.pipeline import events
from daodan.core.preparation import dotnet as dotnet_prep
from daodan.core.preparation import jvm as jvm_prep

SHELL = shutil.which("sh")
posix = pytest.mark.skipif(os.name == "nt" or not SHELL, reason="the script of a Linux container")
GRADLE = shutil.which("gradle")
PYTHON = os.environ.get("DAODAN_TRY_PYTHON", sys.executable)
NODE_MODULES = Path(os.environ.get("DAODAN_TRY_NODE", "/nowhere"), "node_modules")
node = pytest.mark.skipif(not shutil.which("npm"), reason="no Node on this machine")
JAVAC = shutil.which("javac")


def lacks(module: str):
    """The mark of a test that asks PYTHON for pytest, one of its plugins or Django."""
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
def test_a_tool_that_says_nothing_has_no_count_and_a_broken_reader_stops_nothing(tmp_path, monkeypatch):
    monkeypatch.setitem(tool_progress.OUTPUT, "broken", "{")
    ended = script(tmp_path, tool_progress.watch(0), "sleep 0.3", tool_progress.UNWATCH,
                   tool_progress.watch(1, "broken", "tool.log"), "sleep 0.3; c=$?", tool_progress.UNWATCH,
                   'echo "code $c"')
    assert ended.stdout.splitlines() == ["DAODAN-PROGRESS 0 -", "DAODAN-PROGRESS 1 -", "code 0"]


NINJA = ("The Meson build system\n[0/1] Regenerating build files\n[1/12] Compiling C object a.o\n"
         "../a.c:3:5: warning: unused variable 'x' [-Wunused-variable]\n[2/12] Compiling C object b.o\n")
MESON = (" 1/12 shop:cart        OK              0.10s\n 2/12 shop:till        FAIL            0.10s   exit status 1\n"
         ">>> MESON_TEST_ITERATION=1 /usr/bin/sh -c 'echo 1/2 parts'\n")
CTEST = ("Test project /work/b\n      Start  1: cart\n 1/12 Test  #1: cart .............................   Passed    0.11 sec\n"
         "      Start  2: till\n      Start  3: stock\n 2/12 Test  #3: stock ............................***Failed    0.01 sec\n")
COMPILES = ("   Compiling libc v0.2.1\n   Compiling cart v0.1.0 (/work/cart)\nwarning: unused variable: `x`\n"
            "   Compiling cart v0.2.0 (https://example.com/cart#1a2b3c4d)\n   Compiling cart v0.1.0 (/work/cart)\n")
CARGO = ("    Finished `test` profile [unoptimized + debuginfo] target(s) in 2.05s\n"
         "     Running unittests src/lib.rs (target/debug/deps/shop-1)\n\nrunning 3 tests\n"
         "test cart::sums ... ok\ntest cart::empty - should panic ... FAILED\ntest cart::slow ... ignored, needs a shop\n")
UNIT = '{"reason":"compiler-artifact","package_id":"%s#1.0.0","target":{"kind":["%s"],"name":"cart"},"fresh":false}\n'
CHECK = (UNIT % ("libc", "custom-build") + '{"reason":"build-script-executed","package_id":"libc#1.0.0"}\n'
         + UNIT % ("cart", "lib") + UNIT % ("cart", "test") + '{"reason":"compiler-message","package_id":"till#1.0.0"}\n')
GO = "ok  \tshop/cart\t0.012s\n?   \tshop/cmd\t[no test files]\n--- FAIL: TestSum (0.00s)\nFAIL\nFAIL\tshop/till\t0.01s\n"


@posix
@pytest.mark.skipif(not shutil.which("awk"), reason="the reader's own program")
@pytest.mark.parametrize(("tool", "output", "listed", "count"), [
    ("meson", NINJA + "[3/", "", "steps 2 12"),  # cut in a line
    ("meson", NINJA + "[3/12] Linking target shop\n", "", "steps 3 12"),
    ("meson", "The Meson build system\n", "", None),
    ("meson test", NINJA + "[12/12] Linking target tests\n", "", None),  # the build ended, no test yet
    ("meson test", NINJA + "[12/12] Linking target tests\n" + MESON + " 3/12 shop:sl", "", "tests 2 12"),
    ("meson test", MESON.replace(" 2/12", " 1/12", 1).replace(" 1/12", " 2/12", 1) + "\nSummary of Failures:\n\n"  # `-v`
     " 2/12 shop:till        FAIL            0.10s   exit status 1\n", "", "tests 2 12"),
    ("ctest", CTEST, "", "tests 2 12"),
    ("ctest", CTEST + "      Start  4: slow\n 3/12 Te", "", "tests 2 12"),
    ("ctest", "[ 50%] Building C object CMakeFiles/cart.dir/cart.c.o\n1/2 parts of the cart\n", "", None),
    ("cargo check", CHECK, "", "packages 1 -"),
    ("cargo check", CHECK + (UNIT % ("libc", "lib"))[:60], "seq 3", "packages 1 3"),
    ("cargo check", CHECK + UNIT % ("libc", "lib"), "seq 3", "packages 2 3"),
    ("cargo check", "", "seq 3", "packages 0 3"),
    ("cargo test", COMPILES, "", "packages 2 -"),  # the third one is under way
    ("cargo test", COMPILES + "   Compiling sh", "seq 5", "packages 2 5"),
    ("cargo", COMPILES + "   Compiling shop v0.1.0 (/work)\n", "seq 4", "packages 3 4"),
    ("cargo", COMPILES, "seq 2", "packages 2 -"),  # not the packages that were listed
    ("cargo test", COMPILES + CARGO.partition("test cart")[0], "seq 5", None),  # all built, no test yet
    ("cargo test", COMPILES + CARGO + "test cart::la", "seq 5", "tests 3 -"),
    ("cargo test", "    Blocking waiting for file lock\nwarning: the test cart::sums ... ok\n", "seq 5", None),
    ("go test", GO, "", "packages 2 -"),
    ("go test", GO + "ok  \tshop/st", "seq 3", "packages 3 3"),
    ("go test", "go: downloading example.com/cart v1.0.0\n", "seq 3", "packages 0 3"),
    ("go test", "go: downloading example.com/cart v1.0.0\n", "", None),
    ("go test", GO, "seq 1", "packages 2 -"),  # not the packages that were listed
    ("go test", GO, "sh -c 'seq 3; exit 1'", "packages 2 -"),  # the list was cut
])
def test_what_the_output_of_a_tool_says(tmp_path, monkeypatch, tool, output, listed, count):
    """Its last count, whole or cut in a line, of as many as the tool's other command listed."""
    (tmp_path / "output").write_text(output, encoding="utf-8")
    monkeypatch.setattr(tool_progress, "TOTAL", {("all",): listed})
    ended = script(tmp_path, tool_progress.watch(0, tool, "tool.log", ["all"] if listed else ["some"], "."),
                   "cp output tool.log; sleep 0.4", tool_progress.UNWATCH)
    assert ended.stdout.splitlines() == [*([f"DAODAN-PROGRESS 0 {count}"] if count else []), "DAODAN-PROGRESS 0 -"]


@posix
def test_the_output_of_a_tool_that_stands_still_is_not_read_again(tmp_path):
    """The reader would be what moves, and the page would say that the container works."""
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin" / "awk").write_text("#!/bin/sh\necho >> reads\necho tests 1 2\n", encoding="utf-8")
    (tmp_path / "bin" / "awk").chmod(0o755)
    ended = script(tmp_path, tool_progress.watch(0, "cargo test", "tool.log"), "sleep 0.05; echo > tool.log; sleep 0.4",
                   "cp reads before; sleep 0.4; cmp before reads && echo still", "echo > tool.log; sleep 0.4",
                   tool_progress.UNWATCH, "cmp -s before reads || echo read",
                   PATH=f"{tmp_path}/bin:{os.environ['PATH']}")
    assert ended.stdout.splitlines() == ["DAODAN-PROGRESS 0 tests 1 2", "still", "DAODAN-PROGRESS 0 -", "read"]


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
@lacks("pytest")
@pytest.mark.parametrize("workers", ["", pytest.param("-n 2", marks=lacks("xdist"))])
def test_pytest_says_how_many_of_the_tests_it_runs_have_ended(tmp_path, workers):
    """What the project deselects is not in the total; a test that fails or is skipped has ended; pytest's own exit code.
    When pytest ends there is no count any more: what the command runs after it says nothing."""
    (tmp_path / "test_shop.py").write_text(SUITE, encoding="utf-8")
    run = (f'( PYTHONPATH={tool_progress.READERS} "{PYTHON}" -m pytest {workers} -q -p no:cacheprovider --deselect'
           ' "test_shop.py::test_cart[0]" ) > tool.log 2>&1; c=$?')
    ended = script(tmp_path, tool_progress.python_module(str(tool_progress.PYTHON)), tool_progress.watch(0), run,
                   "sleep 0.3", tool_progress.UNWATCH, 'echo "code $c"')
    said = [tool_progress.mark(line) for line in ended.stdout.splitlines()]
    counts = [how for run_, how in filter(None, said) if how]
    assert {how["unit"] for how in counts} == {"tests"} and {how["total"] for how in counts} == {13}
    assert len(counts) > 2 and [how["done"] for how in counts] == sorted(how["done"] for how in counts)
    assert said[-3:-1] == [(0, {}), (0, {})] and ended.stdout.splitlines()[-1] == "code 1"
    assert (tmp_path / "said").read_text(encoding="utf-8").endswith("tests 13 13\n\n")


@posix
@lacks("pytest_cov")
def test_the_reader_of_pytest_and_unittest_is_not_in_the_project_s_coverage(tmp_path):
    """A project that covers all of its code keeps its threshold, with no `source` that leaves other files out and an
    `exclude_lines` of its own, which takes the place of coverage.py's `pragma: no cover`."""
    (tmp_path / "test_shop.py").write_text("import unittest\n\n\nclass Shop(unittest.TestCase):\n    def test_cart(self):\n"
                                           "        self.assertEqual(1, 1)\n", encoding="utf-8")
    (tmp_path / ".coveragerc").write_text(
        "[report]\nfail_under = 100\nexclude_lines =\n    raise NotImplementedError\n", encoding="utf-8")
    of_unittest = python.counted([PYTHON, "-m", "coverage", "run", "-m", "unittest", "test_shop"])
    ended = script(tmp_path, tool_progress.python_module(str(tool_progress.PYTHON)),
                   f"export PYTHONPATH={tool_progress.READERS}",
                   tool_progress.watch(0), f'"{PYTHON}" -m pytest -q --cov 2>&1; c=$?', tool_progress.UNWATCH,
                   f'cat {tool_progress.FILE}; echo "code $c"',
                   *[line for command in (f'"{PYTHON}" -m coverage run -m pytest -q', shlex.join(of_unittest)) for line in (
                       tool_progress.watch(1), f"{command} 2>&1; c=$?", tool_progress.UNWATCH,
                       f'cat {tool_progress.FILE}; "{PYTHON}" -m coverage report; echo "code $c $?"')])
    assert ended.stdout.splitlines().count("tests 1 1") == 3, ended.stdout
    assert re.findall("^code .*", ended.stdout, re.M) == ["code 0", "code 0 0", "code 0 0"], ended.stdout


@posix
@lacks("pytest")
def test_a_pytest_started_by_a_test_counts_nothing(tmp_path):
    (tmp_path / "inner").mkdir()
    (tmp_path / "inner" / "test_inner.py").write_text("def test_a(): pass\ndef test_b(): pass\n", encoding="utf-8")
    (tmp_path / "test_outer.py").write_text(
        "import subprocess, sys\n\ndef test_it():\n"
        "    assert subprocess.run([sys.executable, '-m', 'pytest', '-q', 'inner']).returncode == 0\n", encoding="utf-8")
    ended = script(tmp_path, tool_progress.python_module(str(tool_progress.PYTHON)), tool_progress.watch(0),
                   f'PYTHONPATH={tool_progress.READERS} "{PYTHON}" -m pytest -q test_outer.py > tool.log 2>&1',
                   tool_progress.UNWATCH, f"cat {tool_progress.FILE}")
    assert "1 passed" in (tmp_path / "tool.log").read_text(encoding="utf-8")
    assert [line for line in ended.stdout.splitlines() if line.startswith("tests")] == ["tests 0 1", "tests 1 1"]


def test_a_test_tried_again_is_counted_once(tmp_path, monkeypatch):
    said, plugins = tmp_path / "said", []
    said.touch()
    monkeypatch.setenv(tool_progress.VARIABLE, str(said))
    python_progress.pytest_configure(SimpleNamespace(pluginmanager=SimpleNamespace(
        register=lambda plugin, name: plugins.append(plugin))))
    plugins[0].pytest_xdist_node_collection_finished(["cart", "total"])
    for nodeid in ("cart", "cart", "total"):
        plugins[0].pytest_runtest_logfinish(nodeid)
    assert said.read_text(encoding="utf-8").splitlines() == ["tests 0 2", "tests 1 2", "tests 1 2", "tests 2 2"]


@pytest.mark.parametrize(("argv", "told", "rest"), [
    (["python3", "-W", "error", "-m", "unittest", "discover", "-s", "my tests"], "python3 -W error -m daodan_progress",
     ["discover", "-s", "my tests"]),
    (["uv", "run", "python", "-m", "unittest"], "uv run python -m daodan_progress", []),
    (["uv", "run", "./manage.py", "test", "--parallel", "auto"],
     "uv run ./manage.py test --testrunner=daodan_progress.Runner", ["--parallel", "auto"]),
    (["coverage", "run", "--source=shop", "manage.py", "test"],
     "coverage run --source=shop manage.py test --testrunner=daodan_progress.Runner", []),
    (["django-admin", "test", "shop"], "django-admin test --testrunner=daodan_progress.Runner", ["shop"]),
    (["pytest", "-q"], None, []), (["python", "manage.py", "migrate"], None, []), (["make", "test"], None, []),
])
def test_a_command_of_unittest_or_django_is_started_with_the_reader(argv, told, rest):
    """A command that starts one of them by itself, as make does, is started as it is."""
    started = python.counted(argv)
    assert started[3:] == (["sh", *rest] if told else [])
    assert not told or f'&& exec {told} "$@"; exec {shlex.join(argv[:len(argv) - len(rest)])} "$@"' in started[2]


def counted_by_python(tmp_path: Path, shop: Path, *words: str, **env) -> list[str]:
    """What the reader wrote as a command of unittest's or Django's ran: it prints the same and ends the same with it."""
    argv = [PYTHON, *words]
    ended = script(tmp_path, tool_progress.python_module(str(tool_progress.PYTHON)),
                   f"export PYTHONPATH={tool_progress.READERS}",
                   f"( cd {shop} && exec {shlex.join(argv)} ) > plain.log 2>&1; echo $?", tool_progress.watch(0),
                   f"( cd {shop} && exec {shlex.join(python.counted(argv))} ) > told.log 2>&1; c=$?",
                   tool_progress.UNWATCH, "echo $c", **env)
    plain, told = (sorted(re.sub(r"in [\d.]+s", "", (tmp_path / log).read_text(encoding="utf-8")).splitlines())
                   for log in ("plain.log", "told.log"))
    before, *_, after = ended.stdout.splitlines()
    assert (told, after) == (plain, before)
    return (tmp_path / "said").read_text(encoding="utf-8").splitlines()


@posix
@pytest.mark.parametrize(("option", "count"), [("-B", range(4)), ("-E", ())], ids=["counted", "without-PYTHONPATH"])
def test_unittest_says_how_many_of_its_tests_have_ended(tmp_path, option, count):
    """A test that fails or is skipped has ended, that of a class that cannot be set up never starts. The tests see the
    command of the project, and no count of what they start. An interpreter that cannot find the reader has none."""
    shop = written(tmp_path / "shop", {"tests/test_cart.py": (
        "import os, sys, unittest\n\n\nclass Cart(unittest.TestCase):\n    def test_a(self):\n"
        "        print(sys.argv, sys.path[0])\n        self.assertEqual(1, 2)\n\n"
        "    def test_b(self):\n        with open('seen', 'a') as seen:\n"
        "            print(os.environ.get('DAODAN_PROGRESS', 'no count'), file=seen)\n\n"
        "    @unittest.skip('later')\n    def test_c(self):\n        pass\n\n\n"
        "class Till(unittest.TestCase):\n    @classmethod\n    def setUpClass(cls):\n        raise OSError('no till')\n\n"
        "    def test_opens(self):\n        pass\n")})
    said = counted_by_python(tmp_path, shop, option, "-m", "unittest", "discover", "-s", "tests", "--buffer")
    assert said == [f"tests {n} 4" for n in count] + [""] * bool(count)
    log = (tmp_path / "told.log").read_text(encoding="utf-8")
    assert "Ran 3 tests" in log and "-m unittest', 'discover'" in log
    assert (shop / "seen").read_text(encoding="utf-8").splitlines()[1:] == ["no count" if count else f"{tmp_path}/said"]


DJANGO_SHOP = {
    "manage.py": "import os\nimport sys\n\nif __name__ == '__main__':\n"
                 "    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'settings')\n"
                 "    from django.core.management import execute_from_command_line\n    execute_from_command_line(sys.argv)\n",
    "settings.py": "import os\n\nSECRET_KEY = 'x'\nINSTALLED_APPS = ['shop', *os.environ.get('MORE', '').split()]\n"
                   "DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}}\n"
                   "TEST_RUNNER = os.environ.get('OWN', 'django.test.runner.DiscoverRunner')\n",
    "bare.py": "from settings import *\n\nTEST_RUNNER = 'runners.Bare'\n",
    "shop/__init__.py": "",
    "shop/tests.py": "from django.test import TestCase\n\n\n" + "\n\n".join(
        f"class {name}Test(TestCase):\n    def test_a(self):\n        pass\n\n    def test_b(self):\n        pass\n"
        for name in ("Cart", "Till")),
    "runners.py": (
        "import unittest\n\nfrom django.test.runner import DiscoverRunner\n\n\n"
        "class Loud(unittest.TextTestRunner):\n    def run(self, test):\n"
        "        print('loud', test.countTestCases())\n        return super().run(test)\n\n\n"
        "class Own(DiscoverRunner):\n    test_runner = Loud\n\n"
        "    def __init__(self, *args, till=None, **options):\n        super().__init__(*args, **options)\n"
        "        print('till', till)\n\n"
        "    @classmethod\n    def add_arguments(cls, parser):\n        super().add_arguments(parser)\n"
        "        parser.add_argument('--till')\n\n"
        "    def run_suite(self, suite, **options):\n        print('own', [type(test).__name__ for test in suite])\n"
        "        return super().run_suite(suite, **options)\n\n\n"
        "class Bare:  # as the one of pytest-django\n    def __init__(self, **options):\n        pass\n\n"
        "    def run_tests(self, labels, **options):\n        print('bare', labels)\n        return 3\n"),
    **dict.fromkeys(("stand/__init__.py", "stand/management/__init__.py", "stand/management/commands/__init__.py"), ""),
    "stand/management/commands/test.py": "from django.core.management.base import BaseCommand\n\n\n"
                                         "class Command(BaseCommand):\n    def handle(self, *args, **options):\n"
                                         "        print('a test of its own')\n",
}


@posix
@lacks("django")
@pytest.mark.parametrize(("env", "words", "has", "count"), [
    ({}, "", "Ran 4 tests", 4), ({}, "--parallel 2", "Ran 4 tests", 4), ({}, "shop.tests.CartTest", "Ran 2 tests", 2),
    ({"OWN": "runners.Own"}, "--till 3", "own ['CartTest', 'CartTest', 'TillTest', 'TillTest']\nloud 4\n", 4),
    # no count: the runner the command names, one that does not run its tests as Django's, a `test` of the project's own
    ({}, "--testrunner runners.Own --till 3", "loud 4\n", 0), ({}, "--settings bare shop", "bare ('shop',)\n", 0),
    ({"MORE": "stand"}, "", "a test of its own\n", 0),
], ids=["all", "parallel", "label", "own-runner", "named-runner", "bare-runner", "own-command"])
def test_the_tests_of_django_say_how_many_have_ended(tmp_path, env, words, has, count):
    """What the project configured stays in its place."""
    shop = written(tmp_path / "shop", DJANGO_SHOP)
    said = counted_by_python(tmp_path, shop, "manage.py", "test", *words.split(), **env)
    assert said == ([f"tests {n} {count}" for n in range(count + 1)] + [""] if count else [])
    assert has in (tmp_path / "told.log").read_text(encoding="utf-8")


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


def written(root: Path, files: dict) -> Path:
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8", newline="\n")
    return root


@posix
@pytest.mark.skipif(not shutil.which("go"), reason="no Go on this machine")
def test_go_says_how_many_of_the_packages_it_tests_have_ended(tmp_path):
    """Those with tests, of their own package or beside it, one of which fails; another command line has no total."""
    test = 'package {0}\n\nimport "testing"\n\nfunc TestIt(t *testing.T) {{ {1} }}\n'
    shop = written(tmp_path / "shop", {
        "go.mod": "module shop\n\ngo 1.18\n", "main.go": "package main\n\nfunc main() {}\n",
        "cart/cart.go": "package cart\n", "cart/cart_test.go": test.format("cart", ""),
        "till/till.go": "package till\n", "till/till_test.go": test.format("till_test", 't.Fatal("1 != 2")')})
    for argv, count in ((go.ARGV, "2 2"), (["go", "test", "-short", "./..."], "2 -")):
        ended = script(tmp_path, tool_progress.watch(0, go.RUNNER, "tool.log", argv, str(shop)),
                       f"( cd {shop} && exec {shlex.join(argv)} ) > tool.log 2>&1; c=$?", "sleep 0.3",
                       tool_progress.UNWATCH, 'echo "code $c"')
        said = ended.stdout.splitlines()
        assert said[-3:] == [f"DAODAN-PROGRESS 0 packages {count}", "DAODAN-PROGRESS 0 -", "code 1"], (
            ended.stdout, (tmp_path / "tool.log").read_text(encoding="utf-8"))
        assert (said[0] == "DAODAN-PROGRESS 0 packages 0 2") is (argv == go.ARGV)


@posix
@pytest.mark.skipif(not shutil.which("cargo"), reason="no Cargo on this machine")
def test_cargo_says_how_many_tests_have_ended(tmp_path):
    """Those of the library, of the `tests` folder and of the documentation, whatever their result. With no lockfile the
    package it compiles before them is one of no total, and the count writes none: the run that follows chooses."""
    shop = written(tmp_path / "shop", {
        "Cargo.toml": '[package]\nname = "shop"\nversion = "1.0.0"\nedition = "2021"\n',
        "src/lib.rs": "/// ```\n/// assert_eq!(shop::total(), 1);\n/// ```\npub fn total() -> u32 { 1 }\n\n"
                      "#[test]\nfn sums() { println!(\"test of a total ... ok\"); }\n\n"
                      "#[test]\n#[should_panic]\nfn stops() { panic!() }\n\n"
                      '#[test]\n#[ignore = "needs a till"]\nfn pays() {}\n',
        "tests/till.rs": "#[test]\nfn opens() { assert_eq!(shop::total(), 2); }\n"})
    ended = script(tmp_path, tool_progress.watch(0, rust_tests.RUNNER, "tool.log", rust_tests.ARGV, str(shop)),
                   f"ls {shop}/Cargo.lock", f"( cd {shop} && exec {shlex.join(rust_tests.ARGV)} ) > tool.log 2>&1; c=$?",
                   "sleep 0.3", tool_progress.UNWATCH, 'echo "code $c"', CARGO_TARGET_DIR=str(tmp_path / "target"))
    said = ended.stdout.splitlines()
    assert said[-3:] == ["DAODAN-PROGRESS 0 tests 5 -", "DAODAN-PROGRESS 0 -", "code 101"], (
        said, (tmp_path / "tool.log").read_text(encoding="utf-8"))
    assert not any(line.endswith(("Cargo.lock", " 1")) for line in said)


# From 24 Node starts a file of tests with its own options, those of NODE_OPTIONS among them: every preload is there.
SEEN = ("JSON.stringify([process.argv.slice(2), process.execArgv.filter(word => !word.startsWith('--require=')),"
        " process.env.NODE_OPTIONS, process.env.DAODAN_PROGRESS || null])")


def waiting(milliseconds: int, *names: str, tests: str = "") -> dict:
    """A workspace of crates, each of which takes that long to compile once the one before it is compiled."""
    files, before = {"Cargo.toml": f'[workspace]\nmembers = {json.dumps(["wait", *names])}\nresolver = "2"\n'}, ""
    for name, code in {"wait": "#[proc_macro]\npub fn wait(time: proc_macro::TokenStream) -> proc_macro::TokenStream {\n"
                               "    std::thread::sleep(std::time::Duration::from_millis(time.to_string().parse().unwrap()));\n"
                               "    proc_macro::TokenStream::new()\n}\n",
                       **dict.fromkeys(names, f"wait::wait!({milliseconds});\n{tests}")}.items():
        files |= {f"{name}/src/lib.rs": code, f"{name}/Cargo.toml":
                  f'[package]\nname = "{name}"\nversion = "1.0.0"\nedition = "2021"\n\n'
                  + ("[lib]\nproc-macro = true\n" if name == "wait" else
                     '[dependencies]\nwait = { path = "../wait" }\n' + before)}
        before = f'{name} = {{ path = "../{name}" }}\n' if name != "wait" else ""
    return files


@posix
@pytest.mark.skipif(not shutil.which("cargo"), reason="no Cargo on this machine")
@pytest.mark.parametrize(("tool", "argv", "first", "second"), [
    (rust_tests.RUNNER, rust_tests.ARGV, ["packages 5 7", "tests 4 -"], ["packages 2 -", "tests 4 -"]),
    ("cargo", ["cargo", "build"], ["packages 3 5"], ["packages 1 -"]),
    ("cargo check", rust.CHECK.split(), ["packages 6 7"], ["packages 6 7"])], ids=["test", "build", "check"])
def test_cargo_says_how_many_of_the_packages_it_compiles(tmp_path, tool, argv, first, second):
    """Those of its own selection. `stand`, which `cart` needs for a build script it does not have, is in the total and
    never compiled, and of a build the package under way as it ends is not counted. The second time a test and a build
    compile what changed, of which nothing says the total, while a check has a message for the others too."""
    files = waiting(600, "cart", "till", "shop", "yard", tests="#[test]\nfn sums() {}\n")
    files["Cargo.toml"] += 'default-members = ["shop"]\nexclude = ["stand", "fair"]\n'
    files["cart/Cargo.toml"] += '\n[build-dependencies]\nstand = { path = "../stand" }\n'
    files["shop/Cargo.toml"] += '\n[dev-dependencies]\nfair = { path = "../fair" }\n'
    for name in ("stand", "fair"):
        files |= {f"{name}/src/lib.rs": "", f"{name}/Cargo.toml":
                  f'[package]\nname = "{name}"\nversion = "1.0.0"\nedition = "2021"\n'}
    shop = written(tmp_path / "shop", files)
    ended = script(tmp_path, f"( cd {shop} && cargo fetch ) 2> fetch.log", *[line for n in range(2) for line in (
        tool_progress.watch(n, tool, f"tool-{n}.log", argv, str(shop)),
        f"( cd {shop} && exec {shlex.join(argv)} ) > tool-{n}.log 2>{'errors.log' if tool == 'cargo check' else '&1'}; c=$?",
        "sleep 0.3", tool_progress.UNWATCH, f'echo "code $c"; touch {shop}/till/src/lib.rs')])
    for said, lasts in zip(ended.stdout.split("code 0\n"), (first, second)):
        counts = {}
        for words in map(str.split, said.splitlines()):
            if len(words) == 5:
                counts.setdefault(words[2], []).append(" ".join(words[2:]))
        assert [every[-1] for every in counts.values()] == lasts, ended.stdout
        assert len(counts["packages"]) > 1 and counts["packages"] == sorted(counts["packages"])
        assert len({line.split()[2] for line in counts["packages"]}) == 1


def counted_by_node(tmp_path: Path, shop: Path, command: str) -> tuple[list[str], list[subprocess.CompletedProcess]]:
    """What the reader of the tools of Node wrote as the project's `command` ran, and the command without and with it: it
    ends the same, and leaves the same lines in the file `seen`."""
    (tmp_path / "node_modules").mkdir()
    reader, said = shutil.copy(tool_progress.NODE, tmp_path / tool_progress.NODE_NAME), tmp_path / "said"
    ran = []
    for given in ({}, {tool_progress.VARIABLE: str(said), "NODE_OPTIONS": f"--no-deprecation --require {reader}"}):
        (shop / "seen").unlink(missing_ok=True)
        said.write_text("", encoding="utf-8")
        ended = subprocess.run(["sh", "-c", command], capture_output=True, text=True, timeout=120, cwd=shop,
                               env={**os.environ, "CI": "true", "NODE_OPTIONS": "--no-deprecation", **given})
        ran.append((ended, sorted((shop / "seen").read_text(encoding="utf-8").splitlines())))
    (plain, before), (told, after) = ran
    assert (plain.returncode, before) == (told.returncode, after) and before, told.stdout + told.stderr
    return said.read_text(encoding="utf-8").splitlines(), [plain, told]


def files_of_tests(head: str) -> dict:
    """Three, one of which has a test that fails. Each leaves in the file `seen` what it sees."""
    return {f"part{n}.test.js": f"{head}test('part{n}', () => {{ fs.appendFileSync('seen', '{n}' + {SEEN} + '\\n') }})\n"
                                + "test('bad', () => { throw new Error('1 != 2') })\n" * (n == 2) for n in range(1, 4)}


OWN = "class { constructor() { require('fs').appendFileSync('seen', 'the reporter of the project\\n') } }"
NODE_SHOPS = {  # the first version that is counted, the test script, the head of a test file, the configuration, the count
    "vitest": ((3, 0), "vitest run", "import { test } from 'vitest'\nimport fs from 'fs'\n", {
        "vitest.config.mjs": "export default { test: { reporters: ['default', new URL('own.cjs', import.meta.url).pathname] } }"},
        ["files 0 3", "files 1 3", "files 2 3", "files 3 3"]),
    "jest": ((20, 0), "jest --runInBand", "const fs = require('fs')\n", {
        "jest.config.js": "module.exports = { reporters: ['default', '<rootDir>/own.cjs'] }"},
        ["files 0 3", "files 1 3", "files 2 3", "files 3 3"]),
    # the test that fails is tried again, and counts once
    "playwright": ((1, 63), "playwright test --workers=1", "const { test } = require('@playwright/test')\nconst fs = require('fs')\n", {
        "playwright.config.js": "module.exports = { retries: 1, reporter: [['list'], ['./own.cjs']] }"},
        ["tests 0 4", "tests 1 4", "tests 2 4", "tests 3 4", "tests 3 4", "tests 4 4"]),
}


@posix
@node
@pytest.mark.parametrize("tool", NODE_SHOPS)
def test_a_tool_of_node_says_how_many_of_its_tests_have_ended(tmp_path, tool):
    """From the project's own script, with a reporter of its own and a test that fails. An older version says nothing.
    Either way the tests see the command line and the options of Node that they see without the reader."""
    if not (NODE_MODULES / tool).is_dir():
        pytest.skip(f"no {tool} in DAODAN_TRY_NODE")
    version = json.loads((NODE_MODULES / tool / "package.json").read_text(encoding="utf-8"))["version"].split(".")
    since, command, head, configuration, told = NODE_SHOPS[tool]
    shop = written(tmp_path / "shop", {
        "package.json": json.dumps({"name": "shop", "scripts": {"test": command}}), "own.cjs": f"module.exports = {OWN}",
        **configuration, **files_of_tests(head)})
    (shop / "node_modules").symlink_to(NODE_MODULES)
    said, (_, ended) = counted_by_node(tmp_path, shop, "npm test")
    assert said == ([*told, ""] if tuple(map(int, version[:2])) >= since else []), ended.stdout


@posix
@node
@pytest.mark.parametrize(("tool", "knows", "configured", "words", "after"), [
    ("vitest", "onTestRunStart", [["dot", {}], ["junit", {}]], "run -- cart",
     "run --reporter=dot --reporter=junit --reporter=READER -- cart"),
    ("vitest", "onTestRunStart", [["junit", {"outputFile": "x"}]], "run --reporter dot", "run --reporter dot --reporter=READER"),
    ("vitest", "onTestRunStart", [["dot", {}], ["junit", {"outputFile": "x"}]], "run", "run"),
    ("vitest", "onTestRunStart", [["./own.mjs", {}]], "run", "run"),
    ("vitest", "onTestRunStart", [{"an object": "of the configuration"}], "run", "run"),
    ("vitest", "onFinished", [["default", {}]], "run", "run"),
    ("jest", "", None, "--ci", "--ci --reporters=default --reporters=READER"),
    ("jest", "", [["default", {}], ["/work/own.js", {"to": "x"}]], "--ci", "--ci"),
    ("playwright", "--add-reporter <reporter>", None, "test --reporter=html", "test --reporter=html --add-reporter=READER"),
    ("playwright", "--add-reporter <reporter>", None, "show-report", "show-report"),
    ("playwright", "--reporter <reporter>", None, "test", "test"),
])
def test_the_reporter_of_a_tool_of_node_takes_the_place_of_no_other(tmp_path, tool, knows, configured, words, after):
    """What a tool's command line gets, by what the tool answers of itself: the reporters of the project stay, or there
    is no count. What the project's configuration prints, or leaves running, does not spoil the answer. A reader that
    fails stops nothing."""
    program = (f"if (process.argv.includes('--help')) {{ console.log({json.dumps(knows)}); process.exit() }}\n"
               "if (process.argv.includes('--showConfig')) {\n  console.log('the configuration says a word')\n"
               f"  console.log(JSON.stringify({{ globalConfig: {{ reporters: {json.dumps(configured)} }} }}, null, 2)); process.exit()\n}}\n"
               "console.log(process.argv.slice(2).join(' '))\n"
               "const own = process.argv.find(word => word.includes('javascript_progress'))\n"
               "if (own) { const One = require(own.split('=')[1]); const one = new One(); one.onRunStart(); one.onEnd() }\n"
               f"require('fs').writeFileSync('seen', {SEEN})\n")
    shop = written(tmp_path / "shop", {
        f"node_modules/{tool}/package.json": json.dumps({"name": tool, "bin": {tool: "bin/main.js"}}),
        f"node_modules/{tool}/bin/main.js": program, f"node_modules/{tool}/dist/chunks/cli.js": f"// {knows}\n",
        f"node_modules/{tool}/dist/node.js": "exports.parseCLI = words => ({ options: words })\nexports.resolveConfig = "
            "async () => { console.log('the configuration says a word'); setInterval(() => {}, 1000)\n"
            f"  return {{ test: {{ reporters: {json.dumps(configured)} }} }} }}\n"})
    said, (_, ended) = counted_by_node(tmp_path, shop, f"node node_modules/{tool}/bin/main.js {words}")
    reader = str(tmp_path / tool_progress.NODE_NAME)
    assert ended.stdout == after.replace("READER", reader) + "\n" and said == ([""] if "READER" in after else [])


def timeless(text: str) -> str:
    """What Node printed, without the times it took and the number of its process."""
    return re.sub(r"(duration_ms:? |time=\"|timestamp=\"|hostname=\"|\(node:|\()[^ \")]+(ms)?", r"\1", text)


@posix
@node
@pytest.mark.parametrize(("command", "files"), [
    ("npm test", 3),
    ("node --test --test-reporter tap empty.js", 1),
    ("node --test --test-reporter=./own.cjs --test-reporter-destination=stderr -- -odd.js", 1),
    ("node --test --test-reporter=spec --test-reporter=junit --test-reporter-destination=stdout"
     " --test-reporter-destination=stderr", 3),
    ("node --test --experimental-test-coverage --test-name-pattern=part", 3),
    ('NODE_OPTIONS="--test-reporter=dot $NODE_OPTIONS" node --test', 3),
    ("node --test --test-concurrency=1 part1.test.js stops.js", 2),
    # no count: Node refuses the first, the tests of the second are in one process, the third can have other reporters
    ("node --test --test-reporter=spec --test-reporter=tap", 0),
    ("node --test --experimental-test-isolation=none", 0),
    ("node --test --experimental-default-config-file", 0),
], ids=["npm", "reporter", "destination", "two-reporters", "coverage", "environment", "stopped", "refused", "one-process",
        "configured"])
def test_the_runner_of_node_says_how_many_of_its_files_have_ended(tmp_path, command, files):
    """It starts over with one more reporter and prints the same, also when a test stops it. An older Node (before 22.15)
    cannot, and says nothing."""
    shop = written(tmp_path / "shop", {
        "package.json": json.dumps({"name": "shop", "scripts": {"test": "node --test"}}),
        "node.config.json": json.dumps({"test": {"test-reporter": "dot", "test-reporter-destination": "stdout"}}),
        "own.cjs": "module.exports = async function* (events) { for await (const { type } of events) yield type + ' ' }\n",
        "empty.js": "", "-odd.js": "",
        "stops.js": "const { test } = require('node:test')\ntest('stops', () => { process.kill(process.ppid)\n"
                    "  return new Promise(done => setTimeout(done, 60000)) })\n",
        **files_of_tests("const { test } = require('node:test')\nconst fs = require('fs')\n")})
    said, (plain, told) = counted_by_node(tmp_path, shop, f"{command}; c=$?; echo $c >> seen; exit $c")
    can = subprocess.run(["node", "-p", "typeof process.execve"], capture_output=True, text=True).stdout == "function\n"
    assert list(dict.fromkeys(filter(None, said))) == [f"files {n} {files}" for n in range(files + 1)] * (can and files > 0)
    assert not said or not said[-1] or "stops" in command
    for before, after in ((plain.stdout, told.stdout), (plain.stderr, told.stderr)):
        assert timeless(before) == timeless(after)


@posix
@node
def test_the_runner_of_node_counts_a_file_once_all_its_tests_have_ended(tmp_path):
    """And says how many files there are before the first test ends."""
    read = ("async () => { await new Promise(done => setTimeout(done, 400))\n"
            "  fs.appendFileSync('read', fs.readFileSync('../said') + '-\\n') }")
    test = f"const {{ test }} = require('node:test')\nconst fs = require('fs')\ntest('one', {read})\ntest('two', {read})\n"
    shop = written(tmp_path / "shop", {"cart.test.js": test, "till.test.js": test})
    said, _ = counted_by_node(tmp_path, shop, "node --test --test-concurrency=1; echo $? >> seen")
    reads = (shop / "read").read_text(encoding="utf-8").split("-\n")[4:-1]  # the first four without the reader
    assert reads == (["files 0 2\n"] * 2 + ["files 0 2\nfiles 1 2\n"] * 2 if said else [""] * 4)


MODULE = """<project xmlns="http://maven.apache.org/POM/4.0.0"><modelVersion>4.0.0</modelVersion>
<groupId>shop</groupId><artifactId>{name}</artifactId><version>1</version><packaging>{packaging}</packaging>
<properties><maven.compiler.release>17</maven.compiler.release><project.build.sourceEncoding>UTF-8</project.build.sourceEncoding></properties>
<build><plugins><plugin><artifactId>maven-resources-plugin</artifactId><version>3.3.1</version></plugin>
<plugin><artifactId>maven-compiler-plugin</artifactId><version>3.13.0</version></plugin>
<plugin><artifactId>maven-surefire-plugin</artifactId><version>3.5.2</version></plugin></plugins></build>{more}</project>
"""


def needs(*packages: str) -> str:
    one = "<dependency><groupId>{}</groupId><artifactId>{}</artifactId><version>{}</version></dependency>"
    return "<dependencies>" + "".join(one.format(*package.split(":")) for package in packages) + "</dependencies>"


def classes(surefire: str, package: str, test: str) -> dict[str, str]:
    """Three classes of two tests, of which one fails."""
    return {"pom.xml": MODULE.replace("3.5.2", surefire).format(name="shop", packaging="jar", more=needs(package)),
            **{f"src/test/java/{name}Test.java": f"public class {name}Test {{ @{test} public void sums() {{ }}\n"
               f"@{test} public void fails() {{ throw new AssertionError(); }} }}\n" for name in ("Cart", "Till", "Web")}}


JUPITER = ("org.junit.jupiter:junit-jupiter:5.11.4", "org.junit.platform:junit-platform-launcher:1.11.4")
NEEDS = needs(*JUPITER)
OWN_PATH = ("<profiles><profile><id>own</id><activation><property><name>own</name></property></activation><properties>"
            "<maven.test.additionalClasspath>${project.basedir}/own</maven.test.additionalClasspath></properties>"
            "</profile></profiles>")
JVM_SHOPS = {
    # five planned: the one with values counts once, the one of a disabled class ends with it, and those that a test
    # starts, in its JVM or in a Maven, count nothing
    "tests": {"pom.xml": MODULE.format(name="shop", packaging="jar", more=NEEDS + OWN_PATH), "own/own.txt": "",
              "inner/pom.xml": MODULE.format(name="inner", packaging="pom", more=""),
              "settings.gradle": "rootProject.name = 'shop'\n", "build.gradle":
              "plugins { id 'java' }\nrepositories { mavenLocal(); mavenCentral() }\n"
              "def launcher = 'org.junit.platform:junit-platform-launcher:1.11.4'\n"
              "dependencies { testImplementation 'org.junit.jupiter:junit-jupiter:5.11.4'; testCompileOnly launcher\n"
              "  if (!project.hasProperty('bare')) testRuntimeOnly launcher }\n"
              "tasks.register('again', Test) { classpath = sourceSets.test.runtimeClasspath\n"
              "  testClassesDirs = sourceSets.test.output.classesDirs }\n"
              "tasks.withType(Test) { useJUnitPlatform(); maxParallelForks = (findProperty('forks') ?: 1) as int }\n",
              "src/test/java/shop/CartTest.java": """package shop;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.fail;
import static org.junit.platform.engine.discovery.DiscoverySelectors.selectMethod;

import org.junit.jupiter.api.Disabled;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.junit.platform.launcher.core.LauncherDiscoveryRequestBuilder;
import org.junit.platform.launcher.core.LauncherFactory;

class CartTest {
    @Test void sums() { assertEquals(System.getProperty("own") != null, getClass().getResource("/own.txt") != null); }
    @Test void fails() { fail("1 != 2"); }
    @Disabled @Nested class Later { @Test void waits() { } }
    @ParameterizedTest @ValueSource(ints = {1, 2, 3}) void each(int n) { }
    @Test void starts() throws Exception {
        LauncherFactory.create().execute(LauncherDiscoveryRequestBuilder.request()
            .selectors(selectMethod("shop.CartTest#sums")).build());
        new ProcessBuilder("mvn", "-B", "-f", "inner/pom.xml", "validate").redirectErrorStream(true)
            .redirectOutput(ProcessBuilder.Redirect.DISCARD).start().waitFor();
    }
}
"""},
    # Surefire runs JUnit 4 and TestNG on the Platform from 3.6.0, and from 3.6.1 makes a plan for each class of JUnit 3
    # and 4: none of them is the whole
    "junit4-old": classes("3.5.2", "junit:junit:4.13.2", "org.junit.Test"),
    "junit4": classes("3.7.0", "junit:junit:4.13.2", "org.junit.Test"),
    "testng": classes("3.7.0", "org.testng:testng:7.10.2", "org.testng.annotations.Test"),
    # and the one class of JUnit 4 of a project that has others is not a plan of its own
    "mixed": {"pom.xml": MODULE.replace("3.5.2", "3.7.0").format(name="shop", packaging="jar", more=needs(
                  *JUPITER, "org.junit.vintage:junit-vintage-engine:5.11.4")),
              "src/test/java/CartTest.java": "class CartTest { @org.junit.jupiter.api.Test void sums() { } }\n",
              "src/test/java/TillTest.java": "public class TillTest { @org.junit.Test public void fails() { org.junit.Assert.fail(); } }\n"},
    # the first module has a test, the second fails, and the one that needs it is skipped
    "modules": {"pom.xml": MODULE.format(name="shop", packaging="pom", more="<modules>" + "".join(
                    f"<module>{name}</module>" for name in ("cart", "till", "web")) + "</modules>"),
                "cart/pom.xml": MODULE.format(name="cart", packaging="jar", more=NEEDS),
                "cart/src/test/java/SumTest.java": "class SumTest { @org.junit.jupiter.api.Test void sums() { } }\n",
                "till/pom.xml": MODULE.format(name="till", packaging="jar", more=""),
                "till/src/main/java/Till.java": "class Till { not java }\n",
                "web/pom.xml": MODULE.format(name="web", packaging="jar", more=needs("shop:till:1"))},
}
PLANNED = [f"tests {n} 5" for n in range(6)] + ["-"]
RUN, TASKS = "gradle --no-daemon --console=plain --continue test", [*(f"tasks {n} 7" for n in range(1, 8)), ""]


def printed(log: Path) -> list[str]:
    """The lines of a build's log without its downloads, its seconds and its hour, nor Gradle's of a task, which it
    prints again when something else comes between, and of its first run."""
    text = re.sub(r"Welcome to Gradle.*?/release-notes.html", "", log.read_text(encoding="utf-8"), flags=re.S)
    lines = re.sub(r"[\d.:]+ ?(min|ms|s)\b|(Total time|Finished at): .*", "", text).splitlines()
    return sorted(line for line in lines if line and not re.match(r"Download|Picked up |> Task ", line))


@posix
@pytest.mark.skipif(os.environ.get("DAODAN_TRY_JVM") != "1" or not JAVAC, reason="DAODAN_TRY_JVM=1 where a JDK is")
@pytest.mark.parametrize(("shop", "command", "told"), [
    ("modules", "mvn -B -fae test", ["modules 0 4", "modules 1 4", "modules 2 4", "modules 3 4", "modules 4 4", ""]),
    ("tests", "mvn -B test", ["-", "-", *PLANNED, "-", ""]),
    ("tests", "mvn -B test -Dsurefire.rerunFailingTestsCount=1", ["-", "-", *PLANNED, "tests 5 -", "tests 6 -", "-", "-", ""]),
    ("junit4-old", "mvn -B test", ["-", "-", "-", ""]),
    ("junit4", "mvn -B test", ["-", "-", *(line for n in (0, 2, 4) for line in (*(f"tests {n + one} -" for one in range(3)), "-")),
                               "-", ""]),
    ("testng", "mvn -B test", ["-", "-", *(f"tests {n} 6" for n in range(7)), "-", "-", ""]),
    ("mixed", "mvn -B test", ["-", "-", "tests 0 2", "tests 1 2", "tests 2 2", "-", "-", ""]),
    ("tests", "mvn -B test -DforkCount=2", ["-", "-", ""]),  # each of the two JVMs would count its own
    ("tests", "mvn -B test -Down", ["-", "-", "-", ""]),  # the class path it asks for stays
    ("tests", RUN, [*TASKS[:-2], *PLANNED, *TASKS[-2:]]),
    ("tests", f"{RUN} --configuration-cache", [*TASKS[:-2], *PLANNED, *TASKS[-2:]]),
    ("tests", f"{RUN} -Pforks=2", TASKS),
    ("tests", f"{RUN} -Pbare", TASKS),  # Gradle's own launcher
    ("tests", f"{RUN} again", [*(f"tasks {n} 8" for n in range(1, 9)), ""]),
], ids=["modules", "tests-maven", "again-maven", "junit4-old-maven", "junit4-maven", "testng-maven", "mixed-maven",
        "forks-maven", "own-maven", "tests-gradle", "cached-gradle", "forks-gradle", "launcher-gradle", "two-gradle"])
def test_a_build_of_the_jvm_says_how_many_of_its_modules_or_tests_have_ended(tmp_path, shop, command, told):
    """With the lines that the preparation runs, on a copy of this machine's Maven. The build ends as without the
    readers, and prints the same."""
    if not (tool := shutil.which(command.split()[0])):
        pytest.skip(f"no {command.split()[0]} on this machine")
    written(tmp_path / "shop", JVM_SHOPS[shop])
    home, maven = tmp_path / "home", tmp_path / "maven"
    if shutil.which("mvn"):
        shutil.copytree(Path(shutil.which("mvn")).resolve().parents[1], maven)
    written(home / ".gradle", {"init.d/daodan-progress.gradle": jvm_prep.GRADLE_PROGRESS,
                               "daodan-progress.gradle": jvm_prep.GRADLE_TASKS})
    (home / ".m2").symlink_to(Path.home() / ".m2")
    readers = "\n".join((jvm_prep.READER, jvm_prep.MAVEN_READER, jvm_prep.TESTS_READER))
    ended = script(tmp_path, f"cp -r shop fresh; ( cd shop && {command} ) > plain.log 2>&1; plain=$?",
                   "rm -rf shop; mv fresh shop", readers.replace(jvm_prep.JDK_HOME, str(Path(JAVAC).resolve().parents[1])),
                   tool_progress.watch(0), f"( cd shop && {command} ) > tool.log 2>&1; c=$?", "cp said counted",
                   tool_progress.UNWATCH, 'echo "$plain $c"', HOME=str(home), GRADLE_USER_HOME=str(home / ".gradle"),
                   PATH=os.pathsep.join((f"{maven}/bin", str(Path(tool).parent), os.environ["PATH"])),
                   JAVA_TOOL_OPTIONS=f"{os.environ.get('JAVA_TOOL_OPTIONS', '')} -Duser.home={home}")
    log = (tmp_path / "tool.log").read_text(encoding="utf-8")
    assert ended.stdout.splitlines()[-1] == "1 1", log
    assert (tmp_path / "counted").read_text(encoding="utf-8").split("\n")[:-1] == told, log
    assert printed(tmp_path / "plain.log") == printed(tmp_path / "tool.log")


@posix
@pytest.mark.parametrize(("javac", "jars", "named"), [("true", "a.jar", True), ("false", "a.jar", False), ("true", "", False)])
def test_a_reader_of_the_jvm_is_named_to_its_tool_only_once_it_is_compiled(tmp_path, javac, jars, named):
    """A name whose class is not there would stop the tests of the project."""
    written(tmp_path, {"bin/javac": f"#!/bin/sh\n{javac}\n"})
    (tmp_path / "bin/javac").chmod(0o755)
    script(tmp_path, jvm_prep.READER.replace(jvm_prep.JDK_HOME, str(tmp_path)), f"daodan_reader Tests '{jars}' services/Listener Tests",
           HOME=str(tmp_path))
    assert (tmp_path / ".daodan-progress/Tests/services/Listener").is_file() is named


PROJECT = ("<Project Sdk=\"Microsoft.NET.Sdk\">\n  <PropertyGroup>{}\n    <TargetFramework>net$(BundledNETCoreAppTargetFrameworkVersion)"
           "</TargetFramework>\n  </PropertyGroup>\n  <ItemGroup>{}</ItemGroup>\n</Project>\n")
XUNIT = {"Microsoft.NET.Test.Sdk": "17.12.0", "xunit": "2.9.3", "xunit.runner.visualstudio": "2.8.2"}
MSTEST = {"MSTest.TestAdapter": "3.6.4", "MSTest.TestFramework": "3.6.4"}


def packages(**named: str) -> str:
    return "".join(f'\n    <PackageReference Include="{name}" Version="{version}" />' for name, version in named.items())


def dotnet_suite(name: str, framework: str, kind: str, test: str, skipped: str, each: str) -> str:
    """Six tests in the words of a framework. The first leaves a mark each time it runs."""
    return f"""namespace {name} {{
    using {framework};
    {kind}public class CartTest {{
        [{test}] public void Sums() {{ System.IO.File.AppendAllText(System.Environment.GetEnvironmentVariable("RAN"), "x"); }}
        [{test}] public void Fails() {{ throw new System.Exception("1 != 2"); }}
        [{skipped}] public void Waits() {{ }}
        [{each}] public void Each(int n) {{ }}
    }}
}}
"""


THREE = dotnet_suite("Three", "Microsoft.VisualStudio.TestTools.UnitTesting", "[TestClass] ", "TestMethod",
                     "TestMethod, Ignore", "TestMethod, DataRow(1), DataRow(2), DataRow(3)")
DOTNET_SHOPS = {
    "vstest": {"shop.csproj": PROJECT.format("", packages(**XUNIT, **MSTEST, **{
                   "NUnit": "4.3.2", "NUnit3TestAdapter": "4.6.0"})), "Three.cs": THREE,
               "One.cs": dotnet_suite("One", "Xunit", "", "Fact", 'Fact(Skip = "no till")',
                                      "Theory, InlineData(1), InlineData(2), InlineData(3)"),
               "Two.cs": dotnet_suite("Two", "NUnit.Framework", "", "Test", 'Test, Ignore("no till")',
                                      "TestCase(1), TestCase(2), TestCase(3)")},
    "hidden": {"shop.csproj": PROJECT.format("", packages(**XUNIT)), "Hidden.cs": """using System;
public class Hidden {
    [Xunit.Fact] public void Is() {
        Xunit.Assert.Null(Environment.GetEnvironmentVariable("DAODAN_PROGRESS"));
        Xunit.Assert.Null(Environment.GetEnvironmentVariable("CustomAfterMicrosoftCommonTargets"));
    }
}
"""},
    # the older way to Microsoft.Testing.Platform, which the SDK 10 refuses
    "platform": {"shop.csproj": PROJECT.format(
                     "<OutputType>Exe</OutputType><EnableMSTestRunner>true</EnableMSTestRunner>"
                     "<TestingPlatformDotnetTestSupport>true</TestingPlatformDotnetTestSupport>", packages(**MSTEST)),
                 "Three.cs": THREE},
}


@pytest.fixture(scope="module")
def shops(tmp_path_factory):
    """The projects of .NET, built once."""
    folder = tmp_path_factory.mktemp("dotnet")
    for name, files in DOTNET_SHOPS.items():
        built = subprocess.run(["dotnet", "build", "-nologo"], cwd=written(folder / name, files), capture_output=True, text=True)
        assert built.returncode == 0, built.stdout
    return folder


@posix
@pytest.mark.skipif(os.environ.get("DAODAN_TRY_DOTNET") != "1", reason="DAODAN_TRY_DOTNET=1 where an SDK of .NET is")
@pytest.mark.parametrize(("shop", "command", "told"), [
    ("vstest", "dotnet test --no-build", [f"tests {n} 18" for n in range(19)]),
    ("vstest", "dotnet test --no-build --logger trx", [f"tests {n} 18" for n in range(19)]),
    ("vstest", "dotnet test --no-build --filter FullyQualifiedName~Each", [f"tests {n} -" for n in range(1, 10)]),
    ("vstest", "dotnet test", [f"tests {n} -" for n in range(1, 19)]),
    ("hidden", "dotnet test --no-build", ["tests 0 1", "tests 1 1"]),
    ("platform", "dotnet test --no-build", []),
    ("bare", "dotnet test --no-build", []),
], ids=["whole", "own-logger", "filter", "builds", "hidden", "platform", "no-logger"])
def test_the_tests_of_dotnet_say_how_many_have_ended(tmp_path, shops, shop, command, told):
    """Those of xUnit, NUnit and MSTest, with the lines that the scripts run. The run ends as without the logger, prints
    the same and runs its tests once: the list runs none. One that builds compiles nothing again. A test sees nothing of
    Daodan's."""
    seen = 'stat -c %Y obj/*/*/shop.dll; cat "$RAN" 2> /dev/null | wc -c'
    lines = "\n".join((dotnet_prep.READER, f"cd {shops / shop.replace('bare', 'vstest')}",
                       "" if shop == "bare" else "daodan_logger . >&2",
                       f"{command} > {tmp_path}/plain.log 2>&1; plain=$?", seen, tool_progress.watch(0),
                       f"( {dotnet_prep.counted(shlex.split(command))}{command} ) > {tmp_path}/tool.log 2>&1; c=$?",
                       f"cp {tool_progress.FILE} {tmp_path}/counted", tool_progress.UNWATCH, seen, 'echo "$((plain - c))"'))
    ended = script(tmp_path, lines.replace(dotnet_prep.PROGRESS, f"{tmp_path}/progress"), RAN=str(tmp_path / "ran"),
                   DOTNET_SYSTEM_GLOBALIZATION_INVARIANT="1")
    plain, log = (re.sub(r"\[?[<\d][\d:. ]*m?s\b\]?|\[xUnit.net [\d:.]+\]|Results File: .*", "",
                         (tmp_path / name).read_text(encoding="utf-8")) for name in ("plain.log", "tool.log"))
    compiled, once, *_, again, twice, codes = ended.stdout.splitlines()
    assert (codes, compiled, 2 * int(once)) == ("0", again, int(twice)), (ended.stdout, ended.stderr, log)
    assert (tmp_path / "counted").read_text(encoding="utf-8").splitlines() == told, (ended.stderr, log)
    assert sorted(plain.splitlines()) == sorted(log.splitlines())


def test_the_scripts_watch_the_tools_that_say_how_far_they_are():
    """Each integration by its own script: a watch is always ended."""
    meson = {"root": ".", "argv": ["meson", "test"], "runner": "meson", "build": "meson"}
    gradle = {"root": "shop", "tool": "gradle", "runner": "gradle", "argv": ["gradle", "test"]}
    suites = [{"root": ".", "runner": "pytest", "argv": ["-m", "pytest"], "env": None, "manager": None, "install": False},
              {"root": "api", "runner": "tox", "argv": ["tox"], "env": None, "manager": None, "install": False},
              {"root": "till", "runner": "unittest", "argv": ["-m", "unittest"], "env": None, "manager": None, "install": False},
              {"root": "web", "runner": "django test", "argv": ["uv", "run", "manage.py", "test"], "script": True, "env": None,
               "manager": None, "install": False}]
    built = {"root": "web", "argv": ["npm", "start"], "runner": "npm", "mode": "start", "declared_in": "package.json",
             "surface": "web", "port": 3000, "build": {"argv": ["npm", "run", "build"], "runner": "npm"}}
    linked, crate = ({"root": "till", "argv": ["till"], "runner": argv[0], "mode": "start", "declared_in": "meson.build",
                      "surface": "cli", "build": {"argv": argv, "runner": argv[0]}}
                     for argv in (["meson", "compile", "-C", "build"], ["cargo", "build"]))
    prepared, tested = jvm.scripts(gradle, 2)
    checked = [{"path": "t", "runner": "pytest", "argv": ["pytest"]}, {"path": "go.mod", "runner": go.RUNNER, "argv": go.ARGV},
               {"path": "package.json", "runner": "jest", "script": "test"},
               {"path": "Api.csproj", "runner": dotnet.RUNNER, "argv": ["dotnet", "test"], "root": "api"},
               {"path": "manage.py", "runner": "django test", "argv": ["python", "manage.py", "test"]}]
    scripted = [{"root": "web", "runner": "vitest", "declared_in": "web/package.json#scripts.test"},
                {"root": ".", "runner": "turbo", "declared_in": "package.json#scripts.test"},
                {"root": "till", "runner": "node:test", "declared_in": "till/package.json#scripts.test"}]
    texts = {"cargo": rust.scripts([".", "api"], [])[1], "gradle": tested,
             "meson": clang.scripts({"runs": [meson]}, {})[1],
             "go": go.scripts({"runs": [{"root": "api", "runner": go.RUNNER, "argv": go.ARGV}]})[1],
             "rust": rust_tests.scripts({"runs": [{"root": "api", "runner": rust_tests.RUNNER, "argv": rust_tests.ARGV}]})[1],
             "modules": "\n".join(module_runtime.test_lines({"root": ".", "verify": checked}, 1, {}, "/out")),
             "node": javascript.scripts({"runs": scripted}, [])[1],
             "dotnet": dotnet.scripts([{"root": "api", "project": "api/Api.csproj", "argv": ["dotnet", "test", "Api.csproj"]}], [])[1],
             "builds": runner.build_scripts({"apps": [built, linked, crate]}, [])[1],
             "python": python.scripts({"runs": suites, "gaps": []})[1]}
    for name, text in texts.items():
        lines = [line.strip() for line in text.splitlines()]
        watched = [line for line in lines if line.startswith("daodan_watch ")]
        assert watched and len(watched) == lines.count(tool_progress.UNWATCH), name
    assert "daodan_watch 1 " in texts["cargo"] and "daodan_watch 2 " in tested and "DAODAN_RUN=2" in prepared
    assert tool_progress.watch(1, "meson", f"{runner.OUT}/build-1.log") in texts["builds"]
    assert tool_progress.watch(2, "cargo", f"{runner.OUT}/build-2.log", ["cargo", "build"], "/work/till") in texts["builds"]
    assert tool_progress.watch(0, "meson", "$OUT/tests-0.log") in texts["meson"]
    assert tool_progress.watch(0, rust_tests.RUNNER, "$OUT/tests-0.log", rust_tests.ARGV, "/work/api") in texts["rust"]
    assert tool_progress.watch(1, "cargo check", "$OUT/check-1.json", rust.CHECK.split(), "/work/api") in texts["cargo"]
    assert tool_progress.watch(0, go.RUNNER, "$OUT/tests-0.log", go.ARGV, "/work/api") in texts["go"]
    assert tool_progress.watch(1, go.RUNNER, "/out/verify-1-1.log", go.ARGV, "/work") in texts["modules"]
    assert all("go list" in texts[name] for name in ("go", "modules"))
    assert all("cargo tree" in texts[name] for name in ("rust", "cargo", "builds"))
    # The tools of Node one at a time: under Turborepo more of them would count at once.
    assert [f"daodan_watch {n} " in texts["node"] for n in range(3)] == [True, False, True]
    assert "${DAODAN_PROGRESS:+ --require /daodan/state/in/node_modules/javascript_progress.cjs}" in texts["node"]
    assert [tool_progress.NODE_NAME in line for line in texts["modules"].splitlines() if " && timeout -k " in line] == [
        False, False, True, False, False]
    assert texts["modules"].count(f" && export {dotnet_prep.WATCHED} && timeout -k ") == 1  # the test that builds has no list
    assert dotnet_prep.after_prepare([{"root": ".", "verify": checked}]) == [dotnet_prep.READER, "daodan_logger /work/api >&2"]
    assert dotnet_prep.after_prepare([{"root": ".", "verify": checked[:3]}]) == []
    assert "exec python -m daodan_progress " in texts["python"]
    assert all(f"exec {command} manage.py test --testrunner=daodan_progress.Runner " in texts[name]
               for name, command in (("python", "uv run"), ("modules", "python")))
    assert jvm_prep.GRADLE_TASKS in jvm_prep.HEAD and tool_progress.FUNCTIONS in jvm_prep.HEAD
    assert jvm_prep.PREPARE.endswith(jvm_prep.READER + jvm_prep.MAVEN_READER)
    # The reader of the tests once the build has fetched their launcher, for the builds that have the one or the other.
    for tool, before in (("gradle", "step compile"), ("maven", "step providers"), ("ant", None), ("sbt", None)):
        prepared = jvm.scripts({"root": ".", "tool": tool, "runner": tool, "argv": [tool, "test"]})[0]
        assert (jvm_prep.TESTS_READER in prepared.partition(before)[2]) if before else jvm_prep.TESTS_READER not in prepared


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


CART = "#include <stdlib.h>\n#include <unistd.h>\nint main(int count, char **words) { return sleep(3 * atoi(words[1])); }\n"


def packaged(test: str, head: str, **needs: str) -> dict:
    """A package whose `test` script runs four files, one after the other."""
    return {"package.json": json.dumps({"name": "shop", "version": "1.0.0", "scripts": {"test": test}, "devDependencies": needs}),
            **{f"part{n}.test.js": f"{head}test('part{n}', () => new Promise(done => setTimeout(done, 2500)))\n" for n in range(1, 5)}}


SLOW = {"src/test/java/CartTest.java":
        "import org.junit.jupiter.api.Test;\n\nclass CartTest {\n" + "".join(
            f"    @Test void part{n}() throws Exception {{ Thread.sleep(2500); }}\n" for n in range(1, 5)) + "}\n"}
SHOPS = {  # each step takes longer than the time between two values
    "node:test": packaged("node --test --test-concurrency=1", "const { test } = require('node:test')\n"),
    "vitest": packaged("vitest run --no-file-parallelism", "import { test } from 'vitest'\n", vitest="5.1.2"),
    "jest": packaged("jest --runInBand", "", jest="30.5.2"),
    "playwright": packaged("playwright test --workers=1", "const { test } = require('@playwright/test')\n",
                           **{"@playwright/test": "1.66.1"}),
    "pytest": {"requirements.txt": "pytest\n", "tests/test_cart.py":
               "import time\nimport pytest\n\n\n@pytest.mark.parametrize('n', range(6))\ndef test_cart(n):\n"
               "    time.sleep(2.5)\n"},
    "unittest": {"tests/test_cart.py": "import time\nimport unittest\n\n\nclass Cart(unittest.TestCase):\n" + "\n".join(
        f"    def test_part{n}(self):\n        time.sleep(2.5)\n" for n in range(1, 5))},
    "django": {**DJANGO_SHOP, "requirements.txt": "Django\n",
               "shop/tests.py": "import time\n" + DJANGO_SHOP["shop/tests.py"].replace("pass", "time.sleep(2.5)")},
    "gradle": {"settings.gradle": "rootProject.name = 'shop'\n", "build.gradle":
               "plugins { id 'java' }\nrepositories { mavenCentral() }\n"
               "dependencies { testImplementation 'org.junit.jupiter:junit-jupiter:5.11.4'\n"
               "  testRuntimeOnly 'org.junit.platform:junit-platform-launcher:1.11.4' }\n"
               "(1..3).each { n -> tasks.register(\"part$n\") { doLast { Thread.sleep(2500) } } }\n"
               "test { useJUnitPlatform(); dependsOn 'part1', 'part2', 'part3' }\n", **SLOW},
    "maven": {"pom.xml": MODULE.format(name="shop", packaging="jar", more=NEEDS), **SLOW},
    "modules": {"pom.xml": MODULE.format(name="shop", packaging="pom", more="<modules>" + "".join(
                    f"<module>{name}</module>" for name in ("cart", "till", "web")) + "</modules>"),
                **{f"{name}/{rel}": text for name in ("cart", "till", "web") for rel, text in {
                    "pom.xml": MODULE.format(name=name, packaging="jar", more=NEEDS), **SLOW}.items()}},
    "meson": {"cart.c": CART, "meson.build":
              "project('shop', 'c')\nbefore = []\nforeach n : ['1', '2', '3', '4']\n"
              "  before = custom_target('part' + n, output: 'part' + n, depends: before, build_by_default: true,\n"
              "    command: ['sh', '-c', 'sleep 2.5; touch \"$1\"', 'sh', '@OUTPUT@'])\nendforeach\n"
              "cart = executable('cart', 'cart.c')\n"  # its tests start together, so each one takes longer than the last
              "foreach n : ['1', '2', '3', '4']\n  test('cart' + n, cart, args: [n])\nendforeach\n"},
    "cmake": {"cart.c": CART, "CMakeLists.txt":
              "cmake_minimum_required(VERSION 3.10)\nproject(shop C)\nenable_testing()\nadd_executable(cart cart.c)\n"
              "foreach(n RANGE 1 4)\n  add_test(NAME cart${n} COMMAND cart 1)\nendforeach()\n"},
    "cargo": {"Cargo.toml": '[workspace]\nmembers = ["cart", "till", "shop", "stock"]\nresolver = "2"\n',
              **crate("cart", "", 2.5), **crate("till", "cart", 5.0), **crate("shop", "till", 7.5),
              **crate("stock", "shop", 10.0)},
    # Go says a package's result after those of the packages before it, so each one takes longer than the last.
    "go": {"go.mod": "module shop\n\ngo 1.21\n", **{
        f"part{n}/part_test.go": f'package part{n}\n\nimport (\n\t"testing"\n\t"time"\n)\n\n'
                                 f"func TestPart(t *testing.T) {{ time.Sleep({n * 2500} * time.Millisecond) }}\n"
        for n in range(1, 5)}},
    "dotnet": {"shop.csproj": PROJECT.format("", packages(**XUNIT)), "CartTest.cs": "public class CartTest {\n" + "".join(
        f"    [Xunit.Fact] public void Part{n}() => System.Threading.Thread.Sleep(2500);\n" for n in range(1, 5)) + "}\n"},
    "rust": waiting(2500, "cart", "stock", "till", "shop", tests="#[test]\nfn sums() {"
                    " std::thread::sleep(std::time::Duration::from_millis(2500)) }\n"),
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
        "unittest": (python, {"tests": [{**suite, "runner": "unittest", "args": ["discover", "-s", "tests"]}]}),
        "django": (python, {"tests": [{"root": ".", "runner": "django test", "argv": ["python", "manage.py", "test"],
                                       "declared_in": "manage.py"}]}),
        "gradle": (jvm, {"units": [{"kind": "gradle-project", "root": ".", "name": ":"}]}),
        **dict.fromkeys(("maven", "modules"), (jvm, {"units": [{"kind": "maven-module", "root": ".", "name": "shop"}]})),
        "meson": (clang, {"units": [{"kind": "meson-target", "root": ".", "name": "cart",
                                     "config": {"sources": ["cart.c"]}}]}),
        "cmake": (clang, {"units": [{"kind": "cmake-target", "root": ".", "name": "cart",
                                     "config": {"sources": ["cart.c"]}}]}),
        "dotnet": (dotnet, {}),
        "go": (go, {"units": [{"kind": "go-module", "root": ".", "name": "shop"}]}),
        "rust": (rust_tests, {"units": [{"kind": "cargo-crate", "root": ".", "name": "shop"}]}),
        **{name: (javascript, {"units": [{"kind": "npm-package", "root": ".", "name": "shop"}], "tests": [
            {"root": ".", "runner": name, "declared_in": "package.json#scripts.test", "args": []}]})
           for name in tool_progress.NODE_RUNNERS},
    }[tool]
    planned = observer.plan(record, sorted(files), files.get)
    seen, _ = dynamic._observe_tests(observer, project, egress.name(project), planned, [], {"env": {}}, out, None, report)
    return [run.get("exit_code") for run in seen.get("runs", ())] == [0], seen


@pytest.mark.skipif(os.environ.get("DAODAN_CONTAINER_SMOKE") != "1", reason="set DAODAN_CONTAINER_SMOKE=1 to run a real container")
@pytest.mark.parametrize(("tool", "totals"), [
    ("pytest", {"tests": 6}), ("unittest", {"tests": 4}), ("django", {"tests": 4}), ("module", {"tests": 6}),
    ("gradle", {"tasks": 10, "tests": 4}), ("maven", {"tests": 4}), ("modules", {"modules": 4}),
    ("meson", {"steps": 6, "tests": 4}), ("cmake", {"tests": 4}), ("cargo", {"packages": 4}), ("go", {"packages": 4}),
    ("rust", {"packages": 5, "tests": None}), ("node:test", {"files": 4}), ("vitest", {"files": 4}), ("jest", {"files": 4}),
    ("playwright", {"tests": 4}), ("dotnet", {"tests": 4})])
def test_from_a_real_container_the_count_reaches_the_journal_while_the_tool_works(tmp_path, tool, totals):
    """The whole way, from the tool in Daodan's own Kiri to the events the page reads. Each public host it asks for is
    allowed once, as a person would. The hosts and the counts are printed for the record."""
    files, journal = SHOPS["pytest" if tool == "module" else tool], tmp_path / events.JOURNAL
    project = written(tmp_path / "shop", files)
    with egress.analysis(name := egress.name(project), allow_all_hosts=True):
        well, seen = ran(tool, project, files, tmp_path / "out", events.Bus(journal).within("dynamic", tool))
        print("ONCE", tool, egress.answered(name), flush=True)
    logs = {path.name: path.read_text(encoding="utf-8", errors="replace") for path in (tmp_path / "out").rglob("*.log")}
    counts = [[]]  # one list for each count, from its first value to what comes after it: a phase, or another unit
    for within in (event["data"]["within"] for event in events.read(journal)[0]):
        if counts[-1] and counts[-1][0][0] != within.get("unit"):
            counts.append([])
        if within.get("unit"):
            counts[-1].append((within["unit"], within["done"], within.get("total")))
    print("COUNTS", tool, counts, flush=True)
    assert well, ({key: seen.get(key) for key in ("state", "cause", "reason", "runs", "apps", "gaps")},
                  {name: log[-1500:] for name, log in logs.items()})
    assert not counts[-1]  # the last one ended
    longest = {count[0][0]: count for count in sorted(counts, key=len) if count}
    assert {(unit, total) for count in longest.values() for unit, _, total in count} == set(totals.items())
    for count in longest.values():
        done = [value for _, value, _ in count]
        assert len(done) >= 3 and done == sorted(set(done))
    assert logs and not [name for name, log in logs.items() if tool_progress.MARK in log]
