"""The installations Daodan reads in a CI job (`preparation/system_packages.py`, the CI reader's setup steps) and what
a run does with them. A test marked `xfail` asserts the correct behaviour of a defect still open (its reason says
which); once the defect is fixed it passes, the strict marker fails the run, and the marker goes. A test whose name
says `documents` pins today's behaviour where the correct one waits for an owner's decision, named beside it.

No project code runs: the CI documents are written here as `workflow_linux.mjs` annotates them, and the one run goes
through the fake engine of `tests/test_codebase_map_container.py`."""
from __future__ import annotations

import contextlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import dynamic  # noqa: E402
from daodan.core.premap import renovate  # noqa: E402
from daodan.core.preparation import system_packages  # noqa: E402

WORKFLOW = ".github/workflows/tests.yml"
GITLAB = ".gitlab-ci.yml"
PYTEST = {"runner": "pytest", "root": ".", "declared_in": "pyproject.toml"}
PPA = "sudo add-apt-repository -y ppa:deadsnakes/ppa\nsudo apt-get update\nsudo apt-get install -y python3.7-dev"


def read(rel: str, doc: dict, tests=()) -> tuple[dict, list[dict]]:
    """The facts and gaps of the CI reader for one document as `workflow_linux.mjs` annotates it."""
    return renovate._workflows({"returncode": 0, "stdout": f"{rel}\n{json.dumps(doc)}\n", "stderr": ""},
                               lambda _: None, list(tests))


def workflow(*steps, tests=(PYTEST,)) -> tuple[dict, list[dict]]:
    """One job `check` on a resolved Ubuntu runner with `steps` (a `run` text, or a step); the record holds `tests`."""
    doc = {"jobs": {"check": {"runs-on": "ubuntu-latest", "daodanUbuntu": True, "steps": [
        {"daodanUbuntu": True, **(step if isinstance(step, dict) else {"run": step})} for step in steps]}}}
    facts, gaps = read(WORKFLOW, doc, tests)
    return {"tests": list(tests), **facts}, gaps


def planned(record: dict, gaps: list[dict], tests=(PYTEST,)) -> dict:
    """The suite's default steps and every gap the reader and the plan give."""
    plan = dynamic.ci_steps(record, list(tests))
    return {"steps": plan["steps"], "gaps": gaps + plan["gaps"]}


# -------------------------------------------------------------------------------------------- APT names

def test_an_install_after_a_repository_command_is_not_lifted_ahead_of_it():
    """A step adds the deadsnakes PPA, updates and installs `python3.7-dev`, which only that PPA has. Correct: the
    install stays where the step writes it."""
    lifted, rest = system_packages.extract(PPA)
    assert "python3.7-dev" not in lifted, {"lifted": lifted, "rest": rest}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The package-name check wants a last character that is a letter or a digit, so `g++` (a valid Debian name) makes "
    "the whole `apt-get install` that names it unread (C08.4, R1-B.6)"))
def test_an_install_that_names_g_plus_plus_is_read():
    """`sudo apt-get install -y g++ libboost-dev`. Correct: both names are requested and lifted. This contradicts
    `test_apt_uses_the_same_plain_names_for_discovery_and_installation`, which fixes the refusal of a trailing `+`."""
    assert system_packages.requested(["sudo", "apt-get", "install", "-y", "g++", "libboost-dev"]) == ["g++",
                                                                                                    "libboost-dev"]
    assert system_packages.extract("sudo apt-get install -y g++ cmake")[0] == ["g++", "cmake"]


def test_a_name_apt_would_read_as_a_pattern_is_refused_or_patterns_are_off():
    """`install(["l.b"])`. Correct: it raises, or the command sets `APT::Cmd::Pattern-Only`."""
    try:
        text = system_packages.install(["l.b"])
    except ValueError:
        return
    assert "Pattern-Only" in text, text


@pytest.mark.parametrize("line", [
    "DEBIAN_FRONTEND=noninteractive apt-get install -y libpq-dev",
    "sudo DEBIAN_FRONTEND=noninteractive apt-get install -y libpq-dev",
    "sudo -E apt-get install -y libpq-dev",
    "apt-get install -y libpq-dev > /dev/null",
    "apt-get install -y libpq-dev || true",
    "apt-get -qqy install libpq-dev",
], ids=["frontend-variable", "sudo-frontend-variable", "sudo-E", "redirect", "or-true", "combined-flags"])
@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The common spellings of `apt-get install` in CI (a variable before it, `sudo -E`, a redirection, `|| true`, "
    "combined flags) are not read, and leave no fact and no gap (C08.1, R1-B.5, R1-C.4)"))
def test_a_common_spelling_of_an_apt_install_is_read_or_told(line):
    """A job whose only steps are the install and `./checks`. Correct: `libpq-dev` is offered, or a gap names it."""
    record, gaps = workflow(line, "./checks", tests=())
    assert "libpq-dev" in json.dumps([record, gaps]), {"record": record, "gaps": gaps}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A `${{ … }}` expression anywhere in a step's script gives the Bash tree an error, so the literal `apt-get "
    "install` on another line of the step is dropped (C08.1, R1-B.8)"))
def test_an_expression_on_another_line_keeps_the_literal_install():
    """`sudo apt-get install -y libfoo-dev`, then `echo "v=${{ matrix.python }}" >> $GITHUB_OUTPUT`, before
    `pytest`. Correct: `libfoo-dev` is installed for the suite."""
    record, gaps = workflow('sudo apt-get install -y libfoo-dev\necho "v=${{ matrix.python }}" >> $GITHUB_OUTPUT',
                            "pytest")
    plan = planned(record, gaps)
    assert any(step.get("packages") == ["libfoo-dev"] for step in plan["steps"]), plan


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "Daodan's APT command always adds `--no-install-recommends`, so a package the CI installs with its recommended "
    "packages is installed without them (C13.1, R1-C.3)"))
def test_the_apt_command_installs_what_the_ci_installs():
    """`install(["xvfb"])` for a CI that writes `apt-get install -y xvfb`. Correct: no `--no-install-recommends`."""
    assert "--no-install-recommends" not in system_packages.install(["xvfb"])


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "An offered installer command is joined again with `shlex.join`, which quotes a glob such as "
    "`requirements/*.txt`, so it reads a file named with an asterisk instead of the files the CI's shell expands "
    "(C08.13, R1-B.11)"))
def test_an_offered_install_keeps_its_glob_expandable():
    """`pip install -r requirements/*.txt` offered from a GitLab line. Correct: no offer, or the glob unquoted."""
    step = system_packages.option(".", ["pip", "install", "-r", "requirements/*.txt"], GITLAB + "#t.script.0")
    assert step is None or "'requirements/*.txt'" not in step["run"], step


def test_one_pip_installation_seen_in_two_jobs_is_one():
    """`pip install -r requirements.txt` bound to the suite in `test`, and the same offered from `lint`. Correct: one
    installation and one step."""
    bound = {"declared_in": GITLAB + "#test.before_script.0", "tests": "pyproject.toml", "cwd": ".",
             "run": "pip install -r requirements.txt"}
    extra = system_packages.option(".", ["pip", "install", "-r", "requirements.txt"], GITLAB + "#lint.before_script.0")
    steps, prepares = system_packages.installations([bound, extra], [{"declared_in": "pyproject.toml", "root": "."}])
    assert (len(steps), len(prepares)) == (1, 1), {"steps": steps, "prepares": prepares}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "An `apt install $(cat …)` whose names the shell computes is read neither as an installation nor as a gap: its "
    "names never reach Daodan's APT phase and the plan says nothing of them (C07.1, R3-F.1)"))
def test_a_computed_install_is_told():
    """`sudo apt install $(cat .github/linux-deps.txt) git mold clang` before `pytest`. Correct: a gap names the
    step."""
    record, gaps = workflow("sudo apt install $(cat .github/linux-deps.txt) git mold clang", "pytest")
    plan = planned(record, gaps)
    assert [gap for gap in plan["gaps"] if gap.get("path") == f"{WORKFLOW}#jobs.check.steps.0"], plan


@pytest.mark.parametrize("test", ["echo installed\npytest", "PYTHONPATH=src pytest", "pytest | tee log",
                                  "pytest > out.log"],
                         ids=["command-between", "variable-before-runner", "pipe", "redirect"])
@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "An install in the same step as the tests is dropped with no gap when another command stands between them or "
    "the test command is not a plain command (`PYTHONPATH=src pytest`, a pipe, a redirection) (C08.2, R1-A.5, "
    "R4-V8.N1)"))
def test_an_install_in_the_test_step_reaches_the_suite(test):
    """One step: `sudo apt-get install -y libgl1`, then the tests. Correct: `libgl1` is installed for the suite, or
    a gap names it."""
    record, gaps = workflow("sudo apt-get install -y libgl1\n" + test)
    plan = planned(record, gaps)
    assert any(step.get("packages") == ["libgl1"] for step in plan["steps"]) or "libgl1" in json.dumps(plan["gaps"]), \
        {"plan": plan, "ci_steps": record.get("ci_steps")}


# ------------------------------------------------------------------------------------ the suite's run

def test_a_linked_apt_step_is_a_default_step_of_its_suite():
    """`sudo apt-get install -y libgl1-mesa-glx`, then `pytest`: the package is a default step of the suite's run,
    preselected and chosen (spec «Preparation»: a linked setup step follows its test)."""
    record, gaps = workflow("sudo apt-get install -y libgl1-mesa-glx", "pytest")
    resolved, more = dynamic._test_context(record, None, PYTEST, None, {}, {})
    assert [step["packages"] for step in resolved["steps"]] == [["libgl1-mesa-glx"]]
    bundle = dynamic.variables_of(record, None, "tests", ".", "pytest", declared_in=PYTEST["declared_in"])
    assert [(s["packages"], s["preselected"], s["chosen"]) for s in bundle["ci_steps"]] == [
        (["libgl1-mesa-glx"], True, True)]
    assert gaps == more == []


@contextlib.contextmanager
def fake_engine():
    """The fake engine of the container's tests (`FakeEngineTest`): no Kiri, no project code."""
    import test_codebase_map_container as kit
    case = kit.FakeEngineTest("test_project_is_never_mounted_or_written_and_outputs_come_back")
    case.setUp()
    try:
        yield kit, case
    finally:
        case.doCleanups()


def test_a_failed_ci_package_does_not_cancel_the_tests(monkeypatch):
    """Fail APT inside the real wrapper. A nonzero exit from the entire preparation is a different failure."""
    from daodan.core import container, preparation
    monkeypatch.setattr(system_packages, "UPDATE", "true")
    monkeypatch.setattr(system_packages, "install", lambda names: "false")
    with fake_engine() as (kit, case):
        patched = kit.FAKE_CLI.replace(
            '    elif command[:1] == ["exit"]:',
            '    elif command[:1] == ["sh"] and any("@@daodan-apt-" in word for word in command):\n'
            '        import subprocess\n'
            '        script = next(word for word in command if "@@daodan-apt-" in word)\n'
            '        sys.exit(subprocess.run(["sh", "-c", script, "sh", "true"], timeout=10).returncode)\n'
            '    elif command[:1] == ["exit"]:')
        if patched == kit.FAKE_CLI:
            pytest.fail("setup: the fake engine's script changed; the APT failure cannot be simulated")
        case.fake.write_text(patched, encoding="utf-8")
        step = {"declared_in": "w.yml#jobs.t.steps.1", "cwd": ".", "packages": ["libgl1-mesa-glx"]}
        with container.beside([], {}, [step]) as said:
            result = case.run_operation(["sleep", "0"], image=preparation.IMAGE, prepare=["exit", "0"])
        created = case.created()
    assert any(call[-2:] == ["sleep", "0"] for call in created), {
        "result": {key: result.get(key) for key in ("state", "exit_code", "cause")}, "ci_steps": said.ci_steps}
    [status] = said.ci_steps
    assert status["exit_code"] == 1 and "libgl1-mesa-glx" in status["cause"]


def test_a_debian_job_does_not_install_on_the_ubuntu_runner():
    doc = {"unit": {"image": "debian:bullseye", "before_script": ["apt-get install -y python3-distutils"],
                    "script": ["pytest"]}}
    facts = renovate._gitlab_steps(GITLAB, doc, [PYTEST], lambda _: None, set())
    plan = dynamic.ci_steps({"ci_steps": facts}, [PYTEST])
    assert not plan["steps"]
    assert "debian:bullseye" in json.dumps(plan["gaps"])


def test_an_inherited_image_keeps_its_private_reference_out_of_the_diagnostic():
    doc = {"default": {"image": {"name": "registry.internal/group/${IMAGE}"}},
           "unit": {"before_script": ["apt install libssl-dev"], "script": ["pytest"]}}
    facts = renovate._gitlab_steps(GITLAB, doc, [PYTEST], lambda _: None, set())
    plan = dynamic.ci_steps({"ci_steps": facts}, [PYTEST])
    assert not plan["steps"] and "libssl-dev" in json.dumps(plan["gaps"])
    assert "registry.internal" not in json.dumps(plan["gaps"])


@pytest.mark.parametrize("release", ["ubuntu-22.04", "ubuntu-20.04"])
def test_apt_reports_a_different_release_instead_of_running_there(release):
    job = {"runs-on": release, "daodanUbuntu": True, "steps": [
        {"daodanUbuntu": True, "run": line} for line in ("apt install libssl-dev", "pytest")]}
    facts, gaps = read(WORKFLOW, {"jobs": {"check": job}}, [PYTEST])
    plan = planned(facts, gaps)
    assert not plan["steps"]
    assert release in json.dumps(plan["gaps"])


def test_a_step_after_repository_setup_is_not_moved_before_it():
    record, gaps = workflow("sudo add-apt-repository ppa:team/packages", "apt install custom-tool", "pytest")
    plan = planned(record, gaps)
    assert not any(s.get("packages") for s in plan["steps"])
    assert any("custom-tool" in s.get("run", "") for s in plan["steps"]) or "custom-tool" in json.dumps(plan["gaps"])


def test_apt_after_a_guard_is_not_moved_before_it():
    for prefix in ("curl -sf example.org | sh", "test -e /flag || exit 0", "prepare && true"):
        script = prefix + "\napt-get install libssl-dev"
        assert system_packages.extract(script) == ([], script)


def test_an_index_refresh_before_an_install_still_moves_with_it():
    record, gaps = workflow("sudo apt-get update", "apt install libssl-dev", "pytest")
    plan = planned(record, gaps)
    assert [s["packages"] for s in plan["steps"] if s.get("packages")] == [["libssl-dev"]]


def test_documents_that_an_install_the_ci_lets_fail_is_a_default_step():
    """A step with `continue-on-error: true` installs `libfoo-dev` before `pytest`: it is a default, non-optional step
    of the suite, and its package a declared one."""
    # Open (C02.3, C02.6): no document decides what a failed CI installation does to the run, nor whether
    # `continue-on-error` or GitLab's `allow_failure` makes a step optional; the report names no decision for it.
    record, _ = workflow({"continue-on-error": True, "run": "sudo apt-get install -y libfoo-dev"}, "pytest")
    [step] = dynamic.ci_steps(record, [PYTEST])["steps"]
    assert step["packages"] == ["libfoo-dev"]
    assert not any(item.get("optional") for item in record["ci_steps"])
    assert [(one["name"], one.get("optional")) for one in record["packages"]] == [("libfoo-dev", None)]
