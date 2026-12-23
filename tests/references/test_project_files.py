"""The project file of a case holds nodes, edges, flows, steps and gaps aligned with `project-file.md`."""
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
    registers = {r["fields"]["payload"]["section"]: r["fields"]["payload"]["items"] for r in of("record")}
    assert set(registers) == {"commands", "environment", "logins", "gaps", "areas", "packages",
                              "entry_points", "config", "technologies", "externals"}
    for source, names in ((SYSTEM, ("areas", "packages")), (COMMANDS, ("commands", "environment", "logins", "gaps")),
                          (GRAPH, ("config", "externals", "entry_points"))):
        for name in names:
            assert registers[name] == source[name]
    assert registers["technologies"][0]["technologies"] == root_attrs["technologies"]
    attrs = of("flow")[0]["fields"]["attributes"]
    assert attrs["entry_kind"] == "rotta" and attrs["effects"] == SYSTEM["flows"][0]["effects"]
    assert len(of("gap")) == 3


def test_registers_round_trip_without_granting_execution_or_copying_values(tmp_path):
    from daodan.core import project_records

    command = {"unit": ".", "kind": "deploys", "argv": ["npm", "publish"], "declared_in": "package.json:7",
               "has": "publish", "env": {"TOKEN": "omitted"}, "source": "project", "grade": "dichiarato"}
    commands = {**COMMANDS, "commands": [command, {"kind": "debug", "argv": [], "launcher": {"tool": "IDE"}}],
                "environment": [{"name": "TOKEN", "secret": True, "value": "omitted"}],
                "logins": [{"method": "form", "account": {"user": "omitted", "from": "seed"}}]}
    module = {**GRAPH["modules"][0], "category": "module", "kind": "app", "libraries": ["existing"]}
    graph = {**GRAPH, "modules": [module], "config": [{"key": "TOKEN", "default": "omitted"}]}
    rows = project_files.rows_of({}, SYSTEM, graph, commands)
    path = tmp_path / "example.daodan"
    project_file.create(path, name="Shop", author="reference", rows=project_rows.assign(rows, {}),
                        source={"git_commit": "a" * 40}, analysis={"daodan_version": "reference", "config": {}})
    with closing(project_file.open_project(path)) as db:
        records = project_records.kept(db, kind="reference")
        assert not project_file.command_log(db) and project_file.choice_kept(db) is None
        assert project_records.EDITABLE["reference"] == ()
        assert "omitted" not in str(records)
        data = {r["key"]: r["payload"]["items"] for r in records}
        assert data["reference:technologies"][0]["libraries"] == ["existing", "my-helper"]
        assert data["reference:commands"][0]["env"] == ["TOKEN"]
        assert data["reference:commands"][0]["argv"] == command["argv"]
        assert data["reference:commands"][1]["launcher"] == {"tool": "IDE"}
        assert data["reference:environment"] == [{"name": "TOKEN", "secret": True}]
        assert data["reference:logins"][0]["account"] == {"from": "seed"}
        assert data["reference:config"] == [{"key": "TOKEN"}]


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


def test_ambiguous_duplicate_module_name_is_rejected_not_miswired():
    """Review Focus #2: duplicate module names across folders never miswire into self-loops; strict rejects bare names."""
    import pytest

    base_sys = {**SYSTEM, "nodes": [SYSTEM["nodes"][0]], "flows": [], "gaps": []}
    graph = {
        **GRAPH,
        "modules": [
            {"name": "codex-monitor", "root": ".", "tool": "npm", "manifest": "package.json",
             "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True, "languages": ["typescript"],
             "technologies": []},
            {"name": "codex-monitor", "root": "src-tauri", "tool": "cargo", "manifest": "src-tauri/Cargo.toml",
             "category": "module", "kind": "app", "surfaces": ["webview"], "runnable": True, "languages": ["rust"],
             "technologies": []},
        ],
        "module_edges": [{"from": "codex-monitor", "to": "codex-monitor", "kind": "ipc", "at": ["src/ipc.ts:1"]}],
        "externals": [], "routes": [], "external_calls": [], "stores": {}, "gaps": [],
    }
    with pytest.raises(ValueError, match="ambiguous"):
        project_files.rows_of({"repo": "r", "commit": "c"}, base_sys, graph, {"gaps": []}, strict=True)

    # Even with strict=False, ambiguous bare names never emit a bogus self-loop edge.
    non_strict = project_files.rows_of({"repo": "r", "commit": "c"}, base_sys, graph, {"gaps": []}, strict=False)
    assert not [r for r in non_strict if r["kind"] == "edge" and r["fields"]["kind"] == "ipc"]

    # Qualified unit_keys emit the exact inter-module edge between distinct nodes.
    qualified = {
        **graph,
        "module_edges": [{"from": "codex-monitor@.", "to": "codex-monitor@src-tauri", "kind": "ipc", "at": ["src/ipc.ts:1"]}],
    }
    rows = project_files.rows_of({"repo": "r", "commit": "c"}, base_sys, qualified, {"gaps": []}, strict=True)
    ipc = [r for r in rows if r["kind"] == "edge" and r["fields"]["kind"] == "ipc"]
    assert len(ipc) == 1
    assert (ipc[0]["fields"]["source_id"], ipc[0]["fields"]["target_id"]) == (
        "module:codex-monitor@.", "module:codex-monitor@src-tauri"
    )


def test_same_root_module_identity_and_merging():
    """Review Focus #1: multi-ecosystem same-root units stay distinct; same-ecosystem duplicates fail strict."""
    import pytest

    base_sys = {**SYSTEM, "nodes": [SYSTEM["nodes"][0]], "flows": [], "gaps": []}
    multi_eco = {
        **GRAPH,
        "modules": [
            {"name": "bookstack", "root": ".", "tool": "composer", "manifest": "composer.json",
             "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True, "languages": ["php"],
             "technologies": []},
            {"name": None, "root": ".", "tool": "npm", "manifest": "package.json",
             "category": "support", "kind": "tooling", "surfaces": [], "runnable": False, "languages": ["javascript"],
             "technologies": []},
        ],
        "module_edges": [], "externals": [], "routes": [], "external_calls": [], "stores": {}, "gaps": [],
    }
    rows = project_files.rows_of({"repo": "r", "commit": "c"}, base_sys, multi_eco, {"gaps": []}, strict=True)
    mod_keys = sorted(r["key"] for r in rows if r["kind"] == "node" and r["fields"]["species"] == "modulo")
    assert mod_keys == ["module:.@npm", "module:bookstack"]

    same_eco_dup = {
        **multi_eco,
        "modules": [
            {"name": "jhipster", "root": ".", "tool": "npm", "manifest": "package.json",
             "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True, "languages": [], "technologies": []},
            {"name": "jhipster", "root": ".", "tool": "angular", "manifest": "angular.json",
             "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True, "languages": [], "technologies": []},
        ],
    }
    with pytest.raises(ValueError, match="duplicate same-ecosystem"):
        project_files.rows_of({"repo": "r", "commit": "c"}, base_sys, same_eco_dup, {"gaps": []}, strict=True)


def test_root_dot_module_owns_its_files_in_app_view(tmp_path):
    """Files outside submodules under root '.' belong to the root module so app_view leaves 0 unassigned."""
    from daodan.core import app_view

    base_sys = {
        **SYSTEM,
        "nodes": [
            {"name": "Demo", "type": "altro", "what": "w", "members": ["src/index.ts", "apps/web/App.tsx"],
             "proof": [{"at": "src/index.ts:1", "has": "x"}]},
        ],
        "flows": [], "gaps": [],
    }
    graph = {
        **GRAPH,
        "modules": [
            {"name": "core", "root": ".", "tool": "npm", "manifest": "package.json",
             "category": "module", "kind": "library", "surfaces": [], "runnable": False, "languages": ["typescript"],
             "technologies": []},
            {"name": "web", "root": "apps/web", "tool": "npm", "manifest": "apps/web/package.json",
             "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True, "languages": ["typescript"],
             "technologies": []},
        ],
        "module_edges": [], "externals": [], "routes": [], "external_calls": [], "stores": {}, "gaps": [],
    }
    rows = project_files.rows_of({"repo": "r", "commit": "c"}, base_sys, graph, {"gaps": []},
                                 frozenset({"src", "apps", "apps/web"}), strict=True)
    path = tmp_path / "root_files.daodan"
    project_file.create(path, name="Demo", author="reference", rows=project_rows.assign(rows, {}),
                        source={"repository_uri": "r", "git_commit": "c" * 40},
                        analysis={"daodan_version": "reference", "config": {}})
    with closing(project_file.open_project(path)) as db:
        view = app_view.view(project_rows.to_envelope(db))
    assert view["unassigned"]["count"] == 0
    by_id = {n["id"]: n for n in view["nodes"]}
    assert "src/index.ts" in by_id["module:core"]["files"]
    assert "apps/web/App.tsx" in by_id["module:web"]["files"]


def test_place_parser_handles_spaces_and_nested_symbols():
    """Review Focus #3: spaces in paths, `:line`, nested `.` and `::` in symbols parse cleanly; bad strings reject."""
    rr = project_files.real_references
    assert rr.parse_place("MonitorControl/View Controllers/Main.swift:12") == (
        "MonitorControl/View Controllers/Main.swift", 12, None
    )
    assert rr.parse_place("src/A.cs::Outer.Inner.Run") == ("src/A.cs", None, "Outer.Inner.Run")
    assert rr.parse_place("lib/a.rb::Api::UsersController.show") == ("lib/a.rb", None, "Api::UsersController.show")
    assert rr.parse_place("https://example.com/a") is None
    assert rr.parse_place("src/*.py") is None
    assert rr.parse_place("src/a.py:0") is None
    assert rr.parse_place("") is None

    rows = project_files.Rows()
    assert rows.place("MonitorControl/View Controllers/Main.swift:12") == "file:MonitorControl/View Controllers/Main.swift"
    assert rows.place("src/A.cs::Outer.Inner.Run") == "file:src/A.cs"
    ev = rows.evidence(["MonitorControl/View Controllers/Main.swift:12", "src/A.cs::Outer.Inner.Run"])
    assert ev == [
        {"kind": "source", "locator": "MonitorControl/View Controllers/Main.swift", "start_line": 12},
        {"kind": "source", "locator": "src/A.cs", "symbol": "Outer.Inner.Run"},
    ]


def test_static_routes_and_tech_aliases_and_no_framework_externals():
    import pytest

    base_sys = {
        **SYSTEM,
        "nodes": [
            {"name": "Shop", "type": "altro", "what": "w", "members": ["."], "proof": PROOF},
            {"name": "Orders", "type": "servizio o API", "inside": "shop", "what": "w",
             "members": ["app.py::buy"], "proof": PROOF},
        ],
        "flows": [], "gaps": [],
    }
    graph = {
        **GRAPH,
        "modules": [{"name": "app", "root": ".", "tool": "npm", "manifest": "package.json",
                     "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True,
                     "languages": ["typescript"], "technologies": ["github-actions", "tailwindcss", "junit5"]}],
        "module_edges": [],
        "externals": [],
        "routes": [
            {"caller": "web/nav.ts:5", "method": "GET", "path": "/assets/logo.svg", "static": "public/logo.svg"},
            {"caller": None, "method": "GET", "path": "/health", "handler": "app.py::health"},
        ],
        "external_calls": [], "stores": {}, "gaps": [],
    }
    rows = project_files.rows_of({"repo": "r", "commit": "c"}, base_sys, graph, {"gaps": []},
                                 frozenset({"web", "public"}), strict=True)
    by_key = {r["key"]: r for r in rows}
    # Case-insensitive inside lookup via system_map.key()
    assert by_key["node:Orders"]["fields"]["parent_id"] == "node:Shop"
    # Aliases resolved to canonical registry ids on the module; only framework/tool (`junit`) becomes a technology node
    mod_attrs = by_key["module:app"]["fields"]["attributes"]
    assert mod_attrs["technologies"] == ["github.actions", "tailwind", "junit"]
    assert "libraries" not in mod_attrs
    tech_ids = {r["fields"]["catalog_id"] for r in rows if r["kind"] == "node" and r["fields"]["species"] == "tecnologia"}
    assert tech_ids == {"junit"}
    # Static route creates route edge to public/logo.svg
    route_edges = [(r["fields"]["source_id"], r["fields"]["target_id"]) for r in rows
                   if r["kind"] == "edge" and r["fields"]["kind"] == "route"]
    assert ("file:web/nav.ts", "file:public/logo.svg") in route_edges
    # Callerless route preserved on target file attributes
    assert any(r["path"] == "/health" for r in by_key["file:app.py"]["fields"]["attributes"].get("routes", []))

    # Framework in externals rejected under strict=True
    bad_ext = {**graph, "externals": [{"registry": "laravel", "type": "altro", "declared_in": ["composer.json"]}]}
    with pytest.raises(ValueError, match="frameworks and libraries"):
        project_files.rows_of({"repo": "r", "commit": "c"}, base_sys, bad_ext, {"gaps": []}, strict=True)


def test_step_transitions_connects_terminal_reads_and_parallel_entries():
    sys_read = {
        **SYSTEM,
        "nodes": [
            {"name": "User", "type": "attore", "position": "external", "what": "w", "proof": PROOF},
            {"name": "API", "type": "servizio o API", "what": "w", "members": ["app.py"], "proof": PROOF},
            {"name": "DB", "type": "database", "position": "external", "registry": "postgresql", "what": "w", "proof": PROOF},
            {"name": "Queue", "type": "coda", "position": "external", "registry": "redis", "what": "w", "proof": PROOF},
        ],
        "flows": [
            {"name": "ReadOnly", "area": "a", "types": ["funzionale"], "nodes": ["User", "API", "DB"],
             "entries": [{"node": "User", "kind": "rotta", "what": "GET /x"}], "effects": [],
             "arrows": [
                 {"from": "User", "to": "API", "data": "req", "kind": "chiama", "cite": "app.py:1", "has": "x"},
                 {"from": "DB", "to": "API", "data": "rows", "kind": "legge", "cite": "app.py:2", "has": "y"},
             ]},
            {"name": "FanOut", "area": "a", "types": ["funzionale"], "nodes": ["API", "DB", "Queue"],
             "entries": [{"node": "API", "kind": "rotta", "what": "POST /y"}], "effects": [],
             "arrows": [
                 {"from": "API", "to": "DB", "data": "save", "kind": "scrive", "cite": "app.py:3", "has": "z"},
                 {"from": "API", "to": "Queue", "data": "emit", "kind": "chiama", "cite": "app.py:4", "has": "w"},
             ]},
        ],
        "gaps": [],
    }
    graph = {**GRAPH, "modules": [], "module_edges": [], "externals": [], "routes": [], "external_calls": [], "stores": {}, "gaps": []}
    rows = {r["key"]: r for r in project_files.rows_of({"repo": "r", "commit": "c"}, sys_read, graph, {"gaps": []})}
    assert rows["flow:ReadOnly#step:0"]["transitions"] == [{"to_step_id": "flow:ReadOnly#step:1"}]
    assert rows["flow:FanOut#step:0"]["transitions"] == [{"to_step_id": "flow:FanOut#step:1"}]


def test_chained_reads_and_independent_writers_do_not_imply_a_sequence():
    flow = {**SYSTEM["flows"][0], "arrows": [
        {"from": "Billing", "to": "Orders", "kind": "legge", "data": "cached", "cite": "app.py:3", "has": "x"},
        {"from": "Orders", "to": "Shop", "kind": "legge", "data": "read", "cite": "app.py:4", "has": "y"},
        {"from": "Stripe", "to": "Shop", "kind": "scrive", "data": "metric", "cite": "app.py:5", "has": "z"},
    ]}
    rows = {r["key"]: r for r in project_files.rows_of({}, {**SYSTEM, "flows": [flow]}, GRAPH, COMMANDS)}
    assert rows["flow:Purchase#step:0"]["transitions"] == [{"to_step_id": "flow:Purchase#step:1"}]
    assert not rows["flow:Purchase#step:1"]["transitions"]
    assert rows["gap:flow:Purchase:trigger:2"]["fields"]["subject_id"] == "flow:Purchase"
    assert rows["flow:Purchase"]["fields"]["attributes"]["entries"] == flow["entries"]


def test_a_stessa_informazione_arrow_is_an_edge_and_never_a_step():
    same = {"from": "Billing", "to": "Orders", "data": "copy", "kind": "stessa informazione", "cite": "app.py:6",
            "has": "c"}
    flow = {**SYSTEM["flows"][0], "arrows": [*SYSTEM["flows"][0]["arrows"][:2], same, SYSTEM["flows"][0]["arrows"][2]]}
    rows = project_files.rows_of({"repo": "r", "commit": "c"}, {**SYSTEM, "flows": [flow]}, GRAPH, COMMANDS,
                                 frozenset({"web"}))
    steps = sorted((row for row in rows if row["kind"] == "step"), key=lambda s: s["fields"]["display_order"])
    assert [step["fields"]["label"] for step in steps] == ["order", "bill", "card"]
    assert [len(step["transitions"]) for step in steps] == [1, 1, 0]
    assert any(row["kind"] == "edge" and row["fields"]["kind"] == "stessa informazione" for row in rows)


def test_flow_steps_match_view_edges_when_system_nodes_realize_modules_or_externals(tmp_path):
    """Task 6: system-map nodes with file members lift to their visible group so app_view.flow() matches the view edge."""
    from daodan.core import app_view

    rows = project_files.rows_of({"repo": "r", "commit": "c"}, SYSTEM, GRAPH, COMMANDS, frozenset({"web"}))
    path = tmp_path / "flow_match.daodan"
    project_file.create(path, name="Shop", author="reference", rows=project_rows.assign(rows, {}),
                        source={"repository_uri": "r", "git_commit": "c" * 40},
                        analysis={"daodan_version": "reference", "config": {}})
    with closing(project_file.open_project(path)) as db:
        env = project_rows.to_envelope(db)
    # Unseen host applications keep type external in the technical envelope.
    host = next(item for item in env["entities"] if item["ref"] == "node:Billing")
    host.update(species="applicazione", node_type="applicazione")
    view = app_view.view(env)
    view_edge_ids = {e["id"] for e in view["edges"]}
    fl = app_view.flow(env, "flow:Purchase")
    # Step 3 is Orders -> Stripe (app.py:5); Orders lifts to its visible group and matches an actual edge in view.
    orders_to_stripe = next(s for s in fl["steps"] if s["relation"]["source"] == "node:Orders" and s["relation"]["target"] == "external:stripe")
    assert orders_to_stripe["edge"] is not None
    assert orders_to_stripe["edge"] in view_edge_ids
    assert "edge_reason" not in orders_to_stripe
    # Step 2 is Billing (external unseen, visible in view) -> Orders (lifted); also matches a view edge!
    billing_step = next(s for s in fl["steps"] if s["relation"]["source"] == "node:Billing")
    assert billing_step["edge"] is not None and billing_step["edge"] in view_edge_ids
    # An `attore` node (outside the code view) accurately reports `estremo fuori dalla vista`.
    sys_actor = {
        **SYSTEM,
        "nodes": [*SYSTEM["nodes"], {"name": "Customer", "type": "attore", "position": "external", "what": "w", "proof": PROOF}],
        "flows": [{
            **SYSTEM["flows"][0],
            "nodes": ["Customer", *SYSTEM["flows"][0]["nodes"]],
            "arrows": [{"from": "Customer", "to": "Orders", "data": "click", "kind": "attiva", "cite": "app.py:1", "has": "x"},
                       *SYSTEM["flows"][0]["arrows"]],
        }],
    }
    rows_a = project_files.rows_of({"repo": "r", "commit": "c"}, sys_actor, GRAPH, COMMANDS, frozenset({"web"}))
    path_a = tmp_path / "flow_actor.daodan"
    project_file.create(path_a, name="Shop", author="reference", rows=project_rows.assign(rows_a, {}),
                        source={"repository_uri": "r", "git_commit": "c" * 40},
                        analysis={"daodan_version": "reference", "config": {}})
    with closing(project_file.open_project(path_a)) as db:
        fl_a = app_view.flow(project_rows.to_envelope(db), "flow:Purchase")
    actor_step = next(s for s in fl_a["steps"] if s["relation"]["source"] == "node:Customer")
    assert actor_step["edge"] is None and actor_step["edge_reason"] == "estremo fuori dalla vista"


def test_lift_system_nodes_parent_uses_deterministic_majority_vote():
    """Critical #1: parent node lifting aggregates all children synchronously so majority wins regardless of order."""
    from daodan.core import app_view

    entities = [
        {"ref": "module:modA", "name": "modA", "species": "modulo", "location": "internal"},
        {"ref": "module:modB", "name": "modB", "species": "modulo", "location": "internal"},
        {"ref": "file:a/one.py", "name": "one.py", "path": "a/one.py", "species": "file", "location": "internal"},
        {"ref": "file:b/one.py", "name": "one.py", "path": "b/one.py", "species": "file", "location": "internal"},
        {"ref": "file:b/two.py", "name": "two.py", "path": "b/two.py", "species": "file", "location": "internal"},
        {"ref": "node:Root", "name": "Root", "species": "altro", "location": "internal"},
        {"ref": "node:ChildA", "name": "ChildA", "species": "funzionalità", "location": "internal"},
        {"ref": "node:ChildB1", "name": "ChildB1", "species": "funzionalità", "location": "internal"},
        {"ref": "node:ChildB2", "name": "ChildB2", "species": "funzionalità", "location": "internal"},
    ]
    memberships = [
        {"member": "file:a/one.py", "group": "module:modA", "view": "logical"},
        {"member": "file:b/one.py", "group": "module:modB", "view": "logical"},
        {"member": "file:b/two.py", "group": "module:modB", "view": "logical"},
        {"member": "file:a/one.py", "group": "node:ChildA", "view": "logical"},
        {"member": "file:b/one.py", "group": "node:ChildB1", "view": "logical"},
        {"member": "file:b/two.py", "group": "node:ChildB2", "view": "logical"},
        {"member": "node:ChildA", "group": "node:Root", "view": "logical"},
        {"member": "node:ChildB1", "group": "node:Root", "view": "logical"},
        {"member": "node:ChildB2", "group": "node:Root", "view": "logical"},
    ]
    env = {"schema": "daodan/visual@1", "meta": {}, "entities": entities, "relations": [], "memberships": memberships,
           "gaps": [], "flows": [], "technologies": []}
    by_ref = {e["ref"]: e for e in entities}
    visible_nodes = {"module:modA": {}, "module:modB": {}}
    owner = {
        "module:modA": "module:modA", "module:modB": "module:modB",
        "file:a/one.py": "module:modA", "file:b/one.py": "module:modB", "file:b/two.py": "module:modB",
    }
    app_view._lift_system_nodes(env, by_ref, visible_nodes, owner)
    assert owner["node:ChildA"] == "module:modA"
    assert owner["node:ChildB1"] == "module:modB"
    assert owner["node:ChildB2"] == "module:modB"
    assert owner["node:Root"] == "module:modB"  # 2 votes for modB beat 1 vote for modA regardless of iteration order


def test_externals_never_attach_to_internal_system_node_and_accept_canonical_unit_key():
    """Important #2, #3, #4: externals skip internal system nodes, accept unambiguous unit_key in used_by, and reject self-loops."""
    import pytest
    import real_references

    sys_same_name = {
        "case": "c", "commit": "1" * 40, "made": "2026-12-08",
        "areas": [], "packages": [], "gaps": [],
        "nodes": [
            {"name": "Demo", "type": "altro", "what": "Root.", "members": ["."], "proof": [{"at": "ui/build.sbt:1", "has": "x"}]},
            {"name": "Redis", "type": "database", "inside": "Demo", "what": "Internal cache wrapper.",
             "members": ["ui/app.ts"], "proof": [{"at": "ui/app.ts:1", "has": "x"}]},
        ],
        "flows": [],
    }
    graph = {
        "schema": real_references.GRAPH_SCHEMA, "case": "c",
        "modules": [
            {"name": "ui", "root": "ui", "tool": "sbt", "manifest": "ui/build.sbt",
             "category": "module", "kind": "library", "surfaces": [], "runnable": False,
             "description": "Scala UI wrapper.", "languages": ["scala"], "technologies": []},
            {"name": "bootzooka-ui", "root": "ui", "tool": "yarn", "manifest": "ui/package.json",
             "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True,
             "description": "Web UI.", "languages": ["typescript"], "technologies": []},
        ],
        "module_edges": [],
        "externals": [
            {"registry": "redis", "name": "Redis", "type": "database", "declared_in": ["ui/app.ts:1"], "used_by": ["ui"]},
        ],
        "entry_points": {}, "routes": [],
        "external_calls": [{"caller": "ui/app.ts:1", "to": "Redis", "what": "cache"}],
        "stores": {}, "config": [], "gaps": [],
    }
    files = frozenset({"ui/build.sbt", "ui/package.json", "ui/app.ts"})
    rows = project_files.rows_of({"repo": "r", "commit": "1" * 40}, sys_same_name, graph, {}, frozenset({"ui"}),
                                 files=files, strict=True)
    by_key = {r["key"]: r for r in rows}
    # Important #2: external created as external:redis, NOT wired onto internal node:Redis
    assert "external:redis" in by_key
    uses_edges = [r for r in rows if r["kind"] == "edge" and r["fields"]["kind"] == "uses"]
    assert any(e["fields"]["source_id"] == "module:ui" and e["fields"]["target_id"] == "external:redis" for e in uses_edges)
    call_edges = [r for r in rows if r["kind"] == "edge" and r["fields"]["kind"] == "calls"]
    assert any(e["fields"]["target_id"] == "external:redis" for e in call_edges)

    # Important #4: module_edges self-loop must fail in strict mode
    graph_loop = {**graph, "module_edges": [{"from": "ui", "to": "ui", "kind": "dependency"}]}
    with pytest.raises(ValueError, match="self-loop"):
        project_files.rows_of({"repo": "r", "commit": "1" * 40}, sys_same_name, graph_loop, {}, frozenset({"ui"}),
                              files=files, strict=True)

    # Minor #4: strict=True without `files=` must reject bare module typos in externals.used_by while allowing Dockerfile
    graph_typo = {
        **graph,
        "externals": [
            {"registry": "redis", "name": "Redis", "type": "database", "declared_in": ["ui/app.ts:1"], "used_by": ["nonexistentmod"]},
        ],
    }
    with pytest.raises(ValueError, match="unresolved reference 'nonexistentmod'"):
        project_files.rows_of({"repo": "r", "commit": "1" * 40}, sys_same_name, graph_typo, {}, frozenset({"ui"}), strict=True)

    graph_docker = {
        **graph,
        "externals": [
            {"registry": "redis", "name": "Redis", "type": "database", "declared_in": ["ui/app.ts:1"], "used_by": ["Dockerfile"]},
        ],
    }
    rows_docker = project_files.rows_of({"repo": "r", "commit": "1" * 40}, sys_same_name, graph_docker, {}, frozenset({"ui"}), strict=True)
    assert any(r["key"] == "file:Dockerfile" for r in rows_docker)


def test_project_files_write_runs_no_git_fsmonitor_or_hook_on_host(tmp_path, monkeypatch):
    import json
    import os
    import subprocess
    import pytest

    if os.name == "nt":
        pytest.skip("POSIX shell trap")
    marks = tmp_path / "marks"
    marks.mkdir()
    checkout = tmp_path / "repo"
    checkout.mkdir()
    (checkout / "app.py").write_text("x = 1\n", encoding="utf-8")
    trap_mon = checkout / "fsmonitor.sh"
    trap_mon.write_text(f"#!/bin/sh\ntouch '{marks}/fsmonitor'\n", encoding="utf-8")
    trap_mon.chmod(0o755)
    hooks_dir = checkout / "hooks"
    hooks_dir.mkdir()
    trap_hook = hooks_dir / "post-index-change"
    trap_hook.write_text(f"#!/bin/sh\ntouch '{marks}/hook'\n", encoding="utf-8")
    trap_hook.chmod(0o755)
    extra = checkout / "extra.gitconfig"
    extra.write_text(f"[core]\n\tfsmonitor = {trap_mon}\n\thooksPath = {hooks_dir}\n", encoding="utf-8")
    git = ["git", "-C", str(checkout), "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
    subprocess.run(["git", "init", "-q", str(checkout)], check=True)
    subprocess.run([*git, "add", "app.py"], check=True)
    subprocess.run([*git, "commit", "-q", "-m", "init"], check=True)
    commit = subprocess.run([*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
    subprocess.run([*git, "config", "include.path", str(extra)], check=True)
    fixtures = tmp_path / "fixtures"
    case_dir = fixtures / "demo"
    case_dir.mkdir(parents=True)
    (case_dir / "source.json").write_text(json.dumps({"repo": "https://example.invalid/demo", "commit": commit}), encoding="utf-8")
    (case_dir / "system.json").write_text(json.dumps({"nodes": [{"name": "Demo", "type": "altro", "what": "w", "members": ["."]}], "flows": [], "gaps": []}), encoding="utf-8")
    (case_dir / "graph.json").write_text(json.dumps({"modules": [{"name": "demo", "root": ".", "manifest": "app.py", "languages": ["python"], "technologies": []}], "module_edges": [], "externals": [], "routes": [], "external_calls": [], "stores": {}, "gaps": []}), encoding="utf-8")
    (case_dir / "commands.json").write_text(json.dumps({"commands": [], "gaps": []}), encoding="utf-8")
    monkeypatch.setattr(project_files.real_references, "FIXTURES", fixtures)
    out = project_files.write("demo", checkout, path=tmp_path / "demo.daodan")
    assert out.is_file()
    assert list(marks.iterdir()) == []


def test_a_file_of_an_earlier_schema_is_written_again_from_the_files_its_own_nodes_name(tmp_path, monkeypatch):
    import json
    import sqlite3
    import pytest

    fixtures = tmp_path / "fixtures"
    case_dir = fixtures / "demo"
    case_dir.mkdir(parents=True)
    (case_dir / "source.json").write_text(json.dumps({"repo": "https://example.invalid/demo", "commit": "a" * 40}), encoding="utf-8")
    (case_dir / "system.json").write_text(json.dumps({"nodes": [{"name": "Demo", "type": "altro", "what": "w", "members": ["."]}], "flows": [], "gaps": []}), encoding="utf-8")
    (case_dir / "graph.json").write_text(json.dumps({"modules": [{"name": "demo", "root": ".", "manifest": "src/app.py", "languages": ["python"], "technologies": []}], "module_edges": [], "externals": [], "routes": [], "external_calls": [], "stores": {}, "gaps": []}), encoding="utf-8")
    (case_dir / "commands.json").write_text(json.dumps({"commands": [], "gaps": []}), encoding="utf-8")
    monkeypatch.setattr(project_files.real_references, "FIXTURES", fixtures)
    first = project_files.write_from_tree("demo", ["src/app.py", "README.md"], "2026-12-01T10:00:00+01:00")
    with closing(project_file.open_project(first)) as db:
        before = {row["id"]: project_file._content(row) for row in project_file.state(db).values()}
    files, folders, when = project_files.existing_tree(first)
    assert "src/app.py" in files and "src" in folders and when == "2026-12-01T09:00:00Z"
    with closing(sqlite3.connect(first)) as raw:  # another schema: Daodan refuses the file, SQLite still reads it
        raw.execute("CREATE TABLE earlier (x INTEGER) STRICT")
        raw.commit()
    with pytest.raises(project_file.ProjectError, match="schema"):
        project_file.open_project(first).close()
    assert project_files.main(["--from-existing", "demo"]) == 0
    with closing(project_file.open_project(first)) as db:  # the same objects, with the same ids and content
        assert {row["id"]: project_file._content(row) for row in project_file.state(db).values()} == before


def test_app_view_top_keeps_files_on_code_modules_and_does_not_keyerror_on_ui_app(tmp_path):
    """UI `applicazione` nodes in `outside` must never steal files from code modules or raise KeyError on open."""
    import pytest
    from daodan.core import app_view

    sys_map = {
        "nodes": [
            {"name": "Demo", "type": "altro", "what": "root", "members": ["."]},
            {"name": "Proxy shell", "type": "applicazione", "inside": "Demo", "what": "shell",
             "members": ["proxy/main.rs"]},
            {"name": "Desktop UI", "type": "applicazione", "inside": "Demo", "what": "ui",
             "members": ["web/"]},
            {"name": "Home", "type": "schermata", "inside": "Desktop UI", "what": "home",
             "members": ["web/index.tsx"]},
        ],
        "flows": [], "gaps": [],
    }
    graph = {
        "modules": [
            {"name": "proxy", "root": "proxy", "manifest": "proxy/Cargo.toml", "tool": "cargo",
             "category": "module", "kind": "service", "surfaces": [], "runnable": True,
             "languages": ["rust"], "technologies": ["axum"]},
            {"name": "web", "root": "web", "manifest": "web/package.json", "tool": "npm",
             "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True,
             "languages": ["typescript"], "technologies": ["react"]},
        ],
        "module_edges": [], "externals": [], "routes": [], "external_calls": [],
        "stores": {"cfg": {"node_type": "entità", "writes": ["proxy/main.rs"], "reads": ["proxy/Cargo.toml"]}},
        "gaps": [],
    }
    files = frozenset({"proxy/Cargo.toml", "proxy/main.rs", "web/package.json", "web/index.tsx"})
    rows = project_files.rows_of({"repo": "r", "commit": "1" * 40}, sys_map, graph, {},
                                 frozenset({"proxy", "web"}), files=files, strict=True)
    db_path = tmp_path / "demo.daodan"
    project_file.create(db_path, name="Demo", author="reference", rows=project_rows.assign(rows, {}),
                        source={"repository_uri": "r", "git_commit": "1" * 40},
                        analysis={"daodan_version": "reference", "config": {}})
    with closing(project_file.open_project(db_path)) as db:
        env = project_rows.to_envelope(db)
    viewed = app_view.view(env)
    by_id = {n["id"]: n for n in viewed["nodes"]}
    assert sorted(by_id["module:proxy"]["files"]) == ["proxy/Cargo.toml", "proxy/main.rs"]
    assert by_id["node:Proxy shell"]["files"] == []
    assert by_id["node:Desktop UI"]["files"] == []
    with pytest.raises(ValueError, match="shows no group to open"):
        app_view.view(env, groups=("node:Proxy shell",))
    opened_ui = app_view.view(env, groups=("node:Desktop UI",))
    assert any(n["id"] == "node:Home" for n in opened_ui["nodes"])


def test_shared_registry_externals_unknown_calls_cross_alias_collisions_and_multi_evidence():
    """Covers #15 (shared registry externals), #16 (unknown external_calls in strict), #17 (cross name/root alias
    collisions and used_by='.' / 'ui/'), and #18 (Rows.add merging multiple evidence items on one edge)."""
    import pytest

    base_sys = {
        "nodes": [
            {"name": "Demo", "type": "altro", "what": "root", "members": ["."]},
            {"name": "Bluesky PDS", "type": "servizio o API", "position": "external", "registry": "bluesky", "what": "pds"},
            {"name": "Bluesky Update", "type": "servizio o API", "position": "external", "registry": "bluesky", "what": "upd"},
        ],
        "flows": [], "gaps": [],
    }
    graph = {
        "modules": [
            {"name": "web", "root": "apps/web", "tool": "npm", "manifest": "apps/web/package.json",
             "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True, "languages": ["ts"], "technologies": []},
        ],
        "module_edges": [],
        "externals": [
            {"registry": "bluesky", "name": "Bluesky PDS", "type": "servizio o API", "declared_in": ["apps/web/pds.ts:1"], "used_by": ["web"]},
            {"registry": "bluesky", "name": "Bluesky Update", "type": "servizio o API", "declared_in": ["apps/web/upd.ts:1"], "used_by": ["web"]},
            {"registry": "bluesky", "name": "Bluesky Relay", "type": "servizio o API", "declared_in": ["apps/web/rel.ts:1"], "used_by": ["web"]},
        ],
        "routes": [],
        "external_calls": [
            {"caller": "apps/web/pds.ts:2", "to": "Bluesky PDS", "what": "sync"},
            {"caller": "apps/web/upd.ts:2", "to": "Bluesky Update", "what": "check"},
            {"caller": "apps/web/rel.ts:2", "to": "Bluesky Relay", "what": "stream"},
        ],
        "stores": {
            "db/auth": {"node_type": "entità", "writes": ["apps/web/auth.ts::setHash", "apps/web/auth.ts::changeHash"],
                        "reads": ["apps/web/auth.ts::listMethods", "apps/web/auth.ts::getMethod"]},
        },
        "gaps": [],
    }
    rows = project_files.rows_of({"repo": "r", "commit": "1" * 40}, base_sys, graph, {},
                                 frozenset({"apps", "apps/web"}), strict=True)
    by_key = {r["key"]: r for r in rows}
    # #15: each shared-registry external routes to its own node without collapsing onto the last system node.
    calls = {(r["fields"]["source_id"], r["fields"]["target_id"]) for r in rows
             if r["kind"] == "edge" and r["fields"]["kind"] == "calls"}
    assert ("file:apps/web/pds.ts", "node:Bluesky PDS") in calls
    assert ("file:apps/web/upd.ts", "node:Bluesky Update") in calls
    assert ("file:apps/web/rel.ts", "external:Bluesky Relay") in calls
    assert "external:bluesky" not in by_key
    # #18: Rows.add preserves ALL symbols written/read by the same file on the same edge.
    writes_edge = by_key["edge:writes:file:apps/web/auth.ts->store:db/auth:"]
    reads_edge = by_key["edge:reads:store:db/auth->file:apps/web/auth.ts:"]
    assert {e.get("symbol") for e in writes_edge["evidence"]} == {"setHash", "changeHash"}
    assert {e.get("symbol") for e in reads_edge["evidence"]} == {"listMethods", "getMethod"}

    # #16: unknown external_calls target raises ValueError in strict=True (never fabricates external:<target>).
    bad_call = {**graph, "external_calls": [{"caller": "apps/web/pds.ts:2", "to": "web", "what": "internal"}]}
    with pytest.raises(ValueError, match="unknown external target"):
        project_files.rows_of({"repo": "r", "commit": "1" * 40}, base_sys, bad_call, {},
                              frozenset({"apps", "apps/web"}), strict=True)
    non_strict_rows = project_files.rows_of({"repo": "r", "commit": "1" * 40}, base_sys, bad_call, {},
                                            frozenset({"apps", "apps/web"}), strict=False)
    assert "external:web" not in {r["key"] for r in non_strict_rows}

    # #17a: cross name-vs-root collision (`name=None, root='api'` vs `name='api', root='services/api'`) is ambiguous.
    cross_graph = {
        **graph,
        "modules": [
            {"name": None, "root": "api", "tool": "npm", "manifest": "api/package.json",
             "category": "module", "kind": "service", "surfaces": [], "runnable": True},
            {"name": "api", "root": "services/api", "tool": "go", "manifest": "services/api/go.mod",
             "category": "module", "kind": "service", "surfaces": [], "runnable": True},
        ],
        "module_edges": [{"from": "api", "to": "api@services/api", "kind": "http"}],
        "externals": [], "external_calls": [], "stores": {},
    }
    with pytest.raises(ValueError, match="ambiguous"):
        project_files.rows_of({"repo": "r", "commit": "1" * 40}, base_sys, cross_graph, {}, strict=True)

    # #17b: used_by=['.'] and ['./'] with no root '.' module must fail in strict=True even with empty files=.
    for bad_dot in (".", "./"):
        dot_graph = {**graph, "externals": [{"registry": "bluesky", "name": "Bluesky PDS",
                                             "type": "servizio o API", "used_by": [bad_dot]}],
                     "external_calls": [], "stores": {}}
        with pytest.raises(ValueError, match="unresolved reference"):
            project_files.rows_of({"repo": "r", "commit": "1" * 40}, base_sys, dot_graph, {}, strict=True)

    # #17c: used_by=['ui/'] on ambiguous root 'ui' must raise ambiguous in strict=True.
    amb_root_graph = {
        **graph,
        "modules": [
            {"name": "a", "root": "ui", "tool": "npm", "manifest": "ui/package.json",
             "category": "module", "kind": "app", "surfaces": ["web"], "runnable": True},
            {"name": "b", "root": "ui", "tool": "cargo", "manifest": "ui/Cargo.toml",
             "category": "module", "kind": "library", "surfaces": [], "runnable": False},
        ],
        "externals": [{"registry": "bluesky", "name": "Bluesky PDS", "type": "servizio o API", "used_by": ["ui/"]}],
        "external_calls": [], "stores": {},
    }
    with pytest.raises(ValueError, match="ambiguous"):
        project_files.rows_of({"repo": "r", "commit": "1" * 40}, base_sys, amb_root_graph, {}, frozenset({"ui"}), strict=True)


def _declared() -> dict:
    """Orders asks Stripe, which decides: paid goes on to Billing, refused ends. The arrows are listed out of order."""
    at = {"cite": "app.py:7", "has": "if"}
    return {**SYSTEM["flows"][0], "arrows": [
        {"id": "refused", "from": "Stripe", "to": "Orders", "data": "refusal", "kind": "chiama", "cite": "app.py:8", "has": "no", "next": []},
        {"id": "buy", "from": "Shop", "to": "Orders", "data": "order", "kind": "chiama", "cite": "app.py:3", "has": "buy",
         "when": "SHOP_OPEN", "next": [{"to": "ask", "cite": "app.py:5", "has": "pay"}]},
        {"id": "paid", "from": "Stripe", "to": "Billing", "data": "bill", "kind": "chiama", "cite": "app.py:9", "has": "yes"},
        {"id": "ask", "from": "Orders", "to": "Stripe", "data": "card", "kind": "chiama", "cite": "app.py:5", "has": "pay",
         "next": [{"to": "paid", "when": "the card is accepted", **at}, {"to": "refused", "else": True, **at}]},
    ]}


def _envelope_of(tmp_path, flow: dict, name="x") -> dict:
    rows = project_files.rows_of({"repo": "r", "commit": "c"}, {**SYSTEM, "flows": [flow]}, GRAPH, COMMANDS, frozenset({"web"}))
    path = tmp_path / f"{name}.daodan"
    project_file.create(path, name="Shop", author="reference", rows=project_rows.assign(rows, {}),
                        source={"repository_uri": "r", "git_commit": "c" * 40}, analysis={"daodan_version": "reference", "config": {}})
    with closing(project_file.open_project(path)) as db:
        return project_rows.to_envelope(db)


def test_a_declared_succession_is_written_as_the_transitions_and_nothing_else():
    rows = {r["key"]: r for r in project_files.rows_of({}, {**SYSTEM, "flows": [_declared()]}, GRAPH, COMMANDS)}
    step = lambda order: rows[f"flow:Purchase#step:{order}"]["transitions"]
    to = lambda order, condition=None: {"to_step_id": f"flow:Purchase#step:{order}", "condition": condition}
    assert [step(order) for order in range(4)] == [
        [], [to(3)], [], [to(2, "the card is accepted"), to(0, "else")]]
    assert not [key for key in rows if ":trigger:" in key]  # the one start is the declared entry


def test_a_declared_start_that_is_no_entry_is_a_gap():
    flow = _declared()
    flow["arrows"].append({"id": "nightly", "from": "Billing", "to": "Stripe", "data": "nightly", "kind": "chiama",
                           "cite": "app.py:9", "has": "yes", "next": []})
    rows = {r["key"]: r for r in project_files.rows_of({}, {**SYSTEM, "flows": [flow]}, GRAPH, COMMANDS)}
    assert "gap:flow:Purchase:trigger:4" in rows


def test_the_app_answers_the_declared_branches_with_their_conditions(tmp_path):
    from daodan.core import app_view

    steps = {s["relation"]["label"]: s for s in app_view.flow(_envelope_of(tmp_path, _declared()), "flow:Purchase")["steps"]}
    n = {label: step["n"] for label, step in steps.items()}
    assert steps["order"]["next"] == [{"to": n["card"], "site": "app.py:5"}]
    assert steps["card"]["next"] == [{"to": n["bill"], "when": "the card is accepted", "site": "app.py:7"},
                                     {"to": n["refusal"], "else": True, "site": "app.py:7"}]
    assert steps["refusal"]["next"] == []  # read in the source: it ends here
    assert "next" not in steps["bill"]  # not verified yet
    assert {label: step["parent"] for label, step in steps.items()} == {
        "order": None, "card": n["order"], "bill": n["card"], "refusal": n["card"]}
    assert steps["order"]["condition"] == "SHOP_OPEN" and "condition" not in steps["card"]


def test_one_arrow_in_two_flows_keeps_the_condition_of_each():
    flow = lambda name, **extra: {**SYSTEM["flows"][0], "name": name, "arrows": [
        {"from": "Shop", "to": "Orders", "data": "order", "kind": "chiama", "cite": "app.py:3", "has": "buy", **extra}]}
    rows = {r["key"]: r for r in project_files.rows_of(
        {}, {**SYSTEM, "flows": [flow("Always"), flow("Open", when="SHOP_OPEN")]}, GRAPH, COMMANDS)}
    condition = lambda name: rows[rows[f"flow:{name}#step:0"]["edges"][0]]["fields"]["attributes"].get("condition")
    assert (condition("Always"), condition("Open")) == (None, "SHOP_OPEN")


def test_a_condition_nobody_could_read_reaches_the_app_with_its_gap(tmp_path):
    from daodan.core import app_view

    flow = _declared()
    flow["arrows"][3]["next"] = [{"to": "paid", "when": None, "gap": "g", "cite": "app.py:7", "has": "if"}]
    steps = app_view.flow(_envelope_of(tmp_path, flow), "flow:Purchase")["steps"]
    assert steps[3]["next"] == [{"to": 3, "when": None, "gap": "g", "site": "app.py:7"}]


def test_a_flow_with_no_declared_succession_answers_as_before(tmp_path):
    from daodan.core import app_view

    env = _envelope_of(tmp_path, SYSTEM["flows"][0])
    assert "succession" not in env["flows"][0]
    assert all("next" not in step for step in app_view.flow(env, "flow:Purchase")["steps"])
