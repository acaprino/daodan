"""The pre-map's `tests` facet for Python: the command a project declares for its tests, never one of Daodan's.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_premap_python_tests.py
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core import premap  # noqa: E402
from daodan.core.premap import command_nodes, python_tests  # noqa: E402
from daodan.core import snapshot  # noqa: E402

READERS = tuple(source for source in premap.SOURCES if not hasattr(source, "commands"))
TEST = "def test_it():\n    assert True\n"


def declared(tmp_path, files: dict) -> list[dict]:
    project = tmp_path / "proj"
    for rel, text in files.items():
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=READERS)
    assert not [gap for gap in record["gaps"] if gap["kind"] == "source_failed"]
    return [{key: value for key, value in entry.items() if key != "sources"} for entry in record.get("tests", [])]


def test_the_reader_is_a_source_of_the_pre_map():
    assert python_tests in premap.SOURCES and python_tests.RANK == "reader" and "tests" in premap.IDENTITY


def test_a_pytest_configuration_gives_the_folder_pytest_runs_in(tmp_path):
    found = declared(tmp_path, {
        "pyproject.toml": '[project]\nname = "a"\n[tool.pytest.ini_options]\ntestpaths = ["tests"]\n',
        "tests/test_a.py": TEST, "tests/conftest.py": "",
        "svc/pytest.ini": "[pytest]\n", "svc/test_b.py": TEST,
        "old/setup.cfg": "[tool:pytest]\naddopts = -q\n", "old/test_c.py": TEST,
        "tox/tox.ini": "[pytest]\n", "tox/test_d.py": TEST})
    assert found == [
        {"root": ".", "runner": "pytest", "declared_in": "pyproject.toml#tool.pytest.ini_options", "args": []},
        {"root": "old", "runner": "pytest", "declared_in": "old/setup.cfg#tool:pytest", "args": []},
        {"root": "svc", "runner": "pytest", "declared_in": "svc/pytest.ini", "args": []},
        {"root": "tox", "runner": "pytest", "declared_in": "tox/tox.ini#pytest", "args": []}]


def test_pytest_among_the_declared_dependencies_declares_it(tmp_path):
    """The list that names pytest is where the tests' dependencies are (`deps`): a group, an extra, a requirements
    file; Poetry's groups are installed by its own restore."""
    found = declared(tmp_path, {
        "pyproject.toml": '[project]\nname = "a"\ndependencies = ["requests"]\n'
                          '[dependency-groups]\ndev = ["ruff", "pytest>=8"]\n',
        "extra/pyproject.toml": '[project]\nname = "b"\n[project.optional-dependencies]\ntest = ["pytest-asyncio"]\n',
        "poetry/pyproject.toml": '[tool.poetry]\nname = "c"\n[tool.poetry.group.dev.dependencies]\npytest = "^8"\n',
        "pip/requirements.txt": "requests\n", "pip/requirements-dev.txt": "-r requirements.txt\npytest==8.3.1\n",
        "pip/requirements-dev.in": "pytest\n",  # the source of the compiled list, which is the one installed
        "none/pyproject.toml": '[project]\nname = "d"\ndependencies = ["pytestify"]\n'})
    assert found == [
        {"root": ".", "runner": "pytest", "declared_in": "pyproject.toml#dependency-groups.dev", "args": [],
         "deps": {"declared_in": "pyproject.toml#dependency-groups.dev", "groups": ["dev"]}},
        {"root": "extra", "runner": "pytest", "args": [],
         "declared_in": "extra/pyproject.toml#project.optional-dependencies.test",
         "deps": {"declared_in": "extra/pyproject.toml#project.optional-dependencies.test", "extras": ["test"]}},
        {"root": "pip", "runner": "pytest", "declared_in": "pip/requirements-dev.txt", "args": [],
         "deps": {"declared_in": "pip/requirements-dev.txt", "requirements": ["-r requirements-dev.txt"]}},
        {"root": "poetry", "runner": "pytest", "args": [],
         "declared_in": "poetry/pyproject.toml#tool.poetry.group.dev.dependencies"}]


@pytest.mark.parametrize("folder", [".github", ".github/workflows", ".github/.config"])
def test_a_list_that_a_dot_folder_keeps_is_for_the_tests_of_the_folder_above(tmp_path, folder):
    """pytest enters no folder whose name starts with a dot (`norecursedirs`), so a requirements file there, at any
    depth, is for the folder above the outermost one. What it lists is installed from its own folder, after a list the
    project keeps beside its tests."""
    found = declared(tmp_path, {
        "pyproject.toml": '[project]\nname = "a"\n[tool.pytest.ini_options]\n', "tests/test_a.py": TEST,
        f"{folder}/requirements-test.txt": "pytest\n",
        "svc/pyproject.toml": '[project]\nname = "b"\n[dependency-groups]\ndev = ["pytest"]\n',
        f"svc/{folder}/requirements/test.txt": "pytest\n"})
    assert found == [
        {"root": ".", "runner": "pytest", "declared_in": "pyproject.toml#tool.pytest.ini_options", "args": [],
         "deps": {"declared_in": f"{folder}/requirements-test.txt", "requirements": ["-r requirements-test.txt"]}},
        {"root": "svc", "runner": "pytest", "declared_in": "svc/pyproject.toml#dependency-groups.dev", "args": [],
         "deps": {"declared_in": "svc/pyproject.toml#dependency-groups.dev", "groups": ["dev"]}}]


LISTED = {"declared_in": ".github/requirements.txt", "requirements": ["-r requirements.txt"]}


@pytest.mark.parametrize("files,suites", [
    ({"package.json": "{}\n", "src/a.js": "export const a = 1\n"}, []),
    ({"shop/a.py": "x = 1\n", "tests/test_a.py": TEST, "Makefile": "test:\n\tpython -m unittest discover -s tests -p 'check_*.py'\n"},
     [{"root": ".", "runner": "unittest", "declared_in": "Makefile", "args": ["discover", "-s", "tests", "-p", "check_*.py"]}]),
    ({"shop/a.py": "x = 1\n", "tests/conftest.py": "", "tests/test_a.py": TEST},
     [{"root": ".", "runner": "pytest", "declared_in": "tests/conftest.py", "args": ["tests"], "deps": LISTED}]),
    ({"svc/a.py": "x = 1\n", "svc/tests/conftest.py": "", "svc/.github/requirements.txt": "pytest\n"},
     [{"root": ".", "runner": "pytest", "declared_in": "svc/tests/conftest.py", "args": ["svc/tests"], "deps": LISTED}]),
], ids=["another language", "the project's own command", "a conftest", "a folder with nothing else"])
def test_a_list_that_a_dot_folder_keeps_declares_no_suite_and_takes_the_place_of_none(tmp_path, files, suites):
    """The pipeline of the shop installs pytest for a script of its own from `.github/`. That says nothing of the shop's
    tests: a project in another language has none, a unittest command that the project writes stays, and the folder that
    holds the dot folder is no Python project for it. Where the project declares pytest, the list gives it its
    packages."""
    assert declared(tmp_path, {".github/requirements.txt": "pytest\nansible\n", **files}) == suites


def test_the_reader_leaves_tox_environment_resolution_to_the_model(tmp_path):
    """Only direct dependency groups are available before tox evaluates the environments."""
    found = declared(tmp_path, {
        ".pytest.ini": "[pytest]\naddopts = --cov=a\n",
        "tox.ini": "[tox]\nenvlist = checks, py3{12,13}\n[testenv]\nskip_install = true\ncommands = pytest {posargs:}\n"
                   "deps =\n    pytest\n    # coverage\n    pytest-cov\n    -r{toxinidir}/requirements.txt\n"
                   "    setuptools>=70\n[testenv:checks]\ndeps = ruff\ncommands = ruff check\n",
        "pyproject.toml": '[project]\nname = "a"\n[dependency-groups]\ntest = ["pytest<=9.1.1"]\n',
        "named/pytest.ini": "[pytest]\n",
        "named/tox.ini": "[testenv]\ndeps = mock\n[testenv:unit]\nextras = test, cli\ndependency_groups = dev\n"
                         "commands = coverage run -m pytest tests\n",
        "group/pyproject.toml": '[project]\nname = "b"\n[tool.pytest.ini_options]\n[dependency-groups]\n'
                                'lint = ["ruff"]\ntest = ["pytest-asyncio"]\n'})
    assert found == [
        {"root": ".", "runner": "pytest", "declared_in": ".pytest.ini", "args": [],
         "deps": {"declared_in": "pyproject.toml#dependency-groups.test", "groups": ["test"]}},
        {"root": "group", "runner": "pytest", "declared_in": "group/pyproject.toml#tool.pytest.ini_options",
         "args": [], "deps": {"declared_in": "group/pyproject.toml#dependency-groups.test", "groups": ["test"]}},
        {"root": "named", "runner": "pytest", "declared_in": "named/pytest.ini", "args": []}]


def test_a_conftest_alone_gives_its_folder_to_pytest_from_the_nearest_manifest_above_or_the_root(tmp_path):
    """Daodan's own shape: scripts with a requirements file in one folder, the tests with a conftest in another."""
    found = declared(tmp_path, {
        "scripts/requirements.txt": "sqlglot\n", "scripts/lib.py": "x = 1\n",
        "tests/conftest.py": "", "tests/test_a.py": TEST, "tests/deep/conftest.py": "",
        "checks/conftest.py": "",
        "pkg/setup.py": "from setuptools import setup\nsetup(name='p')\n", "pkg/tests/conftest.py": ""})
    assert found == [
        {"root": ".", "runner": "pytest", "declared_in": "checks/conftest.py", "args": ["checks", "tests"]},
        {"root": "pkg", "runner": "pytest", "declared_in": "pkg/tests/conftest.py", "args": ["tests"]}]


def test_a_conftest_at_the_root_runs_pytest_there(tmp_path):
    assert declared(tmp_path, {"conftest.py": "", "test_a.py": TEST}) == [
        {"root": ".", "runner": "pytest", "declared_in": "conftest.py", "args": []}]


def test_unittest_only_where_a_file_writes_its_command(tmp_path):
    found = declared(tmp_path, {
        "tox.ini": "[tox]\n[testenv]\ncommands = python -m unittest discover -s tests {posargs}\n",
        "tests/test_a.py": "import unittest\n",
        "make/Makefile": "test:\n\t@python3 -m unittest\n", "make/test_b.py": "import unittest\n",
        "var/Makefile": "test:\n\tpython -m unittest discover -s $(TESTS)\n", "var/test_c.py": "import unittest\n",
        "both/tox.ini": "[pytest]\n[testenv]\ncommands = python -m unittest\n"})
    assert found == [
        {"root": ".", "runner": "unittest", "declared_in": "tox.ini", "args": ["discover", "-s", "tests"]},
        {"root": "both", "runner": "pytest", "declared_in": "both/tox.ini#pytest", "args": []},
        {"root": "make", "runner": "unittest", "declared_in": "make/Makefile", "args": []}]


def test_a_project_that_declares_no_runner_states_nothing(tmp_path):
    """Test files alone are a convention, not a declaration: no entry, and the dynamic step says the gap."""
    assert declared(tmp_path, {"pyproject.toml": '[project]\nname = "a"\n', "tests/test_a.py": TEST,
                               "test_b.py": "import unittest\n"}) == []


def test_only_actual_commands_in_recipes_or_tox_command_options_declare_unittest(tmp_path):
    found = declared(tmp_path, {
        "echo/Makefile": "# python -m unittest\ncheck:\n\techo 'python -m unittest'\n",
        "text/tox.ini": "[testenv]\ndescription = python -m unittest\ncommands = echo 'python -m unittest'\n",
        "make/Makefile": "test:\n\t@python3.12 -m unittest discover -s 'tests folder' # ignore\n",
        "tox/tox.ini": "[testenv]\ncommands =\n  # python -m unittest wrong\n  python -m unittest 'pkg.test'\n",
    })
    assert found == [
        {"root": "make", "runner": "unittest", "declared_in": "make/Makefile",
         "args": ["discover", "-s", "tests folder"]},
        {"root": "tox", "runner": "unittest", "declared_in": "tox/tox.ini", "args": ["pkg.test"]}]


def test_tox_keeps_one_argument_vector_per_nonempty_line():
    assert list(python_tests.tox_commands("\n  echo 'python -m pytest'\n  \n  python -m unittest 'a b'\n")) == [
        ["echo", "python -m pytest"], ["python", "-m", "unittest", "a b"]]


def test_only_valid_pytest_requirements_declare_the_runner(tmp_path):
    found = declared(tmp_path, {
        "bad/pyproject.toml": '[project]\nname = "bad"\ndependencies = ["pytest trailing garbage"]\n',
        "plugin/pyproject.toml": '[project]\nname = "test"\ndependencies = ["Pytest__Cov[foo] (>=4)"]\n',
        "other/requirements.txt": "# pytest\npytestify\n",
    })
    assert found == [{"root": "plugin", "runner": "pytest", "args": [],
                      "declared_in": "plugin/pyproject.toml#project.dependencies"}]


def test_an_ini_file_its_parser_refuses_is_a_gap_by_its_line_never_by_its_text(tmp_path):
    """configparser's error repeats each line it cannot read, and a configuration line can hold a credential."""
    value = "Zq" + "8x" * 10  # built here: no credential-shaped literal in the repository
    project = tmp_path / "proj"
    for rel, text in {"setup.cfg": "[metadata]\nname = demo\nindex " + value + "\n[tool:pytest]\naddopts = -q\n",
                      "svc/tox.ini": "[tox]\nenv_list = py\nindex " + value + "\n", "svc/test_a.py": TEST}.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=READERS)
    unread = {(gap["source"].split("@")[0], gap["path"], gap["detail"])
              for gap in record["gaps"] if gap["kind"] == "manifest_unreadable" and "premap" in gap["source"]}
    assert unread == {("python-build", "setup.cfg", "invalid INI on line 3"),
                      ("python-tests", "setup.cfg", "invalid INI on line 3"),
                      ("python-tests", "svc/tox.ini", "invalid INI on line 3")}
    assert value[:8] not in json.dumps(record)
    # the readers of declared commands, which tox.ini also has (`command_nodes.read`): the same
    broken = ("[tox]\nindex " + value + "\n", "index " + value + "\n")
    assert [command_nodes.read("tox.ini", text)[2] for text in broken] == [
        ["ParsingError: invalid INI on line 2"], ["MissingSectionHeaderError: invalid INI on line 1"]]
