"""Unit tests for the 5-layer corpus verifier (`tests/references/verify_corpus.py`) and upgraded checkers."""
from __future__ import annotations

import copy
import json
import sys
from contextlib import closing
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flow_facts  # noqa: E402
import project_files  # noqa: E402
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


def test_l1_syncs_without_cache_catches_non_node_drift_and_rejects_commit_mismatch(tmp_path, monkeypatch):
    """Covers #21: L1 sync without --cache, non-node row drift (edge/flow/step/gap/evidence), and cache commit check."""
    import project_files
    import pytest

    source, system, graph, commands, expected = _minimal_valid("l1full")
    folder = _write_case(tmp_path, "l1full", source=source, system=system, graph=graph, commands=commands, expected=expected)
    blobs = ["package.json", "src/app.ts"]
    trees = ["src"]
    monkeypatch.setattr(real_references, "FIXTURES", tmp_path)
    project_files.write_from_tree("l1full", blobs, "2026-12-08T12:00:00Z", trees=trees, strict=True)

    # Clean without cache_dir
    assert verify_corpus.check_l1_sqlite("l1full", cache_dir=None, fixtures=tmp_path) == []

    # A command-only change has no node or gap delta. The saved register must still be checked.
    changed = json.loads(json.dumps(commands))
    changed["commands"][0]["argv"] = ["different"]
    (folder / "commands.json").write_text(json.dumps(changed), encoding="utf-8")
    errs = verify_corpus.check_l1_sqlite("l1full", fixtures=tmp_path)
    assert any("record:reference:commands" in error for error in errs)

    # Mutate gap description (non-node row) without regenerating -> L1 without cache must catch it
    commands_bad = json.loads(json.dumps(commands))
    commands_bad["gaps"] = [{"class": "no_debug", "what": "No debug.", "why": "none"}]
    # First write with original gap, then change gap text only (same UUID!)
    (folder / "commands.json").write_text(json.dumps(commands_bad), encoding="utf-8")
    project_files.write_from_tree("l1full", blobs, "2026-12-08T12:00:00Z", trees=trees, strict=True)
    commands_bad["gaps"][0]["what"] = "Mutated gap text without regenerating."
    (folder / "commands.json").write_text(json.dumps(commands_bad), encoding="utf-8")
    errs_gap = verify_corpus.check_l1_sqlite("l1full", cache_dir=None, fixtures=tmp_path)
    assert any("rows out of sync" in e for e in errs_gap)

    # Cache file with mismatched commit must fail in L1, L2, and project_files --from-cache
    bad_cache = tmp_path / "bad_cache"
    bad_cache.mkdir()
    (bad_cache / "l1full.json").write_text(
        json.dumps({"commit": "b" * 40, "committed_at": "2026-12-08T12:00:00Z", "blobs": blobs, "trees": trees}),
        encoding="utf-8",
    )
    assert any("tree cache commit" in e for e in verify_corpus.check_l1_sqlite("l1full", cache_dir=bad_cache, fixtures=tmp_path))
    assert any("tree cache commit" in e for e in verify_corpus.check_l2_coherence("l1full", cache_dir=bad_cache, fixtures=tmp_path))
    with pytest.raises(ValueError, match="cache commit"):
        project_files.main(["--from-cache", str(bad_cache), "l1full"])


def test_l2_runs_full_commands_shape_checks_and_verifies_flow_navigability(tmp_path, monkeypatch):
    """Covers #20 (environment, needs.env, logins, gaps in L2) and #22 (app_view.flow navigability in L2)."""
    import project_files

    source, system, graph, commands, expected = _minimal_valid("l2full")
    commands["environment"] = [
        {"name": "DUP", "secret": False, "required": False, "units": ["demo"], "read_in": "src/app.ts:1",
         "default_in": None, "what": "a"},
        {"name": "DUP", "secret": False, "required": False, "units": ["demo"], "read_in": "src/app.ts:1",
         "default_in": None, "what": "b"},
    ]
    commands["commands"][0]["needs"] = {"env": [{"name": "UNDECLARED_VAR", "at": "src/app.ts:1"}]}
    commands["logins"] = [{"unit": "demo", "method": "invalid_method", "at": "src/app.ts:1", "has": "x", "what": "w"}]
    commands["gaps"] = [{"class": "invented_gap", "what": "", "why": ""}]
    _write_case(tmp_path, "l2full", source=source, system=system, graph=graph, commands=commands, expected=expected)
    errs = "\n".join(verify_corpus.check_l2_coherence("l2full", fixtures=tmp_path))
    assert "variable DUP" in errs
    assert "UNDECLARED_VAR" in errs
    assert "login 0" in errs
    assert "invented_gap" in errs

    # Flow navigability: a step whose proof site matches no view edge between visible ends must fail L2
    from contextlib import closing
    import sqlite3

    src2, sys2, grp2, cmd2, exp2 = _minimal_valid("flowbad")
    fb_folder = _write_case(tmp_path, "flowbad", source=src2, system=sys2, graph=grp2, commands=cmd2, expected=exp2)
    monkeypatch.setattr(real_references, "FIXTURES", tmp_path)
    project_files.write_from_tree("flowbad", ["package.json", "src/app.ts"], "2026-12-08T12:00:00Z",
                                  trees=["src"], strict=True)
    assert verify_corpus.check_l2_coherence("flowbad", fixtures=tmp_path) == []

    # Point the flow step's `site` attribute at an unbacked file so `_match_step_edge` finds no proof in view
    with closing(sqlite3.connect(fb_folder / "flowbad.daodan")) as conn:
        ver_id, attrs_raw = conn.execute("SELECT version_id, attributes_json FROM edges WHERE kind = 'chiama'").fetchone()
        attrs = json.loads(attrs_raw)
        attrs["site"] = "src/missing.ts:99"
        conn.execute("UPDATE edges SET attributes_json = ? WHERE version_id = ?", (json.dumps(attrs), ver_id))
        conn.commit()
    flow_errs = verify_corpus.check_l2_coherence("flowbad", fixtures=tmp_path)
    assert any("unnavigable step" in e for e in flow_errs), flow_errs


def test_github_blob_fetcher_raises_on_truncated_tree_and_graphql_errors():
    """Covers #23: GitHubBlobFetcher fails explicitly on truncated git trees and HTTP 200 GraphQL errors."""
    import pytest

    fetcher = verify_corpus.GitHubBlobFetcher()

    def fake_truncated(url: str, body=None):
        if "/git/commits/" in url:
            return {"tree": {"sha": "t" * 40}, "committer": {"date": "2026-12-08T00:00:00Z"}}
        return {"truncated": True, "tree": []}

    fetcher._request_json = fake_truncated  # type: ignore[method-assign]
    with pytest.raises(RuntimeError, match="truncated"):
        fetcher.tree("https://github.com/org/demo", "a" * 40)

    fetcher._request_json = lambda url, body=None: {  # type: ignore[method-assign]
        "errors": [{"type": "RATE_LIMITED", "message": "API rate limit exceeded"}],
        "data": None,
    }
    with pytest.raises(RuntimeError, match="GraphQL error"):
        fetcher.blobs("https://github.com/org/demo", "a" * 40, ["README.md"])


SHEETS = sorted(path.stem for path in flow_facts.SHEETS.glob("*.json"))


def _answer(tmp_path: Path, case: str, change=lambda flow: None) -> dict:
    """What the App answers of the sheet's flow, from the reference after `change`."""
    from daodan.core import app_view, project_file, project_rows

    source, system, graph = ({**json.loads((real_references.FIXTURES / case / name).read_text(encoding="utf-8"))}
                             for name in ("source.json", "system.json", "graph.json"))
    flow = copy.deepcopy(next(one for one in system["flows"] if one["name"] == flow_facts.sheet_of(case)["flow"]))
    change(flow)
    rows = project_files.rows_of(source, {**system, "flows": [flow]}, graph, {})
    path = tmp_path / "case.daodan"
    path.unlink(missing_ok=True)
    project_file.create(path, name=case, author="reference", rows=project_rows.assign(rows, {}),
                        source={"repository_uri": source["repo"], "git_commit": source["commit"]},
                        analysis={"daodan_version": "reference", "config": {}})
    with closing(project_file.open_project(path)) as db:
        return app_view.flow(project_rows.to_envelope(db), f"flow:{flow['name']}")


@pytest.mark.parametrize("case", SHEETS)
def test_l5_the_written_file_tells_the_flow_as_the_source_does(case):
    assert verify_corpus.check_l5_answer(case) == []


@pytest.mark.parametrize("case", SHEETS)
def test_l5_does_not_depend_on_the_order_the_steps_are_listed_in(tmp_path, case):
    answer = _answer(tmp_path, case, lambda flow: flow["arrows"].reverse())
    assert flow_facts.problems(answer, flow_facts.sheet_of(case)) == []


def _else_of(step: dict) -> dict:
    return next(follower for follower in step["next"] if "else" in follower)


def _wrong(answer: dict, step: dict, wrong: str) -> None:
    """One mistake at a `step` that leads one way when a condition holds and another when it does not."""
    when, other = next(follower for follower in step["next"] if "when" in follower), _else_of(step)
    if wrong == "condition removed":
        when.pop("when")
        other.pop("else")
    elif wrong == "destinations swapped":
        when["to"], other["to"] = other["to"], when["to"]
    elif wrong == "wrong citation":
        when["site"] = other["site"] = f"{when['site']}0"
    elif wrong == "branch deleted":
        step["next"].remove(other)
    elif wrong == "false link":
        next(one for one in answer["steps"] if not one["next"])["next"] = [{"to": step["n"], "site": step["relation"]["site"]}]
    else:
        del step["next"]


@pytest.mark.parametrize("case", SHEETS)
def test_l5_fails_on_each_wrong_answer(tmp_path, case):
    right, sheet = _answer(tmp_path, case), flow_facts.sheet_of(case)
    branches = [index for index, step in enumerate(right["steps"]) if {"when", "else"} <= {key for item in step["next"] for key in item}]
    assert branches
    for wrong in ("condition removed", "destinations swapped", "wrong citation", "branch deleted", "false link", "succession dropped"):
        for index in branches:
            answer = copy.deepcopy(right)
            _wrong(answer, answer["steps"][index], wrong)
            assert flow_facts.problems(answer, sheet), (wrong, index + 1)


def test_l5_sees_a_shortcut_and_a_refusal_that_goes_on(tmp_path):
    """The two mistakes a path to every fact would hide: a step that skips the ones after it, a lost `else`."""
    right, sheet = _answer(tmp_path, "apache-answer"), flow_facts.sheet_of("apache-answer")
    at = {step["relation"]["site"]: index for index, step in enumerate(right["steps"])}
    saved, answered = at["internal/service/content/question_service.go:389"], at["internal/controller/question_controller.go:509"]
    shortcut = copy.deepcopy(right)
    shortcut["steps"][saved]["next"].append({"to": answered + 1, "site": "internal/controller/question_controller.go:509"})
    assert flow_facts.problems(shortcut, sheet)
    goes_on = copy.deepcopy(right)
    _else_of(goes_on["steps"][at["internal/service/tag_common/tag_common.go:264"]]).pop("else")
    assert flow_facts.problems(goes_on, sheet)


def test_l5_names_a_flow_that_is_not_there_and_one_without_a_start(monkeypatch):
    sheet = flow_facts.sheet_of("apache-answer")
    monkeypatch.setattr(flow_facts, "sheet_of", lambda case: {**sheet, "flow": "Renamed"})
    assert verify_corpus.check_l5_answer("apache-answer") == ['apache-answer [L5]: the run has no flow "flow:Renamed"']
    loop = {"steps": [{"n": 1, "relation": {"site": "a.py:1"}, "next": [{"to": 1, "site": "a.py:2"}]}]}
    assert flow_facts.problems(loop, {"facts": []}) == ["every step follows another: the flow has no start"]


def test_case_bundle_and_flows_all_match_single_flow_projection():
    from daodan.core import app_view

    bundle = verify_corpus.load_case_bundle("apache-answer")
    assert verify_corpus.check_l1_sqlite("apache-answer", bundle=bundle) == []
    assert verify_corpus.check_l2_coherence("apache-answer", bundle=bundle) == []
    assert verify_corpus.check_l5_answer("apache-answer", bundle=bundle) == []
    assert bundle.env is not None
    batched = app_view.flows_all(bundle.env)
    individual = [app_view.flow(bundle.env, item["ref"]) for item in bundle.env.get("flows", [])]
    assert batched == individual
