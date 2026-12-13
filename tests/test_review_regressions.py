"""The reproductions of the independent review of 13 December 2026 whose findings F0 corrects, inverted: each test
fails if its defect comes back. The ids (C02.1, C01.1…) are the review's; the original reproductions, which passed
while the defect was there, are in the Daodan project's files (`daodan-review/test_review_repro_r*.py`). No project
code runs here: the container is the fake engine of `test_codebase_map_container.py` or a played run."""
from __future__ import annotations

import json

from daodan.core import container, dynamic, preparation
from daodan.core.dynamic import module_runtime, python
from daodan.core.premap import renovate
from daodan.core.preparation import system_packages

WORKFLOW = ".github/workflows/tests.yml"
GITLAB = ".gitlab-ci.yml"
TEST = {"runner": "pytest", "root": ".", "declared_in": "pyproject.toml"}


def _read(doc: dict, tests=(), rel: str = WORKFLOW) -> tuple[dict, list[dict]]:
    """What the CI reader keeps of `doc`, as the workflow command answers it (`renovate.EACH`)."""
    return renovate._workflows({"returncode": 0, "stdout": f"{rel}\n{json.dumps(doc)}\n", "stderr": ""},
                               lambda _: None, list(tests))


# C02.1: a name APT refuses fails its own steps, not the preparation of every chosen step.

def test_c02_1_a_refused_apt_name_fails_its_step_and_the_run_goes_on():
    import test_codebase_map_container as kit
    case = kit.FakeEngineTest("test_project_is_never_mounted_or_written_and_outputs_come_back")
    case.setUp()
    try:
        # The fake engine runs no sh: the phase holding the install prints what the wrapper prints when apt-get
        # refuses a name (its code, 100), and the preparation goes on, as the wrapper's `exec "$@"` does.
        patched = kit.FAKE_CLI.replace(
            '    elif command[:1] == ["exit"]:',
            '    elif command[:1] == ["sh"] and any("@@daodan-apt-" in word for word in command):\n'
            '        import re\n'
            '        print(re.search("@@daodan-apt-[0-9a-f]+ failed", " ".join(command)).group(0) + " 100")\n'
            '    elif command[:1] == ["exit"]:')
        assert patched != kit.FAKE_CLI
        case.fake.write_text(patched, encoding="utf-8")
        step = {"declared_in": "w.yml#jobs.t.steps.1", "cwd": ".", "packages": ["libgl1-mesa-glx"]}
        with container.beside([], {}, [step]) as said:
            result = case.run_operation(["sleep", "0"], image=preparation.IMAGE, prepare=["exit", "0"])
        created = case.created()
    finally:
        case.doCleanups()
    assert not any("exit 71" in word for call in created for word in call)
    assert result["state"] == "done" and "APT" not in (result.get("cause") or "")
    assert any(call[-2:] == ["sleep", "0"] for call in created)  # the execution ran
    [row] = said.ci_steps
    assert row["exit_code"] == 100 and "libgl1-mesa-glx" in row["cause"]
    [gap] = dynamic._step_gaps(said.ci_steps)
    assert gap["kind"] == "ci_step_failed" and gap["path"] == step["declared_in"]


# C01.1: only a job the evaluator proves foreign is left out; an unresolved one keeps its facts.

def test_c01_1_an_unresolved_github_job_keeps_its_services_tests_and_builds():
    job = {"runs-on": "ubuntu-latest", "container": "node:22", "daodanUbuntu": None,
           "services": {"db": {"image": "postgres:16"}},
           "steps": [{"daodanUbuntu": None, "run": "go test ./..."},
                     {"daodanUbuntu": None, "uses": "docker/build-push-action@v6",
                      "with": {"file": "Dockerfile", "target": "prod"}}]}
    facts, _ = _read({"on": "push", "jobs": {"unit": job}})
    [service] = facts["services"]
    assert service["name"] == "db" and service["host"] == "db"  # a job in a container reaches it by its name
    assert [test["argv"] for test in facts["tests"]] == [["go", "test", "./..."]]
    assert facts["tests"][0]["source"] == "ci"
    assert [build["argv"] for build in facts["ci_builds"]] == [
        ["docker", "buildx", "build", "--file", "Dockerfile", "--target", "prod", "."]]
    foreign = {**job, "daodanUbuntu": False, "steps": [{**step, "daodanUbuntu": False} for step in job["steps"]]}
    kept, _ = _read({"on": "push", "jobs": {"unit": foreign}})
    assert not {"services", "tests", "ci_builds"} & set(kept)  # a Windows or macOS job stays out


def test_c01_1_a_gitlab_job_with_rules_keeps_its_services_and_tests():
    doc = {"test": {"rules": [{"if": "$CI_PIPELINE_SOURCE == 'merge_request_event'"}],
                    "services": ["postgres:16"], "variables": {"DATABASE_URL": "postgres://u@postgres/app"},
                    "script": ["cargo test --workspace"]}}
    services, _ = renovate._gitlab(GITLAB, doc)
    assert [service["image"] for service in services] == ["postgres:16"]
    [declared] = renovate._gitlab_tests(GITLAB, doc, [], lambda _: None, renovate._runners())
    assert declared["argv"] == ["cargo", "test", "--workspace"] and declared["source"] == "ci"


# C01.3: an installation under an unresolved condition is offered, never selected, and the gap says where.

def test_c01_3_an_unresolved_job_offers_its_packages_and_names_its_first_step():
    doc = {"jobs": {"check": {"runs-on": "ubuntu-latest", "container": "python:3.12", "daodanUbuntu": None, "steps": [
        {"daodanUbuntu": None, "run": "apt-get update && apt-get install -y libpq-dev"},
        {"daodanUbuntu": None, "run": "pytest"}]}}}
    facts, _ = _read(doc, [TEST])
    assert [(one["name"], one.get("optional")) for one in facts["packages"]] == [("libpq-dev", True)]
    cfg = dynamic.ci_steps({"tests": [TEST], **facts}, [TEST])
    assert cfg["steps"] == []  # offered, not run by default
    [gap] = cfg["gaps"]
    assert gap["kind"] == "ci_step_not_run" and gap["path"] == f"{WORKFLOW}#jobs.check.steps.0"


def test_c01_3_a_test_step_under_an_unresolved_condition_keeps_the_setup_of_its_job_offered():
    doc = {"jobs": {"check": {"runs-on": "ubuntu-latest", "daodanUbuntu": True, "steps": [
        {"daodanUbuntu": True, "run": "sudo apt-get install -y libpq-dev"},
        {"daodanUbuntu": None, "if": "always()", "run": "pytest"}]}}}
    facts, _ = _read(doc, [TEST])
    assert [(one["name"], one.get("optional")) for one in facts["packages"]] == [("libpq-dev", True)]
    cfg = dynamic.ci_steps({"tests": [TEST], **facts}, [TEST])
    assert cfg["steps"] == [] and [gap["kind"] for gap in cfg["gaps"]] == ["ci_step_not_run"]
    assert cfg["gaps"][0]["path"] == f"{WORKFLOW}#jobs.check.steps.1"  # the test step's own condition


# C10.2: code 0 with no test run is not a pass, and pytest's 5 does not block the start.

def test_c10_2_a_suite_that_runs_no_test_is_no_tests_in_the_observer_and_in_the_gate():
    run = {"root": ".", "runner": "pytest", "declared_in": "pyproject.toml", "argv": ["-m", "pytest"]}
    log = "collected 12 items\n\ntests/test_api.py ssssssssssss\n\n============ 12 skipped in 0.31s ============\n"
    entry, gaps = python._outcome(run, {"python": "3.12.3 1", "exit": "0 1"}, log, 1, "exited")
    assert entry["state"] == "no_tests" and [gap["kind"] for gap in gaps] == ["no_tests"]
    verified = [{"path": "package.json#scripts.test"}, {"path": "pyproject.toml", "runner": "pytest"},
                {"path": "tests", "runner": "pytest"}]
    execute_log = ("DAODAN-MODULE 0 test 0\nDAODAN-MODULE 0 test 0 0\nDAODAN-MODULE 0 test 1\n"
                   "DAODAN-MODULE 0 test 1 5\nDAODAN-MODULE 0 test 2\nDAODAN-MODULE 0 test 2 0\n")
    logs = {2: log}
    assert module_runtime.results(execute_log, 0, verified, logs.get) == [
        {"path": "package.json#scripts.test", "state": "passed", "exit": 0},  # another runner: code 0, said so
        {"path": "pyproject.toml", "state": "no_tests", "exit": 5},
        {"path": "tests", "state": "no_tests", "exit": 0}]
    [line] = [line for line in module_runtime.test_lines({"root": ".", "verify": [verified[1]]}, 0, {}, "/o")
              if line.startswith("if ")]
    assert '[ "$t" != 5 ]' in line  # the start goes on after pytest's 5


def test_c10_2_a_module_whose_pytest_collects_nothing_still_starts_unverified_with_its_report(tmp_path):
    from test_codebase_map_dynamic_app import Played, observe, result, start
    log = "DAODAN-MODULE 0 test 0\nDAODAN-MODULE 0 test 0 5\nDAODAN-MODULE 0 start -\nDAODAN-APP 0 exit 0 4\n"
    played = Played({"app-0.json": result()}, {"execute.log": log})
    suite = {"path": "pyproject.toml", "runner": "pytest", "argv": ["python3", "-m", "pytest"]}
    seen = observe(tmp_path, played, apps=[{**start(".", "dev"), "verify": [suite]}])
    [one] = seen["apps"]
    assert one["state"] == "not_verified" and one["tests"] == [{"path": "pyproject.toml", "state": "no_tests",
                                                                  "exit": 5}]
    assert [gap["kind"] for gap in seen["gaps"]] == ["no_tests"]  # not app_not_started
    assert one["voices"] == [{"voice": "environment", "state": "passed"},
                             {"voice": "test:0", "path": "pyproject.toml", "state": "no_tests", "exit_code": 5,
                              "gap": "no_tests"},
                             {"voice": "start", "state": "passed"}]


# Report voice by voice: a voice after a failed one it waits for is not_run, with that voice as its cause.

def test_the_report_voice_by_voice_names_the_failed_voice_the_next_ones_waited_for(tmp_path):
    from test_codebase_map_dynamic_app import Played, observe, start
    log = ("DAODAN-MODULE 0 test 0\nDAODAN-MODULE 0 test 0 1\nDAODAN-MODULE 0 test 1\nDAODAN-MODULE 0 test 1 0\n")
    played = Played({}, {"execute.log": log})
    checked = [{"path": "package.json#scripts.test", "argv": ["npm", "test"]},
               {"path": "package.json#scripts.check", "argv": ["npm", "run", "check"]}]
    [one] = observe(tmp_path, played, apps=[{**start(".", "start"), "verify": checked}])["apps"]
    assert one["voices"] == [
        {"voice": "environment", "state": "passed"},
        {"voice": "test:0", "path": "package.json#scripts.test", "state": "failed", "exit_code": 1,
         "gap": "module_test_failed"},
        {"voice": "test:1", "path": "package.json#scripts.check", "state": "passed", "exit_code": 0},  # tests all run
        {"voice": "start", "state": "not_run", "after": "test:0"}]
    environment = module_runtime.voices([{"voice": "environment", "state": "failed", "gap": "module_environment_failed"},
                                         {"voice": "build", "state": "not_run"},
                                         {"voice": "test:0", "state": "not_run"}, {"voice": "start", "state": "failed"}])
    assert [(row["voice"], row["state"], row.get("after")) for row in environment] == [
        ("environment", "failed", None), ("build", "not_run", "environment"), ("test:0", "not_run", "environment"),
        ("start", "not_run", "environment")]


# C09.1: the test gate does not inherit the recorder's refusals of a Python.

def test_c09_1_a_python_the_recorder_refuses_still_gives_the_gate_its_command(tmp_path):
    project = tmp_path / "project"
    (project / "tests").mkdir(parents=True)
    (project / "pyproject.toml").write_text('[project]\nname = "demo"\nversion = "1.0"\n', encoding="utf-8")
    (project / "tests" / "conftest.py").write_text("", encoding="utf-8")
    (project / ".python-version").write_text("3.11\n", encoding="utf-8")
    record = {"tests": [{"root": ".", "runner": "pytest", "declared_in": "tests/conftest.py", "args": []}],
              "toolchains": [{"tool": "python", "version": "3.11", "declared_in": ".python-version"}]}
    observed = python.plan(record, ["pyproject.toml", "tests/conftest.py"], lambda rel: "")
    assert observed["runs"] == [] and [g["kind"] for g in observed["gaps"]] == ["python_too_old"]  # the recorder's
    rows = module_runtime.tests(record, {"root": ".", "family": "python"}, project)
    assert [row["argv"][:3] for row in rows] == [["python3", "-m", "pytest"]] and rows[0]["runner"] == "pytest"


# C09.2: what a CI step leaves outside /work is said, where a tool puts a program is on the PATH.

def test_c09_2_user_bin_folders_are_on_the_path_and_a_github_command_file_is_said():
    places = preparation.PATH.split(":")
    state = preparation.ENV["GOPATH"].rsplit("/", 1)[0]
    assert {f"{state}/go/bin", f"{state}/cargo/bin", f"{preparation.ENV['HOME']}/.local/bin"} <= set(places)
    assert places.index(f"{state}/go/bin") > places.index("/usr/bin")  # after the system's: the project writes them
    assert not any(place.startswith("/work") for place in places)
    step = {"run": 'echo A=1 >> "$GITHUB_ENV"', "cwd": ".", "declared_in": "w#jobs.t.steps.0", "name": "seed"}
    script = container.steps_script([step], 60, "t")
    assert "export GITHUB_ENV=" in script and "export GITHUB_PATH=" in script and "export GITHUB_OUTPUT=" in script
    log = "@@daodan-step-t begin 0\n@@daodan-step-t end 0 0 1\n@@daodan-step-t wrote 0 GITHUB_ENV\n"
    rows = container.stepped(log, [step], "t", 60)
    assert rows[0]["wrote"] == ["GITHUB_ENV"]
    [gap] = dynamic._step_gaps(rows)
    assert gap["kind"] == "ci_step_incomplete" and gap["path"] == step["declared_in"] and "GITHUB_ENV" in gap["detail"]


# C06.1: a saved choice names contents, not positions.

def test_c06_1_a_saved_step_no_longer_offered_is_a_gap():
    suite, site = "pyproject.toml#tool.pytest", ".github/workflows/ci.yml#jobs.check.steps."
    run = {"runner": "pytest", "root": ".", "declared_in": suite}
    record = {"tests": [run], "ci_steps": [
        {"declared_in": site + "0", "tests": suite, "cwd": ".", "run": "./seed.sh"},
        {"declared_in": site + "1", "tests": suite, "cwd": ".", "run": "pip install -r requirements.txt"},
        {"declared_in": site + "2", "tests": suite, "test": True}]}
    choice = {"kind": "tests", "root": ".", "runner": "pytest", "source": "project", "declared_in": suite,
              "argv": None, "ci_steps": [site + "0", site + "2"]}
    _resolved, gaps = dynamic._test_context(record, None, run, [choice], {}, {})
    [gap] = gaps
    assert gap["kind"] == "chosen_step_gone" and gap["path"] == site + "2"


def test_c06_1_a_ci_suite_is_named_by_its_words_and_an_offer_by_its_content():
    place = ".github/workflows/ci.yml#jobs.test.steps.3"
    choice = {"kind": "tests", "root": ".", "runner": "pytest", "source": "ci", "declared_in": place,
              "argv": ["pytest", "tests/unit"]}
    moved = {**choice, "argv": ["pytest", "tests/integration", "-m", "slow"]}
    assert not dynamic._same(choice, moved) and dynamic.picked([moved], [choice]) == []
    assert dynamic._same(choice, dict(choice))  # the same words at the same place stay chosen
    before = system_packages.option(".", ["apt-get", "install", "libpq-dev"], ".github/workflows/ci.yml#jobs.t.steps.1")
    after = system_packages.option(".", ["apt-get", "install", "libpq-dev"], ".github/workflows/ci.yml#jobs.t.steps.2")
    assert before["declared_in"] == after["declared_in"]  # a step that moves keeps its offer
    assert system_packages.citation(after) == ".github/workflows/ci.yml#jobs.t.steps.2"  # cited where it is now
