"""How a run's outcome reaches the person: the state of a start (`app.cjs`, `runner.outcome`), the screens of the map,
the surface of a start, the image a preparation commits, and a suite that ran no test. A test marked `xfail` asserts
the correct behaviour of a defect still open (its reason says which); once the defect is fixed it passes, the strict
marker fails the run, and the marker goes. A test whose name says `documents` pins today's behaviour where the correct
one waits for an owner's decision, named beside it.

The driver's tests run `app.cjs` with Node on a server written here (Linux only: the driver reads /proc); the commit's
test runs on the fake engine of `tests/test_codebase_map_container.py`."""
from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core.dynamic import app, module_runtime, runner  # noqa: E402
from daodan.core.dynamic import python as observer  # noqa: E402

START = {"root": ".", "mode": "start", "declared_in": "package.json#scripts.start", "argv": ["npm", "run", "start"]}


# ---------------------------------------------------------------------------------------- a start's state

def drive(tmp_path: Path, name: str, limit: str, **more) -> dict:
    """`app.cjs` run on a silent Node server listening on a port the system picks, with no declared port (`-`): the
    driver's `app-0.json`."""
    node = shutil.which("node") or "/usr/local/bin/node"
    if sys.platform != "linux" or not Path(node).exists():
        pytest.skip("app.cjs reads /proc and needs node: Modal's Linux image")
    server = tmp_path / "server.js"
    server.write_text("require('node:http').createServer((q, s) => s.end('ok')).listen(0);\n", encoding="utf-8")
    env = {key: value for key, value in os.environ.items()
           if key not in ("DAODAN_VERIFY_HTTP", "DAODAN_READY_WINDOW", "DAODAN_APP_ENV", "DAODAN_SERVE")}
    out = tmp_path / name
    command = f"{shlex.quote(node)} {shlex.quote(str(server))}"
    subprocess.run([node, str(Path(runner.__file__).with_name("app.cjs")), str(out), "0", str(tmp_path), "-", limit,
                    command], env={**env, **more}, capture_output=True, text=True, timeout=120, check=False)
    path = out / "app-0.json"
    if not path.is_file():
        pytest.fail(f"setup: the driver wrote no app-0.json in {out}")
    return json.loads(path.read_text(encoding="utf-8"))


def test_the_driver_finds_the_port_of_a_silent_server_when_it_verifies_http(tmp_path):
    """With `DAODAN_VERIFY_HTTP=1` the silent server is `ready`, its port read from the process."""
    verified = drive(tmp_path, "verified", "20", DAODAN_VERIFY_HTTP="1")
    assert verified["state"] == "ready" and verified.get("port_source") == "process", verified


def test_the_driver_finds_the_port_of_a_silent_server(tmp_path):
    """The same server without `DAODAN_VERIFY_HTTP`. Correct: `ready`, with the port found."""
    plain = drive(tmp_path, "plain", "10")
    assert plain["state"] == "ready" and plain.get("port") is not None, plain


def outcome_of(tmp_path: Path, state: str) -> tuple[dict, list[dict]]:
    """`runner.outcome` of a start whose driver wrote `state` (exit 0, port 8080)."""
    (tmp_path / "app-0.json").write_text(json.dumps({"state": state, "exit": 0, "port": 8080, "tail": ""}),
                                         encoding="utf-8")
    return runner.outcome(START, 0, None, "ended", tmp_path)


@pytest.mark.parametrize("state", ["exited", "not_ready", "no_address"])
def test_a_start_that_stopped_says_the_names_its_output_has_read_on_the_host(tmp_path, state):
    """The lines kept of the output can be stack frames: the chat asks by the names (`start_dialogue.named`). They are
    read after the host's mask, from the whole output where it came back and from the lines kept where it did not, and
    never taken from the record: in the container a part of a private value has the form of a name."""
    frames = {"state": state, "exit": 1, "port": 8080, "tail": "at node:internal/main/run_main_module:36:49"}

    def names(record: dict, **more) -> list:
        (tmp_path / "app-0.json").write_text(json.dumps(record), encoding="utf-8")
        return [gap.get("names") for gap in runner.outcome(START, 0, None, "ended", tmp_path, **more)[1]]

    assert names(frames) == [None]
    assert names(frames, named=["SHOP_API_KEY"]) == [["SHOP_API_KEY"]]
    assert names({**frames, "names": ["DB_ROOT_PW9"]}) == [None]  # what a record says of names is not read
    assert names({**frames, "tail": "set SHOP_JWT_SECRET | at boot (server.js:4)"}) == [["SHOP_JWT_SECRET"]]
    # a variable that has a value is in the text only as what stands in place of it: no name of the program's
    assert names({**frames, "tail": "bad region que[user:SHOP_REGION] | [.env:DB_URL,user:DB_URL] refused"}) == [None]
    (tmp_path / "app-0.log").write_text("\x1b[31mSHOP_JWT_SECRET\x1b[0m is not set (NODE_ENV)\n    at boot (server.js:4)\n" * 2
                                        + " ".join(f"NAME_{n}" for n in range(60)), encoding="utf-8")
    assert names(frames) == [[f"NAME_{n}" for n in range(10, 60)]]
    (tmp_path / "app-0.log").write_text("\x1b[31mSHOP_JWT_SECRET\x1b[0m is not set (NODE_ENV)\n at x (y.js:1:2) lower_case Plain A1",
                                        encoding="utf-8")
    assert names(frames) == [["SHOP_JWT_SECRET", "NODE_ENV"]]


def test_a_start_the_driver_did_not_launch_is_not_started(tmp_path):
    """A start the driver could not launch (`not_launched`): `not_started`, with `app_not_started`."""
    entry, gaps = outcome_of(tmp_path, "not_launched")
    assert entry["state"] == "not_started" and [gap["kind"] for gap in gaps] == ["app_not_started"]


@pytest.mark.parametrize("state,kind", [("no_address", "port_not_declared"), ("not_ready", "not_ready"),
                                        ("exited", "app_not_started")])
def test_a_process_with_a_port_still_needs_a_ready_listener(tmp_path, state, kind):
    entry, gaps = outcome_of(tmp_path, state)
    assert entry["state"] == "not_started" and [gap["kind"] for gap in gaps] == [kind]


@pytest.mark.parametrize("driver,state", [
    ({"state": "exited", "exit": 0, "stopped": "exited"}, "completed"),
    ({"state": "no_address", "stopped": "term"}, "running"),
    ({"state": "exited", "exit": 2}, "not_started"),
    ({"state": "exited", "signal": "SIGTERM"}, "not_started"),
    ({"state": "no_address", "stopped": "external"}, "not_started"),
])
def test_a_command_without_a_declared_ui_or_port_needs_process_evidence(tmp_path, driver, state):
    (tmp_path / "app-0.json").write_text(json.dumps(driver))
    entry, gaps = runner.outcome(START, 0, None, "ended", tmp_path)
    assert entry["state"] == state and bool(gaps) == (state == "not_started")
    for target in ({"port": 8080}, {"surface": "desktop"}, {"requires_http": True}):
        entry, gaps = runner.outcome({**START, **target}, 0, None, "ended", tmp_path)
        assert entry["state"] == "not_started" and gaps


def test_a_start_that_exits_gives_its_code_to_its_voice(tmp_path):
    """A start that exits before it is ready keeps its exit code, as a build and a test do, so a correction round can
    tell `exit 2` (a usage error) from `exit 1` (a missing setting)."""
    (tmp_path / "app-0.json").write_text(json.dumps({"state": "exited", "exit": 2, "tail": "usage: shop run"}))
    entry, gaps = runner.outcome(START, 0, None, "ended", tmp_path)
    assert (entry["state"], entry["exit"]) == ("not_started", 2)
    voices = runner.module_voices(START, 0, "passed", {}, [], set(), entry, gaps)
    assert voices[-1] == {"voice": "start", "state": "failed", "exit_code": 2, "gap": "app_not_started"}
    (tmp_path / "app-0.json").write_text(json.dumps({"state": "exited", "signal": "SIGKILL"}))
    entry, gaps = runner.outcome(START, 0, None, "ended", tmp_path)
    assert "exit" not in entry and "exit_code" not in runner.module_voices(START, 0, "passed", {}, [], set(), entry,
                                                                           gaps)[-1]


def test_a_start_shows_its_real_port_when_a_private_setting_has_the_same_number(tmp_path):
    from daodan.core import container

    driver = {"state": "ready", "port": 8080, "address": "http://localhost:8080/"}
    values, path = {"PORT": "8080"}, tmp_path / "app-0.json"
    for more, shown, port, address in (({}, [8080], 8080, "http://localhost:8080/"),
                                       ({"BASE": "/"}, [8080], 8080, "http://localhost:8080[ledger/.env:BASE]"),
                                       ({}, [], None, "http://localhost:[ledger/.env:PORT]/")):
        path.write_text(json.dumps(container._redact(driver, container.masker({"ledger/.env": {**values, **more}}, shown))))
        entry, gaps = runner.outcome({**START, "port": 8080}, 0, None, "ended", tmp_path)
        assert (entry["state"], entry["port"], entry["address"], gaps) == ("ready", port, address, [])


@pytest.mark.parametrize("status", [200, 500])
def test_private_digits_in_a_probe_preserve_the_start_without_claiming_health(tmp_path, status):
    from daodan.core import container

    driver = {"state": "ready", "port": 3811, "probe": {"status": status, "path": "/"}}
    hide = container.masker({".env": {"DEBUG": "0", "PORT": "3811"}})
    path = tmp_path / "app-0.json"
    path.write_text(json.dumps(container._redact(driver, hide)))
    entry, [gap] = runner.outcome(START, 0, None, "ended", tmp_path)
    assert entry["state"] == "ready" and entry["port"] is None and "probe" not in entry
    assert gap["kind"] == "output_withheld" and gap["path"] == START["declared_in"]
    assert "DEBUG" not in json.dumps([entry, gap])
    driver["probe"]["status"] = "status unavailable"
    path.write_text(json.dumps(driver))
    assert runner.outcome(START, 0, None, "ended", tmp_path)[0]["state"] == "not_started"


@pytest.mark.parametrize("argv", [["make", "test"], ["sh", "suite.sh"]])
@pytest.mark.parametrize("code", [1, 2])
def test_a_wrapper_exit_code_does_not_erase_tests_that_ran(argv, code):
    run = {**START, "runner": argv[0], "script": True, "argv": argv}
    marks = {"exit": f"{code} 1", "python": "3.12 1"}
    summary = "1 failed, 1 passed in 0.02s\n"
    for log, processes in [(summary, 1), (summary, 0), ("setup failed", 1), ("1 skipped in 0.01s", 1)]:
        row, gaps = observer._outcome(run, marks, log, processes, "ended")
        ran = log == summary and processes
        assert row["state"] == ("ran" if ran else "not_started")
        assert row["exit_code"] == code
        assert gaps[0]["kind"] == ("tests_failed" if ran else "tests_not_started")


@pytest.mark.parametrize("argv", [["python", "-m", "unittest"], ["python", "-m", "pytest"]])
def test_a_direct_runner_keeps_its_own_exit_code_even_when_called_as_a_script(argv):
    run = {**START, "runner": "python", "script": True, "argv": argv}
    row, [gap] = observer._outcome(run, {"exit": "1 2", "python": "3.12 1"}, "", 1, "ended")
    assert row["state"] == "ran" and gap["kind"] == "tests_failed"


def test_a_wrapper_import_error_retains_the_exit_and_the_cause_without_claiming_a_test_failed():
    run = {**START, "runner": "task", "script": True, "argv": ["task", "check"]}
    log = "ModuleNotFoundError: No module named 'store'"
    row, [gap] = observer._outcome(run, {"exit": "1 0", "python": "3.12 1"}, log, 1, "ended")
    assert row["state"] == "not_started" and row["processes"] == row["exit_code"] == 1
    assert gap["kind"] == "tests_not_started" and log in gap["detail"]


def test_django_test_requires_a_unittest_summary_on_nonzero_exit_and_passes_on_zero():
    test = {"root": ".", "runner": "django test", "argv": ["python", "manage.py", "test"],
            "declared_in": ".github/workflows/tests.yml#jobs.test.steps.5", "source": "ci"}
    inv = observer.invocation(test)
    assert inv == {"argv": ["python", "manage.py", "test"], "script": True}
    run = {**test, **inv}
    setup_err, [gap] = observer._outcome(
        run, {"exit": "1 1", "python": "3.12.3 1"}, "django.core.exceptions.ImproperlyConfigured: SECRET_KEY", 1, "ended")
    assert setup_err["state"] == "not_started" and gap["kind"] == "tests_not_started"
    failed, [fail_gap] = observer._outcome(
        run, {"exit": "1 4", "python": "3.12.3 1"}, "Ran 18 tests in 0.412s\n\nFAILED (failures=2)\n", 1, "ended")
    assert failed["state"] == "ran" and fail_gap["kind"] == "tests_failed"
    assert "some tests failed" in fail_gap["detail"]
    passed, ok_gaps = observer._outcome(
        run, {"exit": "0 3", "python": "3.12.3 1"}, "Ran 18 tests in 0.390s\n\nOK\n", 1, "ended")
    assert passed["state"] == "ran" and ok_gaps == []


def test_django_test_behind_coverage_run_strips_coverage_and_keeps_manage_py():
    from daodan.core.dynamic import module_runtime

    cov_manage = {
        "root": ".", "runner": "django test",
        "argv": ["coverage", "run", "--omit=*/tests/*,*/migrations/*", "--source=hc", "manage.py", "test"],
        "declared_in": ".github/workflows/coverage.yml#jobs.test.steps.3", "source": "ci",
    }
    assert observer.invocation(cov_manage) == {"argv": ["manage.py", "test"]}
    assert observer.invocation({
        "root": ".", "runner": "django test",
        "argv": ["python3", "-m", "coverage", "run", "--source=app", "src/manage.py", "test", "--keepdb"],
    }) == {"argv": ["src/manage.py", "test", "--keepdb"]}
    assert observer.invocation({
        "root": ".", "runner": "django test",
        "argv": ["uv", "run", "coverage", "run", "-m", "django", "test", "--noinput"],
    }) == {"argv": ["-m", "django", "test", "--noinput"]}
    # Direct manage.py invocation without coverage stays unchanged.
    assert observer.invocation({
        "root": ".", "runner": "django test", "argv": ["python", "manage.py", "test"],
    }) == {"argv": ["python", "manage.py", "test"], "script": True}
    # Module runtime verify gate also unwraps coverage run so it does not fail with exit 127.
    planned = module_runtime.tests(
        {"tests": [cov_manage]}, {"root": ".", "family": "python"},
    )
    assert [row["argv"] for row in planned] == [["python3", "manage.py", "test"]]


@pytest.mark.parametrize("summary, processes, verified", [
    ("Ran 1 test in 0.020s\n\nFAILED (errors=1)", 1, True),
    ("Ran 20 tests in 2.150s\r\n\r\nFAILED (failures=1)\r\n", 1, True),
    ("Ran 0 tests in 0.000s\n\nFAILED (errors=1)", 1, False),
    ("Ran 3 tests in 0.011s\n\nFAILED (errors=1)", 0, False),
    ("Ran 3 tests in 0.011s\n\nOK\nPackaging FAILED", 1, True),
    ("Ran 3 tests in 0.011s\n\nOK (skipped=2)", 1, True),
    ("Ran 3 tests in 0.011s\n\nOK (skipped=3)", 1, False),
    ("Ran 3 tests in 0.011s\n\nFAILED (errors=1, skipped=3)", 1, False),
    ("Ran 3 tests in 0.011s\n\nOK (skipped=2, expected failures=1)", 1, True),
    ("Ran 3 tests in 0.011s\n\nFAILED (", 1, False),
    ("9" * 5000 + " passed in 1.01s", 1, False),
])
def test_a_failed_wrapper_needs_the_unittest_summary_and_recorder(summary, processes, verified):
    run = {**START, "runner": "tool", "argv": ["tool", "check"], "script": True}
    row, [gap] = observer._outcome(run, {"exit": "1 5", "python": "3.13 1"}, summary, processes, "ended")
    assert row["state"] == ("ran" if verified else "not_started")
    assert gap["kind"] == ("tests_failed" if verified else "tests_not_started")
    assert "some tests failed" not in gap["detail"]


# ------------------------------------------------------------------------------- what the map shows of it

def test_an_error_page_is_not_an_ordinary_screen():
    """The exploration saw `/broken` answer 500 («500 Internal Server Error»). Correct: no screen for it, or the
    screen keeps the status 500."""
    from daodan.core import visual
    observed = [{"root": ".", "pages": [{"url": "/broken", "title": "500 Internal Server Error", "status": 500,
                                         "controls": []}]}]
    screens = visual._collect_screens(".", {}, [], [], observed, {"/broken": "route:/broken"})
    assert screens["route:/broken"]["http_error"] == 500
    observed[0]["pages"].extend({"url": "/broken", "status": code} for code in (200, 404, 999, "599"))
    screens = visual._collect_screens(".", {}, [], [], observed, {"/broken": "route:/broken"})
    assert screens["route:/broken"]["http_error"] == 500


def test_a_start_with_no_declared_surface_says_so():
    """`npm run start` with no surface stated. Correct: the planned start is not `web`, or it says the surface is a
    default."""
    start = {**START, "runner": "npm", "port": None, "needs_build": False}
    [planned] = app.plan({"starts": [start]})["apps"]
    assert planned["surface"] == app.WEB and planned["surface_defaulted"] and not planned.get("requires_http")
    [explicit] = app.plan({"starts": [{**start, "surface": app.WEB}]})["apps"]
    assert explicit["requires_http"] and "surface_defaulted" not in explicit


# ---------------------------------------------------------------------------- the image a preparation commits

def test_a_preparation_commits_each_image_under_its_own_name():
    """CI starts from the prepared image. Execution uses the CI image and cleanup removes both."""
    import test_codebase_map_container as kit
    from daodan.core import container, preparation
    case = kit.FakeEngineTest("test_project_is_never_mounted_or_written_and_outputs_come_back")
    case.setUp()
    try:
        step = {"declared_in": "w#s.0", "cwd": ".", "packages": ["file"]}
        with container.beside([], {}, [step]):
            case.run_operation(["exit", "0"], image=preparation.IMAGE, prepare=["exit", "0"], generate="true")
        calls = case.calls()
        prepared, final = [call[2] for call in calls if call[0] == "commit"]
        assert prepared != final
        assert [image for create in case.created() for image in (prepared, final) if image in create] == [
            prepared, prepared, final]
        for image in (prepared, final):
            assert ["image", "rm", "-f", image] in calls
            assert not (case.state / "images" / image).exists()
    finally:
        case.doCleanups()


# ------------------------------------------------------------------------------------- a suite with no test

def test_a_suite_whose_tests_were_all_skipped_is_told():
    """`collected 12 items`, `12 skipped`, exit 0. Correct: a gap says no test ran, or the state is not `ran`."""
    run = {"root": ".", "runner": "pytest", "declared_in": "pyproject.toml", "argv": ["-m", "pytest"]}
    log = "collected 12 items\n\ntests/test_api.py ssssssssssss\n\n============ 12 skipped in 0.31s ============\n"
    entry, gaps = observer._outcome(run, {"python": "3.12.3 1", "exit": "0 1"}, log, 1, "exited")
    assert gaps or entry["state"] != "ran", (entry, gaps)


def test_documents_that_a_gate_suite_with_no_test_found_fails():
    """In the gate before a start, a command that exits 0 passes, and pytest's exit 5 (no test collected) fails."""
    # Open decision D3: whether the modules' verification keeps a gate on the tests, and whether a red test blocks the
    # start; what a suite with no test does to the start follows it.
    verified = [{"path": "package.json#scripts.test"}, {"path": "pyproject.toml"}]
    log = ("DAODAN-MODULE 0 test 0\nDAODAN-MODULE 0 test 0 0\n"
           "DAODAN-MODULE 0 test 1\nDAODAN-MODULE 0 test 1 5\n")
    checked = module_runtime.results(log, 0, verified)
    assert checked[0] == {"path": "package.json#scripts.test", "state": "passed", "exit": 0}
    assert checked[1] == {"path": "pyproject.toml", "state": "failed", "exit": 5}
