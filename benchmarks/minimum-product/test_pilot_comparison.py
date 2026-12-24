"""D07.4. Compare the saved runs to D07.1, without starting a project."""
import csv
from collections import Counter
import json
from statistics import median
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "module-runtime"


def test_original_pilot_labels_still_identify_the_same_targets():
    """Compare the complete frozen set, including the three separate build selections."""
    current = subprocess.check_output([sys.executable, "-I", "-B", str(PILOT / "pilot_targets.py"), "--resolve"],
                                      encoding="utf-8", timeout=30)
    rows = list(csv.DictReader(current.splitlines(), delimiter="\t"))
    with (PILOT / "pilot-targets.tsv").open(encoding="utf-8") as table:
        original = [row for row in csv.DictReader(table, delimiter="\t") if row["command"] != "-"]
    assert len(rows) == len(original) == 104
    assert sum(row["kind"] == "builds" for row in original) == 3
    assert len({(row["case"], row["position"]) for row in rows}) == len(rows)
    assert {(r["case"], r["commit"], r["command"]) for r in rows} == {
        (r["case"], r["commit"], r["command"]) for r in original}
    for row in original:
        assert row["program"] == (json.loads(row["argv"]) or ["-"])[0]


def test_pilot_resolves_by_invocation_and_interface_after_reordering(monkeypatch):
    monkeypatch.syspath_prepend(str(PILOT))
    import pilot_targets

    start = {"kind": "starts", "root": "web", "unit": "shop", "declared_in": "tasks.json:7",
             "grade": "dichiarato", "argv": ["serve", "shop"], "surface": "web", "port": 8000, "interface": "Cart"}
    label = {"kind": "starts", "root": "web", "module": "shop", "source": "tasks.json:7", "command": "1",
             "grade": "dichiarato", "argv": '["serve","shop"]', "surface": "web", "port": "-", "interface": "Cart"}
    monkeypatch.setattr(pilot_targets, "frozen", lambda case, pin: [label])

    def resolve(*commands):
        return pilot_targets.resolve("shop", "pin", {"case": "shop", "commit": "pin", "commands": commands})

    admin = {**start, "interface": "Admin"}
    assert resolve(admin, start) == {1: 2}
    assert resolve(start, admin) == {1: 1}
    with pytest.raises(ValueError, match="different case or revision"):
        pilot_targets.resolve("shop", "pin", {"case": "shop", "commit": "other", "commands": [start]})
    with pytest.raises(ValueError, match="found 0"):
        resolve(admin)
    with pytest.raises(ValueError, match="found 2"):
        resolve(start, start)
    for key, changed in (("argv", ["serve", "cart"]), ("declared_in", "tasks.json:8"), ("unit", "other"),
                         ("root", "api"), ("grade", "proposto"), ("kind", "tests"), ("surface", "desktop")):
        with pytest.raises(ValueError, match="found 0"):
            resolve(admin, {**start, key: changed})
    label["port"] = "8000"
    with pytest.raises(ValueError, match="found 0"):
        resolve({**start, "port": 8001})
    monkeypatch.setattr(pilot_targets, "frozen", lambda case, pin: [label, {**label, "command": "2"}])
    with pytest.raises(ValueError, match="reused"):
        resolve(start)


def records(name):
    with (PILOT / "pilot-targets.tsv").open(encoding="utf-8") as table:
        pins = {row["case"]: row["commit"] for row in csv.DictReader(table, delimiter="\t")}
    rows = [json.loads(line) for line in (HERE / "results" / f"pilot-{name}.jsonl").read_bytes().splitlines()]
    assert len(rows) == len(pins) == 5
    assert {row["case"]: row["commit"] for row in rows} == pins
    assert len({row["daodan"] for row in rows}) == 1
    return rows


def observations(name):
    rows = records(name)
    apps = {(row["case"], app["root"], app["declared_in"]): app for row in rows for app in row["apps"]}
    assert len(apps) == sum(len(row["apps"]) for row in rows)
    ready = {key for key, app in apps.items() if app["state"] == "ready"}
    passed = {(key, test["path"]) for key, app in apps.items()
              for test in app.get("tests", []) if test["state"] == "passed" and test["exit"] == 0}
    suites = {(row["case"], run["root"], run["runner"], run["tests"]["passed"])
              for row in rows for observer in row["other_tests"] for run in observer["runs"]
              if run.get("exit_code") == 0 and run.get("tests", {}).get("passed") and not run["tests"]["failed"]}
    return apps, ready, passed, suites


def outcomes(apps):
    return Counter((a["root"], a["declared_in"], a["state"], a.get("probe", {}).get("status"),
                    tuple((t["path"], t["state"], t.get("exit")) for t in a.get("tests", []))) for a in apps)


def standalone(data):
    # Standalone suites run once, regardless of how many starts get another attempt.
    return [(run["root"], run["runner"], run["exit_code"], run.get("tests"))
            for observer in data["other_tests"] for run in observer["runs"]]


def test_three_pairs_preserve_observations_and_separate_fallbacks_from_model_answers():
    limits = Counter()
    base_seconds, initial_seconds, final_seconds = [], [], []
    fallbacks, calls, answers, peaks = [], 0, 0, []
    for repeat in range(1, 4):
        base, assisted = (records(f"2026-12-23-{arm}-{repeat}") for arm in ("base", "janura"))
        assert {r["repetition"] for r in base + assisted} == {repeat}
        assert {r["daodan"][:9] for r in base + assisted} == {"703b03b39"}
        assert sum("recovery" in r for r in base + assisted) == (4 if repeat == 3 else 0)
        prior = {r["case"]: r for r in base}
        for row in assisted:
            old = prior[row["case"]]
            plan = row["planner"]
            assert "argv" not in json.dumps(row)
            assert [{k: v for k, v in t.items() if k != "argv"} for t in old["planned"]] == row["planned"]
            expected = outcomes(old["apps"])
            assert outcomes(row["apps"]) == expected
            if plan["rounds"]:
                assert outcomes(plan["rounds"][0]["apps"]) == expected
            assert standalone(row) == standalone(old)
            for usage in [plan["usage"], *(t["usage"] for t in plan["rounds"] if t["round"])]:
                calls += usage["calls"]
                answers += usage["answered"]
                stages = usage.get("output_limits", {})
                assert usage["calls"] == usage["answered"] + sum(stages.values())
                limits.update(stages)
                if usage["calls"]:
                    peaks.append(usage["peak_module_chars"])
        fallbacks.append(sum(bool(r["planner"]["fallback"]) for r in assisted))
        base_seconds.append(sum(r["kiri_seconds"] for r in base))
        final_seconds.append(sum(r["kiri_seconds"] for r in assisted))
        initial_seconds.append(final_seconds[-1] - sum(
            r["planner"].get("correction_execution_seconds", 0) for r in assisted))

    assert fallbacks == [3, 4, 3]
    assert (answers, calls, max(peaks)) == (31, 59, 69337)
    assert limits == {"before_answer": 23, "partial_json": 5}
    assert [round(median(times) / 60, 2) for times in (base_seconds, initial_seconds, final_seconds)] == [
        47.44, 44.62, 49.08]


def test_an_unanswered_correction_runs_no_revision_and_keeps_the_initial_evidence():
    path = HERE / "results" / "pilot-2026-12-23-correction.jsonl"
    rows = [json.loads(line) for line in path.read_bytes().splitlines()]
    base = {row["case"]: row for row in records("2026-12-23-base-1")}
    assert [r["case"] for r in rows] == ["alacritty", "lldap"]
    assert {r["daodan"][:9] for r in rows} == {"0351a80d6"}
    for row in rows:
        old, plan = base[row["case"]], row["planner"]
        assert row["commit"] == old["commit"] and row["state"] == "ran" and not plan["fallback"]
        assert "argv" not in json.dumps(row)
        assert outcomes(row["apps"]) == outcomes(plan["rounds"][0]["apps"]) == outcomes(old["apps"])
        assert standalone(row) == standalone(old)
    alacritty, lldap = (r["planner"] for r in rows)
    assert alacritty["end"] == "not_needed" and len(alacritty["rounds"]) == 1
    assert rows[0]["apps"][0]["controls"] == 0 and lldap["end"] == "inference_failed"
    _, correction = lldap["rounds"]
    assert "apps" not in correction and "seconds" not in correction
    assert correction["usage"]["output_limits"] == {"before_answer": 2}
    assert lldap["usage"]["output_limits"] == {"before_answer": 2}
    meters = [alacritty["usage"], lldap["usage"], correction["usage"]]
    assert [(m["answered"], m["calls"]) for m in meters] == [(3, 3), (6, 8), (0, 2)]
    assert sum(m["sent_chars"] for m in meters) == 392300
    assert round(sum(r["kiri_seconds"] for r in rows), 1) == 1113.6


def test_reverse_output_trial_keeps_the_pins_and_counts_only_one_new_invocation():
    def trial(suffix):
        path = HERE / "results" / f"pilot-2026-12-22-output{suffix}.jsonl"
        return [json.loads(row) for row in path.read_bytes().splitlines()]

    forward, reverse = trial(""), trial("-reverse")
    assert len(reverse) == len(forward) == 5
    counts = {16384: Counter(), 32768: Counter()}
    matches = set()
    for before, after in zip(forward, reverse, strict=True):
        assert all(before[k] == after[k] for k in ("project", "commit", "module"))
        assert [row["max_output"] for row in after["results"]] == [32768, 16384]
        assert len({row["calls"][0]["sent_chars"] for row in before["results"] + after["results"]}) == 1
        assert after["lost"] == 0
        for result in after["results"]:
            assert len(result["commands"]) == result["declared"]
            for command in result["commands"]:
                assert set(command) == {"type", "origin", "references"}
                counts[result["max_output"]][command["origin"]] += 1
                for number in command["references"]:
                    matches.add((after["project"], number, command["origin"], result["max_output"]))
    assert counts == {16384: {"base": 2, "found": 1}, 32768: {"base": 5, "found": 2, "new": 1}}
    assert matches == {("normcap", 2, "new", 32768), ("lldap", 3, "found", 32768), ("lldap", 3, "found", 16384)}


def test_retention_controls_count_an_actual_loss_and_keep_missing_pairs_out():
    def controls(order):
        path = HERE / "results" / f"pilot-2026-12-23-control-{order}.jsonl"
        return [json.loads(line) for line in path.read_bytes().splitlines()]

    first, second = controls("fwd"), controls("reverse")
    assert [row["project"] for row in first] == ["koa", "requests"]
    assert [row["project"] for row in second] == ["koa"]
    assert all(first[0][k] == second[0][k] for k in ("module", "commit", "daodan"))
    assert {r["calls"][0]["sent_chars"] for row in (first[0], second[0]) for r in row["results"]} == {35921}
    assert [[r["max_output"] for r in row["results"]] for row in (first[0], second[0])] == [
        [16384, 32768], [32768, 16384]]
    assert [[r["declared"] for r in row["results"]] for row in first + second] == [[0, 1], [1, 1], [0, 1]]
    assert [row["lost"] for row in first + second] == [0, 0, 1]
    assert all(command["origin"] == "base" for row in first + second
               for result in row["results"] for command in result["commands"])


@pytest.mark.parametrize("repeat", ["2026-12-22-modal", "2026-12-22-wsl", "2026-12-22-evening"])
def test_one_more_http_response_with_no_lost_ready_module_or_passing_suite(repeat):
    ui = ("paperless-ngx", "src-ui", "src-ui/package.json#scripts.start")
    web = ("healthchecks", ".", "docker/docker-compose.yml#services.web")
    apps, ready, passed, suites = observations(repeat)
    for baseline in ("base", "2026-12-22-base"):
        prior, old_ready, old_passed, old_suites = observations(baseline)
        assert prior[ui]["state"] == "not_started"
        assert old_ready <= ready
        assert old_passed <= passed
        assert old_suites <= suites
        assert web in old_ready
        assert (ui, "src-ui/angular.json#projects.paperless-ui.targets.test") in old_passed
        if baseline == "2026-12-22-base":
            assert ("alacritty", ".", "cargo test", 267) in old_suites
            assert ("alacritty", "alacritty", "alacritty/src/main.rs") in old_ready

    # An HTTP response proves a start while the failed browser suite still blocks verification.
    assert apps[web]["probe"]["status"] == 400
    assert apps[ui]["probe"] == {"path": "/", "status": 200}
    assert apps[ui]["port"] == 4200
    assert apps[ui]["state"] == "not_verified"
    assert any(t["state"] == "failed" and t["path"].endswith("#scripts.e2e") for t in apps[ui]["tests"])


@pytest.mark.parametrize("arm", ["base", "janura"])
def test_automatic_recheck_keeps_the_same_starts_and_suites_after_the_fixes(arm):
    before = {row["case"]: row for row in records(f"2026-12-23-{arm}-1")}
    after = records(f"2026-12-23-recheck-{arm}")
    assert {row["daodan"][:9] for row in after} == {"da98aa101"}
    for row in after:
        old = before[row["case"]]
        assert row["state"] == "ran"
        assert row["planned"] == old["planned"]
        assert outcomes(row["apps"]) == outcomes(old["apps"])
        assert standalone(row) == standalone(old)

    # A passive window receipt can be an empty object when the window has no dialog.
    windows = [(row["case"], app) for row in after for app in row["apps"] if "window" in app]
    assert sorted(case for case, _ in windows) == ["alacritty", "normcap"]
    assert all(not app.get("explored") for _, app in windows)
    replies = {(row["case"], app["root"]): (app["probe"]["status"], app["state"])
               for row in after for app in row["apps"] if "probe" in app}
    assert replies == {("healthchecks", "."): (400, "ready"),
                       ("paperless-ngx", "src-ui"): (200, "not_verified")}


def test_recheck_counts_only_executed_corrections_and_keeps_the_failed_requests():
    rows = records("2026-12-23-recheck-janura")
    assert all("argv" not in json.dumps(row) for row in rows)
    assisted = [row for row in rows if not row["planner"]["fallback"]]
    assert [row["case"] for row in assisted] == ["lldap"]
    plan = assisted[0]["planner"]
    initial, first, second, last = plan["rounds"]
    assert outcomes(initial["apps"]) == outcomes(assisted[0]["apps"])
    for turn in (first, second):
        assert [app["state"] for app in turn["apps"] if app["root"] == "server"] == ["not_started"]
    assert plan["end"] == "inference_failed" and "apps" not in last
    usage = [row["planner"]["usage"] for row in rows] + [turn["usage"] for turn in (first, second, last)]
    assert sum(m["answered"] for m in usage) == 14
    assert sum(m["calls"] for m in usage) == 26
    assert sum(m.get("output_limits", {}).get("before_answer", 0) for m in usage) == 12


def test_active_desktop_recheck_keeps_the_press_in_its_own_visit():
    panel = json.loads((HERE / "results" / "pilot-2026-12-23-recheck-desktop.json").read_bytes())
    assert panel["explore"] and panel["verify"] and not panel["planner"]
    pins = {row["case"]: row for row in records("2026-12-23-recheck-base")}
    projects = panel["projects"]
    for name, result in projects.items():
        assert panel["base_commit"] == pins[name]["daodan"]
        assert result["commit"] == pins[name]["commit"]
    (terminal,) = projects["alacritty"]["apps"]
    (capture,) = projects["normcap"]["apps"]
    assert terminal["window"] and terminal["controls"] == 0 and not terminal.get("explored")
    assert capture["window"] and capture["state"] == "not_verified"
    assert capture["explored"]["pressed"] == projects["normcap"]["presses_with_links"] == 1


@pytest.mark.parametrize("arm", ["base", "janura"])
def test_catalogue_replay_distinguishes_suite_gains_from_the_change_of_ready_service(arm):
    ui = ("paperless-ngx", "src-ui", "src-ui/package.json#scripts.start")
    web = ("healthchecks", ".", "docker/docker-compose.yml#services.web")
    old, old_ready, old_checks, old_suites = observations(f"2026-12-23-recheck-{arm}")
    apps, ready, checks, suites = observations(f"2026-12-23-catalogue-{arm}")
    assert ready - old_ready == {ui}
    assert old_ready - ready == {web}
    assert apps[ui]["probe"] == old[ui]["probe"] == {"path": "/", "status": 200}
    assert apps[web]["probe"] == old[web]["probe"] == {"path": "/", "status": 400}
    assert apps[web]["state"] == "not_verified"
    assert [t["state"] for t in apps[web]["tests"]] == ["not_run"]
    assert old_checks <= checks and old_suites <= suites
    assert checks - old_checks == {(ui, "src-ui/package.json#scripts.e2e")}
    assert suites - old_suites == {("alacritty", ".", "cargo test", 132)}

    rows = {r["case"]: r for r in records(f"2026-12-23-catalogue-{arm}")}
    assert {r["daodan"][:9] for r in rows.values()} == {"a0b26b36f"}
    assert all(r["state"] == "ran" for r in rows.values())
    assert standalone(rows["healthchecks"]) == [(".", "django test", 127, None)]
    if arm == "base":
        terminal = ["cargo", "test", "-p", "alacritty_terminal", "--no-default-features"]
        runs = [r for obs in rows["alacritty"]["other_tests"] for r in obs["runs"]]
        assert [r["tests"] for r in runs if r["argv"] == terminal] == [{"passed": 132, "failed": 0}]
    else:
        assert all("argv" not in json.dumps(r) for r in rows.values())
        assert {name for name, r in rows.items() if not r["planner"]["fallback"]} == {"lldap"}
        plan = rows["lldap"]["planner"]
        initial, first, second = plan["rounds"]
        assert plan["end"] == "same_failure"
        for turn in (initial, first, second):
            assert [a["state"] for a in turn["apps"] if a["root"] == "server"] == ["not_started"]
        meters = [r["planner"]["usage"] for r in rows.values()] + [first["usage"], second["usage"]]
        assert (sum(m["answered"] for m in meters), sum(m["calls"] for m in meters)) == (12, 23)


def test_a_server_gets_past_its_usage_with_the_word_of_its_service():
    """The starts a systemd service declares, against the bare ones of the same programs a day before."""
    old, old_ready, old_checks, old_suites = observations("2026-12-23-catalogue-base")
    apps, ready, checks, suites = observations("2026-12-24-base")
    assert {row["daodan"][:9] for row in records("2026-12-24-base")} == {"6b2966fe0"}
    worded = {key: app for key, app in apps.items() if key[2].endswith(".service")}
    assert worded
    for (case, root, _), app in worded.items():
        assert [prior["exit"] for key, prior in old.items() if key[:2] == (case, root)] == [2]  # its usage
        assert app["exit"] == 1  # it asks for its secret
    assert old_ready <= ready and old_checks <= checks

    # The suite that is gone belongs to a project with no start from a service.
    lost = old_suites - suites
    assert lost == {("alacritty", ".", "cargo test", 132)}
    assert not {key[0] for key in lost} & {key[0] for key in worded}


def test_an_image_build_has_no_download_refused_any_more():
    before, after = ({row["case"]: row for row in records(name)}
                     for name in ("2026-12-23-catalogue-base", "2026-12-24-base"))
    stopped = {case for case, row in before.items() if {"host_denied", "image_build_failed"} <= set(row["gaps"])}
    assert stopped
    for case in stopped:  # the build still fails, and the proxy refused it nothing
        assert "host_denied" not in after[case]["gaps"] and "image_build_failed" in after[case]["gaps"]
    # The backend's suite ran and failed. On the Python the recorder now takes it no longer starts.
    assert [standalone(rows["paperless-ngx"]) for rows in (before, after)] == [
        [(".", "pytest", 1, None)], [(".", "pytest", 4, None)]]
