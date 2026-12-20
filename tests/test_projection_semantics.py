"""Semantic end-to-end verification of hidden-node projection, condition boolean algebra,
flow-to-projected-edge resolution, upstream relation aggregation, `.daodan` round-trip fidelity,
and concurrent `ViewCache` singleflight isolation.
"""
from __future__ import annotations

from contextlib import closing
import copy
import threading
import time

from daodan.core import (
    app_view,
    edge_view,
    project_file,
    project_rows,
    view_cache,
    visual,
)


def _natured_envelope() -> dict:
    return {
        "entities": [
            {"ref": "build:api", "type": "build", "name": "api", "location": "internal", "status": "confirmed"},
            {"ref": "build:web", "type": "build", "name": "web", "location": "internal", "status": "confirmed"},
            {"ref": "file:api/main.py", "type": "file", "name": "main.py", "path": "api/main.py", "location": "internal"},
            {"ref": "file:web/index.ts", "type": "file", "name": "index.ts", "path": "web/index.ts", "location": "internal"},
            {"ref": "external:gateway", "type": "external", "name": "Gateway", "location": "external",
             "node_type": "gateway", "status": "confirmed"},
            {"ref": "external:stripe", "type": "external", "name": "Stripe", "location": "external",
             "node_type": "servizio o API", "status": "confirmed"},
        ],
        "relations": [
            {"ref": "calls:external:gateway->build:api", "kind": "calls", "source": "external:gateway",
             "target": "build:api", "status": "confirmed", "counts": {"calls": 1},
             "generators": ["analysis"], "provenance": "analysis",
             "evidence": [{"path": "api/main.py", "line": 1}]},
            {"ref": "uses:file:api/main.py->external:stripe", "kind": "uses", "source": "file:api/main.py",
             "target": "external:stripe", "status": "confirmed", "counts": {"uses": 1},
             "generators": ["analysis"], "provenance": "analysis",
             "evidence": [{"path": "api/main.py", "line": 2}]},
        ],
        "memberships": [
            {"member": "file:api/main.py", "group": "build:api", "view": "physical"},
            {"member": "file:web/index.ts", "group": "build:web", "view": "physical"},
        ],
        "flows": [],
        "gaps": [],
        "meta": {},
        "technologies": [],
    }


def test_open_hidden_nature_group_retains_frame_boundary_dependencies_without_false_transitivity():
    # CE3: opening build:api in natures=["logico"], mode="hide" preserves build:api -> external:stripe via main.py.
    env = _natured_envelope()
    opened = app_view.view(env, ("build:api",), natures=["logico"], mode="hide")
    assert [g["id"] for g in opened["open"]] == ["build:api"]
    edge_pairs = {(e["source"], e["target"], e["id"]) for e in opened["edges"]}
    assert ("external:gateway", "build:api", "external:gateway->build:api") in edge_pairs
    assert ("build:api", "external:stripe", "build:api->external:stripe via") in edge_pairs

    # CE4: two unconnected hidden files inside open build:api attach to the build:api frame, never directly gateway->stripe.
    unconnected = {
        "entities": [
            *env["entities"],
            {"ref": "file:api/health.py", "type": "file", "name": "health.py", "path": "api/health.py", "location": "internal"},
            {"ref": "file:api/billing.py", "type": "file", "name": "billing.py", "path": "api/billing.py", "location": "internal"},
        ],
        "relations": [
            {"ref": "r_in", "kind": "calls", "source": "external:gateway", "target": "file:api/health.py",
             "status": "confirmed", "counts": {"calls": 1}, "evidence": [{"path": "api/health.py", "line": 1}]},
            {"ref": "r_out", "kind": "uses", "source": "file:api/billing.py", "target": "external:stripe",
             "status": "confirmed", "counts": {"uses": 1}, "evidence": [{"path": "api/billing.py", "line": 2}]},
        ],
        "memberships": [
            *env["memberships"],
            {"member": "file:api/health.py", "group": "build:api", "view": "physical"},
            {"member": "file:api/billing.py", "group": "build:api", "view": "physical"},
        ],
        "gaps": [],
        "meta": {},
        "technologies": [],
    }
    open_unconnected = app_view.view(unconnected, ("build:api",), natures=["logico"], mode="hide")
    pairs = {(e["source"], e["target"]) for e in open_unconnected["edges"]}
    assert ("external:gateway", "external:stripe") not in pairs
    assert pairs == {("external:gateway", "build:api"), ("build:api", "external:stripe")}

    # CE4b: a confirmed and an inferred route give one arrow with the weaker status, closed or open, as `_edges` does.
    joined = copy.deepcopy(unconnected)
    joined["relations"] = [
        {"ref": "r1", "kind": "calls", "source": "external:gateway", "target": "file:api/health.py", "status": "confirmed",
         "counts": {"calls": 1}, "evidence": [{"path": "api/health.py", "line": 1}]},
        {"ref": "r2", "kind": "uses", "source": "file:api/health.py", "target": "external:stripe", "status": "confirmed",
         "counts": {"uses": 1}, "evidence": [{"path": "api/health.py", "line": 2}]},
        {"ref": "r3", "kind": "calls", "source": "external:gateway", "target": "file:api/billing.py", "status": "inferred",
         "counts": {"calls": 1}, "evidence": [{"path": "api/billing.py", "line": 1}]},
        {"ref": "r4", "kind": "uses", "source": "file:api/billing.py", "target": "external:stripe", "status": "confirmed",
         "counts": {"uses": 1}, "evidence": [{"path": "api/billing.py", "line": 2}]},
    ]
    for groups in ((), ("build:api",)):
        through = [e for e in app_view.view(joined, groups, natures=["logico"], mode="hide")["edges"]
                   if (e["source"], e["target"]) == ("external:gateway", "external:stripe")]
        assert [(e["id"], e["status"], set(e["relations"])) for e in through] == [
            ("external:gateway->external:stripe via inferred", "inferred", {"r1", "r2", "r3", "r4"})
        ]


def test_hidden_cycle_inside_an_open_frame_keeps_its_incoming_dependency():
    env = _natured_envelope()
    env["memberships"][1]["group"] = "build:api"
    env["relations"] = [
        {"ref": ref, "kind": "calls", "source": src, "target": dst, "status": "confirmed",
         "counts": {"calls": 1}, "evidence": []}
        for ref, src, dst in [("entry", "external:gateway", "file:api/main.py"),
                              ("call", "file:api/main.py", "file:web/index.ts"),
                              ("return", "file:web/index.ts", "file:api/main.py")]
    ]
    opened = app_view.view(env, ("build:api",), natures=["logico"], mode="hide")
    assert [(e["source"], e["target"], e["relations"]) for e in opened["edges"]] == [
        ("external:gateway", "build:api", ["entry"])
    ]


def test_projected_edge_conditions_respect_parallel_disjunction_and_sequential_conjunction():
    # CE5a: unconditional parallel route + conditional route -> unconditional projected edge (True OR C == True).
    parallel_env = {
        "entities": [
            {"ref": "build:web", "type": "build", "name": "web", "location": "internal", "status": "confirmed"},
            {"ref": "build:api", "type": "build", "name": "api", "location": "internal", "status": "confirmed"},
            {"ref": "file:web/a.ts", "type": "file", "name": "a.ts", "path": "web/a.ts", "location": "internal"},
            {"ref": "file:api/b.py", "type": "file", "name": "b.py", "path": "api/b.py", "location": "internal"},
            {"ref": "external:gw", "type": "external", "name": "GW", "location": "external",
             "node_type": "gateway", "status": "confirmed"},
            {"ref": "external:pay", "type": "external", "name": "Pay", "location": "external",
             "node_type": "servizio o API", "status": "confirmed"},
        ],
        "relations": [
            {"ref": "c1", "kind": "calls", "source": "external:gw", "target": "file:web/a.ts",
             "status": "confirmed", "counts": {"calls": 1}, "evidence": []},
            {"ref": "c2", "kind": "uses", "source": "file:web/a.ts", "target": "external:pay",
             "status": "confirmed", "counts": {"uses": 1}, "evidence": []},
            {"ref": "c3", "kind": "calls", "source": "external:gw", "target": "file:api/b.py",
             "status": "confirmed", "condition": "RETRY_ENABLED=1", "counts": {"calls": 1}, "evidence": []},
            {"ref": "c4", "kind": "uses", "source": "file:api/b.py", "target": "external:pay",
             "status": "confirmed", "counts": {"uses": 1}, "evidence": []},
        ],
        "memberships": [
            {"member": "file:web/a.ts", "group": "build:web", "view": "physical"},
            {"member": "file:api/b.py", "group": "build:api", "view": "physical"},
        ],
        "gaps": [],
        "meta": {},
        "technologies": [],
    }
    [par_edge] = app_view.view(parallel_env, (), natures=["logico"], mode="hide")["edges"]
    assert "condition" not in par_edge

    # CE5b: sequential distinct conditions C1 -> C2 preserve explicit conjunction instead of becoming unconditional.
    seq_env = copy.deepcopy(parallel_env)
    seq_env["relations"] = [
        {"ref": "s1", "kind": "calls", "source": "external:gw", "target": "file:web/a.ts",
         "status": "confirmed", "condition": "BACKEND=stripe", "counts": {"calls": 1}, "evidence": []},
        {"ref": "s2", "kind": "calls", "source": "file:web/a.ts", "target": "file:api/b.py",
         "status": "confirmed", "condition": "BACKEND=adyen", "counts": {"calls": 1}, "evidence": []},
        {"ref": "s3", "kind": "uses", "source": "file:api/b.py", "target": "external:pay",
         "status": "confirmed", "counts": {"uses": 1}, "evidence": []},
    ]
    [seq_edge] = app_view.view(seq_env, (), natures=["logico"], mode="hide")["edges"]
    assert seq_edge["condition"] == "BACKEND=adyen && BACKEND=stripe"


def test_flow_resolves_steps_onto_projected_via_edges_under_hide_filter():
    # CE6: app_view.flow with natures and mode="hide" resolves step["edge"] onto the projected `via` arrow.
    flow_env = {
        "entities": [
            {"ref": "applicazione:shop", "type": "applicazione", "name": "Shop", "location": "internal",
             "node_type": "applicazione", "status": "confirmed"},
            {"ref": "schermata:shop/checkout", "type": "schermata", "name": "Checkout", "location": "internal",
             "node_type": "schermata", "status": "confirmed"},
            {"ref": "build:api", "type": "build", "name": "api", "location": "internal", "status": "confirmed"},
            {"ref": "build:other", "type": "build", "name": "other", "location": "internal", "status": "confirmed"},
            {"ref": "file:api/pay.py", "type": "file", "name": "pay.py", "path": "api/pay.py", "location": "internal"},
            {"ref": "file:other/o.py", "type": "file", "name": "o.py", "path": "other/o.py", "location": "internal"},
            {"ref": "symbol:api/pay.py::charge", "type": "symbol", "name": "charge", "path": "api/pay.py", "location": "internal"},
            {"ref": "external:stripe", "type": "external", "name": "Stripe", "location": "external",
             "node_type": "servizio o API", "status": "confirmed"},
        ],
        "relations": [
            {"ref": "triggers:schermata:shop/checkout->symbol:api/pay.py::charge", "kind": "triggers",
             "source": "schermata:shop/checkout", "target": "symbol:api/pay.py::charge", "status": "confirmed",
             "counts": {"triggers": 1}, "evidence": [{"path": "api/pay.py", "line": 10}]},
            {"ref": "uses:file:api/pay.py->external:stripe", "kind": "uses",
             "source": "file:api/pay.py", "target": "external:stripe", "status": "confirmed",
             "counts": {"uses": 1}, "evidence": [{"path": "api/pay.py", "line": 20}]},
        ],
        "memberships": [
            {"member": "schermata:shop/checkout", "group": "applicazione:shop", "view": "logical"},
            {"member": "file:api/pay.py", "group": "build:api", "view": "physical"},
            {"member": "file:other/o.py", "group": "build:other", "view": "physical"},
        ],
        "flows": [{
            "ref": "flow:pay",
            "entry": "schermata:shop/checkout",
            "entry_kind": "controllo dell'interfaccia",
            "complete": True,
            "nodes": ["schermata:shop/checkout", "symbol:api/pay.py::charge", "external:stripe"],
            "steps": [
                {"source": "schermata:shop/checkout", "target": "symbol:api/pay.py::charge", "type": "attiva",
                 "origin": "diretto", "generators": ["analysis"], "site": "api/pay.py:10"},
                {"source": "symbol:api/pay.py::charge", "target": "external:stripe", "type": "usa",
                 "origin": "diretto", "generators": ["analysis"], "site": "api/pay.py:20"},
            ],
            "gaps": [],
        }],
        "gaps": [],
        "meta": {},
        "technologies": [],
    }
    hide_view = app_view.view(flow_env, ("applicazione:shop",), natures=["persone", "fisico"], mode="hide")
    flow_detail = app_view.flow(
        flow_env, "flow:pay", ("applicazione:shop",), natures=["persone", "fisico"], mode="hide"
    )
    view_ids = {e["id"] for e in hide_view["edges"]}
    assert view_ids == {"schermata:shop/checkout->external:stripe via"}
    arrow, = hide_view["edges"]
    assert arrow["counts"] == {"triggers": 1, "uses": 1}
    assert arrow["families"] == []  # triggers has no family, so the whole arrow stays neutral
    assert [s["edge"] for s in flow_detail["steps"]] == [
        "schermata:shop/checkout->external:stripe via",
        "schermata:shop/checkout->external:stripe via",
    ]
    # A shared first step alone cannot identify which projected arrow carries the flow.
    flow_env["entities"].append({**flow_env["entities"][-1], "ref": "external:bank", "name": "Bank"})
    flow_env["relations"].append({**flow_env["relations"][-1], "ref": "bank", "target": "external:bank"})
    first, second = app_view.flow(
        flow_env, "flow:pay", ("applicazione:shop",), natures=["persone", "fisico"], mode="hide"
    )["steps"]
    assert first["edge"] is None and first["edge_reason"]
    assert second["edge"] == "schermata:shop/checkout->external:stripe via"


def test_upstream_link_relations_and_project_rows_preserve_grades_conditions_and_provenance(tmp_path):
    # CE7: visual._link_relations condition intersection is order-independent and store reads keep weakest grade.
    links = {
        "edges": [
            {"from": "a.py::f1", "to": "b.py::h", "type": "chiama", "origin": "dichiarato", "confidence": "declared",
             "site": "a.py:10", "route": ["svc", "GET", "/pay"], "offered": "b.py:5", "profile": "prod", "condition": "FLAG=1"},
            {"from": "a.py::f2", "to": "b.py::h", "type": "chiama", "origin": "dichiarato", "confidence": "declared",
             "site": "a.py:20", "route": ["svc", "GET", "/pay"], "offered": "b.py:5", "profile": "prod"},
            {"from": "w.py::save", "to": "store:db/orders", "type": "scrive", "origin": "osservato", "confidence": "observed",
             "site": "w.py:12", "profile": "prod", "condition": "DB=prod", "profile_site": "compose.yml:5"},
            {"from": "store:db/orders", "to": "r.py::load", "type": "legge", "origin": "dichiarato", "confidence": "declared",
             "site": "r.py:8", "profile": "prod"},
        ],
        "gaps": [],
    }
    fwd = visual._link_relations(links)
    rev = visual._link_relations({"edges": list(reversed(links["edges"])), "gaps": []})
    fwd_call = next(r for r in fwd if r["kind"] == "calls")
    rev_call = next(r for r in rev if r["kind"] == "calls")
    assert "condition" not in fwd_call and "condition" not in rev_call
    store_read = next(r for r in fwd if r["kind"] == "reads")
    assert store_read["status"] == "declared"
    assert store_read["condition"] == "DB=prod"
    assert store_read["profile_site"] == "compose.yml:5"

    # CE10 & CE11: static + observed call to the exact same symbol merges into one relation with analysis+run generators,
    # and view edges preserve generators & provenance.
    ends = list(edge_view.call_ends({
        "target_id": "b.py::foo",
        "confidence": "confirmed",
        "resolver": "scip-python",
        "observations": [{"target_id": "b.py::foo", "confidence": "observed", "resolver": "python-trace"}],
    }))
    rels: dict[str, dict] = {}
    for end in ends:
        visual._call(rels, "file:a.py", "file:b.py", {"file": "a.py", "span": [10, 12], **end})
    entities = {"file:a.py": {"status": "confirmed"}, "file:b.py": {"status": "confirmed"}}
    for rel in rels.values():
        rel["provenance"] = "analysis"
    visual._finish_relations(entities, rels)
    assert list(rels.keys()) == ["calls:file:a.py->file:b.py"]
    assert rels["calls:file:a.py->file:b.py"]["generators"] == ["analysis", "run"]
    [view_edge] = app_view._edges(list(rels.values()), {"file:a.py", "file:b.py"}, {})
    assert view_edge["generators"] == ["analysis", "run"]
    assert view_edge["provenance"] == "analysis"

    # CE8: project_rows round-trip preserves `observed` step grade and per-site `resolver` / `conflict`.
    rt_env = {
        "schema": "daodan/visual@1",
        "meta": {"project_root": "/tmp/p", "run_id": "r1", "target": ".", "snapshot_digest": "a" * 64,
                 "modules_digest": "b" * 64, "cards_digest": None, "created_at": "2026-12-14T00:00:00Z"},
        "entities": [
            {"ref": "file:a.py", "type": "file", "name": "a.py", "technical": "a.py", "path": "a.py",
             "description": "", "evidence": [], "gaps": [], "location": "internal", "species": "file", "concrete": True},
            {"ref": "file:b.py", "type": "file", "name": "b.py", "technical": "b.py", "path": "b.py",
             "description": "", "evidence": [], "gaps": [], "location": "internal", "species": "file", "concrete": True},
        ],
        "relations": [{
            "ref": "calls:file:a.py->file:b.py observed conflict", "kind": "calls", "source": "file:a.py", "target": "file:b.py",
            "status": "observed", "conflict": True, "generators": ["run"], "counts": {"calls": 1},
            "evidence": [{"path": "a.py", "line": 7, "resolver": "v8-inspector", "conflict": True}],
        }],
        "memberships": [],
        "flows": [{
            "ref": "flow:f1", "entry": "file:a.py", "entry_kind": "azione", "complete": True,
            "nodes": ["file:a.py", "file:b.py"],
            "steps": [{"source": "file:a.py", "target": "file:b.py", "type": "chiama", "origin": "osservato",
                       "generators": ["run"], "site": "a.py:7"}],
            "gaps": [],
        }],
        "gaps": [],
        "technologies": [],
    }
    rows = project_rows.assign(project_rows.from_envelope(rt_env), {})
    db_path = tmp_path / "roundtrip.daodan"
    project_file.create(
        db_path, name="Test", author="audit", rows=rows,
        source={"repository_uri": None, "git_commit": None, "git_committed_at": None, "tree_sha256": "c" * 64,
                "inventory_policy": "{}"},
        analysis={"daodan_version": "0.0.3", "config": {}},
    )
    with closing(project_file.open_project(db_path)) as db:
        reloaded = project_rows.to_envelope(db)
    assert reloaded["flows"][0]["steps"][0]["confidence"] == "observed"
    assert reloaded["relations"][0]["evidence"][0] == {
        "path": "a.py", "line": 7, "resolver": "v8-inspector", "conflict": True
    }


def test_view_cache_singleflight_runs_distinct_keys_concurrently(tmp_path):
    # Prepare a minimal `.daodan` project file and ensure a slow key does not block a fast distinct key.
    env = _natured_envelope()
    for ent in env["entities"]:
        ent.update(technical=ent["name"], description="", evidence=[], gaps=[],
                   species="modulo" if ent["type"] == "build" else ("file" if ent["type"] == "file" else ent.get("node_type", "servizio o API")),
                   concrete=True)
    rows = project_rows.assign(project_rows.from_envelope(env), {})
    db_path = tmp_path / "cache.daodan"
    project_file.create(
        db_path, name="CacheTest", author="audit", rows=rows,
        source={"repository_uri": None, "git_commit": None, "git_committed_at": None, "tree_sha256": "d" * 64,
                "inventory_policy": "{}"},
        analysis={"daodan_version": "0.0.3", "config": {}},
    )
    cache = view_cache.ViewCache()
    entered_slow = threading.Event()
    release_slow = threading.Event()
    calls = {"same_slow": 0}

    def slow_compute(_env, _sym):
        calls["same_slow"] += 1
        entered_slow.set()
        release_slow.wait(timeout=5)
        return {"slow": True}

    t1 = threading.Thread(target=lambda: cache.for_project_file(
        db_path, lambda p: closing(project_file.open_project(p)), ("slow",), slow_compute))
    t2 = threading.Thread(target=lambda: cache.for_project_file(
        db_path, lambda p: closing(project_file.open_project(p)), ("slow",), slow_compute))
    t1.start()
    assert entered_slow.wait(timeout=2)
    t2.start()
    t0 = time.monotonic()
    fast = cache.for_project_file(
        db_path, lambda p: closing(project_file.open_project(p)), ("fast",), lambda _e, _s: {"fast": True}
    )
    fast_elapsed = time.monotonic() - t0
    release_slow.set()
    t1.join(timeout=2)
    t2.join(timeout=2)
    assert fast == {"fast": True}
    assert fast_elapsed < 0.5
    assert calls["same_slow"] == 1
