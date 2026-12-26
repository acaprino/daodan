"""Partial Kiri runs at one revision can contribute to one corpus report."""
import csv
import json
from pathlib import Path
import runpy
import subprocess
from types import SimpleNamespace

import pytest

SUMMARY = runpy.run_path(str(Path(__file__).resolve().parents[1] / "benchmarks/module-runtime/summarize.py"))["summary"]
PILOT = runpy.run_path(str(Path(__file__).resolve().parents[1] / "benchmarks/module-runtime/pilot_evidence.py"))


def test_an_early_suite_timeout_leaves_the_normal_observer_unchanged_even_on_failure(monkeypatch):
    from daodan.core.dynamic import javascript, python, rust

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "benchmarks/module-runtime"))
    from observer_suites import suite_limit

    for observer in (javascript, python, rust):
        limit = observer.LIMIT
        with suite_limit(observer, 0):
            assert observer.LIMIT == limit
        with pytest.raises(TimeoutError), suite_limit(observer, 900):
            assert observer.LIMIT == 900
            raise TimeoutError
        assert observer.LIMIT == limit
        for seconds in (-1, limit, limit + 1):
            with pytest.raises(ValueError):
                suite_limit(observer, seconds)


def test_pilot_checks_only_selected_references_before_creating_a_vm(tmp_path, monkeypatch):
    folder = Path(__file__).resolve().parents[1] / "benchmarks/module-runtime"
    monkeypatch.syspath_prepend(str(folder))
    import modal_corpus

    monkeypatch.delenv("KIRI_CATALOGUE", raising=False)
    monkeypatch.setenv("KIRI_PILOT_REPEAT", "1")
    for name in ("normcap", "store"):
        path = tmp_path / "examples" / name
        path.mkdir(parents=True)
        (path / "source.json").write_text('{"commit":"changed"}')
    (tmp_path / "examples/normcap/commands.json").write_text('{"case":"normcap","commit":"changed","commands":[]}')
    assert modal_corpus.cases(tmp_path, "", 1, 2) == [("store", {"commit": "changed"})]
    with pytest.raises(ValueError, match="no pilot labels"):
        modal_corpus.cases(tmp_path, "normcap", 0, 1)
    monkeypatch.delenv("KIRI_PILOT_REPEAT")
    assert modal_corpus.cases(tmp_path, "normcap", 0, 1) == [("normcap", {"commit": "changed"})]


def test_pilot_selection_keeps_start_build_and_check_separate_from_current_numbers(monkeypatch):
    folder = Path(__file__).resolve().parents[1] / "benchmarks/module-runtime"
    monkeypatch.syspath_prepend(str(folder))
    references = runpy.run_path(str(folder / "selected_command.py"))["references"]
    _, starts = references("paperless-ngx", [21, 40], "starts", pilot=True)
    _, tests = references("paperless-ngx", [17, 28], pilot=True)
    _, builds = references("paperless-ngx", [18], "builds", pilot=True)
    assert starts[21]["argv"] == ["ng", "serve"]
    assert starts[40]["argv"][0] == "granian"
    assert tests[17]["argv"][:3] == ["pnpm", "exec", "playwright"]
    assert tests[28]["argv"][:2] == ["ng", "test"]
    assert builds[18]["argv"][:3] == ["pnpm", "run", "build"]
    with pytest.raises(ValueError, match="unknown pilot label"):
        references("paperless-ngx", [1], pilot=True)
    with pytest.raises(ValueError, match="declared command"):
        references("lldap", [31], "starts", pilot=True)


def test_selected_suite_requires_the_exact_pin_and_never_substitutes_a_workspace_run(tmp_path, monkeypatch):
    from daodan.core import dynamic
    from daodan.core.dynamic import rust

    folder = Path(__file__).resolve().parents[1] / "benchmarks/module-runtime"
    monkeypatch.syspath_prepend(str(folder))
    bench = runpy.run_path(str(folder / "selected_command.py"))
    references = bench["references"]
    monkeypatch.setitem(references.__globals__, "ROOT", tmp_path)
    sample = tmp_path / "examples" / "store"
    sample.mkdir(parents=True)
    suite = {"kind": "tests", "root": "cart", "runner": "cargo test", "argv": ["cargo", "test", "--lib"],
             "declared_in": "ci.yml:4", "grade": "dichiarato"}
    labels = {"case": "store", "commit": "pin", "commands": [suite, {**suite, "kind": "starts"},
                                                              {**suite, "grade": "proposto"}]}
    (sample / "commands.json").write_text(json.dumps(labels))
    pin = sample / "source.json"
    pin.write_text('{"commit":"changed"}')
    with pytest.raises(ValueError, match="exact checkout"):
        references("store", [1])
    pin.write_text('{"commit":"pin"}')
    for bad in (0, 2, 3, 4):
        with pytest.raises(ValueError):
            references("store", [bad])
    _, suites = references("store", [1])
    project = tmp_path / "checkout"
    (project / "cart/tests").mkdir(parents=True)
    (project / "cart/tests/items.rs").write_text("")
    given = {"units": [{"kind": "cargo-crate", "root": "cart"}],
             "workspace": [{"tool": "cargo", "root": ".", "members": ["cart"]}]}
    monkeypatch.setattr(dynamic, "_observe_tests", lambda *a: pytest.fail("unselected run"))
    measure = bench["measure"]
    planned = measure(project, tmp_path, given, rust, suites[1], False)
    assert planned == {"selected": 1, "matched": 1, "preselected": False, "workspace": ["."], "default": ["."]}
    missing = measure(project, tmp_path, given, rust, {**suite, "root": "other"}, True)
    assert missing["selected"] == 0 and "runs" not in missing


@pytest.mark.parametrize("runner, args", [("pytest", ["-q"]), ("unittest", ["discover"])])
def test_explicit_python_suite_uses_the_recorders_arguments_without_running_a_sibling(tmp_path, monkeypatch, runner, args):
    from daodan.core import dynamic
    from daodan.core.dynamic import python

    folder = Path(__file__).resolve().parents[1] / "benchmarks/module-runtime"
    monkeypatch.syspath_prepend(str(folder))
    measure = runpy.run_path(str(folder / "selected_command.py"))["measure"]
    project = tmp_path / "checkout"
    project.mkdir()
    (project / "pyproject.toml").write_text("[project]\nname = 'cedar'\n")
    suite = {"kind": "tests", "root": ".", "runner": runner, "argv": [runner, *args],
             "declared_in": "ci.yml:12", "grade": "dichiarato"}
    sibling = {**suite, "argv": [runner, "other"], "source": "ci"}
    record = {"units": [{"root": ".", "kind": "python-project"}], "tests": [sibling]}
    monkeypatch.setattr(dynamic, "_observe_tests", lambda *a: pytest.fail("selection probe must not execute"))
    result = measure(project, tmp_path, record, python, suite, False)
    assert result["selected"] == result["matched"] == 1 and result["preselected"] is False
    assert suite["argv"] == [runner, *args]


def test_isolated_launch_replaces_the_default_without_adding_tests(tmp_path, monkeypatch):
    from daodan.core.dynamic import app

    folder = Path(__file__).resolve().parents[1] / "benchmarks/module-runtime"
    monkeypatch.syspath_prepend(str(folder))
    launch = runpy.run_path(str(folder / "selected_command.py"))["launch"]
    reference = {"kind": "starts", "root": ".", "surface": "web", "port": 8000, "declared_in": "docs.md:14",
                 "grade": "dichiarato", "argv": ["cargo", "run", "--", "serve"]}
    given = {"starts": [{"root": ".", "runner": "cargo", "mode": "start", "argv": ["cargo", "run"],
                         "needs_build": False, "declared_in": "Cargo.toml"}],
             "tests": [{"root": ".", "runner": "cargo test", "argv": ["cargo", "test"], "declared_in": "ci.yml"}]}
    observed = []

    def observe(project, plan, target):
        observed.extend(plan["apps"])
        return {"state": "ran"}

    monkeypatch.setattr(app, "observe", observe)
    receipt = launch(tmp_path, tmp_path / "out", given, reference, False)
    assert receipt["matched"] == 1 and not receipt["preselected"] and not observed
    launch(tmp_path, tmp_path / "out", given, reference, True)
    [selected] = observed
    assert selected["argv"] == reference["argv"] and selected["verify"] == []

    suite = {"kind": "tests", "root": ".", "argv": ["cargo", "test", "--lib"], "declared_in": "docs.md:18"}
    launch(tmp_path, tmp_path / "out", given, reference, True, check=suite)
    [test] = observed[-1]["verify"]
    assert test["argv"] == suite["argv"] and test["path"] == suite["declared_in"]
    with pytest.raises(ValueError, match="same folder"):
        launch(tmp_path, tmp_path / "out", given, reference, True, check={**suite, "root": "other"})
    with pytest.raises(ValueError, match="temporary inputs"):
        launch(tmp_path, tmp_path / "out", given, reference, True, fresh=["APP_TOKEN"], check=suite)
    assert len(observed) == 2

    build = {"kind": "builds", "root": ".", "argv": ["cargo", "build", "--release"], "declared_in": "ci.yml:14"}
    sibling = {**build, "argv": ["cargo", "build"], "runner": "cargo"}
    given["builds"] = [sibling]
    launch(tmp_path, tmp_path / "out", given, reference, True, check=suite, build=build)
    selected = observed[-1]
    assert selected["build"]["argv"] == build["argv"] and selected["verify"][0]["argv"] == suite["argv"]
    assert given["builds"] == [sibling] and "built_by" not in reference
    with pytest.raises(ValueError, match="same folder"):
        launch(tmp_path, tmp_path / "out", given, reference, True, build={**build, "root": "other"})
    with pytest.raises(ValueError, match="temporary inputs"):
        launch(tmp_path, tmp_path / "out", given, reference, True, fresh=["APP_TOKEN"], build=build)

    original = app.plan

    def changed(*args, **kwargs):
        planned = original(*args, **kwargs)
        target = planned["apps"][0]
        if target.get("build"):
            target["build"] = sibling
        else:
            target["verify"][0]["argv"] = ["cargo", "test", "--all-features"]
        return planned

    monkeypatch.setattr(app, "plan", changed)
    with pytest.raises(ValueError, match="exactly the selected"):
        launch(tmp_path, tmp_path / "out", given, reference, True, check=suite)
    with pytest.raises(ValueError, match="exactly the selected build"):
        launch(tmp_path, tmp_path / "out", given, reference, True, build=build)
    assert len(observed) == 3


def test_missing_surface_uses_only_the_runners_default(tmp_path, monkeypatch):
    from daodan.core.dynamic import app

    folder = Path(__file__).resolve().parents[1] / "benchmarks/module-runtime"
    monkeypatch.syspath_prepend(str(folder))
    launch = runpy.run_path(str(folder / "selected_command.py"))["launch"]
    start = {"kind": "starts", "root": ".", "argv": ["python", "shop.py"], "declared_in": "docs.md:8"}
    result = launch(tmp_path, tmp_path / "out", {}, start, False)
    assert result["matched"] == 1 and result["fallback_surface"] == "web" and "surface" not in start
    original = app.plan

    def changed(*args, **kwargs):
        plan = original(*args, **kwargs)
        plan["apps"][0]["surface"] = "desktop"
        return plan

    monkeypatch.setattr(app, "plan", changed)
    monkeypatch.setattr(app, "observe", lambda *args: pytest.fail("wrong surface"))
    for reference in (start, {**start, "surface": "web"}):
        assert launch(tmp_path, tmp_path / "out", {}, reference, True)["matched"] == 0


def test_an_optional_uv_installation_belongs_to_the_selected_environment(tmp_path, monkeypatch):
    from daodan.core.dynamic import app

    folder = Path(__file__).resolve().parents[1] / "benchmarks/module-runtime"
    monkeypatch.syspath_prepend(str(folder))
    launch = runpy.run_path(str(folder / "selected_command.py"))["launch"]
    for owner, name in ((tmp_path, "serve"), (tmp_path / "tools", "lint")):
        (owner / "src").mkdir(parents=True)
        (owner / "pyproject.toml").write_text(f'[project.optional-dependencies]\n{name} = ["example"]\n')
        (owner / "uv.lock").write_text("version = 1\n")
    record = {"units": [{"kind": "python-project", "root": root} for root in (".", "tools")]}
    start = {"kind": "starts", "root": "src", "argv": ["python", "shop.py"], "declared_in": "docs.md:8"}
    plans = []

    def observe(project, plan, target):
        plans.append(plan)
        return {"state": "ran"}

    monkeypatch.setattr(app, "observe", observe)
    launch(tmp_path, tmp_path / "out", record, start, True)
    assert not plans[0]["beside"]["steps"]
    receipt = launch(tmp_path, tmp_path / "out", record, start, True, uv_extra="serve")
    assert receipt["uv_extra"] == "serve" and not receipt["preselected"]
    [install] = plans[1]["beside"]["steps"]
    assert install["cwd"] == "src"
    assert install["run"] == "uv sync --frozen --inexact --no-install-project --extra serve"
    assert plans[1]["apps"][0]["argv"] == start["argv"] and "ci_steps" not in record
    for extra in ("lint", "--all-extras", "serve && echo other", ""):
        with pytest.raises(ValueError):
            launch(tmp_path, tmp_path / "out", record, start, True, uv_extra=extra)
    with pytest.raises(ValueError, match="does not declare"):
        launch(tmp_path, tmp_path / "out", record, {**start, "root": "tools/src"}, True, uv_extra="serve")
    monkeypatch.setattr(app, "plan", lambda *args, **kwargs: {**plans[1], "beside": {"steps": []}})
    with pytest.raises(ValueError, match="retain"):
        launch(tmp_path, tmp_path / "out", record, start, True, uv_extra="serve")
    (tmp_path / "uv.lock").unlink()
    with pytest.raises(ValueError, match="uv lock"):
        launch(tmp_path, tmp_path / "out", record, start, True, uv_extra="serve")
    assert len(plans) == 2


@pytest.mark.parametrize("interrupt", [False, True])
@pytest.mark.parametrize("extra", [None, "serve"])
def test_temporary_launch_inputs_are_erased_and_cannot_reach_the_receipt(tmp_path, monkeypatch, interrupt, extra):
    from daodan.core import commands
    from daodan.core.dynamic import app

    folder = Path(__file__).resolve().parents[1] / "benchmarks/module-runtime"
    monkeypatch.syspath_prepend(str(folder))
    launch = runpy.run_path(str(folder / "selected_command.py"))["launch"]
    reference = {"kind": "starts", "root": ".", "surface": "web", "port": 8000, "declared_in": "docs.md:14",
                 "grade": "dichiarato", "argv": ["cargo", "run", "--", "serve"]}
    if extra:
        (tmp_path / "pyproject.toml").write_text('[project.optional-dependencies]\nserve = ["example"]\n')
        (tmp_path / "uv.lock").write_text("version = 1\n")
        reference["argv"] = ["python", "shop.py"]
    updates = []
    monkeypatch.setattr(commands, "set_env_values", lambda project, entries: updates.extend(entries))
    monkeypatch.setattr(commands, "env_values", lambda project: {commands.env_slot_key("starts", "."): updates[-1]["values"]})

    def observe(project, plan, target):
        secret = updates[0]["values"]["INPUT"]
        steps = plan["beside"]["steps"]
        assert bool(steps) == bool(extra)
        assert secret not in json.dumps(steps)
        if interrupt:
            raise RuntimeError("interrupted")
        return {"state": "ran", "cause": secret, "gaps": [{"kind": "blocked", "detail": secret}],
                "apps": [{"state": "ready", "stderr": secret, "probe": {"status": 200, "body": secret}}]}

    monkeypatch.setattr(app, "observe", observe)
    if interrupt:
        with pytest.raises(RuntimeError, match="interrupted"):
            launch(tmp_path, tmp_path / "out", {}, reference, True, fresh=["INPUT"], uv_extra=extra)
    else:
        result = launch(tmp_path, tmp_path / "out", {}, reference, True, fresh=["INPUT"], uv_extra=extra)
        assert result.get("uv_extra") == extra
        assert result["status"] == [200] and updates[0]["values"]["INPUT"] not in json.dumps(result)
    assert updates[1] == {"kind": "starts", "root": ".", "values": {"INPUT": None}}


def test_cargo_control_keeps_the_build_and_changes_only_the_runner(tmp_path, monkeypatch):
    from daodan.core.dynamic import rust

    folder = Path(__file__).resolve().parents[1] / "benchmarks/module-runtime"
    monkeypatch.syspath_prepend(str(folder))
    control = runpy.run_path(str(folder / "selected_command.py"))["cargo_control"]
    entry = {"root": ".", "argv": ["cargo", "test", "--workspace"]}
    plan = {"runs": [entry]}
    variable = rust.RUNNER_VARIABLE
    prepare, recorded, needs = rust.scripts(plan)

    def measure(project, target, record, observer, selected, execute):
        assert selected == entry and observer is rust and execute
        return observer.scripts(plan)

    monkeypatch.setitem(control.__globals__, "measure", measure)
    setup, plain, inputs = control(tmp_path, tmp_path / "out", {}, entry, "plain")
    assert rust.RUNNER_VARIABLE == variable
    assert setup == prepare and inputs == needs
    assert variable in recorded and variable not in plain
    assert plain == recorded.replace(variable, "DAODAN_UNUSED_CARGO_RUNNER")
    setup, parent, inputs = control(tmp_path, tmp_path / "out", {}, entry, "parent")
    assert setup == prepare and inputs == needs
    assert "--trace-children=yes" not in parent and "--trace-children=no" in parent
    assert parent == recorded.replace("--trace-children=yes", "--trace-children=no")
    assert rust.scripts(plan)[1] == recorded


def test_suite_environment_requires_the_pinned_job_and_records_only_counts(monkeypatch):
    from daodan.core import commands, dynamic

    folder = Path(__file__).resolve().parents[1] / "benchmarks/module-runtime"
    monkeypatch.syspath_prepend(str(folder))
    environment = runpy.run_path(str(folder / "selected_command.py"))["environment"]
    item = {"root": "shop", "runner": "tool", "declared_in": "ci.yml:42"}
    control = {"job": "ci.yml#jobs.shop", "values": {"PROFILE": "staging"}}
    service = {"declared_in": "ci.yml#jobs.shop.services.db", "job_env": control["values"]}
    record = {"services": [service]}
    choice = {}
    proof, slots = environment(record, item, choice, control, "inspect")
    assert proof == {"expected": 1, "offered": 1, "default": 0, "mode": "inspect"}
    assert not slots and not choice
    _, slots = environment(record, item, choice, control, "user")
    assert slots == {commands.env_slot_key("tests", "shop", "tool"): control["values"]}
    assert choice["env"] == {"PROFILE": dynamic.USER_ENV}
    _, slots = environment(record, item, choice, control, "ci")
    assert not slots and choice["env"] == {"PROFILE": "ci:ci.yml#jobs.shop"}
    for changed in ({"values": {"PROFILE": "another"}}, {"job": "ci.yml#jobs.other"}):
        with pytest.raises(ValueError, match="unavailable"):
            environment(record, item, {}, {**control, **changed}, "ci")


def test_limit_diagnostics_keep_only_known_causes_of_unanswered_calls():
    calls = [{"sent_chars": 1, "answered": False, "output_limit": cause}
             for cause in ("before_answer", "partial_json", "before_answer", "unspecified", "private", None)]
    calls.append({"sent_chars": 2, "answered": True, "output_limit": "partial_json"})
    usage = PILOT["usage"]({"gateway": {"profile": "janura-bench", "calls": calls}})
    assert usage == {"calls": 7, "answered": 1, "sent_chars": 8, "peak_module_chars": None,
                     "output_limits": {"before_answer": 2, "partial_json": 1, "unspecified": 1}}


def test_pilot_keeps_initial_and_final_observations_and_meters_an_unchanged_reply():
    call = {"answered": True, "sent_chars": 80, "attempts": 2, "prompt": "private"}
    gateway = {"profile": "janura-bench", "calls": [call, {"answered": False, "sent_chars": 30}]}
    before = {"root": ".", "state": "not_started", "tests": [{"path": "suite", "state": "failed", "log": "private"}]}
    after = {"root": ".", "state": "ready", "tests": [{"path": "suite", "state": "passed"}]}
    result = {"state": "ran", "goals": {"base": [], "added": [{"type": "start", "argv": ["private"]}]},
              "discovery": {"state": "ran", "gateway": gateway}, "apps": [after], "correction": "plan_unchanged",
              "rounds": [{"round": 0, "apps": [before]}, {"round": 1, "gateway": gateway, "apps": [after]},
                         {"round": 2, "gateway": gateway, "reports": {"api": "private"}}],
              "test_only": [{"runs": [{"state": "ran", "argv": ["private"], "processes": ["private"]}]}]}
    public = PILOT["project"]("example", "revision", result, assisted=True)
    assert "private" not in json.dumps(public)
    plan = public["planner"]
    assert plan["usage"] == {"calls": 2, "answered": 1, "sent_chars": 190, "peak_module_chars": None}
    first, corrected, unchanged = plan["rounds"]
    assert first["apps"][0]["state"] == "not_started" and "usage" not in first
    assert corrected["apps"] == public["apps"] == [after]
    assert corrected["usage"] == unchanged["usage"] == plan["usage"] and "apps" not in unchanged
    before["state"] = "ready"
    with pytest.raises(ValueError, match="failed or missing check"):
        PILOT["project"]("example", "revision", result, assisted=True)


def test_pilot_counts_followups_and_retries_in_the_same_module_round_and_keeps_private_fields_out():
    calls = [{"task": "runnable", "sent_chars": 200, "answered": True},
             {"module": "private", "round": 1, "sent_chars": 30, "answered": True, "attempts": 2},
             {"module": "private", "round": 1, "sent_chars": 50, "answered": False},
             {"module": "private", "round": 2, "sent_chars": 100, "answered": True},
             {"module": "other", "round": 1, "sent_chars": 70, "answered": True}]
    data = {"discovery": {"gateway": {"profile": "janura-bench", "calls": calls}},
            "state": "ran", "goals": {}, "apps": [{"probe": {"status": 200, "path": "/", "body": "private"}}]}
    public = PILOT["project"]("example", "revision", data, assisted=True)
    assert public["planner"]["usage"] == {"calls": 5, "answered": 4, "sent_chars": 480, "peak_module_chars": 110}
    assert public["apps"] == [{"probe": {"status": 200, "path": "/"}}]
    assert "private" not in json.dumps(public)
    del calls[3]["round"]
    assert PILOT["usage"](data["discovery"])["peak_module_chars"] is None
    calls[3]["round"] = 2
    del calls[3]["module"]
    assert PILOT["usage"](data["discovery"])["peak_module_chars"] is None
    calls[1]["attempts"] = False
    with pytest.raises(ValueError, match="invalid planner call measurements"):
        PILOT["usage"](data["discovery"])


def test_pilot_separates_a_failed_reader_from_an_empty_response_and_rejects_mixed_groups(tmp_path):
    row = {"state": "ran", "apps": [], "goals": {"base": []}, "planner_fallback": "failed",
           "discovery": {"state": "failed"}}
    plan = PILOT["project"]("example", "revision", row, assisted=True)["planner"]
    assert plan["fallback"] == "failed" and plan["usage"] is None
    assert PILOT["usage"]({"gateway": {"profile": "janura-bench", "calls": []}})["sent_chars"] == 0
    with pytest.raises(ValueError, match="endpoint"):
        PILOT["usage"]({"gateway": {"profile": "other", "calls": []}})
    paths = [tmp_path / "first", tmp_path / "second"]
    for repetition, path in enumerate(paths, 1):
        path.write_text(json.dumps({**PILOT["JANURA"], "projects": {}, "daodan": "same", "repetition": repetition}))
    with pytest.raises(ValueError, match="profile"):
        PILOT["evidence"](paths, assisted=True)
    with pytest.raises(ValueError, match="profile"):
        PILOT["evidence"](paths)


def shard(folder, projects, **settings):
    folder.mkdir(exist_ok=True)
    data = {"daodan": "same-build", "automatic_approvals": True, **settings, "projects": projects}
    (folder / "kiri-corpus-0.json").write_text(json.dumps(data), encoding="utf-8")


@pytest.fixture
def runs(tmp_path):
    for name in ("alpha", "beta"):
        folder = tmp_path / "examples" / name
        folder.mkdir(parents=True)
        (folder / "source.json").write_text(json.dumps({"commit": name}), encoding="utf-8")
        (folder / "commands.json").write_text('{"commands": []}', encoding="utf-8")
    first, second = tmp_path / "first", tmp_path / "second"
    shard(first, {"alpha": {"commit": "alpha", "state": "ran", "seconds": 2}})
    return first, second


def test_supplement_fills_missing_projects_and_counts_repeated_measurements_once(tmp_path, runs):
    first, second = runs
    shard(second, {"alpha": {"commit": "alpha", "state": "ran", "seconds": 5},
                   "beta": {"commit": "beta", "state": "ran", "seconds": 7}}, discovery=False)
    report = SUMMARY(tmp_path, first, tmp_path / "report", supplement=second)
    assert (report["attesi"], report["misurati"], report["mancanti"]) == (2, 2, [])
    assert report["presenti_in_entrambe_le_corse"] == ["alpha"]
    with (tmp_path / "report/kiri-corpus.csv").open(encoding="utf-8", newline="") as stream:
        assert [(r["progetto"], r["secondi"]) for r in csv.DictReader(stream)] == [("alpha", "2"), ("beta", "7")]


def test_a_module_that_started_with_a_test_not_passed_is_counted_apart_from_the_ready_ones(tmp_path, runs):
    first, _ = runs
    row = {"commit": "alpha", "state": "ran", "starts": [{"root": "."}],
           "apps": [{"state": "not_verified", "tests": [{"path": "package.json#scripts.test", "state": "failed"}]}]}
    shard(first, {"alpha": row})
    assert SUMMARY(tmp_path, first, tmp_path / "report", only="alpha")["esiti"] == {"avviato_non_verificato": 1}
    with (tmp_path / "report/kiri-corpus.csv").open(encoding="utf-8", newline="") as stream:
        [entry] = csv.DictReader(stream)
    assert (entry["esito"], entry["pronti"], entry["avviati_non_verificati"]) == ("avviato_non_verificato", "0", "1")


def test_the_report_says_the_memory_the_projects_containers_were_given(tmp_path, runs):
    first, _ = runs
    assert "memoria_gb" not in SUMMARY(tmp_path, first, tmp_path / "report")  # Daodan's own limit
    shard(first, {"alpha": {"commit": "alpha", "state": "ran", "seconds": 2}}, memory_gb=12)
    assert SUMMARY(tmp_path, first, tmp_path / "report")["memoria_gb"] == 12


@pytest.mark.parametrize("kind, said, passed", [
    (None, "", "1"), ("recorder_timeouts", "cargo test in .: 1 of its tests ran out of time", "1"),
    ("tests_failed", "cargo test in .: recorded run exited 0 with 1 reported test failures", "0"),
    ("tests_failed", "cargo test -p shop in .: recorded run exited 101 with 1 reported test failures", "1"),  # another run
    ("tests_failed", "cargo test in ./shop: recorded run exited 101 with 1 reported test failures", "1")])
def test_a_command_that_ends_well_passed_unless_the_observer_says_it_failed(tmp_path, runs, kind, said, passed):
    """A program that crashed, beside `|| true`, leaves no failed test in the counts."""
    first, _ = runs
    run = {"root": ".", "argv": ["cargo", "test"], "state": "ran", "exit_code": 0, "tests": {"passed": 3, "failed": 0}}
    suite = {"runs": [run], "gaps": [{"kind": kind, "path": ".", "detail": said}] if kind else []}
    shard(first, {"alpha": {"commit": "alpha", "state": "ran", "test_only": [suite]}})
    SUMMARY(tmp_path, first, tmp_path / "report", only="alpha")
    with (tmp_path / "report/kiri-corpus.csv").open(encoding="utf-8", newline="") as stream:
        [entry] = csv.DictReader(stream)
    assert (entry["comandi_test"], entry["test_passati"]) == ("1", passed)


def test_missing_folder_keeps_its_passed_suite_in_the_csv_without_claiming_recovery(tmp_path, runs, monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "benchmarks/module-runtime"))
    import correction

    first, _ = runs
    app = {"root": ".", "state": "not_started", "tests": [{"path": "Cargo.toml", "state": "passed"}]}
    observed = {"state": "ran", "commit": "alpha", "starts": [{"root": "."}], "apps": [app],
                "reports": {".": {"text": "start failed", "failed": "start"}}}
    row, _, history, ended = correction.correct(
        observed, {"output": {"revision": "a"}}, lambda *_: {"state": "ran", "output": {"revision": "b"}},
        lambda *_: {"state": "ran", "apps": []}, 1)
    shard(first, {"alpha": {**row, "rounds": history, "correction": ended}}, correct=1)
    SUMMARY(tmp_path, first, tmp_path / "report", only="alpha")
    with (tmp_path / "report/kiri-corpus.csv").open(encoding="utf-8", newline="") as stream:
        [entry] = csv.DictReader(stream)
    assert (entry["comandi_test"], entry["test_passati"]) == ("1", "1")
    assert (entry["pronti"], entry["fine_correzione"]) == ("0", "incomplete")


@pytest.mark.parametrize(("settings", "message"), [
    ({"daodan": "other-build"}, "different Daodan commits"),
    ({"automatic_approvals": False}, "different network approval policies"),
    ({"discovery": True}, "different command discovery modes"),
    ({"planner": "false"}, "invalid planner mode"),
    ({"memory_gb": 12}, "different memory"),
    ({"skills": "both"}, "different plans"),
])
def test_supplement_rejects_incompatible_measurements(tmp_path, runs, settings, message):
    first, second = runs
    shard(second, {"beta": {"commit": "beta", "state": "ran"}}, **settings)
    with pytest.raises(ValueError, match=message):
        SUMMARY(tmp_path, first, tmp_path / "report", supplement=second)


def test_planner_budget_is_per_project_module_and_round_and_includes_retries(tmp_path, runs):
    first, second = runs
    calls = [{"task": "runnable", "sent_chars": 1000}, {"module": "", "sent_chars": 65_000},
             {"module": "web", "sent_chars": 65_000, "attempts": 2},
             {"module": "web", "sent_chars": 5_000}, {"module": "web", "round": 2, "sent_chars": 65_000}]

    def measured(name):
        return {"commit": name, "state": "ran", "discovery": {"state": "ran", "output": {"modules": {}},
                "gateway": {"calls": [{"answered": False, **call} for call in calls]}}}

    shard(first, {"alpha": measured("alpha"), "beta": measured("beta")}, discovery=True, planner=True)
    report = SUMMARY(tmp_path, first, tmp_path / "report")
    assert report["max_caratteri_per_modulo_e_giro"] == 135_000
    calls[3]["sent_chars"] += 1
    shard(second, {"beta": measured("beta")}, discovery=True, planner=True)
    with pytest.raises(ValueError, match="beta: module 'web', round 1: 135001 characters exceed 135000"):
        SUMMARY(tmp_path, first, tmp_path / "report", supplement=second, partial=True)
    del calls[3]["module"]
    shard(second, {"beta": measured("beta")}, discovery=True, planner=True)
    with pytest.raises(ValueError, match="invalid planner call measurements"):
        SUMMARY(tmp_path, first, tmp_path / "report", supplement=second)


@pytest.mark.parametrize(("fallback", "coverage"), [
    ("failed", "solo_base_errore"), ("stale", "solo_base_revisione_diversa"), ("empty", "solo_base_piano_vuoto")
])
def test_native_verification_after_an_unusable_plan_is_visible_without_model_credit(tmp_path, runs, fallback, coverage):
    first, _ = runs
    model = {"state": "ran", "gateway": {"calls": [{"answered": True, "module": "web", "sent_chars": 200}]}}
    if fallback == "stale":
        model["output"] = {"modules": {"web": {"plan": [{"type": "start"}]}}}
    elif fallback == "failed":
        model.update(state="failed", gaps=[{"kind": "box_answer_malformed"}])
    else:
        model["output"] = {"modules": {"web": {"plan": []}}}
    row = {"commit": "alpha", "state": "ran", "starts": [{"root": "."}], "apps": [{"state": "ready"}],
           "discovery": model, "planner_fallback": fallback, "selected_proposals": []}
    shard(first, {"alpha": row}, discovery=True, planner=True)
    report = SUMMARY(tmp_path, first, tmp_path / "report", only="alpha")
    assert report["max_caratteri_per_modulo_e_giro"] == 200
    totals = report["rilevamento_llm"]
    assert totals[coverage] == 1 and totals["comandi_llm"] == 0
    assert "progetti_con_proposta_avviata" not in totals
    with (tmp_path / "report/kiri-corpus.csv").open(encoding="utf-8", newline="") as stream:
        [entry] = csv.DictReader(stream)
    assert entry["pronti"] == "1" and entry["avvii_llm"] == "0" and entry["completezza_llm"] == coverage
    if fallback == "failed":
        assert entry["errori_llm"] == "box_answer_malformed"


def test_planner_cannot_mix_model_profiles_or_run_without_discovery(tmp_path, runs):
    first, second = runs
    shard(second, {}, discovery=False, planner=True)
    with pytest.raises(ValueError, match="different planner modes"):
        SUMMARY(tmp_path, first, tmp_path / "report", supplement=second)
    shard(first, {}, discovery=False, planner=True)
    with pytest.raises(ValueError, match="requires command discovery"):
        SUMMARY(tmp_path, first, tmp_path / "report")
    shard(first, {}, discovery=True, planner=True, endpoint="small")
    shard(second, {}, discovery=True, planner=True, endpoint="large")
    with pytest.raises(ValueError, match="different planner endpoints"):
        SUMMARY(tmp_path, first, tmp_path / "report", supplement=second)


def test_unchanged_correction_costs_its_own_round_and_cannot_hide_a_retry(tmp_path, runs):
    first, _ = runs
    initial = {"module": "web", "sent_chars": 120_000, "answered": True}
    retry = {"module": "web", "sent_chars": 66_000, "attempts": 2, "answered": True}
    turn = {"round": 1, "calls": 1, "gateway": {"calls": [retry]}}
    row = {"commit": "alpha", "state": "ran", "rounds": [{"round": 0}, turn], "correction": "plan_unchanged",
           "discovery": {"state": "ran", "output": {"modules": {}}, "gateway": {"calls": [initial]}}}

    def report():
        shard(first, {"alpha": row}, discovery=True, planner=True, correct=3, skills="both")
        return SUMMARY(tmp_path, first, tmp_path / "report", only="alpha")

    result = report()
    assert result["skills"] == "both" and result["correct"] == 3
    assert result["max_caratteri_per_modulo_e_giro"] == 132_000
    retry["sent_chars"] = 68_000
    with pytest.raises(ValueError, match="correction 1.*exceed"):
        report()
    del turn["gateway"]
    with pytest.raises(ValueError, match="missing correction"):
        report()


def test_report_distinguishes_partial_responses_and_keeps_historical_call_counts_unknown(tmp_path, runs):
    first, _ = runs
    error = {"kind": "box_engine_failed", "detail": "remote request did not finish in time"}
    model = {"state": "ran", "output": {"commands": []}, "gaps": [error, error]}
    shard(first, {"alpha": {"commit": "alpha", "state": "ran", "discovery": model},
                  "beta": {"commit": "beta", "state": "ran", "discovery":
                           {**model, "gateway": {"calls": [{"answered": True, "attempts": 2},
                                                          {"answered": False, "attempts": 2}]}}}})
    result = SUMMARY(tmp_path, first, tmp_path / "report")
    assert result["rilevamento_llm"]["progetti_con_risposte_parziali"] == 2
    with (tmp_path / "report/kiri-corpus.csv").open(encoding="utf-8") as stream:
        old, new = csv.DictReader(stream)
    assert old["completezza_llm"] == "parziale" and old["errori_llm"] == error["detail"]
    assert (old["chiamate_llm"], old["risposte_llm"]) == ("", "")
    assert (new["chiamate_llm"], new["risposte_llm"]) == ("2", "1")
    assert (old["retry_llm"], old["risposte_dopo_retry"]) == ("", "")
    assert (new["retry_llm"], new["risposte_dopo_retry"]) == ("2", "1")
    assert result["rilevamento_llm"]["risposte_dopo_retry"] == 1
    assert result["rilevamento_llm"]["progetti_con_chiamate_misurate"] == 1
    assert result["rilevamento_llm"]["chiamate_llm"] == 2
    assert result["rilevamento_llm"]["risposte_llm"] == 1
    assert result["progetti_per_errore_llm"] == {error["detail"]: 2}


def test_reader_budget_is_partial_when_some_answers_were_kept(tmp_path, runs):
    first, _ = runs
    gap = {"kind": "inference_budget_exhausted", "detail": "the command reader reached its time budget"}
    shard(first, {"alpha": {"commit": "alpha", "state": "ran", "discovery":
                            {"state": "ran", "gaps": [gap], "output": {"commands": []}}}}, discovery=True)
    result = SUMMARY(tmp_path, first, tmp_path / "report", partial=True)
    assert result["rilevamento_llm"]["progetti_con_risposte_parziali"] == 1
    assert result["progetti_per_errore_llm"] == {"inference_budget_exhausted": 1}


def test_the_report_counts_kept_commands_uncited_ones_and_an_unreachable_gateway_apart(tmp_path, runs):
    first, _ = runs
    command = {"kind": "tests", "root": ".", "argv": ["cargo", "test"]}
    uncited = {"kind": "box_commands_dropped", "detail": "commands[1] (tests cargo test): 'Cargo.toml' does not hold 'line 1'"}
    no_argv = {"kind": "box_commands_dropped", "detail": "commands[2] (starts ): no argv"}
    down = {"kind": "box_engine_failed", "detail": "the provider could not be reached (connection failed), twice"}
    shard(first, {"alpha": {"commit": "alpha", "state": "ran", "discovery":
                            {"state": "ran", "output": {"commands": [command]}, "gaps": [uncited, no_argv]}},
                  "beta": {"commit": "beta", "state": "ran", "discovery":
                           {"state": "failed", "output": None, "gaps": [down],
                            "gateway": {"calls": [{"answered": False, "attempts": 2}],
                                        "unreachable": "the provider could not be reached (connection failed)"}}}})
    result = SUMMARY(tmp_path, first, tmp_path / "report")
    with (tmp_path / "report/kiri-corpus.csv").open(encoding="utf-8") as stream:
        alpha, beta = csv.DictReader(stream)
    assert (alpha["comandi_llm"], alpha["citazioni_scartate"], alpha["gateway_irraggiungibile"]) == ("1", "1", "")
    assert (beta["comandi_llm"], beta["citazioni_scartate"]) == ("0", "0")
    assert beta["gateway_irraggiungibile"].startswith("the provider could not be reached")
    measured = result["rilevamento_llm"]
    assert (measured["comandi_llm"], measured["citazioni_scartate"], measured["progetti_gateway_irraggiungibile"]) == (1, 1, 1)


def test_wide_kiri_workers_are_independent_of_the_model_request_limit():
    plan = runpy.run_path(str(Path(__file__).resolve().parents[1] / "benchmarks/module-runtime/plan.py"))["plan"]
    assert plan(238, discovery=True, wide=True, bounded_reader=True) == (8, 30, 4)
    assert plan(4, discovery=True, wide=True, bounded_reader=True) == (4, 1, 4)
    assert plan(238, discovery=False, wide=True, bounded_reader=True) == (40, 6, 256)
    assert plan(238, discovery=True, wide=True, bounded_reader=False) == (40, 1, 1)


def test_a_catalogue_of_two_folders_reads_each_case_where_it_is_and_refuses_a_name_in_both(tmp_path, runs, monkeypatch):
    first, _ = runs
    gui = tmp_path / "benchmarks/gui-python/cases/gamma"
    gui.mkdir(parents=True)
    (gui / "source.json").write_text(json.dumps({"commit": "gamma"}), encoding="utf-8")
    (gui / "commands.json").write_text('{"commands": [{"kind": "starts", "root": ".", "argv": ["gamma"]}]}',
                                       encoding="utf-8")
    shard(first, {"gamma": {"commit": "gamma", "state": "ran", "seconds": 3, "starts": [], "apps": []}})
    monkeypatch.setenv("KIRI_CATALOGUE", "examples benchmarks/gui-python/cases")
    report = SUMMARY(tmp_path, first, tmp_path / "report", "alpha,gamma", partial=True)
    assert (report["attesi"], report["misurati"], report["mancanti"]) == (2, 1, ["alpha"])
    assert report["esiti"]["avvio_non_rilevato"] == 1  # gamma's start, read in its own folder
    (tmp_path / "benchmarks/gui-python/cases/alpha").mkdir()
    (tmp_path / "benchmarks/gui-python/cases/alpha/source.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="alpha is in two folders"):
        SUMMARY(tmp_path, first, tmp_path / "report")


def test_a_pilot_group_asks_the_model_only_outside_the_base_plan_and_a_wrong_name_stops_the_launch():
    environment = runpy.run_path(str(Path(__file__).resolve().parents[1] / "benchmarks/module-runtime/pilot.py"))["environment"]
    base = environment("base-2", "both", "3", 5)
    assert (base["KIRI_CORPUS_LLM"], base["KIRI_PLANNER"], base["KIRI_SKILLS"], base["KIRI_CORRECT"]) == ("0", "0", "off", "0")
    assert (base["KIRI_PILOT_REPEAT"], base["KIRI_CORPUS_ENDPOINT"], base["KIRI_READERS"]) == ("2", "base", "1")
    large = environment("27b-3", "both", "3", 5)
    assert large["KIRI_CORPUS_ENDPOINT"] == "openrouter-qwen-27b" and large["KIRI_READERS"] == "5"
    assert (large["KIRI_CORPUS_LLM"], large["KIRI_PLANNER"], large["KIRI_SKILLS"], large["KIRI_CORRECT"]) == ("1", "1", "both", "3")
    with pytest.raises(ValueError, match="a group is one of"):
        environment("27b-4", "both", "3", 5)


def test_a_corpus_launch_runs_every_shard_and_the_report_and_the_planner_alone_asks_correction_rounds(tmp_path, monkeypatch):
    corpus = runpy.run_path(str(Path(__file__).resolve().parents[1] / "benchmarks/module-runtime/corpus.py"))
    environment, launch = corpus["environment"], corpus["launch"]
    planned = environment(False, True, {})
    assert (planned["KIRI_CORPUS_LLM"], planned["KIRI_PLANNER"], planned["KIRI_CORRECT"]) == ("1", "1", "3")
    assert environment(False, True, {"KIRI_CORRECT": "1"})["KIRI_CORRECT"] == "1"
    base = environment(False, False, {"KIRI_CORRECT": "3", "KIRI_MEMORY_GB": "4"})
    assert (base["KIRI_CORPUS_LLM"], base["KIRI_PLANNER"], base["KIRI_CORRECT"], base["KIRI_MEMORY_GB"]) == ("0", "0", "0", "4")
    calls = []

    def run(argv, **_):
        calls.append(argv)
        return SimpleNamespace(returncode=1 if "--shard" in argv and argv[argv.index("--shard") + 1] == "1" else 0)

    monkeypatch.setattr(subprocess, "run", run)
    assert launch(tmp_path / "run", "alpha,beta", 3, 2, 2, {}) == 1  # one shard failed: the run is incomplete
    shards = sorted(argv[argv.index("--shard") + 1:] for argv in calls if "--shard" in argv)
    assert shards == [[str(index), "--shards", "3", "--parallel", "2", "--out", str(tmp_path / f"run/kiri-corpus-{index}.json")]
                      for index in range(3)]
    assert calls[-1][1].endswith("summarize.py") and calls[-1][2:] == [
        "--inputs", str(tmp_path / "run"), "--out", str(tmp_path / "run"), "--only", "alpha,beta"]
