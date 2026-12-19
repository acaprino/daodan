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


# C02.1: a name APT refuses fails its own step, not the preparation of every chosen step.

def _apt_refused(prepared: str):
    """A run whose chosen steps install `libgood` (step 0) and `libgl1-mesa-glx` (step 1), on the fake engine of
    `test_codebase_map_container.py`, which runs no sh: the phase holding the installs prints what APT and the
    wrapper print when APT refuses step 1's name (its code, 100), then ends as `prepared` (`exit 0` or `exit 1`)."""
    import test_codebase_map_container as kit
    case = kit.FakeEngineTest("test_project_is_never_mounted_or_written_and_outputs_come_back")
    case.setUp()
    try:
        patched = kit.FAKE_CLI.replace(
            '    elif command[:1] == ["exit"]:',
            '    elif command[:1] == ["sh"] and any("@@daodan-apt-" in word for word in command):\n'
            '        import re\n'
            '        print("Reading package lists...\\nE: Unable to locate package libgl1-mesa-glx")\n'
            '        print(re.search("@@daodan-apt-[0-9a-f]+ failed", " ".join(command)).group(0) + " 1 100")\n'
            '        sys.exit(int(command[-1]))\n'
            '    elif command[:1] == ["exit"]:')
        assert patched != kit.FAKE_CLI
        case.fake.write_text(patched, encoding="utf-8")
        steps = [{"declared_in": "w.yml#jobs.t.steps.0", "cwd": ".", "packages": ["libgood"]},
                 {"declared_in": "w.yml#jobs.t.steps.1", "cwd": ".", "packages": ["libgl1-mesa-glx"]}]
        with container.beside([], {}, steps) as said:
            result = case.run_operation(["sleep", "0"], image=preparation.IMAGE, prepare=["exit", prepared])
        created = case.created()
    finally:
        case.doCleanups()
    return result, said, created


def test_c02_1_a_refused_apt_name_fails_its_step_and_the_run_goes_on():
    result, said, created = _apt_refused("0")
    assert not any("exit 71" in word for call in created for word in call)
    assert result["state"] == "done" and "APT" not in (result.get("cause") or "")
    assert any(call[-2:] == ["sleep", "0"] for call in created)  # the execution ran
    # each step's names in a call of their own, so a refused name leaves the others installed
    [script] = [word for call in created for word in call if "@@daodan-apt-" in word]
    assert "install -y --no-install-recommends --no-remove libgood ||" in script
    assert "install -y --no-install-recommends --no-remove libgl1-mesa-glx ||" in script
    # the fake engine runs no step: step 0 ran nothing, and only step 1, whose name APT refused, failed
    [gap] = [one for one in dynamic._step_gaps(said.ci_steps) if one["kind"] == "ci_step_failed"]
    assert gap["path"] == "w.yml#jobs.t.steps.1" and gap["exit_code"] == 100
    assert "Unable to locate package libgl1-mesa-glx" in gap["detail"] and "libgood" not in gap["detail"]


def test_c02_1_a_preparation_that_fails_after_a_refused_name_still_names_apt():
    result, _said, _created = _apt_refused("1")
    assert result["state"] == "failed"
    assert result["cause"].startswith("APT could not install libgl1-mesa-glx, and then preparation exited")


def test_c09_2_a_github_command_file_exists_before_the_step_runs():
    """GitHub's toolkit (`@actions/core`) refuses a command file that does not exist: each GitHub step finds its own,
    empty; a GitLab line, which GitLab's runner gives none, gets no GITHUB_ variable."""
    import subprocess
    steps = [{"declared_in": ".github/workflows/w.yml#jobs.t.steps.0", "cwd": ".",
              "run": '[ -f "$GITHUB_ENV" ] && [ -f "$GITHUB_PATH" ] && [ ! -s "$GITHUB_OUTPUT" ] || exit 9'},
             {"declared_in": ".gitlab-ci.yml#t.script.0", "cwd": ".", "run": '[ -z "$GITHUB_OUTPUT" ] || exit 9'}]
    script = container.steps_script(steps, 60, "0123456789ab")
    ran = subprocess.run(["sh", "-c", script, "sh", "true"], capture_output=True, text=True, timeout=60)
    rows = container.stepped(ran.stdout + ran.stderr, steps, "0123456789ab", 60)
    assert [(row["outcome"], row["exit_code"]) for row in rows] == [("exited", 0), ("exited", 0)], rows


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
    assert "`python:3.12`" in gap["detail"]  # the container that makes the verdict null, not a condition it lacks


def test_c01_3_a_test_step_under_an_unresolved_condition_keeps_the_setup_of_its_job_offered():
    doc = {"jobs": {"check": {"runs-on": "ubuntu-latest", "daodanUbuntu": True, "steps": [
        {"daodanUbuntu": True, "run": "sudo apt-get install -y libpq-dev"},
        {"daodanUbuntu": None, "if": "always()", "run": "pytest"}]}}}
    facts, _ = _read(doc, [TEST])
    assert [(one["name"], one.get("optional")) for one in facts["packages"]] == [("libpq-dev", True)]
    cfg = dynamic.ci_steps({"tests": [TEST], **facts}, [TEST])
    assert cfg["steps"] == [] and [gap["kind"] for gap in cfg["gaps"]] == ["ci_step_not_run"]
    assert cfg["gaps"][0]["path"] == f"{WORKFLOW}#jobs.check.steps.1"  # the test step's own condition


def test_c01_3_an_offer_of_an_unresolved_job_is_its_suite_s_in_the_suite_s_folder():
    api = {"runner": "pytest", "root": "api", "declared_in": "api/pyproject.toml"}
    doc = {"jobs": {"check": {"runs-on": "ubuntu-latest", "container": "python:3.12", "daodanUbuntu": None, "steps": [
        {"daodanUbuntu": None, "run": "apt-get install -y libpq-dev"},
        {"daodanUbuntu": None, "run": "pytest", "working-directory": "api"}]}}}
    facts, _ = _read(doc, [api])
    [offer] = [step for step in facts["ci_steps"] if step.get("optional")]
    assert offer["tests"] == api["declared_in"] and offer["cwd"] == "."  # it runs where the job runs it
    roots = dynamic._test_roots({"tests": [api]})
    assert [step["declared_in"] for step in dynamic._slot_steps(facts, "api", api["declared_in"], roots)
            if step.get("optional")] == [offer["declared_in"]]
    assert [(one["name"], one["root"]) for one in facts["packages"]] == [("libpq-dev", "api")]


def test_c01_3_an_unresolved_installation_is_an_offer_of_every_suite_it_comes_before():
    api = {"runner": "pytest", "root": "api", "declared_in": "api/pyproject.toml"}
    doc = {"jobs": {"check": {"runs-on": "ubuntu-latest", "container": "python:3.12", "daodanUbuntu": None, "steps": [
        {"daodanUbuntu": None, "run": "apt-get install -y libpq-dev"}, {"daodanUbuntu": None, "run": "pytest"}]}}}
    for order in ([api, TEST], [TEST, api]):
        facts, _ = _read(doc, order)
        roots = dynamic._test_roots({"tests": order})
        assert {suite["root"]: [step["tests"] for step in dynamic._slot_steps(facts, suite["root"], suite["declared_in"],
                                                                             roots) if step.get("optional")]
                for suite in order} == {"api": [api["declared_in"]], ".": [TEST["declared_in"]]}
    tagged = {"api-tests": {"tags": ["docker"], "script": ["apt-get install -y libpq-dev", "cd api && pytest"]}}
    facts, _ = _read(tagged, [api], GITLAB)
    roots = dynamic._test_roots({"tests": [api]})
    assert [step["tests"] for step in dynamic._slot_steps(facts, "api", api["declared_in"], roots)
            if step.get("optional")] == [api["declared_in"]]  # a tagged job's offer is its suite's too


def test_c01_3_a_null_setup_before_a_test_step_daodan_runs_is_offered_and_so_is_a_guarded_gitlab_job_s():
    doc = {"jobs": {"check": {"runs-on": "ubuntu-latest", "daodanUbuntu": True, "steps": [
        {"daodanUbuntu": None, "if": "steps.cache.outputs.cache-hit != 'true'", "run": "sudo apt-get install -y libpq-dev"},
        {"daodanUbuntu": True, "run": "pytest"}]}}}
    facts, _ = _read(doc, [TEST])
    assert [(one["name"], one.get("optional")) for one in facts["packages"]] == [("libpq-dev", True)]
    gitlab = {"test": {"rules": [{"if": "$CI_COMMIT_BRANCH"}], "script": ["apt-get install -y libpq-dev", "pytest"]}}
    facts, _ = _read(gitlab, [TEST], GITLAB)
    assert [(one["name"], one.get("optional")) for one in facts["packages"]] == [("libpq-dev", True)]
    assert any(step.get("cause") and step["declared_in"] == f"{GITLAB}#test.script.0" for step in facts["ci_steps"])


def test_c06_1_the_same_installation_twice_in_a_job_is_one_offer():
    doc = {"jobs": {"check": {"runs-on": "ubuntu-latest", "daodanUbuntu": True, "steps": [
        {"daodanUbuntu": True, "run": "sudo apt-get install -y xvfb"}, {"daodanUbuntu": True, "run": "make check"},
        {"daodanUbuntu": True, "run": "sudo apt-get install -y xvfb"}]}}}
    facts, _ = _read(doc)
    [offer] = facts["ci_steps"]
    assert offer["packages"] == ["xvfb"] and offer["site"] == f"{WORKFLOW}#jobs.check.steps.0"


def test_c01_1_a_suite_is_the_command_of_a_job_daodan_runs_before_one_of_an_unresolved_job():
    doc = {"jobs": {
        "integration": {"runs-on": "ubuntu-latest", "if": "github.event_name == 'schedule'", "daodanUbuntu": None,
                        "steps": [{"daodanUbuntu": None, "run": "pytest tests/integration"}]},
        "unit": {"runs-on": "ubuntu-latest", "daodanUbuntu": True,
                 "steps": [{"daodanUbuntu": True, "run": "sudo apt-get install -y libsqlite3-dev"},
                           {"daodanUbuntu": True, "run": "pytest -q"}]}}}
    facts, _ = _read(doc)
    assert [(test["argv"], test["declared_in"]) for test in facts["tests"]] == [
        (["pytest", "-q"], f"{WORKFLOW}#jobs.unit.steps.1")]
    assert [step["declared_in"] for step in facts["ci_steps"] if step.get("packages")] == [
        f"{WORKFLOW}#jobs.unit.steps.0"]


def test_c01_1_a_gitlab_job_whose_tags_choose_its_runner_has_no_verdict():
    doc = {"default": {"tags": ["windows"]}, "unit": {"script": ["pytest"]},
           "mac": {"tags": ["saas-macos-medium-m1"], "script": ["pytest"]},
           "linux": {"inherit": {"default": False}, "script": ["pytest"]}}
    assert renovate._gitlab_ci_jobs(GITLAB, doc) == [
        {"declared_in": f"{GITLAB}#unit", "ubuntu": None}, {"declared_in": f"{GITLAB}#mac", "ubuntu": None},
        {"declared_in": f"{GITLAB}#linux", "ubuntu": True}]
    mac = {"mac": {"tags": ["saas-macos-medium-m1"], "script": ["brew install vips", "pytest"]}}
    facts, _ = _read(mac, [TEST], GITLAB)
    assert not any(step.get("run") for step in facts["ci_steps"])  # nothing of a tagged job runs in Kiri
    assert any(step.get("cause") for step in facts["ci_steps"])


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
    lines = module_runtime.test_lines({"root": ".", "verify": [verified[1]]}, 0, {}, "/o")
    assert not [line for line in lines if line.startswith("if ")]  # no code of a test is a condition of the start


def test_c10_2_a_module_whose_pytest_collects_nothing_still_starts_unverified_with_its_report(tmp_path):
    from test_codebase_map_dynamic_app import Played, observe, result, start
    log = ("DAODAN-ENVIRONMENT 0 passed\nDAODAN-MODULE 0 test 0\nDAODAN-MODULE 0 test 0 5\nDAODAN-MODULE 0 start -\n"
           "DAODAN-APP 0 exit 0 4\n")
    played = Played({"app-0.json": result()}, {"execute.log": log})
    suite = {"path": "pyproject.toml", "runner": "python3", "argv": ["python3", "-m", "pytest"]}  # as a person types it
    seen = observe(tmp_path, played, apps=[{**start(".", "dev"), "verify": [suite]}])
    [one] = seen["apps"]
    assert one["state"] == "not_verified" and one["tests"] == [{"path": "pyproject.toml", "state": "no_tests",
                                                                  "exit": 5}]
    assert [gap["kind"] for gap in seen["gaps"]] == ["no_tests"]  # not app_not_started
    assert one["voices"] == [{"voice": "environment", "state": "passed"},
                             {"voice": "test:0", "path": "pyproject.toml", "state": "no_tests", "exit_code": 5,
                              "gap": "no_tests"},
                             {"voice": "start", "state": "passed"}]


def test_c10_2_every_session_of_a_log_and_a_coloured_summary_are_read():
    unit = "============ 3 passed in 0.20s ============\n"
    skipped = "\x1b[33m============ \x1b[33m12 skipped\x1b[0m\x1b[33m in 0.31s\x1b[0m\x1b[33m ============\x1b[0m\n"
    assert python.ran_none(skipped) and not python.ran_none(unit + skipped)  # tox: one environment ran tests
    run = {"root": ".", "runner": "tox", "declared_in": "tox.ini", "argv": ["tox"]}
    entry, gaps = python._outcome(run, {"python": "3.12.3 1", "exit": "0 1"}, unit + skipped, 1, "exited")
    assert entry["state"] == "ran" and not gaps


def test_c10_2_the_5_of_unittest_and_of_a_typed_pytest_does_not_block_and_a_pytest_log_alone_is_read():
    from daodan.core.dynamic.module_runtime import Progress
    verified = [{"path": "tox.ini#testenv", "runner": "tox", "argv": ["tox"]},
                {"path": "tox.ini", "runner": "unittest", "argv": ["python", "-m", "unittest"]},
                {"path": "Makefile#lint", "runner": "make", "argv": ["make", "lint"]},
                {"path": "Makefile#test", "runner": "make", "argv": ["make", "test"]}]
    lines = module_runtime.test_lines({"root": ".", "verify": verified}, 0, {}, "/o")
    assert not [line for line in lines if line.startswith("if ") or "c=" in line]  # no suite gates the start
    execute_log = "".join(f"DAODAN-MODULE 0 test {index} {code}\n" for index, code in enumerate((0, 5, 5, 0)))
    skipped = "== 4 skipped, 2 deselected in 0.10s ==\n"
    logs = {0: skipped, 3: f"Tests:       40 passed, 40 total\n{skipped}"}  # jest's 40, then pytest's skips
    assert [one["state"] for one in module_runtime.results(execute_log, 0, verified, logs.get)] == [
        "no_tests", "no_tests", "failed", "passed"]  # make's own 5 is a failure; its log is not pytest's alone
    events = []
    progress = Progress([{"root": ".", "verify": verified}], lambda phase, **data: events.append(data))
    progress("execute", execute_log.encode())
    assert [data["outcome"] for data in events] == ["passed", "no_tests", "failed", "passed"]
    script = {"root": ".", "runner": "python", "declared_in": "Makefile#test", "script": True}
    for argv, code, log, state in ((["python", "-m", "pytest"], "5 1", "no tests ran in 0.01s\n", "no_tests"),
                                   (["make", "test"], "0 1", logs[3], "ran"), (["make", "test"], "5 1", "", "not_started")):
        entry, _gaps = python._outcome({**script, "argv": argv}, {"python": "3.12.3 1", "exit": code}, log, 1, "exited")
        assert entry["state"] == state


# Report voice by voice: a voice after a failed one it waits for is not_run, with that voice as its cause.

def test_the_report_voice_by_voice_names_the_failed_voice_the_next_ones_waited_for(tmp_path):
    from test_codebase_map_dynamic_app import Played, observe, start
    log = ("DAODAN-MODULE 0 test 0\nDAODAN-MODULE 0 test 0 1\nDAODAN-MODULE 0 test 1\nDAODAN-MODULE 0 test 1 0\n")
    played = Played({}, {"execute.log": log})
    checked = [{"path": "package.json#scripts.test", "argv": ["npm", "test"]},
               {"path": "package.json#scripts.check", "argv": ["npm", "run", "check"]}]
    [one] = observe(tmp_path, played, apps=[{**start(".", "start"), "verify": checked}])["apps"]
    assert one["voices"] == [
        {"voice": "environment", "state": "not_run"},  # no technology checked it: nothing says it passed
        {"voice": "test:0", "path": "package.json#scripts.test", "state": "failed", "exit_code": 1,
         "gap": "module_test_failed"},
        {"voice": "test:1", "path": "package.json#scripts.check", "state": "passed", "exit_code": 0},  # tests all run
        {"voice": "start", "state": "failed", "gap": "app_not_started"}]  # tried after the failed test: no result here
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
    step = {"run": 'echo A=1 >> "$GITHUB_ENV"', "cwd": ".", "declared_in": ".github/workflows/w.yml#jobs.t.steps.0",
            "name": "seed"}
    script = container.steps_script([step], 60, "t")
    assert "export GITHUB_ENV=" in script and "export GITHUB_PATH=" in script and "export GITHUB_OUTPUT=" in script
    log = "@@daodan-step-t begin 0\n@@daodan-step-t end 0 0 1\n@@daodan-step-t wrote 0 GITHUB_ENV\n"
    rows = container.stepped(log, [step], "t", 60)
    assert rows[0]["wrote"] == ["GITHUB_ENV"]
    [gap] = dynamic._step_gaps(rows)
    assert gap["kind"] == "ci_step_incomplete" and gap["path"] == step["declared_in"] and "GITHUB_ENV" in gap["detail"]


# C06.1: an offer is named by its content and a saved step no longer offered is a gap. Bound CI steps are still
# saved by their place (the review's fix 4, left to the owner).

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
