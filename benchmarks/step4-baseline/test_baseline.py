"""The rules of `baseline.py` on made-up records: no network, no build, no project. The last test is the capture itself in
Daodan's container, one test per case, and waits for DAODAN_STEP4_BASELINE_SMOKE (`windows-containers.yml` sets it).

    python -B -m pytest benchmarks/step4-baseline/test_baseline.py -q
"""
from __future__ import annotations

import contextlib
import copy
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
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
            "program": argv[0], "argv_sha256": baseline._argv_digest(argv), "image": False, "service": None}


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
        "stack_baseline": {"technologies": ["express", "react", "stripe", "typescript", "vue"], "mentioned": ["redis"],
                           "open_questions_by_issue": {"conflict": 0, "omission": 1, "scope": 2},
                           "modules": [stack("api", "express", libraries=("Left-Pad",)), stack("tools", "react"), stack("web", "react", "typescript", "npm")]},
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


def steps(monkeypatch, state: str = "stub", *, premap: dict | None = None, ended: str = "ran") -> list:
    """Steps 1 to 4 replaced by files on disk, the AI record of `daodan.ui` in `state`. Returns what each run was given."""
    seen = []

    def measure(project, snapshot, *, fast_scan):
        seen.append((fast_scan, os.environ.get("DAODAN_ENGINE"), os.environ.get("SHOP_TOKEN")))
        (snapshot / "ui.json").write_text(json.dumps({"state": state}), encoding="utf-8")
        (snapshot / "premap.json").write_text(json.dumps(premap or {}), encoding="utf-8")
        return {"state": ended, "seconds": {"snapshot": 1, "total": 2}, "network": [], "failed": {"find_modules": "it stopped"}}
    monkeypatch.setitem(sys.modules, "step4_baseline_module_discovery_discovery",
                        types.SimpleNamespace(checkout=lambda project, _: project.mkdir(), measure=measure))
    monkeypatch.setattr(baseline, "normalized", lambda case, mode, *_: record(mode, case=case))
    monkeypatch.setattr(baseline, "require_kiri", lambda: None)
    return seen


def states(capsys) -> list[tuple[str, str]]:
    return [(one["case"], one["state"]) for one in map(json.loads, capsys.readouterr().out.splitlines())]


TOKEN = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"  # in two pieces: this file holds no token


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


def test_a_capture_runs_the_steps_without_the_settings_and_in_its_mode(cases, monkeypatch):
    seen = steps(monkeypatch)
    monkeypatch.setenv("DAODAN_ENGINE", "remote")
    monkeypatch.setenv("SHOP_TOKEN", "x")
    assert baseline.capture([CASE], "fast") == 0 and baseline.capture([CASE], "container") == 0
    assert seen == [(True, None, None), (False, None, None)]


def test_the_ai_records_are_those_of_the_product():
    from daodan.core import ui_context
    from daodan.core.delegated_tasks import compose_services, hosts, runnable, stack_review
    assert set(baseline.AI_RECORDS) == {ui_context.FILE, runnable.FILE, compose_services.FILE, stack_review.FILE, hosts.FILE}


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
    steps(monkeypatch)
    assert baseline.capture([CASE], "fast") == 0
    assert baseline.read(cases / f"{CASE}.json") == record()


def test_steps_that_did_not_finish_and_a_record_with_a_secret_leave_no_record(cases, monkeypatch, capsys):
    steps(monkeypatch, ended="failed")
    assert baseline.capture([CASE], "fast") == 1 and "it stopped" in capsys.readouterr().out
    steps(monkeypatch)
    wrong = record()
    wrong["runnable_baseline"][0]["unit"] = TOKEN
    monkeypatch.setattr(baseline, "normalized", lambda *_: wrong)
    assert baseline.capture([CASE], "fast") == 1
    said = capsys.readouterr().out
    assert "secret rules" in said and TOKEN not in said and not any(cases.iterdir())


def test_a_tool_that_gave_nothing_in_the_container_is_said_and_a_lost_engine_blocks(cases, monkeypatch, capsys):
    from daodan.core import container
    monkeypatch.setattr(container, "find_engine", lambda: "kiri")
    lost = {"gaps": [{"kind": "model_not_run", "source": "npm", "detail": "the install failed"},
                     {"kind": "source_failed", "source": "maven", "detail": "the container run ended failed"}]}
    steps(monkeypatch, premap=lost)
    assert baseline.capture([CASE], "container") == 0
    out = capsys.readouterr().out
    assert "the install failed" in out and "the container run ended failed" in out
    monkeypatch.setattr(container, "find_engine", lambda: (_ for _ in ()).throw(container.Gap("the engine is gone", "start it")))
    assert baseline.capture([CASE, CORPUS[1]], "container", force=True) == 2  # none for this case is none for the next
    assert '"state": "blocked"' in capsys.readouterr().out and [one.stem for one in cases.iterdir()] == [CASE]


def test_without_kiri_a_container_capture_is_blocked_and_nothing_runs(cases, monkeypatch, capsys):
    from daodan.core import container
    monkeypatch.setattr(container, "unavailable", lambda: container.Gap("Kiri is missing", "install it"))
    monkeypatch.setitem(sys.modules, "step4_baseline_module_discovery_discovery", None)  # any use of it is an error
    assert baseline.capture([CASE, CORPUS[1]], "container") == 2
    assert states(capsys) == [(CASE, "blocked")] and not any(cases.iterdir())


def test_the_commit_of_a_record_is_the_last_that_changed_daodan(tmp_path, monkeypatch):
    def git(*words: str) -> str:
        return subprocess.run(["git", "-C", str(tmp_path), "-c", "user.name=shop", "-c", "user.email=shop@example.org", *words],
                              check=True, capture_output=True, text=True).stdout.strip()
    monkeypatch.setattr(baseline, "REPO", tmp_path)
    git("init", "-q")
    (tmp_path / "daodan").mkdir()
    for name in ("daodan/core.py", "notes.txt"):
        (tmp_path / name).write_text("", encoding="utf-8")
        git("add", "."), git("commit", "-qm", name)
    assert baseline.daodan_commit() == git("rev-parse", "HEAD~1")
    (tmp_path / "daodan" / "core.py").write_text("changed", encoding="utf-8")
    with pytest.raises(SystemExit, match="in no commit"):
        baseline.daodan_commit()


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


def test_an_export_uses_the_mode_it_is_asked_for(tmp_path, monkeypatch, capsys):
    asked = []

    def blocked(case, mode, work):
        asked.append(mode)
        raise baseline.Blocked("no engine")
    monkeypatch.setattr(baseline, "run_steps", blocked)
    assert baseline.main(["export-daodan", CASE, str(tmp_path / "shop.daodan"), "--mode", "container"]) == 2
    assert asked == ["container"] and states(capsys) == [(CASE, "blocked")]


def test_an_export_reads_a_kept_run_of_the_same_case_without_a_model(tmp_path, monkeypatch):
    from daodan.core import project_recording, snapshot_store, visual
    git, seen, run = {"commit": SOURCE["commit"][:12]}, [], tmp_path / "run"
    (run / "snapshot").mkdir(parents=True)
    monkeypatch.setenv("DAODAN_ENGINE", "remote")
    monkeypatch.setattr(snapshot_store, "open_snapshot", lambda _: contextlib.nullcontext({"git": git}))
    monkeypatch.setattr(visual, "build_envelope", lambda *_, **__: {})
    monkeypatch.setattr(project_recording, "record", lambda *_, path, **__: seen.append((path, os.environ.get("DAODAN_ENGINE"))))
    out = tmp_path / "shop.daodan"
    words = ["export-daodan", CASE, str(out), "--run", str(run)]
    assert baseline.main(words) == 0 and seen == [(out.resolve(), None)]
    git["commit"] = "0" * 12
    with pytest.raises(SystemExit, match=f"not {SOURCE['commit']}"):
        baseline.main(words)
    (run / "snapshot" / "hosts-box.json").write_text('{"state": "ran"}', encoding="utf-8")
    with pytest.raises(baseline.ModelAnswered):
        baseline.main(words)
    out.write_text("", encoding="utf-8")
    with pytest.raises(SystemExit, match="exists already"):
        baseline.main(words)
    assert len(seen) == 1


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
    wrong["runnable_baseline"][0]["unit"] = TOKEN
    assert any("secret rules" in one for one in baseline.problems(baseline.dumps(wrong), f"{CASE}.json"))
    assert baseline.problems(json.dumps(record()), f"{CASE}.json") == [f"{CASE}.json: not written by `dumps`"]


def test_a_start_keeps_its_program_and_its_place_and_loses_its_arguments(tmp_path):
    (tmp_path / "package.json").write_text('{\n "scripts": {\n  "start": "node server.js"\n }\n}\n', encoding="utf-8")
    fact = {"root": ".", "mode": "start", "declared_in": "package.json#scripts.start", "argv": ["node", "server.js", "--token", "abc"]}
    got = baseline._start(fact, tmp_path)
    assert (got["program"], got["line"], got["argv_sha256"]) == ("node", 3, baseline._argv_digest(fact["argv"]))
    assert "abc" not in json.dumps(got) and "server.js" not in json.dumps(got)
    assert baseline._start({"declared_in": "CMakeLists.txt", "line": 47, "argv": ["/b/btop"]}, tmp_path)["line"] == 47
    assert baseline._start({"mode": "image", "image": {"compose_service": "db"}}, tmp_path)["service"] == "db"
    for address in ("admin:abc@db:5432/shop", "https://shop.example", "PASSWORD=abc"):
        assert baseline._program([address]) is None
    assert baseline._program(None) is None and baseline._argv_digest(None) is None


# What a record is made of

def test_an_image_is_a_tools_start_like_a_declared_command():
    row = {"id": "api", "unit": "api", "root": "api", "manifest": None, "kind": "npm-package", "files": 2, "frameworks": [],
           "surfaces": [], "starts": [], "entries": ["one"], "commands": ["a", "b"], "uses": [], "used_by": []}
    graph = {"modules": [{"id": "api", "provenance": "build"}]}
    silent, = baseline._runnable([row], graph, {})
    assert (silent["has_tool_start"], silent["entries_or_images_count"], silent["command_nodes_count"]) == (False, 1, 2)
    assert baseline._runnable([row], graph, {"api": ["Dockerfile"]})[0]["has_tool_start"]
    assert baseline._runnable([{**row, "starts": ["npm start"]}], graph, {})[0]["has_tool_start"]


def test_a_library_imported_by_its_address_is_named_by_host_and_path():
    address = "https://" + "someone@deno.land/x/shop@v1/mod.ts?shelf=two#x"
    assert baseline._library({"ecosystem": "deno", "name": address}) == {"ecosystem": "deno", "name": "deno.land/x/shop@v1/mod.ts"}
    for name, wanted in (("jsr:https://" + "jsr.io/@shop/web/1.0.0/mod.ts", "jsr.io/@shop/web/1.0.0/mod.ts"), ("file:///shop/a.ts", "/shop/a.ts")):
        assert baseline._library({"ecosystem": "deno", "name": name})["name"] == wanted
    inner = "https://" + "shop.io/a.ts?next=https://" + "other.io/b.ts"
    assert baseline._library({"ecosystem": "deno", "name": inner})["name"] == "shop.io/a.ts"
    assert baseline._library({"ecosystem": "deno", "name": "https://" + "[bad]/x"}) is None
    assert baseline._library({"ecosystem": "npm", "name": "shop", "package_name": "@shop/web"})["name"] == "@shop/web"


@pytest.mark.parametrize("line", ("MODE=shop deno run -A main.ts", "deno task ok && deno test", "shop -xpaid",
                                  "deno run https://" + "shop.io/m.ts --shelf two", "deno\trun"))
def test_a_task_reported_as_a_library_leaves_no_command_line_in_a_record(line):
    assert baseline._library({"ecosystem": "npm", "name": line}) is None
    assert baseline._library({"ecosystem": "npm", "name": "shop@>=2.0.0 <3.0.0"})["name"] == "shop@>=2.0.0 <3.0.0"
    one = record()
    one["stack_baseline"]["modules"][0]["libraries"] = [{"ecosystem": "npm", "name": line}]
    assert any("libraries/0/name" in said for said in baseline.problems(baseline.dumps(one), f"{CASE}.json"))


def test_a_literal_host_is_a_site_and_a_hint_is_only_counted(monkeypatch):
    from daodan.core.delegated_tasks import hosts
    site = {"tech": "stripe", "host": "api.stripe.com", "path": "api/pay.ts", "line": 4, "scan": "x"}
    monkeypatch.setattr(hosts, "given", lambda *_, **__: {"sites": [
        {**site, "basis": "literal"}, {**site, "tech": "slack", "basis": "domain"}]})
    assert baseline._hosts(Path("shop"), {}) == {
        "sites": [{key: site[key] for key in ("tech", "host", "path", "line")}], "hints": {"domain": 1}, "hinted": ["slack"]}


def test_questions_are_counted_before_the_budget_and_signs_only_in_the_modules_own_files(monkeypatch):
    from daodan.core import technologies
    from daodan.core.delegated_tasks import stack_review
    monkeypatch.setattr(stack_review, "_questions", lambda: [{"issue": "omission"}] * 7 + [{"issue": "scope"}])
    monkeypatch.setattr(stack_review, "build", lambda *_: stack_review._questions()[:2])
    monkeypatch.setattr(technologies, "owned_files", lambda *_: {"api/package.json"})
    monkeypatch.setattr(technologies, "requirements_of", lambda *_: {})
    signs = [{"sign": "package", "strength": "declared", "path": path} for path in ("api/package.json", "web/package.json")]
    entry = {"id": "express", "signs": signs}
    got = baseline._stack({"technologies": [entry], "mentioned": [{"id": "redis", "signs": signs[1:]}], "units": [
        {"id": "api", "technologies": ["express"], "libraries": [{"ecosystem": "npm", "name": "express", "id": "express"}]}]},
        {}, {"modules": [{"id": "api", "provenance": "build"}]})
    assert got["open_questions_by_issue"] == {"conflict": 0, "omission": 7, "scope": 1}
    assert got["modules"] == [{"id": "api", "technologies": {"express": {"package/declared": 1}}, "mentioned": [],
                               "libraries": [{"ecosystem": "npm", "name": "express", "id": "express"}], "resolved_libraries": 0}]


# Resuming and importing

def test_a_capture_resumes_and_a_fast_one_never_replaces_a_container_record(cases, monkeypatch):
    steps(monkeypatch)
    made = []
    monkeypatch.setattr(baseline, "normalized", lambda case, mode, *_: made.append(mode) or record(mode))
    assert baseline.capture([CASE], "fast") == 0 and baseline.capture([CASE], "fast") == 0 and made == ["fast"]
    assert baseline.capture([CASE], "fast", force=True) == 0 and made == ["fast", "fast"]
    monkeypatch.setattr(baseline, "daodan_commit", lambda: "b" * 40)
    assert baseline.capture([CASE], "fast") == 0 and len(made) == 3
    assert baseline.capture([CASE], "container") == 0 and made[3:] == ["container"]
    assert baseline.capture([CASE], "fast", force=True) == 0 and made[3:] == ["container"]
    assert baseline.read(cases / f"{CASE}.json")["meta"]["scan_mode"] == "container"
    (cases / f"{CASE}.json").write_text(baseline.dumps(record(commit="b" * 40)), encoding="utf-8", newline="\n")
    assert baseline.kept(CASE, record()["meta"]) is None  # the reference moved to another commit


def test_a_capture_in_a_kept_folder_starts_again(cases, tmp_path, monkeypatch):
    words = ["capture", "--mode", "fast", "--cases", CASE, "--work", str(tmp_path / "work")]
    steps(monkeypatch, ended="failed")
    assert baseline.main(words) == 1
    (tmp_path / "work" / CASE / "notes.txt").write_text("mine", encoding="utf-8")
    steps(monkeypatch)
    assert baseline.main(words) == 0 and baseline.main([*words, "--force"]) == 0
    assert (tmp_path / "work" / CASE / "notes.txt").is_file() and (tmp_path / "work" / CASE / "run" / "snapshot").is_dir()


def test_the_logs_of_a_container_run_become_records_and_a_wrong_one_does_not(cases, tmp_path):
    logs = tmp_path / "logs" / "t"
    logs.mkdir(parents=True)
    (logs / "pytest.log").write_text("no case", encoding="utf-8")
    assert baseline.collect(logs) == 1  # nothing to import is a failure, not a quiet success
    (logs / f"{CASE}.log").write_text(baseline.dumps(record("container")), encoding="utf-8", newline="\n")
    assert baseline.collect(logs) == 0 and baseline.read(cases / f"{CASE}.json") == record("container")
    (logs / f"{CASE}.log").write_text(baseline.dumps(record("fast")), encoding="utf-8", newline="\n")
    assert baseline.collect(logs) == 0 and baseline.read(cases / f"{CASE}.json") == record("container")
    (logs / f"{CORPUS[1]}.log").write_text(baseline.dumps(record("container")), encoding="utf-8", newline="\n")
    assert baseline.collect(logs) == 1 and [one.stem for one in cases.iterdir()] == [CASE]


def test_records_of_two_checkouts_with_the_same_daodan_name_one_commit(cases, tmp_path, monkeypatch):
    monkeypatch.setattr(baseline, "last_daodan_change", {"a" * 40: "c" * 40, "b" * 40: ""}.get)
    for commit, wanted in (("a" * 40, "c" * 40), ("b" * 40, "b" * 40)):  # the second is not in this clone: it stays
        one = record("container")
        one["meta"]["daodan_commit"] = commit
        (tmp_path / f"{CASE}.log").write_text(baseline.dumps(one), encoding="utf-8", newline="\n")
        assert baseline.collect(tmp_path) == 0
        assert baseline.read(cases / f"{CASE}.json")["meta"]["daodan_commit"] == wanted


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
    # `left-pad` has no registry id: its name is unresolved, and it is an omission its library already names. The reference
    # says `web` is written in TypeScript and built with npm: neither is extra.
    part("stack", module_found=2, module_missing_unit_found=0, module_extra=1, module_unresolved_name=1, declared_named=4,
         declared_extra=1, omissions=1,
         omissions_in_libraries=1, externals_expected=3, externals_declared=1, externals_mentioned_only=1, frameworks_expected=2,
         frameworks_found=2, services_expected=2, services_found=1, questions_omission=1, questions_scope=2)
    part("hosts", externals_expected=3, externals_literal=1, externals_hinted_only=1, externals_outside_registry=1, sites=1, hints=1)


def test_every_ratio_of_a_shop():
    """`lib` is a library of the reference with a tool's start; Stripe has a literal site and a hint."""
    graph = {**GRAPH, "modules": [*GRAPH["modules"], module("lib", "library", "module")]}
    one = record()
    one["runnable_baseline"].append(unit("lib", "lib", starts=True))
    one["stack_baseline"]["modules"].append(stack("lib"))
    one["hosts_baseline"]["hinted"].append("stripe")
    got = baseline.scored(one, graph, COMMANDS, SYSTEM, EXPECTED)
    assert (got["runnable"]["false_start_support"], got["runnable"]["false_start_module"]) == (1, 1)
    assert got["hosts"]["externals_hinted_only"] == 1
    assert {block: value["ratios"] for block, value in baseline.pooled({CASE: got}).items()} == {
        "runnable": {"units_recall": 0.8, "units_precision": 1.0, "start_recall": 0.3333, "start_recall_on_found_units": 0.5,
                     "start_precision": 0.3333},
        "ui": {"interface_recall": 0.5, "interface_precision": 0.5, "start_command_recall": 0.5, "start_unit_recall": 0.5},
        "stack": {"module_recall": 0.6667, "module_recall_on_found_units": 1.0, "module_precision": 0.6667, "project_recall": 0.6667,
                  "declared_precision": 0.8, "omissions_in_libraries_share": 1.0, "externals_recall": 0.3333, "frameworks_recall": 1.0,
                  "services_recall": 0.5},
        "hosts": {"literal_recall": 0.3333, "literal_recall_with_catalogue_host": None}}


def test_a_library_the_module_holds_under_its_registry_id_is_no_omission():
    one, graph = record(), copy.deepcopy(GRAPH)
    graph["modules"][1]["technologies"] = ["Express", "drizzle-orm-of-a-shop"]
    api = one["stack_baseline"]["modules"][0]
    api["libraries"] = [{"ecosystem": "npm", "name": "drizzle-orm-of-a-shop", "id": "express"}]
    assert baseline.scored(one, graph, COMMANDS, SYSTEM, EXPECTED)["stack"]["omissions"] == 0
    api["libraries"][0]["id"] = "stripe"  # an id the module does not have
    assert baseline.scored(one, graph, COMMANDS, SYSTEM, EXPECTED)["stack"]["omissions"] == 1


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
    served = {**ours, "root": ".", "declared_in": "Procfile:1", "line": 1}  # a worker one line below is another program
    assert baseline._covers(served, {"root": ".", "argv": ["rq"], "declared_in": "Procfile:1"})
    assert not baseline._covers(served, {"root": ".", "argv": ["rq"], "declared_in": "Procfile:2"})


def test_the_summary_keeps_the_two_modes_apart_and_names_what_was_not_captured(cases, capsys):
    (cases / f"{CASE}.json").write_text(baseline.dumps(record()), encoding="utf-8", newline="\n")
    second = record("container", case=CORPUS[1], premap_sources={"npm": {"state": "ran", "seconds": 1}, "uv": {"state": "failed", "seconds": 1}})
    (cases / f"{CORPUS[1]}.json").write_text(baseline.dumps(second), encoding="utf-8", newline="\n")
    assert baseline.main(["compare"]) == 0
    summary = baseline.read(baseline.SUMMARY)
    assert list(summary["fast"]["by_case"]) == [CASE] and list(summary["container"]["by_case"]) == [CORPUS[1]]
    assert summary["incomplete"] == {CORPUS[1]: {"uv": "failed"}}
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


def test_verify_passes_a_right_folder_and_says_what_is_wrong(cases, monkeypatch, capsys):
    changed = types.SimpleNamespace(stdout="")
    monkeypatch.setattr(baseline.subprocess, "run", lambda *_, **__: changed)

    def said(case: dict) -> list[str]:
        (cases / f"{CASE}.json").write_text(baseline.dumps(case), encoding="utf-8", newline="\n")
        code = baseline.main(["verify"])
        told = json.loads(capsys.readouterr().out)
        assert code == int(bool(told["problems"])) and told["not_captured"] == len(CORPUS) - told["fast"]
        return told["problems"]

    assert said(record()) == ["summary.json is not what `compare` writes: run it"]
    baseline.main(["compare"])
    assert said(record()) == []
    assert said(record(ai_records_verified_stub=False)) == [f"{CASE}.json: meta/ai_records_verified_stub: not allowed by const"]
    assert said(record(commit="b" * 40)) == [f"{CASE}.json: not the repository and commit of source.json"]
    changed.stdout = " M examples/shop/graph.json\n"
    assert said(record()) == ["examples/ is not as committed:  M examples/shop/graph.json"]
    (cases / "shop.txt").write_text("", encoding="utf-8")
    assert "shop.txt: no case of the corpus" in said(record())


# The capture itself, on GitHub Actions: `-k "container and s01"` is one shard, `-k "container and s01-actual"` one case.

@pytest.mark.skipif(not os.environ.get(SMOKE), reason=f"set {SMOKE}=1: it runs the build tools of each case in Kiri")
@pytest.mark.timeout(8400)  # the workflow's own ends pytest on Windows, and the later cases of the shard with it
@pytest.mark.parametrize("case", [pytest.param(case, id=f"s{index % SHARDS + 1:02d}-{case}") for index, case in enumerate(CORPUS)])
def test_container_capture(tmp_path, monkeypatch, case):
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")  # some of these projects have paths longer than Windows takes by itself
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "core.longpaths")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "true")
    work = tmp_path / "work"
    try:
        text = baseline.captured(case, "container", work, baseline.daodan_commit())
        (tmp_path / f"{case}.log").write_text(text, encoding="utf-8", newline="\n")  # the workflow keeps every `.log`
    finally:
        shutil.rmtree(work, ignore_errors=True)
