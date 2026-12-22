"""D07.4. Compare the saved runs to D07.1, without starting a project."""
import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent / "module-runtime"


def test_original_command_numbers_still_identify_the_same_targets():
    """Reference refreshes may add commands. The numbered pilot targets must keep their meaning."""
    def numbered(lines):
        return {tuple(row.values()) for row in csv.DictReader(lines, delimiter="\t") if row["command"] != "-"}

    current = subprocess.check_output([sys.executable, "-I", "-B", str(PILOT / "pilot_targets.py")],
                                      encoding="utf-8", timeout=30)
    with (PILOT / "pilot-targets.tsv").open(encoding="utf-8") as table:
        original = numbered(table)
    assert original
    assert original <= numbered(current.splitlines())


def observations(name):
    with (PILOT / "pilot-targets.tsv").open(encoding="utf-8") as table:
        pins = {row["case"]: row["commit"] for row in csv.DictReader(table, delimiter="\t")}
    rows = [json.loads(line) for line in (HERE / "results" / f"pilot-{name}.jsonl").read_bytes().splitlines()]
    assert len(rows) == len(pins) == 5
    assert {row["case"]: row["commit"] for row in rows} == pins
    assert len({row["daodan"] for row in rows}) == 1
    apps = {(row["case"], app["root"], app["declared_in"]): app for row in rows for app in row["apps"]}
    assert len(apps) == sum(len(row["apps"]) for row in rows)
    ready = {key for key, app in apps.items() if app["state"] == "ready"}
    passed = {(key, test["path"]) for key, app in apps.items()
              for test in app.get("tests", []) if test["state"] == "passed" and test["exit"] == 0}
    suites = {(row["case"], run["root"], run["runner"], run["tests"]["passed"])
              for row in rows for observer in row["other_tests"] for run in observer["runs"]
              if run.get("exit_code") == 0 and run.get("tests", {}).get("passed") and not run["tests"]["failed"]}
    return apps, ready, passed, suites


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
