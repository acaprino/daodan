"""Independent Mercury commands with synthetic replies for the pre-map."""
import json

from daodan.core import premap
from daodan.core.entry_points import flow_entries
from daodan.core.premap import mercury_ci, mercury_ci_files, mercury_yarn, npm_tests, renovate
from test_security_sources import record

WORKFLOW = ".github/workflows/test.yml"
READERS = (mercury_ci_files, mercury_ci, mercury_yarn, renovate)


def reply(text, code=0):
    return [{"returncode": code, "stdout": text, "stderr": "", "root": "/work"}]


def workflow_reply(doc):
    return reply(f"{WORKFLOW}\n{json.dumps(doc)}\n")


def test_workflow_only_uses_the_bundled_command_and_keeps_each_ref(tmp_path):
    doc = {"on": "push", "jobs": {
        "reuse": {"uses": "org/workflows/.github/workflows/test.yml@main"},
        "linux": {"steps": [{"uses": "actions/checkout@v4"}, {"uses": "https://github.com/actions/checkout@v4"},
                            {"uses": "actions/checkout@v5"}, {"uses": "./.github/actions/local"},
                            {"uses": "org/computed@${{ matrix.ref }}"}, {"uses": "docker://alpine:3"}]}}}
    seen = []

    def run(commands):
        [command] = commands
        seen.append(command["tool"])
        return workflow_reply(doc)

    _, facts = record(tmp_path, {WORKFLOW: doc}, READERS, run)
    assert seen == ["mercury"]
    assert {(p["name"], p["version"]) for p in facts["packages"]} == {
        ("org/workflows/.github/workflows/test.yml", "main"), ("actions/checkout", "v4"), ("actions/checkout", "v5")}
    assert [row["event"] for row in facts["workflow_triggers"]] == ["push"]
    assert all(row["sources"] == [premap.label(mercury_ci)] for row in facts["packages"])


def test_failed_report_does_not_hide_ci_or_yarn_refusals(tmp_path):
    steps = [{"uses": "oven-sh/setup-bun@v2", "with": {"bun-version": "1.2.3"}},
             {"uses": "pnpm/action-setup@v4", "with": {"version": 10}}]
    doc = {"on": "push", "jobs": {"verify": {"steps": steps}}}
    seen = []

    def run(commands, refused=()):
        [command] = commands
        seen.append(command["tool"])
        if command["tool"] == "renovate":
            assert [r["file"] for r in refused] == ["yarn.lock"]
            return reply("", 1)
        if command["argv"][2] == mercury_ci.EACH:
            return workflow_reply(doc)
        return reply(json.dumps({"yarn.lock": {"descriptors": ["outside@file:../outside"], "origins": []}}))

    files = {WORKFLOW: doc, "package.json": {"name": "example"}, "yarn.lock": "# yarn lockfile v1\n"}
    _, facts = record(tmp_path, files, READERS, run)
    assert seen == ["mercury", "mercury", "renovate"]
    assert {(row["tool"], row["version"]) for row in facts["toolchains"]} == {("bun", "1.2.3"), ("pnpm", "10")}
    assert {(gap["kind"], gap["source"]) for gap in facts["gaps"]} >= {
        ("local_dependency_refused", premap.label(mercury_yarn)), ("model_failed", premap.label(renovate))}


def test_only_workflow_failures_affect_trigger_coverage(tmp_path):
    _, facts = record(tmp_path, {WORKFLOW: "on: push\n", "package.json": {}, "yarn.lock": ""}, READERS)
    _, gaps = flow_entries.from_premap(facts, None)
    assert [(gap["source"], gap["kind"]) for gap in gaps if gap["kind"] == "model_not_run"] == [
        (premap.label(mercury_ci), "model_not_run")]


def test_scripts_and_unsupported_ci_are_available_even_without_a_container(tmp_path):
    files = {"package.json": {"scripts": {"pretest": "docker compose up -d db", "test": "jest"}},
             "Jenkinsfile": "pipeline {}\n"}
    _, facts = record(tmp_path, files, (npm_tests, *READERS))
    assert [row["argv"] for row in facts["compose"]] == [["docker", "compose", "up", "-d", "db"]]
    assert [gap["path"] for gap in facts["gaps"] if gap["kind"] == "ci_not_read"] == ["Jenkinsfile"]


def test_a_malformed_answer_does_not_erase_a_readable_workflow():
    text = '.github/workflows/bad.yml\n{\n.github/workflows/good.yml\n{"on":"push"}\n'
    facts, gaps = mercury_ci._workflows(reply(text)[0], lambda _: None)
    assert [row["event"] for row in facts["workflow_triggers"]] == ["push"]
    assert [(g["kind"], g["path"]) for g in gaps] == [("model_failed", ".github/workflows/bad.yml")]


def test_legacy_report_cannot_add_workflow_packages_but_keeps_composite_actions(tmp_path):
    report = {"repositories": {"local": {"packageFiles": {"github-actions": [
        {"packageFile": path, "deps": [{"depName": "org/action", "currentValue": "v1"}]}
        for path in (WORKFLOW, "action.yml")]}}}}
    _, facts = record(tmp_path, {WORKFLOW: "on: push\n", "action.yml": "runs: {}\n"}, (renovate,),
                      lambda commands: reply(json.dumps(report)))
    assert [p["declared_in"] for p in facts["packages"]] == ["action.yml"]


def test_bundled_parsers_reproduce_both_historical_replies(tmp_path, mercury_package):
    """Run only the pinned readers on synthetic lockfile and YAML data. Keep historical captures intact."""
    import os
    from pathlib import Path
    import shutil
    import subprocess
    import pytest
    from tests.fixtures.premap.recording import answers

    if os.name == "nt" or not all(shutil.which(exe) for exe in ("node", "sh")):
        pytest.skip("Offline parser parity requires Node and a POSIX shell")
    root = Path(__file__).parent / "fixtures/premap"
    projects = json.loads((root / "projects.json").read_text(encoding="utf-8"))
    for case, reader in (("enry_files", mercury_ci), ("local_deps", mercury_yarn)):
        table = answers(case)
        [current] = [json.loads(k) for k in table if json.loads(k)["tool"] == "mercury"]
        expected = table[json.dumps(current, sort_keys=True)]
        folder = tmp_path / case
        folder.mkdir()
        for rel, text in projects[case].items():
            if rel.endswith("yarn.lock") or mercury_ci_files.ci_file(rel):
                (folder / rel).parent.mkdir(exist_ok=True, parents=True)
                (folder / rel).write_text(text, encoding="utf-8")
        script = mercury_ci.EACH if reader is mercury_ci else mercury_yarn.YARN_LOCKS
        ran = subprocess.run(["sh", "-c", script.replace("/tmp/daodan-", f"{tmp_path}/daodan-"),
                              *current["argv"][3:]], cwd=folder, capture_output=True, text=True, timeout=60,
                             env={"PATH": os.environ["PATH"], "DAODAN_MERCURY": str(mercury_package)})
        assert ran.returncode == expected["returncode"] == 0, ran.stderr
        if reader is mercury_ci:
            assert ran.stdout.splitlines() == expected["stdout"].splitlines()
        else:
            assert json.loads(ran.stdout) == json.loads(expected["stdout"])


def test_yarn_uses_only_requested_paths_and_reports_a_missing_lock(tmp_path):
    files = {"package.json": {}, "yarn.lock": "", "app/package.json": {}, "app/yarn.lock": ""}
    data = {"app/yarn.lock": {"descriptors": ["dep@file:../../outside"], "origins": []},
            "other/yarn.lock": {"descriptors": ["dep@file:../../unknown"], "origins": []}}
    _, facts = record(tmp_path, files, (mercury_yarn,), lambda commands: reply(json.dumps(data)))
    assert {(g["kind"], g["path"]) for g in facts["gaps"]} >= {
        ("model_failed", "yarn.lock"), ("local_dependency_refused", "app")}
    assert not any(g["path"] == "other" for g in facts["gaps"])


def test_failed_sourcehut_command_reports_the_root_manifest(tmp_path):
    _, facts = record(tmp_path, {".build.yml": "image: ubuntu/lts\n"}, READERS, lambda commands: reply("", 1))
    assert [(g["source"], g["path"]) for g in facts["gaps"] if g["kind"] == "model_failed"] == [
        (premap.label(mercury_ci), ".build.yml")]


def test_legacy_failure_only_affects_triggers_in_maps_before_the_split():
    old = premap.label(renovate)
    failed = {"kind": "source_failed", "source": old, "detail": "report unavailable"}
    report = {"declared_entries": [], "gaps": [failed], "sources": [{"source": old, "state": "failed"}]}
    assert failed in flow_entries.from_premap(report, None)[1]
    report["sources"].append({"source": premap.label(mercury_ci), "state": "ran"})
    assert failed not in flow_entries.from_premap(report, None)[1]


def test_full_map_merges_scanner_and_ci_by_action_ref(real_stack, tmp_path):
    from daodan.core import stack_recognition

    doc = {"on": "push", "jobs": {"verify": {"runs-on": "ubuntu-latest", "steps": [
        {"uses": "org/check@v1"}, {"uses": "org/check@v2"}, {"uses": "https://github.com/org/check@v1"}]}}}
    manifest, _ = record(tmp_path, {WORKFLOW: doc}, ())
    stack = stack_recognition.ensure(manifest)
    facts = premap.write(manifest, sources=(mercury_ci, premap.stack_packages),
                         runner=lambda commands: workflow_reply(doc))
    packages = facts["packages"]
    assert sorted((p["name"], p["version"]) for p in packages) == [("org/check", "v1"), ("org/check", "v2")]
    assert all(p["sources"] == [premap.label(mercury_ci), "stack-analyser@" + stack["package_source"]]
               and not p.get("conflicts") for p in packages)
