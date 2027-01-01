"""HTTP calls linked to the declared routes with no rule (`flows.link_facts` with `[]`).

A call the engine resolves into the client table (`daodan/data/http-clients.json`) asks for a route read where the table
says, as a rule reads it (`flows._value`); a call of a wrapper `http_wrappers.py` proves asks by the rule it proposes. The
routes offered are the ones `find_entry_points` declares (`entry-points.json`, service `*`). The snapshot is the one of
`fixtures/http-wrapper` with the index scip-typescript wrote for it (`src/static.ts` holds the direct calls); Noir's
report, which the container gives, is written here.
"""
import json
import sys
from pathlib import Path

import pytest

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))
from daodan.core import code_graph  # noqa: E402
from daodan.core import entry_points  # noqa: E402
from daodan.core import flows  # noqa: E402
from daodan.core import resolve_edges  # noqa: E402
from daodan.core.indexers import typescript  # noqa: E402
from test_codebase_map_flows import read_project  # noqa: E402
from test_codebase_map_flows_http_wrapper import FIXTURE, sources  # noqa: E402
from test_codebase_map_manifest_entries import noir_route  # noqa: E402

NOIR = {"endpoints": [  # the functions of `src/server.ts`, by line
    noir_route("/api/orders", "POST", "src/server.ts", "createOrder", 12),
    noir_route("/api/twin", "GET", "src/server.ts", "listPing", 11),
    noir_route("/api/twin", "GET", "src/server.ts", "showWindow", 16)]}


@pytest.fixture(scope="module")
def links(tmp_path_factory):
    return internal_routes(tmp_path_factory.mktemp("http-static"))


def internal_routes(work):
    from daodan.core.entry_points import noir
    manifest = read_project(work, sources())
    with code_graph.Snapshot(manifest) as snap:
        index = code_graph.Index(snap.root)
        index.load(FIXTURE / "index.scip")
        hops, traversal, _ = code_graph.adapter_traversal(typescript, index, snap)
        built = {language: code_graph.build(index, snap, language, hops,
                                            {"name": "scip-typescript", "version": typescript.VERSION}, None, traversal)
                 for language in ("javascript", "typescript")}
        code_graph.write_store(snap, resolve_edges.default_edge_store(manifest), built, f"scip-typescript@{typescript.VERSION}")
    entry_points.write(manifest, sources=(noir,), runner=lambda commands: [
        {"root": "/work", "returncode": 0, "stdout": json.dumps(NOIR), "stderr": ""}])
    return flows.link_facts(manifest, [])


def arcs(links, caller):
    return [(edge["to"], edge["route"]) for edge in links["edges"] if edge.get("route") and edge["from"] == caller]


def test_indexed_setting_preserves_only_the_configuration_key(tmp_path, monkeypatch):
    from daodan.core import address_sites, premap
    from test_codebase_map_memory_stores import PY_PREFIX, _write_indexed_project
    from test_codebase_map_protocol_stores import LexicalConfigAndEnvConstantUrlTests as fixture

    monkeypatch.setenv("BALANCES_ADDR", "private-canary.example")
    manifest = _write_indexed_project(tmp_path, "python", fixture.SOURCES, fixture.OCCURRENCES, PY_PREFIX)
    record = premap.load_record(manifest)
    address_sites.write(manifest, record["binding"]["inventory_digest"])
    links = flows.link_facts(manifest, [])
    site, = links["addresses"]
    assert site["grade"] == "unresolved" and site["host"] is None and not site["services"]
    assert site["configuration"] == {"key": "BALANCES_ADDR", "file": "app/web.py", "line": 9}
    assert "private-canary" not in json.dumps(links["addresses"])


def gaps(links, symbol):
    return [gap for gap in links["gaps"] if gap["symbol"] == symbol]


def test_a_call_of_the_client_meets_the_declared_route_of_its_method_and_path(links):
    assert arcs(links, "src/static.ts::createDirect") == [("src/server.ts::createOrder", ["*", "POST", "/api/orders"])]
    assert gaps(links, "src/static.ts::createDirect") == []


def test_with_no_rule_no_link_is_a_models(links):
    """The client table and a proved wrapper are Daodan's own reading: their links name the analysis, never a model."""
    from daodan.core import edge_view
    routes = [edge for edge in links["edges"] if edge.get("route")]
    assert routes and not [edge for edge in links["edges"] if edge.get("rule")]
    assert {tuple(edge_view.generators(edge)) for edge in routes} == {("analysis",)}
    assert not [gap for gap in links["gaps"] if gap.get("rule")]


def test_a_computed_url_is_a_gap(links):
    assert arcs(links, "src/static.ts::computedDirect") == []
    assert [(gap["site"], gap["reason"]) for gap in gaps(links, "src/static.ts::computedDirect")] == [
        ("src/static.ts:10", "rotta: route not a literal")]


def test_two_declared_routes_are_an_uncertain_link(links):
    assert arcs(links, "src/static.ts::twinDirect") == []
    [gap] = gaps(links, "src/static.ts::twinDirect")
    assert gap["reason"] == "route GET /api/twin: several handlers"  # the method is the table's default
    assert gap["candidates"] == ["src/server.ts::listPing", "src/server.ts::showWindow"]


def test_a_call_through_a_proved_wrapper_meets_the_declared_route(links):
    assert ("src/server.ts::createOrder", ["*", "POST", "/api/orders"]) in arcs(links, "src/callers.ts::useAll")
    # the wrapper's own call of the client reads its parameter: the calls of the wrapper ask, it does not
    assert gaps(links, "src/client.ts::plain") == []
