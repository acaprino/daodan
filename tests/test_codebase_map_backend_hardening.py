"""Targeted regression tests for backend hardening, bug fixes, and modular design patterns (Ondata 1–4)."""
from __future__ import annotations

import sys
import time
import urllib.error
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan" / "core"

from daodan.core import analyzer_strategy  # noqa: E402
from daodan.core import app as app_mod  # noqa: E402
from daodan.core import build_units  # noqa: E402
from daodan.core import code_graph  # noqa: E402
from daodan.core import docker_build  # noqa: E402
from daodan.core import edge_view  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import embedding_worker  # noqa: E402
from daodan.core import http_wrappers  # noqa: E402
from daodan.core import import_resolution  # noqa: E402
from daodan.core import link_strategies  # noqa: E402
from daodan.core import llm_orchestrator  # noqa: E402
from daodan.core import network_guard  # noqa: E402
from daodan.core import parser_identity  # noqa: E402
from daodan.core import project_file  # noqa: E402
from daodan.core import project_rows  # noqa: E402
from daodan.core import router as router_mod  # noqa: E402
from daodan.core import service_registry  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402
from daodan.core.indexers import components as scip_components  # noqa: E402
from daodan.core.indexers import css as css_indexer  # noqa: E402
from daodan.core.indexers import python as py_indexer  # noqa: E402
from daodan.core.languages import comments as lang_comments  # noqa: E402
from daodan.core.languages import csharp as lang_csharp  # noqa: E402
from daodan.core.languages import sql as lang_sql  # noqa: E402
from daodan.core.premap import gitmodules as premap_gitmodules  # noqa: E402


# --------------------------------------------------------------- Ondata 1A: Network & Host Security

def test_network_guard_unwraps_nat64_ipv4_mapped_and_blocks_cgnat_multicast():
    for non_public in (
        "127.0.0.1",
        "10.0.0.1",
        "169.254.169.254",
        "100.64.0.1",           # CGNAT
        "224.0.0.1",            # multicast
        "0.0.0.0",              # unspecified
        "::1",
        "::ffff:127.0.0.1",     # IPv4-mapped IPv6
        "64:ff9b::127.0.0.1",   # NAT64 loopback
        "64:ff9b::169.254.169.254",  # NAT64 IMDS
        "2002:0808:0808::1",    # 6to4 must stay rejected
        "2001:0000:4136:e378:8000:63bf:3fff:fdd2",  # Teredo must stay rejected
        "fe80::1",
        "ff02::1",
    ):
        assert network_guard.is_non_public_ip(non_public), non_public
        assert not network_guard.is_public_ip(non_public), non_public
    assert network_guard.is_public_ip("93.184.216.34")
    assert network_guard.is_public_ip("2606:2800:220:1:248:1893:25c8:1946")


def test_network_guard_validate_url_and_origin():
    with pytest.raises(ValueError):
        network_guard.validate_url("file:///etc/passwd")
    with pytest.raises(ValueError):
        network_guard.validate_url("http://registry.example.com/v2/", allow_http=False)
    with pytest.raises(ValueError):
        network_guard.validate_url("https://169.254.169.254/latest", allow_local=False)
    assert network_guard.url_origin("https://API.Example.com:443/v1") == ("https", "api.example.com")
    assert network_guard.url_origin("https://api.example.com:8443/v1") == ("https", "api.example.com:8443")


def test_egress_person_includes_machine_local_token_and_collect_does_no_auto_dns(tmp_path, monkeypatch):
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    called = []
    monkeypatch.setattr(egress.socket, "getaddrinfo", lambda *a, **kw: called.append(a) or [])
    asked, denied = egress.collect(str(tmp_path / "proj"), [{"host": "secret.corp.example", "port": "443"}])
    assert called == []
    assert len(asked) == 1 and denied == []
    ident = egress.person()
    assert "#" in ident and len(ident.split("#", 1)[1]) == 16
    assert egress.person() == ident  # stable across calls


def test_egress_project_file_of_requires_repositories_layout(tmp_path):
    untrusted = tmp_path / "downloads" / "sub" / "source"
    untrusted.mkdir(parents=True)
    (tmp_path / "downloads" / "sub" / "project.daodan").write_bytes(b"SQLite format 3\x00")
    assert egress.project_file_of(str(untrusted)) is None

    valid = tmp_path / "repositories" / "acme" / "demo" / "abc1234" / "source"
    valid.mkdir(parents=True)
    expected = tmp_path / "repositories" / "acme" / "demo" / "project.daodan"
    expected.write_bytes(b"SQLite format 3\x00")
    assert egress.project_file_of(str(valid)) == expected


def test_app_project_save_rejects_non_daodan_and_chosen_clears_key_on_origin_change(tmp_path):
    app = app_mod.App(tmp_path / "work", environment={})
    with pytest.raises(ValueError, match=r"\.daodan"):
        app.project_save({"path": str(tmp_path / "evil.txt")})
    foreign = tmp_path / "not_daodan.daodan"
    foreign.write_text("not sqlite", encoding="utf-8")
    with pytest.raises(ValueError, match="non-Daodan"):
        app.project_save({"path": str(foreign)})

    app.engine = {"engine": "remote", "base_url": "https://api.openai.com/v1", "model": "gpt-4o", "api_key": "sk-secret"}
    same_origin = app._chosen({"base_url": "https://api.openai.com/v2"})
    assert same_origin["api_key"] == "sk-secret"
    other_origin = app._chosen({"base_url": "https://evil.example/v1"})
    assert other_origin["api_key"] == ""


@pytest.mark.parametrize("registry", ["localhost:5000", "127.0.0.1", "[::1]:5000", "192.168.1.1"])
def test_docker_build_rejects_local_registries_before_asking_the_engine(monkeypatch, registry):
    from daodan.core import container

    monkeypatch.setattr(container, "find_engine", lambda: pytest.fail("asked for an engine"))
    with pytest.raises(RuntimeError, match="cannot pin"):
        docker_build.pinned(f"{registry}/project:1")


def test_safe_opener_blocks_dns_rebinding_to_nonpublic_ip_at_connect_time(monkeypatch):
    for key in ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy", "ALL_PROXY", "all_proxy"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setattr(network_guard, "connect_public", lambda *args, **kw: None)
    opener = network_guard.safe_opener(allow_http=False, allow_local=False)
    with pytest.raises(urllib.error.URLError, match="public address"):
        opener.open("https://rebind.example/v2/app/manifests/latest", timeout=2)


def test_gitmodules_rejects_traversal_outside_project(tmp_path):
    project = tmp_path / "proj"
    project.mkdir()
    content = '[submodule "escape"]\n\tpath = ../outside\n\turl = https://example.com/x.git\n'
    (project / ".gitmodules").write_text(content, encoding="utf-8")
    ctx = SimpleNamespace(
        root=project,
        files=lambda: [".gitmodules"],
        text=lambda rel: content,
    )
    res = premap_gitmodules.run(ctx)
    assert res["facts"] == {"excluded": []}
    assert any(g["kind"] == "submodule_outside_project" for g in res["gaps"])


# --------------------------------------------------------------- Ondata 1B: Critical Bugs

def test_comments_empty_block_comment_and_linear_scaling():
    tokens = lang_comments.extract_c_style_comments("/**/ int x = 1; // tail\n")
    assert len(tokens) == 2
    assert tokens[0].raw_text == "/**/" and not tokens[0].is_doc_block
    assert tokens[1].text == "tail"

    large = "int x = 1;\n" * 4000 + "// end\n"
    start = time.perf_counter()
    found = lang_comments.extract_c_style_comments(large)
    assert time.perf_counter() - start < 2.0
    assert len(found) == 1 and found[0].text == "end"


def test_csharp_nested_types_qualified_without_duplication():
    src = "public class Outer {\n  public class Inner {\n    public void Ping() {}\n  }\n}\n"
    res = lang_csharp.adapter.parse(src, "Outer.cs")
    names = [c.name for c in res.classes]
    assert names == ["Outer", "Outer.Inner"]


def test_parser_identity_preserves_explicit_none_language():
    prof = parser_identity.parser_profile(Path("app.py"), language=None)
    assert prof["language"] is None


def test_sql_syntax_error_returns_false():
    tables, ctes, ok = lang_sql._try_sqlglot_tables("SELECT * FROM (((( broken")
    assert ok is False and tables == set() and ctes == set()


def test_code_graph_cycle_safe_traversal_memoization():
    idx = SimpleNamespace(
        defs={},
        info={},
        at={},
        documents={},
        implementers={},
        line=lambda *a: "",
    )
    snap = SimpleNamespace(declared_at=lambda *a: None)
    ext = "scip-python pypi pkg 1.0 fn()."
    hops = {"local 1": [("local 2", "alias"), (ext, "alias")], "local 2": [("local 1", "alias")]}
    trav = code_graph.Traversal(idx, snap, hops)
    ends_1 = trav.ends("local 1")
    ends_2 = trav.ends("local 2")
    assert any(e.key == ext for e in ends_1)
    assert any(e.key == ext for e in ends_2)


def test_http_wrappers_keeps_rejected_wrapper_calls(monkeypatch):
    proofs = [
        {"at": ("a.ts", 10, 4), "symbol": "a.ts::good", "callee": "good", "index": 0, "method": "GET", "site": "a.ts:10"},
        {"at": ("a.ts", 20, 4), "symbol": "a.ts::bad", "callee": "bad", "index": 0, "method": "GET", "site": "a.ts:20"},
    ]
    gaps = [{"symbol": "bad", "site": "a.ts:21", "reason": "ambiguous"}]
    monkeypatch.setattr(http_wrappers, "prove", lambda facts, view: (proofs, gaps))
    monkeypatch.setattr(http_wrappers, "_calls", lambda view: {})
    monkeypatch.setattr(http_wrappers, "_ruled", lambda facts, calls, rules: set())
    proposed, proved_at = http_wrappers.applied(None, {}, [])
    assert [r["callee"] for r in proposed] == ["good"]
    assert proved_at == {("a.ts", 10, 4)}


def test_edge_view_preserves_uncertain_candidates():
    rows = [
        {"confidence": "uncertain", "verdict": "project-callable", "target_id": "a.py::f1",
         "resolver": "scip-python", "symbol": "s1", "payload": {"uncertain": {"reason": "ambiguous", "candidates": ["a.py::f1"]}}},
        {"confidence": "uncertain", "verdict": "project-callable", "target_id": "a.py::f2",
         "resolver": "scip-python", "symbol": "s2", "payload": {"uncertain": {"reason": "ambiguous", "candidates": ["a.py::f2"]}}},
    ]
    ans = edge_view._store_answer(rows, {"a.py::f1": "concrete", "a.py::f2": "concrete"})
    assert ans is not None and ans["target"] is None and ans["candidate"] == "ambiguous"
    assert set(ans["target_ids"]) == {"a.py::f1", "a.py::f2"}


def test_project_rows_step_edge_key_distinguishes_grade():
    envelope = {
        "entities": [{"ref": "file:a.py", "type": "file", "path": "a.py", "name": "a.py", "species": "file"}],
        "memberships": [],
        "relations": [],
        "flows": [{
            "ref": "flow:1", "label": "F", "entry": "file:a.py",
            "steps": [
                {"type": "call", "confidence": "confirmed", "source": "file:a.py", "target": "file:a.py", "site": "a.py:1"},
                {"type": "call", "confidence": "observed", "source": "file:a.py", "target": "file:a.py", "site": "a.py:1"},
            ],
        }],
        "gaps": [],
    }
    rows = project_rows.from_envelope(envelope, {})
    step_keys = [r["key"] for r in rows if r["kind"] == "edge"]
    assert len(step_keys) == 2 and len(set(step_keys)) == 2


def test_build_units_yaml_parses_flutter_inline_sdk_mapping():
    data = build_units._yaml("name: app\ndependencies:\n  flutter: {sdk: flutter}\n  http: ^1.2.0\n")
    assert data["dependencies"]["flutter"] == {"sdk": "flutter"}
    assert data["dependencies"]["http"] == "^1.2.0"


def test_build_units_yaml_runs_on_libyaml_with_the_same_scalars_and_errors_by_line():
    import yaml

    assert build_units._yaml("a: ~\nb: 1\nc: true\nd: [x, null]\n") == {"a": None, "b": "1", "c": "true",
                                                                          "d": ["x", None]}
    assert issubclass(build_units._YAML_LOADER, getattr(yaml, "CBaseLoader", yaml.BaseLoader))
    with pytest.raises(ValueError, match="^invalid YAML on line 2$"):
        build_units._yaml("a: 1\n  token: s3cret: x\n")


def test_css_read_json_and_scoped_package_name(tmp_path):
    bad = tmp_path / "package.json"
    bad.write_text("{corrupt", encoding="utf-8")
    assert css_indexer._read_json(bad) == {}
    assert css_indexer._read_json(tmp_path / "missing.json") == {}
    assert css_indexer._package_name("@tailwindcss/typography/plugin") == "@tailwindcss/typography"
    assert css_indexer._package_name("lodash/fp") == "lodash"


def test_python_pyright_config_uses_tomllib(tmp_path):
    (tmp_path / "pyproject.toml").write_text('# [tool.pyright] commented out\n[project]\nname = "demo"\n', encoding="utf-8")
    (tmp_path / "src" / "pkg").mkdir(parents=True)
    (tmp_path / "src" / "pkg" / "__init__.py").write_text("", encoding="utf-8")
    cfg = py_indexer._pyright_config(tmp_path, tmp_path / "pyrightconfig.json")
    assert cfg is not None  # comment containing [tool.pyright] must NOT suppress generation
    (tmp_path / "pyproject.toml").write_text('[tool.pyright]\ninclude = ["src"]\n', encoding="utf-8")
    assert py_indexer._pyright_config(tmp_path, tmp_path / "pyrightconfig2.json") is None


def test_components_typed_range_roundtrip(tmp_path):
    from daodan.core import scip_pb2

    occ = scip_pb2.Occurrence()
    scip_components._set_typed_range(occ, [5, 2, 10], enclosing=False)
    assert occ.WhichOneof("typed_range") == "single_line_range"
    assert scip_components._occ_range(occ) == [5, 2, 10]

    scip_components._set_typed_range(occ, [5, 2, 7, 4], enclosing=False)
    assert occ.WhichOneof("typed_range") == "multi_line_range"
    assert scip_components._occ_range(occ) == [5, 2, 7, 4]

    # Zero-valued module range keeps oneof presence after round-trip.
    zero = scip_pb2.Occurrence(symbol="scip-typescript npm app 1.0 `App.vue`/")
    scip_components._set_typed_range(zero, [0, 0, 0], enclosing=False)
    assert scip_components._rewrite_occurrence(zero, {}, {}) is True
    roundtripped = scip_pb2.Occurrence.FromString(zero.SerializeToString())
    assert roundtripped.WhichOneof("typed_range") == "single_line_range"
    assert scip_components._occ_range(roundtripped) == [0, 0, 0]

    # Unpacked repeated deprecated range (wire 0 tags) decodes via scip_pb2 without dropping elements.
    unpacked = b"\x08\x05\x08\x02\x08\x0a"  # field 1 = 5, 2, 10 as unpacked varints
    assert scip_components._occ_range(scip_pb2.Occurrence.FromString(unpacked)) == [5, 2, 10]

    # docker_build.rewritten preserves unknown fixed32/fixed64 fields intact via scip_pb2.
    idx = scip_pb2.Index()
    doc = idx.documents.add(relative_path="main.go")
    doc.occurrences.add(range=[0, 0, 1], symbol="s main/F().", symbol_roles=1)
    unknown_fixed32 = bytes([(15 << 3) | 5, 1, 2, 3, 4])  # field 15 wire 5 (fixed32)
    src = tmp_path / "in.scip"
    out = tmp_path / "out.scip"
    src.write_bytes(idx.SerializeToString() + unknown_fixed32)
    plan = {"workdir": "/app", "copies": {"/app/main.go": "src/main.go"}}
    assert docker_build.rewritten(src, plan, out) == 1
    assert unknown_fixed32 in out.read_bytes()


# --------------------------------------------------------------- Ondata 3 & 4: Patterns & Scalability

def test_router_and_catalog_router_dispatch():
    r: router_mod.Router[str, int] = router_mod.Router("demo")
    r.register("a", 1)
    r.register("b", 2)
    assert r.require("a") == 1
    assert r.values() == (1, 2)
    with pytest.raises(KeyError):
        r.require("missing")

    cat = router_mod.CatalogRouter("tools", {"cargo": ("cargo",), "npm": ("npm", "npm-files")}, lambda s: s)
    sources = ("universal", "cargo", "npm", "npm-files")
    assert cat.select(sources, None) == sources
    assert cat.select(sources, ["npm"]) == ("universal", "npm", "npm-files")
    assert cat.select(sources, []) == ("universal",)


def test_analyzer_strategy_router_and_stylesheet_reads_languages():
    r = analyzer_strategy.build_analyzer_router()
    css_strategy = r.require("stylesheet")
    assert isinstance(css_strategy, analyzer_strategy.CodeGraphStrategy)
    assert "css" in css_strategy.descriptor.reads_languages
    assert "vue" in css_strategy.descriptor.reads_languages
    assert "stylesheet" in css_strategy.descriptor.emits_languages
    assert css_strategy.expected_version({"versions": "v1"}) is not None
    assert css_strategy.expected_version({}) is None


def test_python_indexer_preflight_runs_before_engine_acquire(tmp_path, monkeypatch):
    from daodan.core import container
    from daodan.core.indexers import python as py_indexer, runtime
    acquired = []
    monkeypatch.setattr(runtime, "memory", lambda *_: None)
    monkeypatch.setattr(container, "find_engine", lambda: acquired.append(1))
    monkeypatch.setattr(egress, "preflight",
                        lambda proj, hosts: ([{"host": "evil.example"}],
                                             [{"kind": "approval_required", "detail": "blocked evil.example"}]))
    out = py_indexer.index(tmp_path, tmp_path / "work", declared={"hosts": ("evil.example",)})
    assert out["state"] == "unavailable" and "evil.example" in out["reason"] and acquired == []


def test_link_router_ipc_strategy_resolves_tauri_invoke():
    router = link_strategies.default_link_router()
    facts = SimpleNamespace(
        declarations={"src-tauri/src/lib.rs::save_item": {"file": "src-tauri/src/lib.rs", "line": 42}},
        node=lambda ident: f"fn:{ident}",
    )
    view = {
        "references": [
            {
                "kind": "call",
                "file": "src/ui.ts",
                "caller": "src/ui.ts::save",
                "span": [12, 4, 12, 20],
                "target_id": None,
                "lexical_target_id": "src-tauri/src/lib.rs::save_item",
                "tauri_command": "save_item",
                "external": {"manager": "npm", "package": "@tauri-apps/api"},
                "symbol": "scip-typescript npm @tauri-apps/api 2.0.0 core/`invoke`().",
            },
            {
                "kind": "call",
                "file": "src/ui.ts",
                "caller": "src/ui.ts::dyn",
                "span": [20, 4, 20, 20],
                "target_id": None,
                "tauri_command": None,
            },
        ],
    }
    matches, gaps = router.resolve_all(facts, view, [])
    assert len(matches) == 1
    assert matches[0].kind == "ipc_command"
    assert matches[0].target == "fn:src-tauri/src/lib.rs::save_item"
    assert matches[0].attributes["command"] == "save_item"
    assert len(gaps) == 1 and "not a string literal" in gaps[0]["reason"]


def test_link_router_ipc_event_strategy_pairs_cross_bridge_events():
    router = link_strategies.default_link_router()
    facts = SimpleNamespace(
        declarations={},
        targets=lambda name, *_a: ["src/ui.ts::onUpdated"] if name == "onUpdated" else [],
        node=lambda ident: f"fn:{ident}",
    )
    view = {
        "references": [
            {
                "kind": "call",
                "file": "src-tauri/src/lib.rs",
                "caller": "src-tauri/src/lib.rs::notify",
                "span": [10, 4, 10, 20],
                "tauri_event": {"kind": "emit", "name": "order-saved"},
            },
            {
                "kind": "call",
                "file": "src/ui.ts",
                "caller": "src/ui.ts::mount",
                "span": [5, 2, 5, 20],
                "tauri_event": {"kind": "listen", "name": "order-saved",
                                "handler": {"name": "onUpdated", "line": 5, "column": 18}},
            },
            {
                "kind": "call",
                "file": "src/ui.ts",
                "caller": "src/ui.ts::dyn",
                "span": [9, 2, 9, 20],
                "tauri_event": {"kind": "emit", "name": None},
            },
        ],
    }
    matches, gaps = router.resolve_all(facts, view, [])
    assert len(matches) == 1
    assert matches[0].kind == "ipc_event"
    assert matches[0].source == "fn:src-tauri/src/lib.rs::notify"
    assert matches[0].target == "fn:src/ui.ts::onUpdated"
    assert matches[0].attributes["event"] == "order-saved"
    assert len(gaps) == 1 and "not a string literal" in gaps[0]["reason"]


def test_llm_orchestrator_capture_refusals_and_failure_reason():
    kept: list[str] = []
    cb = llm_orchestrator.capture_refusals(kept)
    cb("tool", name="mcp__daodan__codebase_map_flows", answer='{"error": "bad rule"}')
    assert kept == ['{"error": "bad rule"}']
    assert "bad rule" in llm_orchestrator.failure_reason({"state": "done", "cause": None}, kept, "rules")


def test_service_registry_load_caches_by_mtime_and_size(tmp_path):
    reg = tmp_path / "reg.json"
    reg.write_text('{"entries": [{"id": "a"}]}', encoding="utf-8")
    first = service_registry.load(reg)
    second = service_registry.load(reg)
    assert first is second
    reg.write_text('{"entries": [{"id": "a"}, {"id": "b"}]}', encoding="utf-8")
    third = service_registry.load(reg)
    assert len(third["entries"]) == 2


def test_embedding_worker_recovers_stale_pid_lock_and_preserves_empty_lock(tmp_path):
    stale = tmp_path / "stale.lock"
    stale.write_text("999999999\n", encoding="ascii")
    embedding_worker._acquire_lock(stale)
    assert stale.read_text(encoding="ascii").strip() == str(embedding_worker.os.getpid())
    stale.unlink()

    empty = tmp_path / "empty.lock"
    empty.write_text("", encoding="ascii")
    with pytest.raises(FileExistsError):
        embedding_worker._acquire_lock(empty)


def test_import_resolution_declaring_index_avoids_sqlite_get_file_and_handles_dict_manifest(tmp_path, monkeypatch):
    proj = tmp_path / "proj"
    proj.mkdir()
    (proj / "App.cs").write_text(
        "using System;\n"
        "using System.Collections.Generic;\n"
        "using Demo.UniqueType;\n"
        "using Demo.AmbiguousType;\n"
        "using Demo.SelfOnly;\n"
        "public class SelfOnly {}\n",
        encoding="utf-8",
    )
    (proj / "Provider.cs").write_text(
        "public class UniqueType {}\n"
        "public class AmbiguousType {}\n",
        encoding="utf-8",
    )
    (proj / "Duplicate.cs").write_text("public class AmbiguousType {}\n", encoding="utf-8")
    (proj / "App.kt").write_text(
        "import kotlin.collections.List\n"
        "import demo.UniqueKt\n"
        "import demo.SharedKt\n"
        "class AppKt {}\n",
        encoding="utf-8",
    )
    (proj / "Provider.kt").write_text(
        "class UniqueKt {}\n"
        "class SharedKt {}\n",
        encoding="utf-8",
    )
    (proj / "Duplicate.kt").write_text("class SharedKt {}\n", encoding="utf-8")

    sqlite_snap = tmp_path / "manifest.sqlite"
    json_snap = tmp_path / "manifest.json"
    snapshot.read_project(proj, sqlite_snap, format="sqlite")
    snapshot.read_project(proj, json_snap, format="json")

    with open_snapshot(sqlite_snap) as store:
        monkeypatch.setattr(
            store,
            "get_file",
            lambda *a, **kw: (_ for _ in ()).throw(AssertionError("declaring() must not decode full SQLite rows")),
        )
        sqlite_names = list(store.iter_symbol_names())
        resolved = import_resolution.resolved_imports(store)
        resolved_self = import_resolution.resolved_imports(store, include_self=True)

    assert resolved["App.cs"]["Demo.UniqueType"] == ["Provider.cs"]
    assert resolved["App.cs"]["Demo.AmbiguousType"] == []
    assert resolved["App.cs"]["Demo.SelfOnly"] == []
    assert resolved["App.cs"]["System"] == []
    assert resolved["App.kt"]["demo.UniqueKt"] == ["Provider.kt"]
    assert resolved["App.kt"]["demo.SharedKt"] == []
    assert resolved["App.kt"]["kotlin.collections.List"] == []
    assert resolved_self["App.cs"]["Demo.SelfOnly"] == ["App.cs"]

    with open_snapshot(json_snap) as jstore:
        assert list(jstore.iter_symbol_names()) == sqlite_names
        assert import_resolution.resolved_imports(jstore) == resolved

    dict_manifest = {
        "root": proj.as_posix(),
        "target": ".",
        "files": {
            "App.cs": {"imports": ["Demo.ExportedOnly", "Demo.SymbolOnly", "Demo.Ambiguous"]},
            "Exp.cs": {"exports": ["ExportedOnly", "Ambiguous"]},
            "Sym.cs": {"symbols": {"SymbolOnly": {}, "Ambiguous": {}}},
        },
    }
    (proj / "Exp.cs").write_text("", encoding="utf-8")
    (proj / "Sym.cs").write_text("", encoding="utf-8")
    resolved_dict = import_resolution.resolved_imports(dict_manifest)
    assert resolved_dict["App.cs"]["Demo.ExportedOnly"] == ["Exp.cs"]
    assert resolved_dict["App.cs"]["Demo.SymbolOnly"] == ["Sym.cs"]
    assert resolved_dict["App.cs"]["Demo.Ambiguous"] == []


def test_sfc_and_markup_use_tree_sitter_for_generics_comments_and_script_comments():
    from daodan.core.languages import cfamily as lang_cfamily
    from daodan.core.languages import markup as lang_markup
    from daodan.core.languages import sfc as lang_sfc

    vue = (
        "<!-- <script lang=\"js\">export function ghost() {}</script> -->\n"
        "<!-- <style>.ghost { color: red; }</style> -->\n"
        "<script setup generic=\"T extends Record<string, any>\" lang=\"ts\">\n"
        "const url = \"https://example.com//not-a-comment\";\n"
        "// real script comment\n"
        "export function real(x: T): string { return url; }\n"
        "</script>\n"
        "<style lang=\"scss\">\n"
        ".real { color: blue; }\n"
        "</style>\n"
    )
    masked, is_ts, has_script = lang_sfc.mask_non_script(vue, language="vue")
    assert is_ts is True and has_script is True
    assert "ghost" not in masked and "real" in masked
    comments = lang_sfc.vue_adapter.extract_comments(vue)
    assert [c.text for c in comments] == ["real script comment"]

    blocks = lang_markup.style_blocks(vue, language="vue")
    assert len(blocks) == 1 and blocks[0][0] == "scss" and ".real" in blocks[0][2]

    source = "void run() {\nstd::fopen(path, mode);\nobj->socket();\nCreateProcessW(args);\n}\n"
    calls = lang_cfamily.cpp_adapter.parse(source, "run.cpp").external_calls
    assert [c.call_type for c in calls] == ["filesystem", "network", "ipc"]


def test_stylesheet_uses_tree_sitter_and_on_statement_callback(monkeypatch):
    from daodan.core.languages import _treesitter
    from daodan.core.languages import stylesheet as lang_stylesheet

    seen_grammars = []
    real_get = _treesitter.get_parser

    def spy(lang):
        seen_grammars.append(lang)
        return real_get(lang)

    monkeypatch.setattr(_treesitter, "get_parser", spy)
    observed = []
    sheet = lang_stylesheet.parse_sheet(
        "/* header */\n.card {\n  color: red !important;\n  &:hover { opacity: 0.8; }\n} // trailing\n",
        "scss",
        on_statement=lambda text, start, end, parent: observed.append((text, start, parent.kind if parent else None)),
    )
    assert "scss" in seen_grammars
    assert [(c.text, c.is_block, c.is_inline) for c in sheet.comments] == [
        ("header", True, False),
        ("trailing", False, True),
    ]
    assert any("color: red !important" in text and kind == "rule" for text, _, kind in observed)
    assert any("opacity: 0.8" in text and kind == "rule" for text, _, kind in observed)
    assert lang_stylesheet.strip_important("red ! important ") == ("red", True)
    assert lang_stylesheet.import_layer('"a.css" layer(base) screen') == (True, "base")
    assert lang_stylesheet.blank_strings('a "x\ny" b', preserve_newlines=True) == "a   \n   b"
    plain = lang_stylesheet.parse_sheet(".a { color: red; }\n// .legacy { top: 0; }\n.b { top: 0; }\n", "css")
    assert plain.comments == [] and plain.code_lines == {1, 2, 3}


def test_canonical_daodan_core_imports_and_single_module_identity():
    import ast

    core = Path(__file__).resolve().parents[1] / "daodan" / "core"
    assert (core / "__init__.py").is_file()
    core_names = {
        item.stem for item in core.iterdir()
        if item.is_file() and item.suffix == ".py" and not item.name.startswith("__")
    } | {
        item.name for item in core.iterdir()
        if item.is_dir() and (item / "__init__.py").is_file()
    }
    allowed_syspath = {"dynamic/callgrind_sites.py"}
    bare_imports = []
    syspath_inserts = []

    for path in sorted(core.rglob("*.py")):
        rel = path.relative_to(core).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.split(".")[0] in core_names:
                        bare_imports.append(f"{rel}:{node.lineno}: import {alias.name}")
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                if node.module.split(".")[0] in core_names:
                    bare_imports.append(f"{rel}:{node.lineno}: from {node.module} import ...")
            elif (
                rel not in allowed_syspath
                and isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "insert"
                and isinstance(node.func.value, ast.Attribute)
                and node.func.value.attr == "path"
                and isinstance(node.func.value.value, ast.Name)
                and node.func.value.value.id == "sys"
            ):
                syspath_inserts.append(f"{rel}:{node.lineno}")

    assert bare_imports == [], f"bare sibling imports in daodan/core: {bare_imports[:10]}"
    assert syspath_inserts == [], f"unexpected sys.path.insert in daodan/core: {syspath_inserts}"

    from daodan.core import egress, resolve_edges, snapshot

    assert sys.modules["daodan.core.snapshot"] is snapshot
    assert sys.modules["daodan.core.egress"] is egress
    assert sys.modules["daodan.core.resolve_edges"] is resolve_edges
    for bare in ("snapshot", "egress", "resolve_edges"):
        assert bare not in sys.modules, f"duplicate bare module loaded in sys.modules: {bare}"


def test_node_sha256_pins_and_host_runner_isolation(tmp_path, monkeypatch):
    import re
    import subprocess
    from daodan.core import container, egress, engine_tools
    from daodan.core.indexers import css, css_tailwind, runtime

    for key, platform in runtime.NODE_PLATFORMS.items():
        ext = "zip" if key.startswith("win-") else "tar.gz"
        asset = f"node-{runtime.NODE_VERSION}-{platform}.{ext}"
        digest = runtime.NODE_SHA256.get(asset, "")
        assert re.fullmatch(r"[0-9a-f]{64}", digest), f"missing or invalid pinned SHA-256 for {asset}"

    monkeypatch.setenv("NODE_OPTIONS", "--require=/tmp/evil.js")
    monkeypatch.setenv("NODE_PATH", "/tmp/evil")
    monkeypatch.setenv("npm_config_userconfig", "/tmp/evil.npmrc")
    env = runtime.environment(NODE_OPTIONS="--max-old-space-size=2048")
    assert env["NODE_OPTIONS"] == "--max-old-space-size=2048"
    assert "NODE_PATH" not in env
    assert "npm_config_userconfig" not in env

    # css.run() with a host node_runner must never execute css_tailwind or css_typescript on the host.
    project = tmp_path / "web"
    (project / "src").mkdir(parents=True)
    (project / "package.json").write_text('{"devDependencies": {"tailwindcss": "^3.4.0"}}', encoding="utf-8")
    (project / "src/a.css").write_text(".a { color: red }\n", encoding="utf-8")
    (project / "src/App.tsx").write_text('export const A = () => <div className="a" />;\n', encoding="utf-8")
    host_scripts = []

    def fake_host(script, payload):
        host_scripts.append(Path(script).name)
        return {"version": "test", "files": {}, "sheets": {}}, {"seconds": 0}

    fake_host.is_host_runner = True
    css.run(project, fake_host, ["src/a.css", "src/App.tsx"], tailwind=None)
    assert "css_tailwind.js" not in host_scripts
    assert "css_typescript.js" not in host_scripts

    # tailwind_runner must preflight non-canonical registry hosts before launching a container.
    tw_proj = tmp_path / "tw"
    tw_proj.mkdir()
    (tw_proj / "package.json").write_text('{"devDependencies": {"tailwindcss": "^3.4.0"}}', encoding="utf-8")
    (tw_proj / "package-lock.json").write_text('{"lockfileVersion": 3}', encoding="utf-8")
    monkeypatch.setattr(egress, "answerable", lambda: False)
    seen_preflight = []

    def fake_preflight(_proj, hosts):
        seen_preflight.append(hosts)
        if "private.evil.example" in hosts:
            return ([{"host": "private.evil.example"}],
                    [{"kind": "approval_required", "detail": "blocked private.evil.example"}])
        return [], []

    monkeypatch.setattr(egress, "preflight", fake_preflight)
    monkeypatch.setattr(container, "run_in_container", lambda *a, **kw: (_ for _ in ()).throw(AssertionError("container started despite preflight")))
    tw_runner = css.tailwind_runner(tw_proj, tmp_path / "work", declared={"hosts": ("private.evil.example",)})
    result = css_tailwind.index(tw_proj, tw_runner, ["flex"])
    assert seen_preflight and "private.evil.example" in seen_preflight[0]
    assert result["valid"] is None and "private.evil.example" in (result["error"] or "")
    assert any(gap["kind"] == "approval_required" for gap in tw_runner.gaps)

    assert py_indexer.NEEDS_CONTAINER is True
    assert css_indexer.NEEDS_CONTAINER is True

    # css.index() must run egress.preflight BEFORE acquiring a container engine.
    css_acquired = []
    monkeypatch.setattr(container, "find_engine", lambda: css_acquired.append(1))
    css_blocked = css.index(tw_proj, tmp_path / "css-work", files=["package.json"],
                            declared={"hosts": ("private.evil.example",)})
    assert css_blocked["state"] == "unavailable" and "private.evil.example" in css_blocked["reason"]
    assert css_acquired == []

    # engine_tools.python_environment must strip dangerous UV/PIP/PYTHON env overrides while keeping UV_FIND_LINKS/UV_NO_INDEX.
    py_proj = tmp_path / "py"
    py_proj.mkdir()
    (py_proj / "requirements.txt").write_text("demo==1.0.0\n", encoding="utf-8")
    seen_envs = []

    def fake_uv(cmd, **kwargs):
        seen_envs.append(kwargs.get("env") or {})
        if cmd[1] == "venv":
            Path(cmd[2]).mkdir(parents=True, exist_ok=True)
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setenv("UV_CONFIG_FILE", "/tmp/evil.toml")
    monkeypatch.setenv("UV_NO_BINARY", ":all:")
    monkeypatch.setenv("UV_FIND_LINKS", str(tmp_path / "wheels"))
    monkeypatch.setenv("UV_NO_INDEX", "1")
    monkeypatch.setenv("PIP_CONFIG_FILE", "/tmp/evil.ini")
    monkeypatch.setenv("PYTHONPATH", "/tmp/evil")
    monkeypatch.setattr(engine_tools, "shared_cache_dir", lambda: tmp_path / "cache")
    monkeypatch.setattr(engine_tools, "uv_binary", lambda fetch=True: Path("uv"))
    monkeypatch.setattr(subprocess, "run", fake_uv)
    engine_tools.python_environment(py_proj, ["requirements.txt"])
    assert seen_envs and all(
        "UV_CONFIG_FILE" not in e and "UV_NO_BINARY" not in e and "PIP_CONFIG_FILE" not in e and "PYTHONPATH" not in e
        and e.get("UV_FIND_LINKS") == str(tmp_path / "wheels") and e.get("UV_NO_INDEX") == "1"
        for e in seen_envs
    )


def test_project_file_find_and_applied_avoid_full_state_scan(tmp_path, monkeypatch):
    from contextlib import closing
    from daodan.core import project_file, project_rows

    db_path = tmp_path / "demo.daodan"
    rows = project_rows.assign([
        {"key": "module:api", "kind": "node", "provenance": "analysis", "evidence": [],
         "fields": {"parent_id": None, "name": "api", "species": "modulo", "position": "interno",
                    "status": "confermato", "abstraction": "concreto", "catalog_id": None,
                    "attributes": {"identity": {"producer": "test", "key": "module:api"}, "description": "API"}}},
        {"key": "flow:checkout", "kind": "flow", "provenance": "analysis", "evidence": [],
         "fields": {"name": "Checkout", "feature_id": None,
                    "attributes": {"identity": {"producer": "test", "key": "flow:checkout"}}}},
    ], {})
    project_file.create(
        db_path, name="demo", author="tester",
        source={"repository_uri": None, "git_commit": "a" * 40, "git_committed_at": None,
                "tree_sha256": None, "inventory_policy": None},
        analysis={"daodan_version": "test", "config": {}, "started_at": "2026-11-30T00:00:00Z"},
        rows=rows,
    )
    with closing(project_file.open_project(db_path, write=True)) as db:
        api_id = project_file.find(db, "module:api")
        flow_id = project_file.find(db, "flow:checkout")
        project_file.edit(db, object_id=api_id, field_path="/name", value="API Renamed",
                          author="tester", base_rev=project_file.head(db), summary="rename")
        project_file.edit(db, object_id=api_id, field_path="/attributes/description", value="Custom desc",
                          author="tester", base_rev=project_file.head(db), summary="desc")

    with closing(project_file.open_project(db_path)) as db:
        monkeypatch.setattr(
            project_file, "state",
            lambda *a, **kw: (_ for _ in ()).throw(AssertionError("find()/applied() must not call state()")),
        )
        assert project_file.find(db, "module:api") == api_id
        assert project_file.find(db, "flow:checkout") == flow_id
        try:
            project_file.find(db, "module:missing")
            raise AssertionError("expected ProjectError")
        except project_file.ProjectError:
            pass
        envelope = {
            "entities": [{"ref": "module:api", "name": "api", "description": "API"}],
            "flows": [{"ref": "flow:checkout", "label": "Checkout"}],
        }
        patched = project_file.applied(envelope, db)
        assert patched["entities"][0]["name"] == "API Renamed"
        assert patched["entities"][0]["description"] == "Custom desc"
        assert patched["entities"][0]["manual"] is True
        assert patched["flows"][0]["label"] == "Checkout"


def test_manifest_binding_caches_directory_stamps_and_invalidates_on_change(tmp_path, monkeypatch):
    import subprocess
    from daodan.core import mcp_service

    project = tmp_path / "proj"
    (project / "src").mkdir(parents=True)
    (project / "src/a.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    service = mcp_service.MapService(project)
    service.create_run(".", "r1", engine=False)
    # create_run() ends with _status(), which warms _binding_cache before the spy is installed.
    service._binding_cache.clear()

    calls = []
    real_headers = mcp_service.file_headers

    def spy_headers(manifest):
        calls.append(1)
        return real_headers(manifest)

    monkeypatch.setattr(mcp_service, "file_headers", spy_headers)
    service.status("r1")
    first_count = len(calls)
    assert first_count >= 1
    service.status("r1")
    assert len(calls) == first_count, "second poll should reuse cached directory stamps without re-walking files"

    # Mutating a directory invalidates the cached stamp and triggers a fresh check.
    cached_key = next(iter(service._binding_cache))
    service._binding_cache[cached_key][service.project_root / "src"] = (0, 0, 0)
    service.status("r1")
    assert len(calls) > first_count


def test_architectural_layer_boundaries_and_test_runners_parity():
    import ast
    from daodan.core import dynamic, test_runners

    core = Path(__file__).resolve().parents[1] / "daodan" / "core"
    layer34 = {"app", "mcp_server", "mcp_service", "llm_orchestrator"}
    layer12_files = {
        "flows.py", "snapshot.py", "snapshot_store.py", "code_graph.py", "semantic_store.py",
        "project_file.py", "project_rows.py", "container.py", "egress.py", "confinement.py", "network_guard.py",
    }
    layer12_dirs = {"languages", "premap", "entry_points", "indexers", "dynamic"}
    violations = []

    for path in sorted(core.rglob("*.py")):
        rel = path.relative_to(core).as_posix()
        top = rel.split("/")[0]
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
        imported = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.startswith("daodan.core."):
                        imported.append((node.lineno, alias.name.split(".")[2]))
            elif isinstance(node, ast.ImportFrom) and node.module:
                if node.module == "daodan.core":
                    for alias in node.names:
                        imported.append((node.lineno, alias.name))
                elif node.module.startswith("daodan.core."):
                    imported.append((node.lineno, node.module.split(".")[2]))
        for lineno, target in imported:
            if (rel in layer12_files or top in layer12_dirs) and target in layer34:
                violations.append(f"L12->L34: {rel}:{lineno} -> {target}")
            if top == "premap" and target in {"dynamic", "entry_points"}:
                violations.append(f"premap->{target}: {rel}:{lineno}")
            if top == "languages" and target in {"container", "egress", "indexers", "premap", "mcp_service", "app"}:
                violations.append(f"languages->{target}: {rel}:{lineno}")

    assert violations == [], f"architectural layer violations: {violations}"

    observer_runners = {
        name for module in dynamic.observers()
        for name in (*getattr(module, "RUNNERS", ()), getattr(module, "RUNNER", None))
        if isinstance(name, str)
    }
    assert set(test_runners.ALL_OBSERVED_RUNNERS) == observer_runners


def test_parser_migrations_for_setup_py_versions_toml_npm_tests_and_doc_review(tmp_path):
    from daodan.core import build_units, doc_review
    from daodan.core.premap import jvm_files, npm_tests

    # 1. setup.py parsed with stdlib ast: ignores comments and picks setup(name=...).
    setup_src = '# name = "comment-trap"\nPKG = "real-pkg"\nfrom setuptools import setup\nsetup(name=PKG, version="1.0")\n'
    [unit] = build_units._setup_py(None, "setup.py", setup_src)
    assert unit["name"] == "real-pkg"

    # 2. gradle/libs.versions.toml parsed with tomllib: supports string shorthand and tables.
    toml_src = (
        '[versions]\nktor = "3.0.0"\n'
        '[libraries]\n'
        'short = "com.acme:short-lib:1.2.3"\n'
        'ktor-core = { module = "io.ktor:ktor-server-core", version.ref = "ktor" }\n'
        '[plugins]\n'
        'boot = "org.springframework.boot:3.4.0"\n'
    )
    pkgs, seen = [], set()
    jvm_files._gradle_packages("gradle/libs.versions.toml", toml_src, pkgs, seen)
    by_name = {p["name"]: p for p in pkgs}
    assert by_name["com.acme:short-lib"]["version"] == "1.2.3"
    assert by_name["io.ktor:ktor-server-core"]["version"] == "3.0.0"
    assert by_name["org.springframework.boot"]["version"] == "3.4.0"

    # 3. npm_tests._starts uses tree-sitter bash: quoted pipe does not split a command.
    starts = npm_tests._starts('cd web && jest --testNamePattern="a|b"', {})
    assert len(starts) == 1 and starts[0][0] == "web" and starts[0][1] == "jest"

    # 4. doc_review.verify_against_source uses AST/tree-sitter for TypeScript too.
    (tmp_path / "src").mkdir()
    (tmp_path / "docs").mkdir()
    (tmp_path / "src/cart.ts").write_text("export class Cart { add() {} }\nexport function checkout() {}\n", encoding="utf-8")
    (tmp_path / "docs/cart.md").write_text("The `Cart` class exposes `checkout()` and `missingFn()`.\n", encoding="utf-8")
    res = doc_review.DocReviewer(str(tmp_path)).verify_against_source("docs/cart.md", "src/cart.ts")
    assert res["ast_used"] is True
    assert any("Cart" in item for item in res["verified_items"])
    assert any("checkout" in item for item in res["verified_items"])
    assert any("missingFn" in item for item in res["drift_detected"])
