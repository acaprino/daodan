"""Cross-stage regressions. Use the recorded parsers or in-memory SCIP data, with no tool execution."""
from contextlib import nullcontext
import json
import sqlite3
import subprocess
from pathlib import Path
from unittest.mock import Mock, call, patch

import pytest

from daodan.core import code_graph, container, dynamic, edge_view, engine_pass, flows, modules, pipeline
from daodan.core import node_preparation, premap, protocol_stores, resolve_edges, scip_pb2, snapshot, system_map
from daodan.core.dynamic import python as observer
from daodan.core.indexers import components, css, python, python_prep, python_unbound, typescript
from test_codebase_map_code_graph import Snapshot, document, occurrence
from test_codebase_map_container_runner import manifest_of
from test_codebase_map_css_stage import replayer, stage, stage_project
from test_codebase_map_indexers_python_runs import APP, ends, run


def test_stylesheet_warm_index_is_invalidated_by_a_tsx_edit(tmp_path):
    root, recording = stage_project(tmp_path)
    manifest = tmp_path / "manifest.sqlite"
    rel = "src/App.tsx"
    snapshot.read_project(root, manifest)
    premap.write(manifest)
    replay = Mock(spec_set=[], wraps=replayer(recording))
    assert stage(root, manifest, replay)["available"]
    with snapshot.open_snapshot(manifest) as store:
        first, _, _ = resolve_edges.read_edge_store(resolve_edges.default_edge_store(manifest), store)
    assert any(edge["file"] == rel for edge in first)
    replay.reset_mock()
    assert stage(root, manifest, replay)["available"]
    replay.assert_not_called()
    (root / rel).write_text("export const App = () => null;\n", encoding="utf-8")
    snapshot.read_project(root, manifest)
    premap.write(manifest)
    # The recording predates the edit. Stop at the first new parser request.
    with pytest.raises(RuntimeError, match="new parser request"):
        stage(root, manifest, Mock(spec_set=[], side_effect=RuntimeError("new parser request")))


def test_python_cache_restores_the_classifier_and_source_roots(tmp_path):
    src = tmp_path / "src"
    defined, imported = APP + "`src.semver`/__init__:", APP + "semver/__init__:"
    uuid = APP + "`sqlalchemy.sql.sqltypes`/UUID#"
    config = {"executionEnvironments": [{"root": "src"}, {"root": ".", "extraPaths": ["src"]}]}
    original = run(src, {"src/semver/__init__.py": "", "tests/use.py": "import semver\nsa.UUID\n"}, [
        document("src/semver/__init__.py", [occurrence(1, 0, 0, defined, True)]),
        document("tests/use.py", [occurrence(1, 7, 13, imported), occurrence(2, 3, 7, uuid)])],
        packages=[{"name": "SQLAlchemy", "version": "2.0.51", "files": ["sqlalchemy/sql/sqltypes.py"]}], config=config)
    result = python._outcome([{"prefix": "", "index": str(src / "scip-python-0.scip"), "gaps": [],
                               "pyrightconfig": config, "seconds": 0, "peak_mb": None}], [{"root": ""}])
    cache = tmp_path / "cache"
    engine_pass._keep(cache, {}, result, src)
    path, _ = engine_pass._cached(cache, engine_pass._key({}))["indexes"][0]
    restored = code_graph.Index(src)
    restored.load(Path(path))
    for symbol in (imported, uuid):
        assert ends(restored, symbol, python.hops(restored)) == ends(original, symbol, python.hops(original))
    Path(path).with_name("pyrightconfig-0.json").write_text("{}", encoding="utf-8")
    assert engine_pass._cached(cache, engine_pass._key({})) is None


def test_pyright_config_invalidates_the_index(tmp_path):
    spec = next(e for e in engine_pass.ENGINES if e.name == python.NAME)

    def key(folder):
        _, manifest = manifest_of(tmp_path, {"src/main.py": "import helpers\nhelpers.run()\n",
            "pkg1/helpers.py": "def run():pass\n", "pkg2/helpers.py": "def run(): pass\n",
            "pyrightconfig.json": json.dumps({"extraPaths": [folder]})})
        with code_graph.Snapshot(manifest) as snap:
            return engine_pass._key(engine_pass._inputs(spec, {}, snap, {}))

    assert key("pkg1") != key("pkg2")


@pytest.mark.parametrize("exit_code,corrupt,vue", [(1, False, False), (1, True, False), (0, True, False), (0, True, True)])
def test_bad_scip_is_never_reused(tmp_path, exit_code, corrupt, vue):
    spec = next(e for e in engine_pass.ENGINES if e.name == typescript.NAME)
    files = {"index.ts": "export const f = 1;\n", "tsconfig.base.json": "{}"}
    if vue:
        files["app.vue"] = '<script lang="ts">export const f = 1;</script>\n'
    root, manifest = manifest_of(tmp_path, files)
    premap.write(manifest)

    def fake(*args, out_dir, **kwargs):
        (out_dir / "out").mkdir(parents=True)
        data = b"\x12\x7f" if corrupt else document("index.ts", [occurrence(1, 13, 14, "local 1", True)])
        (out_dir / "out/index.scip").write_bytes(data)
        if vue:
            report = {"components": {"app.vue": {"generated": "app.vue.ts", "map": {}}}}
            (out_dir / "out/components.json").write_text(json.dumps(report), encoding="utf-8")
        row = {"phase": "execute", "exit_code": exit_code, "duration_seconds": 1, "outcome": "exited"}
        (out_dir / container.RECORD_NAME).write_text(json.dumps(row) + "\n", encoding="utf-8")
        return {"state": "done", "exit_code": exit_code, "outputs": ["out/index.scip"]}

    with (patch.object(container, "lease", return_value=nullcontext(None)),
          patch.object(typescript, "_project_files", side_effect=AssertionError("rescanned the checkout")),
          patch.object(typescript, "_extending", wraps=typescript._extending) as extending,
          patch.object(container, "run_in_container", side_effect=fake) as runner):
        for i in [1, 2]:
            result = engine_pass._index_stage(spec, manifest, root, None)
            assert not result["available"] and result["reason"]
            if not exit_code:
                assert "cannot read SCIP index" in result["reason"]
            assert runner.call_count == extending.call_count == i
            assert extending.call_args.args[1] == ["tsconfig.base.json"]


def _stage_of_two(tmp_path, monkeypatch, changed=lambda result: None):
    """The pass's Python stage over two projects, each with its index, once `changed` had the indexer's contract: a
    call is one run of the stage. (That call, the snapshot, the stage's index cache.)"""
    root, manifest = manifest_of(tmp_path, {"lib/a.py": "A = 1\n", "svc/b.py": "B = 1\n"})
    premap.write(manifest)
    spec = next(e for e in engine_pass.ENGINES if e.name == python.NAME)

    def index(_project, work, **_options):
        indexes = []
        for number, (folder, name) in enumerate((("lib", "a.py"), ("svc", "b.py"))):
            path = Path(work) / f"scip-python-{number}.scip"
            path.write_bytes(document(name, [occurrence(1, 0, 1, "local 1", True)]))
            indexes.append([str(path), folder])
        result = {"indexes": indexes, "runs": [], "configs": ["lib", "svc"],
                  "indexer": {"name": "scip-python", "version": python.VERSION, "seconds": 1, "peak_mb": None}}
        changed(result)
        return result

    monkeypatch.setattr(container, "lease", lambda *_args: nullcontext(None))
    monkeypatch.setattr(python, "index", index)
    return (lambda: engine_pass.index_stage(spec, manifest, root)), manifest, manifest.parent / engine_pass.INDEX_CACHE


def _stored(manifest):
    with snapshot.open_snapshot(manifest) as store:
        _edges, binding, reason = resolve_edges.read_edge_store(resolve_edges.default_edge_store(manifest), store)
    return binding, reason


def test_an_index_that_cannot_be_read_costs_its_project_and_not_the_others(tmp_path, monkeypatch):
    """One of two indexes came back damaged: the graph is made from the other, and the language is partial, with the
    project and the cause. It is never kept for the next analysis. With both damaged there is no graph, and each is
    named."""
    def damaged(which):
        return lambda result: [Path(result["indexes"][number][0]).write_bytes(b"\x12\x7f") for number in which]
    run_stage, manifest, cache = _stage_of_two(tmp_path, monkeypatch, damaged([1]))
    stage = run_stage()
    assert stage["available"] and stage["languages"]["python"]["state"] == "partial"
    [gap] = stage["gaps"]
    assert (gap["kind"], gap["path"]) == ("build_not_indexed", "svc") and "cannot read SCIP index" in gap["detail"]
    assert not cache.exists()
    binding, reason = _stored(manifest)
    assert reason is None and binding["languages"]["python"]["coverage"]["files"]["indexed"] == 1
    monkeypatch.undo()
    run_stage, _manifest, _cache = _stage_of_two(tmp_path, monkeypatch, damaged([0, 1]))
    stage = run_stage()
    assert not stage["available"] and "lib: cannot read" in stage["reason"] and "svc: cannot read" in stage["reason"]


def test_a_store_that_cannot_be_written_keeps_the_index_for_the_next_analysis(tmp_path, monkeypatch, capsys):
    """The disk fills up while the graph is saved: the analyzer's hours are not spent again once there is room. The
    log names each part of the work as it starts: a pass that is ended meanwhile has said what it was at."""
    run_stage, manifest, cache = _stage_of_two(tmp_path, monkeypatch)
    with patch.object(code_graph, "write_store", side_effect=sqlite3.OperationalError("database or disk is full")):
        stage = run_stage()
    assert not stage["available"] and "database or disk is full" in stage["reason"]
    assert [(row["phase"], row["outcome"]) for row in stage["phases"]] == [("graph", "done"), ("store", "failed")]
    said = [line.split(" ")[2:4] for line in capsys.readouterr().err.splitlines() if line.startswith("engine stage: ")]
    assert said == [["graph", "started"], ["graph", "done"], ["store", "started"], ["store", "failed"]]
    monkeypatch.setattr(python, "index", Mock(side_effect=AssertionError("the index was kept")))
    stage = run_stage()
    assert stage["available"] and stage["languages"]["python"] == {"state": "fresh"} and cache.exists()
    assert _stored(manifest)[1] is None


def test_an_index_of_a_snapshot_that_was_replaced_meanwhile_gives_no_graph(tmp_path, monkeypatch):
    def replaced(_result):
        (tmp_path / "proj/lib/a.py").write_text("A = 2\n", encoding="utf-8")
        snapshot.read_project(tmp_path / "proj", tmp_path / "out/manifest.sqlite")
    run_stage, manifest, cache = _stage_of_two(tmp_path, monkeypatch, replaced)
    stage = run_stage()
    assert not stage["available"] and "a new snapshot replaced" in stage["reason"]
    assert not cache.exists() and not resolve_edges.default_edge_store(manifest).exists()


@pytest.mark.parametrize("error", [OSError("no such file"), RuntimeError("the daemon ended"),
                                   subprocess.TimeoutExpired(["kiri", "--secret"], 5)])
def test_an_engine_that_does_not_answer_is_the_stages_cause(tmp_path, monkeypatch, error):
    """Each was a stage that ended without a report, with nothing but its exit code for the person to read."""
    run_stage, _manifest, _cache = _stage_of_two(tmp_path, monkeypatch)
    monkeypatch.setattr(container, "lease", Mock(side_effect=error))
    stage = run_stage()
    assert stage == {"available": False, "engine": python.NAME,
                     "reason": f"the container engine did not answer: {type(error).__name__}"}


def test_a_host_nobody_decided_about_makes_the_language_partial_and_the_phases_say_their_time(tmp_path, monkeypatch):
    """scip-python ended well without the packages of a private host: the request reaches the person, the index is not
    told as complete, and the report says how long each phase took."""
    row = {"host": "packages.example", "port": 443, "tool": "uv", "declared_in": []}

    def waited(_result):
        container.BESIDE.get()[3].asked.append(row)
        container.STAGE_TIME.get().add("scip-python preparation", 12.34, "timeout")
    run_stage, _manifest, cache = _stage_of_two(tmp_path, monkeypatch, waited)
    stage = run_stage()
    assert stage["languages"]["python"]["state"] == "partial" and not cache.exists()
    assert [(gap["kind"], gap["hosts"]) for gap in stage["gaps"]] == [("approval_required", ["packages.example"])]
    assert stage["phases"][0] == {"phase": "scip-python preparation", "seconds": 12.3, "outcome": "timeout"}
    assert [item["phase"] for item in stage["phases"][1:]] == ["graph", "store"]
    assert engine_pass.compact_report(stage)["phases"] == stage["phases"]
    assert container.STAGE_TIME.get() is None and container.BESIDE.get() is None  # the stage's own, gone with it


@pytest.mark.parametrize("kind, partial", [
    ("time_limit_reached", True), ("output_withheld", True), ("proxy_connections_full", True),
    ("python_unavailable", True), ("local_dependency_refused", True), ("malicious_dependency_refused", True),
    ("execution_not_repeated", True),
    ("build_edited", False), ("component_import_unresolved", False)])
def test_a_gap_that_took_something_from_the_index_makes_it_partial(kind, partial):
    assert engine_pass._incomplete_reason({"gaps": [{"kind": kind, "detail": "why"}]}) == ("why" if partial else None)


def test_missing_index_is_a_cache_miss(tmp_path):
    folder, cache = tmp_path / "stage", tmp_path / "cache"
    folder.mkdir()
    path = folder / "a.scip"
    path.write_bytes(document("a.py", [occurrence(1, 0, 4, "local 1", True)]))
    engine_pass._keep(cache, {}, {"indexes": [[str(path), ""]]}, folder)
    cached = Path(engine_pass._cached(cache, engine_pass._key({}))["indexes"][0][0])
    assert cached.is_relative_to(cache)
    cached.unlink()
    assert engine_pass._cached(cache, engine_pass._key({})) is None


def test_partial_checker_result_is_retried(tmp_path):
    result = {"graph": {"language": "python"}, "gaps": [{"kind": "checker_not_run", "detail": "timeout"}]}
    assert engine_pass._incomplete_reason(result) == "timeout"
    cache = tmp_path / "cache"
    engine_pass._keep(cache, {}, result, tmp_path)
    assert not cache.exists()


def test_missing_local_plugin_is_a_hole(tmp_path):
    text = '@plugin "./missing.js";\n'
    (tmp_path / "app.css").write_text(text, encoding="utf-8")
    records = css._sheet("app.css", text, "css")
    assert css.graph(tmp_path, records, None, ["app.css"], [], {})["holes"]


def test_poetry_registry_constraints_and_local_sources(tmp_path):
    (tmp_path / "pyproject.toml").write_text("""
[project]
dependencies = ["internal"]
[tool.poetry.dependencies]
python = "^3.12"
requests = "2.29.0"
internal = {path="../local"}
private = {version="*", source="corp"}
[tool.poetry.group.dev.dependencies]
testing = "^2.1"
""", encoding="utf-8")
    files, gaps = python._unit_manifests(tmp_path, {"root": "", "manifests": ["pyproject.toml"]})
    selected = python_prep._declared_requirements(tmp_path, uv="uv", env={}, **files)
    from packaging.requirements import Requirement
    requirements = [Requirement(line) for line in selected]
    assert not gaps
    assert {r.name: str(r.specifier) for r in requirements} == {"requests": "==2.29.0", "testing": "<3.0,>=2.1"}


def test_poetry_lock_keeps_public_pins_and_skips_custom_sources(tmp_path):
    (tmp_path / "poetry.lock").write_text("""
[[package]]
name = "public"
version = "1.2.3"
[[package]]
name = "private"
version = "4.5.6"
[package.source]
type = "legacy"
url = "https://example.invalid/simple"
""", encoding="utf-8")
    files, gaps = python._unit_manifests(tmp_path, {"root": ""})
    assert not gaps
    assert python_prep._declared_requirements(tmp_path, uv="uv", env={}, **files) == ["public==1.2.3"]


def test_language_specific_imports(tmp_path):
    _, manifest = manifest_of(tmp_path, {
        "main.mts": "import { f } from './lib.mjs'; f();\n", "lib.mts": "export function f() {}\n",
        "main.cts": "import { f } from './util.cjs'; f();\n", "util.cts": "export function f() {}\n",
        "sample.py": "import pkg\npkg.f()\n", "pkg.py": "def f(): pass\n", "pkg/__init__.py": "def f(): pass\n",
        "cross.mts": "import { f } from './dep'; f();\n", "dep.py": "def f(): pass\n", "dep.ts": "export function f() {}\n"})
    with snapshot.open_snapshot(manifest) as store:
        imports = snapshot.resolved_imports(store)
    assert imports["cross.mts"]["./dep"] == ["dep.ts"]
    assert imports["main.mts"]["./lib.mjs"] == ["lib.mts"]
    assert imports["main.cts"]["./util.cjs"] == ["util.cts"]
    assert imports["sample.py"]["pkg"] == ["pkg/__init__.py"]


@pytest.mark.parametrize("newline", ["\r\n", "\n"])
def test_vue_maps_keep_the_original_utf16_offsets(tmp_path, newline):
    text = newline.join(["<script setup> // 🌳", "foo()", "</script>", ""])
    (tmp_path / "x.vue").write_bytes(text.encode())
    offset = len(text[:text.index("foo")].encode("utf-16-le")) // 2
    mapping = {"starts": [0], "spans": [[0, offset, 3]]}
    report = {"components": {"x.vue": {"generated": "x.vue.ts", "map": mapping}}}
    (tmp_path / "r.json").write_text(json.dumps(report), encoding="utf-8")
    path = tmp_path / "x.scip"
    path.write_bytes(document("x.vue.ts", [occurrence(1, 0, 3, "local 1")]))
    path.with_suffix(".unbound.jsonl").write_text('["x.vue.ts", 1, 0, "any", ""]\n' * 3, encoding="utf-8")
    with patch.object(components, "segments", wraps=components.segments) as build:
        components.rewrite(path, tmp_path / "r.json", tmp_path)
        assert build.call_count == 2  # once per document, once for all checker rows
    idx = code_graph.Index(tmp_path)
    idx.load(path)
    occ = idx.documents["x.vue"][0]
    assert (occ.line, occ.start, occ.end) == (2, 0, 3)


def test_dynamic_identity_is_independent_of_order(tmp_path):
    _, manifest = manifest_of(tmp_path, {"test.py": "a = lambda: 1\nb = lambda: 2\ndef apply(fn):\n    return fn()\n"})
    with code_graph.Snapshot(manifest) as snap:
        callees = [dict(kind="project", file="test.py", line=line, column=4, name="<lambda>", type="function")
                   for line in (0, 1)]
        for order in [callees, list(reversed(callees))]:
            site = dict(file="test.py", line=3, column=11, name="fn", role="call", callees=order)
            rows, _ = dynamic.join(snap, "python", [site], [], observer)
            assert {r["target_id"] for r in rows} == {"test.py::function@1:4", "test.py::function@2:4"}


def test_physical_module_uses_the_caller_id_even_on_one_line(tmp_path):
    _, manifest = manifest_of(tmp_path, {
        "lib/package.json": '{"name":"lib"}', "lib/project.json": '{"name":"lib"}', "lib/dep.ts": "export function f() {}\n",
        "client/package.json": '{"name":"client"}', "client/project.json": '{"name":"client"}',
        "client/main.ts": 'import { f } from "../lib/dep";\nexport function a() {} export function b() {f()}\n'})
    pipeline.run(manifest, start="find_modules", stop="find_modules", fast_scan=True)
    result = modules.ensure_graph(manifest)
    assert edge_view.load_edge_view(manifest)["references"][0]["caller"] == "client/main.ts::function@2:30"
    calls = [e for e in modules.load_graph(Path(result["graph"]))["edges"] if e["kind"] == "calls"]
    assert [ev["caller"] for e in calls for ev in e["evidence"]] == ["b"]


def test_http_counts_sites_before_grouping_edges(tmp_path):
    _, manifest = manifest_of(tmp_path, {"api.py": '@route("GET","/ok")\ndef ok(): pass\n',
        "client.ts": 'export function request(){ http.get("/ok"); http.get("/ok"); }\n'})
    rules = [{"link": "rotta", "written": "http.get", "route": {"service": "backend", "method": "GET", "path": "arg0"}},
             {"link": "offre", "written": "route", "decorates": True, "route": {"service": "backend", "method": "arg0", "path": "arg1"}}]
    data = flows.cached_links(manifest, rules)
    assert data["routes"]["called"] == data["routes"]["linked"] == 2
    assert not data["gaps"]


@pytest.fixture
def stock_update(tmp_path):
    _, manifest = manifest_of(tmp_path, {
        "job.py": 'def update():\n    orders = db.get("orders")\n    cache.put("stock", orders)\ndef other(): pass\n',
        "billing.py": 'def charge():\n    orders = db.get("orders")\n    db.put("charges", orders)\n'})
    rules = [{"link": "legge", "written": "db.get", "store": "db", "key": "arg0"},
             {"link": "scrive", "written": "cache.put", "store": "cache", "key": "arg0"},
             {"link": "scrive", "written": "db.put", "store": "db", "key": "arg0"}]
    links = flows.link_facts(manifest, flows.validate_rules(rules))
    nodes = [{"name": "Orders", "type": "entità", "members": ["store:db/orders"]},
             {"name": "Update", "type": "funzionalità", "members": ["job.py::update"]},
             {"name": "Stock", "type": "entità", "members": ["store:cache/stock"]}]
    flow = {"name": "Refresh stock", "area": "esercizio", "types": ["operativo"],
            "nodes": ["Orders", "Update", "Stock"], "entries": ["Update"], "effects": ["Stock"],
            "arrows": [{"from": "Orders", "to": "Update", "data": "orders"},
                       {"from": "Update", "to": "Stock", "data": "stock"}]}

    def check():
        proposal = system_map.validate({"scope": ["esercizio"], "nodes": nodes, "flows": [flow]})
        return system_map.verify(manifest, links, proposal)["flows"][0]

    return nodes, flow, links, check


def test_store_read_feeds_a_path_without_reversing_the_read(stock_update):
    _, flow, _, check = stock_update
    result = check()
    assert (result["status"], result["reachability"]) == ("accepted", "verified")
    read, write = result["arrows"]
    assert (read["from"], read["to"], read["asserts"], read["via"]) == ("Orders", "Update", ["legge"], ["db/orders"])
    assert write["via"] == ["cache/stock"]

    # An unreachable endpoint and a zero-step path still fail.
    flow["effects"].append("Orders")
    assert check()["reachability"] == "unproved"
    flow["effects"] = ["Update"]
    flow["nodes"].remove("Stock")
    flow["arrows"].pop()
    assert check()["status"] == "incomplete"


def test_a_read_into_the_last_node_cannot_prove_its_store_effect(stock_update):
    nodes, flow, links, check = stock_update
    nodes[1]["members"].append("store:db/orders")
    nodes[2] = {"name": "Start", "type": "funzionalità", "members": ["billing.py::charge"]}
    flow.update(nodes=["Start", "Update", "Orders"], entries=["Start"], effects=["Update"])
    flow["arrows"][1] = {"from": "Start", "to": "Update", "data": "request"}
    links["edges"].append({"type": "chiama", "from": "billing.py::charge", "to": "job.py::update",
                           "site": "billing.py:2", "origin": "diretto"})
    result = check()
    assert (result["status"], result["reachability"]) == ("accepted", "unproved")


def test_off_path_calls_and_writes_are_not_inputs(stock_update):
    nodes, flow, links, check = stock_update
    nodes.append({"name": "Billing", "type": "funzionalità", "members": ["billing.py::charge"]})
    flow["nodes"].append("Billing")
    flow["arrows"].append({"from": "Billing", "to": "Update", "data": "request", "kind": "legge"})
    links["edges"].append({"type": "chiama", "from": "billing.py::charge", "to": "job.py::update",
                           "site": "billing.py:2", "origin": "diretto"})
    call = check()
    assert call["arrows"][-1]["asserts"] == ["chiama"]
    assert call["status"] == "incomplete"
    nodes[-1] = {"name": "Charges", "type": "entità", "members": ["store:db/charges"]}
    flow["nodes"][-1] = "Charges"
    flow["arrows"][-1] = {"from": "Update", "to": "Charges", "data": "amount"}
    links["edges"][-1] = {"type": "scrive", "from": "job.py::update", "to": "store:db/charges",
                          "site": "job.py:3", "origin": "dedotto"}
    write = check()
    assert write["arrows"][-1]["asserts"] == ["scrive"]
    assert write["status"] == "incomplete"


def test_read_needs_the_actual_store_and_reader(stock_update):
    nodes, flow, links, check = stock_update
    edge = next(e for e in links["edges"] if e["from"] == "store:db/orders" and e["to"] == "job.py::update")
    edge["to"] = "job.py::other"
    beside = check()
    assert beside["arrows"][0]["precise"] is False
    assert (beside["status"], beside["reachability"]) == ("incomplete", "unproved")
    edge["to"] = "job.py::update"
    edge["conflict"] = True
    assert check()["arrows"][0]["status"] == "refused"
    links["edges"].remove(edge)
    flow["arrows"][0]["kind"] = "legge"
    assert check()["status"] == "incomplete"
    nodes[0] = {"name": "Orders", "type": "filesystem", "position": "external", "evidence": ["job.py"]}
    flow["arrows"][0]["cite"] = "job.py:2"
    declared = check()
    assert declared["arrows"][0]["status"] == "declared"
    assert declared["reachability"] == "unproved"


def test_a_shared_read_does_not_join_two_independent_paths(stock_update):
    nodes, flow, _, check = stock_update
    nodes.extend([{"name": "Billing", "type": "funzionalità", "members": ["billing.py::charge"]},
                  {"name": "Charges", "type": "entità", "members": ["store:db/charges"]}])
    flow["nodes"].extend(["Billing", "Charges"])
    flow["entries"].append("Billing")
    flow["effects"].append("Charges")
    flow["arrows"].extend([{"from": "Orders", "to": "Billing", "data": "orders"},
                           {"from": "Billing", "to": "Charges", "data": "charges"}])
    result = check()
    assert (result["status"], result["reachability"]) == ("incomplete", "unproved")
    assert "disconnected" in result["reason"]


def test_deep_chain(tmp_path):
    chain = {str(i): [(str(i + 1), "alias")] for i in range(4096)}
    traversal = code_graph.Traversal(code_graph.Index(tmp_path), Snapshot({}), chain)
    assert traversal.ends("0")[0].chain == ("alias",) * len(chain)
    # Bound retained storage by counting distinct suffixes, independent of Python's allocator.
    for i in range(len(chain) - 1):
        assert traversal.memo[str(i)][0].chain.tail is traversal.memo[str(i + 1)][0].chain
    assert traversal.ends("4094")[0].chain == ("alias", "alias")
    assert not traversal.active


def test_identical_deep_paths_are_deduplicated_in_order(tmp_path):
    hops = {"root": [("left0", "alias"), ("right0", "alias")]}
    for side in ("left", "right"):
        hops.update({f"{side}{i}": [(f"{side}{i + 1}", "alias")] for i in range(1500)})
        hops[f"{side}1500"] = [("end", "export")]
    traversal = code_graph.Traversal(code_graph.Index(tmp_path), Snapshot({}), hops)
    [end] = traversal.ends("root")
    assert end.chain == ("alias",) * 1501 + ("export",)


@pytest.mark.parametrize("base", ["", "api"])
def test_scip_root_is_authoritative(tmp_path, base):
    (tmp_path / "api").mkdir()
    for name in ("main.py", "api/main.py"):
        (tmp_path / name).write_text("pass\n", encoding="utf-8")
    path = tmp_path / "index.scip"
    stream = scip_pb2.Index.FromString(document("main.py", [occurrence(1, 0, 4, "local 1", True)]))
    stream.metadata.project_root = (tmp_path / base).as_uri()
    path.write_bytes(stream.SerializeToString())
    idx = code_graph.Index(tmp_path)
    idx.load(path, "api")
    assert set(idx.documents) == {(Path(base) / "main.py").as_posix()}


def test_checker_preserves_request_order_and_answers_configuration():
    server = python_unbound.Server.__new__(python_unbound.Server)
    server.counter, server.settings = 0, {"python": {"pythonPath": "python3"}}
    server._send = Mock()
    server._receive = Mock(side_effect=[
        {"id": 2, "result": "second"},
        {"method": "workspace/configuration", "id": 15, "params": {"items": [{"section": "python"}]}},
        {"id": 1, "result": "first"}])
    assert server.request("textDocument/hover", [{}, {}]) == ["first", "second"]
    assert server._send.call_args.args[0] == {"id": 15, "result": [{"pythonPath": "python3"}]}


def test_checker_cancels_the_window_deadline_on_a_stalled_server():
    server = python_unbound.Server.__new__(python_unbound.Server)
    server.counter = 0
    server._send = Mock()
    server._receive = Mock(side_effect=[{"method": "window/logMessage"}, TimeoutError()])
    with patch.object(python_unbound.signal, "alarm", create=True) as alarm:
        with pytest.raises(TimeoutError):
            server.request("textDocument/hover", [{}, {}])
        assert alarm.call_args_list == [call(120), call(0)]


def test_unread_files_lower_the_assembly_verdict(tmp_path):
    _, manifest = manifest_of(tmp_path, {"index.ts": "export const f = 1;\n"})
    coverage = {"state": "lower-bound", "files": {"unread": [{"path": "index.ts"}]}}
    state = {"languages": {"typescript": {"state": "fresh", "coverage": coverage}}}
    with (patch.object(modules, "ensure_graph", return_value={"state": "fresh"}),
          patch.object(resolve_edges, "edge_state", return_value=state),
          patch.object(flows, "cached_links", return_value={"routes": {"called": 0, "linked": 0, "offered": 0}})):
        ctx = pipeline.Context(manifest, Mock(), results={"run_and_observe": {"skipped": "none"}})
        assembly = pipeline.AssembleGraph.run(ctx)["assembly"]
    assert assembly["state"] == "partial"
    assert [gap["kind"] for gap in assembly["gaps"]] == ["files-unread"]


def test_protocol_observations_of_an_earlier_run_are_said_when_the_dynamic_step_does_not_run(tmp_path):
    """An analysis without the dynamic step, beside what an earlier one observed: the map is assembled, and says that
    those observations are earlier. Reading their file ended the whole step with a NameError."""
    _, manifest = manifest_of(tmp_path, {"index.ts": "export const f = 1;\n"})
    with snapshot.open_snapshot(manifest) as store:
        digest = engine_pass.logical_digest(store)
    manifest.with_name(protocol_stores.OBSERVED_STORES_FILE).write_text(
        json.dumps({"digest": digest, "observers": {"redis": {}}}), encoding="utf-8")
    with (patch.object(modules, "ensure_graph", return_value={"state": "fresh"}),
          patch.object(resolve_edges, "edge_state", return_value={"languages": {}}),
          patch.object(flows, "cached_links", return_value={"routes": {"called": 0, "linked": 0, "offered": 0}})):
        ctx = pipeline.Context(manifest, Mock(), results={"run_and_observe": {"skipped": "none"}})
        assembly = pipeline.AssembleGraph.run(ctx)["assembly"]
    assert ["observed-earlier"] == [gap["kind"] for gap in assembly["gaps"]
                                    if gap.get("source") == protocol_stores.OBSERVED_STORES_FILE]


def test_an_engine_that_cannot_be_asked_before_a_stage_does_not_end_the_pass(tmp_path, monkeypatch):
    """The pass asks for the engine before an indexer's own process starts. Where that fails, the stage still starts,
    asks again and gives the cause: the other analyzers are not lost with it."""
    spec = next(e for e in engine_pass.ENGINES if e.name == python.NAME)
    manifest = tmp_path / "manifest.sqlite"
    monkeypatch.setattr(engine_pass.subprocess, "run", lambda command, **_options: (
        Path(command[command.index("--report-out") + 1]).write_text('{"available": true}', encoding="utf-8"),
        subprocess.CompletedProcess(command, 0))[1])
    monkeypatch.setattr(node_preparation, "child_environment", lambda: {"SESSION": "open"})
    for error in (container.Gap("no engine", "start it"), RuntimeError("the daemon ended"), OSError("no such file")):
        monkeypatch.setattr(container, "find_engine", Mock(side_effect=error))
        assert engine_pass._launch(spec, ["python"], manifest) == (None, None, None, {"available": True})
