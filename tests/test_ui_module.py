"""Contract, ContextPacket, boundary validation, CLI, dataset, and standalone isolation tests for `daodan.ui`."""
from __future__ import annotations

import ast
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from daodan import ui

REPO_ROOT = Path(__file__).resolve().parents[1]


def _load_dataset_builder():
    builder_path = REPO_ROOT / "datasets" / "ui" / "build.py"
    spec = importlib.util.spec_from_file_location("daodan_ui_dataset_build", builder_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_ui_package_is_standalone_and_never_imports_daodan_core():
    ui_dir = Path(ui.__file__).resolve().parent
    offenders: list[str] = []
    for py_file in sorted(ui_dir.rglob("*.py")):
        rel = py_file.relative_to(ui_dir)
        max_level = len(rel.parts)
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "daodan.core" or alias.name.startswith("daodan.core."):
                        offenders.append(f"{rel.as_posix()}: import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if (node.level > max_level or mod == "daodan.core" or mod.startswith("daodan.core.")
                        or (mod == "daodan" and any(a.name == "core" for a in node.names))):
                    offenders.append(f"{rel.as_posix()}: from {'.' * node.level}{mod} import ...")
            elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                  and node.func.attr == "import_module" and node.args
                  and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)
                  and node.args[0].value.startswith("daodan.core")):
                offenders.append(f"{rel.as_posix()}: import_module({node.args[0].value!r})")
    assert offenders == []


def test_stub_detect_accepts_stack_record_and_emits_explicit_unavailable_gap():
    stack_record = {
        "schema": "daodan/stack/v1",
        "found": [
            {
                "id": "storybook",
                "signs": [{"sign": "package", "value": "storybook", "path": "apps/web/package.json", "line": 12}],
            },
            {
                "id": "nextjs",
                "signs": [{"sign": "package", "value": "next", "path": "apps/web/package.json", "line": 8}],
            },
        ],
    }

    result = ui.detect(stack_record)

    assert result.state == "stub"
    assert [entry.id for entry in result.stack] == ["nextjs", "storybook"]
    assert result.stack[0].signs == (
        ui.StackSign(sign="package", value="next", path="apps/web/package.json", line=8),
    )
    assert result.targets == ()
    assert len(result.gaps) == 1
    assert result.gaps[0].kind == ui.STUB_GAP_KIND
    assert result.gaps[0].remedy is not None
    serialized = result.to_dict()
    assert serialized["schema"] == ui.SCHEMA
    assert serialized["state"] == "stub"
    assert serialized["targets"] == []
    assert serialized["gaps"][0]["kind"] == ui.STUB_GAP_KIND


def test_normalize_stack_accepts_raw_stack_analyser_component_tree_and_id_lists():
    raw_payload = {
        "childs": [
            {
                "evidence": [
                    {"tech": "textual", "kind": "package", "value": "textual", "path": "/tui/pyproject.toml", "line": 4},
                    {"tech": "python", "kind": "extension", "value": ".py", "path": "/tui/app.py", "line": None},
                    {"tech": None, "kind": "file", "value": "Makefile", "path": "/Makefile", "line": None},
                ],
                "childs": [],
            }
        ],
        "evidence": [
            {"tech": "reflex", "kind": "file", "value": "rxconfig.py", "path": "/web/rxconfig.py", "line": None},
            {"tech": "postgresql", "kind": "image", "value": "postgres:16", "path": "/compose.yaml", "line": 6},
        ],
    }

    entries = ui.normalize_stack(raw_payload)

    assert [entry.id for entry in entries] == ["postgresql", "reflex", "textual"]
    by_id = {entry.id: entry for entry in entries}
    assert by_id["postgresql"].signs == (
        ui.StackSign(sign="package", value="postgres:16", path="compose.yaml", line=6),
    )
    assert by_id["reflex"].signs == (
        ui.StackSign(sign="file", value="rxconfig.py", path="web/rxconfig.py", line=None),
    )
    assert by_id["textual"].signs == (
        ui.StackSign(sign="package", value="textual", path="tui/pyproject.toml", line=4),
    )
    assert [e.id for e in ui.normalize_stack(["storybook", "nextjs", "nextjs"])] == ["nextjs", "storybook"]


def test_context_packet_roundtrip_and_model_injection(tmp_path):
    packet = ui.ContextPacket(
        stack=ui.normalize_stack(["nextjs", "storybook"]),
        modules=(
            ui.ModuleNode(
                name="web",
                root="apps/web",
                tool="pnpm",
                manifest="apps/web/package.json",
                languages=("typescript",),
                technologies=("nextjs", "react", "storybook"),
            ),
        ),
        edges=(ui.ModuleEdge(source="web", target="ui-kit", kind="workspace dependency"),),
        paths=("apps/web/package.json",),
        files=(ui.FileSnippet(path="apps/web/package.json", content='{"scripts":{"dev":"next dev","storybook":"storybook dev -p 6006"}}'),),
    )

    reloaded = ui.normalize_context(packet.to_dict())
    assert reloaded == packet

    seen: list[tuple[ui.ContextPacket | None, Path | None]] = []

    def fake_model(stack: tuple[ui.StackEntry, ...], *, context: ui.ContextPacket | None = None, root: Path | None = None):
        seen.append((context, root))
        assert context is not None and context.modules[0].root == "apps/web"
        return (
            [
                ui.UITarget(
                    name="Web app",
                    technology="nextjs",
                    kind="app",
                    surface="web",
                    root="apps/web",
                    command=ui.StartCommand(argv=("pnpm", "run", "dev"), cwd="apps/web", port=3000),
                ),
                ui.UITarget(
                    name="Component catalogue",
                    technology="storybook",
                    kind="workbench",
                    surface="web",
                    root="apps/web",
                    command=ui.StartCommand(argv=("pnpm", "run", "storybook"), cwd="apps/web", port=6006),
                ),
            ],
            [],
        )

    result = ui.detect(packet.to_dict(), root=tmp_path, model=fake_model)

    assert seen == [(packet, tmp_path.resolve())]
    assert result.state == "ran"
    assert [(t.name, t.technology, t.kind, t.surface) for t in result.targets] == [
        ("Web app", "nextjs", "app", "web"),
        ("Component catalogue", "storybook", "workbench", "web"),
    ]
    assert result.targets[0].to_dict()["name"] == "Web app"


def test_detect_with_model_returns_multiple_ui_targets_and_start_commands(tmp_path):
    seen_roots: list[Path | None] = []

    def fake_model(stack: tuple[ui.StackEntry, ...], *, root: Path | None = None):
        seen_roots.append(root)
        ids = {entry.id for entry in stack}
        targets: list[ui.UITarget] = []
        gaps: list[ui.Gap] = []
        if "nextjs" in ids:
            targets.append(
                ui.UITarget(
                    technology="nextjs",
                    kind="app",
                    surface="web",
                    root="apps/web",
                    command=ui.StartCommand(argv=("pnpm", "run", "dev"), cwd="apps/web", port=3000),
                )
            )
        if "storybook" in ids:
            targets.append(
                ui.UITarget(
                    technology="storybook",
                    kind="workbench",
                    surface="web",
                    root="apps/web",
                    command=ui.StartCommand(argv=("pnpm", "run", "storybook"), cwd="apps/web", port=6006),
                )
            )
        if "streamlit" in ids:
            targets.append(ui.UITarget(technology="streamlit", kind="app", surface="web", root="analytics"))
            gaps.append(ui.Gap(kind="no_start_command", detail="analytics declares streamlit without an entry file"))
        return targets, gaps

    result = ui.detect(["nextjs", "storybook", "streamlit", "radixui"], root=tmp_path, model=fake_model)

    assert seen_roots == [tmp_path.resolve()]
    assert result.state == "ran"
    assert [(t.technology, t.kind, t.surface, None if t.command is None else t.command.argv) for t in result.targets] == [
        ("nextjs", "app", "web", ("pnpm", "run", "dev")),
        ("storybook", "workbench", "web", ("pnpm", "run", "storybook")),
        ("streamlit", "app", "web", None),
    ]
    assert result.targets[0].to_dict()["command"] == {"argv": ["pnpm", "run", "dev"], "cwd": "apps/web", "port": 3000}
    assert result.targets[2].to_dict()["command"] is None
    assert [g.kind for g in result.gaps] == ["no_start_command"]


@pytest.mark.parametrize(
    ("factory", "match"),
    [
        (lambda: ui.StartCommand(argv=()), "argv"),
        (lambda: ui.StartCommand(argv="npm run dev"), "argv"),  # type: ignore[arg-type]
        (lambda: ui.StartCommand(argv=("npm", ""), cwd="."), "argv item"),
        (lambda: ui.StartCommand(argv=("npm", "start"), cwd="../outside"), "escapes"),
        (lambda: ui.StartCommand(argv=("npm", "start"), cwd="/abs/path"), "relative path"),
        (lambda: ui.StartCommand(argv=("npm", "start"), cwd="C:/abs/path"), "relative path"),
        (lambda: ui.StartCommand(argv=("npm", "start"), port=0), "port"),
        (lambda: ui.StartCommand(argv=("npm", "start"), port=70000), "port"),
        (lambda: ui.StartCommand(argv=("npm", "start"), port=True), "port"),  # type: ignore[arg-type]
        (lambda: ui.UITarget(technology="nextjs", kind="unknown", surface="web"), "kind"),
        (lambda: ui.UITarget(technology="nextjs", kind="app", surface="vr"), "surface"),
        (lambda: ui.UITarget(technology="nextjs", kind="app", surface="web", root="../escape"), "escapes"),
        (lambda: ui.FileSnippet(path="../secret", content="x"), "escapes"),
        (lambda: ui.ModuleNode(name="bad", root="/etc"), "relative path"),
        (lambda: ui.Detection(state="unknown", stack=()), "state"),
        (lambda: ui.normalize_stack("nextjs"), "sequence"),
        (lambda: ui.normalize_stack({"unexpected": []}), "found"),
        (lambda: ui.detect([], root="bad\x00path"), "root"),
    ],
    ids=[
        "empty-argv",
        "string-argv",
        "blank-argv-word",
        "parent-traversal-cwd",
        "posix-abs-cwd",
        "windows-drive-cwd",
        "zero-port",
        "high-port",
        "bool-port",
        "unknown-kind",
        "unknown-surface",
        "parent-traversal-root",
        "snippet-traversal",
        "module-abs-root",
        "unknown-state",
        "string-stack",
        "unknown-mapping-stack",
        "nul-root",
    ],
)
def test_boundary_validation_rejects_invalid_inputs(factory, match):
    with pytest.raises(ValueError, match=match):
        factory()


def test_cli_check_and_detect_work_from_file_stdin_and_subprocess(tmp_path):
    assert ui.check() == []

    check_out = io.StringIO()
    assert ui.main(["check"], stdout=check_out) == 0
    assert "stub" in check_out.getvalue()

    packet_path = tmp_path / "context.json"
    packet_path.write_text(
        json.dumps({
            "schema": ui.CONTEXT_SCHEMA,
            "stack": [{"id": "textual", "signs": []}],
            "modules": [{"name": "tui", "root": ".", "technologies": ["textual"]}],
            "edges": [],
            "paths": ["pyproject.toml"],
            "files": [{"path": "pyproject.toml", "content": '[project]\nname = "tui"\n'}],
        }),
        encoding="utf-8",
    )
    detect_out = io.StringIO()
    assert ui.main(["detect", str(packet_path), "--root", str(tmp_path)], stdout=detect_out) == 0
    parsed = json.loads(detect_out.getvalue())
    assert parsed["schema"] == ui.SCHEMA
    assert parsed["state"] == "stub"
    assert [item["id"] for item in parsed["stack"]] == ["textual"]

    stdin_out = io.StringIO()
    assert ui.main(["detect", "-"], stdin=io.StringIO('["reflex"]'), stdout=stdin_out) == 0
    assert json.loads(stdin_out.getvalue())["stack"] == [{"id": "reflex", "signs": []}]

    err_out = io.StringIO()
    assert ui.main(["detect", "-"], stdin=io.StringIO("{not-json"), stderr=err_out) == 2
    assert err_out.getvalue() != ""

    env = {**os.environ, "PYTHONPATH": str(REPO_ROOT)}
    proc = subprocess.run([sys.executable, "-m", "daodan", "ui", "check"], cwd=tmp_path, env=env,
                          capture_output=True, text=True, check=False)
    assert proc.returncode == 0, proc.stderr
    assert "ok" in proc.stdout


def test_ui_dataset_v2_validates_with_zero_leakage_and_balanced_splits():
    builder = _load_dataset_builder()
    out_dir = REPO_ROOT / "datasets" / "ui"
    assert builder.validate_dataset(out_dir) == []

    report = json.loads((out_dir / "report.json").read_text(encoding="utf-8"))
    assert report["schema"] == builder.DATASET_SCHEMA
    assert report["projects"] >= 100
    assert report["no_ui_projects"] >= 20
    assert set(report["surfaces"]) == set(ui.SURFACES)
    for rare in ("tui", "desktop", "webview", "ios", "android"):
        assert report["surfaces"][rare] >= 8, rare
    assert report["surfaces"]["windows"] >= 4
    assert set(report["kinds"]) == set(ui.UI_KINDS)
    assert report["grounding_pct"] >= 98.0
    assert sum(report["splits"].values()) == report["projects"]

    for split_name in ("train", "val", "test"):
        recs = [json.loads(ln) for ln in (out_dir / f"{split_name}.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
        assert any(not r["output"]["targets"] for r in recs), f"{split_name} missing no-UI cases"
        assert all(r["meta"]["files_included"] >= 1 for r in recs), f"{split_name} has record with zero fetched files"
        split_surfaces = {t["surface"] for r in recs for t in r["output"]["targets"]}
        assert split_surfaces == set(ui.SURFACES), f"{split_name} missing surfaces: {set(ui.SURFACES) - split_surfaces}"


def test_dataset_builder_helpers_trim_manifests_and_fix_surface_labels():
    builder = _load_dataset_builder()
    assert builder._infer_missing_surface("polar", {"interface": "CLI", "surface": "desktop", "argv": ["bun", "cli.ts"]}) is None
    assert builder._infer_missing_surface("atuin", {"interface": "Search", "surface": None, "argv": ["cargo", "run", "--", "search", "-i"]}) == "tui"
    assert builder._infer_missing_surface("actual", {"interface": "iOS app", "surface": None, "argv": ["cap", "run", "ios"]}) == "ios"
    assert builder._is_secret_path(".env") is True
    assert builder._is_secret_path(".env.example") is False

    pkg = json.dumps({"name": "web", "description": "long text", "scripts": {"dev": "vite"}, "dependencies": {"react": "19"}})
    trimmed = json.loads(builder._trim_package_json(pkg))
    assert "description" not in trimmed
    assert trimmed["scripts"] == {"dev": "vite"}
    assert trimmed["dependencies"] == ["react"]
