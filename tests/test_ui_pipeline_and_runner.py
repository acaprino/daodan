"""Tests for `daodan.core.ui_context`, deterministic UI visual nodes, `no_ui` Chromium guard, and `dynamic.runner`.

Covers:
1. Pre-Step-7 `ContextPacket` extraction and cached `ui.json` (< 5 ms read, zero secrets, zero host execution).
2. `FindModules` pipeline wiring and freshness tracking for `ui.json`.
3. Deterministic `dispositivo`, `applicazione`, and `schermata` nodes in `visual.build_envelope` (without `controllo`).
4. `no_ui` Chromium/Playwright guard in `dynamic.app` and `pipeline.plan` when `ui.json` has `state == "ran"`,
   preserving 100% backward compatibility in `state == "stub"`.
5. Extracted Playwright-free generic container runner in `daodan.core.dynamic.runner`.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path
from unittest import mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan import ui
from daodan.core import app_view
from daodan.core import container
from daodan.core import mcp_service
from daodan.core import node_model
from daodan.core import pipeline
from daodan.core import premap
from daodan.core import preparation
from daodan.core import ui_context
from daodan.core import visual
from daodan.core.dynamic import app, runner
from daodan.core.pipeline import plan as pipeline_plan
from daodan.core.snapshot_store import open_snapshot, resolve_run_snapshot
from test_codebase_map_dynamic_javascript import Played, write


def _git_commit(project: Path) -> None:
    for cmd in (
        ["git", "init", "-q"],
        ["git", "add", "-A"],
        ["git", "-c", "user.name=test", "-c", "user.email=test@example.com", "commit", "-qm", "fixture"],
    ):
        subprocess.run(cmd, cwd=project, check=True, capture_output=True)


def _start(root: str, mode: str = "start", runner_name: str = "npm", port: int | None = None,
           surface: str | None = None) -> dict:
    entry = {
        "root": root,
        "mode": mode,
        "runner": runner_name,
        "argv": [runner_name, "run", mode],
        "declared_in": f"{root}/package.json#scripts.{mode}" if root != "." else f"package.json#scripts.{mode}",
        "port": port,
        "needs_build": False,
    }
    if surface is not None:
        entry["surface"] = surface
    return entry


def _ready_app_json(port: int = 3000) -> str:
    return json.dumps({
        "state": "ready", "address": f"http://127.0.0.1:{port}", "port": port,
        "seconds": 2, "stopped": "term", "left": [],
    })


# ---------------------------------------------------------------------------
# 1. ui_context: ContextPacket, secret filtering, caching, and FindModules
# ---------------------------------------------------------------------------

def test_ui_context_build_packet_excludes_secrets_and_never_executes_project_code(tmp_path: Path) -> None:
    project = tmp_path / "shop"
    marker = project / "host_exec_marker.txt"
    write(project, {
        "package.json": json.dumps({
            "name": "shop-web",
            "scripts": {"dev": "vite --port 5173", "build": "vite build"},
            "dependencies": {"react": "^18.3.0", "react-dom": "^18.3.0"},
            "devDependencies": {"vite": "^5.0.0"},
        }),
        "README.md": "# Shop\n\n## Run\n\n```sh\nnpm run dev\n```\n",
        "Dockerfile": "FROM node:20\nWORKDIR /app\nEXPOSE 5173\nCMD [\"npm\", \"run\", \"dev\"]\n",
        "setup.py": f"from pathlib import Path\nPath({str(marker)!r}).write_text('ran')\n",
        ".env": "API_SECRET=ultra-sensitive-token-999\n",
        "src/App.tsx": "export function App() { return <button>Buy</button>; }\n",
    })
    _git_commit(project)
    service = mcp_service.MapService(project)
    service.create_run(".", "r1", engine=False)
    manifest = resolve_run_snapshot(
        project / ".daodan/map/runs/r1",
        json.loads((project / ".daodan/map/runs/r1/state.json").read_text(encoding="utf-8")),
    )

    packet = ui_context.build_packet(manifest)
    serialized = json.dumps(packet.to_dict())

    assert packet.to_dict()["schema"] == ui.CONTEXT_SCHEMA
    assert not marker.exists(), "project code must never execute on host"
    assert "ultra-sensitive-token-999" not in serialized
    assert ".env" not in packet.paths
    snippet_paths = {s.path for s in packet.files}
    assert {"package.json", "README.md", "Dockerfile"} <= snippet_paths
    pkg_snippet = next(s.content for s in packet.files if s.path == "package.json")
    assert '"dev": "vite --port 5173"' in pkg_snippet


def test_ui_context_ensure_caches_stub_and_custom_model_and_reads_fast(tmp_path: Path) -> None:
    project = tmp_path / "app"
    write(project, {
        "package.json": json.dumps({"name": "demo", "scripts": {"dev": "vite"}, "dependencies": {"react": "^18"}}),
        "src/index.tsx": "export const x = 1;\n",
    })
    _git_commit(project)
    service = mcp_service.MapService(project)
    service.create_run(".", "r1", engine=False)
    manifest = resolve_run_snapshot(
        project / ".daodan/map/runs/r1",
        json.loads((project / ".daodan/map/runs/r1/state.json").read_text(encoding="utf-8")),
    )

    # create_run runs FindModules, so ui.json is already materialized as fresh stub.
    assert ui_context.state(manifest) == "fresh"
    ui_context.path(manifest).unlink()
    assert ui_context.state(manifest) == "missing"
    assert ui_context.recorded(manifest)["state"] == "missing"

    stub_rec = ui_context.ensure(manifest)
    assert stub_rec["state"] == "stub"
    assert stub_rec["targets"] == []
    assert any(g["kind"] == ui.STUB_GAP_KIND for g in stub_rec["gaps"])
    assert ui_context.state(manifest) == "fresh"

    def fake_model(stack, *, context=None, root=None):
        assert context is not None
        target = ui.UITarget(
            name="Demo Web",
            technology="react",
            kind="app",
            surface="web",
            root=".",
            command=ui.StartCommand(argv=("npm", "run", "dev"), cwd=".", port=5173),
        )
        return (target,), ()

    ran_rec = ui_context.ensure(manifest, model=fake_model)
    assert ran_rec["state"] == "ran"
    assert len(ran_rec["targets"]) == 1
    assert ran_rec["targets"][0]["name"] == "Demo Web"
    assert ui_context.state(manifest) == "fresh"

    # Re-calling ensure without model on unchanged inputs keeps the fresh ran record.
    kept = ui_context.ensure(manifest)
    assert kept["state"] == "ran"
    assert kept["targets"] == ran_rec["targets"]

    # Cached read budget: well under 5 ms (measured over 10 consecutive reads).
    start = time.perf_counter()
    for _ in range(10):
        rec = ui_context.recorded(manifest)
        assert rec["state"] == "ran"
    avg_ms = ((time.perf_counter() - start) / 10) * 1000
    assert avg_ms < 5.0, f"ui_context.recorded took {avg_ms:.2f} ms (budget < 5 ms)"


def test_find_modules_writes_ui_json_and_tracks_freshness(tmp_path: Path) -> None:
    project = tmp_path / "pipe"
    write(project, {
        "pyproject.toml": '[project]\nname = "pipe"\nversion = "0.1.0"\n',
        "src/main.py": "def run():\n    return 1\n",
    })
    _git_commit(project)
    service = mcp_service.MapService(project)
    service.create_run(".", "r1", engine=False)
    manifest = resolve_run_snapshot(
        project / ".daodan/map/runs/r1",
        json.loads((project / ".daodan/map/runs/r1/state.json").read_text(encoding="utf-8")),
    )

    first = pipeline.run(manifest, stop="find_modules", fast_scan=True)
    assert "find_modules" in first
    assert ui_context.path(manifest).is_file()
    assert ui_context.recorded(manifest)["state"] == "stub"

    seen: list[dict] = []
    pipeline.run(manifest, listeners=[seen.append], stop="find_modules", fast_scan=True)
    fm_events = [e for e in seen if e.get("step") == "find_modules" and e["kind"].startswith("step.")]
    assert [e["kind"] for e in fm_events] == ["step.skipped"]

    # Removing ui.json invalidates FindModules freshness and regenerates it.
    ui_context.path(manifest).unlink()
    seen2: list[dict] = []
    pipeline.run(manifest, listeners=[seen2.append], stop="find_modules", fast_scan=True)
    fm_events2 = [e for e in seen2 if e.get("step") == "find_modules" and e["kind"].startswith("step.")]
    assert [e["kind"] for e in fm_events2] == ["step.started", "step.finished"]
    assert ui_context.path(manifest).is_file()


# ---------------------------------------------------------------------------
# 2. Deterministic dispositivo / applicazione / schermata nodes in visual.py
# ---------------------------------------------------------------------------

def test_visual_envelope_materializes_deterministic_ui_nodes_without_controllo(tmp_path: Path) -> None:
    project = tmp_path / "multi-ui"
    write(project, {
        "web/package.json": json.dumps({"name": "shop-web", "version": "1.0.0", "scripts": {"dev": "vite"}}),
        "web/checkout.tsx": (
            "function pay() {}\n"
            "function cancel() {}\n"
            "export function Checkout() {\n"
            "  return <main><button onClick={pay}>Pay</button><button onClick={cancel}>Cancel</button></main>;\n"
            "}\n"
        ),
        "cli/pyproject.toml": '[project]\nname = "ops-cli"\nversion = "0.1.0"\n',
        "cli/app.py": "def run():\n    return 0\n",
    })
    _git_commit(project)
    service = mcp_service.MapService(project)
    service.create_run(".", "u1", engine=False)
    service.flows("u1", rules=[])
    run_dir = project / ".daodan/map/runs/u1"
    manifest = resolve_run_snapshot(run_dir, json.loads((run_dir / "state.json").read_text(encoding="utf-8")))

    # Stub state: zero synthetic dispositivo/applicazione/schermata nodes.
    ui_context.ensure(manifest)
    stub_env = visual.build_envelope(run_dir)
    visual.validate_envelope(stub_env)
    assert not any(e["type"] in ("dispositivo", "applicazione", "schermata") for e in stub_env["entities"])
    stamp_before = visual.inputs_stamp(run_dir)

    # Ran state with web + tui targets: deterministic dispositivo -> applicazione -> schermata hierarchy.
    def model(_stack, *, context=None, root=None):
        return (
            ui.UITarget(name="Shop Web", technology="react", kind="app", surface="web", root="web"),
            ui.UITarget(name="Ops TUI", technology="textual", kind="app", surface="tui", root="cli"),
        ), ()

    ui_context.ensure(manifest, model=model)
    stamp_after = visual.inputs_stamp(run_dir)
    assert stamp_after != stamp_before

    env = visual.build_envelope(run_dir)
    visual.validate_envelope(env)
    refs = {e["ref"]: e for e in env["entities"]}

    # No 'controllo' species exists in node_model or envelope.
    assert "controllo" not in node_model.SPECIES
    assert all(e["species"] in node_model.SPECIES for e in env["entities"])
    assert all("nature" not in e for e in env["entities"])

    # Devices materialized for web (Browser) and tui (Terminale).
    assert refs["dispositivo:browser"]["species"] == "dispositivo"
    assert refs["dispositivo:terminale"]["species"] == "dispositivo"

    # Applications materialized with nature 'persone' and concrete=True.
    apps = [e for e in env["entities"] if e["type"] == "applicazione"]
    assert {a["name"] for a in apps} == {"Shop Web", "Ops TUI"}
    for a in apps:
        assert a["species"] == "applicazione"
        assert a["concrete"] is True
        assert node_model.natures(a["species"], a["location"]) == ["persone"]

    # Multiple controls in web/checkout.tsx collapse into ONE schermata carrying both flows (no button nodes!).
    screens = [e for e in env["entities"] if e["type"] == "schermata"]
    web_screens = [s for s in screens if s.get("root") == "web"]
    assert len(web_screens) == 1
    assert len(web_screens[0]["flows"]) == 2
    assert web_screens[0]["species"] == "schermata"
    assert node_model.natures(web_screens[0]["species"], web_screens[0]["location"]) == ["persone"]

    # TUI app with no static routes still gets one deterministic entry schermata.
    cli_screens = [s for s in screens if s.get("root") == "cli"]
    assert len(cli_screens) == 1
    assert "principale" in cli_screens[0]["name"].lower()

    # Code-level app_view graph remains clean and unaffected by UI/system-map nodes.
    code_graph = app_view.graph(env)
    assert not any(n["kind"] in ("dispositivo", "applicazione", "schermata") for n in code_graph["nodes"])


# ---------------------------------------------------------------------------
# 3. no_ui Chromium guard in dynamic.app and pipeline.plan
# ---------------------------------------------------------------------------

def test_no_ui_modules_skip_browser_exploration_and_chromium_installation(tmp_path: Path) -> None:
    record = {"starts": [_start("api", "start", port=8000)]}
    ran_no_ui = {"schema": ui.SCHEMA, "state": "ran", "targets": [], "gaps": []}

    # Browser explore=True skips no_ui starts completely (zero 4 GiB browser container).
    planned_explore = app.plan(record, explore=True, ui_record=ran_no_ui)
    assert planned_explore["apps"] == []
    assert planned_explore["no_ui"] == ["api"]

    # Non-browser explore=False still plans api as a non-UI service without Playwright/Chromium.
    planned_service = app.plan(record, explore=False, ui_record=ran_no_ui)
    assert len(planned_service["apps"]) == 1
    assert planned_service["apps"][0]["surface"] is None
    assert planned_service["apps"][0]["ui_status"] == "no_ui"
    assert planned_service["apps"][0]["explore"] is False

    prepare, execute = app.scripts(planned_service, [])
    assert "playwright" not in prepare
    assert "chrome-headless-shell" not in prepare
    assert "explore.cjs" not in execute
    assert "app.cjs" in execute

    # Even if a caller passes explore=True on a plan whose apps all have explore=False, no browser is carried.
    played = Played({"app-0.json": _ready_app_json(8000)}, {"execute.log": "DAODAN-APP 0 exit 0 3\n"})
    project = write(tmp_path / "proj", {"api/package.json": '{"name":"api"}\n'})
    forced = {**planned_service, "explore": True}
    with mock.patch.object(container, "run_in_container", played), \
            mock.patch.object(container, "free_memory", return_value=64 * 2**30), \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        seen = app.observe(project, forced, tmp_path / "runs")
        inputs = played.given["inputs"]()
    assert seen["state"] == "ran" and seen["apps"][0]["state"] == "ready"
    assert seen["gaps"] == []
    assert f"{app.IN}/{app.BROWSER[2]}" not in inputs
    assert f"{app.IN}/explore.cjs" not in inputs
    assert "PLAYWRIGHT_BROWSERS_PATH" not in played.given["env"]
    assert played.given["keep_root"] is False


def test_mixed_monorepo_explores_only_app_ui_and_preserves_stub_behavior(tmp_path: Path) -> None:
    record = {"starts": [_start("api", "start", port=8000), _start("web", "dev", port=5173)]}
    ran_mixed = {
        "schema": ui.SCHEMA,
        "state": "ran",
        "targets": [{"root": "web", "surface": "web", "kind": "app", "technology": "react"}],
        "gaps": [],
    }
    stub_rec = {"schema": ui.SCHEMA, "state": "stub", "targets": [], "gaps": [{"kind": ui.STUB_GAP_KIND, "detail": "stub"}]}

    # Ran: only web is planned for browser exploration; api is recorded in no_ui.
    planned_ran = app.plan(record, explore=True, ui_record=ran_mixed)
    assert [a["root"] for a in planned_ran["apps"]] == ["web"]
    assert planned_ran["apps"][0]["ui_status"] == "app_ui"
    assert planned_ran["apps"][0]["explore"] is True
    assert planned_ran["no_ui"] == ["api"]

    # Mixed script plan (one no_ui service + one app_ui): api runs app.cjs, web runs explore.cjs.
    mixed_scripts_plan = {
        "apps": [
            {**_start("api", "start", port=8000), "family": "node", "surface": None, "explore": False},
            {**_start("web", "dev", port=5173), "family": "node", "surface": "web", "explore": True},
        ],
        "gaps": [],
        "roots": ["api", "web"],
        "toolchains": [],
        "explore": True,
        "seeds": [],
        "beside": {},
    }
    prepare, execute = app.scripts(mixed_scripts_plan, [])
    assert "playwright-core" in prepare
    driver_lines = [line for line in execute.splitlines() if f"node {app.IN}/" in line]
    assert len(driver_lines) == 2
    assert "app.cjs" in driver_lines[0] and "/work/api" in driver_lines[0]
    assert "explore.cjs" in driver_lines[1] and "/work/web" in driver_lines[1]

    # Stub: both api and web remain planned identically to legacy behavior.
    planned_stub = app.plan(record, explore=True, ui_record=stub_rec)
    assert [a["root"] for a in planned_stub["apps"]] == ["api", "web"]
    assert "no_ui" not in planned_stub


def test_plan_found_excludes_no_ui_starts_from_explore_actions(tmp_path: Path) -> None:
    project = tmp_path / "mono"
    write(project, {
        "api/package.json": json.dumps({"name": "api", "scripts": {"start": "node server.js"}}),
        "api/server.js": "console.log('api');\n",
        "web/package.json": json.dumps({"name": "web", "scripts": {"dev": "vite"}}),
        "web/index.js": "console.log('web');\n",
    })
    _git_commit(project)
    service = mcp_service.MapService(project)
    service.create_run(".", "p1", engine=False)
    manifest = resolve_run_snapshot(
        project / ".daodan/map/runs/p1",
        json.loads((project / ".daodan/map/runs/p1/state.json").read_text(encoding="utf-8")),
    )
    premap.ensure(manifest)

    def only_web(_stack, *, context=None, root=None):
        return (ui.UITarget(name="Web", technology="vite", kind="app", surface="web", root="web"),), ()

    ui_context.ensure(manifest, model=only_web)
    found = pipeline_plan._found(manifest, {}, {}, [], lambda *_: None)
    explore_roots = [action["target"]["root"] for action in found.get("explore", [])]
    assert explore_roots == ["web"]


def test_ui_record_deferred_surface_emits_deferred_gap() -> None:
    record = {"starts": [_start("cli", "start")]}
    ran_tui = {
        "schema": ui.SCHEMA,
        "state": "ran",
        "targets": [{"root": "cli", "surface": "tui", "kind": "app", "technology": "textual"}],
        "gaps": [],
    }
    planned = app.plan(record, explore=True, ui_record=ran_tui)
    assert planned["apps"] == []
    assert any(g["kind"] == "ui_execution_deferred:tui" and g["root"] == "cli" for g in planned["gaps"])


# ---------------------------------------------------------------------------
# 4. Extracted generic container process runner (`daodan.core.dynamic.runner`)
# ---------------------------------------------------------------------------

def test_runner_runs_non_ui_service_without_playwright_or_browser_assets(tmp_path: Path) -> None:
    project = write(tmp_path / "svc", {"api/package.json": '{"name":"api"}\n'})
    planned = {
        "apps": [{**_start("api", "start", port=8080), "family": "node"}],
        "gaps": [],
        "roots": ["api"],
        "toolchains": [],
        "beside": {},
    }
    prepare, execute = runner.build_scripts(planned, [])
    assert "playwright" not in prepare
    assert "chrome-headless-shell" not in prepare
    assert "explore.cjs" not in execute
    assert "app.cjs" in execute

    played = Played({"app-0.json": _ready_app_json(8080)}, {"execute.log": "DAODAN-APP 0 exit 0 5\n"})
    with mock.patch.object(container, "run_in_container", played), \
            mock.patch.object(container, "free_memory", return_value=64 * 2**30), \
            mock.patch.object(preparation, "fetched", lambda url, digest, name: Path(name)):
        result = runner.run_processes(project, planned, tmp_path / "out")
        inputs = played.given["inputs"]()
    assert result["state"] == "ran"
    assert result["gaps"] == []
    assert result["apps"][0]["state"] == "ready"
    assert result["apps"][0]["port"] == 8080
    assert f"{runner.IN}/app.cjs" in inputs
    assert f"{runner.IN}/{app.BROWSER[2]}" not in inputs
    assert played.given["keep_root"] is False


@pytest.mark.parametrize(
    ("built", "app_payload", "expected_state", "expected_gap"),
    [
        ("2", None, "not_started", "build_failed"),
        ("0", None, "not_started", "app_not_started"),
        ("0", {"state": "exited", "exit": 1, "tail": "boom"}, "not_started", "app_not_started"),
        ("0", {"state": "not_ready", "port": 8080, "tail": "slow"}, "not_started", "not_ready"),
        ("0", {"state": "no_address", "tail": "silent"}, "not_started", "port_not_declared"),
        ("0", {"state": "ready", "port": 8080, "left": ["pid 42"]}, "ready", "app_not_stopped"),
    ],
    ids=["build_failed", "missing_driver_json", "exited", "not_ready", "no_address", "left_running"],
)
def test_runner_outcome_parses_process_states(
    tmp_path: Path,
    built: str,
    app_payload: dict | None,
    expected_state: str,
    expected_gap: str,
) -> None:
    entry = {**_start("api", "start", port=8080), "build": {"root": "api", "runner": "npm", "argv": ["npm", "run", "build"], "declared_in": "api/package.json#scripts.build"}}
    if app_payload is not None:
        (tmp_path / "app-0.json").write_text(json.dumps(app_payload), encoding="utf-8")
    out_entry, gaps = runner.outcome(entry, 0, built, "ran", tmp_path)
    assert out_entry["state"] == expected_state
    assert [g["kind"] for g in gaps] == [expected_gap]


def test_app_reexports_runner_surface_for_backward_compatibility() -> None:
    assert app.DRIVER == runner.DRIVER
    assert app.family is runner.family
    assert app._restored is runner.restored
    assert app._command is runner.command_text
    assert app._beside is runner.beside
    assert app._image_service is runner.image_service
    assert app._merge_services is runner.merge_services


def test_record_drops_stale_controls_for_folders_classified_no_ui(tmp_path: Path) -> None:
    from daodan.core import observed_entries
    manifest = tmp_path / "manifest.sqlite"
    observed_entries.write(manifest, [
        {"root": "api", "digest": "d1", "declared_in": "api/package.json#scripts.start", "pages": [{"url": "/"}]},
        {"root": "web", "digest": "d1", "declared_in": "web/package.json#scripts.dev", "pages": [{"url": "/"}]},
    ])
    kept = app.record(manifest, {"apps": [], "no_ui": ["api"]}, tmp_path / "out", "d1")
    assert kept == 0
    saved = json.loads(manifest.with_name(observed_entries.FILE).read_text(encoding="utf-8"))["apps"]
    assert [item["root"] for item in saved] == ["web"]


def test_runner_handles_process_entry_without_port_key(tmp_path: Path) -> None:
    entry = {
        "root": "worker",
        "mode": "start",
        "runner": "npm",
        "argv": ["npm", "run", "start"],
        "declared_in": "worker/package.json#scripts.start",
        "family": "node",
    }
    prepare, execute = runner.build_scripts({"apps": [entry], "gaps": [], "roots": ["worker"], "toolchains": []}, [])
    assert "playwright" not in prepare
    assert "app.cjs" in execute
    (tmp_path / "app-0.json").write_text(json.dumps({"state": "not_ready", "port": 9000, "tail": "timeout"}), encoding="utf-8")
    out_entry, gaps = runner.outcome(entry, 0, "0", "ran", tmp_path)
    assert out_entry["state"] == "not_started"
    assert [g["kind"] for g in gaps] == ["not_ready"] and "9000" in gaps[0]["detail"]


# ---------------------------------------------------------------------------
# 5. Phase 3A: ui.json validated commands -> unpreselected `proposto` starts
# ---------------------------------------------------------------------------

def test_ui_json_commands_bridge_into_plan_and_dynamic_as_unpreselected_proposto(tmp_path: Path) -> None:
    from daodan.core import commands, dynamic

    project = tmp_path / "streamlit-mono"
    write(project, {
        "dashboard/pyproject.toml": '[project]\nname = "dashboard"\nversion = "0.1.0"\ndependencies = ["streamlit>=1.35"]\n',
        "dashboard/app.py": "import streamlit as st\nst.title('Ops')\n",
        "web/package.json": json.dumps({
            "name": "web",
            "scripts": {"dev": "vite", "storybook": "storybook dev -p 6006"},
        }),
        "web/index.js": "console.log('web');\n",
    })
    _git_commit(project)
    service = mcp_service.MapService(project)
    service.create_run(".", "u3", engine=False)
    manifest = resolve_run_snapshot(
        project / ".daodan/map/runs/u3",
        json.loads((project / ".daodan/map/runs/u3/state.json").read_text(encoding="utf-8")),
    )
    premap.ensure(manifest)

    def model(_stack, *, context=None, root=None):
        return (
            ui.UITarget(
                name="Dashboard",
                technology="streamlit",
                kind="app",
                surface="web",
                root="dashboard",
                command=ui.StartCommand(
                    argv=("streamlit", "run", "app.py", "--server.headless", "true"),
                    cwd="dashboard",
                    port=8501,
                ),
            ),
            ui.UITarget(
                name="Web",
                technology="vite",
                kind="app",
                surface="web",
                root="web",
                command=ui.StartCommand(argv=("npm", "run", "dev"), cwd="web", port=5173),
            ),
            ui.UITarget(
                name="Storybook",
                technology="storybook",
                kind="workbench",
                surface="web",
                root="web",
                command=ui.StartCommand(argv=("npm", "run", "storybook"), cwd="web", port=6006),
            ),
        ), ()

    ui_rec = ui_context.ensure(manifest, model=model)
    assert ui_rec["state"] == "ran"

    # plan._found surfaces dashboard with its unpreselected `proposto` command and never auto-chooses it.
    found = pipeline_plan._found(manifest, {}, {}, [], lambda *_: None)
    by_root = {action["target"]["root"]: action for action in found.get("explore", [])}
    assert set(by_root) == {"dashboard", "web"}
    dash_alts = by_root["dashboard"]["alternatives"]
    assert len(dash_alts) == 1
    assert dash_alts[0]["argv"] == ["streamlit", "run", "app.py", "--server.headless", "true"]
    assert dash_alts[0]["grade"] == "proposto"
    assert dash_alts[0]["proposed_by"] == ui_context.PROPOSED_BY
    assert dash_alts[0]["preselected"] is False
    assert dash_alts[0]["chosen"] is False
    assert "argv" not in by_root["dashboard"]["target"]  # never auto-chosen by app.chosen

    # Multiple targets in `web` get distinct declared_in tags without colliding; duplicate manifest argv is skipped.
    web_alts = by_root["web"]["alternatives"]
    sb_alt = next(a for a in web_alts if a["argv"] == ["npm", "run", "storybook"])
    assert sb_alt["declared_in"] == "ui.json#workbench"
    assert sb_alt["grade"] == "proposto"
    assert sb_alt["preselected"] is False

    # Preselection never includes `proposto`; explicit user pick selects exact argv in app.plan.
    base_record = json.loads(premap.path(manifest).read_text(encoding="utf-8"))
    merged = ui_context.merge_proposed_starts(base_record, ui_rec)
    offered = dynamic.offered(None, merged)
    assert "dashboard" not in {one["root"] for one in dynamic.preselected(offered)}
    assert "dashboard" not in app.chosen(merged)

    choice = [{
        "kind": "starts",
        "root": "dashboard",
        "source": "assistant",
        "declared_in": "ui.json#app",
        "argv": ["streamlit", "run", "app.py", "--server.headless", "true"],
    }]
    picks = dynamic.picked(offered, choice)
    planned = app.plan(merged, explore=True, picked=picks, ui_record=ui_rec)
    assert [a["root"] for a in planned["apps"]] == ["dashboard"]
    assert planned["apps"][0]["argv"] == ["streamlit", "run", "app.py", "--server.headless", "true"]
    assert planned["apps"][0]["port"] == 8501

    # Confirmed user start in the same folder prevents ui.json proposal from duplicating/overriding it.
    proj_key = str(project.resolve())
    commands.set(proj_key, {"kind": "starts", "root": "dashboard", "argv": ["python", "-m", "streamlit", "run", "app.py"]}, "user")
    try:
        user_merged = ui_context.merge_proposed_starts(commands.merged(base_record, proj_key), ui_rec)
        dash_starts = [s for s in user_merged["starts"] if s["root"] == "dashboard"]
        assert len(dash_starts) == 1 and dash_starts[0]["by"] == "user"
    finally:
        commands.HELD.clear()

    # Tampered ui.json with shell chaining is defensively rejected on read by proposed_starts.
    tampered = {
        "schema": ui.SCHEMA,
        "state": "ran",
        "targets": [{
            "root": "dashboard",
            "surface": "web",
            "kind": "app",
            "technology": "streamlit",
            "command": {"argv": ["streamlit", "run", "app.py", "&&", "id"], "cwd": "dashboard", "port": 8501},
        }],
        "gaps": [],
    }
    assert ui_context.proposed_starts(tampered) == []


def test_ui_context_ensure_uses_env_llama_server_and_upgrades_cached_stub(tmp_path: Path, monkeypatch) -> None:
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    import threading

    project = tmp_path / "env-llama"
    write(project, {
        "package.json": json.dumps({"name": "demo", "scripts": {"dev": "vite"}, "dependencies": {"react": "^18"}}),
        "src/App.tsx": "export function App() { return null; }\n",
    })
    _git_commit(project)
    service = mcp_service.MapService(project)
    service.create_run(".", "e1", engine=False)
    manifest = resolve_run_snapshot(
        project / ".daodan/map/runs/e1",
        json.loads((project / ".daodan/map/runs/e1/state.json").read_text(encoding="utf-8")),
    )

    monkeypatch.delenv(ui.ENV_URL, raising=False)
    stub = ui_context.ensure(manifest)
    assert stub["state"] == "stub"

    calls = {"count": 0}

    class FakeLlama(BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # noqa: A002
            return

        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            self.rfile.read(length)
            calls["count"] += 1
            body = {
                "choices": [{
                    "message": {
                        "content": json.dumps({
                            "targets": [{
                                "name": "Demo",
                                "technology": "react",
                                "kind": "app",
                                "surface": "web",
                                "root": ".",
                                "command": {"argv": ["npm", "run", "dev"], "cwd": ".", "port": 5173},
                            }],
                            "gaps": [],
                        })
                    }
                }]
            }
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(body).encode("utf-8"))

    server = ThreadingHTTPServer(("127.0.0.1", 0), FakeLlama)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        monkeypatch.setenv(ui.ENV_URL, f"http://127.0.0.1:{port}")
        upgraded = ui_context.ensure(manifest)
        assert upgraded["state"] == "ran"
        assert calls["count"] == 1
        assert upgraded["targets"][0]["command"]["argv"] == ["npm", "run", "dev"]

        # Second call with same inputs reuses cached 'ran' ui.json without calling llama-server again.
        cached = ui_context.ensure(manifest)
        assert cached["state"] == "ran"
        assert calls["count"] == 1
    finally:
        server.shutdown()
        server.server_close()
