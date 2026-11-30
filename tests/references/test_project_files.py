"""The project file of a case holds nodes, edges, flows, steps and gaps aligned with `architettura.md`."""
from __future__ import annotations

import sys
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import project_files  # noqa: E402
from project_files import project_file, project_rows  # noqa: E402

PROOF = [{"at": "app.py:1", "has": "x"}]
SYSTEM = {
    "made": "d", "areas": [{"name": "a", "present": True}], "packages": [{"path": ".", "manifest": "p", "kind": "k"}],
    "gaps": [{"what": "g", "why": "w"}],
    "nodes": [{"name": "Shop", "type": "altro", "what": "w", "members": ["."], "proof": PROOF},
              {"name": "Orders", "type": "servizio o API", "inside": "Shop", "what": "w", "members": ["app.py::buy", "web/"],
               "on": ["Stripe"], "proof": PROOF},
              {"name": "Stripe", "type": "servizio o API", "position": "external", "registry": "stripe", "what": "w",
               "evidence": ["app.py"], "proof": PROOF},
              {"name": "Billing", "type": "entità", "position": "unseen", "where": "elsewhere", "what": "w", "proof": PROOF}],
    "flows": [{"name": "Purchase", "area": "a", "types": ["funzionale"], "nodes": ["Shop", "Orders", "Billing", "Stripe"],
               "entries": [{"node": "Shop", "kind": "rotta", "what": "POST /buy"}], "effects": [{"node": "Stripe", "what": "paid"}],
               "arrows": [{"from": "Shop", "to": "Orders", "data": "order", "kind": "chiama", "cite": "app.py:3", "has": "buy"},
                          {"from": "Billing", "to": "Orders", "data": "bill", "kind": "legge", "cite": "app.py:4", "has": "bill"},
                          {"from": "Orders", "to": "Stripe", "data": "card", "kind": "chiama", "cite": "app.py:5", "has": "pay"}]}]}
GRAPH = {
    "schema": "daodan/real-graph-expected/v1", "case": "x",
    "modules": [{"name": None, "root": ".", "manifest": "pyproject.toml", "languages": [],
                 "technologies": ["flask", "zod", "stripe", "my-helper"]}],
    "module_edges": [{"from": None, "to": "other", "kind": "http"}],
    "externals": [{"registry": "stripe", "type": "servizio o API", "declared_in": ["app.py:1"], "used_by": ["app.py::pay"]}],
    "entry_points": {"route": [{"module": ".", "method": "POST", "path": "/buy", "handler": "app.py::buy", "at": "app.py:3"}]},
    "routes": [{"caller": "web/a.js:1", "method": "POST", "path": "/buy", "handler": "app.py::buy"},
               {"caller": None, "method": "GET", "path": "/none", "handler": "app.py::buy"}],
    "external_calls": [{"caller": "app.py:9", "to": "stripe", "what": "pay"}, {"caller": "app.py:9", "to": "unknown", "what": "x"}],
    "stores": {"db/orders": {"node_type": "entità", "kind": "table", "declared_in": ["app.py:2"], "writes": ["app.py::buy"],
                             "reads": ["app.py::list_orders"]}},
    "config": [{"key": "K"}], "gaps": [{"what": "g2", "class": "c"}]}
COMMANDS = {"commands": [{"kind": "starts"}], "environment": [{"name": "KEY", "secret": True}], "logins": [{"unit": "."}],
            "gaps": [{"class": "no_tests", "what": "g3", "why": "w"}]}


def test_the_file_opens_and_follows_the_project_file_spec(tmp_path):
    rows = project_files.rows_of({"repo": "r", "commit": "c"}, SYSTEM, GRAPH, COMMANDS, frozenset({"web"}))
    path = tmp_path / "x.daodan"
    project_file.create(path, name="Shop", author="reference", rows=project_rows.assign(rows, {}),
                        source={"repository_uri": "r", "git_commit": "c" * 40}, analysis={"daodan_version": "reference", "config": {}})
    with closing(project_file.open_project(path)) as db:
        state = project_file.state(db).values()
    of = lambda kind: [row for row in state if row["kind"] == kind]
    names = {row["fields"]["name"]: row for row in of("node")}
    assert {"Shop", "Orders", "Stripe", "Billing", "Tecnologie", "Flask", "web", "app.py", "db/orders"} <= set(names)
    tech_nodes = {row["fields"]["catalog_id"] for row in of("node") if row["fields"]["species"] == "tecnologia"}
    assert tech_nodes == {"flask"}  # framework/tool only; catalog library (zod), service (stripe) and non-catalog (my-helper) stay off the graph
    root_attrs = names["."]["fields"]["attributes"]
    assert root_attrs["technologies"] == ["flask", "zod", "stripe"] and root_attrs["libraries"] == ["my-helper"]
    assert all(row["fields"]["species"] != "simbolo" for row in of("node"))
    assert names["Orders"]["fields"]["parent_id"] == names["Shop"]["id"]
    assert names["Orders"]["fields"]["status"] == "dedotto" and names["Billing"]["fields"]["status"] == "incompleto"
    assert names["app.py"]["fields"]["attributes"]["identity"]["path"] == "app.py"
    assert names["Stripe"]["fields"]["attributes"]["identity"]["key"] == "external:stripe"
    assert (names["Stripe"]["fields"]["position"], names["Billing"]["fields"]["position"]) == ("esterno", "non visto")
    assert names["Stripe"]["fields"]["catalog_id"] == "stripe" and len([n for n in names if n == "Stripe"]) == 1
    edges = {(row["fields"]["kind"], row["fields"]["source_id"], row["fields"]["target_id"]) for row in of("edge")}
    assert all(row["fields"]["grade"] == "dichiarato" for row in of("edge"))
    assert ("route", names["a.js"]["id"], names["app.py"]["id"]) in edges
    assert ("calls", names["app.py"]["id"], names["Stripe"]["id"]) in edges
    assert ("member", names["web"]["id"], names["Orders"]["id"]) in edges
    assert ("writes", names["app.py"]["id"], names["db/orders"]["id"]) in edges
    assert ("reads", names["db/orders"]["id"], names["app.py"]["id"]) in edges
    assert len(of("flow")) == 1 and of("variant")[0]["fields"]["name"] == "predefinita"
    steps = sorted(of("step"), key=lambda s: s["fields"]["display_order"])
    assert [step["fields"]["label"] for step in steps] == ["order", "bill", "card"]
    # Both control step 0 (Shop -> Orders) and legge step 1 (Billing -> Orders) join into step 2 (Orders -> Stripe).
    assert [len(step["transitions"]) for step in steps] == [1, 1, 0]
    assert of("record") == []
    assert len(of("gap")) == 3


def test_technology_resolution_guards_ecosystems_and_avoids_redundant_manifest_edges():
    assert project_files._resolve_tech("metro", ("javascript", "typescript")) is None
    assert project_files._resolve_tech("metro", ("kotlin",))["id"] == "metro-kotlin"
    assert project_files._resolve_tech("sqlx", ("rust",))["id"] == "sqlx-rust"
    assert project_files._resolve_tech("sqlx", ("go",))["id"] == "sqlx-go"
    assert project_files._resolve_tech("wiremock", ("rust",))["id"] == "wiremock-rs"
    assert project_files._resolve_tech("wiremock", ("python",)) is None
    dc = project_files._resolve_tech("docker-compose", ("python",))
    assert dc is not None and project_files._tech_category(dc) == "tool"
    graph = {**GRAPH, "modules": [{"name": "web", "root": "web", "manifest": "web/package.json",
                                   "languages": ["javascript"], "technologies": ["metro"]}]}
    rows = project_files.rows_of({"repo": "r", "commit": "c"}, SYSTEM, graph, COMMANDS, frozenset({"web"}))
    member_edges = [(r["fields"]["source_id"], r["fields"]["target_id"]) for r in rows
                    if r["kind"] == "edge" and r["fields"]["kind"] == "member" and r["fields"]["target_id"] == "module:web"]
    assert member_edges == [("directory:web", "module:web")]
