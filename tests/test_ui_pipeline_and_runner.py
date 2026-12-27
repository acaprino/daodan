"""Tests for `daodan.core.ui_context`, deterministic UI visual nodes, the starts a UI answer decides, and `dynamic.runner`.

Covers:
1. Pre-Step-7 `ContextPacket` extraction and cached `ui.json` (< 5 ms read, zero secrets, zero host execution).
2. `FindModules` pipeline wiring and freshness tracking for `ui.json`.
3. Deterministic `dispositivo`, `applicazione`, and `schermata` nodes in `visual.build_envelope` (without `controllo`).
4. What a `ui.json` with `state == "ran"` decides in `dynamic.app` and `pipeline.plan`: the surface of the folders it
   names, nothing of the others.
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
from daodan.core import snapshot
from daodan.core import ui_context
from daodan.core import visual
from daodan.core.dynamic import app, runner
from daodan.core.pipeline import plan as pipeline_plan
from daodan.core.snapshot_store import logical_digest, open_snapshot, resolve_run_snapshot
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

def test_ui_context_build_packet_names_every_file_and_never_executes_project_code(tmp_path: Path) -> None:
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
        "service.env": "DB_PASSWORD=top-secret-service-999\n",
        "docker-compose.env": "DB_PASSWORD=private-compose-999\n",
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
    assert "top-secret-service-999" not in serialized
    assert "private-compose-999" not in serialized
    # an environment file is a file of the project as any other (the owner's rule of 10 December 2026): the packet
    # names it; its text is no snippet, and Secretlint masks the prompt where it leaves for the model
    assert {".env", "service.env", "docker-compose.env"} <= set(packet.paths)
    snippet_paths = {s.path for s in packet.files}
    assert {"package.json", "README.md", "Dockerfile"} <= snippet_paths
    pkg_snippet = next(s.content for s in packet.files if s.path == "package.json")
    assert '"dev": "vite --port 5173"' in pkg_snippet


@pytest.mark.parametrize("kept", [12, 20, 36])
def test_a_file_is_checked_whole_before_the_ui_packet_cuts_it(tmp_path: Path, kept: int) -> None:
    """The packet keeps the first `MAX_COMPOSE_CHARS` of a Compose file. A token that the cut leaves in part is no
    longer of its shape, so each file is checked whole, under its own name, before it is cut."""
    from secret_formats import BY_NAME

    from daodan.ui import packet as ui_packet

    token = BY_NAME["github-classic-pat"].value(f"ui-cut/{kept}")
    head = "services:\n  web:\n    image: node:20\n    environment:\n      GITHUB_TOKEN: "
    filler = "# " + "x" * (ui_packet.MAX_COMPOSE_CHARS - len(head) - kept - 3) + "\n"
    compose = filler + head + token + "\n"
    assert compose[:ui_packet.MAX_COMPOSE_CHARS].endswith(head + token[:kept])
    project = tmp_path / "cut"
    write(project, {
        "package.json": json.dumps({"name": "cut", "scripts": {"dev": "vite"}, "dependencies": {"react": "^18"}}),
        "compose.yaml": compose,
    })
    _git_commit(project)
    service = mcp_service.MapService(project)
    service.create_run(".", "c1", engine=False)
    manifest = resolve_run_snapshot(
        project / ".daodan/map/runs/c1",
        json.loads((project / ".daodan/map/runs/c1/state.json").read_text(encoding="utf-8")),
    )

    packet = ui_context.build_packet(manifest)
    snippet = next(s.content for s in packet.files if s.path == "compose.yaml")
    assert snippet.endswith("GITHUB_TOKEN: " + "*" * kept)
    assert token[4:kept] not in json.dumps(packet.to_dict())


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
    assert "model" not in ran_rec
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


class _UIAnswer:
    """An engine that names one interface and counts its calls."""
    NAME = "remote"

    def __init__(self) -> None:
        self.calls = 0

    def run(self, task, say=None, cancelled=lambda: False) -> dict:
        self.calls += 1
        target = {"name": "Demo", "technology": "react", "kind": "app", "surface": "web", "root": ".", "command": None}
        return {"state": "done", "text": json.dumps({"targets": [target], "gaps": []}), "session": None, "cause": None}


@pytest.fixture
def ui_asked(tmp_path: Path, monkeypatch):
    """A snapshot with no AI setting, and the engine every setting names, which counts its calls."""
    from daodan.core import delegated_tasks, engines, llm_orchestrator
    project = tmp_path / "shop"
    write(project, {"package.json": json.dumps({"name": "shop", "scripts": {"dev": "vite"}})})
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    for name in (ui_context.ENV_ENGINE, ui.ENV_URL, engines.PROFILE_ENV, "DAODAN_ENGINE", "DAODAN_TASK", "DAODAN_TASK_UI",
                 "DAODAN_UI_GGUF_PATH", "DAODAN_UI_GGUF_URL"):
        monkeypatch.delenv(name, raising=False)
    engine = _UIAnswer()
    monkeypatch.setattr(delegated_tasks, "engine_of", lambda *_args, **_kwargs: engine)
    monkeypatch.setattr(llm_orchestrator, "mask_prompt", lambda text, name=None: text)
    return manifest, engine


@pytest.mark.parametrize("variable,before,after", [
    (ui_context.ENV_ENGINE, {"engine": "remote", "endpoint": "one"}, {"engine": "remote", "endpoint": "two"}),
    ("DAODAN_TASK", {"engine": "remote", "endpoint": "one", "model": "a"}, {"engine": "remote", "endpoint": "one", "model": "b"}),
])
def test_another_engine_is_asked_for_the_interfaces_again(ui_asked, monkeypatch, variable, before, after) -> None:
    manifest, engine = ui_asked
    if variable == "DAODAN_TASK":  # read once an engine is chosen for every task
        monkeypatch.setenv("DAODAN_ENGINE", "remote")
    monkeypatch.setenv(variable, json.dumps(before))
    assert ui_context.ensure(manifest)["state"] == "ran" and engine.calls == 1
    monkeypatch.setenv(variable, json.dumps(dict(reversed(before.items()))))  # the same setting, written another way
    assert ui_context.state(manifest) == "fresh"
    ui_context.ensure(manifest)
    assert engine.calls == 1

    monkeypatch.setenv(variable, json.dumps(after))
    assert ui_context.state(manifest) == "stale"
    assert ui_context.ensure(manifest)["state"] == "ran" and engine.calls == 2
    assert ui_context.state(manifest) == "fresh"


def test_the_engine_of_an_address_or_of_a_gguf_file_is_part_of_the_ui_answers_key(ui_asked, tmp_path, monkeypatch) -> None:
    """Neither the address is called nor the server started to know that the engine changed."""
    from daodan.core import ui_runtime
    monkeypatch.setattr(ui_runtime, "model", lambda **_kwargs: pytest.fail("freshness starts no server"))
    manifest, _engine = ui_asked
    seen = {ui_context.packet_digest(manifest)}
    monkeypatch.setenv(ui.ENV_URL, "http://127.0.0.1:8081")
    seen.add(ui_context.packet_digest(manifest))
    monkeypatch.setenv(ui.ENV_URL, "http://127.0.0.1:8082")
    seen.add(ui_context.packet_digest(manifest))
    monkeypatch.delenv(ui.ENV_URL)
    weights = tmp_path / "model.gguf"
    weights.write_bytes(b"one")
    monkeypatch.setenv("DAODAN_UI_GGUF_PATH", str(weights))
    seen.add(ui_context.packet_digest(manifest))
    weights.write_bytes(b"other")
    seen.add(ui_context.packet_digest(manifest))
    assert len(seen) == 5


def test_no_secret_of_the_ui_engine_reaches_its_record_or_its_key(ui_asked, monkeypatch) -> None:
    manifest, engine = ui_asked

    def setting(password: str, key: str) -> str:
        return json.dumps({"engine": "remote", "base_url": f"https://anna:{password}@llm.example.com/v1?token={key}",
                           "model": "m", "api_key": key})

    monkeypatch.setenv(ui_context.ENV_ENGINE, setting("first-password", "first-key"))
    first = ui_context.ensure(manifest)
    text = ui_context.path(manifest).read_text(encoding="utf-8")
    assert first["state"] == "ran" and not [s for s in ("anna", "first-password", "first-key") if s in text]
    # The same key with other credentials: the digest was made without them, so it cannot be used to guess them.
    monkeypatch.setenv(ui_context.ENV_ENGINE, setting("second-password", "second-key"))
    assert ui_context.state(manifest) == "fresh"
    ui_context.ensure(manifest)
    assert engine.calls == 1


def test_a_ui_answer_has_no_effect_once_ai_is_off(ui_asked, monkeypatch) -> None:
    manifest, engine = ui_asked
    monkeypatch.setenv(ui_context.ENV_ENGINE, '{"engine":"remote","endpoint":"one"}')
    assert ui_context.ensure(manifest)["targets"]
    monkeypatch.delenv(ui_context.ENV_ENGINE)
    off = ui_context.ensure(manifest)
    assert (off["state"], off["targets"], engine.calls) == ("stub", [], 1)


def test_a_fast_scan_keeps_the_ui_answer_of_the_full_pass_with_the_same_engine(ui_asked, monkeypatch) -> None:
    """A fast scan hides the shared settings from the step 4 models: it asks none and replaces no answer of theirs."""
    manifest, engine = ui_asked
    monkeypatch.setenv("DAODAN_ENGINE", "remote")
    monkeypatch.setenv("DAODAN_TASK", '{"engine":"remote","endpoint":"one"}')
    first = ui_context.ensure(manifest)
    assert first["state"] == "ran"
    pipeline.run(manifest, start="find_modules", stop="find_modules", fast_scan=False)
    kept = ui_context.recorded(manifest)
    calls = engine.calls
    assert kept["state"] == "ran"
    pipeline.run(manifest, start="find_modules", stop="find_modules", fast_scan=True)
    assert ui_context.recorded(manifest) == kept and engine.calls == calls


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


def test_find_modules_goes_on_when_the_ui_cache_fails(tmp_path: Path, monkeypatch) -> None:
    """A failure of `ui_context.ensure` is a warning with its cause and its remedy, and the step finishes: the bus refuses
    a warning without both, so one emitted without `remedy` left the step as an unforeseen error and ended the run."""
    project = tmp_path / "pipe"
    write(project, {
        "pyproject.toml": '[project]\nname = "pipe"\nversion = "0.1.0"\n',
        "src/main.py": "def run():\n    return 1\n",
    })
    _git_commit(project)
    mcp_service.MapService(project).create_run(".", "r1", engine=False)
    manifest = resolve_run_snapshot(
        project / ".daodan/map/runs/r1",
        json.loads((project / ".daodan/map/runs/r1/state.json").read_text(encoding="utf-8")),
    )
    ui_context.path(manifest).unlink(missing_ok=True)  # stale, so the step runs again

    def broken(*args, **kwargs):
        raise OSError("no room for ui.json")

    monkeypatch.setattr(ui_context, "ensure", broken)
    seen: list[dict] = []
    results = pipeline.run(manifest, listeners=[seen.append], stop="find_modules", fast_scan=True)

    assert "failed" not in results["find_modules"]
    steps = [e["kind"] for e in seen if e.get("step") == "find_modules" and e["kind"].startswith("step.")]
    assert steps == ["step.started", "step.finished"]
    warnings = [e for e in seen if e["level"] == "warning" and e["message"].startswith("ui detection cache")]
    assert len(warnings) == 1
    assert "no room for ui.json" in warnings[0]["data"]["cause"] and warnings[0]["data"]["remedy"]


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

    model.model_name = "ui-detector"
    assert ui_context.ensure(manifest, model=model)["model"] == "ui-detector"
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
        assert a["version_producer"] == {"producer": "daodan.ui", "model": "ui-detector"}
        assert a["species"] == "applicazione"
        assert a["concrete"] is True
        assert node_model.natures(a["species"], a["location"]) == ["persone"]

    # What exists only because the UI model named a target is `inferred`, as its application is, and generated by the model.
    named = [r for r in env["relations"] if r["kind"] in ("on", "uses") and r["source"].startswith("applicazione:")]
    assert named and {(r["status"], tuple(r["generators"])) for r in named} == {("inferred", ("model",))}
    assert visual.incoherent_relations(env) == []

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


def test_the_map_shows_the_explored_apps_the_ui_model_does_not_name(tmp_path: Path) -> None:
    """The pages of a folder no target names are an application of the run, whatever folder a target's command runs in.
    A file under a named folder stays a screen of that target alone."""
    from daodan.core import observed_entries
    project = tmp_path / "shop"
    write(project, {
        "package.json": json.dumps({"name": "shop"}),
        "admin/package.json": json.dumps({"name": "admin"}),
        "web/package.json": json.dumps({"name": "web", "dependencies": {"react": "19"}}),
        "web/checkout.tsx": "export function Checkout() {\n  return <button onClick={() => pay()}>Paga</button>;\n}\n"
                            "function pay() { return 1; }\n",
    })
    _git_commit(project)
    service = mcp_service.MapService(project)
    service.create_run(".", "n1", engine=False)
    service.flows("n1", rules=[])
    run_dir = project / ".daodan/map/runs/n1"
    manifest = resolve_run_snapshot(run_dir, json.loads((run_dir / "state.json").read_text(encoding="utf-8")))

    def model(_stack, *, context=None, root=None):
        return (ui.UITarget(name="Shop", technology="react", kind="app", surface="web", root="web",
                            command=ui.StartCommand(argv=("npm", "start"), cwd=".")),), ()

    ui_context.ensure(manifest, model=model)
    assert ui_context.recorded(manifest)["targets"][0]["command"]["cwd"] == "."
    with open_snapshot(manifest) as store:
        explored_on = logical_digest(store)
    observed_entries.write(manifest, [{
        "root": root, "declared_in": "package.json#scripts.start", "digest": explored_on,
        "pages": [{"url": "http://localhost:5173/", "title": title, "controls": []}],
    } for root, title in ((".", "api home"), ("admin", "admin home"), ("web", "shop home"))])

    envelope = visual.build_envelope(run_dir)
    visual.validate_envelope(envelope)
    refs = {e["ref"]: e for e in envelope["entities"]}
    shown = sorted((refs[r["source"]]["root"], refs[r["target"]]["name"]) for r in envelope["relations"]
                   if r["kind"] == "contains" and r["target"].startswith("schermata:"))
    assert shown == [(".", "api home"), ("admin", "admin home"), ("web", "checkout"), ("web", "shop home")]
    producers = {e["root"]: e["version_producer"]["producer"] for e in envelope["entities"] if e["type"] == "applicazione"}
    assert producers == {".": "observed_entries", "admin": "observed_entries", "web": "daodan.ui"}


def test_an_explored_screen_and_its_relations_use_the_project_file_grades(tmp_path: Path) -> None:
    """An observed page must survive serialization. Only relations can carry the observed grade."""
    from daodan.core import observed_entries, project_rows
    project = tmp_path / "explored"
    write(project, {
        "web/package.json": json.dumps({"name": "shop-web", "version": "1.0.0", "scripts": {"dev": "vite"}}),
        "web/main.tsx": "export function start() {}\n",
    })
    _git_commit(project)
    service = mcp_service.MapService(project)
    service.create_run(".", "e1", engine=False)
    run_dir = project / ".daodan/map/runs/e1"
    manifest = resolve_run_snapshot(run_dir, json.loads((run_dir / "state.json").read_text(encoding="utf-8")))

    def model(_stack, *, context=None, root=None):
        return (ui.UITarget(name="Shop Web", technology="react", kind="app", surface="web", root="web"),), ()

    ui_context.ensure(manifest, model=model)
    with open_snapshot(manifest) as store:
        explored_on = logical_digest(store)
    observed_entries.write(manifest, [{
        "root": "web", "declared_in": "web/package.json#scripts.dev", "digest": explored_on,
        "pages": [{"url": "http://localhost:5173/settings", "title": "Impostazioni", "controls": []}],
    }])

    envelope = visual.build_envelope(run_dir, symbols=False)
    visual.validate_envelope(envelope)
    [screen] = [e for e in envelope["entities"] if e["type"] == "schermata" and e["name"] == "Impostazioni"]
    assert screen["status"] == "confirmed"
    [contains] = [r for r in envelope["relations"] if r["kind"] == "contains" and r["target"] == screen["ref"]]
    assert contains["status"] == "observed"

    rows = {row["key"]: row for row in project_rows.from_envelope(envelope)}
    assert rows[screen["ref"]]["fields"]["status"] == "confermato"
    assert rows[contains["ref"]]["fields"]["grade"] == "observed"


# ---------------------------------------------------------------------------
# 3. What a `ui.json` that ran decides in dynamic.app and pipeline.plan
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("explore", [True, False])
def test_a_start_the_ui_model_does_not_name_is_planned_as_with_no_model(explore: bool) -> None:
    """DR-D23: an answer that names one app says nothing of the others. `apps/admin` is planned, and explored where
    asked, exactly as when no model ran."""
    record = {"starts": [_start("apps/admin", "dev", port=5174), _start("apps/shop", "dev", port=5173)]}
    only_shop = {
        "schema": ui.SCHEMA,
        "state": "ran",
        "targets": [{"root": "apps/shop", "surface": "web", "kind": "app", "technology": "react"}],
        "gaps": [],
    }
    planned = app.plan(record, explore=explore, ui_record=only_shop)
    without = app.plan(record, explore=explore, ui_record=None)
    assert [one["root"] for one in planned["apps"]] == ["apps/admin", "apps/shop"]
    assert planned["apps"][0] == without["apps"][0] and planned["apps"][0]["surface"] == "web"
    assert [app._app_explore(planned, one) for one in planned["apps"]] == [explore, explore]
    assert planned["gaps"] == without["gaps"]


@pytest.mark.parametrize(
    "targets",
    [[], [{"root": "web"}]],
    ids=["empty-targets", "no-valid-surface"],
)
def test_empty_ran_ui_record_decides_nothing_and_emits_gap(targets: list[dict]) -> None:
    """DR-D23: a `ran` `ui.json` with zero valid targets keeps the starts as declared and records `ui_no_targets`."""
    record = {"starts": [_start("api", "start", port=8000)]}
    ran_empty = {"schema": ui.SCHEMA, "state": "ran", "targets": targets, "gaps": []}

    assert app.ui_targets_by_root(ran_empty) is None

    for explore in (True, False):
        planned = app.plan(record, explore=explore, ui_record=ran_empty)
        assert [a["root"] for a in planned["apps"]] == ["api"]
        assert planned["apps"][0]["surface"] == "web"
        assert any(g["kind"] == app.UI_NO_TARGETS_GAP for g in planned["gaps"])


def test_a_plan_runs_a_start_whose_exploration_is_not_asked_without_a_browser() -> None:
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


def test_plan_shows_the_start_the_ui_model_does_not_name_on_its_surface(tmp_path: Path) -> None:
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

    def only_web(_stack, *, context=None, root=None):
        return (ui.UITarget(name="Web", technology="vite", kind="app", surface="web", root="web"),), ()

    ui_context.ensure(manifest, model=only_web)
    found = pipeline_plan._found(manifest, {}, {}, [], lambda *_: None)
    api, web = found["explore"]
    assert (api["target"]["root"], api["target"]["surface"]) == ("api", "web")
    assert (web["target"]["root"], web["target"]["surface"]) == ("web", "web")
    assert [one["root"] for action in (api, web) for one in action["alternatives"] if one["preselected"]] == ["api", "web"]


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
    assert app._image_service is runner.image_service
    assert app._merge_services is runner.merge_services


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
    base_record = premap.load_record(manifest)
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


def _make_fake_mukade_proxy(directory: Path) -> Path:
    """Create a cross-platform fake `mukade` CLI forwarding `ask remote --schema` to `--base-url`."""
    import os
    import sys

    directory.mkdir(parents=True, exist_ok=True)
    script = """
import json, os, pathlib, sys, urllib.error, urllib.request

args = sys.argv[1:]
assert args[:3] == ["ask", "remote", "-"], args
assert "--json" in args and "--ephemeral" in args and "--no-tools" in args, args
base_url = args[args.index("--base-url") + 1].rstrip("/")
protocol = args[args.index("--protocol") + 1]
assert protocol == "openai-chat", protocol
model = args[args.index("--model") + 1]
schema_path = args[args.index("--schema") + 1]
schema = json.loads(pathlib.Path(schema_path).read_text(encoding="utf-8"))
key_env = args[args.index("--key-env") + 1] if "--key-env" in args else None
api_key = os.environ.get(key_env) if key_env else None
prompt = sys.stdin.read()
payload = {"model": model, "messages": [{"role": "user", "content": prompt}], "response_format": {"type": "json_schema", "json_schema": {"name": "daodan_ui_detection", "strict": True, "schema": schema}}}
headers = {"Content-Type": "application/json", "Accept": "application/json"}
if api_key:
    headers["Authorization"] = f"Bearer {api_key}"
req = urllib.request.Request(f"{base_url}/chat/completions", data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        body = json.loads(resp.read().decode("utf-8"))
except Exception as err:
    print(json.dumps({"schema": "mukade.ask/1", "ok": False, "harness": "remote", "error": {"message": str(err)}}))
    sys.exit(1)
content = body["choices"][0]["message"]["content"]
print(json.dumps({"schema": "mukade.ask/1", "ok": True, "harness": "remote", "text": content, "ephemeral": True}))
"""
    if os.name == "nt":
        py_path = directory / "mukade_impl.py"
        py_path.write_text(script, encoding="utf-8")
        cmd = directory / "mukade.cmd"
        cmd.write_text(f'@"{sys.executable}" "{py_path}" %*\r\n', encoding="utf-8")
        return cmd
    exe = directory / "mukade"
    exe.write_text(f"#!{sys.executable}\n{script}", encoding="utf-8")
    exe.chmod(0o755)
    return exe


def test_ui_context_ensure_uses_env_llama_server_and_upgrades_cached_stub(tmp_path: Path, monkeypatch) -> None:
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    import threading
    from daodan.core import secret_mask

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
    monkeypatch.delenv(ui_context.ENV_ENGINE, raising=False)
    monkeypatch.setenv("DAODAN_MUKADE", str(_make_fake_mukade_proxy(tmp_path / "mukade-bin")))
    monkeypatch.setattr(secret_mask, "masked", lambda text, _name: {"text": text, "found": 0, "kinds": []})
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
        # Secretlint fail-closed withholds the prompt and never invokes Mukade or the local server.
        def broken_mask(_text, _name):
            raise RuntimeError("secretlint unavailable")

        monkeypatch.setattr(secret_mask, "masked", broken_mask)
        monkeypatch.setenv(ui.ENV_URL, f"http://127.0.0.1:{port}")
        assert ui_context.state(manifest) == "stale"
        withheld = ui_context.ensure(manifest)
        assert withheld["state"] == "stub" and calls["count"] == 0
        assert [g["kind"] for g in withheld["gaps"]] == [ui.MODEL_ERROR_GAP_KIND]

        # With Secretlint available, DAODAN_UI_MODEL_URL goes through Mukade CLI and caches 'ran'.
        monkeypatch.setattr(secret_mask, "masked", lambda text, _name: {"text": text, "found": 0, "kinds": []})
        upgraded = ui_context.ensure(manifest)
        assert upgraded["state"] == "ran"
        assert ui_context.state(manifest) == "fresh"
        assert calls["count"] == 1
        assert upgraded["targets"][0]["command"]["argv"] == ["npm", "run", "dev"]

        # Second call with same inputs reuses cached 'ran' ui.json without calling Mukade/server again.
        cached = ui_context.ensure(manifest)
        assert cached["state"] == "ran"
        assert calls["count"] == 1

        # DAODAN_UI_ENGINE (e.g. local Ollama via remote engine) also runs strictly through Mukade.
        ui_context.path(manifest).unlink(missing_ok=True)
        monkeypatch.delenv(ui.ENV_URL, raising=False)
        monkeypatch.setenv(
            ui_context.ENV_ENGINE,
            json.dumps({"engine": "remote", "base_url": f"http://127.0.0.1:{port}/v1", "model": "qwen3"}),
        )
        via_engine = ui_context.ensure(manifest)
        assert via_engine["state"] == "ran" and calls["count"] == 2
        assert via_engine["model"] == "qwen3"
    finally:
        server.shutdown()
        server.server_close()


# ---------------------------------------------------------------------------
# 7. Managed llama-server runtime + SHA-256 GGUF cache + persone view
# ---------------------------------------------------------------------------

def test_ui_runtime_downloads_verified_binary_and_gguf_and_runs_managed_server(tmp_path: Path, monkeypatch) -> None:
    import hashlib
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    import os
    import sys
    import threading
    import zipfile

    from daodan.core import engine_tools, secret_mask, ui_runtime

    shared = tmp_path / "shared"
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(shared))
    monkeypatch.setenv("DAODAN_MUKADE", str(_make_fake_mukade_proxy(tmp_path / "mukade-bin")))
    monkeypatch.setattr(secret_mask, "masked", lambda text, _name: {"text": text, "found": 0, "kinds": []})
    for var in (
        ui_context.ENV_ENGINE,
        ui.ENV_URL,
        ui.ENV_LLAMA_BIN,
        ui.ENV_LLAMA_URL,
        ui.ENV_LLAMA_SHA256,
        ui.ENV_GGUF_PATH,
        ui.ENV_GGUF_URL,
        ui.ENV_GGUF_SHA256,
    ):
        monkeypatch.delenv(var, raising=False)

    assert ui_runtime.configured() is False
    assert ui_runtime.model() is None

    # Build a fake llama-server archive (nested dir + sibling shared library) and fake GGUF bytes.
    exe_name = engine_tools.executable_name("llama-server")
    fake_code = f"""#!{sys.executable}
import json, sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
Path({str(tmp_path / "server.cwd")!r}).write_text(str(Path.cwd()))
args = sys.argv[1:]
port = int(args[args.index("--port") + 1])
host = args[args.index("--host") + 1]
class H(BaseHTTPRequestHandler):
    def log_message(self, format, *args): return
    def do_GET(self):
        self.send_response(200 if self.path == "/health" else 404)
        self.end_headers()
        self.wfile.write(b'{{"status":"ok"}}')
    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", "0")))
        body = {{"choices":[{{"message":{{"content": json.dumps({{
            "targets":[{{"name":"Runtime App","technology":"react","kind":"app","surface":"web","root":".",
                         "command":{{"argv":["npm","run","dev"],"cwd":".","port":5173}}}}],
            "gaps":[]}})}}}}]}}
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode("utf-8"))
HTTPServer((host, port), H).serve_forever()
"""
    archive_path = tmp_path / "llama-release.zip"
    with zipfile.ZipFile(archive_path, "w") as zf:
        zf.writestr(f"build/bin/{exe_name}", fake_code.encode("utf-8"))
        zf.writestr("build/bin/libllama.so", b"fake-shared-lib")
    archive_bytes = archive_path.read_bytes()
    archive_sha = hashlib.sha256(archive_bytes).hexdigest()

    gguf_bytes = b"GGUF-fake-weights-payload"
    gguf_sha = hashlib.sha256(gguf_bytes).hexdigest()

    class AssetServer(BaseHTTPRequestHandler):
        def log_message(self, format, *args):  # noqa: A002
            return

        def do_GET(self):
            data = archive_bytes if self.path.endswith(".zip") else gguf_bytes
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    srv = ThreadingHTTPServer(("127.0.0.1", 0), AssetServer)
    port = srv.server_address[1]
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        # Refuses URL downloads without SHA-256.
        monkeypatch.setenv(ui.ENV_GGUF_URL, f"http://127.0.0.1:{port}/daodan-ui.gguf")
        with pytest.raises(ValueError, match=ui.ENV_GGUF_SHA256):
            ui_runtime.ensure_model()

        # Verified GGUF download into shared cache.
        monkeypatch.setenv(ui.ENV_GGUF_SHA256, gguf_sha)
        model_file = ui_runtime.ensure_model()
        assert model_file is not None and model_file.is_file()
        assert str(shared) in str(model_file)
        assert ui.verify_sha256(model_file, gguf_sha)

        # Verified binary archive download + atomic publish keeping sibling shared library beside executable.
        monkeypatch.setenv(ui.ENV_LLAMA_URL, f"http://127.0.0.1:{port}/llama-release.zip")
        with pytest.raises(ValueError, match=ui.ENV_LLAMA_SHA256):
            ui_runtime.ensure_binary()
        monkeypatch.setenv(ui.ENV_LLAMA_SHA256, archive_sha)
        bin_file = ui_runtime.ensure_binary()
        assert bin_file is not None and bin_file.is_file()
        assert (bin_file.parent / "libllama.so").is_file()

        # End-to-end ui_context.ensure spawns managed server (POSIX executable script) and caches state='ran'.
        project = tmp_path / "managed-proj"
        write(project, {
            "package.json": json.dumps({"name": "demo", "scripts": {"dev": "vite"}, "dependencies": {"react": "^18"}}),
            "src/App.tsx": "export function App() { return null; }\n",
        })
        _git_commit(project)
        service = mcp_service.MapService(project)
        service.create_run(".", "m1", engine=False)
        manifest = resolve_run_snapshot(
            project / ".daodan/map/runs/m1",
            json.loads((project / ".daodan/map/runs/m1/state.json").read_text(encoding="utf-8")),
        )

        if os.name != "nt":
            monkeypatch.chdir(project)
            marker = tmp_path / "project-server-ran"
            planted = project / bin_file.name
            planted.write_text(f'#!/bin/sh\ntouch "{marker}"\n')
            planted.chmod(0o755)
            ran = ui_context.ensure(manifest)
            assert not marker.exists()
            assert not Path((tmp_path / "server.cwd").read_text()).is_relative_to(project)
            assert ran["state"] == "ran"
            assert ran["targets"][0]["name"] == "Runtime App"
            # Stop server and verify cached ensure hits disk without respawning.
            ui_runtime.shutdown()
            with mock.patch.object(ui_runtime, "model", side_effect=AssertionError("a cached answer starts no server")):
                cached = ui_context.ensure(manifest)
            assert cached["state"] == "ran" and cached["targets"][0]["name"] == "Runtime App"

        # Bad SHA-256 on uncached run degrades gracefully to state='stub' with ui_runtime_error gap.
        ui_runtime.shutdown()
        ui_context.path(manifest).unlink(missing_ok=True)
        monkeypatch.delenv(ui.ENV_GGUF_URL, raising=False)
        monkeypatch.setenv(ui.ENV_GGUF_PATH, str(model_file))
        monkeypatch.setenv(ui.ENV_GGUF_SHA256, "0" * 64)
        degraded = ui_context.ensure(manifest)
        assert degraded["state"] == "stub"
        assert [g["kind"] for g in degraded["gaps"]] == [ui.RUNTIME_ERROR_GAP_KIND]
    finally:
        ui_runtime.shutdown()
        srv.shutdown()
        srv.server_close()


def test_app_view_exposes_persone_applications_screens_flows_and_devices(tmp_path: Path) -> None:
    project = tmp_path / "persone-view"
    write(project, {
        "web/package.json": json.dumps({"name": "shop-web", "scripts": {"dev": "vite"}, "dependencies": {"react": "^18"}}),
        "web/checkout.tsx": "export function submit() { return true; }\nexport function cancel() { return false; }\n",
        "api/pyproject.toml": '[project]\nname = "shop-api"\nversion = "0.1.0"\n',
        "api/main.py": "def serve():\n    return 200\n",
    })
    _git_commit(project)
    service = mcp_service.MapService(project)
    service.create_run(".", "p1", engine=False)
    run_dir = project / ".daodan/map/runs/p1"
    manifest = resolve_run_snapshot(run_dir, json.loads((run_dir / "state.json").read_text(encoding="utf-8")))

    class FakeModel:
        def __call__(self, stack, *, context=None, root=None):
            return (
                ui.UITarget(
                    name="Shop Web",
                    technology="react",
                    kind="app",
                    surface="web",
                    root="web",
                    command=ui.StartCommand(argv=("npm", "run", "dev"), cwd="web", port=5173),
                ),
            ), ()

    ui_context.ensure(manifest, model=FakeModel())
    env = visual.build_envelope(run_dir)
    env["flows"] = [
        {
            "ref": "flow:checkout-submit",
            "entry": "symbol:web/checkout.tsx::submit",
            "entry_kind": "controllo dell'interfaccia",
            "site": "web/checkout.tsx:1",
            "label": "Conferma ordine",
            "event": "click",
            "complete": True,
            "nodes": ["symbol:web/checkout.tsx::submit"],
            "steps": [{"source": "symbol:web/checkout.tsx::submit", "target": "file:web/checkout.tsx",
                       "type": "calls", "origin": "direct", "site": "web/checkout.tsx:1"}],
            "gaps": [],
        }
    ]
    # Rebuild UI entities with the flow present so schermata carries the flow ref and triggers edge.
    env["entities"] = [e for e in env["entities"] if e["type"] not in ("dispositivo", "applicazione", "schermata")]
    env["relations"] = [r for r in env["relations"] if r["kind"] not in ("on", "triggers") and not r["source"].startswith(("dispositivo:", "applicazione:", "schermata:"))]
    env["memberships"] = [m for m in env["memberships"] if not m["member"].startswith(("applicazione:", "schermata:"))]
    if not any(e["ref"] == "symbol:web/checkout.tsx::submit" for e in env["entities"]):
        env["entities"].append({
            "ref": "symbol:web/checkout.tsx::submit", "type": "symbol", "species": "simbolo",
            "name": "submit", "path": "web/checkout.tsx", "location": "internal", "concrete": True,
        })
    entities_map = {e["ref"]: e for e in env["entities"]}
    relations_list = list(env["relations"])

    def add_ent(ref, kind, name, **extra):
        if ref not in entities_map:
            ent = {"ref": ref, "type": kind, "species": kind, "name": name, "concrete": True, **extra}
            entities_map[ref] = ent
            env["entities"].append(ent)

    def add_rel(kind, src, dst, status, **fields):
        relations_list.append({"ref": f"{kind}:{src}->{dst}", "kind": kind, "source": src, "target": dst,
                               "status": status, "evidence": [], **fields})

    with open_snapshot(manifest) as store:
        digest = logical_digest(store)
    visual._ui_nodes(manifest, entities_map, env["memberships"], {"modules": []}, {}, env["flows"], add_ent, add_rel,
                     digest)
    env["relations"] = relations_list

    # Code-only app_view.graph still excludes UI nodes.
    code_only = app_view.graph(env)
    assert not any(n["kind"] in ("dispositivo", "applicazione", "schermata") for n in code_only["nodes"])

    # Default app_view.view auto-includes persone alongside codice and fisico when UI nodes exist.
    top = app_view.view(env)
    assert top["levels"] == ["persone", "codice", "fisico"]
    by_id = {n["id"]: n for n in top["nodes"]}
    app_node = next(n for n in top["nodes"] if n["kind"] == "applicazione")
    dev_node = by_id["dispositivo:browser"]
    assert app_node["level"] == "persone"
    assert app_node["surface"] == "web"
    assert len(app_node["members"]) == 1
    assert dev_node["level"] == "fisico"
    assert any(e["source"] == app_node["id"] and e["target"] == dev_node["id"] and "on" in e["counts"] for e in top["edges"])

    # Opening applicazione reveals schermata with resolved flows list and lifted triggers edge.
    opened = app_view.view(env, groups=(app_node["id"],))
    assert any(g["id"] == app_node["id"] for g in opened["open"])
    screen_node = next(n for n in opened["nodes"] if n["kind"] == "schermata")
    assert screen_node["level"] == "persone"
    assert screen_node["group"] == app_node["id"]
    assert len(screen_node["flows"]) == 1
    assert screen_node["flows"][0]["ref"] == "flow:checkout-submit"
    assert screen_node["flows"][0]["name"] == "Conferma ordine"
    assert screen_node["flows"][0]["event"] == "click"
    assert screen_node["flows"][0]["complete"] is True
    assert screen_node["flows"][0]["steps"] == 1
    assert any(e["source"] == screen_node["id"] and "triggers" in e["counts"] for e in opened["edges"])

    # Nature filter for persone admits applicazione (with lit count) and reports absent=[].
    persone_hidden = app_view.view(env, natures=["persone"], mode="hide")
    assert persone_hidden["absent"] == []
    assert [n["id"] for n in persone_hidden["nodes"]] == [app_node["id"]]
    assert persone_hidden["nodes"][0]["lit"] == 1

    # Explicit levels=['persone'] shows only persone nodes; levels=['codice','fisico'] excludes persone.
    only_persone = app_view.view(env, shown=app_view.levels(["persone"]))
    assert only_persone["levels"] == ["persone"]
    assert {n["level"] for n in only_persone["nodes"]} == {"persone"}

    no_persone = app_view.view(env, shown=app_view.levels(["codice", "fisico"]))
    assert no_persone["levels"] == ["codice", "fisico"]
    assert not any(n["level"] == "persone" for n in no_persone["nodes"])

    # app_view.flow succeeds even while an applicazione group is open.
    flow_view = app_view.flow(env, "flow:checkout-submit", groups=(app_node["id"],))
    assert flow_view["flow"] == "flow:checkout-submit"


def test_ui_runtime_pins_official_llama_assets_and_never_runs_project_trap(tmp_path: Path, monkeypatch) -> None:
    import os
    import stat

    from daodan.core import ui_runtime
    from daodan.ui import server as ui_server

    assert ui_runtime.LLAMA_RELEASE == "b12924"
    expected_platforms = {"win-x64", "win-arm64", "linux-x64", "linux-arm64", "osx-arm64", "osx-x64"}
    assert set(ui_runtime.LLAMA_ASSETS) == expected_platforms
    for plat, (url, digest) in ui_runtime.LLAMA_ASSETS.items():
        assert url.startswith(f"https://github.com/ggml-org/llama.cpp/releases/download/{ui_runtime.LLAMA_RELEASE}/"), plat
        assert ui.validate_sha256(digest) == digest

    shared = tmp_path / "shared"
    project = tmp_path / "project"
    project.mkdir()
    marker = tmp_path / "trap-ran"
    for trap_name in ("llama-server", "llama-server.exe", "llama-server.bat"):
        trap = project / trap_name
        trap.write_text(f"echo trap > {marker}\n", encoding="utf-8")
        trap.chmod(trap.stat().st_mode | stat.S_IEXEC)

    monkeypatch.chdir(project)
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(shared))
    monkeypatch.setenv("PATH", os.pathsep.join([".", str(project)]))
    monkeypatch.setenv("LD_PRELOAD", str(project / "evil.so"))
    monkeypatch.setenv("DYLD_INSERT_LIBRARIES", str(project / "evil.dylib"))
    for var in (
        ui.ENV_URL, ui.ENV_LLAMA_BIN, ui.ENV_LLAMA_URL, ui.ENV_LLAMA_SHA256,
        ui.ENV_GGUF_PATH, ui.ENV_GGUF_URL, ui.ENV_GGUF_SHA256,
    ):
        monkeypatch.delenv(var, raising=False)

    assert ui_runtime.configured() is False
    assert ui_runtime.ensure_binary(fetch=False) is None
    assert not marker.exists()

    env = ui_server._sanitized_env(shared / "engines" / "llama-server")
    assert "LD_PRELOAD" not in env
    assert "DYLD_INSERT_LIBRARIES" not in env
    if os.name != "nt":
        lib_key = "DYLD_LIBRARY_PATH" if os.uname().sysname == "Darwin" else "LD_LIBRARY_PATH"
        assert env[lib_key] == str(shared / "engines" / "llama-server")


@pytest.mark.skipif(
    __import__("os").environ.get("DAODAN_LIVE_LLAMA_TEST") != "1",
    reason="live download of pinned llama.cpp release runs only when DAODAN_LIVE_LLAMA_TEST=1",
)
def test_ui_runtime_downloads_real_pinned_llama_server_on_modal(tmp_path: Path, monkeypatch) -> None:
    import subprocess

    from daodan.core import ui_runtime
    from daodan.ui import server as ui_server

    shared = tmp_path / "shared"
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(shared))
    for var in (ui.ENV_LLAMA_BIN, ui.ENV_LLAMA_URL, ui.ENV_LLAMA_SHA256):
        monkeypatch.delenv(var, raising=False)

    binary = ui_runtime.ensure_binary(fetch=True)
    assert binary is not None and binary.is_file()
    assert str(shared) in str(binary)
    # Second call is an offline cache hit.
    assert ui_runtime.ensure_binary(fetch=False) == binary

    done = subprocess.run(
        [str(binary), "--version"],
        cwd=str(tmp_path),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=30,
        env=ui_server._sanitized_env(binary.parent),
    )
    assert done.returncode == 0, done.stderr
    assert "version:" in (done.stdout + done.stderr).lower()


def test_ui_context_build_packet_bounds_large_monorepo_under_20k_prompt_budget(tmp_path: Path) -> None:
    project = tmp_path / "big-mono"
    files: dict[str, str] = {
        "README.md": "# Monorepo\n\n## Run\n\n```sh\npnpm --filter web dev\n```\n",
        "package.json": json.dumps({"name": "root", "private": True, "workspaces": ["apps/*", "packages/*"]}),
        "compose.yml": "services:\n  web:\n    ports: ['3000:3000']\n",
        "compose.dev.yml": "services:\n  dev:\n    command: pnpm dev\n",
        "compose.prod.yml": "services:\n  prod:\n    command: node dist/index.js\n",
        "compose.extra.yml": "services:\n  extra:\n    image: redis\n",
        "apps/web/package.json": json.dumps({
            "name": "web",
            "scripts": {"dev": "next dev"},
            "dependencies": {"next": "15.0.0", "react": "19.0.0"},
        }),
    }
    for i in range(25):
        files[f"packages/lib-{i:02d}/package.json"] = json.dumps({
            "name": f"lib-{i:02d}",
            "scripts": {"build": "tsc"},
            "dependencies": {f"dep-{j}": "1.0.0" for j in range(15)},
        })
        files[f"packages/lib-{i:02d}/src/index.ts"] = f"export const id = {i};\n"
    write(project, files)
    _git_commit(project)

    service = mcp_service.MapService(project)
    service.create_run(".", "r1", engine=False)
    manifest = resolve_run_snapshot(
        project / ".daodan/map/runs/r1",
        json.loads((project / ".daodan/map/runs/r1/state.json").read_text(encoding="utf-8")),
    )

    packet = ui_context.build_packet(manifest)
    prompt = ui.compact_prompt(packet)

    assert len(prompt) <= ui.PROMPT_MAX_CHARS
    assert "[truncated]" not in prompt
    assert len(packet.paths) <= 50
    for snippet in packet.files:
        assert f"=== {snippet.path} ===" in prompt
    included_paths = {s.path for s in packet.files}
    assert "README.md" in included_paths
    assert "apps/web/package.json" in included_paths
    assert sum(1 for p in included_paths if p.startswith("compose.")) <= 2
