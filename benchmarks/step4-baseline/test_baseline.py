"""The rules of `baseline.py` on made-up records: no network, no build, no project. The last test is the capture itself in
Daodan's container, one test per case, and waits for DAODAN_STEP4_BASELINE_SMOKE (`windows-containers.yml` sets it).

    python -B -m pytest benchmarks/step4-baseline/test_baseline.py -q
"""
from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import shutil
import sqlite3
import sys
import types

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import baseline  # noqa: E402

CORPUS, SHARDS = baseline.real_references.cases(), 32
SMOKE = "DAODAN_STEP4_BASELINE_SMOKE"
CASE = CORPUS[0]
SOURCE = baseline.read(baseline.REPO / "examples" / CASE / "source.json")


def unit(ident: str, root: str, *, starts: bool = False, **more) -> dict:
    return {"id": ident, "unit": ident, "root": root, "manifest": f"{root}/package.json", "provenance": "build",
            "kind": "npm-package", "ecosystems": ["npm"], "languages": ["typescript"], "source_files": 3, "frameworks": [],
            "surfaces": [], "declared_starts_count": int(starts), "entries_or_images_count": 0, "command_nodes_count": 1,
            "uses": [], "used_by": [], "has_tool_start": starts, **more}


def start(root: str, *argv: str, surface: str | None = None) -> dict:
    return {"root": root, "mode": "start", "surface": surface, "declared_in": f"{root}/package.json#scripts.start", "line": 7,
            "command": baseline._command(argv), "argv_sha256": baseline._argv_digest(argv), "image": False, "service": None}


def stack(ident: str, *technologies: str, libraries: tuple[str, ...] = ()) -> dict:
    return {"id": ident, "technologies": {one: {"package/declared": 1} for one in technologies}, "mentioned": [],
            "libraries": [{"ecosystem": "npm", "name": name} for name in libraries], "resolved_libraries": 0}


def record(mode: str = "fast", **meta) -> dict:
    """A shop: `web` and `tools` have a start, `api` has none, and the reference also has a `phone` nobody found."""
    return {
        "meta": {"schema": baseline.SCHEMA, "case": CASE, "repo": SOURCE["repo"], "commit": SOURCE["commit"],
                 "daodan_commit": "a" * 40, "scan_mode": mode, "container": "0.9" if mode == "container" else None,
                 "seconds": {"snapshot": 1.5, "find_modules": 2}, "digests": dict.fromkeys(baseline.RECORDS, "0" * 64),
                 "premap_sources": {"package.json": {"state": "ran", "seconds": 0.1}},
                 "network_answers": [{"host": "registry.npmjs.org", "port": "443", "tool": "npm", "answer": "once"}],
                 "ai_records_verified_stub": True, "gaps": {name: {} for name in baseline.RECORDS}, **meta},
        "runnable_baseline": [unit("api", "api"), unit("tools", "tools", starts=True), unit("web", "web", starts=True)],
        "ui_baseline": {"surfaces_by_root": {"web": ["web"], "tools": ["desktop"]}, "nodes": [],
                        "starts": [start("web", "npm", "run", "start", surface="web"), start("tools", "node", "seed.js")]},
        "stack_baseline": {"technologies": ["express", "react", "stripe"], "mentioned": ["redis"],
                           "open_questions_by_issue": {"conflict": 0, "omission": 1, "scope": 2},
                           "modules": [stack("api", "express", libraries=("Left-Pad",)), stack("tools", "react"), stack("web", "react")]},
        "hosts_baseline": {"sites": [{"tech": "stripe", "host": "api.stripe.com", "path": "api/pay.ts", "line": 4}],
                           "hints": {"domain": 1}, "hinted": ["slack"]}}


def module(name: str, kind: str, category: str, *technologies: str, surfaces: tuple[str, ...] = ()) -> dict:
    return {"name": name, "root": name, "tool": "npm", "manifest": f"{name}/package.json", "languages": ["typescript"],
            "kind": kind, "category": category, "runnable": category == "program", "surfaces": list(surfaces),
            "technologies": list(technologies), "provenance": "build"}


GRAPH = {"modules": [module("web", "app", "program", "React", surfaces=("web",)),
                     module("api", "service", "program", "Express", "left-pad"),
                     module("phone", "app", "program", "React Native", surfaces=("android",)),
                     module("tools", "tools", "support")],
         "externals": [{"registry": "stripe"}, {"registry": "redis"}, {"registry": "slack"}, {"name": "House mail"}]}
COMMANDS = {"commands": [
    {"kind": "starts", "unit": "web", "root": "web", "argv": ["npm", "run", "start"], "surface": "web", "declared_in": "README.md:3"},
    {"kind": "starts", "unit": "api", "root": "api", "argv": ["npm", "run", "serve"], "declared_in": "api/package.json:9"},
    {"kind": "tests", "unit": "api", "root": "api", "argv": ["npm", "test"], "declared_in": "api/package.json:10"}]}
SYSTEM = {"nodes": [{"type": "applicazione"}, {"type": "dispositivo"}, {"type": "altro"}]}
EXPECTED = {"frameworks": [{"name": "React"}, {"name": "Express"}], "services": [{"name": "Stripe"}, {"name": "Redis"}]}


@pytest.fixture
def cases(tmp_path, monkeypatch) -> Path:
    """`cases/` and `summary.json` in a temporary folder, with a Daodan commit that is no commit."""
    monkeypatch.setattr(baseline, "CASES", tmp_path / "cases")
    monkeypatch.setattr(baseline, "SUMMARY", tmp_path / "summary.json")
    monkeypatch.setattr(baseline, "daodan_commit", lambda: "a" * 40)
    (tmp_path / "cases").mkdir()
    return tmp_path / "cases"


def steps(monkeypatch, state: str) -> None:
    """Steps 1 to 4 replaced by files on disk: the AI record of `daodan.ui` in `state`."""
    def measure(project, snapshot, **_):
        (snapshot / "ui.json").write_text(json.dumps({"state": state}), encoding="utf-8")
        return {"state": "ran", "seconds": {"snapshot": 1, "total": 2}, "network": []}
    monkeypatch.setitem(sys.modules, "step4_baseline_module_discovery_discovery",
                        types.SimpleNamespace(checkout=lambda *_: None, measure=measure))
    monkeypatch.setattr(baseline, "normalized", lambda *_: record())


# Isolation

def test_no_setting_and_no_key_of_the_computer_reaches_a_task(tmp_path, monkeypatch):
    from daodan.core import delegated_tasks, engines
    with sqlite3.connect(tmp_path / engines.STORE) as db:
        db.execute("CREATE TABLE setting (name TEXT PRIMARY KEY, value TEXT)")
        db.executemany("INSERT INTO setting VALUES (?, ?)", [("engine", "remote"), ("endpoint", "shop"), ("active_profile", "shop")])
    db.close()
    names = {"DAODAN_ENGINE": "remote", "DAODAN_API_ENDPOINT": "shop", "DAODAN_TASK": '{"engine": "remote"}',
             "DAODAN_TASK_RUNNABLE": '{"engine": "remote"}', "DAODAN_UI_ENGINE": '{"engine": "remote"}', "DAODAN_PROFILE": "shop",
             "SHOP_API_KEY": "x", "SHOP_TOKEN": "x", "SHOP_SECRET": "x", "SHOP_KEY_ID": "x", "shop_api_key": "x"}
    for name, value in {**names, "DAODAN_WORK_DIR": str(tmp_path), "SHOP_COLOUR": "green"}.items():
        monkeypatch.setenv(name, value)
    assert engines.read_saved_profiles(engines._work_folder())[1] and delegated_tasks.setting("runnable")
    with baseline.no_model():
        assert not names.keys() & os.environ.keys() and os.environ["SHOP_COLOUR"] == "green"
        folder = engines._work_folder()
        assert folder != tmp_path and folder.is_dir() and not any(folder.iterdir())
        assert engines.read_saved_profiles(folder)[1] is None
        assert [delegated_tasks.setting(task) for task in ("runnable", "stack_review", "hosts", "ui")] == [None] * 4
    assert os.environ["DAODAN_WORK_DIR"] == str(tmp_path) and os.environ["SHOP_API_KEY"] == "x" and not folder.exists()


@pytest.mark.parametrize("name", baseline.AI_RECORDS)
def test_an_ai_record_is_absent_or_a_stub(tmp_path, name):
    baseline.verify_stubs(tmp_path)
    (tmp_path / name).write_text('{"state": "stub"}', encoding="utf-8")
    baseline.verify_stubs(tmp_path)
    for state in ("ran", "failed", None):
        (tmp_path / name).write_text(json.dumps({"state": state}), encoding="utf-8")
        with pytest.raises(baseline.ModelAnswered, match=name):
            baseline.verify_stubs(tmp_path)


def test_a_model_that_answered_fails_the_capture_and_leaves_no_record(cases, monkeypatch, capsys):
    steps(monkeypatch, "ran")
    assert baseline.capture([CASE], "fast") == 1
    assert "ModelAnswered" in capsys.readouterr().out and not any(cases.iterdir())
    steps(monkeypatch, "stub")
    assert baseline.capture([CASE], "fast") == 0
    assert baseline.read(cases / f"{CASE}.json") == record()


def test_without_kiri_a_container_capture_is_blocked_and_nothing_runs(cases, monkeypatch, capsys):
    from daodan.core import container
    monkeypatch.setattr(container, "unavailable", lambda: container.Gap("no_container", "Kiri is missing", "install it"))
    monkeypatch.setitem(sys.modules, "step4_baseline_module_discovery_discovery", None)  # any use of it is an error
    assert baseline.capture([CASE, CORPUS[1]], "container") == 2
    said = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert [(one["case"], one["state"]) for one in said] == [(CASE, "blocked")] and not any(cases.iterdir())


# What stays outside the repository, and what a record may hold

def test_a_snapshot_or_a_project_file_never_enters_the_repository(tmp_path, monkeypatch):
    monkeypatch.setattr(baseline, "run_steps", lambda *_: pytest.fail("ran before the path was refused"))
    for inside in (baseline.HERE / "shop.daodan", baseline.REPO / "docs" / ".." / "shop.daodan"):
        with pytest.raises(SystemExit, match="inside the repository"):
            baseline.main(["export-daodan", CASE, str(inside)])
    with pytest.raises(SystemExit, match="inside the repository"):
        baseline.main(["capture", "--mode", "fast", "--cases", CASE, "--work", str(baseline.HERE / "work")])
    with pytest.raises(SystemExit, match="inside the repository"):
        baseline.main(["export-daodan", CASE, str(tmp_path / "shop.daodan"), "--run", str(baseline.HERE)])
    assert baseline.outside(tmp_path) == tmp_path.resolve()


def _set(value, *path):
    def change(one: dict) -> None:
        for key in path[:-1]:
            one = one[key]
        one[path[-1]] = value
    return change


@pytest.mark.parametrize("change", [
    _set("web.listen(80)", "ui_baseline", "starts", 0, "text"),
    _set({"SHOP_COLOUR": "green"}, "runnable_baseline", 0, "environment"),
    _set("https://shop.example/pay?id=1", "hosts_baseline", "sites", 0, "host"),
    _set("one\ntwo", "ui_baseline", "starts", 0, "declared_in"),
    _set("x" * 513, "runnable_baseline", 0, "root"),
    _set(False, "meta", "ai_records_verified_stub"),
    _set("daodan/step4-baseline/v2", "meta", "schema"),
    _set("main", "meta", "commit"),
    _set("another-case", "meta", "case"),
    lambda one: one.pop("hosts_baseline"),
])
def test_schema_v1_has_no_place_for_source_values_or_addresses(change):
    assert baseline.problems(baseline.dumps(record()), f"{CASE}.json") == []
    wrong = copy.deepcopy(record())
    change(wrong)
    assert baseline.problems(baseline.dumps(wrong), f"{CASE}.json")


def test_a_secret_and_another_form_of_the_json_are_refused():
    wrong = record()
    wrong["runnable_baseline"][0]["unit"] = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"  # in two pieces: no token here
    assert any("secret rules" in one for one in baseline.problems(baseline.dumps(wrong), f"{CASE}.json"))
    assert baseline.problems(json.dumps(record()), f"{CASE}.json") == [f"{CASE}.json: not written by `dumps`"]


def test_a_command_keeps_its_program_and_loses_its_arguments():
    assert baseline._command(["npm", "run", "start", "--token", "abc"]) == ["npm", "run", "start"]
    assert baseline._command(["env", "PASSWORD=abc", "node"]) == ["env"]
    assert baseline._command(["curl", "https://user:abc@shop.example"]) == ["curl"]
    assert baseline._command(None) == [] and baseline._argv_digest(None) is None


# Resuming and importing

def test_a_capture_resumes_and_a_fast_one_never_replaces_a_container_record(cases, monkeypatch):
    steps(monkeypatch, "stub")
    made = []
    monkeypatch.setattr(baseline, "normalized", lambda case, mode, *_: made.append(mode) or record(mode))
    assert baseline.capture([CASE], "fast") == 0 and baseline.capture([CASE], "fast") == 0 and made == ["fast"]
    assert baseline.capture([CASE], "fast", force=True) == 0 and made == ["fast", "fast"]
    monkeypatch.setattr(baseline, "daodan_commit", lambda: "b" * 40)
    assert baseline.capture([CASE], "fast") == 0 and len(made) == 3
    monkeypatch.setattr(baseline, "require_kiri", lambda: None)
    monkeypatch.setattr(baseline, "run_steps", lambda *_: (None, None))
    assert baseline.capture([CASE], "container") == 0 and made[3:] == ["container"]
    assert baseline.capture([CASE], "fast", force=True) == 0 and made[3:] == ["container"]
    assert baseline.read(cases / f"{CASE}.json")["meta"]["scan_mode"] == "container"


def test_the_logs_of_a_container_run_become_records_and_a_wrong_one_does_not(cases, tmp_path):
    logs = tmp_path / "logs" / "t"
    logs.mkdir(parents=True)
    (logs / "pytest.log").write_text("no case", encoding="utf-8")
    assert baseline.collect(logs) == 1  # nothing to import is a failure, not a quiet success
    (logs / f"{CASE}.log").write_text(baseline.dumps(record("container")), encoding="utf-8", newline="\n")
    assert baseline.collect(logs) == 0 and baseline.read(cases / f"{CASE}.json") == record("container")
    (logs / f"{CORPUS[1]}.log").write_text(baseline.dumps(record("container")), encoding="utf-8", newline="\n")
    assert baseline.collect(logs) == 1 and [one.stem for one in cases.iterdir()] == [CASE]


def test_shards_cover_the_corpus_once():
    parts = [baseline.selected(None, f"{part}/{SHARDS}") for part in range(1, SHARDS + 1)]
    assert sorted(sum(parts, [])) == sorted(CORPUS) and max(map(len, parts)) - min(map(len, parts)) <= 1
    for wrong in ("0/4", "5/4", "1", "a/b"):
        with pytest.raises(SystemExit):
            baseline.selected(None, wrong)
    with pytest.raises(SystemExit, match="unknown cases: no-shop"):
        baseline.selected("no-shop")


# Compare

def test_compare_counts_each_task_against_the_reference():
    got = baseline.scored(record(), GRAPH, COMMANDS, SYSTEM, EXPECTED)

    def part(block: str, **wanted) -> None:
        assert {name: got[block][name] for name in wanted} == wanted

    part("runnable", units_expected=4, units_found=3, units_missing=1, units_extra=0, programs_expected=3, programs_with_start=1,
         programs_without_start=1, programs_not_found=1, false_start_support=1, false_start_module=0, ambiguous=1, ambiguous_with_names=1)
    part("ui", interfaces_expected=2, interfaces_covered=1, interfaces_missing=1, interfaces_extra=1, apps_expected=2, apps_covered=1,
         starts_expected=2, starts_covered=1, starts_missing=1, starts_with_surface_expected=1, starts_with_surface_covered=1,
         starts_given=2, starts_given_unmatched=1, projects_without_interface=0, false_desktop=0,
         applications_expected=1, applications_emitted=0, devices_expected=1, devices_emitted=0)
    # `left-pad` has no registry id: it is outside the registry, and an omission its library already names.
    part("stack", module_found=2, module_missing_unit_found=0, module_extra=1, module_outside_registry=1, omissions=1,
         omissions_in_libraries=1, externals_expected=3, externals_declared=1, externals_mentioned_only=1, frameworks_expected=2,
         frameworks_found=2, services_expected=2, services_found=1, questions_omission=1, questions_scope=2)
    part("hosts", externals_expected=3, externals_literal=1, externals_hinted_only=1, externals_outside_registry=1, sites=1, hints=1)


def test_an_interface_given_to_a_project_that_has_none_is_a_false_positive():
    graph = {**GRAPH, "modules": [module("api", "service", "program", "Express")]}
    got = baseline.scored(record(), graph, {"commands": [COMMANDS["commands"][1]]}, SYSTEM, EXPECTED)["ui"]
    assert (got["projects_without_interface"], got["projects_without_interface_given_one"]) == (1, 1)
    assert (got["false_web"], got["false_desktop"], got["false_webview"]) == (1, 1, 0)


def test_the_same_command_or_the_same_line_covers_a_start_and_another_folder_does_not():
    ours = start("web", "npm", "run", "start")
    wanted = {"root": "web", "argv": ["npm", "run", "start"], "declared_in": "README.md:3"}
    assert baseline._covers(ours, wanted)
    assert baseline._covers(ours, {**wanted, "argv": ["yarn", "start"], "declared_in": "web/package.json:7"})
    assert not baseline._covers(ours, {**wanted, "argv": ["yarn", "start"]})
    assert not baseline._covers(ours, {**wanted, "root": "api"})


def test_the_summary_keeps_the_two_modes_apart_and_names_what_was_not_captured(cases, capsys):
    (cases / f"{CASE}.json").write_text(baseline.dumps(record()), encoding="utf-8", newline="\n")
    second = record("container", case=CORPUS[1])
    (cases / f"{CORPUS[1]}.json").write_text(baseline.dumps(second), encoding="utf-8", newline="\n")
    assert baseline.main(["compare"]) == 0
    summary = baseline.read(baseline.SUMMARY)
    assert list(summary["fast"]["by_case"]) == [CASE] and list(summary["container"]["by_case"]) == [CORPUS[1]]
    assert summary["not_captured"] == CORPUS[2:] and summary["fast"]["daodan_commits"] == ["a" * 40]
    before = baseline.SUMMARY.read_bytes()
    assert baseline.main(["compare"]) == 0 and baseline.SUMMARY.read_bytes() == before
    capsys.readouterr()
    assert baseline.main(["compare", "--cases", CASE]) == 0 and baseline.SUMMARY.read_bytes() == before
    assert list(json.loads(capsys.readouterr().out)["fast"]["by_case"]) == [CASE]


def test_a_ratio_of_nothing_is_null_and_sums_come_before_ratios():
    one, two = (baseline.scored(record(), GRAPH, COMMANDS, SYSTEM, EXPECTED) for _ in range(2))
    two["runnable"].update(units_expected=8, units_found=0)
    ratios = baseline.pooled({"one": one, "two": two})
    assert ratios["runnable"]["ratios"]["units_recall"] == round(3 / 12, 4)
    assert all(value is None for block in baseline.pooled({}).values() for value in block["ratios"].values())


def test_verify_says_what_is_wrong(cases):
    (cases / f"{CASE}.json").write_text(baseline.dumps(record()), encoding="utf-8", newline="\n")
    assert any("summary.json" in one for one in baseline.verified()[0])
    baseline.main(["compare"])
    found, counts = baseline.verified()
    assert not [one for one in found if CASE in one or "summary" in one]
    assert (counts["fast"], counts["container"], counts["not_captured"]) == (1, 0, len(CORPUS) - 1)
    (cases / "shop.txt").write_text("", encoding="utf-8")
    (cases / f"{CASE}.json").write_text(baseline.dumps(record(commit="b" * 40)), encoding="utf-8", newline="\n")
    found = baseline.verified()[0]
    assert "shop.txt: no case of the corpus" in found and f"{CASE}.json: not the repository and commit of source.json" in found


# The capture itself, on GitHub Actions: `-k "container and s01"` is one shard, `-k "container and linkding"` one case.

@pytest.mark.skipif(not os.environ.get(SMOKE), reason=f"set {SMOKE}=1: it runs the build tools of each case in Kiri")
@pytest.mark.parametrize("case", [pytest.param(case, id=f"s{index % SHARDS + 1:02d}-{case}") for index, case in enumerate(CORPUS)])
def test_container_capture(tmp_path, case):
    work = tmp_path / "work"
    try:
        text = baseline.captured(case, "container", work, baseline.daodan_commit())
        (tmp_path / f"{case}.log").write_text(text, encoding="utf-8", newline="\n")  # the workflow keeps every `.log`
    finally:
        shutil.rmtree(work, ignore_errors=True)
