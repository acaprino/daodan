"""The environment a run gives a project's commands: the Python a suite runs on, the environment the preparation
restores, the gate before a module's start, and what a CI step leaves for the steps and the command after it. A test
marked `xfail` asserts the correct behaviour of a defect still open (its reason says which); once the defect is fixed
it passes, the strict marker fails the run, and the marker goes. A test whose name says `documents` pins today's
behaviour where the correct one waits for an owner's decision, named beside it.

No project code runs: every decision under test is a function of Daodan's, given files written here."""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest

from daodan.core import container, dynamic, preparation
from daodan.core.dynamic import module_runtime
from daodan.core.dynamic import python as observer
from daodan.core.dynamic import recipe
from daodan.core.premap import mercury_ci
from daodan.core.preparation.python import install_steps

WORKFLOW = ".github/workflows/tests.yml"
PYTEST = {"runner": "pytest", "root": ".", "declared_in": "pyproject.toml"}


def workflow(*steps, tests=(PYTEST,), rel: str = WORKFLOW) -> tuple[dict, list[dict]]:
    """The record of one resolved Ubuntu job `check` with `steps` (a `run` text, or a step), and the reader's gaps."""
    doc = {"jobs": {"check": {"runs-on": "ubuntu-latest", "daodanUbuntu": True, "steps": [
        {"daodanUbuntu": True, **(step if isinstance(step, dict) else {"run": step})} for step in steps]}}}
    facts, gaps = mercury_ci._workflows({"returncode": 0, "stdout": f"{rel}\n{json.dumps(doc)}\n", "stderr": ""},
                                      lambda _: None, list(tests))
    return {"tests": list(tests), **facts}, gaps


def project(root: Path, files: dict) -> Path:
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    return root


# ------------------------------------------------------------------------------------- the suite's Python

def test_a_suite_whose_range_excludes_the_image_python_runs_on_an_installed_one():
    """A pytest suite in a project without uv, `requires-python >=3.13`. Correct: a run, and no `python_unavailable`."""
    suite = {"root": ".", "runner": "pytest", "declared_in": "pyproject.toml#tool.pytest.ini_options", "args": []}
    record = {"tests": [suite],
              "toolchains": [{"tool": "python", "version": ">=3.13", "declared_in": "pyproject.toml"}]}
    found = observer.plan(record, ["pyproject.toml", "tests/test_a.py"], lambda rel: "")
    assert found["runs"] and not [gap for gap in found["gaps"] if gap["kind"] == "python_unavailable"], found


@pytest.mark.parametrize("order", ["exact-first", "range-first"])
def test_a_named_version_inside_a_range_is_the_one_installed(order):
    """`.python-version` says 3.13 and pyproject says `>=3.13`. Correct: no gap, and 3.13 installed."""
    exact = {"tool": "python", "version": "3.13", "declared_in": ".python-version"}
    ranged = {"tool": "python", "version": ">=3.13", "declared_in": "pyproject.toml"}
    stated = [exact, ranged] if order == "exact-first" else [ranged, exact]
    gap, asked = observer._python(stated)
    installed = preparation.toolchains(asked)
    assert (gap, installed["gaps"], asked) == (None, [], [exact, ranged])
    assert any("==3.13.*" in line for line in installed["lines"])  # the newest 3.13 of the range


def test_a_ci_step_bound_to_an_environment_runs_its_tools():
    """`pip install -r backend/requirements-dev.txt`, then `tox`, with one restored environment. Correct: the step
    puts the environment on its PATH (or activates it)."""
    step = {"declared_in": "w#jobs.t.steps.1", "cwd": ".", "run": "pip install -r backend/requirements-dev.txt\ntox"}
    [bound] = install_steps([step], {"backend": "/daodan/state/venvs/backend/bin/python"})
    if "uv pip install" not in bound["run"]:
        pytest.fail(f"setup: the step is not bound to the environment: {bound}")
    assert "PATH=" in bound["run"] or "activate" in bound["run"], bound["run"]


def test_ci_activation_keeps_python_and_uv_in_the_selected_environment():
    step = {"cwd": "service", "run": "python -m example.prepare"}
    [bound] = install_steps([step], {"service": "/env/api/bin/python", "worker": "/env/job/bin/python"})
    assert bound["run"].endswith(step["run"])
    assert "/env/api/bin/python" in bound["run"] and "/env/job" not in bound["run"]
    for name in ("PATH", "VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT", "UV_FROZEN"):
        assert f"export {name}=" in bound["run"]


def test_documents_that_a_root_step_is_left_as_written_with_two_environments():
    """The same step with two restored environments (`backend`, `worker`) and none for its folder `.`: its `pip` is
    left as written."""
    # Open decision D21: whether each unit has one Python environment shared by index, modules and observer; which
    # environment a step from the root installs into follows it.
    step = {"declared_in": "w#jobs.t.steps.1", "cwd": ".", "run": "pip install -r backend/requirements-dev.txt\ntox"}
    [out] = install_steps([step], {"backend": "/daodan/state/venvs/backend/bin/python",
                                   "worker": "/daodan/state/venvs/worker/bin/python"})
    assert out["run"] == step["run"]


def test_requirements_txt_gives_an_environment():
    """`requirements.txt` at the root, or a `setup.py` alone (pip builds it): the preparation restores a pip
    environment there."""
    assert preparation.python_environments(["requirements.txt"]) == {".": "pip"}
    assert preparation.python_environments(["setup.py", "setup.cfg", "pkg/__init__.py"]) == {".": "pip"}


@pytest.mark.parametrize("files", [["requirements-dev.txt", "app.py"], ["requirements/base.txt", "app.py"]],
                         ids=["requirements-dev", "requirements-folder"])
def test_a_python_project_declared_another_way_gets_an_environment(files):
    """Correct: an environment for `.`."""
    assert "." in preparation.python_environments(files), preparation.python_environments(files)


def test_requirements_files_that_do_not_install_together_leave_one_installed_and_are_named(tmp_path):
    """Two requirements files, one with a space in its name, that uv refuses together. The first alone is installed,
    the restore's gap names both and uv's reason, and the suites of the folder are not stopped (`scoped`'s mark)."""
    folder = project(tmp_path / "work", {"my requirements.txt": "flask\n", "requirements/docs.txt": "flask==1\n"})
    uv = project(tmp_path / "bin", {"uv": '#!/bin/sh\nfor a; do printf "[%s]" "$a"; done >> "$CALLS"; echo >> "$CALLS"\n'
                                          'case "$*" in *docs.txt*) echo "error: No solution found" >&2; exit 1;; esac\n'})
    (uv / "uv").chmod(0o755)
    line = preparation.restore("pip", ["."], scoped=True, project_python=True)
    line = line.replace(preparation.LOG, str(tmp_path / "restore.log")).replace(preparation.STATE, str(tmp_path / "state"))
    done = subprocess.run(["sh", "-c", line], cwd=folder, capture_output=True, text=True, timeout=60, env={
        "PATH": f"{uv}:{os.environ['PATH']}", "CALLS": str(tmp_path / "calls"),
        "DAODAN_RESTORE_FAILURE": str(tmp_path / "failed")})
    [_venv, both, alone] = (tmp_path / "calls").read_text(encoding="utf-8").splitlines()
    assert both.endswith("[-r][my requirements.txt][-r][requirements/docs.txt]") and alone.endswith("[-r][my requirements.txt]")
    [gap] = preparation.restore_gaps(done.stderr)
    assert (gap["kind"], gap["path"]) == ("restore_failed", ".") and "No solution found" in gap["detail"]
    assert "my requirements.txt is installed alone" in gap["detail"] and "requirements/docs.txt" in gap["detail"]
    assert not (tmp_path / "failed").exists()


@pytest.mark.parametrize("files, run, stops", [
    (["requirements-dev.txt", "requirements-apt.txt"], "pip install -r requirements-dev.txt", False),
    (["requirements-dev.txt", ".ci/requirements.txt"], "pip install -r requirements-dev.txt", False),
    (["requirements-dev.txt"], None, True), (["requirements.txt"], "pip install -r requirements-dev.txt", True)])
def test_a_suite_whose_own_step_installs_its_requirements_is_not_stopped_by_the_restore(tmp_path, files, run, stops):
    """Requirements files of other names alone say not which one a suite needs: a project's step that installs them does,
    and a failed restore of all of them together does not keep the suite from running. The `requirements.txt` that a
    pipeline keeps in `.ci/` changes nothing of that."""
    root = project(tmp_path, {**{rel: "flask\n" for rel in files}, "app.py": ""})
    for argv in (["init", "-q"], ["add", "-A"]):  # of `.ci/` the perimeter has only what Git tracks
        subprocess.run(["git", *argv], cwd=root, check=True, timeout=60)
    planned = {"apps": [{"root": ".", "family": "python", "verify": [{"runner": "pytest", "argv": ["pytest"]}]}],
               "beside": {"steps": [{"cwd": ".", "run": run}] if run else []}}
    prepared = preparation.python.plan(root, planned)
    marker = preparation.python.failure_marker("pip", ".")
    assert any(marker in line for line in prepared["lines"]) is stops, prepared


def test_documents_that_a_pipfile_gives_no_environment():
    """`Pipfile` and `Pipfile.lock`: no environment."""
    # Open decision D21 (one environment per unit, and with which manager): Pipenv has no restorer in Daodan.
    assert preparation.python_environments(["Pipfile", "Pipfile.lock", "app.py"]) == {}


# ------------------------------------------------------------------------- the gate before a module's start

def test_the_gate_before_a_start_installs_the_suite_s_dependency_group(tmp_path):
    """A pytest suite whose dependencies are the `test` group of pyproject.toml. Correct: the gate's line carries the
    same `deps` the observer's run does."""
    root = project(tmp_path / "project", {
        "pyproject.toml": ('[project]\nname = "demo"\nversion = "1.0"\n\n'
                           '[dependency-groups]\ntest = ["pytest", "httpx"]\n'),
        "tests/test_app.py": "def test_ok():\n    assert True\n"})
    deps = {"declared_in": "pyproject.toml#dependency-groups.test", "groups": ["test"]}
    record = {"tests": [{"root": ".", "runner": "pytest", "declared_in": "pyproject.toml", "deps": deps}]}
    observed = observer.plan(record, ["pyproject.toml", "tests/test_app.py"],
                             lambda rel: (root / rel).read_text(encoding="utf-8") if (root / rel).is_file() else "")
    if [run.get("deps") for run in observed["runs"]] != [deps]:
        pytest.fail(f"setup: the observer's run does not carry the group: {observed['runs']}")
    rows = module_runtime.tests(record, {"root": ".", "family": "python"}, root)
    assert [row.get("deps") for row in rows] == [deps], rows


def test_the_gate_runs_a_suite_the_recorder_cannot_observe(tmp_path):
    """A pytest suite on a declared Python 3.11, which the observer's recorder refuses (`python_too_old`). Correct: the
    gate's line still runs pytest."""
    root = project(tmp_path / "project", {"pyproject.toml": '[project]\nname = "demo"\nversion = "1.0"\n',
                                          "tests/conftest.py": "", ".python-version": "3.11\n"})
    record = {"tests": [{"root": ".", "runner": "pytest", "declared_in": "tests/conftest.py", "args": []}],
              "toolchains": [{"tool": "python", "version": "3.11", "declared_in": ".python-version"}]}
    rows = module_runtime.tests(record, {"root": ".", "family": "python"}, root)
    assert rows and all(row.get("argv") for row in rows), rows


# ----------------------------------------------------------------- what a CI step leaves for what follows

def test_documents_that_a_linked_npm_ci_runs_beside_the_restore():
    """A linked `npm ci` before `pytest` is a default step of the suite and of the start, run as written beside the
    specialist's own restore."""
    # Open (C09.4): whether a CI install the specialist also restores should be a default step, an optional one, or
    # run in the module's environment; the report records no decision on it.
    record, _ = workflow("npm ci", "pytest")
    assert [step["run"] for step in dynamic.ci_steps(record, [PYTEST])["steps"]] == ["npm ci"]
    assert [step["run"] for step in recipe.Needs(record).together([{"root": "."}])["steps"]] == ["npm ci"]


def test_the_tools_a_ci_step_installs_are_on_the_command_s_path():
    """Correct: `$GOPATH/bin` and `$CARGO_HOME/bin` are on the run's PATH."""
    places = preparation.PATH.split(":")
    assert f"{preparation.ENV['GOPATH']}/bin" in places and f"{preparation.ENV['CARGO_HOME']}/bin" in places, places


def test_a_step_that_writes_github_env_is_told_or_carried():
    """`echo "A=1" >> "$GITHUB_ENV"` before `pytest`. Correct: the step has a cause, or the replay gives it a
    `GITHUB_ENV` file."""
    record, _ = workflow('echo "A=1" >> "$GITHUB_ENV"', "pytest")
    facts = [step for step in record.get("ci_steps", ()) if step["declared_in"].endswith("steps.0")]
    script = container.steps_script(dynamic.ci_steps(record, [PYTEST])["steps"], 60, "t")
    assert any("cause" in step for step in facts) or "GITHUB_ENV=" in script or "export GITHUB_ENV" in script, {
        "facts": facts, "script": script}


def test_a_variable_exported_by_a_gitlab_before_script_reaches_the_tests_or_is_told():
    """`default.before_script`: `apt-get update`, `apt install -y ffmpeg`, `export KEEP=yes`; job `unit` runs
    `pytest`. Correct: the tests get `KEEP`, or a gap names it."""
    doc = {"default": {"before_script": ["apt-get update", "apt install -y ffmpeg", "export KEEP=yes"]},
           "unit": {"script": ["pytest"]}}
    facts, gaps = mercury_ci._workflows({"returncode": 0, "stdout": f".gitlab-ci.yml\n{json.dumps(doc)}\n",
                                       "stderr": ""}, lambda _: None, [PYTEST])
    plan = dynamic.ci_steps({"tests": [PYTEST], **facts}, [PYTEST])
    assert "KEEP" in plan["env"] or "KEEP" in json.dumps(gaps + plan["gaps"]), {"plan": plan, "gaps": gaps}


def test_an_install_guarded_on_the_runner_os_is_read_or_runs():
    """`if [ "$RUNNER_OS" == "Linux" ]; then … apt-get install -y libegl1 xvfb; fi` (bash), then `pytest`. Correct:
    the packages are read, or the replayed step gets `RUNNER_OS`."""
    script = 'if [ "$RUNNER_OS" == "Linux" ]; then\n  sudo apt-get update\n  sudo apt-get install -y libegl1 xvfb\nfi'
    record, _ = workflow({"shell": "bash", "run": script}, "pytest")
    steps = dynamic.ci_steps(record, [PYTEST])["steps"]
    replay = container.steps_script(steps, 60, "token")
    assert any(step.get("packages") for step in steps) or "RUNNER_OS=" in replay, {"steps": steps}
