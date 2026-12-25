"""Regression unit tests for Wave W3 critical fixes (C1–C6).

Every test is pure host-side unit verification: no analyzed project code is executed and no container engine is started.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from daodan.core import container, dynamic, node_preparation, preparation
from daodan.core.dynamic import callgrind, execution_cache, passive_run, runner
from daodan.core.dynamic import javascript as js_observer
from daodan.core.dynamic import python as py_observer
from daodan.core.indexers import css as css_indexer
from daodan.core.indexers import jvm as jvm_indexer
from daodan.core.preparation import node as node_prep
from daodan.core.preparation import python as py_prep


# -------------------------------------------------------------------------------- C1: private-digit masking

def test_c1_scrubbed_masks_code_tsv_and_jsonl_in_place_without_unlinking(tmp_path):
    """Short private `.env` digits (`DEBUG=0`) must mask `.code`, `.tsv`, `.jsonl` in place instead of unlinking them."""
    assert ".code" in container.TEXTS and ".tsv" in container.TEXTS
    assert ".jsonl" in container.JSONLS

    values = {".env": {"DEBUG": "0", "SECRET": "secret123"}}
    hide = container.masker(values)
    code_file = tmp_path / "tests-0.code"
    tsv_file = tmp_path / "calls.tsv"
    jsonl_file = tmp_path / "trace.jsonl"
    bin_file = tmp_path / "blob.bin"

    code_file.write_text("0 12\n", encoding="utf-8")
    tsv_file.write_text("1\tmain.go\t0\n", encoding="utf-8")
    jsonl_file.write_text('{"call":[1,0],"path":"/app/secret123"}\nnot-json secret123\n', encoding="utf-8")
    bin_file.write_bytes(b"\x00secret123")

    kept, gaps = container.scrubbed(
        [str(code_file), str(tsv_file), str(jsonl_file), str(bin_file)],
        hide,
        values,
        tmp_path,
    )

    assert code_file.is_file() and tsv_file.is_file() and jsonl_file.is_file()
    assert not bin_file.is_file()
    assert str(bin_file) not in kept
    assert any(gap["kind"] == "output_withheld" and gap.get("path") == "blob.bin" for gap in gaps)

    lines = jsonl_file.read_text(encoding="utf-8").splitlines()
    first = json.loads(lines[0])
    assert first["call"] == [1, "[.env:DEBUG]"]
    assert "secret123" not in first["path"]
    assert "secret123" not in lines[1]


def test_c1_observers_and_jvm_steps_tolerate_redacted_markers_and_recover_unmasked(tmp_path):
    """Masked exit codes and timestamps must never raise `ValueError`, and pre-masked markers recover values."""
    py_run = {"root": ".", "runner": "pytest", "argv": ["-m", "pytest"]}
    py_entry, py_gaps = py_observer._outcome(
        py_run, {"python": "[redacted:env] 1", "exit": "[redacted:env] [redacted:env]"}, "1 passed\n", 1, "done",
    )
    assert py_entry["exit_code"] is None and py_entry["state"] == "not_started"
    assert [gap["kind"] for gap in py_gaps] == ["tests_not_started"]

    js_run = {"root": ".", "runner": "vitest", "declared_in": "package.json#scripts.test", "argv": ["npm", "test"]}
    js_entry, js_gaps = js_observer._outcome(
        js_run, "[redacted:env] [redacted:env]", "1 passed\n", [{"sites": [{"file": "a.js"}]}], 1, "done",
    )
    assert js_entry["exit_code"] is None and js_entry["state"] == "not_started"
    assert [gap["kind"] for gap in js_gaps] == ["tests_not_started"]

    masked_log = (
        "DAODAN_STEP begin compile [redacted:env]\n"
        "compiling...\n"
        "DAODAN_STEP end compile [redacted:env] [redacted:env]\n"
        "DAODAN_PEAK [redacted:env]\n"
    )
    unmasked_log = (
        "DAODAN_STEP begin compile 10.0\n"
        "DAODAN_STEP end compile 0 12.5\n"
        "DAODAN_PEAK 104857600\n"
    )
    [recovered] = jvm_indexer.steps(masked_log, "prepare", unmasked=unmasked_log)
    assert recovered["returncode"] == 0 and recovered["seconds"] == 2.5 and recovered["peak_mb"] == 100

    [fallback] = jvm_indexer.steps(masked_log, "prepare")
    assert fallback["returncode"] is None and fallback["seconds"] is None and fallback["peak_mb"] is None

    # Pre-masked DAODAN-CODE capture supersedes redacted .code files and falls back to disk when absent.
    code_path = tmp_path / "tests-0.code"
    code_path.write_text("[redacted:env]\n", encoding="utf-8")
    codes: dict[str, str] = {}
    dynamic.capture_codes(codes, "noise\nDAODAN-CODE tests-0.code 0 4\nDAODAN-CODE recorder.code 0\nDAODAN-CODE sites.code 0\n")
    assert dynamic.read_code(code_path, codes) == "0 4"
    assert dynamic.read_code(code_path) == "[redacted:env]\n"

    (tmp_path / "recorder.code").write_text("[redacted:env]\n", encoding="utf-8")
    (tmp_path / "sites.code").write_text("[redacted:env]\n", encoding="utf-8")
    assert callgrind.recorder_failed(tmp_path, "done", codes) is None
    assert callgrind.gaps(tmp_path, codes) == []


def test_c1_passive_visits_uses_premasked_passive_turns(tmp_path, monkeypatch):
    """`passive_run.Visits` reads pre-masked `run['passive_turns']` even when `execute.log` digits are redacted."""
    (tmp_path / "execute.log").write_text("DAODAN-PASSIVE [redacted:env]\n", encoding="utf-8")
    visited: list[int] = []
    visits = passive_run.Visits({0: {"port": 3000}, 1: {"port": 3001}}, seconds=5)
    monkeypatch.setattr(visits, "visit", lambda _run, number, _app, _work: visited.append(number) or {"ok": True})

    visits({"out_dir": tmp_path, "passive_turns": [0]})
    assert visited == [0]
    assert json.loads((tmp_path / "out" / "passive-0.json").read_text(encoding="utf-8")) == {"ok": True}


# -------------------------------------------------------------------------------- C2: OOM detection & propagation

def test_c2_phase_detects_oom_when_wrapper_exits_zero(tmp_path, monkeypatch):
    """A container that exits 0 after an inner child OOM kill must still emit `memory_limit_reached`."""
    fake = container.Engine("fake", ("fake",))
    monkeypatch.setattr(container, "cli", lambda _e, *a, **kw: subprocess.CompletedProcess(a, 0, b"", b""))
    monkeypatch.setattr(container, "attached", lambda *_a, **_kw: 0)
    monkeypatch.setattr(container, "_memory_kill", lambda _e, _box: True)
    monkeypatch.setattr(container, "_removed", lambda _e, _k, _n: True)

    gaps: list[dict] = []
    token = container.RUN_OUTPUT.set(container.RunOutput(tmp_path, {}, None, gaps, False))
    try:
        row = container.phase(
            fake, "execute", image="img", command=["sh", "-c", "true"], network="none",
            env={}, limits={"memory": 2 * 2**30, "pids": 64}, timeout=10, copy=None, outputs=[], out_dir=tmp_path,
        )
    finally:
        container.RUN_OUTPUT.reset(token)

    assert row["exit_code"] == 0 and row["outcome"] == "exited"
    assert "memory limit" in row.get("cause", "")
    assert [gap["kind"] for gap in gaps] == ["memory_limit_reached"]


def test_c2_sized_preserves_cpus_from_granted(tmp_path, monkeypatch):
    """`container._sized` forwards `cpus` alongside `memory` when `memory_exact` is not set."""
    monkeypatch.setattr(container, "granted", lambda _least, _project: (3, 4 * 2**30))
    sized = container._sized(tmp_path, {}, container.BUILD_LEAST)
    assert sized["memory"] == 4 * 2**30 and sized["cpus"] == 3


def test_c2_css_runners_propagate_container_gaps(tmp_path, monkeypatch):
    """Both `css.node_runner` and `css.tailwind_runner` forward container gaps (e.g. OOM) to `runner.gaps`."""
    project = tmp_path / "project"
    project.mkdir()
    (project / "package.json").write_text('{"name":"shop"}', encoding="utf-8")
    (project / "package-lock.json").write_text('{"lockfileVersion":3,"packages":{"":{"name":"shop"}}}', encoding="utf-8")
    oom = {"kind": "memory_limit_reached", "path": "execute.log", "detail": "killed at limit"}

    monkeypatch.setattr(container, "run_in_container", lambda *a, **kw: {
        "state": "done", "exit_code": 0, "gaps": [oom],
    })
    monkeypatch.setattr(css_indexer, "_resources", lambda _p: {"memory": 2 * 2**30, "cpus": 2, "env": {}})

    node_r = css_indexer.node_runner(project, tmp_path / "node-work")
    node_r(tmp_path / "fake.js", {})
    assert oom in node_r.gaps

    tw_r = css_indexer.tailwind_runner(project, tmp_path / "tw-work")
    tw_r(tmp_path / "fake_tw.js", {})
    assert oom in tw_r.gaps


# -------------------------------------------------------------------------------- C3: cache pollution & BESIDE

@pytest.mark.parametrize("kind", ["proxy_connections_full", "execution_not_repeated", "display_failed"])
def test_c3_execution_cache_marks_transient_infrastructure_gaps_retried(kind):
    assert execution_cache.reusable([{"kind": kind, "detail": "transient"}]) is False


def test_c3_node_preparation_options_honors_explicit_env_services_and_keep_root():
    """`node_preparation.options` must disable shared seed volumes when explicit env, services+steps, or keep_root apply."""
    restored = {"lines": ["npm ci"], "generate": ["npm rebuild"], "hosts": []}
    alone = (["npm ci"], {"generate": "npm rebuild"})
    with node_preparation.analysis():
        assert node_preparation.options(restored, env={"DATABASE_URL": "pg"}) == alone
        assert node_preparation.options(restored, services=[{"name": "db"}], steps=[{"run": "migrate"}]) == alone
        assert node_preparation.options(restored, keep_root=True) == alone
        lines, opts = node_preparation.options(restored)
        assert lines == [] and "node_restore" in opts


def test_c3_restore_scoped_verify_failure_emits_log_gap_marker():
    """When `verify` fails inside `restore_scoped`, stderr prints `DAODAN-RESTORE-FAILED` so `log_gaps` catches it."""
    stated = [{"tool": "node", "version": ">=20.1.7 <21", "declared_in": "package.json#engines"}]
    runtime = node_prep.plan_runtime(["."], {"pnpm": ["."]}, {}, lambda _rel: "", stated)
    line = node_prep.restore_scoped(runtime["scopes"]["."], "pnpm install")
    assert "DAODAN-RESTORE-FAILED pnpm ." in line and "DAODAN-RESTORE-END" in line
    sample_log = "DAODAN-RESTORE-FAILED pnpm .\ndeclared toolchain verification failed\nDAODAN-RESTORE-END\n"
    gaps = preparation.log_gaps(sample_log)
    assert any(gap["kind"] == "restore_failed" and gap.get("manager") == "pnpm" for gap in gaps)


def test_c3_run_processes_propagates_container_timeout(tmp_path, monkeypatch):
    """A container timeout in `runner.run_processes` must return `state='timeout'` rather than masquerading as `'ran'`."""
    project = tmp_path / "project"
    project.mkdir()
    planned = {
        "apps": [{"root": ".", "family": "node", "runner": "npm", "mode": "start",
                  "argv": ["npm", "start"], "declared_in": "package.json#scripts.start"}],
        "gaps": [],
        "beside": {"services": [], "env": {}, "steps": [], "user_vars": []},
        "declared": {"hosts": [], "where": {}},
    }
    monkeypatch.setattr(container, "free_memory", lambda: 16 * 2**30)
    monkeypatch.setattr(runner, "restored", lambda _p, _pl: {
        "needs": [], "setup": [], "files": [], "inputs": {}, "lines": [], "hosts": (), "steps": [],
        "module_setup": {}, "checks": {}, "interpreters": {}, "env": {}, "gaps": [], "builds": [],
        "jvm": [], "jvm_files": [], "keep_root": False, "own": {},
    })
    monkeypatch.setattr(runner, "chains", lambda *_args, **_kw: {"lines": [], "files": [], "hosts": (), "gaps": []})
    monkeypatch.setattr(container, "run_in_container", lambda *a, **kw: {
        "state": "timeout", "cause": "execute timed out", "gaps": [],
    })
    out = runner.run_processes(project, planned, tmp_path / "out")
    assert out["state"] == "timeout"


# -------------------------------------------------------------------------------- C4 & C5: JS driver contracts

def test_c4_webkit_driver_exposes_response_url_guards_listeners_and_handles_svg_links():
    source = (Path(runner.__file__).with_name("webkit.cjs")).read_text(encoding="utf-8")
    assert "url: () => response.url || made.url()" in source
    assert "webkit event error" in source and "webkit message error" in source
    assert "link.href.baseVal" in source


def test_c5_javascript_recorder_guards_dync_and_dynm_for_browser_realms():
    source = (Path(js_observer.__file__).with_name("javascript_record.js")).read_text(encoding="utf-8")
    assert "const wrapCallable =" in source and "const wrapMember =" in source
    assert "helper('__dynC')" in source and "helper('__dynM')" in source
    assert "Function" in source and "'bind'" in source


# -------------------------------------------------------------------------------- C6: node & python specialists

def test_c6_lerna_does_not_overwrite_package_manager_owner_in_plan_runtime():
    """When Lerna < 7 bootstraps beside pnpm, `plan_runtime` keeps `pnpm` as owner and retains its version pin."""
    runtime = node_prep.plan_runtime(
        ["."],
        {"pnpm": ["."], "lerna": ["."]},
        {".": {"engines": {"pnpm": "8.15.0"}}},
        lambda _rel: "",
        [],
    )
    scope = runtime["scopes"]["."]
    assert scope["manager"] == "pnpm"
    assert scope["pnpm"] == {"version": "8.15.0", "declared_in": "./package.json#engines.pnpm"}
    assert scope["failure"] == preparation.base.failure_marker("pnpm", ".")

    lerna_only = node_prep.plan_runtime(["."], {"lerna": ["."]}, {".": {}}, lambda _rel: "", [])
    assert lerna_only["scopes"]["."]["manager"] == "lerna"


def test_c6_mixed_pnpm_lockfile_versions_isolate_corepack_home():
    """A repo mixing a pinned `engines.pnpm` and an unpinned pnpm folder isolates each in its own COREPACK_HOME."""
    files = ["legacy/package.json", "legacy/pnpm-lock.yaml", "modern/package.json", "modern/pnpm-lock.yaml"]
    contents = {
        "legacy/package.json": '{"name":"legacy","engines":{"pnpm":"8.15.0"},"dependencies":{"a":"1.0.0"}}',
        "legacy/pnpm-lock.yaml": "lockfileVersion: '6.0'\n",
        "modern/package.json": '{"name":"modern","dependencies":{"b":"1.0.0"}}',
        "modern/pnpm-lock.yaml": "lockfileVersion: '9.0'\n",
    }
    planned = node_prep.node_prepare(files, lambda rel: contents.get(rel, ""))
    lines = planned["lines"]
    assert any("COREPACK_HOME=" in line and "pnpm@8.15.0" in line and "legacy" in line for line in lines), lines
    assert any("modern" in line and "pnpm@8.15.0" not in line for line in lines), lines


def test_c6_python_uv_locked_unsets_uv_frozen_and_plan_dedupes_extras_and_marks_test_setup(tmp_path):
    """`uv ... --locked` clears `UV_FROZEN` without dropping `UV_FROZEN=1` from `activate()`; `plan()` avoids
    redundant editable installs when `extras` apply, marks `test_setup` failures, and normalizes roots."""
    assert py_prep.command_argv({"argv": ["uv", "run", "--locked", "pytest"]}) == [
        "/usr/bin/env", "-u", "UV_FROZEN", "uv", "run", "--locked", "pytest",
    ]
    assert py_prep.command_argv({"argv": ["uv", "run", "pytest", "--", "--locked"]}) is None
    assert py_prep.command_argv({"argv": ["pytest", "-q"]}) is None

    [bound] = py_prep.install_steps(
        [{"cwd": "./app", "run": "uv sync --locked"}],
        {"app": "/venv/bin/python"},
    )
    assert "export UV_FROZEN=1" in bound["run"]
    assert "/usr/bin/env -u UV_FROZEN uv sync --locked" in bound["run"]

    project = tmp_path / "project"
    app_dir = project / "app"
    app_dir.mkdir(parents=True)
    (app_dir / "pyproject.toml").write_text(
        '[build-system]\nrequires = ["setuptools"]\nbuild-backend = "setuptools.build_meta"\n'
        '[project]\nname = "demo"\nversion = "0.1.0"\n',
        encoding="utf-8",
    )
    planned = {
        "apps": [{
            "root": "./app",
            "family": "python",
            "argv": ["python", "-m", "demo"],
            "extras": ["gui"],
            "verify": [{"runner": "pytest", "argv": ["pytest"], "deps": {"declared_in": "app/pyproject.toml", "requirements": ["pytest"]}}],
        }],
    }
    plan = py_prep.plan(project, planned)
    assert any("-e '/work/app[gui]'" in line for line in plan["lines"])
    assert not any("--no-deps -e /work/app" in line for line in plan["lines"])

    marker = preparation.base.failure_marker("pip", "app")
    assert any("uv pip install -q --python" in line and f"touch {marker}" in line for line in plan["lines"])
    assert py_prep.checks({"root": "app"}, plan) == py_prep.checks({"root": "./app"}, plan)
    assert py_prep.version_lines({"root": "app"}, 0, plan) == py_prep.version_lines({"root": "./app"}, 0, plan)
    assert any("DAODAN-VERSION 0 uv" in line for line in py_prep.version_lines({"root": "app"}, 0, plan))


def test_d079_pilot_records_retain_rust_uv_and_observer_tool_versions():
    """D07.9: candidate run records keep rustc, cargo, uv, observer versions and declared toolchains."""
    import runpy
    from pathlib import Path
    from daodan.core.dynamic import module_runtime, rust as rust_obs
    from daodan.core.preparation import rust as rust_prep

    for tool, ver in (("rustc", "1.99.1"), ("cargo", "1.99.1"), ("uv", "0.11.28")):
        assert module_runtime.version_mark(f"DAODAN-VERSION 2 {tool} {ver}") == (2, tool, ver)
    lines = rust_prep.version_lines({"root": "server", "family": "cargo"}, 3, {})
    assert len(lines) == 2 and "DAODAN-VERSION 3 rustc" in lines[0] and "DAODAN-VERSION 3 cargo" in lines[1]
    assert rust_prep.version_lines({"root": "web", "family": "npm"}, 0, {}) == []
    _, execute, _ = rust_obs.scripts({"runs": [{"root": ".", "argv": ["cargo", "test"]}]})
    assert "versions.txt" in execute

    pilot = runpy.run_path(str(Path(__file__).resolve().parents[1] / "benchmarks/module-runtime/pilot_evidence.py"))
    row = {
        "commit": "pin", "state": "ran", "seconds": 10.0, "kiri_seconds": 9.0,
        "goals": {"base": [{"root": ".", "type": "test", "runner": "pytest", "declared_in": "pyproject.toml", "argv": ["pytest"]}]},
        "apps": [{"root": "server", "declared_in": "Cargo.toml", "state": "not_started",
                  "versions": {"rustc": "1.99.1", "cargo": "1.99.1"}}],
        "declared_toolchains": [{"tool": "python", "version": ">=3.11", "declared_in": "pyproject.toml", "secret": "drop"}],
        "test_only": [{
            "runner": "dynamic-record-python", "state": "ran", "gaps": [],
            "runs": [{"root": ".", "declared_in": "pyproject.toml", "runner": "pytest", "state": "ran",
                      "exit_code": 1, "seconds": 12, "processes": 2, "python": "3.14.6", "python_request": ">=3.11",
                      "versions": {"rustc": "1.99.1"}, "argv": ["pytest"], "raw_log": "private"}],
        }],
        "gaps": [],
    }
    projected = pilot["project"]("demo", "rev1", row, assisted=False)
    assert projected["apps"][0]["versions"] == {"rustc": "1.99.1", "cargo": "1.99.1"}
    assert projected["declared_toolchains"] == [{"tool": "python", "version": ">=3.11", "declared_in": "pyproject.toml"}]
    [obs_run] = projected["other_tests"][0]["runs"]
    assert obs_run["python"] == "3.14.6" and obs_run["python_request"] == ">=3.11"
    assert obs_run["versions"] == {"rustc": "1.99.1"} and "raw_log" not in obs_run

    assisted = pilot["project"]("demo", "rev1", {**row, "discovery": {"state": "failed"}, "planner_fallback": "failed"}, assisted=True)
    assert "argv" not in str(assisted)
    assert assisted["other_tests"][0]["runs"][0]["python"] == "3.14.6"


def test_find_modules_fresh_reuses_partial_host_review_and_reruns_on_engine_failure(tmp_path, monkeypatch):
    """R-0021 (F8): a partial host review (`box_hosts_unanswered`) must keep `FindModules` fresh, while a missing
    review after enabling `DAODAN_TASK_HOSTS` or an engine failure (`box_engine_failed`) invalidates it."""
    from types import SimpleNamespace
    from daodan.core import delegated_tasks, modules, pipeline, premap, snapshot, technologies, ui_context
    from daodan.core.delegated_tasks import hosts, runnable, stack_review
    from daodan.core.stack_recognition import publish_record

    project = tmp_path / "proj"
    project.mkdir()
    (project / "a.py").write_text("x = 1\n", encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest)
    graph = modules.sync_with_premap(manifest, record)
    graph_path = modules.graph_name(manifest)
    tech = {"inputs_digest": "tech-digest-1", "technologies": []}

    monkeypatch.setattr(premap, "current", lambda _m, runner=None: record)
    monkeypatch.setattr(modules, "graph_state", lambda _m, record=None: {"state": "fresh", "graph": str(graph_path)})
    monkeypatch.setattr(technologies, "fresh", lambda _m, facts=None: tech)
    monkeypatch.setattr(stack_review, "state", lambda _m, records=None: "fresh")
    monkeypatch.setattr(runnable, "state", lambda _m, graph=None, premap_record=None: "fresh")
    monkeypatch.setattr(runnable, "recorded", lambda _m: {"state": "ran"})
    monkeypatch.setattr(ui_context, "state", lambda _m, graph=None, tech_record=None: "fresh")

    ctx = SimpleNamespace(manifest=manifest, runner=None)
    setting = '{"engine":"remote","endpoint":"analysis"}'
    monkeypatch.setenv("DAODAN_TASK_HOSTS", setting)
    assert pipeline.FindModules.fresh(ctx) is None

    digest = delegated_tasks.digest(hosts.TASK, tech["inputs_digest"], setting)
    base_review = {"schema": delegated_tasks.SCHEMA, "box": hosts.NAME, "version": hosts.TASK.version,
                   "digest": digest, "output": {"proposals": []}}
    publish_record(hosts.path(manifest), {
        **base_review, "state": "ran",
        "gaps": [{"kind": "box_hosts_unanswered", "detail": "1 sites have no review"}],
    })
    summary = pipeline.FindModules.fresh(ctx)
    assert summary is not None and summary["hosts_ready"] is True

    publish_record(hosts.path(manifest), {**base_review, "state": "stub", "gaps": []})
    assert pipeline.FindModules.fresh(ctx) is None

    publish_record(hosts.path(manifest), {
        **base_review, "state": "ran",
        "gaps": [{"kind": "box_engine_failed", "detail": "endpoint timeout"}],
    })
    assert pipeline.FindModules.fresh(ctx) is None
