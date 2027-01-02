"""Which GitHub jobs and steps the workflow evaluator (`mercury/workflow_linux.mjs`) resolves as running on Daodan's
Ubuntu, and what the CI reader keeps of the others. A test marked `xfail` asserts the correct behaviour of a defect
still open (its reason says which); once the defect is fixed it passes, the strict marker fails the run, and the marker
goes. A test whose name says `documents` pins today's behaviour where the correct one waits for an owner's decision,
named beside it.

Node runs the offline evaluator with the same expressions library as Kiri."""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from textwrap import dedent

import pytest

from daodan.core import dynamic
from daodan.core.premap import mercury_ci

WORKFLOW = ".github/workflows/tests.yml"
PYTEST = {"runner": "pytest", "root": ".", "declared_in": "pyproject.toml"}
APT = {"run": "sudo apt-get install -y jq"}
OS_MATRIX = {"strategy": {"matrix": {"os": ["windows-latest", "ubuntu-latest"]}}, "runs-on": "${{ matrix.os }}"}


@pytest.fixture(scope="module")
def evaluate(mercury_package):
    """`evaluate(doc)`: the workflow `doc` as `workflow_linux.mjs` annotates it, `daodanUbuntu` on each job and
    step. `checkout`: the project's copy it runs in, where it finds the composite actions of the project."""
    node = shutil.which("node") or "/usr/local/bin/node"
    if not Path(node).exists():
        pytest.skip("the workflow evaluator needs Node")
    home = mercury_package

    def run(doc: dict, checkout: Path | None = None) -> dict:
        ran = subprocess.run([node, str(home / "workflow_linux.mjs")], input=json.dumps(doc), capture_output=True,
                             text=True, timeout=120, check=False, cwd=checkout)
        if ran.returncode != 0:
            pytest.fail(f"setup: workflow_linux.mjs exited {ran.returncode}: {ran.stderr[-800:]}")
        return json.loads(ran.stdout)
    return run


def marks(evaluate, job: dict) -> tuple:
    """`(the job's daodanUbuntu, [each step's])` as the evaluator writes them, in a workflow on `push` only."""
    annotated = evaluate({"on": "push", "jobs": {"j": job}})["jobs"]["j"]
    return (annotated.get("daodanUbuntu", "missing"),
            [step.get("daodanUbuntu", "missing") for step in annotated["steps"]])


def read(doc: dict, tests=()) -> tuple[dict, list[dict]]:
    return mercury_ci._workflows({"returncode": 0, "stdout": f"{WORKFLOW}\n{json.dumps(doc)}\n", "stderr": ""},
                               lambda _: None, list(tests))


def test_matrix_argument_proof_stays_separate_from_runnable_commands(evaluate):
    matrix = {"os": ["windows-latest", "ubuntu-latest"], "feature": ["--extended", "--skip"],
              "exclude": [{"os": "ubuntu-latest", "feature": "--skip"}],
              "include": [{"os": "ubuntu-latest", "feature": ""}]}
    job = {"runs-on": "${{ matrix.os }}", "strategy": {"matrix": matrix}, "steps": [
        {"run": "cargo test ${{ matrix.feature }}", "working-directory": "lib"},
        {"run": "probe scan ${{ matrix.feature }}", "if": "matrix.feature == ''"}]}
    doc = evaluate({"jobs": {"check": job}})
    facts, _ = read(doc)
    [first, second] = facts["ci_jobs"][0]["alternatives"]
    assert first["computed"] and first["cwd"] == "lib"
    assert first["matrix"] == {"axis": "feature", "rows": [2, 3], "empty": [3]}
    assert second["matrix"] == {"axis": "feature", "rows": [3], "empty": [3]}
    assert "--extended" not in json.dumps(facts["ci_jobs"])
    assert not facts.get("tests") and not facts.get("ci_steps")


def test_matrix_evidence_requires_a_simple_literal_argument_in_a_proven_shell(evaluate):
    token = "${{ matrix.mode }}"
    step = {"run": "tool scan " + token}
    steps = [step, {**step, "if": "github.ref == 'refs/heads/main'"}, {**step, "shell": "pwsh"},
             {**step, "working-directory": "${{ matrix.folder }}"}, {"run": "tool scan prefix" + token},
             {"run": "tool scan $(echo " + token + ")"}, {"run": "tool scan " + token + " --tail"},
             {"run": "tool $MODE " + token}, {"run": "tool scan ${{ matrix.unknown }}"}]
    job = {"runs-on": "ubuntu-latest", "steps": steps, "strategy": {"matrix": {
        "mode": ["plain", "$(echo hidden)", "two words", "${{ secrets.KEY }}", "*", "x;run"]}}}
    facts, _ = read(evaluate({"jobs": {"check": job}}))
    sites = facts["ci_jobs"][0]["alternatives"]
    assert [s["matrix"] for s in sites if "matrix" in s] == [{"axis": "mode", "rows": [0], "empty": []}]
    assert "hidden" not in json.dumps(facts["ci_jobs"])


def test_matrix_support_respects_defaults_and_overwrites_yaml_annotations(evaluate):
    step = {"run": "tool scan ${{ matrix.flag }}", "daodanRows": [9]}
    job = {"runs-on": "ubuntu-latest", "daodanMatrix": {"9": {"flag": "fake"}},
           "strategy": {"matrix": {"include": [{"flag": "real"}]}}, "steps": [step, {**step, "shell": "sh"}]}
    doc = evaluate({"defaults": {"run": {"shell": "pwsh"}}, "jobs": {"check": job}})
    first, second = read(doc)[0]["ci_jobs"][0]["alternatives"]
    assert "matrix" not in first
    assert second["matrix"] == {"axis": "flag", "rows": [0], "empty": []}


def test_pinned_matrix_labels_retain_the_previous_ci_declarations(evaluate, monkeypatch):
    directory = Path(__file__).resolve().parents[1] / "benchmarks" / "minimum-product"
    monkeypatch.syspath_prepend(str(directory))
    from ci_matrix import cases, matches

    def records(name):
        return [json.loads(line) for line in (directory / "results" / name).read_bytes().splitlines()]

    labels = {(case, sha): commands for case, sha, commands in cases()}
    samples = records("ci-matrix.jsonl")
    assert len(samples) == 19 and len({s["case"] for s in samples}) == 14
    found = {(s["case"], " ".join(labels[s["case"], s["commit"]][index]["argv"])) for s in samples
             for index in matches(s, labels[s["case"], s["commit"]], evaluate, mercury_ci)}
    # The recorded results name a command by its position on the day of the run. A review of a reference moves it.
    recorded = {
        ("dokploy", "pnpm test"): 0,
        ("dokploy", "pnpm test:real"): 1,
        ("dokploy", "pnpm build"): 4,
        ("indicatif", "cargo test --all-features"): 0,
        ("indicatif", "cargo test"): 1,
        ("indicatif", "cargo test --no-default-features"): 2,
        ("mitmproxy", "tox -e test-offline"): 3,
        ("mitmproxy", "tox -e old-dependencies"): 4,
        ("mitmproxy", "tox -e individual_coverage"): 5,
        ("mitmproxy", "tox -e filename_matching"): 6,
        ("python-semver", "uv python install 3.10"): 0,
        ("ratatui-lib", "cargo xtask test-backend crossterm"): 2,
        ("ratatui-lib", "cargo xtask test-backend termion"): 3,
        ("ratatui-lib", "cargo xtask test-backend termina"): 4,
        ("ratatui-lib", "cargo xtask test-backend termwiz"): 5,
    }
    assert found == set(recorded)
    conditional = {(case, index) for (case, _), index in recorded.items()}
    in_scope = {case for case, _ in labels}
    before_rows, after_rows = records("ci-before.jsonl"), records("ci-after.jsonl")
    assert all(r["case"] in in_scope for r in before_rows + after_rows + samples)
    old = {(r["case"], i) for r in before_rows for i in r.get("matched", [])}
    strict = {(r["case"], i) for r in after_rows for i in r.get("matched", []) + r.get("sites", [])}
    assert len(old) == 197 and len(strict) == 1299
    assert old - strict == {("indicatif", 1)}
    combined = strict | conditional
    assert old <= combined and len(combined) == 1313


# ------------------------------------------------------------------------------------------------ runners

UNRESOLVED = "github.ref == 'refs/heads/main'"
ROWS = "${{ fromJSON(inputs.rows) }}"  # a matrix that only the run knows
GUARDS = [None, False, UNRESOLVED, "runner.os == 'Windows'", "runner.os == 'Linux'"]


@pytest.mark.parametrize("job, mark, steps, elsewhere", [
    ({"runs-on": "windows-latest"}, False, [False] * 5, [0, 2, 3]),
    ({"runs-on": "macos-15"}, False, [False] * 5, [0, 2]),
    ({"runs-on": "windows-latest", "if": False}, False, [False] * 5, []),
    ({"runs-on": "windows-latest", "if": UNRESOLVED}, None, [None, False, None, None, False], [0, 2, 3]),
    ({"runs-on": "ubuntu-latest"}, True, [True, False, None, False, True], []),
    ({"runs-on": "ubuntu-latest", "if": False}, False, [False] * 5, []),
    ({"runs-on": "ubuntu-latest", "if": UNRESOLVED}, None, [None, False, None, False, None], []),
    (OS_MATRIX, True, [True, False, None, False, True], [3]),
    ({**OS_MATRIX, "if": UNRESOLVED}, None, [None, False, None, None, None], [3]),
    ({"runs-on": "self-hosted"}, None, [None, False, None, None, None], []),
    ({"runs-on": "${{ matrix.os }}", "strategy": {"matrix": ROWS}}, None, [None, False, None, None, None], []),
    ({"runs-on": "ubuntu-latest", "strategy": {"matrix": ROWS}}, None, [None, False, None, None, None], []),
    ({"runs-on": "windows-latest", "strategy": {"matrix": ROWS}}, False, [False] * 5, [0, 2, 3]),
], ids=["windows", "macos", "windows off", "windows unresolved", "ubuntu", "ubuntu off", "ubuntu unresolved", "both systems",
        "both systems unresolved", "own runner", "computed rows", "ubuntu with computed rows", "windows with computed rows"])
def test_a_step_that_only_another_system_runs_is_told_from_one_that_nothing_runs(evaluate, job, mark, steps, elsewhere):
    """`daodanElsewhere` is on a step that only Windows or macOS runs, or may run: a condition that is not resolved is not a
    false one. On a step whose condition is false on every runner of the job it is not, whatever the system, and the
    verdict of that step is false. Where the system is not known, the mark is not there."""
    given = {**job, "steps": [{**APT, **({} if guard is None else {"if": guard})} for guard in GUARDS]}
    assert marks(evaluate, given) == (mark, steps)
    annotated = evaluate({"on": "push", "jobs": {"j": given}})["jobs"]["j"]["steps"]
    assert [index for index, step in enumerate(annotated) if step.get("daodanElsewhere")] == elsewhere


def test_the_evaluator_resolves_the_runner_and_condition_forms_it_knows(evaluate):
    """An `ubuntu-latest` or `windows-latest` label, a matrix keyed `os`, and conditions on `runner.os` and on that
    matrix: each job and step is true or false."""
    assert marks(evaluate, {"runs-on": "ubuntu-latest", "steps": [APT]}) == (True, [True])
    assert marks(evaluate, {"runs-on": "windows-latest", "steps": [APT]}) == (False, [False])
    assert marks(evaluate, {**OS_MATRIX, "steps": [APT, {**APT, "if": "runner.os == 'Windows'"}]}) == (True, [True, False])
    assert marks(evaluate, {"runs-on": "ubuntu-latest", "steps": [{**APT, "if": "runner.os == 'Linux'"}]}) == (True, [True])
    assert marks(evaluate, {**OS_MATRIX, "steps": [{**APT, "if": "matrix.os == 'ubuntu-latest'"}]}) == (True, [True])


@pytest.mark.parametrize("job", [
    {"runs-on": "${{ matrix.platform }}", "strategy": {"matrix": {"platform": ["windows-latest", "ubuntu-latest"]}}},
    {"runs-on": "${{ matrix.os }}", "strategy": {"matrix": {"os": ["ubuntu-latest"],
                                                           "include": [{"os": "ubuntu-latest", "python": "3.12"}]}}},
    {"runs-on": "${{ matrix.os }}", "strategy": {"matrix": {"include": [{"os": "ubuntu-latest"}]}}},
    {"runs-on": ["ubuntu-latest"]},
], ids=["matrix-platform", "matrix-os-with-include", "matrix-include-only", "runs-on-list-ubuntu"])
def test_a_job_whose_matrix_or_runner_list_names_ubuntu_latest_is_resolved(evaluate, job):
    """Each job runs on ubuntu-latest in at least one of its forms (as the `os` matrix of the control does).
    Correct: the job and its unconditional step are true."""
    assert marks(evaluate, {**job, "steps": [APT]}) == (True, [True])


def test_a_matrix_of_objects_is_read_by_their_fields(evaluate):
    """`matrix.target.os`, the form of `examples/halloy`. A field no object has stays unresolved, and `exclude` compares
    whole objects."""
    linux, windows = ({"target": "linux", "os": "ubuntu-latest"}, {"target": "windows", "os": "windows-latest"})
    job = {"runs-on": "${{ matrix.target.os }}", "strategy": {"matrix": {"target": [windows, linux]}}, "steps": [
        {**APT, "if": "matrix.target.target == 'linux'"}, {**APT, "if": "matrix.target.target == 'windows'"},
        {**APT, "if": "matrix.target.arch == 'arm64'"}]}
    assert marks(evaluate, job) == (True, [True, False, None])
    assert marks(evaluate, {**job, "runs-on": "${{ matrix.target.runner }}"})[0] is None
    matrix = {"target": [windows, linux], "exclude": [{"target": {"os": "ubuntu-latest", "target": "linux"}}]}
    assert marks(evaluate, {**job, "strategy": {"matrix": matrix}})[0] is False


def test_excluded_rows_and_unknown_events_do_not_authorize_replay(evaluate):
    matrix = {"platform": ["ubuntu-latest", "windows-latest"], "exclude": [{"platform": "ubuntu-latest"}]}
    job = {"runs-on": "${{ matrix.platform }}", "strategy": {"matrix": matrix}, "steps": [APT]}
    assert marks(evaluate, job)[0] is not True
    guarded = {"runs-on": "ubuntu-latest", "if": "github.event_name != 'push'", "steps": [APT]}
    result = evaluate({"on": ["push", "pull_request"], "jobs": {"check": guarded}})
    assert result["jobs"]["check"]["daodanUbuntu"] is None


@pytest.mark.parametrize("on, event, ubuntu, versions", [
    ("workflow_call", "push", None, ["20"]),
    ({"workflow_call": {"inputs": {"release": {"type": "boolean"}}}}, "push", None, ["20"]),
    (["push", "workflow_call"], "push", None, ["20"]),
    (["push"], "push", True, ["20"]),
    (["push"], "pull_request", False, []),
], ids=["reusable", "reusable with inputs", "push or reusable", "push", "never on push"])
def test_a_reusable_workflow_has_the_event_of_its_caller(evaluate, on, event, ubuntu, versions):
    """A job that runs on one event alone sets Node up. Where another workflow can call this one, the event is the
    caller's and Daodan does not know it: the job may run, and its version counts."""
    job = {"runs-on": "ubuntu-latest", "if": f"github.event_name == '{event}'",
           "steps": [{"uses": "actions/setup-node@v4", "with": {"node-version": "20"}}]}
    annotated = evaluate({"on": on, "jobs": {"check": job}})
    assert annotated["jobs"]["check"]["daodanUbuntu"] is ubuntu
    facts, _ = read(annotated)
    assert [item["version"] for item in facts.get("toolchains", ())] == versions


@pytest.mark.parametrize("job", [
    {"runs-on": ["self-hosted", "linux"]},
    {"runs-on": "ubuntu-latest", "container": "node:22"},
], ids=["runs-on-self-hosted-linux", "container"])
def test_a_self_hosted_runner_and_a_container_job_are_not_taken_for_the_image(evaluate, job):
    """A self-hosted Linux runner (any distribution) and a job in `container: node:22` (Debian) do not run on the
    Ubuntu of Daodan's image: neither is true. What the reader keeps of them is
    `test_a_container_job_annotated_by_the_evaluator_keeps_its_services_and_tests_or_is_told`."""
    job_mark, step_marks = marks(evaluate, {**job, "steps": [APT]})
    assert job_mark is not True and True not in step_marks, (job_mark, step_marks)


# --------------------------------------------------------------------------------------------- conditions

@pytest.mark.parametrize("condition,on_job", [
    ("always()", True),
    ("github.event_name == 'push'", True),
    ("always()", False),
    ("success()", False),
    ("${{ !cancelled() }}", False),
], ids=["job-always", "job-github-event-on-push", "step-always", "step-success", "step-not-cancelled"])
def test_a_condition_true_in_every_replayed_run_resolves_like_no_condition(evaluate, condition, on_job):
    """The workflow runs only `on: push`, and a replay runs its steps as a run where the earlier ones succeeded:
    `success()` is GitHub's default condition, `always()` and `!cancelled()` hold too. Correct: the job and step
    resolve as they do without the `if`."""
    step = APT if on_job else {**APT, "if": condition}
    given = {"runs-on": "ubuntu-latest", **({"if": condition} if on_job else {}), "steps": [step]}
    assert marks(evaluate, given) == marks(evaluate, {"runs-on": "ubuntu-latest", "steps": [APT]})


def test_a_step_guarded_on_a_matrix_the_job_does_not_have_is_false(evaluate):
    """`if: matrix.os == 'ubuntu-latest'` in a job that has no `strategy.matrix`. Correct: the step is false."""
    assert marks(evaluate, {"runs-on": "ubuntu-latest",
                            "steps": [{**APT, "if": "matrix.os == 'ubuntu-latest'"}]}) == (True, [False])


@pytest.mark.parametrize("condition", ["github.ref == 'refs/heads/main'", "steps.cache.outputs.cache-hit != 'true'"],
                         ids=["step-github-ref", "step-steps-output"])
def test_a_step_under_a_condition_the_evaluator_cannot_decide_is_told(evaluate, condition):
    """An APT step before `pytest` under a condition on the branch or on an earlier step's output. Unresolved, it is
    told (ADR 2026-12-12, «Unresolved conditions stay visible»): a gap of the plan names the step."""
    job = {"runs-on": "ubuntu-latest", "steps": [{**APT, "if": condition}, {"run": "pytest"}]}
    annotated = evaluate({"on": "push", "jobs": {"check": job}})
    facts, gaps = read(annotated, [PYTEST])
    if annotated["jobs"]["check"]["steps"][0].get("daodanUbuntu") is None:
        place = WORKFLOW + "#jobs.check.steps.0"
        planned = dynamic.ci_steps({"tests": [PYTEST], **facts}, [PYTEST])
        assert [g for g in gaps + planned["gaps"] if g.get("path") == place], {"gaps": gaps, "plan": planned}


def test_another_ubuntu_release_is_linux_and_its_packages_are_checked_on_noble(evaluate):
    """Keep the evaluator's Linux result distinct from APT compatibility with Noble: the names install on Noble, where
    dpkg checks them, and the step's name says the job's release."""
    assert marks(evaluate, {"runs-on": "ubuntu-20.04", "steps": [APT]}) == (True, [True])
    facts, _ = read(evaluate({"jobs": {"j": {"runs-on": "ubuntu-20.04", "steps": [
        {"run": "sudo apt-get install -y libasound2"}, {"run": "pytest"}]}}}), [PYTEST])
    plan = dynamic.ci_steps({"tests": [PYTEST], **facts}, [PYTEST])
    [step] = plan["steps"]
    assert step["packages"] == ["libasound2"] and "ubuntu-20.04" in step["name"] and not plan["gaps"]


# -------------------------------------------------------------------------------- what the reader keeps

@pytest.mark.parametrize("runner", ["windows-latest", "ubuntu-latest"])
@pytest.mark.parametrize("guarded", ["job", "step"])
@pytest.mark.parametrize("condition, versions", [(False, []), (UNRESOLVED, ["16"])], ids=["off", "unresolved"])
def test_a_version_of_a_job_or_step_that_github_never_runs_is_not_the_projects(evaluate, runner, guarded, condition, versions):
    """A job or step that `if: false` keeps in the file names an old version. A condition Daodan does not resolve can be
    true: that version counts."""
    step = {"uses": "actions/setup-node@v4", "with": {"node-version": "16"}}
    job = {"runs-on": runner, "steps": [step]}
    (job if guarded == "job" else step)["if"] = condition
    facts, _ = read(evaluate({"on": "push", "jobs": {"legacy": job}}))
    assert [item["version"] for item in facts.get("toolchains", ())] == versions


def test_the_ubuntu_rows_of_a_matrix_name_the_version_before_its_windows_rows(evaluate):
    """One job for both systems sets a version up for each. Where only the Windows rows set one up, it is the one there is."""
    windows, ubuntu = ({"if": f"runner.os {test} 'Windows'", "uses": "actions/setup-python@v5",
                        "with": {"python-version": version}} for version, test in (("3.11", "=="), ("3.12", "!=")))
    for steps, version in (([windows, ubuntu], "3.12"), ([windows], "3.11")):
        facts, _ = read(evaluate({"on": "push", "jobs": {"check": {**OS_MATRIX, "steps": steps}}}))
        assert [item["version"] for item in facts["toolchains"]] == [version]


CONTAINER_JOB = {"runs-on": "ubuntu-latest", "container": "node:22", "services": {"db": {"image": "postgres:16"}},
                 "steps": [{"run": "go test ./..."}]}


def container_job(evaluate) -> tuple[dict, list[dict]]:
    """`unit` runs `go test ./...` in `container: node:22` beside a postgres service, as the evaluator annotates it;
    the same job without `container:` declares both (the setup)."""
    plain, _ = read(evaluate({"on": "push", "jobs": {"unit": {k: v for k, v in CONTAINER_JOB.items()
                                                               if k != "container"}}}))
    if not {"services", "tests"} <= set(plain):
        pytest.fail(f"setup: the job without `container:` does not declare its service and tests: {sorted(plain)}")
    return read(evaluate({"on": "push", "jobs": {"unit": CONTAINER_JOB}}))


def test_a_container_job_annotated_by_the_evaluator_keeps_its_services_or_is_told(evaluate):
    """Correct: the service is kept, or a gap names it (F3, C01.1, R1-A.1)."""
    facts, gaps = container_job(evaluate)
    told = [g for g in gaps if g.get("path", "").endswith("#jobs.unit.services.db")]
    assert "services" in facts or told, {"facts": sorted(facts), "gaps": gaps}


def test_a_container_job_annotated_by_the_evaluator_keeps_its_tests_or_is_told(evaluate):
    """Correct: the test command is kept, or a gap other than the one of its service names the job."""
    facts, gaps = container_job(evaluate)
    told = [g for g in gaps if "jobs.unit" in json.dumps(g) and ".services." not in g.get("path", "")]
    assert "tests" in facts or told, {"facts": sorted(facts), "gaps": gaps}


def test_a_test_step_under_always_keeps_the_setup_of_its_job(evaluate):
    """`sudo apt-get install -y libpq-dev`, then `pytest` under `if: always()`. Correct: `libpq-dev` is in the suite's
    default steps."""
    job = {"runs-on": "ubuntu-latest", "steps": [{"run": "sudo apt-get install -y libpq-dev"},
                                                 {"if": "always()", "run": "pytest"}]}
    facts, gaps = read(evaluate({"jobs": {"check": job}}), [PYTEST])
    planned = dynamic.ci_steps({"tests": [PYTEST], **facts}, [PYTEST])
    assert any(step.get("packages") == ["libpq-dev"] for step in planned["steps"]), {"plan": planned, "gaps": gaps}


def test_mixed_runner_interpolation_and_windows_only_matrix(evaluate):
    """Unevaluated `ubuntu-${{ ... }}` is never marked Ubuntu, resolvable interpolation works, and a foreign-only
    matrix resolves to `False`."""
    unresolved = evaluate({"on": "push", "jobs": {"j": {"runs-on": "ubuntu-${{ matrix.ver }}", "steps": [APT]}}})
    assert unresolved["jobs"]["j"]["daodanUbuntu"] is None

    resolved = evaluate({"on": "push", "jobs": {"j": {
        "runs-on": "ubuntu-${{ matrix.ver }}",
        "strategy": {"matrix": {"ver": ["22.04", "24.04"]}},
        "steps": [APT],
    }}})
    assert resolved["jobs"]["j"]["daodanUbuntu"] is True
    assert resolved["jobs"]["j"]["daodanRunner"] == "ubuntu-24.04"

    foreign_only = {"runs-on": "${{ matrix.os }}",
                    "strategy": {"matrix": {"os": ["windows-latest", "macos-latest"]}},
                    "steps": [APT]}
    assert marks(evaluate, foreign_only) == (False, [False])

    mixed_unknown = {"runs-on": "${{ matrix.os }}",
                     "strategy": {"matrix": {"os": ["windows-latest", "self-hosted"]}},
                     "steps": [APT]}
    assert marks(evaluate, mixed_unknown)[0] is None


def test_multi_row_ubuntu_matrix_evaluates_step_guards_across_all_ubuntu_rows(evaluate):
    """A step whose `if` matches another Ubuntu matrix row is not dropped as foreign."""
    job = {
        "runs-on": "ubuntu-latest",
        "strategy": {"matrix": {"task": ["lint", "test"]}},
        "steps": [
            {"if": "matrix.task == 'lint'", "run": "ruff check ."},
            {"if": "matrix.task == 'test'", "run": "pytest"},
            {"if": "matrix.task == 'never'", "run": "echo skip"},
            {"if": "matrix.task == 'test' && github.ref == 'refs/heads/main'", "run": "echo maybe"},
        ],
    }
    assert marks(evaluate, job) == (True, [True, True, False, None])
    facts, _ = read(evaluate({"on": "push", "jobs": {"check": job}}), [PYTEST])
    assert any(step.get("test") and step.get("tests") == PYTEST["declared_in"]
               for step in facts.get("ci_steps", ())), facts


PREPARE = ".github/actions/prepare/action.yaml"
UBUNTU = {"runs-on": "ubuntu-latest"}


@pytest.fixture
def composite(evaluate, tmp_path):
    """`composite(actions, jobs)`: the tools and the gaps of a workflow of a project that holds `actions` (path: text)."""
    def run(actions: dict[str, str], jobs: dict) -> tuple[list[tuple], list[str]]:
        for path, text in actions.items():
            (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
            (tmp_path / path).write_text(text, encoding="utf-8")
        facts, gaps = read(evaluate({"on": "push", "jobs": jobs}, tmp_path))
        return ([(t["tool"], t["version"], t["declared_in"], t["root"]) for t in facts.get("toolchains", ())],
                [gap["path"] for gap in gaps])
    return run


@pytest.mark.parametrize("uses", ["./.github/actions/prepare", "$/.github/actions/prepare", "./.github/actions/prepare/"])
def test_a_composite_action_sets_its_tools_up_in_the_jobs_that_call_it(composite, uses):
    """GitHub runs the steps of a composite action in the job that calls it. Two jobs are one statement: the step that
    writes the version."""
    action = """
        runs:
          using: composite
          steps:
            - run: echo ready
              shell: bash
            - uses: actions/setup-python@v6
              with: {python-version: "3.13"}
        """
    job = {**UBUNTU, "steps": [{"uses": "actions/checkout@v5"}, {"uses": uses}]}
    assert composite({PREPARE: dedent(action)}, {"lint": job, "test": job}) == (
        [("python", "3.13", f"{PREPARE}#runs.steps.1", ".")], [])


def test_an_input_of_a_composite_action_is_what_the_caller_writes_or_its_default(composite):
    """The runner takes the default only of an input the caller does not name, whatever the case of its letters."""
    action = dedent("""
        inputs:
          node-version: {default: "22"}
          java-version: {required: false}
        runs:
          using: composite
          steps:
            - uses: actions/setup-node@v6
              with: {node-version: "${{ inputs.node-version }}"}
            - uses: actions/setup-java@v5
              with: {java-version: "${{ inputs.java-version }}"}
        """)
    call = {"uses": "./.github/actions/prepare"}
    site = f"{WORKFLOW}#jobs.%s.steps.0"
    tools, gaps = composite({PREPARE: action}, {
        "default": {**UBUNTU, "steps": [call]},
        "named": {**UBUNTU, "steps": [{**call, "with": {"Node-Version": 24, "java-version": "21"}}]},
        "computed": {**UBUNTU, "strategy": {"matrix": {"node": [20, 24]}},
                     "steps": [{**call, "with": {"node-version": "${{ matrix.node }}"}}]}})
    assert tools == [("node", "22", f"{PREPARE}#runs.steps.0", "."),
                     ("node", "24", site % "named", "."), ("java", "21", site % "named", ".")]
    assert gaps == [site % "computed"]


def test_a_composite_action_says_nothing_of_the_steps_its_inputs_switch_off(composite):
    """An input is a text, and GitHub takes the empty one for false, any other for true."""
    action = dedent("""
        inputs:
          java: {default: "false"}
          legacy: {required: false}
        runs:
          using: composite
          steps:
            - uses: actions/setup-java@v5
              if: inputs.java == 'true'
              with: {java-version: "21"}
            - uses: actions/setup-go@v6
              if: runner.os == 'Linux' && inputs.java != 'true'
              with: {go-version: "1.26"}
            - uses: actions/setup-node@v6
              if: inputs.legacy
              with: {node-version: "18"}
        """)
    call = {"uses": "./.github/actions/prepare"}
    assert composite({PREPARE: action}, {"lint": {**UBUNTU, "steps": [call]}})[0] == [
        ("go", "1.26", f"{PREPARE}#runs.steps.1", ".")]
    assert composite({}, {"build": {**UBUNTU, "steps": [{**call, "with": {"java": True, "legacy": "no"}}]}})[0] == [
        ("java", "21", f"{PREPARE}#runs.steps.0", "."), ("node", "18", f"{PREPARE}#runs.steps.2", ".")]


def test_a_gap_on_a_step_of_a_composite_action_is_the_workflows(composite):
    """The dependency check takes a gap on a file that is no pipeline for dependencies that nobody read."""
    action = dedent("""
        runs:
          using: composite
          steps:
            - uses: actions/setup-node@v6
              with: {node-version: "20"}
        """)
    job = {**UBUNTU, "strategy": {"matrix": {"dir": ["api", "web"]}}, "defaults": {"run": {"working-directory": "${{ matrix.dir }}"}},
           "steps": [{"uses": "./.github/actions/prepare"}]}
    assert composite({PREPARE: action}, {"test": job})[1] == [f"{WORKFLOW}#jobs.test.steps.0"]


def test_a_composite_action_can_call_another_of_the_project(composite):
    inner = ".github/actions/node/action.yml"
    outer = dedent("""
        inputs: {release: {default: "24"}}
        runs:
          using: composite
          steps:
            - uses: ./.github/actions/node
              with: {version: "${{ inputs.release }}"}
        """)
    called = dedent("""
        inputs: {version: {default: "18"}}
        runs:
          using: composite
          steps:
            - uses: actions/setup-node@v6
              with: {node-version: "${{ inputs.version }}"}
            - uses: ./.github/actions/prepare
        """)  # GitHub stops at the tenth action one inside the other, and so does the reading
    tools, _ = composite({PREPARE: outer, inner: called},
                         {"lint": {**UBUNTU, "steps": [{"uses": "$/.github/actions/prepare"}]}})
    assert tools == [("node", "24", f"{WORKFLOW}#jobs.lint.steps.0", ".")]


def test_a_composite_action_follows_the_rules_of_the_job_that_calls_it(composite):
    """Only a Windows job calls it: its version is the project's where no job of Daodan's system sets the tool up. The
    folder is the job's."""
    action = dedent("""
        runs:
          using: composite
          steps:
            - uses: actions/setup-dotnet@v5
              with: {dotnet-version: 10.0.x}
        """)
    windows = {"runs-on": "windows-latest", "defaults": {"run": {"working-directory": "app"}},
               "steps": [{"uses": "./.github/actions/prepare"}]}
    linux = {**UBUNTU, "steps": [{"uses": "actions/setup-dotnet@v5", "with": {"dotnet-version": "9.0.x"}}]}
    assert composite({PREPARE: action}, {"win": windows})[0] == [("dotnet", "10.0.x", f"{PREPARE}#runs.steps.0", "app")]
    assert composite({}, {"win": windows, "test": linux})[0] == [
        ("dotnet", "9.0.x", f"{WORKFLOW}#jobs.test.steps.0", ".")]


def test_only_a_composite_action_of_the_checkout_that_a_job_calls_is_read(composite, tmp_path):
    step = "steps: [{uses: actions/setup-node@v6, with: {node-version: 24}}]"
    outside = tmp_path.parent / f"{tmp_path.name}-outside"
    outside.mkdir()
    (outside / "action.yml").write_text(f"runs: {{using: composite, {step}}}", encoding="utf-8")
    (tmp_path / "linked").symlink_to(outside, target_is_directory=True)
    actions = {".github/actions/uncalled/action.yml": f"runs: {{using: composite, {step}}}",
               ".github/actions/script/action.yml": f"runs: {{using: node24, main: index.js, {step}}}",
               ".github/actions/broken/action.yml": f"runs: {{using: composite, {step}",
               ".github/actions/pinned@v1/action.yml": f"runs: {{using: composite, {step}}}"}
    calls = ["./.github/actions/script", "./.github/actions/broken", "./.github/actions/missing", "./linked",
             f"./../{outside.name}", "$/.github/actions/pinned@v1", "acme/shop/.github/actions/uncalled@main"]
    assert composite(actions, {"lint": {**UBUNTU, "steps": [{"uses": uses} for uses in calls]}})[0] == []
