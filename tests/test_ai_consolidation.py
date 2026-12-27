"""End-to-end unit tests for in-pipeline AI consolidation across Steps 4, 6, 7 and 8 (Slices 2-5).

Covers:
1. Step 4 (`find_modules`): `runnable` runs inside Step 4, `stack_review.CALLS == 64`, and `technologies.runtime_stack`,
   `MapService.modules`, `app_view.premap`, and `visual.build_envelope` consolidate `runnable`, `stack_review` and
   `ui.json` without mutating raw `technologies.json` declarations read by Step 9 security.
2. Step 7 (`module_commands`): `FILES:` lists unparsed operational scripts, editor tasks, container/service configs and
   extensionless launchers, allows whole-file 2nd-turn `read`, and never exposes private `.env` values.
3. Step 6 & Step 8 (`graph_consolidation`): `classify_entry_shapes`, `consolidate_links` (before `AssembleGraph.routes`),
   and `consolidate_system_map` (`flow_paths.record` + `system_map.record`).
4. Step 8 automatic documentation cards (`consolidate_cards`): Flow Cards (`flow-cards.json`, line-by-line verified via
   `flows.check_card`) and Meta-Code symbol cards (`cards.sqlite`), surfaced in `visual.build_envelope` and
   `project_records.rows`.
5. Static/mechanical steps invariant: Steps 1, 2, 5 and 9 carry zero AI tasks and import no LLM engine.
"""
from __future__ import annotations

import ast
import copy
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan import ui  # noqa: E402
from daodan.core import (  # noqa: E402
    app_view,
    delegated_tasks,
    entries,
    flows,
    graph_consolidation,
    llm_orchestrator,
    mcp_service,
    modules,
    pipeline,
    premap,
    project_records,
    system_map,
    technologies,
    ui_context,
    visual,
)
from daodan.core.delegated_tasks import module_commands, runnable, stack_review  # noqa: E402
from daodan.core.pipeline import events  # noqa: E402
from daodan.core.snapshot_store import open_snapshot, resolve_run_snapshot  # noqa: E402
from test_codebase_map_system_map import TEST_MAP  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "tests/fixtures/benchmarks/flow-model"


def test_detached_profile_is_scoped_to_the_whole_pass(monkeypatch):
    monkeypatch.setenv("DAODAN_PROFILE", "existing")
    with pipeline.detached_profile(None):
        assert os.environ["DAODAN_PROFILE"] == "existing"
    with pipeline.detached_profile("temporary"):
        assert os.environ["DAODAN_PROFILE"] == "temporary"
    assert os.environ["DAODAN_PROFILE"] == "existing"
    monkeypatch.delenv("DAODAN_PROFILE")
    with pipeline.detached_profile("temporary"):
        assert os.environ["DAODAN_PROFILE"] == "temporary"
    assert "DAODAN_PROFILE" not in os.environ


def _git_init(project: Path) -> None:
    for cmd in (
        ["git", "init", "-q"],
        ["git", "add", "-A"],
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "fixture"],
    ):
        subprocess.run(cmd, cwd=project, check=True, capture_output=True)


def _write_files(project: Path, files: dict[str, str]) -> Path:
    project.mkdir(parents=True, exist_ok=True)
    for rel, body in files.items():
        target = project / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8", newline="\n")
    _git_init(project)
    return project


class _SchemaRouterEngine:
    """Fake Mukade engine returning deterministic JSON keyed by `schema_name`."""

    NAME = "fake-profile"
    DECODES = True

    def __init__(self, handler):
        self.handler = handler
        self.calls: list[dict] = []

    def run(self, task: dict, say=None, cancelled=lambda: False) -> dict:
        self.calls.append(task)
        payload = self.handler(task)
        text = payload if isinstance(payload, str) else json.dumps(payload, ensure_ascii=False)
        return {"state": "done", "text": text, "session": None, "cause": None}


def test_static_steps_remain_purely_mechanical_with_zero_ai_imports() -> None:
    for step_cls in (pipeline.ListFiles, pipeline.ReadCode, pipeline.LinkCalls, pipeline.CheckDependencies):
        assert getattr(step_cls, "TASKS", ()) == ()

    forbidden = {"engines", "delegated_tasks", "llm_orchestrator", "graph_consolidation"}
    mechanical_files = [
        ROOT / "daodan/core/tree_scope.py",
        ROOT / "daodan/core/resolve_edges.py",
        *sorted((ROOT / "daodan/security").rglob("*.py")),
    ]
    for py_file in mechanical_files:
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported.update(alias.name.split("."))
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imported.update(node.module.split("."))
                imported.update(alias.name for alias in node.names)
        assert not (imported & forbidden), f"{py_file} must stay 100% static, found {imported & forbidden}"


def test_step_4_consolidation_enriches_views_and_keeps_raw_technologies_intact(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(llm_orchestrator, "mask_prompt", lambda text, name=None: text)
    assert pipeline.FindModules.TASKS == ("hosts", "stack_review", "runnable")
    assert stack_review.CALLS == 64

    project = _write_files(
        tmp_path / "shop",
        {
            "api/pyproject.toml": '[project]\nname = "shop-api"\nversion = "0.1.0"\ndependencies = ["fastapi>=0.115.0"]\n',
            "api/app.py": "def health():\n    return {'ok': True}\n",
            "web/package.json": json.dumps(
                {"name": "shop-web", "version": "0.1.0", "scripts": {"dev": "vite"}, "dependencies": {"react": "^18.3.0"}}
            ),
            "web/index.ts": "export const ready = true;\n",
        },
    )
    service = mcp_service.MapService(project)
    service.create_run(".", "r1", engine=False)
    run_dir = project / ".daodan/map/runs/r1"
    manifest = resolve_run_snapshot(run_dir, json.loads((run_dir / "state.json").read_text(encoding="utf-8")))

    raw_before = copy.deepcopy(technologies.recorded(manifest))
    graph = modules.load_graph(modules.graph_name(manifest))
    pre = premap.current(manifest)
    given_runnable = runnable.given(manifest, graph=graph, premap_record=pre)
    unit_rows = given_runnable["modules"]
    assert len(unit_rows) >= 1

    def answer_runnable(_task: dict) -> dict:
        return {
            "modules": [
                {
                    "unit": row["unit"],
                    "category": "module",
                    "kind": "app" if "web" in row["unit"] else "service",
                    "surfaces": ["web"] if "web" in row["unit"] else [],
                    "runnable": True,
                    "description": f"Modulo consolidato {row['unit']}",
                }
                for row in unit_rows
            ]
        }

    run_engine = _SchemaRouterEngine(answer_runnable)
    run_rec = runnable.ensure(manifest, graph=graph, premap_record=pre, engine=run_engine)
    assert run_rec["state"] == "ran"

    ui_context.ensure(
        manifest,
        model=lambda _stack, *, context=None, root=None: (
            (
                ui.UITarget(
                    name="Shop Web UI",
                    technology="react",
                    kind="app",
                    surface="web",
                    root="web",
                    command=ui.StartCommand(argv=("npm", "run", "dev"), cwd="web", port=5173),
                ),
            ),
            (),
        ),
    )

    api_mod = next(m for m in raw_before["modules"] if "api" in m["paths"] or m["name"] == "shop-api")
    fake_stack_review = {
        "state": "ran",
        "output": {
            "proposals": [
                {
                    "module": api_mod["id"],
                    "candidate": "fastapi",
                    "current": "declared",
                    "issue": "scope",
                    "decision": "support",
                    "scope": "application",
                    "cited": [{"path": "api/pyproject.toml", "line": 4}],
                    "uncited": [],
                },
                {
                    "module": api_mod["id"],
                    "candidate": "redis",
                    "current": "unassigned",
                    "issue": "omission",
                    "decision": "suggest",
                    "scope": "application",
                    "component": False,
                    "cited": [{"path": "api/app.py", "line": 1}],
                    "uncited": [],
                },
            ]
        },
    }
    monkeypatch.setattr(stack_review, "recorded", lambda _m, **_kw: fake_stack_review)

    consolidated = technologies.runtime_stack(manifest)
    api_enriched = next(m for m in consolidated["modules"] if m["id"] == api_mod["id"])
    assert api_enriched["module_category"] == "module"
    assert api_enriched["module_kind"] == "service"
    assert api_enriched["runnable"] is True
    assert api_enriched["ai_description"].startswith("Modulo consolidato")
    assert api_enriched["technology_scopes"] == {"fastapi": "application"}
    assert api_enriched["suggested_technologies"][0]["id"] == "redis"
    assert api_enriched["suggested_technologies"][0]["provenance"] == "model"

    web_enriched = next((m for m in consolidated["modules"] if "web" in m["paths"]), None)
    if web_enriched is not None:
        assert web_enriched["ui_targets"][0]["name"] == "Shop Web UI"
        assert web_enriched["ui_targets"][0]["provenance"] == "model"

    mcp_mods = service.modules("r1")["modules"]
    mcp_api = next(m for m in mcp_mods if m["id"] == api_mod["id"])
    assert mcp_api["module_kind"] == "service"
    assert mcp_api["suggested_technologies"][0]["id"] == "redis"

    pre_view = app_view.premap(consolidated, {"modules": mcp_mods}, *app_view.reading(run_dir))
    view_api = next(u for u in pre_view["units"] if u["id"] == api_mod["id"])
    assert view_api["module_kind"] == "service"
    assert view_api["suggested_technologies"][0]["id"] == "redis"

    envelope = visual.build_envelope(run_dir)
    by_ref = {e["ref"]: e for e in envelope["entities"]}
    api_entity = next(e for e in envelope["entities"] if e.get("technical") == api_mod["id"])
    assert api_entity["description"].startswith("Modulo consolidato")
    assert api_entity["field_provenance"]["description"]["origin"] == "model"
    assert "technology:redis" not in by_ref
    assert by_ref["external:redis"]["type"] == "external"
    assert by_ref["external:redis"]["status"] == "inferred"
    assert by_ref["external:redis"]["provenance"] == "model"
    uses_redis = next(
        r for r in envelope["relations"] if r["kind"] == "uses" and r["source"] == api_entity["ref"] and r["target"] == "external:redis"
    )
    assert "model" in uses_redis["generators"]
    assert uses_redis["status"] == "inferred"

    # Raw technologies.json on disk must remain 100% untouched for Step 9 dependency security.
    assert technologies.recorded(manifest) == raw_before


def test_step_7_module_commands_lists_and_reads_operational_files_without_leaking_env(tmp_path: Path) -> None:
    secret_val = "do-not-leak-private-env-998877"
    project = _write_files(
        tmp_path / "ops",
        {
            "pyproject.toml": '[project]\nname = "ops-demo"\nversion = "0.1.0"\n',
            "app.py": "def main():\n    return 0\n",
            "scripts/dev-start.bat": "@echo off\r\npython -m app --port 8090\r\n",
            "scripts/bootstrap.ps1": "$ErrorActionPreference = 'Stop'\nWrite-Host 'ready'\n",
            "bin/dev-entry": "#!/usr/bin/env sh\nexec python -m app\n",
            ".vscode/tasks.json": '{"version": "2.0.0", "tasks": [{"label": "serve", "command": "python -m app"}]}\n',
            ".devcontainer/devcontainer.json": '{"name": "ops-dev", "forwardPorts": [8090]}\n',
            "Dockerfile": 'FROM python:3.12-slim\nCMD ["python", "-m", "app"]\n',
            "deploy/ops-worker.service": "[Service]\nExecStart=/usr/bin/python3 -m app\n",
            ".builds/linux.yml": "image: ubuntu/lts\nsources:\n  - https://git.sr.ht/~ops/ops-demo\ntasks:\n  - test: |\n      cd ops-demo\n      pytest -q\n",
            ".circleci/config.yml": "version: 2.1\njobs:\n  test:\n    steps:\n      - run: pytest -q\n",
            ".env": f"APP_SECRET={secret_val}\n",
        },
    )
    service = mcp_service.MapService(project)
    service.create_run(".", "ops1", engine=False)
    run_dir = project / ".daodan/map/runs/ops1"
    manifest = resolve_run_snapshot(run_dir, json.loads((run_dir / "state.json").read_text(encoding="utf-8")))

    with module_commands.prepared(manifest) as (given, proj):
        assert proj is not None
        all_texts = "\n".join(u["text"] for u in given["modules"].values())
        assert secret_val not in all_texts
        unit = next(u for name, u in given["modules"].items() if name != "")
        assert "\nFILES:\n" in unit["text"]
        # Recognized SourceHut CI files appear whole in turn 1 via `CI:`, while unparsed CI files stay offered in `FILES:`.
        assert "=== .builds/linux.yml ===" in unit["text"]

        expected_ops = (
            "scripts/dev-start.bat",
            "scripts/bootstrap.ps1",
            "bin/dev-entry",
            ".vscode/tasks.json",
            ".devcontainer/devcontainer.json",
            "Dockerfile",
            "deploy/ops-worker.service",
            ".circleci/config.yml",
        )
        for rel in expected_ops:
            assert rel in unit["text"], f"missing operational file {rel} in module_commands prompt"
            assert unit["readable"].get(rel) is True, f"{rel} should be whole-file readable"

        assert ".env" not in unit["readable"]

        blocks, notes = module_commands._requested(
            unit,
            [
                {"path": "scripts/dev-start.bat", "from": None, "to": None},
                {"path": "bin/dev-entry", "from": None, "to": None},
                {"path": ".vscode/tasks.json", "from": None, "to": None},
                {"path": ".circleci/config.yml", "from": None, "to": None},
                {"path": ".env", "from": None, "to": None},
            ],
            proj.text,
        )
        assert "=== scripts/dev-start.bat ===" in blocks and "--port 8090" in blocks
        assert "=== bin/dev-entry ===" in blocks and "exec python -m app" in blocks
        assert "=== .vscode/tasks.json ===" in blocks and '"label": "serve"' in blocks
        assert "=== .circleci/config.yml ===" in blocks and "pytest -q" in blocks
        assert secret_val not in blocks
        assert any("'.env' is no file this module's text offers to read" in n for n in notes)


def _sent_brief(task):
    return task["prompt"].split("System brief:\n", 1)[1].split("\n\nFormat guide:", 1)[0]


@pytest.mark.parametrize("case,directory", [("js-npm-single", "src"), ("py-fastapi-compose", "app")])
def test_step_8_sends_the_snapshot_brief_to_both_model_tasks(tmp_path, monkeypatch, case, directory):
    project = tmp_path / "project"
    shutil.copytree(BENCH.parent / "project-model" / "fixtures" / case, project,
                    ignore=shutil.ignore_patterns("expected.json"))
    _git_init(project)
    mcp_service.MapService(project).create_run(".", "r1", engine=False)
    run = project / ".daodan/map/runs/r1"
    manifest = resolve_run_snapshot(run, json.loads((run / "state.json").read_text(encoding="utf-8")))
    monkeypatch.setattr(llm_orchestrator, "mask_prompt", lambda text: text.replace("## Counts", "## Checked counts"))

    def respond(task):
        if task["schema_name"] == "entry_shapes":
            return {"answers": []}
        if task["schema_name"] == "flow_rules":
            return {"rules": [], "read": []}
        return {"nodes": [], "flows": [], "areas": []}

    engine = _SchemaRouterEngine(respond)
    graph_consolidation.consolidate_links(manifest, engine=engine)
    graph_consolidation.consolidate_system_map(manifest, engine=engine, max_flows=0)

    budgets = {"flow_rules": 12_000, "system_map": 14_000}
    briefs = {t["schema_name"]: _sent_brief(t) for t in engine.calls if t["schema_name"] in budgets}
    assert briefs.keys() == budgets.keys()
    assert all(briefs.values()), {name: len(text) for name, text in briefs.items()}
    for name, text in briefs.items():
        assert len(text) <= budgets[name]
        assert "## Checked counts" in text and "store keys 0" in text
        assert f" {directory} (" in text


def test_step_6_entry_shapes_and_step_8_links_system_map_and_cards(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(llm_orchestrator, "mask_prompt", lambda text, name=None: text)

    # 1. Step 6 unknown syntax entry shape classification (`classify_entry_shapes`)
    shape_repo = _write_files(
        tmp_path / "shapes",
        {
            "pyproject.toml": '[project]\nname = "shapes"\nversion = "0.1.0"\n',
            "panel.py": (
                "def subscribe(callback):\n    return callback\n\n"
                "def save_order():\n    return True\n\n"
                "subscribe(save_order)\n"
            ),
        },
    )
    shape_service = mcp_service.MapService(shape_repo)
    shape_service.create_run(".", "s1", engine=False)
    shape_run = shape_repo / ".daodan/map/runs/s1"
    shape_manifest = resolve_run_snapshot(shape_run, json.loads((shape_run / "state.json").read_text(encoding="utf-8")))

    shape_engine = _SchemaRouterEngine(
        lambda task: {
            "answers": [
                {"row": item["row"], "kind": "controllo dell'interfaccia"}
                for item in json.loads(task["prompt"].splitlines()[1])
            ]
        }
    )
    shape_res = graph_consolidation.classify_entry_shapes(shape_manifest, engine=shape_engine)
    assert shape_res["state"] == "ran" and shape_res["classified"] >= 1
    saved_shape_rules = flows.load_rules(shape_manifest.with_name("flow-rules.json"))
    assert any(r.get("link") == "ingresso" and r.get("source") == "modello" for r in saved_shape_rules)

    # 2. Step 8 (`consolidate_links`, `consolidate_system_map`, `consolidate_cards`) on the flow-model fixture
    app_dir = tmp_path / "flow_app"
    shutil.copytree(BENCH / "app", app_dir)
    (app_dir / "pyproject.toml").write_text('[project]\nname = "shop-flow"\nversion = "0.1.0"\n', encoding="utf-8")
    _git_init(app_dir)

    flow_service = mcp_service.MapService(app_dir)
    flow_service.create_run(".", "f1", engine=False)
    flow_run = app_dir / ".daodan/map/runs/f1"
    flow_manifest = resolve_run_snapshot(flow_run, json.loads((flow_run / "state.json").read_text(encoding="utf-8")))
    with open_snapshot(flow_manifest) as store:
        excerpts = graph_consolidation._read_sources(store, {
            "first": ("web/api.ts", 3, 3),
            "second": ("web/api.ts", 4, 4),
            "unknown": ("../missing", 1, 1),
        })
    assert set(excerpts) == {"first", "second"}
    assert "apiGet" in excerpts["first"] and "fetch" not in excerpts["first"]
    assert "fetch" in excerpts["second"] and "apiGet" not in excerpts["second"]
    fixture_rules = json.loads((BENCH / "rules.json").read_text(encoding="utf-8"))["rules"]

    def router(task: dict) -> dict:
        name = task.get("schema_name")
        if name == "entry_shapes":
            rows = json.loads(task["prompt"].splitlines()[1])
            return {"answers": [{"row": r["row"], "kind": entries.NO_ENTRY} for r in rows]}
        if name == "flow_rules":
            if "Requested files:" not in task["prompt"]:
                return {"rules": [], "read": ["web/api.ts"]}
            return {"rules": fixture_rules, "read": []}
        if name == "flow_review":
            return {
                "disposition": "unresolved",
                "name": None,
                "area": None,
                "types": None,
                "steps": None,
                "data": None,
                "reason": "fixture payment step verified in system map",
            }
        if name == "system_map":
            clean_nodes = [n for n in copy.deepcopy(TEST_MAP)["nodes"] if n["name"] not in ("Fantasma", "Refuso")]
            return {
                "nodes": clean_nodes,
                "flows": copy.deepcopy(TEST_MAP)["flows"],
                "areas": copy.deepcopy(TEST_MAP)["areas"],
            }
        if name == "flow_cards":
            marker = "Flows and their citable step sites (every line of `text` MUST cite at least one exact `site`):\n"
            items = json.loads(task["prompt"].split(marker, 1)[1])
            assert len(items) >= 2  # Exercise both a cited card and a card with an unsupported line.
            cards = []
            for idx, item in enumerate(items):
                first_site = item["steps"][0]["site"]
                last_site = item["steps"][-1]["site"]
                if idx == 0:
                    cards.append(
                        {
                            "index": item["index"],
                            "name": "Pagamento ordine dal checkout",
                            "type": "servizio",
                            "text": (
                                f"Il flusso avvia la richiesta da `{first_site}`.\n"
                                f"Completa l'operazione sul passo `{last_site}`."
                            ),
                        }
                    )
                elif idx == 1:
                    # Deliberately omit site citation on line 2 to verify `flows.check_card` rejects ungrounded lines!
                    cards.append(
                        {
                            "index": item["index"],
                            "name": "Card senza citazione valida",
                            "type": "dati",
                            "text": f"Passo iniziale `{first_site}`.\nRiga inventata senza alcun riferimento file:linea.",
                        }
                    )
            return {"cards": cards}
        if name == "meta_cards":
            marker = "Write Meta-Code cards for these symbols:\n"
            syms = json.loads(task["prompt"].split(marker, 1)[1])
            return {
                "cards": [
                    {
                        "symbol_id": sym["symbol_id"],
                        "purpose": f"Esegue la logica verificata di {sym['name']}.",
                        "confidence": "high",
                        "preconditions": ["Parametri di ingresso validati dal chiamante."],
                        "postconditions": ["Restituisce o aggiorna lo stato previsto dal modulo."],
                        "side_effects": [],
                        "failure_modes": [],
                    }
                    for sym in syms
                ]
            }
        raise AssertionError(f"unexpected schema_name: {name}")

    fake_engine = _SchemaRouterEngine(router)
    monkeypatch.setattr(graph_consolidation, "active_engine", lambda *_a, **_kw: fake_engine)

    ctx = pipeline.Context(manifest=flow_manifest, bus=events.Bus(), fast_scan=False)
    report = pipeline.AssembleGraph.run(ctx)

    # `consolidate_links` ran BEFORE `AssembleGraph.routes`, so cross-layer HTTP routes are already joined!
    assert report["consolidation"]["links"]["state"] == "ran"
    assert report["routes"]["offered"] >= 2
    assert report["routes"]["linked"] >= 2
    rule_calls = [c for c in fake_engine.calls if c["schema_name"] == "flow_rules"]
    assert any("System brief:\n# System brief" in c["prompt"] for c in rule_calls)
    assert any("Requested files:\n=== web/api.ts ===" in c["prompt"] for c in rule_calls)
    map_calls = [c for c in fake_engine.calls if c["schema_name"] == "system_map"]
    assert map_calls and "System brief:\n# System brief" in map_calls[0]["prompt"]

    # `consolidate_system_map` wrote `entry-reviews.sqlite` and `system-map.json`
    assert report["consolidation"]["system_map"]["state"] == "ran"
    assert report["consolidation"]["system_map"]["mapped"] is True
    map_task = next(c for c in fake_engine.calls if c["schema_name"] == "system_map")
    assert "store:db/payments" in _sent_brief(map_task)
    loaded_map = system_map.load(flow_manifest, flows.load_rules(flow_manifest.with_name("flow-rules.json")))
    assert loaded_map is not None
    assert any(n["name"] == "Checkout" for n in loaded_map["nodes"])

    # `consolidate_cards` accepted only the line-by-line cited Flow Card and wrote Meta-Code symbol cards
    assert report["consolidation"]["cards"]["state"] == "ran"
    assert report["consolidation"]["cards"]["flow_cards"] == 1
    assert report["consolidation"]["cards"]["meta_cards"] >= 1
    saved_fc = json.loads(flow_manifest.with_name("flow-cards.json").read_text(encoding="utf-8"))
    assert len(saved_fc["cards"]) == 1
    only_card = next(iter(saved_fc["cards"].values()))
    assert only_card["name"] == "Pagamento ordine dal checkout"

    # Both Flow Cards and Meta-Code symbol cards surface in `visual.build_envelope` and `project_records.rows`
    envelope = visual.build_envelope(flow_run)
    named_flows = [f for f in envelope["flows"] if f.get("name") == "Pagamento ordine dal checkout"]
    assert len(named_flows) == 1
    assert named_flows[0]["card_type"] == "servizio"
    assert named_flows[0]["field_provenance"]["name"]["origin"] == "model"
    assert named_flows[0]["field_provenance"]["description"]["origin"] == "model"

    fresh_symbols = [
        e for e in envelope["entities"]
        if e["ref"].startswith("symbol:") and e.get("freshness") == "fresh" and e.get("description")
    ]
    assert len(fresh_symbols) >= 1

    rec_rows = project_records.rows(flow_manifest, str(app_dir.resolve()))
    rec_kinds = {r["fields"]["kind"] for r in rec_rows if r["kind"] == "record"}
    assert {"card", "flow_card", "map_node", "map_flow", "map_area", "entry_review"} <= rec_kinds


def test_step_8_consolidation_handles_unconverged_rules_needs_structure_and_map_salvage(tmp_path: Path, monkeypatch) -> None:
    """Regression for C2/C3/A5:
    - Refused/conflicting link rules never crash or permanently stamp `project_rules: True`;
    - `consolidate_system_map` detects `needs_structure` via `system_map.pending_work` after a trace record exists;
    - A partially malformed map proposal retries with the exact error and preserves valid flows/nodes on salvage.
    """
    monkeypatch.setattr(llm_orchestrator, "mask_prompt", lambda text, name=None: text)
    app_dir = tmp_path / "salvage_app"
    shutil.copytree(BENCH / "app", app_dir)
    (app_dir / "pyproject.toml").write_text('[project]\nname = "shop-flow"\nversion = "0.1.0"\n', encoding="utf-8")
    _git_init(app_dir)

    flow_service = mcp_service.MapService(app_dir)
    flow_service.create_run(".", "s2", engine=False)
    flow_run = app_dir / ".daodan/map/runs/s2"
    manifest = resolve_run_snapshot(flow_run, json.loads((flow_run / "state.json").read_text(encoding="utf-8")))

    # 1. A5: invalid rule round keeps `project_rules: False` so future runs can retry.
    bad_rules_engine = _SchemaRouterEngine(
        lambda task: (
            {"answers": [{"row": r["row"], "kind": entries.NO_ENTRY}
                         for r in json.loads(task["prompt"].splitlines()[1])]}
            if task.get("schema_name") == "entry_shapes"
            else {"rules": [{"link": "bogus_kind", "written": "x"}], "read": []}
        )
    )
    res_bad = graph_consolidation.consolidate_links(manifest, engine=bad_rules_engine)
    assert res_bad["project_rules"] is False
    assert res_bad.get("feedback")
    stored_rules = json.loads(manifest.with_name("flow-rules.json").read_text(encoding="utf-8"))
    assert stored_rules["project_rules"] is False

    # Write valid fixture rules so map verification has real links.
    fixture_rules = json.loads((BENCH / "rules.json").read_text(encoding="utf-8"))["rules"]
    manifest.with_name("flow-rules.json").write_text(
        json.dumps({"schema": flows.RULES_SCHEMA, "rules": fixture_rules, "project_rules": True}),
        encoding="utf-8",
    )

    # 2. C3: partially malformed proposal triggers repair retry and preserves valid flows on salvage.
    clean_nodes = [n for n in copy.deepcopy(TEST_MAP)["nodes"] if n["name"] not in ("Fantasma", "Refuso")]
    valid_flows = copy.deepcopy(TEST_MAP)["flows"]
    broken_flow = {
        "name": "Flusso malformato",
        "area": "non-esiste",
        "types": ["funzionale"],
        "nodes": ["NodoInesistente"],
        "arrows": [],
    }
    bad_proposal = {
        "nodes": [*clean_nodes, {"name": "", "type": "invalid"}],
        "flows": [*valid_flows, broken_flow],
        "areas": copy.deepcopy(TEST_MAP)["areas"],
    }
    map_prompts: list[str] = []

    def map_handler(task: dict) -> dict:
        if task.get("schema_name") == "flow_review":
            return {
                "disposition": "unresolved", "name": None, "area": None,
                "types": None, "steps": None, "data": None, "reason": "skip",
            }
        map_prompts.append(task["prompt"])
        return bad_proposal

    map_res = graph_consolidation.consolidate_system_map(manifest, engine=_SchemaRouterEngine(map_handler), max_flows=0)
    assert map_res["mapped"] is True
    assert len(map_prompts) == 2  # initial attempt + 1 repair retry with the validation error
    assert "System brief:\n# System brief" in map_prompts[0]
    assert "Previous map proposal refused:" in map_prompts[1]
    loaded = system_map.load(manifest, fixture_rules)
    assert loaded is not None and len(loaded["flows"]) >= 1  # valid flows preserved, never wiped to []
    assert system_map.pending_work(loaded) == {} or "needs_structure" not in system_map.pending_work(loaded)


class _FailingEngine(_SchemaRouterEngine):
    """Fails every call whose `schema_name` is in `down` (every call when None) as Mukade reports it."""

    def __init__(self, down=None, handler=None, **outcome):
        super().__init__(handler)
        self.down = down
        self.outcome = {"state": "failed", "text": "", "session": None, "cause": "the provider answered HTTP 503", **outcome}

    def run(self, task: dict, say=None, cancelled=lambda: False) -> dict:
        if self.down is None or task["schema_name"] in self.down:
            self.calls.append(task)
            return self.outcome
        return super().run(task, say, cancelled)


@pytest.fixture
def flow_manifest(tmp_path, monkeypatch) -> Path:
    """The analysed flow-model fixture with its link rules, so there are flows, a map and symbols to ask about."""
    monkeypatch.setattr(llm_orchestrator, "mask_prompt", lambda text, name=None: text)
    app_dir = tmp_path / "app"
    shutil.copytree(BENCH / "app", app_dir)
    (app_dir / "pyproject.toml").write_text('[project]\nname = "shop-flow"\nversion = "0.1.0"\n', encoding="utf-8")
    _git_init(app_dir)
    mcp_service.MapService(app_dir).create_run(".", "s1", engine=False)
    run = app_dir / ".daodan/map/runs/s1"
    manifest = resolve_run_snapshot(run, json.loads((run / "state.json").read_text(encoding="utf-8")))
    rules = json.loads((BENCH / "rules.json").read_text(encoding="utf-8"))["rules"]
    manifest.with_name("flow-rules.json").write_text(
        json.dumps({"schema": flows.RULES_SCHEMA, "rules": rules, "project_rules": True}), encoding="utf-8")
    return manifest


def test_step_8_says_why_no_card_was_written_and_stops_at_an_unreachable_provider(flow_manifest) -> None:
    failing = _FailingEngine()
    result = graph_consolidation.consolidate_cards(flow_manifest, engine=failing)
    assert (result["state"], result["flow_cards"], result["meta_cards"]) == ("failed", 0, 0)
    assert len([c for c in failing.calls if c["schema_name"] == "meta_cards"]) >= 2  # one refused call stops no other
    assert [(g["kind"], g["detail"]) for g in result["gaps"]] == [  # one cause said once
        ("box_engine_failed", "flow_cards: the provider answered HTTP 503"), ("box_engine_failed", "meta_cards: the provider answered HTTP 503")]

    down = _FailingEngine(unreachable=True)
    result = graph_consolidation.consolidate_cards(flow_manifest, engine=down)
    assert result["state"] == "failed" and len(down.calls) == 1
    assert down.calls[0]["retry_on_transient"] is True  # what lets the engine tell a provider that is down
    assert result["gaps"][0]["remedy"]


def test_step_8_lets_the_model_fill_every_object_it_asks_for(flow_manifest) -> None:
    """Constrained decoding can read an object with no declared property as an empty one, so each says it takes more."""
    engine = _SchemaRouterEngine(lambda task: {})
    graph_consolidation.consolidate_system_map(flow_manifest, engine=engine)
    graph_consolidation.consolidate_cards(flow_manifest, engine=engine)
    flow_manifest.with_name("flow-rules.json").unlink()  # without the supplied rules the model is asked for them
    graph_consolidation.consolidate_links(flow_manifest, engine=engine)

    def bare(schema):
        if isinstance(schema, dict):
            if schema.get("type") == "object" and not schema.get("properties") and not schema.get("additionalProperties"):
                yield schema
            for value in schema.values():
                yield from bare(value)

    assert {"flow_rules", "system_map"} <= {task["schema_name"] for task in engine.calls}
    assert [(task["schema_name"], one) for task in engine.calls for one in bare(task["schema"])] == []


def test_step_8_keeps_the_cards_it_wrote_beside_the_failed_call(flow_manifest) -> None:
    def cards(task):
        symbols = json.loads(task["prompt"].split(":\n", 1)[1])
        return {"cards": [{"symbol_id": s["symbol_id"], "purpose": "Verificato.", "confidence": "high", "preconditions": [],
                           "postconditions": [], "side_effects": [], "failure_modes": []} for s in symbols]}

    result = graph_consolidation.consolidate_cards(flow_manifest, engine=_FailingEngine({"flow_cards"}, cards))
    assert result["state"] == "ran" and result["meta_cards"] >= 1
    assert [g["detail"] for g in result["gaps"]] == ["flow_cards: the provider answered HTTP 503"]


def test_step_8_map_says_why_it_was_not_drawn(flow_manifest) -> None:
    failing = _FailingEngine()
    result = graph_consolidation.consolidate_system_map(flow_manifest, engine=failing)
    assert result["state"] == "failed" and result["mapped"] is False
    assert {g["detail"] for g in result["gaps"]} == {"flow_review: the provider answered HTTP 503", "system_map: the provider answered HTTP 503"}

    down = _FailingEngine(unreachable=True)
    assert graph_consolidation.consolidate_system_map(flow_manifest, engine=down)["state"] == "failed"
    assert len(down.calls) == 1


@pytest.mark.parametrize("text,kind", [("no object", "box_answer_malformed"), ("[1]", "box_answer_malformed"),
                                       ('{"cards": [{"index": 0}]}', "box_item_malformed")])
def test_step_8_reports_an_answer_it_cannot_use(flow_manifest, text, kind) -> None:
    result = graph_consolidation.consolidate_cards(flow_manifest, engine=_SchemaRouterEngine(lambda _task: text))
    assert [g["kind"] for g in result["gaps"] if g["detail"].startswith("flow_cards: ")] == [kind]


def test_step_8_sends_nothing_when_masking_fails_and_says_so(flow_manifest, monkeypatch) -> None:
    def unavailable(_text, name=None):
        raise ValueError("the secret check is unavailable")

    monkeypatch.setattr(llm_orchestrator, "mask_prompt", unavailable)
    engine = _FailingEngine()
    result = graph_consolidation.consolidate_cards(flow_manifest, engine=engine)
    assert engine.calls == [] and result["state"] == "failed"
    assert {g["kind"] for g in result["gaps"]} == {"box_prompt_withheld"}


def test_step_8_asks_for_the_link_rules_again_when_the_files_it_requested_were_never_answered(flow_manifest) -> None:
    rules_path = flow_manifest.with_name("flow-rules.json")
    rules_path.unlink()
    asked = []

    def handler(task):
        if task["schema_name"] == "entry_shapes":
            return {"answers": [{"row": r["row"], "kind": entries.NO_ENTRY}
                                for r in json.loads(task["prompt"].splitlines()[1])]}
        asked.append(task)
        return {"rules": [], "read": ["web/api.ts"]} if len(asked) == 1 else "no object"

    result = graph_consolidation.consolidate_links(flow_manifest, engine=_SchemaRouterEngine(handler))
    assert len(asked) == 2 and result["project_rules"] is False and result["state"] == "incomplete"
    assert [g["detail"] for g in result["gaps"]] == ["flow_rules: the answer holds no JSON object"]
    assert json.loads(rules_path.read_text(encoding="utf-8"))["project_rules"] is False


def test_step_6_names_the_no_entry_answer_the_schema_accepts(flow_manifest) -> None:
    engine = _SchemaRouterEngine(lambda task: {"answers": [{"row": r["row"], "kind": entries.NO_ENTRY}
                                               for r in json.loads(task["prompt"].splitlines()[1])]})
    result = graph_consolidation.classify_entry_shapes(flow_manifest, engine=engine)
    assert result["state"] == "ran" and "gaps" not in result
    assert entries.NO_ENTRY in engine.calls[0]["system"]


@pytest.mark.parametrize("answer", [{"answers": []}, {"answers": [{"row": 99999, "kind": entries.NO_ENTRY}]},
                                    {"answers": [{"row": 0.0, "kind": entries.NO_ENTRY}]}])
def test_step_6_says_why_an_answer_classified_no_shape(flow_manifest, answer) -> None:
    result = graph_consolidation.classify_entry_shapes(flow_manifest, engine=_SchemaRouterEngine(lambda _task: answer))
    assert result["state"] == "failed" and [g["kind"] for g in result["gaps"]] == ["box_answer_malformed"]


@pytest.mark.parametrize("shapes_fail,rules", [(True, []), (False, ["x"])])
def test_step_8_leaves_the_link_rules_open_after_a_failed_or_dropped_answer(flow_manifest, shapes_fail, rules) -> None:
    rules_path = flow_manifest.with_name("flow-rules.json")
    rules_path.unlink()

    def handler(task):
        if task["schema_name"] == "entry_shapes":
            return {"answers": [{"row": r["row"], "kind": entries.NO_ENTRY}
                                for r in json.loads(task["prompt"].splitlines()[1])]}
        return {"rules": rules, "read": []}

    engine = _FailingEngine({"entry_shapes"} if shapes_fail else set(), handler)
    assert graph_consolidation.consolidate_links(flow_manifest, engine=engine)["project_rules"] is False
    healthy = _FailingEngine(set(), lambda task: {"rules": [], "read": []} if task["schema_name"] == "flow_rules"
                             else handler(task))
    assert graph_consolidation.consolidate_links(flow_manifest, engine=healthy)["project_rules"] is True
    assert healthy.calls


def test_step_8_keeps_the_link_rules_of_an_earlier_pass_when_a_call_fails(flow_manifest) -> None:
    rules_path = flow_manifest.with_name("flow-rules.json")
    stored = json.loads(rules_path.read_text(encoding="utf-8"))
    rules_path.write_text(json.dumps({**stored, "project_rules": False}), encoding="utf-8")
    asked = []

    def handler(task):
        if task["schema_name"] == "entry_shapes":
            return {"answers": [{"row": r["row"], "kind": entries.NO_ENTRY}
                                for r in json.loads(task["prompt"].splitlines()[1])]}
        asked.append(task)
        return {"rules": [], "read": ["web/api.ts"]} if len(asked) == 1 else "no object"

    result = graph_consolidation.consolidate_links(flow_manifest, engine=_SchemaRouterEngine(handler))
    after = flows.load_rules(rules_path)
    links = [r for r in flows.validate_rules(stored["rules"], recorded=True) if "shape" not in r]
    assert result["project_rules"] is False and links and all(rule in after for rule in links)


def test_step_8_links_send_nothing_after_the_entry_shapes_found_the_provider_down(flow_manifest) -> None:
    flow_manifest.with_name("flow-rules.json").unlink()
    down = _FailingEngine(unreachable=True)
    result = graph_consolidation.consolidate_links(flow_manifest, engine=down)
    assert result["state"] == "failed" and len(down.calls) == 1 and len(result["gaps"]) == 1


# ------------------------------------------------------------------------- how long the model's link rules are reused

def _asking(rules):
    """An engine that leaves every shape out and answers the link rules with `rules`."""
    return _SchemaRouterEngine(lambda task: {"answers": [
        {"row": r["row"], "kind": entries.NO_ENTRY} for r in json.loads(task["prompt"].splitlines()[1])]}
        if task["schema_name"] == "entry_shapes" else {"rules": rules, "read": []})


def _links_asked(engine) -> int:
    return len([c for c in engine.calls if c["schema_name"] == "flow_rules"])


@pytest.fixture
def model_rules(flow_manifest, monkeypatch):
    """The same project with the link rules a model wrote in an earlier analysis, converged."""
    for name in ("DAODAN_TASK", "DAODAN_TASK_FLOWS", "DAODAN_PROFILE", "DAODAN_ENGINE"):
        monkeypatch.delenv(name, raising=False)
    path = flow_manifest.with_name("flow-rules.json")
    rules = [r for r in flows.load_rules(path) if "shape" not in r]
    path.unlink()
    engine = _asking(rules)
    monkeypatch.setenv("DAODAN_TASK_FLOWS", '{"engine":"remote","endpoint":"one"}')
    monkeypatch.setattr(graph_consolidation.delegated_tasks, "engine_of", lambda *_args, **_kwargs: engine)
    made = graph_consolidation.consolidate_links(flow_manifest)
    assert made["project_rules"] is True and _links_asked(engine) == 1, made
    return flow_manifest, engine, rules


def _new_file(manifest: Path, name="refund") -> None:
    """Analyze again in the same place after the project gained a file, as `MapService.analyze` does."""
    from daodan.core import snapshot
    with open_snapshot(manifest) as store:
        root = Path(store["root"])
    (root / f"web/{name}.ts").write_text(f"export function {name}(): void {{}}\n", encoding="utf-8")
    subprocess.run(["git", "add", "-A"], cwd=root, check=True, capture_output=True)
    snapshot.read_project(root, manifest)
    premap.write(manifest)


def test_link_rules_are_asked_again_when_the_project_or_the_engine_changed(model_rules, monkeypatch) -> None:
    manifest, engine, rules = model_rules
    again = graph_consolidation.consolidate_links(manifest)
    assert again["state"] == "fresh" and _links_asked(engine) == 1

    _new_file(manifest)
    assert graph_consolidation.consolidate_links(manifest)["state"] == "ran" and _links_asked(engine) == 2
    assert graph_consolidation.consolidate_links(manifest)["state"] == "fresh" and _links_asked(engine) == 2

    monkeypatch.setenv("DAODAN_TASK_FLOWS", '{"engine":"remote","endpoint":"two"}')
    assert graph_consolidation.consolidate_links(manifest)["state"] == "ran" and _links_asked(engine) == 3
    assert [r for r in flows.load_rules(manifest.with_name("flow-rules.json")) if "shape" not in r] == rules


def test_link_rules_of_another_state_of_the_project_do_not_outlive_a_failed_call(model_rules, monkeypatch) -> None:
    manifest, _engine, _rules = model_rules
    _new_file(manifest)
    down = _FailingEngine()
    assert graph_consolidation.consolidate_links(manifest, engine=down)["state"] == "failed"
    path = manifest.with_name("flow-rules.json")
    assert not [r for r in flows.load_rules(path) if "shape" not in r]
    assert json.loads(path.read_text(encoding="utf-8"))["project_rules"] is False


def test_link_rules_a_person_supplied_stay_when_the_project_changes(model_rules) -> None:
    """Through the flows tool or in a file: the model is not asked in their place, with AI on or off."""
    manifest, engine, rules = model_rules
    run = manifest.parent.parent
    mcp_service.MapService(run.parents[3]).flows(run.name, rules=rules[:1])
    path = manifest.with_name("flow-rules.json")
    shapes = [r for r in flows.load_rules(path) if "shape" in r]
    assert [r for r in flows.load_rules(path) if "shape" not in r] == rules[:1]
    _new_file(manifest)
    assert graph_consolidation.consolidate_links(manifest)["state"] == "fresh" and _links_asked(engine) == 1
    assert [r for r in flows.load_rules(path) if "shape" in r] == shapes


@pytest.mark.parametrize("ask", [True, False])
def test_with_ai_off_only_the_supplied_rules_give_links(model_rules, monkeypatch, ask) -> None:
    manifest, engine, _rules = model_rules
    path = manifest.with_name("flow-rules.json")
    assert any(edge.get("rule") for edge in flows.cached_links(manifest, flows.load_rules(path))["edges"])
    calls = len(engine.calls)
    monkeypatch.delenv("DAODAN_TASK_FLOWS")
    graph_consolidation.consolidate_links(manifest, ask=ask)  # `ask=False` is a fast scan
    assert flows.load_rules(path) == [] and len(engine.calls) == calls
    assert not any(edge.get("rule") for edge in flows.cached_links(manifest, [])["edges"])


def test_with_ai_off_supplied_rules_and_shapes_stay(flow_manifest, monkeypatch) -> None:
    for name in ("DAODAN_TASK", "DAODAN_TASK_FLOWS", "DAODAN_PROFILE", "DAODAN_ENGINE"):
        monkeypatch.delenv(name, raising=False)
    path = flow_manifest.with_name("flow-rules.json")
    before = path.read_bytes()
    assert graph_consolidation.consolidate_links(flow_manifest)["state"] == "fresh"
    assert path.read_bytes() == before


def test_a_fast_scan_drops_link_rules_of_another_state_of_the_project_and_asks_nothing(model_rules) -> None:
    manifest, engine, rules = model_rules
    path = manifest.with_name("flow-rules.json")
    calls = len(engine.calls)
    graph_consolidation.consolidate_links(manifest, ask=False)
    assert [r for r in flows.load_rules(path) if "shape" not in r] == rules
    _new_file(manifest)
    graph_consolidation.consolidate_links(manifest, ask=False)
    assert not [r for r in flows.load_rules(path) if "shape" not in r] and len(engine.calls) == calls


def test_a_rule_a_person_adds_beside_the_models_stays_when_the_models_are_asked_again(model_rules) -> None:
    manifest, engine, rules = model_rules
    path = manifest.with_name("flow-rules.json")
    own = {"written": "nothing.calls.this", "link": "scrive", "store": "orders", "key": "arg0"}
    payload = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps({**payload, "rules": [*payload["rules"], own]}), encoding="utf-8")
    own = flows.validate_rules([own])[0]
    for asked, name in ((2, "refund"), (3, "coupon")):
        _new_file(manifest, name)
        graph_consolidation.consolidate_links(manifest, ask=False)  # a fast scan in between
        result = graph_consolidation.consolidate_links(manifest)
        stored = json.loads(path.read_text(encoding="utf-8"))
        assert result["project_rules"] is True and _links_asked(engine) == asked, result
        assert own in stored["rules"] and own not in stored["model_rules"]
        assert [r for r in stored["model_rules"] if "shape" not in r] == rules
        assert graph_consolidation.consolidate_links(manifest)["state"] == "fresh"
