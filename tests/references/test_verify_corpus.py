"""Unit tests for the 4-layer corpus verifier (`tests/references/verify_corpus.py`) and upgraded checkers."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import real_references  # noqa: E402
import reference  # noqa: E402
import verify_corpus  # noqa: E402
from daodan.core import system_map  # noqa: E402


def _write_case(root: Path, case: str, *, source: dict, system: dict, graph: dict, commands: dict | None = None,
                expected: dict | None = None) -> Path:
    folder = root / case
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "source.json").write_text(json.dumps(source), encoding="utf-8")
    (folder / "system.json").write_text(json.dumps(system), encoding="utf-8")
    (folder / "graph.json").write_text(json.dumps(graph), encoding="utf-8")
    if commands is not None:
        (folder / "commands.json").write_text(json.dumps(commands), encoding="utf-8")
    if expected is not None:
        (folder / "expected.json").write_text(json.dumps(expected), encoding="utf-8")
    return folder


def _minimal_valid(case: str = "demo") -> tuple[dict, dict, dict, dict, dict]:
    source = {"repo": "https://github.com/org/demo", "commit": "a" * 40, "licence": "MIT", "why": "test"}
    system = {
        "case": case, "commit": "a" * 40, "made": "2026-12-08",
        "areas": [{"name": a, "present": a == "funzioni principali"} for a in system_map.AREAS],
        "packages": [{"path": ".", "manifest": "package.json", "kind": "npm-package"}],
        "gaps": [],
        "nodes": [
            {"name": "Demo", "type": "altro", "what": "Main app.", "members": ["src/app.ts"],
             "proof": [{"at": "src/app.ts:1", "has": "start"}]},
            {"name": "Stripe", "type": "gateway", "position": "external", "registry": "stripe",
             "family": "provider", "role": "payments", "mode": "API",
             "what": "Payments.", "evidence": ["src/app.ts:2"],
             "proof": [{"at": "src/app.ts:2", "has": "stripe"}]},
        ],
        "flows": [
            {"name": "Pay", "area": "funzioni principali", "types": ["funzionale"],
             "nodes": ["Demo", "Stripe"],
             "entries": [{"node": "Demo", "kind": "rotta", "what": "POST /pay"}],
             "effects": [{"node": "Stripe", "what": "paid"}],
             "arrows": [{"from": "Demo", "to": "Stripe", "data": "charge", "kind": "chiama",
                         "cite": "src/app.ts:2", "has": "stripe"}]}
        ],
    }
    graph = {
        "schema": real_references.GRAPH_SCHEMA, "case": case,
        "modules": [
            {"name": "demo", "root": ".", "tool": "npm", "manifest": "package.json",
             "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True,
             "description": "Demo web app.", "languages": ["typescript"], "technologies": ["react"]},
        ],
        "module_edges": [],
        "externals": [{"registry": "stripe", "type": "gateway", "declared_in": ["src/app.ts:2"], "used_by": ["demo"]}],
        "entry_points": {"route": [{"module": "demo", "method": "POST", "path": "/pay", "handler": "src/app.ts::pay", "at": "src/app.ts:2"}]},
        "routes": [],
        "external_calls": [{"caller": "src/app.ts:2", "to": "stripe", "what": "charge"}],
        "stores": {},
        "config": [],
        "gaps": [],
    }
    commands = {
        "schema": real_references.COMMANDS_SCHEMA, "case": case, "commit": "a" * 40, "made": "2026-12-08",
        "commands": [
            {"kind": "starts", "unit": "demo", "root": ".", "argv": ["npm", "run", "dev"], "source": "project",
             "grade": "dichiarato", "declared_in": "package.json:2", "has": "dev", "surface": "web",
             "what": "Start dev.", "in_daodan": "not measured"},
            {"kind": "tests", "unit": "demo", "root": ".", "argv": ["npm", "test"], "runner": "vitest", "source": "project",
             "grade": "dichiarato", "declared_in": "package.json:3", "has": "test",
             "what": "Run tests.", "in_daodan": "not measured"},
        ],
        "environment": [], "logins": [], "gaps": [],
    }
    expected = {"units": [{"root": ".", "manifest": "package.json"}]}
    return source, system, graph, commands, expected


def test_l2_catches_store_mismatch_framework_external_and_duplicate_module_collision(tmp_path):
    source, system, graph, commands, expected = _minimal_valid("bad")
    # 1) Missing store:* in graph.stores
    system["nodes"][0]["members"].append("store:db/orders")
    # 2) Framework in externals
    graph["externals"].append({"registry": "laravel", "type": "altro", "declared_in": ["package.json"], "used_by": []})
    # 3) Duplicate module name with ambiguous module_edge
    graph["modules"].append(
        {"name": "demo", "root": "desktop", "tool": "cargo", "manifest": "desktop/Cargo.toml",
         "category": "module", "kind": "app", "surfaces": ["webview"], "runnable": True,
         "description": "Desktop shell.", "languages": ["rust"], "technologies": []}
    )
    graph["module_edges"].append({"from": "demo", "to": "demo", "kind": "ipc"})
    # 4) Invalid external species + cross-file species mismatch
    graph["externals"][0]["type"] = "servizio o API"  # disagrees with system.json's "gateway"
    graph["externals"].append({"name": "S3 bucket", "type": "storage", "declared_in": ["package.json"], "used_by": []})

    _write_case(tmp_path, "bad", source=source, system=system, graph=graph, commands=commands, expected=expected)
    errs = verify_corpus.check_l2_coherence("bad", fixtures=tmp_path)
    joined = "\n".join(errs)
    assert "store:db/orders" in joined
    assert "laravel" in joined
    assert "unresolved or ambiguous" in joined or "ambiguous" in joined
    assert "species disagree" in joined
    assert "invalid external species 'storage'" in joined


def test_l3_catches_directory_as_manifest_and_uncovered_root_cargo_toml(tmp_path):
    source, system, graph, commands, expected = _minimal_valid("rustproj")
    graph["modules"] = [
        {"name": "crate-a", "root": "crates/a", "tool": "cargo", "manifest": "crates/a/datasources",
         "category": "module", "kind": "library", "surfaces": [], "runnable": False,
         "description": "Crate A.", "languages": ["rust"], "technologies": ["github-actions"]},
    ]
    expected = {"units": [{"root": "crates/a"}]}
    _write_case(tmp_path, "rustproj", source=source, system=system, graph=graph, commands=commands, expected=expected)

    blobs = {"Cargo.toml", "crates/a/Cargo.toml", "crates/a/src/lib.rs"}
    trees = {"crates", "crates/a", "crates/a/src", "crates/a/datasources"}
    errs = verify_corpus.check_l3_completeness("rustproj", blobs, trees, fixtures=tmp_path)
    joined = "\n".join(errs)
    assert "is a directory (tree)" in joined
    assert "root manifest 'Cargo.toml'" in joined
    assert "github-actions" in joined


def test_l4_verifier_falls_back_to_raw_on_truncated_graphql_blob(tmp_path):
    """Review Focus #4: GraphQL truncates >512 KB blobs; L4 detects byteSize mismatch and fetches full raw blob."""
    source, system, graph, commands, expected = _minimal_valid("bigfile")
    big_path = "src/ui/Features/Main/MainViewModel.cs"
    system["nodes"][0]["members"] = [f"{big_path}::MainViewModel.Save"]
    system["nodes"][0]["proof"] = [{"at": f"{big_path}:27800", "has": "public void Save()"}]
    system["nodes"][1]["evidence"] = [f"{big_path}:27800"]
    system["nodes"][1]["proof"] = [{"at": f"{big_path}:27800", "has": "public void Save()"}]
    system["flows"][0]["arrows"][0]["cite"] = f"{big_path}:27800"
    system["flows"][0]["arrows"][0]["has"] = "public void Save()"
    graph["entry_points"] = {"route": []}
    graph["externals"][0]["declared_in"] = [f"{big_path}:27800"]
    graph["external_calls"] = [{"caller": f"{big_path}:27800", "to": "stripe", "what": "charge"}]
    commands["commands"][0]["declared_in"] = "package.json:2"
    commands["commands"][0]["has"] = '"dev": "vite"'
    commands["commands"][1]["declared_in"] = "package.json:3"
    commands["commands"][1]["has"] = '"test": "vitest"'

    _write_case(tmp_path, "bigfile", source=source, system=system, graph=graph, commands=commands, expected=expected)

    full_lines = ["// pad"] * 27799 + ["public void Save() { /* stripe */ }"] + ["// tail"] * 200
    full_text = "\n".join(full_lines) + "\n"
    truncated_text = "\n".join(full_lines[:13262]) + "\n"
    pkg_text = '{\n  "dev": "vite",\n  "test": "vitest"\n}\n'

    class MockFetcher:
        def __init__(self):
            self.raw_calls: list[str] = []

        def tree(self, repo: str, commit: str):
            return {big_path, "package.json"}, {"src", "src/ui", "src/ui/Features", "src/ui/Features/Main"}, "2026-12-08T00:00:00Z"

        def blobs(self, repo: str, commit: str, paths):
            out = {}
            for p in paths:
                if p == big_path:
                    # Simulate GraphQL 512 KB truncation: text shorter than real byteSize
                    out[p] = (truncated_text, len(full_text.encode("utf-8")))
                elif p == "package.json":
                    out[p] = (pkg_text, len(pkg_text.encode("utf-8")))
            return out

        def raw_blob(self, repo: str, commit: str, path: str) -> str:
            self.raw_calls.append(path)
            return full_text if path == big_path else pkg_text

    fetcher = MockFetcher()
    assert verify_corpus.check_l4_veracity("bigfile", fetcher, fixtures=tmp_path) == []
    assert fetcher.raw_calls == [big_path]

    # Empty-line citation must be caught by L4
    full_lines_empty = list(full_lines)
    full_lines_empty[27798] = ""  # line 27799 is blank
    full_text = "\n".join(full_lines_empty) + "\n"
    system["nodes"][0]["proof"] = [{"at": f"{big_path}:27799", "has": "public void Save()"}]
    _write_case(tmp_path, "bigfile", source=source, system=system, graph=graph, commands=commands, expected=expected)
    errs = verify_corpus.check_l4_veracity("bigfile", fetcher, fixtures=tmp_path)
    assert any("empty line" in e for e in errs)

    # Important #5: `has` without `:line` must not be silently skipped by L4
    system["nodes"][0]["proof"] = [{"at": big_path, "has": "public void Save()"}]
    _write_case(tmp_path, "bigfile", source=source, system=system, graph=graph, commands=commands, expected=expected)
    errs = verify_corpus.check_l4_veracity("bigfile", fetcher, fixtures=tmp_path)
    assert any("requires a line number" in e for e in errs)

    # Important #4: self-loop in module_edges must be rejected by strict_shape
    graph["module_edges"] = [{"from": "demo", "to": "demo", "kind": "dependency"}]
    assert any("self-loop" in e for e in real_references.strict_shape("bigfile", graph))


def test_place_parser_handles_spaces_and_nested_symbols_in_checkers(tmp_path):
    """Review Focus #3: both `reference.py` and `real_references.py` accept spaces in paths and reject empty lines."""
    sub = tmp_path / "MonitorControl" / "View Controllers"
    sub.mkdir(parents=True)
    target = sub / "Main.swift"
    target.write_text("class Main {\n\n    func load() {}\n}\n", encoding="utf-8")

    proj = reference.Project(tmp_path)
    assert proj.cited("MonitorControl/View Controllers/Main.swift:3", "func load()", "test") == []
    assert any("empty line" in e for e in proj.cited("MonitorControl/View Controllers/Main.swift:2", "func load()", "test"))
    assert proj.member("MonitorControl/View Controllers/Main.swift::Main.load", "test") == []

    assert real_references._place_problem("MonitorControl/View Controllers/Main.swift:3", tmp_path) is None
    assert real_references._place_problem("MonitorControl/View Controllers/Main.swift::Main.load", tmp_path) is None
    assert real_references._place_problem("MonitorControl/View Controllers/Main.swift:2", tmp_path) is not None


def test_l1_verifies_generated_daodan_and_catches_sync_drift(tmp_path, monkeypatch):
    source, system, graph, commands, expected = _minimal_valid("okcase")
    folder = _write_case(tmp_path, "okcase", source=source, system=system, graph=graph, commands=commands, expected=expected)
    cache_dir = tmp_path / "cache"
    cache_dir.mkdir()
    blobs = ["package.json", "src/app.ts"]
    trees = ["src"]
    (cache_dir / "okcase.json").write_text(
        json.dumps({"commit": source["commit"], "committed_at": "2026-12-08T12:00:00Z", "blobs": blobs, "trees": trees}),
        encoding="utf-8",
    )
    import project_files
    monkeypatch.setattr(real_references, "FIXTURES", tmp_path)
    project_files.write_from_tree("okcase", blobs, "2026-12-08T12:00:00Z", trees=trees, strict=True)
    assert verify_corpus.check_l1_sqlite("okcase", cache_dir=cache_dir, fixtures=tmp_path) == []

    # Mutate module taxonomy attributes without changing node UUIDs -> L1 attribute sync must flag it
    graph["modules"][0]["description"] = "Changed description without regenerating."
    (folder / "graph.json").write_text(json.dumps(graph), encoding="utf-8")
    errs_attr = verify_corpus.check_l1_sqlite("okcase", cache_dir=cache_dir, fixtures=tmp_path)
    assert any("node attributes out of sync" in e for e in errs_attr)

    # Mutate graph.json adding a new store -> L1 UUID sync must flag out-of-sync
    graph["stores"]["db/items"] = {"node_type": "entità", "writes": [], "reads": []}
    (folder / "graph.json").write_text(json.dumps(graph), encoding="utf-8")
    errs = verify_corpus.check_l1_sqlite("okcase", cache_dir=cache_dir, fixtures=tmp_path)
    assert any("out of sync" in e for e in errs)
