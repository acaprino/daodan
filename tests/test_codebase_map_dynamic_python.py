"""The Python observer of the dynamic step: what it runs, from the pre-map alone, and what it reads back.

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_dynamic_python.py

No container starts: `container.run_in_container` is a fake that keeps what it is given (the two scripts, the
image, the limits) and plays a run's outputs into the output folder, as the engine would bring them back.
"""
from __future__ import annotations

import importlib.metadata
import importlib.util
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from unittest import mock

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core import container  # noqa: E402
from daodan.core import dynamic  # noqa: E402
from daodan.core import preparation  # noqa: E402
from daodan.core.dynamic import python as observer  # noqa: E402

PYTEST = {"root": ".", "runner": "pytest", "declared_in": "pyproject.toml#tool.pytest.ini_options", "args": []}
PACKAGED = '[project]\nname = "a"\n[build-system]\nrequires = ["hatchling"]\nbuild-backend = "hatchling.build"\n'


def plan(tests, files, toolchains=(), texts=None):
    record = {"tests": list(tests), "toolchains": list(toolchains)}
    return observer.plan(record, sorted(files), lambda rel: (texts or {}).get(rel, ""))


def kinds(found: dict) -> list[str]:
    return [gap["kind"] for gap in found["gaps"]]


# ------------------------------------------------------------------ what to run

def test_no_declared_test_command_is_a_gap_and_nothing_runs():
    found = plan([], ["pyproject.toml", "tests/test_a.py"])
    assert found["runs"] == [] and kinds(found) == ["no_test_command"]
    assert "declares" in found["gaps"][0]["detail"]


def test_pytest_runs_where_the_project_declares_it_in_the_environment_of_its_folder():
    found = plan([PYTEST], ["pyproject.toml", "uv.lock", "tests/test_a.py"], texts={"pyproject.toml": PACKAGED})
    assert found["gaps"] == []
    assert found["runs"] == [{"root": ".", "runner": "pytest", "declared_in": PYTEST["declared_in"],
                              "argv": ["-m", "pytest", observer.KEEP_GOING], "env": ".", "manager": "uv",
                              "install": True}]


def test_a_pytest_command_a_ci_step_declares_runs_with_its_own_arguments():
    """`pytest -m integration` of a CI step: the observer runs it as `python -m pytest -m integration`."""
    ci = {"root": ".", "runner": "pytest", "argv": ["pytest", "-m", "integration"], "source": "ci",
          "declared_in": ".github/workflows/ci.yml#jobs.test.steps.3"}
    found = plan([ci], ["pyproject.toml", "uv.lock", "tests/test_a.py"], texts={"pyproject.toml": PACKAGED})
    assert [(run["declared_in"], run["argv"]) for run in found["runs"]] == [
        (ci["declared_in"], ["-m", "pytest", "-m", "integration", observer.KEEP_GOING])]


def test_a_test_folder_outside_every_python_project_uses_the_only_environment_the_project_restores():
    """Daodan's own shape: the tests beside the scripts, whose folder holds the requirements."""
    tests = [{"root": ".", "runner": "pytest", "declared_in": "tests/conftest.py", "args": ["tests"]}]
    found = plan(tests, ["scripts/requirements.txt", "scripts/lib.py", "tests/conftest.py", "tests/test_a.py"])
    assert found["gaps"] == []
    assert found["runs"] == [{"root": ".", "runner": "pytest", "declared_in": "tests/conftest.py",
                              "argv": ["-m", "pytest", "tests", observer.KEEP_GOING], "env": "scripts",
                              "manager": "pip", "install": False}]


def test_a_list_of_a_dot_folder_that_no_criterion_names_serves_the_suite_that_declares_it_and_no_environment():
    """The shop has one environment, its app's. What the pipeline keeps in `.ci/` is not a second one, which would leave
    the tests of the root with none: a suite that declares it has it installed beside the app."""
    deps = {"declared_in": ".ci/requirements.txt", "requirements": ["-r requirements.txt"]}
    tests = [{"root": ".", "runner": "pytest", "declared_in": "tests/conftest.py", "args": ["tests"], "deps": deps}]
    found = plan(tests, ["app/requirements.txt", "app/main.py", ".ci/requirements.txt", "tests/conftest.py"])
    assert [(run["env"], run["manager"], run["deps"]) for run in found["runs"]] == [("app", "pip", deps)]


def test_manifests_inside_the_test_folders_are_fixtures_not_the_environment_nor_tests_of_their_own():
    """A test tree holds fixture projects: their manifests are not where the tests' dependencies are declared, and
    the parent may collect the inner tests. Its actual collection stays unverified until the run."""
    tests = [{"root": ".", "runner": "pytest", "declared_in": "tests/conftest.py", "args": ["tests"]},
             {"root": "tests/fixtures/app", "runner": "pytest", "declared_in": "tests/fixtures/app/pytest.ini",
              "args": []},
             {"root": "tools", "runner": "pytest", "declared_in": "tools/pytest.ini", "args": []}]
    files = ["scripts/requirements.txt", "tests/conftest.py", "tests/fixtures/app/pyproject.toml",
             "tests/fixtures/app/pytest.ini", "tests/fixtures/lib/requirements.txt", "tools/pytest.ini"]
    found = plan(tests, files)
    assert [(run["root"], run["env"]) for run in found["runs"]] == [(".", "scripts"), ("tools", None)]
    [gap] = found["gaps"]
    assert (gap["kind"], gap["root"], gap["path"]) == ("not_planned", "tests/fixtures/app", "tests/fixtures/app/pytest.ini")


def test_without_a_manifest_the_tests_run_in_an_empty_environment():
    tests = [{"root": ".", "runner": "unittest", "declared_in": "tox.ini", "args": ["discover", "-s", "tests"]}]
    [run] = plan(tests, ["tox.ini", "tests/test_a.py"])["runs"]
    assert (run["env"], run["manager"], run["argv"]) == (None, None, ["-m", "unittest", "discover", "-s", "tests"])


@pytest.mark.parametrize("stated, kind", [
    ("3.11", "python_too_old"), ("3.11.9", "python_too_old"), ("3.11-slim", "python_too_old"),
    (">=3.8,<3.12", "python_too_old"), ("~3.10", "python_too_old"), ("^2.7", "python_too_old"),
    (">=3.15", None), (">=3.9", None), ("^3.9", None), ("~=3.12", None), ("3.13", None),
    (">=3.12,<3.14", None), ("==3.12.*", None), ("==3.13.*", None),
    ("~3", None), ("3", None), ("whatever", None)])
def test_a_python_the_recorder_cannot_run_on_is_a_gap_and_its_tests_do_not_run(stated, kind):
    """sys.monitoring is Python 3.12's: a project that states an older one is not run on a newer one."""
    chains = [{"tool": "python", "version": stated, "declared_in": "pyproject.toml"}]
    found = plan([PYTEST], ["pyproject.toml", "tests/test_a.py"], chains)
    assert kinds(found) == ([kind] if kind else [])
    assert bool(found["runs"]) is (kind is None)
    if kind:
        assert stated in found["gaps"][0]["detail"] and found["gaps"][0]["path"] == "pyproject.toml"


def test_an_exact_python_the_image_does_not_hold_is_installed_at_that_version():
    chains = [{"tool": "python", "version": "3.12.4", "declared_in": ".python-version"},
              {"tool": "node", "version": "22.1.0", "declared_in": ".nvmrc"},
              {"tool": "python", "version": "3.9", "declared_in": "elsewhere/.python-version"}]
    found = plan([PYTEST], ["pyproject.toml", "tests/test_a.py"], chains)
    assert [run["toolchains"] for run in found["runs"]] == [[chains[0]]] and found["gaps"] == []
    stated = {**chains[0], "version": "==3.13.*"}
    assert plan([PYTEST], ["pyproject.toml"], [stated])["runs"][0]["toolchains"] == [{**stated, "version": "3.13"}]


@pytest.mark.parametrize("stated, installed", [
    ([">=3.13"], [">=3.13"]), ([">=3.9", ">=3.13", "<3.15"], [">=3.9", ">=3.13", "<3.15"]), ([">=3.13", "3.14"], ["3.14", ">=3.13"]),
    (["3.13", ">=3.12"], ["3.13", ">=3.12"]), (["3.12", ">=3.12"], ["3.12", ">=3.12"]), (["3.12", ">=3.13"], None),
    ([">=3.14", "3.13"], None), (["3.12", ">=3.12.4"], ["3.12", ">=3.12.4"]), (["3.12", "^3.12.4"], ["3.12", "^3.12.4"]),
    (["3.13", "==3.13.2"], ["3.13", "==3.13.2"]), (["3.13", ">=3.10,<3.13"], None), ([">=3.13", "<3.13"], None),
    (["3.13", "whatever"], ["3.13"]), (["3.15.0rc2", ">=3.15"], ["3.15.0rc2", ">=3.15"])])
def test_the_python_installed_is_one_every_statement_of_the_run_admits(stated, installed):
    """A range the image's Python is outside of is installed at a release in all the run's ranges, and in the version a
    file names. Statements no release satisfies together are a contradiction of the project's: no run on either."""
    chains = [{"tool": "python", "version": version, "declared_in": f"{number}.toml"}
              for number, version in enumerate(stated)]
    found = plan([PYTEST], ["pyproject.toml"], chains)
    if installed is None:
        [gap] = found["gaps"]
        assert gap["kind"] == "python_unavailable" and all(version in gap["detail"] for version in stated)
        assert found["runs"] == []
    else:
        assert found["gaps"] == []
        [asked] = [run.get("toolchains", []) for run in found["runs"]]
        assert [item["version"] for item in asked] == installed
        assert preparation.toolchains(asked)["gaps"] == []


def two_suites(first: str, second: str) -> dict:
    """Two pip folders, `a` and `b`, each with its own suite and its own statement of a Python."""
    return plan([{**PYTEST, "root": root, "declared_in": f"{root}/pyproject.toml"} for root in ("a", "b")],
                ["a/pyproject.toml", "b/pyproject.toml"],
                [{"tool": "python", "version": version, "declared_in": f"{root}/pyproject.toml"}
                 for root, version in (("a", first), ("b", second))])


@pytest.mark.parametrize("first, second, asked", [
    (">=3.13", ">=3.10,<3.13", [[">=3.13"], [">=3.10,<3.13"]]), ("3.13", ">=3.14", [["3.13"], [">=3.14"]]),
    (">=3.9", ">=3.10,<3.13", [[">=3.9"], [">=3.10,<3.13"]])])
def test_each_suite_says_the_python_it_asks_and_no_folder_takes_another_folders_suite_away(first, second, asked):
    """The plan offers both suites, with what each asks: `dynamic.run` gives different Pythons different containers."""
    found = two_suites(first, second)
    assert found["gaps"] == [] and [run["root"] for run in found["runs"]] == ["a", "b"]
    assert [[item["version"] for item in run["toolchains"]] if "toolchains" in run else None
            for run in found["runs"]] == asked


def test_a_suite_whose_python_was_not_installed_does_not_run_on_the_images(tmp_path):
    """No release is in `>=3.15`: its suite is not started, and the one beside it, of the image's Python, is."""
    planned = two_suites(">=3.15", ">=3.9")
    _prepare, execute, _needs = observer.scripts(planned)
    [a, b] = [line for line in execute.splitlines() if " -m pytest" in line]
    assert a.startswith("if [ -x ") and b.startswith("if [ -x ") and "run 1 b " in b
    played = Played(prepare="DAODAN-MISSING python@>=3.15,>=3.9 uv lists no CPython release\n"
                            f"DAODAN-DYNAMIC 0 brought pytest {observer.PYTEST}\n",
                    execute="DAODAN-DYNAMIC 0 no-python\nDAODAN-DYNAMIC 1 python 3.12.3 1\nDAODAN-DYNAMIC 1 exit 0 3\n")
    with mock.patch.object(container, "run_in_container", side_effect=played):
        found = observer.observe(tmp_path / "project", planned, tmp_path / "out")
    assert [run["state"] for run in found["runs"]] == ["not_started", "ran"]
    assert {"toolchain_unavailable", "tests_not_started"} <= set(kinds(found))
    assert "runner_brought" not in kinds(found)  # it says that pytest ran the tests


def test_a_folder_uv_restores_runs_on_the_python_uv_chooses_for_it(tmp_path):
    """full-stack-fastapi: a uv workspace whose backend states >=3.14,<4.0 and whose .python-version
    states 3.14, neither the image's 3.12.3. uv picks the interpreter of a folder it restores as `uv sync` does (a
    version file, else the range of its lock; downloaded when none installed has it), so its restore may download it
    from uv's host; the run says the version uv chose and the specifier it read (a version file uv sync, run in the
    workspace's folder, does not see is not it). In a folder another manager restores the preparation installs a
    release of the range."""
    chains = [{"tool": "python", "version": "3.14", "declared_in": "backend/Dockerfile"},
              {"tool": "python", "version": ">=3.14,<4.0", "declared_in": "backend/pyproject.toml"},
              {"tool": "python", "version": "3.14", "declared_in": ".python-version"},
              {"tool": "python", "version": "3.15", "declared_in": "backend/.python-version"}]
    tests = [{"root": "backend", "runner": "pytest", "args": [],
              "declared_in": "backend/pyproject.toml#dependency-groups.dev"}]
    files = ["pyproject.toml", "uv.lock", "backend/pyproject.toml", "backend/tests/conftest.py"]
    locked = {"uv.lock": 'version = 1\nrequires-python = ">=3.14, <4.0"\n'}
    ranged = {"tool": "python", "version": ">=3.14, <4.0", "declared_in": "uv.lock"}
    planned = plan(tests, files, chains, texts=locked)
    assert planned["gaps"] == [] and planned["runs"][0]["toolchains"] == [chains[2], ranged]  # what uv reads
    request = {"version": "3.14", "declared_in": ".python-version"}  # a version file before requires-python
    assert planned["runs"][0]["python_request"] == request
    assert plan(tests, files, [*chains[:2], chains[3]], texts=locked)["runs"][0]["python_request"] == {
        "version": ">=3.14, <4.0", "declared_in": "uv.lock"}
    prepare, _execute, needs = observer.scripts(planned)
    restore = preparation.restore("uv", ["."])
    assert restore in prepare and "UV_PYTHON_DOWNLOADS=automatic" in restore
    assert set(preparation.RESTORES["uv"]["hosts"]) <= set(needs["hosts"])
    played = Played(execute="DAODAN-DYNAMIC 0 python 3.14.6 1\nDAODAN-DYNAMIC 0 exit 0 3\n")
    with mock.patch.object(container, "run_in_container", side_effect=played):
        [run] = observer.observe(tmp_path / "project", planned, tmp_path / "out")["runs"]
    assert (run["python"], run["python_request"]) == ("3.14.6", request)
    ranged = plan(tests, ["backend/pyproject.toml", "backend/tests/conftest.py"], chains[1:2])
    assert ranged["gaps"] == [] and ranged["runs"][0]["toolchains"] == chains[1:2]
    # The snapshot keeps no lockfile: the one the checkout holds names the manager all the same.
    unlocked = [rel for rel in files if rel != "uv.lock"]
    found = plan(tests, unlocked, chains, texts={"uv.lock": "version = 1\n"})
    assert found["gaps"] == [] and found["runs"][0]["manager"] == "uv"


def uv_folder(stated: dict, locked: str | None, tests=None):
    """The plan and the scripts of a uv folder whose files state `stated` and whose lock holds the range `locked`."""
    chains = [{"tool": "python", "version": version, "declared_in": file} for file, version in stated.items()]
    lock = "version = 1\n" + (f'requires-python = "{locked}"\n' if locked else "")
    return scripts_of(tests or [PYTEST], ["pyproject.toml", "uv.lock"], toolchains=chains, texts={"uv.lock": lock})


@pytest.mark.parametrize("stated, locked, asked", [
    ({"pyproject.toml": ">=3.11"}, ">=3.11", [">=3.11"]),
    ({"pyproject.toml": ">=3.11"}, ">=3.11, <3.14", [">=3.11, <3.14"]),  # a member of the workspace narrows it
    ({}, ">=3.12", [">=3.12"]),  # the members alone state one, in a workspace whose root is no package
    ({"pyproject.toml": ">=3.11", "Dockerfile": "3.14-slim"}, ">=3.11", [">=3.11"]),
    ({"pyproject.toml": ">=3.11", ".python-version": "3.13"}, ">=3.11", ["3.13", ">=3.11"]),
    ({"pyproject.toml": ">=3.11", ".python-version": "my-env"}, ">=3.11", [">=3.11"]),  # uv passes over it too
    ({"pyproject.toml": ">=3.14", ".tool-versions": "3.13"}, ">=3.14", [">=3.14"]),
    ({"mise.toml": ">=3.14", "Dockerfile": "3.13"}, None, []), ({}, None, [])])
def test_a_folder_uv_restores_gets_a_python_uv_admits_and_the_latest_only_without_a_statement(stated, locked, asked):
    """uv takes the first Python on the path its request admits. The latest release there, 3.15, was in `>=3.11` and
    out of the lock's ready packages: the installer gets what uv itself reads, the version file of the project and the
    range of its lock, which is the workspace's."""
    planned, prepare, _execute = uv_folder(stated, locked)
    assert planned["gaps"] == []
    [run] = planned["runs"]
    assert [item["version"] for item in run.get("toolchains", ())] == asked
    assert ("DAODAN-MISSING python@latest" in prepare) is (not asked)


def test_python_request_is_said_only_where_the_images_python_is_not_admitted():
    assert "python_request" not in uv_folder({}, ">=3.11")[0]["runs"][0]
    assert uv_folder({}, ">=3.14")[0]["runs"][0]["python_request"] == {"version": ">=3.14", "declared_in": "uv.lock"}


@pytest.mark.parametrize("lock", ["poetry.lock", "requirements.txt"])
def test_the_other_managers_keep_what_every_file_states(lock):
    chains = [{"tool": "python", "version": ">=3.11", "declared_in": "pyproject.toml"},
              {"tool": "python", "version": "3.13", "declared_in": ".tool-versions"}]
    [run] = plan([PYTEST], ["pyproject.toml", lock], chains)["runs"]
    assert [item["version"] for item in run["toolchains"]] == ["3.13", ">=3.11"]


def test_the_suites_of_one_uv_environment_ask_one_python():
    """Their members state ranges of their own, and uv makes one environment: one container serves them all."""
    tests = [{"root": folder, "runner": "unittest", "declared_in": "Makefile", "args": []} for folder in ("api", "jobs")]
    chains = [{"tool": "python", "version": version, "declared_in": f"{folder}/pyproject.toml"}
              for folder, version in (("api", ">=3.12"), ("jobs", ">=3.11,<3.14"))]
    runs = plan(tests, ["pyproject.toml", "uv.lock"], chains,
                texts={"uv.lock": 'requires-python = ">=3.12, <3.14"\n'})["runs"]
    assert [[item["version"] for item in run["toolchains"]] for run in runs] == [[">=3.12, <3.14"]] * 2


def test_a_version_file_above_the_uv_project_is_not_its_own():
    chains = [{"tool": "python", "version": "3.13", "declared_in": ".python-version"}]
    tests = [{**PYTEST, "root": "backend"}]
    [run] = plan(tests, ["backend/pyproject.toml", "backend/uv.lock"], chains,
                 texts={"backend/uv.lock": 'requires-python = ">=3.14"\n'})["runs"]
    assert [item["version"] for item in run["toolchains"]] == [">=3.14"]


def test_what_uv_refuses_and_a_python_too_old_for_the_recorder_stop_a_uv_suite_with_their_cause():
    planned, *_ = uv_folder({".python-version": "3.13"}, ">=3.14")  # uv: the request is incompatible with the range
    assert planned["runs"] == [] and kinds(planned) == ["python_unavailable"]
    planned, *_ = uv_folder({"Dockerfile": "3.9-slim"}, ">=3.12")
    assert planned["runs"] == [] and kinds(planned) == ["python_too_old"]


@pytest.mark.parametrize("tests", [[PYTEST], [{"root": ".", "runner": "tox", "declared_in": "tox.ini", "args": []}]])
def test_a_range_the_pinned_list_does_not_reach_puts_the_latest_on_uvs_path(tests):
    """`>=3.15` with a list that ends at 3.14.6: uv takes the latest release only where the range admits it, so the
    suite starts. No other manager checks it, and there the range stays without a Python."""
    _planned, prepare, _execute = uv_folder({}, ">=3.15", tests)
    assert "|| MISE_DATA_DIR" in prepare and " latest python)" in prepare
    _planned, prepare, _execute = scripts_of([PYTEST], ["pyproject.toml"], toolchains=[
        {"tool": "python", "version": ">=3.15", "declared_in": "pyproject.toml"}])
    assert " latest python" not in prepare


# ------------------------------------------------------------------ the two scripts

def scripts_of(tests, files, **given):
    planned = plan(tests, files, **given)
    return planned, *observer.scripts(planned)[:2]


def test_the_preparation_restores_the_declared_dependencies_and_the_execution_runs_the_declared_command():
    tests = [{"root": ".", "runner": "pytest", "declared_in": "tests/conftest.py", "args": ["tests"]}]
    planned, prepare, execute = scripts_of(tests, ["scripts/requirements.txt", "tests/conftest.py"])
    assert preparation.restore("pip", ["scripts"]) in prepare  # the shared preparation's own line
    assert preparation.UNPACK_UV in observer.scripts(planned)[2]["tools"]["lines"][0] and preparation.UNPACK_UV not in prepare
    venv = f"{preparation.python.venv('scripts')}/bin/python"
    # the runner the project declares and does not install is brought at Daodan's pin, and said
    assert f"pytest=={observer.PYTEST}" in prepare and "brought pytest" in prepare
    assert " -e " not in prepare  # nothing to install: the folder has no build configuration
    assert f"run 0 . {venv} -m pytest tests" in execute
    assert f"python3 {observer.IN}/{observer.RECORDER.name} site {observer.SITE}" in execute
    assert "/usr/local/bin/python3" not in execute
    assert "DYN_ROOT=/work" in execute and f"PYTHONPATH={observer.SITE}" in execute
    assert f"timeout -s INT -k 30 {observer.LIMIT}" in execute  # an interrupt: the recorder writes on exit
    assert "pip install" not in execute and "uv " not in execute  # no network there: nothing is fetched


def test_a_project_with_a_build_configuration_is_installed_as_its_tests_import_it():
    planned, prepare, execute = scripts_of([PYTEST], ["pyproject.toml", "uv.lock"],
                                           texts={"pyproject.toml": PACKAGED})
    assert preparation.restore("uv", ["."]) in prepare
    assert prepare.index(" latest uv") < prepare.index("uv sync")
    assert "--no-deps -e /work/." in prepare
    assert f"run 0 . {preparation.python.venv('.')}/bin/python -m pytest" in execute


def test_poetry_runs_the_tests_in_the_environment_poetry_made():
    planned, prepare, execute = scripts_of([PYTEST], ["pyproject.toml", "poetry.lock"])
    assert preparation.restore("poetry", ["."]) in prepare
    assert prepare.index(" latest poetry") < prepare.index("poetry install")
    assert 'run 0 . "$(cd /work/. && poetry env info -e)" -m pytest' in execute


def test_the_declared_vcs_requirements_bring_git_and_their_hosts_and_nothing_else():
    """py-requirements-includes: a requirement fetched from a VCS needs git, which the image lacks, and the host
    its URL names; the preparation brings git from the image's own archive and reaches those hosts, and names the
    requirements so a folder whose install fails is installed again without them."""
    texts = {"requirements.txt": "click\nmylib @ git+https://github.com/example/mylib.git@v1.4.0\n"}
    planned, prepare, _execute = scripts_of([PYTEST], ["requirements.txt", "tests/test_a.py"], texts=texts)
    hosts = observer.scripts(planned)[2]["hosts"]
    assert planned["vcs"] == {"names": ["mylib"], "hosts": ["github.com"]}
    assert "github.com" in hosts and set(preparation.NEEDS["git"]["hosts"]) <= set(hosts)
    assert prepare.index("apt-get") < prepare.index(preparation.without(["mylib"])) < prepare.index(
        preparation.restore("pip", ["."]))
    planned, prepare, _execute = scripts_of([PYTEST], ["requirements.txt"], texts={"requirements.txt": "click\n"})
    assert planned["vcs"] == {"names": [], "hosts": []} and "apt-get" not in prepare
    assert f"> {preparation.WITHOUT}" not in prepare and "latest python" in prepare
    # Without git, which apt installs into the image, uv installs as root before the preparation, which runs as
    # 65532 (`T3.A`, `preparer:dynamic.python` of `https://github.com/acaprino/daodan/blob/3e5513e9/benchmarks/egress/modal_hardening.py`); with it, all as root.
    uv = preparation.setup(["uv"])
    assert observer.scripts(planned)[2]["tools"] == {"lines": uv["lines"], "caps": uv["caps"]}
    assert uv["lines"][0] not in prepare
    planned, prepare, _execute = scripts_of([PYTEST], ["requirements.txt", "tests/test_a.py"], texts=texts)
    assert observer.scripts(planned)[2]["tools"] is None and uv["lines"][0] in prepare


def test_an_empty_environment_is_made_for_tests_no_manifest_holds():
    tests = [{"root": "old", "runner": "unittest", "declared_in": "old/tox.ini", "args": []}]
    planned, prepare, execute = scripts_of(tests, ["old/tox.ini", "old/test_a.py"])
    venv = preparation.python.venv(".daodan-0")
    assert f"uv venv -q --python python3 {venv}" in prepare
    # with the reader that counts them in its place, or as it is where that does not answer for its help
    assert (f"script 0 old {venv}/bin/python sh -c 'DYN_OUT= python -m daodan_progress --help \"$@\" 2> /dev/null"
            " | grep -q -e unittest && exec python -m daodan_progress \"$@\"; exec python -m unittest \"$@\"' sh") in execute
    assert "pytest" not in prepare


def test_the_tests_dependencies_the_project_declares_are_installed_in_their_environment():
    """python-semver: its restore installs no test dependency (`uv sync` takes the `dev` group, which it
    does not define); its tests' dependencies are tox's. They go in the run's environment after the restore and
    before the project: the requirements by `uv pip install` from the folder of the file that declares them, the
    groups and extras by uv sync where uv restores the folder (its lock, its workspace), else by uv pip too. A line
    with a tox substitution or factor condition, which Daodan does not evaluate, is not installed, and is said."""
    deps = {"declared_in": "tox.ini#testenv", "requirements": ["pytest", "-r ./requirements.txt", "{env:EXTRA}",
                                                               "py310: mock"], "extras": ["test"], "groups": ["dev"]}
    tests = [{**PYTEST, "declared_in": ".pytest.ini", "deps": deps}]
    planned, prepare, _execute = scripts_of(tests, ["pyproject.toml", "uv.lock", "tox.ini"],
                                            texts={"pyproject.toml": PACKAGED})
    venv = preparation.python.venv(".")
    synced = (f"( cd /work/. && UV_PROJECT_ENVIRONMENT={venv} /usr/bin/env -u UV_FROZEN"
              " uv sync --locked -q --inexact --all-packages --no-install-project --group dev --extra test )")
    installed = f"( cd /work/. && uv pip install -q --python {venv}/bin/python pytest -r ./requirements.txt )"
    assert prepare.index(preparation.restore("uv", ["."])) < prepare.index(synced) < prepare.index(installed) \
        < prepare.index("--no-deps -e")
    [gap] = planned["gaps"]
    assert (gap["kind"], gap["path"]) == ("test_dependencies_not_installed", "tox.ini#testenv")
    assert "{env:EXTRA}, py310: mock" in gap["detail"] and "mock" not in prepare
    _planned, prepare, _execute = scripts_of(tests, ["pyproject.toml", "tox.ini"], texts={"pyproject.toml": PACKAGED})
    assert (f"( cd /work/. && uv pip install -q --python {venv}/bin/python pytest -r ./requirements.txt"
            " -e '.[test]' --group dev )") in prepare


# ------------------------------------------------------------------ the run, played

SITE = {"file": "tests/test_a.py", "line": 3, "column": 4, "name": "f", "role": "call", "end": [4, 4, 4, 7],
        "callees": [{"kind": "project", "file": "lib.py", "line": 0, "column": 0, "name": "f", "type": "function",
                     "native": False}]}


class Played:
    """The fake `container.run_in_container`: what it was given, and the outputs of the run it plays."""

    def __init__(self, execute: str = "DAODAN-DYNAMIC 0 python 3.13.18 1\nDAODAN-DYNAMIC 0 exit 0 12\n",
                 prepare: str = "", tests: str = "1 passed in 0.10s\n", observations=(SITE,), state: str = "done",
                 **result):
        self.execute, self.prepare, self.tests, self.observations = execute, prepare, tests, observations
        self.result = {"state": state, "exit_code": 0, "outputs": [], **result}
        self.calls: list[dict] = []

    def __call__(self, project, command, **given):
        self.calls.append({"project": project, "command": command, **given})
        if self.result["state"] == "gap":
            return self.result
        out_dir = Path(given["out_dir"])
        (out_dir / "out").mkdir(parents=True, exist_ok=True)
        (out_dir / "prepare.log").write_text(self.prepare, encoding="utf-8")
        (out_dir / "execute.log").write_text(self.execute, encoding="utf-8")
        (out_dir / "out" / "tests-0.log").write_text(self.tests, encoding="utf-8")
        for number, site in enumerate(self.observations):
            (out_dir / "out" / f"observed-0-{number}.json").write_text(json.dumps(
                {"exact": True, "python": "3.13.18", "stats": {}, "sites": [site]}), encoding="utf-8")
        return self.result


def observe(tmp_path, played: Played, tests=(PYTEST,), files=("pyproject.toml", "tests/test_a.py")):
    planned = plan(tests, files)
    with mock.patch.object(container, "run_in_container", side_effect=played):
        return observer.observe(tmp_path / "project", planned, tmp_path / "out", engine="the engine")


def test_what_a_project_process_forged_in_an_observation_file_is_left_out(tmp_path, monkeypatch):
    """The project's processes write in the output folder: a file there is not always the recorder's."""
    callee = SITE["callees"][0]
    forged = [{**SITE, "line": "3"}, {**SITE, "file": ["tests/test_a.py"]}, {**SITE, "callees": "f"},
              {**SITE, "callees": [{**callee, "column": "0"}]}, {**SITE, "callees": [{**callee, "wraps": "f"}]},
              {key: value for key, value in SITE.items() if key != "role"}, "site", None]
    result = observe(tmp_path, Played(observations=(SITE, *forged)))
    assert result["state"] == "ran" and result["sites"] == [SITE]
    out = tmp_path / "out" / "out"
    for number, whole in enumerate(("[]", '"sites"', '{"sites": {"file": 1}}')):
        (out / f"observed-0-9{number}.json").write_text(whole, encoding="utf-8")
    assert observer.sites(out) == [SITE]
    monkeypatch.setattr(dynamic, "RECORD_BYTES", 16)  # a file above the cap is not read
    assert observer.sites(out) == []


def test_the_tests_run_only_in_the_container_prepared_with_the_registries_and_run_with_no_network(tmp_path):
    played = Played()
    with mock.patch.object(container, "free_memory", return_value=6 * 2**30):
        result = observe(tmp_path, played)
    [call] = played.calls
    assert call["project"] == tmp_path / "project" and call["engine"] == "the engine"
    assert call["image"] == observer.IMAGE and call["memory"] == 5 * 2**30 and call["memory_exact"]
    assert call["env"]["DAODAN_CPUS"] == "2"
    assert "PYTEST_XDIST_AUTO_NUM_WORKERS" in call["workers"]["variables"]
    assert call["command"][:2] == ["sh", "-c"] and call["prepare"][:2] == ["sh", "-c"]  # the two phases
    assert call["outputs"] == [observer.OUT] and call["out_dir"] == tmp_path / "out"
    assert call["env"]["PATH"] == preparation.PATH and call["timeout"] > observer.LIMIT
    with mock.patch.object(preparation, "fetched", side_effect=lambda url, digest, name: Path(name)):
        carried = call["inputs"]()
    assert carried[f"{preparation.IN}/python_record.py"] == observer.RECORDER  # the recorder rides with the copy
    assert carried[f"{preparation.IN}/uv.tar.gz"] == Path("uv.tar.gz")
    assert result["state"] == "ran" and result["gaps"] == []
    assert result["sites"] == [SITE]
    assert result["runs"] == [{"root": ".", "runner": "pytest", "declared_in": PYTEST["declared_in"],
                               "state": "ran", "exit_code": 0, "seconds": 12, "python": "3.13.18",
                               "processes": 1}]


def test_a_site_two_processes_saw_is_one_site_with_the_callees_of_both(tmp_path):
    other = {**SITE, "callees": [{**SITE["callees"][0], "name": "g", "line": 4}]}
    result = observe(tmp_path, Played(observations=(SITE, other)))
    [site] = result["sites"]
    assert [callee["name"] for callee in site["callees"]] == ["f", "g"] and result["runs"][0]["processes"] == 2


def test_without_a_container_engine_the_observer_states_the_gap_and_runs_nothing_on_the_host(tmp_path):
    played = Played(state="gap", cause="no container engine answers", remedy="start Docker or Podman")
    with mock.patch("subprocess.run", side_effect=AssertionError("something ran on the host")), \
            mock.patch("subprocess.Popen", side_effect=AssertionError("something ran on the host")):
        result = observe(tmp_path, played)
    assert result == {"state": "gap", "cause": "no container engine answers", "remedy": "start Docker or Podman",
                      "sites": [], "runs": [], "gaps": []}


@pytest.mark.parametrize("execute, tests, kind, state, said", [
    ("DAODAN-DYNAMIC 0 python 3.13.18 1\nDAODAN-DYNAMIC 0 exit 5 1\n", "no tests ran in 0.01s\n",
     "no_tests", "no_tests", "no test"),
    ("DAODAN-DYNAMIC 0 python 3.13.18 1\nDAODAN-DYNAMIC 0 exit 2 1\n",
     "ERROR collecting tests/test_a.py\nModuleNotFoundError: No module named 'acme'\n",
     "tests_not_started", "not_started", "No module named 'acme'"),
    ("DAODAN-DYNAMIC 0 python 3.13.18 1\nDAODAN-DYNAMIC 0 exit 1 9\n", "FAILED tests/test_a.py::test_x\n"
     "=== 1 failed, 4 passed in 2.1s ===\n", "tests_failed", "ran", "1 failed, 4 passed"),
    ("DAODAN-DYNAMIC 0 python 3.13.18 1\nDAODAN-DYNAMIC 0 exit 1 0\n", "/venv/bin/python: No module named pytest\n",
     "tests_not_started", "not_started", "No module named pytest"),
    ("DAODAN-DYNAMIC 0 python 3.13.18 1\nDAODAN-DYNAMIC 0 exit 124 3600\n", "tests/test_a.py ..\n",
     "tests_timeout", "timeout", str(observer.LIMIT)),
    ("DAODAN-DYNAMIC 0 python 3.13.18 1\nDAODAN-DYNAMIC 0 exit 137 3630\n", "tests/test_a.py ..\n",
     "tests_timeout", "timeout", str(observer.LIMIT)),  # the interrupt was not enough: killed after the limit
    ("DAODAN-DYNAMIC 0 python 3.13.18 1\nDAODAN-DYNAMIC 0 exit 137 41\n", "tests/test_a.py ..\n",
     "tests_killed", "killed", "memory"),
    ("DAODAN-DYNAMIC 0 python 3.11.9 0\n", "", "python_too_old", "not_started", "3.11.9"),
    ("DAODAN-DYNAMIC 0 no-python\n", "", "tests_not_started", "not_started", "no Python environment"),
    ("DAODAN-DYNAMIC 0 python 3.13.18 1\n", "", "tests_not_started", "not_started", "ended before"),
])
def test_tests_that_do_not_run_to_their_end_are_a_gap_with_the_cause(tmp_path, execute, tests, kind, state, said):
    result = observe(tmp_path, Played(execute=execute, tests=tests))
    assert result["state"] == "ran" and result["runs"][0]["state"] == state
    [gap] = result["gaps"]
    assert gap["kind"] == kind and said in gap["detail"] and gap["path"] == "."


@pytest.mark.parametrize("tests, state, kinds", [
    ("__ ERROR collecting tests/test_b.py __\nE   ModuleNotFoundError: No module named 'acme'\n"
     "__ ERROR collecting tests/test_c.py __\nE   RuntimeError: no service\n=== 4 passed, 2 errors in 0.5s ===\n",
     "ran", ["tests_not_collected"]),
    ("__ ERROR collecting tests/test_b.py __\nE   ModuleNotFoundError: No module named 'acme'\n"
     "FAILED tests/test_a.py::test_x\n=== 1 failed, 3 passed, 1 error in 0.5s ===\n",
     "ran", ["tests_failed", "tests_not_collected"]),
    ("__ ERROR collecting tests/test_b.py __\nE   ModuleNotFoundError: No module named 'acme'\n"
     "__ ERROR collecting tests/test_c.py __\nE   RuntimeError: no service\n=== 2 errors in 0.5s ===\n",
     "not_started", ["tests_not_collected"])])
def test_test_modules_pytest_could_not_collect_are_one_gap_and_the_others_run(tmp_path, tests, state, kinds):
    result = observe(tmp_path, Played(execute="DAODAN-DYNAMIC 0 python 3.13.18 1\nDAODAN-DYNAMIC 0 exit 1 3\n",
                                      tests=tests))
    assert result["runs"][0]["state"] == state and [gap["kind"] for gap in result["gaps"]] == kinds
    gap = result["gaps"][-1]
    assert gap["modules"][0] == {"file": "tests/test_b.py", "error": "ModuleNotFoundError: No module named 'acme'"}
    assert gap["count"] == len(gap["modules"]) and "tests/test_b.py" in gap["detail"]


@pytest.mark.parametrize("runner, args", [("pytest", ["tests"]), ("unittest", ["discover", "-s", "tests"])])
def test_a_test_module_that_does_not_import_leaves_the_others_running(tmp_path, runner, args):
    """Real runs of both runners on one module that imports and one that does not. pytest stops at a collection
    error unless it is told not to, with its own option (`KEEP_GOING`); unittest loads each module apart and makes
    a failed import a test in error, so it needs nothing."""
    project = tmp_path / "project"
    (project / "tests").mkdir(parents=True)
    (project / "tests" / "test_good.py").write_text(
        "import unittest\n\n\nclass Good(unittest.TestCase):\n    def test_it(self):\n        self.assertTrue(True)\n",
        encoding="utf-8")
    (project / "tests" / "test_bad.py").write_text("import acme_missing\n", encoding="utf-8")
    test = {"root": ".", "runner": runner, "declared_in": "tox.ini", "args": args}
    [run] = plan([test], ["tox.ini", "tests/test_good.py", "tests/test_bad.py"])["runs"]
    env = {key: value for key, value in os.environ.items() if not key.startswith(("PYTEST", "PYTHON"))}
    done = subprocess.run([sys.executable, *run["argv"]], cwd=project, env=env, capture_output=True, text=True)
    log = done.stdout + done.stderr
    assert done.returncode == 1, log  # 2 is pytest's interrupted collection: nothing ran
    played = Played(execute=f"DAODAN-DYNAMIC 0 python 3.13.18 1\nDAODAN-DYNAMIC 0 exit {done.returncode} 1\n",
                    tests=log)
    result = observe(tmp_path, played, tests=[test], files=["tox.ini", "tests/test_good.py"])
    assert result["runs"][0]["state"] == "ran"
    if runner == "pytest":
        [gap] = result["gaps"]
        assert gap["kind"] == "tests_not_collected" and gap["modules"] == [
            {"file": "tests/test_bad.py", "error": "ModuleNotFoundError: No module named 'acme_missing'"}]
    else:
        assert "Ran 2 tests" in log and [gap["kind"] for gap in result["gaps"]] == ["tests_failed"]


def test_what_the_preparation_could_not_do_is_a_gap_of_the_run(tmp_path):
    prepare = ("DAODAN-MISSING python@3.12.4\n"
               "DAODAN-RESTORE-FAILED uv .\nerror: No solution found\nDAODAN-RESTORE-END\n"
               "DAODAN-VCS-FAILED pip tools\n  × Failed to download and build `mylib @\nDAODAN-VCS-END\n"
               "DAODAN-DYNAMIC 0 not-installed\nerror: build backend failed\nDAODAN-DYNAMIC-END\n"
               f"DAODAN-DYNAMIC 0 brought pytest {observer.PYTEST}\n")
    result = observe(tmp_path, Played(prepare=prepare))
    found = {gap["kind"]: gap for gap in result["gaps"]}
    assert set(found) == {"toolchain_unavailable", "restore_failed", "vcs_not_installed", "project_not_installed",
                          "runner_brought"}
    assert "mylib" in found["vcs_not_installed"]["detail"]
    assert "build backend failed" in found["project_not_installed"]["detail"]
    assert observer.PYTEST in found["runner_brought"]["detail"]


def test_what_the_copy_of_the_project_left_out_is_a_gap_of_the_run(tmp_path):
    """A link Git tracks whose target lies outside the project stays out of the copy (`container.copy_perimeter`),
    and the container's result says so."""
    left = {"kind": "link_outside", "path": "tests/up.py", "target": "../../x.py", "detail": "tests/up.py ..."}
    assert left in observe(tmp_path, Played(gaps=[left]))["gaps"]


def test_test_dependencies_that_cannot_be_installed_are_a_gap_naming_them(tmp_path):
    deps = {"declared_in": "tox.ini#testenv", "requirements": ["pytest-cov==99"]}
    prepare = "DAODAN-DYNAMIC 0 deps-failed\n  × No solution found when resolving dependencies:\nDAODAN-DYNAMIC-END\n"
    [gap] = observe(tmp_path, Played(prepare=prepare), tests=({**PYTEST, "deps": deps},))["gaps"]
    assert (gap["kind"], gap["path"]) == ("test_dependencies_not_installed", "tox.ini#testenv")
    assert "pytest-cov==99" in gap["detail"] and "No solution found" in gap["detail"]


def test_the_preparation_reaches_the_hosts_the_project_declares(tmp_path):
    planned = plan([PYTEST], ["requirements.txt", "tests/test_a.py"])
    planned["declared"] = {"hosts": ("pypi.corp.example",), "where": {}}  # what dynamic.run adds to every plan
    played = Played()
    with mock.patch.object(container, "run_in_container", side_effect=played):
        observer.observe(tmp_path / "project", planned, tmp_path / "out", engine="the engine")
    [call] = played.calls
    assert "pypi.corp.example" in call["registries"]


def test_tests_that_reach_for_a_service_or_the_network_are_said(tmp_path):
    """The execution has no network, only the services the project's CI declares, which the step starts beside
    it: a test that reaches for another one, or for the network (a name with no address, a host the run's gateway
    refuses with the TLS alert access_denied), is said."""
    tests = ("E   ConnectionRefusedError: [Errno 111] Connection refused\n"
             "E   socket.gaierror: [Errno -3] Temporary failure in name resolution\n"
             "E   ssl.SSLError: [SSL: TLSV1_ALERT_ACCESS_DENIED] tlsv1 alert access denied (_ssl.c:1010)\n"
             "=== 3 failed, 1 passed ===\n")
    result = observe(tmp_path, Played(execute="DAODAN-DYNAMIC 0 python 3.13.18 1\nDAODAN-DYNAMIC 0 exit 1 4\n",
                                      tests=tests))
    assert [gap["kind"] for gap in result["gaps"]] == ["tests_failed", "services_unreachable"]
    assert "3 lines" in result["gaps"][1]["detail"]


def test_a_preparation_that_fails_or_a_run_the_engine_ends_is_a_gap_with_its_cause(tmp_path):
    """Nothing is kept of such a run: the next one tries again."""
    result = observe(tmp_path, Played(state="failed", cause="preparation exited with code 70; see prepare.log",
                                      prepare="DAODAN-MISSING uv@0.11.28\n", execute="", observations=()))
    assert result["state"] == "failed" and result["sites"] == [] and result["runs"] == []
    assert "preparation exited with code 70" in result["cause"] and str(tmp_path / "out") in result["remedy"]
    assert [gap["kind"] for gap in result["gaps"]] == ["toolchain_unavailable"]


def test_a_python_the_recorder_is_not_verified_on_is_said(tmp_path):
    result = observe(tmp_path, Played(execute="DAODAN-DYNAMIC 0 python 3.14.1 1\nDAODAN-DYNAMIC 0 exit 0 2\n"))
    [gap] = result["gaps"]
    assert gap["kind"] == "recorder_unverified" and "3.14.1" in gap["detail"]


BLOCKED = '''import signal, time
def work():
    return 1
work()
signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGUSR2})  # as a toolkit's loop waiting in C: no handler runs
print("waiting", flush=True)
time.sleep(4)
'''
SLOW_WRITE = '''import importlib.util, os, signal, sys, threading, time
spec = importlib.util.spec_from_file_location("record", sys.argv[1])
record = importlib.util.module_from_spec(spec)
spec.loader.exec_module(record)
plain = record.write
def slow(*args, **kwargs):  # a large interval: Python runs, so a second signal's handler runs inside the first's
    end = time.time() + 1
    while time.time() < end:
        pass
    return plain(*args, **kwargs)
record.write = slow
dir = os.environ["DYN_INTERVAL_DIR"]
def again():
    time.sleep(0.3)
    with open(os.path.join(dir, "seq"), "w") as stream:
        stream.write("1")
    os.kill(os.getpid(), signal.SIGUSR2)
with open(os.path.join(dir, "seq"), "w") as stream:
    stream.write("0")
threading.Thread(target=again, daemon=True).start()
os.kill(os.getpid(), signal.SIGUSR2)
for _ in range(40):
    time.sleep(0.1)
'''
recorded = pytest.mark.skipif(not hasattr(sys, "monitoring"), reason="the recorder needs sys.monitoring (3.12+)")


def _intervals(folder: Path) -> list[str]:
    return sorted(path.name for path in folder.glob("interval-*.json"))


@recorded
def test_an_interval_is_written_while_the_main_thread_waits_in_c_and_only_once(tmp_path):
    """A Qt, wx or Tk loop waits in C, where Python runs no signal handler: the recorder's thread, woken by the
    signal's pipe, writes the interval at once; the handler, run later, finds it written."""
    project, site, intervals = tmp_path / "project", tmp_path / "site", tmp_path / "intervals"
    project.mkdir()
    (project / "app.py").write_text(BLOCKED, encoding="utf-8")
    subprocess.run([sys.executable, str(SCRIPTS / "dynamic/python_record.py"), "site", str(site)], check=True)
    env = {**os.environ, "PYTHONPATH": str(site), "DYN_ROOT": str(project), "DYN_INTERVAL_DIR": str(intervals)}
    with subprocess.Popen([sys.executable, "app.py"], cwd=project, env=env, stdout=subprocess.PIPE, text=True) as app:
        assert app.stdout.readline().strip() == "waiting"
        (intervals / "seq").write_text("0", encoding="utf-8")
        os.kill(app.pid, signal.SIGUSR2)
        for _ in range(60):
            if _intervals(intervals):
                break
            time.sleep(0.05)
        assert app.poll() is None, "written only once the wait in C ended"
        [name] = _intervals(intervals)
        assert any(site["name"] == "work" for site in json.loads((intervals / name).read_text())["sites"])
        assert app.wait(timeout=30) == 0
    assert _intervals(intervals) == [name]


def test_the_installed_distributions_are_read_once_for_all_the_intervals(tmp_path, monkeypatch):
    """Each SIGUSR2 writes an interval within the driver's 2 s: walking every file of every distribution at each write
    took longer than that with a Qt binding installed (measured), so no press of a Qt window was recorded."""
    spec = importlib.util.spec_from_file_location("record_once", SCRIPTS / "dynamic/python_record.py")
    record = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(record)
    read = []
    plain = importlib.metadata.distributions
    monkeypatch.setattr(importlib.metadata, "distributions", lambda: read.append(1) or plain())
    for number in range(2):
        out = tmp_path / f"interval-{number}.json"
        record.write(out, str(tmp_path), None, None, [(("c", "pytest", "fixture"), None)], {}, {}, {})
        assert json.loads(out.read_text())["stats"]["callees"] == 1
    assert read == [1]
    assert record.PACKAGES[os.path.normcase(os.path.abspath(pytest.__file__))] == ("pytest", pytest.__version__)


@recorded
def test_a_signal_during_a_write_is_answered_after_it_and_never_hangs_the_app(tmp_path):
    """The driver gives up waiting and marks again while the first interval is still being written: the handler
    of the second signal runs inside the first's, in the same thread, and must not wait for the lock it holds."""
    intervals = tmp_path / "intervals"
    env = {**os.environ, "DYN_ROOT": str(tmp_path), "DYN_INTERVAL_DIR": str(intervals)}
    done = subprocess.run([sys.executable, "-I", "-c", SLOW_WRITE, str(SCRIPTS / "dynamic/python_record.py")],
                          env=env, cwd=tmp_path, capture_output=True, text=True, timeout=30)
    assert done.returncode == 0, done.stderr[-800:]
    assert [name.split("-")[1] for name in _intervals(intervals)] == ["0", "1"]


WRAPPER_RUN = '''import functools
from unittest.mock import MagicMock
import ext_wrappers
import app

app.cached(1)
app.plain_wrapped(2)
app.instance_wrapped(3)
app.ambiguous(4)
app.mocked(5)
'''


@recorded
def test_recorder_unwraps_pep362_and_single_target_external_wrappers_without_touching_mocks(tmp_path):
    project, ext, site, out = tmp_path / "project", tmp_path / "ext", tmp_path / "site", tmp_path / "out.json"
    project.mkdir()
    ext.mkdir()
    (ext / "ext_wrappers.py").write_text(
        "def bare_decorator(fn):\n"
        "    def inner(*a, **kw):\n"
        "        return fn(*a, **kw)\n"
        "    return inner\n\n"
        "class CallableWrapper:\n"
        "    def __init__(self, target):\n"
        "        self._target = target\n"
        "    def __call__(self, *a, **kw):\n"
        "        return self._target(*a, **kw)\n\n"
        "class TwoTargets:\n"
        "    def __init__(self, a, b):\n"
        "        self.a = a\n"
        "        self.b = b\n"
        "    def __call__(self, x):\n"
        "        return self.a(x)\n",
        encoding="utf-8",
    )
    (project / "app.py").write_text(
        "import functools\n"
        "from unittest.mock import MagicMock\n"
        "import ext_wrappers\n\n"
        "@functools.lru_cache(maxsize=4)\n"
        "def cached(x):\n"
        "    return x\n\n"
        "@ext_wrappers.bare_decorator\n"
        "def plain_wrapped(x):\n"
        "    return x\n\n"
        "def _raw(x):\n"
        "    return x\n\n"
        "def _other(x):\n"
        "    return x\n\n"
        "instance_wrapped = ext_wrappers.CallableWrapper(_raw)\n"
        "ambiguous = ext_wrappers.TwoTargets(_raw, _other)\n"
        "mocked = MagicMock()\n",
        encoding="utf-8",
    )
    (project / "run.py").write_text(WRAPPER_RUN, encoding="utf-8")
    subprocess.run([sys.executable, str(SCRIPTS / "dynamic/python_record.py"), "site", str(site)], check=True)
    py_path = os.pathsep.join([str(site), str(ext)])
    env = {**os.environ, "PYTHONPATH": py_path, "DYN_ROOT": str(project), "DYN_OUT": str(out)}
    done = subprocess.run([sys.executable, "run.py"], cwd=project, env=env, capture_output=True, text=True, timeout=30)
    assert done.returncode == 0, done.stderr
    recorded_sites = {s["name"]: s["callees"][0] for s in json.loads(out.read_text(encoding="utf-8"))["sites"]
                      if s["file"] == "run.py"}
    assert recorded_sites["cached"]["wraps"]["name"] == "cached"
    assert recorded_sites["plain_wrapped"]["wraps"]["name"] == "plain_wrapped"
    assert recorded_sites["instance_wrapped"]["wraps"]["name"] == "_raw"
    assert "wraps" not in recorded_sites["ambiguous"]
    assert recorded_sites["mocked"].get("mock") is True and "wraps" not in recorded_sites["mocked"]
