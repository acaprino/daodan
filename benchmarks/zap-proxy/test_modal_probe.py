"""Replay the verdict on the two synthetic Z0 measurements. No network, browser or JVM."""
import json

import pytest

import modal_probe as probe


def measurement(name):
    return json.loads(probe.REFERENCE.with_name(name).read_text(encoding="utf-8"))


def test_vm_matches_reference_even_if_alert_order_changes():
    row = measurement("z0-vm.json")
    assert row["runtime"] == "vm" and row["block_network"] is True
    assert row["candidate"] == "crossplatform"
    assert row["passed"] is True and len(row["pairs"]) == 10
    row["pairs"].reverse()
    verdict = probe.har_verdict(row)
    assert verdict == {"passed": True, "failed_checks": [], "missing_pairs": [], "extra_pairs": []}
    probe.finish({**row, **verdict}, "", har=True, exit_code=0)


@pytest.mark.parametrize("change", ["missing", "extra", "substitution", "replay"])
def test_failed_check_still_writes_measurements_and_exits_one(change, tmp_path):
    row = measurement("z0-vm.json")
    missing = [probe.APP + "/error", "90022"]  # outside the two seed rules
    extra = [probe.APP + "/error", "99999"]
    if change in ("missing", "substitution"):
        row["pairs"].remove(missing)
    if change in ("extra", "substitution"):
        row["pairs"].append(extra)
    if change == "replay":
        row["replay"] = ["/seed"]

    row.update(probe.har_verdict(row))
    out = tmp_path / "measurement.json"
    with pytest.raises(SystemExit) as stopped:
        probe.finish(row, str(out), har=True, exit_code=0)
    assert stopped.value.code == 1
    saved = json.loads(out.read_text(encoding="utf-8"))
    assert saved["state"] == "ran" and saved["passed"] is False
    assert saved["failed_checks"] == (["no_replay"] if change == "replay" else ["pairs"])
    assert saved["missing_pairs"] == ([missing] if change in ("missing", "substitution") else [])
    assert saved["extra_pairs"] == ([extra] if change in ("extra", "substitution") else [])


def test_core_reports_missing_importer_after_successful_capture():
    row = measurement("z0-core.json")
    assert row["runtime"] == "vm" and row["block_network"] is True
    assert row["candidate"] == "core" and row["digest"] == "sha256:" + probe.SHA256["core"]
    assert row["version"]["json"]["version"] == probe.ZAP_VERSION
    assert row["playwright"] == probe.PLAYWRIGHT and row["chrome"] == probe.CHROME
    assert row["state"] == "ran" and row["passed"] is False
    assert row["import"]["status"] == 400 and row["import"]["json"]["code"] == "no_implementor"
    assert row["all_types"] == row["site_tree"] == row["pairs"] == []
    assert row["history_types"] == {url: [] for url in probe.HAR_URLS}
    assert row["failed_checks"] == probe.har_verdict(row)["failed_checks"] == ["import", "history", "pairs"]
    with pytest.raises(SystemExit) as stopped:
        probe.finish(row, "", har=True, exit_code=0)
    assert stopped.value.code == 1


@pytest.mark.parametrize(("field", "value", "check"), [
    ("digest", "sha256:" + probe.SHA256["core"], "version"),
    ("version", {"status": 200, "json": {"version": "0.0.0"}}, "version"),
    ("har_removed", False, "har_removed"),
    ("empty_readings", 1, "queue"),
    ("queue_left", 1, "queue"),
    ("scan_seconds", probe.SCAN + 1, "queue"),
    ("start_seconds", probe.READY + 1, "startup"),
    ("all_types", [0, 15, 15], "history"),
    ("recorded", [*probe.HAR_URLS, probe.APP + "/other"], "capture"),
    ("import", {"status": 400, "json": {"Result": "OK"}}, "import"),
])
def test_pairs_alone_are_insufficient(field, value, check):
    row = measurement("z0-vm.json")
    row[field] = value
    assert probe.har_verdict(row)["failed_checks"] == [check]


def test_launcher_rejects_missing_verdict_and_process_failure_but_keeps_proxy_mode():
    with pytest.raises(SystemExit):
        probe.finish({"state": "ran"}, "", har=True, exit_code=0)
    with pytest.raises(SystemExit):
        probe.finish({"state": "ran", "passed": True}, "", har=True, exit_code=1)
    probe.finish({"state": "ran"}, "", har=False, exit_code=0)


def test_reference_cannot_be_overwritten(tmp_path, monkeypatch):
    reference = tmp_path / "reference.json"
    reference.write_text("original", encoding="utf-8")
    monkeypatch.setattr(probe, "REFERENCE", reference)
    with pytest.raises(SystemExit, match="preserve the HAR reference"):
        probe.finish({}, str(reference), har=True, exit_code=0)
    assert reference.read_text(encoding="utf-8") == "original"
