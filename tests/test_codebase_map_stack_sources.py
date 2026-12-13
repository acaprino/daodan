"""The rule of the sources in `technologies.derive`: a scan replaces the signs of the stack step's sources it ran and keeps
the others, each with the scan it comes from, while its file exists (`technologies.merge`).

The recogniser is replaced by a function that answers `found`, `checkers`, `gaps` and `ran` written by hand; each scan
runs it again (its record beside the snapshot is removed first).

    python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_stack_sources.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))

from daodan.core import stack_recognition  # noqa: E402
from daodan.core import stack_analyser  # noqa: E402
from daodan.core import technologies  # noqa: E402
from test_codebase_map_stack_recognition import snapshot_of  # noqa: E402

FILES = {"api/requirements.txt": "fastapi\nredis\n", "web/package.json": '{"name": "web"}\n'}


def sign(path, value="x", source="stack-analyser", line=1, kind="package", strength="declared"):
    return {"sign": kind, "value": value, "path": path, "line": line, "strength": strength, "source": source}


def entry(ident, *signs):
    return {"id": ident, "name": ident, "kind": "project", "category": "framework", "type": "altro", "site": None,
            "mark": None, "source": "registry", "signs": list(signs)}


def answer(found=(), ran=(), gaps=(), checkers=({"checker": "stack-analyser", "state": "ran"},)):
    return {"found": list(found), "checkers": list(checkers), "gaps": list(gaps), "ran": list(ran)}


@pytest.fixture
def manifest(tmp_path):
    return snapshot_of(tmp_path, FILES)


@pytest.fixture
def scan(manifest, monkeypatch):
    """`scan(number, answer)`: the stack step of the pre-map `scan-<number>`, the recogniser answering `answer`."""
    def run(number, recognized):
        monkeypatch.setattr(stack_recognition, "run", lambda *args, **kwargs: recognized)
        stack_recognition.path(manifest).unlink(missing_ok=True)
        facts = {"packages": [], "excluded": [{"path": f"skipped-{number}/", "why": "test"}],
                 "inputs_digest": f"scan-{number}"}
        return technologies.ensure(manifest, facts=facts)
    return run


def signs_of(record, ident):
    return [(s["source"], s["path"], s["line"], s["scan"]) for e in record["technologies"] if e["id"] == ident
            for s in e["signs"]]


def test_a_scan_replaces_legacy_registry_host_signs(scan):
    scan(1, answer([entry("fastapi", sign("web/package.json", "fastapi", "registry_hosts"),
                          sign("api/requirements.txt", "fastapi"))], ran=["stack-analyser"]))
    record = scan(2, answer([entry("fastapi", sign("api/requirements.txt", "fastapi", line=2))], ran=["stack-analyser"]))
    assert signs_of(record, "fastapi") == [("stack-analyser", "api/requirements.txt", 2, "scan-2")]
    assert not record["gaps"]


def test_a_sign_of_a_source_the_step_no_longer_has_is_not_kept(scan):
    """The pre-map's sources gave the tool their declarations before `find_modules` came after it: their signs go."""
    scan(1, answer([entry("fastapi", sign("web/package.json", "fastapi", "renovate@41"))], ran=["renovate"]))
    record = scan(2, answer(ran=["stack-analyser"]))
    assert record["technologies"] == [] and not any(g["kind"] == "signs_kept" for g in record["gaps"])


def test_a_source_that_ran_replaces_its_signs(scan):
    scan(1, answer([entry("fastapi", sign("api/requirements.txt", "fastapi")),
                    entry("redis", sign("api/requirements.txt", "redis", line=2))], ran=["stack-analyser"]))
    record = scan(2, answer([entry("fastapi", sign("api/requirements.txt", "fastapi"))], ran=["stack-analyser"]))
    assert [e["id"] for e in record["technologies"]] == ["fastapi"]
    assert signs_of(record, "fastapi") == [("stack-analyser", "api/requirements.txt", 1, "scan-2")]
    assert not any(g["kind"] == "signs_kept" for g in record["gaps"])


def test_a_kept_host_retains_provenance_only_for_the_same_scanner_inputs(scan, monkeypatch):
    source = f"stack-analyser@{stack_analyser.VERSION}"
    site = sign("web/package.json", "api.telegram.org", source, kind="host", strength="mentioned")
    scan(1, answer([entry("telegram", site)], ran=["stack-analyser"]))
    kept = scan(2, answer(checkers=[]))
    assert kept["mentioned"][0]["signs"] == [{**site, "scan": "scan-1"}]
    assert kept["technologies"] == []
    monkeypatch.setattr(stack_analyser, "SHA256", "9" * 64)
    assert scan(3, answer(checkers=[]))["mentioned"] == []


@pytest.mark.parametrize("tamper", [False, True])
def test_new_working_run_can_only_inherit_verified_history(tmp_path, scan, tamper):
    from daodan.core import snapshot
    site = sign("web/package.json", "api.telegram.org", stack_recognition.HOST_SOURCE,
                kind="host", strength="mentioned")
    previous = scan(1, answer([entry("telegram", site)], ran=["stack-analyser"]))
    published, working = tmp_path / "published", tmp_path / "working"
    for run in (published, working):
        (run / "snapshot").mkdir(parents=True)
    source = published / "snapshot" / technologies.FILE
    stack_recognition.publish_record(source, previous)
    if tamper:
        source.write_text(json.dumps({**previous, "extra": "canary"}))
    snapshot._working_state(published, working, {})
    record = stack_recognition.verified_record(working / "snapshot" / technologies.FILE, technologies.SCHEMA)
    if tamper:
        assert not record
    else:
        assert record["mentioned"][0]["signs"] == [{**site, "scan": "scan-1"}]
        assert Path(record["manifest"]).parent == working / "snapshot"


def test_a_modified_attribution_cannot_inject_or_retain_a_host_on_failure(scan, manifest):
    site = sign("web/package.json", "api.telegram.org", stack_recognition.HOST_SOURCE,
                kind="host", strength="mentioned")
    previous = scan(1, answer([entry("telegram", site)], ran=["stack-analyser"]))
    unrelated = manifest.parent / "outside.json"
    unrelated.write_text("{}", encoding="utf-8")
    previous["mentioned"][0]["signs"][0].update(path=str(unrelated), scan=["canary"])
    technologies.path(manifest).write_text(json.dumps(previous), encoding="utf-8")
    assert technologies._read(manifest, previous["inputs_digest"]) is None
    assert scan(2, answer(checkers=[]))["mentioned"] == []


def test_a_kept_sign_leaves_with_its_file(scan, manifest):
    scan(1, answer([entry("redis", sign("web/package.json", "redis"))], ran=["stack-analyser"]))
    assert signs_of(scan(2, answer(checkers=[])), "redis") == [("stack-analyser", "web/package.json", 1, "scan-1")]
    (manifest.parents[1] / "app/web/package.json").unlink()
    record = scan(3, answer(checkers=[]))
    assert record["technologies"] == [] and not any(g["kind"] == "signs_kept" for g in record["gaps"])


def test_without_the_tool_the_previous_signs_stay_and_a_gap_says_why(scan):
    scan(1, answer([entry("fastapi", sign("api/requirements.txt", "fastapi"))], ran=["stack-analyser"]))
    failed = {"checker": "stack-analyser", "state": "failed", "reason": "no Node"}
    cause = {"kind": "checker_failed", "checker": "stack-analyser", "detail": "no Node"}
    record = scan(2, answer(ran=[], gaps=[cause], checkers=[failed]))
    assert signs_of(record, "fastapi") == [("stack-analyser", "api/requirements.txt", 1, "scan-1")]
    assert cause in record["gaps"] and failed in record["checkers"]
    assert {"kind": "signs_kept", "sources": ["stack-analyser"], "scans": ["scan-1"]} in record["gaps"]


def test_a_record_of_the_old_shape_keeps_nothing(scan, manifest):
    old = {"sign": "package", "value": "redis", "path": "api/requirements.txt", "line": 1, "strength": "declared"}
    manifest.with_name(technologies.FILE).write_text(json.dumps({
        "schema": technologies.SCHEMA, "technologies": [{"id": "redis", "name": "Redis", "signs": [old]}],
        "mentioned": [{"id": "stripe", "name": "Stripe", "signs": [{**old, "strength": "mentioned"}]}]}), encoding="utf-8")
    record = scan(1, answer(ran=["stack-analyser"]))
    assert record["technologies"] == [] and record["mentioned"] == []
    assert not any(g["kind"] == "signs_kept" for g in record["gaps"])


def test_a_new_release_makes_the_record_stale(scan, manifest, monkeypatch):
    scan(1, answer([entry("fastapi", sign("api/requirements.txt", "fastapi"))], ran=["stack-analyser"]))
    facts = {"packages": [], "excluded": [{"path": "skipped-1/", "why": "test"}], "inputs_digest": "scan-1"}
    assert technologies.state(manifest, facts=facts) == "fresh"
    assert technologies.state(manifest, facts={**facts, "inputs_digest": "a different scan"}) == "stale"
    monkeypatch.setattr(stack_analyser, "VERSION", "9.9.9-daodan.1")
    assert technologies.state(manifest, facts=facts) == "stale"
    monkeypatch.undo()
    monkeypatch.setattr(stack_analyser, "SHA256", "0" * 64)
    assert technologies.state(manifest, facts=facts) == "stale"


def test_a_stack_record_derived_again_makes_the_record_stale(scan, manifest):
    """The record follows the stack step's: what the tool says now replaces what it said, even with the same facts."""
    scan(1, answer([entry("fastapi", sign("web/package.json", "fastapi"))], ran=["stack-analyser"]))
    facts = {"packages": [], "excluded": [{"path": "skipped-1/", "why": "test"}], "inputs_digest": "scan-1"}
    assert technologies.state(manifest, facts=facts) == "fresh"
    stack_recognition.path(manifest).unlink()
    assert technologies.state(manifest, facts=facts) == "stale"


def test_a_record_the_tool_failed_for_is_stale_once_this_process_remembers_no_failure(scan, manifest, monkeypatch):
    """Node installed or the network back since: a later process runs the tool again. The process that remembers the
    failure (`stack_analyser._failed`) does not."""
    failed = {"checker": "stack-analyser", "state": "failed", "reason": "no Node"}
    cause = {"kind": "checker_failed", "checker": "stack-analyser", "detail": "no Node"}
    scan(1, answer(ran=[], gaps=[cause], checkers=[failed]))
    facts = {"packages": [], "excluded": [{"path": "skipped-1/", "why": "test"}], "inputs_digest": "scan-1"}
    monkeypatch.setattr(stack_recognition, "_derived", set())  # a later process
    monkeypatch.setattr(stack_analyser, "_failed", {})
    assert technologies.state(manifest, facts=facts) == "stale"
    monkeypatch.setattr(stack_analyser, "_failed", {"cli": RuntimeError("no network")})
    assert technologies.state(manifest, facts=facts) == "fresh"


def test_a_failure_that_is_not_an_install_is_derived_once_per_process(scan, manifest, monkeypatch):
    """A timeout or an exit with an error is not remembered as an install is: the record this process derived for the
    same inputs stays fresh in it, and a later process derives it once again."""
    failed = {"checker": "stack-analyser", "state": "failed", "reason": "no answer within 300 s"}
    cause = {"kind": "checker_failed", "checker": "stack-analyser", "detail": "no answer within 300 s"}
    monkeypatch.setattr(stack_analyser, "_failed", {})
    scan(1, answer(ran=[], gaps=[cause], checkers=[failed]))
    facts = {"packages": [], "excluded": [{"path": "skipped-1/", "why": "test"}], "inputs_digest": "scan-1"}
    assert technologies.state(manifest, facts=facts) == "fresh"
    runs = []
    monkeypatch.setattr(stack_recognition, "run", lambda *args, **kwargs: runs.append(1) or answer())
    technologies.ensure(manifest, facts=facts)
    assert runs == []
    monkeypatch.setattr(stack_recognition, "_derived", set())  # a later process
    assert technologies.state(manifest, facts=facts) == "stale"


def test_a_kept_sign_leaves_when_the_premap_leaves_its_file_out(scan, manifest, monkeypatch):
    scan(1, answer([entry("redis", sign("api/requirements.txt", "redis"))], ran=["stack-analyser"]))
    monkeypatch.setattr(stack_recognition, "run", lambda *args, **kwargs: answer(checkers=[]))
    stack_recognition.path(manifest).unlink()
    record = technologies.ensure(manifest, facts={"packages": [], "inputs_digest": "scan-2",
                                                  "excluded": [{"path": "api/", "why": "generated"}]})
    assert record["technologies"] == [] and not any(g["kind"] == "signs_kept" for g in record["gaps"])


def test_two_hosts_of_the_same_service_on_one_line_are_two_sites():
    a, b = [sign("api.py", host, kind="host", strength="mentioned")
            for host in ("api.opsgenie.com", "api.eu.opsgenie.com")]
    assert technologies.sites([a, b, a]) == [b, a]


def test_reading_the_state_writes_no_premap(scan, manifest):
    """`state` is a read: with a pre-map that is not fresh (here one a pass is writing, unreadable) the record is stale,
    and the pre-map is left to the pass that writes it, never rewritten by a reader-only scan."""
    scan(1, answer(ran=["stack-analyser"]))
    written = technologies.premap.path(manifest)
    written.write_text("{}", encoding="utf-8")
    assert technologies.state(manifest) == "stale"
    assert written.read_text(encoding="utf-8") == "{}"


def test_a_site_is_a_line_of_a_file_and_the_tool_s_reading_of_a_declared_file_is_not_another():
    """The release reads a file by itself (no line, the name as written) and is given the pre-map's declaration of it
    (its line, the name as the pre-map keeps it): one site, whatever the spelling (`Sentry_SDK`, `sentry-sdk`; an image
    with or without its registry). Two packages of a technology in one file are two sites, by their lines, or, when
    only the release read the file, by their names."""
    def values(*signs):
        return [(s["path"], s["line"], s["value"]) for s in technologies.sites(list(signs))]

    assert values(sign("requirements.txt", "Sentry_SDK", line=None),
                  sign("requirements.txt", "sentry-sdk", "requirements@1", line=2)) == [
        ("requirements.txt", 2, "sentry-sdk")]
    assert values(sign("compose.yaml", "docker.io/library/postgres", line=None),
                  sign("compose.yaml", "postgres", "modules.py@1", line=3)) == [("compose.yaml", 3, "postgres")]
    assert values(sign("package.json", "@sentry/node", line=None), sign("package.json", "@sentry/react", line=None)) == [
        ("package.json", None, "@sentry/node"), ("package.json", None, "@sentry/react")]
    assert values(sign("package.json", "@sentry/node", line=None), sign("package.json", "@sentry/node", "npm@1", line=4),
                  sign("package.json", "@sentry/react", "npm@1", line=5)) == [
        ("package.json", 4, "@sentry/node"), ("package.json", 5, "@sentry/react")]


def test_missing_bundled_parser_retries_on_a_new_scan_not_on_every_read(manifest, monkeypatch):
    calls = []

    def scanner(*args, **kwargs):
        calls.append(1)
        return {"childs": [], "evidence": [], "mentions": [], "hostGaps": [{"path": "web/package.json", "reason": "parser"}]}

    monkeypatch.setattr(stack_analyser, "run", scanner)
    first = stack_recognition.ensure(manifest)
    assert first["gaps"][0]["reason"] == "parser"
    assert stack_recognition.ensure(manifest) == first
    assert len(calls) == 1
    stack_recognition.ensure(manifest, retry_failed=True)
    assert len(calls) == 2
