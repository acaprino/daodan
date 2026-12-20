"""Regression cases for dependency collection. Replays recorded output formats, no live build or network."""
import json
from contextlib import closing, nullcontext

import pytest

from daodan.core import edge_store, edge_view, engine_pass, mcp_service, premap, sandbox_factory, snapshot
from daodan.core.pipeline import FindModules
from daodan.core.dynamic import app
from daodan.core.indexers import python
from daodan.core.premap import requirements, uv_pip
from daodan.core.snapshot_store import STORAGE_VERSION, open_snapshot
from model_answers import answered, npm_package
from test_codebase_map_code_graph import document, occurrence
from test_codebase_map_dynamic_app import PYTHON, SCRIPT, explorer
from test_codebase_map_premap_uv_pip import project


def uv(version):
    return lambda commands, **_: [
        {"returncode": 0, "stdout": f"idna=={version}\n    # via -r requirements.txt\n", "stderr": "", "root": "/work"}
        for _ in commands]


@pytest.fixture
def checkout(tmp_path, monkeypatch, request):
    sources = (premap.module_graph, premap.python_build, requirements, uv_pip)
    colocated = getattr(request, "param", None) == "colocated"
    monkeypatch.setattr(premap, "SOURCES", (*sources, premap.npm) if colocated else sources)
    monkeypatch.setattr(sandbox_factory.ContainerRuntimeFactory, "acquire", lambda: nullcontext("fixture"))
    root = tmp_path / "source"
    root.mkdir()
    if colocated:
        (root / "pyproject.toml").write_text('[project]\nname="backend"\nversion="1"\n', encoding="utf-8")
        (root / "package.json").write_text('{"name":"frontend","version":"1.0.0"}', encoding="utf-8")
    (root / "requirements.txt").write_text("idna>=3\n", encoding="utf-8")
    (root / "app.py").write_text("import idna\nidna.encode('example.org')\n", encoding="utf-8")
    manifest = tmp_path / "run/snapshot/manifest.sqlite"
    snapshot.read_project(root, manifest)
    with answered(premap.npm, [npm_package(".", "frontend")]) if colocated else nullcontext():
        yield manifest


def test_failed_uv_resolution_can_recover_on_next_full_pass(checkout):
    def offline(commands, **_):
        return [{"returncode": 1, "stdout": "", "stderr": "network timeout", "root": "/work"} for _ in commands]

    record = FindModules.ensure_premap(checkout, runner=offline)
    assert record["packages"] and any(g["kind"] == "model_failed" for g in record["gaps"])
    assert premap.load_record(checkout)["gaps"] == record["gaps"]  # a read never retries a tool
    recovered = FindModules.ensure_premap(checkout, runner=uv("3.11"))
    assert recovered["package_graphs"][0]["nodes"][1]["version"] == "3.11"
    assert not any(g["kind"] == "model_failed" for g in recovered["gaps"])


def test_marker_only_change_alters_the_package_graph():
    from daodan.core import app_view, technologies

    def graph(platform):
        return uv_pip._graph(f'idna==3.10 ; sys_platform == "{platform}"\n    # via -r requirements.txt\n',
                             "requirements.txt")

    assert graph("win32")[1]["marker"] == 'sys_platform == "win32"'
    assert graph("linux")[1]["marker"] == 'sys_platform == "linux"'
    model = {"ecosystem": "pypi", "path": "requirements.txt", "sources": [premap.label(uv_pip)],
             "nodes": graph("win32")}
    [row] = app_view._dependencies({"resolved_libraries": technologies._resolved_libraries(model, 0)})
    assert row["marker"] == 'sys_platform == "win32"' and row["sources"] == model["sources"]


def test_universal_resolution_links_each_child_to_the_matching_variant():
    nodes = uv_pip._graph(
        'lib==1 ; sys_platform == "win32"\n    # via -r requirements.txt\n'
        'lib==2 ; sys_platform == "linux"\n    # via -r requirements.txt\n'
        'win-dep==1 ; sys_platform == "win32"\n    # via lib\n'
        'linux-dep==2 ; sys_platform == "linux"\n    # via lib\n', "requirements.txt")
    assert nodes[1]["dependencies"] == [{"to": 3}]
    assert nodes[2]["dependencies"] == [{"to": 4}]


def test_cached_runs_follow_the_selected_language_and_its_environment():
    from daodan.core.dynamic import execution_cache

    binding = {"manifest_digest": "same", "parser_fingerprint": "same", "resolver_version": "same"}
    graphs = {"python": {"engine": "scip-python", "options_digest": "a", "state": "fresh"},
              "go": {"engine": "scip-go", "options_digest": "b"}}

    def key():
        return execution_cache.key(binding, graphs, ["python"], python, {"runs": []})

    initial = key()
    graphs["go"]["options_digest"] = "changed"
    assert key() == initial
    graphs["python"]["options_digest"] = "changed"
    resolved = key()
    assert resolved != initial
    graphs["python"]["indexer"] = {"installed_packages": {".": {"extra": "2"}}}
    assert key() != resolved


@pytest.fixture
def indexed(checkout, tmp_path, monkeypatch):
    def index(root, work, **options):
        dest = work / "scip-python-0.scip"
        dest.write_bytes(document("app.py", [occurrence(2, 5, 11, "scip-python python idna 3.10 `idna.core`/encode().")]))
        run = {"prefix": "", "seconds": 0.1, "returncode": 0, "index": str(dest), "gaps": [],
               **python._facts(None, {"idna": "3.10", "build-helper": "1.2.3"}, ["idna>=3"], None,
                               ("project", "1.0"), "3.11")}
        return python._outcome([run], options["units"])

    monkeypatch.setattr(python, "index", index)
    premap.write(checkout, runner=uv("3.10"))
    result = engine_pass.index_stage(engine_pass.ENGINE_LANGUAGES["python"], checkout, tmp_path / "source")
    assert result["available"], result
    return result


def test_mcp_default_filters_out_stale_packages(checkout, indexed, tmp_path, monkeypatch):
    assert "python" in edge_view.load_edge_view(checkout)["coverage"]["languages"]
    premap.write(checkout, runner=uv("3.11"))
    assert "python" not in edge_view.load_edge_view(checkout)["coverage"]["languages"]
    service = mcp_service.MapService(tmp_path / "source")
    monkeypatch.setattr(service, "_operation", nullcontext)
    with open_snapshot(checkout) as store:
        monkeypatch.setattr(service, "_bound_run", lambda run: (checkout.parent.parent, {}, store, None))
        result = service.graph("review")
        historical = service.graph("review", engine_store="snapshot/engine-edges.sqlite")
    assert "python" in historical["edge_view"]["coverage"]["languages"]
    assert "python" not in result["edge_view"]["coverage"]["languages"]


def test_python_exploration_reruns_when_uv_changes(tmp_path, monkeypatch):
    from daodan.core import observed_entries

    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path / "shared"))
    calls = []
    monkeypatch.setattr(app, "observe", explorer(calls))
    manifest = project(tmp_path, {"py/requirements.txt": "idna>=3\n", "py/pyproject.toml": '[project]\nname="app"\n'})
    for version in ("3.10", "3.10", "3.11"):
        facts = premap.write(manifest, sources=(requirements, uv_pip), runner=uv(version))
        assert facts["package_graphs"][0]["nodes"][1]["version"] == version
        record = {**facts, "starts": [SCRIPT], "units": [PYTHON]}
        if calls:
            assert bool(observed_entries.apps(manifest, "fixed-snapshot")) == (version == "3.10")
        app.explore(manifest, tmp_path / "proj", record, "fixed-snapshot", tmp_path / "runs")
        assert observed_entries.apps(manifest, "fixed-snapshot")
    assert len(calls) == 2


def test_a_rebuilt_premap_retires_stale_module_calls_even_if_reindexing_is_unavailable(tmp_path, monkeypatch):
    from daodan.core import modules
    from test_codebase_map_edge_view import end, write_answers

    monkeypatch.setattr(premap, "SOURCES", (premap.module_graph, premap.python_build, requirements, uv_pip))
    manifest = project(tmp_path, {
        "codebase-modules.json": json.dumps({"schema": modules.DECLARED_SCHEMA, "modules": [
            {"name": "Runner", "kind": "component", "responsibility": "Run", "members": ["b/x.py::run"],
             "evidence": ["b/x.py"]}]}),
        "a/pyproject.toml": '[project]\nname="alpha"\n',
        "a/requirements.txt": "idna>=3\n",
        "a/main.py": "def main(dep):\n    return dep.run()\n",
        "b/pyproject.toml": '[project]\nname="beta"\n',
        "b/x.py": "def run():\n    return 1\n",
        "c/pyproject.toml": '[project]\nname="gamma"\n',
        "c/x.py": "def run():\n    return 2\n",
    })

    def calls():
        state = modules.ensure_graph(manifest)
        assert state["state"] == "fresh", state
        return [(e["source"], e["target"]) for e in modules.load_graph(modules.graph_name(manifest))["edges"]
                if e["kind"] == "calls"]

    facts = premap.write(manifest, runner=uv("3.10"))
    modules.sync_with_premap(manifest, facts)
    assert not calls()
    options, _, resolutions = engine_pass._model_options(engine_pass.ENGINE_LANGUAGES["python"], python, facts)
    assert resolutions
    monkeypatch.setattr(engine_pass, "from_source", lambda language, entry: True)
    write_answers(manifest, manifest.with_name("engine-edges.sqlite"),
                  {("a/main.py", 2): [end("b/x.py", "run", 1)]}, languages=("python",),
                  options_digest=engine_pass._key(options | resolutions))
    assert calls()
    revised = premap.write(manifest, runner=uv("3.11"))
    assert modules.premap_digest(facts) != modules.premap_digest(revised)
    assert not calls()  # a reader may arrive before the pipeline synchronizes the module graph
    modules.sync_with_premap(manifest, revised)
    assert "python" not in edge_view.load_edge_view(manifest)["coverage"]["languages"]
    assert not calls()


@pytest.mark.parametrize("checkout", ["standalone", "colocated"], indirect=True)
def test_index_reports_packages_in_the_restored_environment_without_call_sites(checkout, indexed):
    with open_snapshot(checkout) as store:
        edges, binding, reason = edge_store.read_edge_store(edge_store.default_edge_store(checkout), store)
    assert reason is None
    expected = {".": {"idna": "3.10", "build-helper": "1.2.3"}}
    assert indexed["indexer"]["installed_packages"] == expected
    assert binding["languages"]["python"]["indexer"]["installed_packages"] == expected
    assert "build-helper" not in json.dumps(edges)
    view = edge_view.load_edge_view(checkout)
    assert view["environments"]["python"] == {"source": indexed["engine"], "packages": expected}
    _assert_saved_environment(checkout, indexed["engine"])
    premap.write(checkout, runner=uv("3.11"))
    assert not edge_view.load_edge_view(checkout).get("environments")


def _assert_saved_environment(manifest, producer):
    from daodan.core import modules, project_file, project_rows, visual

    run = manifest.parent.parent
    (run / "state.json").write_text(json.dumps({"snapshot": {
        "path": "snapshot/manifest.sqlite", "format": "sqlite", "storage_version": STORAGE_VERSION}}))
    modules.sync_with_premap(manifest, premap.load_record(manifest))
    envelope = visual.build_envelope(run)
    from daodan.core import technologies
    stack = technologies.runtime_stack(manifest)
    for field in ("modules", "units"):
        [owner] = [row for row in stack[field] if row.get("installed_libraries")]
        assert any(p["name"] == "build-helper" and p["version"] == "1.2.3" for p in owner["installed_libraries"])
    assert not any(row.get("installed_libraries") for row in technologies.recorded(manifest)["modules"])
    path = run / "example.daodan"
    project_file.create(path, name="demo", source={"git_commit": "a" * 40},
                        analysis={"daodan_version": "test", "config": {}},
                        rows=project_rows.assign(project_rows.from_envelope(envelope), {}))
    with closing(project_file.open_project(path)) as db:
        entities = project_rows.to_envelope(db)["entities"]
    [unit] = [entity for entity in entities if entity.get("installed_libraries")]
    if (run.parent / "source/pyproject.toml").exists():
        assert unit["name"] == "backend"
        [frontend] = [entity for entity in entities if entity["name"] == "frontend"]
        assert not frontend.get("resolved_libraries")
    [resolved] = unit["resolved_libraries"]
    assert resolved["name"] == "idna" and resolved["sources"] == [premap.label(uv_pip)]
    assert {"name": "build-helper", "version": "1.2.3", "ecosystem": "pypi",
            "root": ".", "source": producer} in unit["installed_libraries"]
    assert all(lib["name"] != "build-helper" for lib in unit.get("libraries", []))


def test_shared_python_installations_keep_the_members_packages_and_map_stores(tmp_path, monkeypatch):
    from daodan.core import app_view, flows, visual

    module = {"id": "app", "name": "app", "provenance": "build", "paths": ["packages/app"], "ecosystems": ["python"]}
    environment = {"source": "indexer", "packages": {".": {"my_lib": "1.2", "sibling": "2.0"}}}
    links = {"environments": {"python": environment}, "stores": ["disk"], "entries": [], "edges": [], "gaps": []}
    monkeypatch.setattr(flows, "cached_links", lambda *_: links)
    record = {"resolved_libraries": [{"ecosystem": "pypi", "name": "my-lib", "version": "1.2.0", "direct": False,
                                      "path": "uv.lock", "declared_in": "packages/app/pyproject.toml", "environment_root": "."}]}
    entities = {"module:app": record}
    entity, _ = visual._collector(entities, {})
    visual._flows(tmp_path / "manifest.sqlite", entities, {"app": "module:app"}, {"modules": [module]}, [], entity)
    [row] = app_view._dependencies(record)
    assert (row["resolved_version"], row["installed_version"]) == ("1.2.0", "1.2")
    assert "store:disk" in entities


def test_an_interrupted_restore_is_not_a_completed_index(checkout, tmp_path, monkeypatch):
    ran = []

    def index(root, work, **options):
        dest = work / "scip-python-0.scip"
        ran.append(1)
        if len(ran) == 1:
            found = occurrence(2, 5, 11, "local 1")
            gaps = [{"kind": "restore_failed", "manager": "uv", "path": ".",
                     "package": "idna>=3", "detail": "idna>=3 is not installed: network timeout"}]
        else:
            found = occurrence(2, 5, 11, "scip-python python idna 3.10 `idna.core`/encode().")
            gaps = []
        dest.write_bytes(document("app.py", [found]))
        return python._outcome([{"prefix": "", "seconds": 0.1, "returncode": 0, "index": str(dest),
                                 "gaps": gaps}], options["units"])

    monkeypatch.setattr(python, "index", index)
    premap.write(checkout, runner=uv("3.10"))
    stage = engine_pass.ENGINE_LANGUAGES["python"]
    result = engine_pass.index_stage(stage, checkout, tmp_path / "source")
    assert result["available"] and result["gaps"][0]["kind"] == "restore_failed"
    assert result["languages"]["python"]["state"] == "partial"
    assert engine_pass.edge_state(checkout)["languages"]["python"]["state"] == "partial"
    _, fresh, _ = engine_pass.pass_plan(checkout)
    retry = engine_pass.index_stage(stage, checkout, tmp_path / "source")
    assert "python" not in fresh
    assert len(ran) == 2 and not retry.get("gaps")
    assert "python" in engine_pass.pass_plan(checkout)[1]


def test_an_invalid_python_graph_does_not_break_freshness_for_go(checkout):
    from daodan.core.indexers import go
    record = premap.write(checkout, runner=uv("3.10"))
    options, *_ = engine_pass._model_options(engine_pass.ENGINE_LANGUAGES["go"], go, record)
    entries = {"go": {"options_digest": engine_pass._key(options)}}
    assert engine_pass.configured_languages(checkout, entries) == entries
    graph = record["package_graphs"][0]
    record["package_graphs"] = [None]
    premap.path(checkout).write_text(json.dumps(record), encoding="utf-8")
    assert engine_pass.configured_languages(checkout, entries) == {}  # invalid record, no trustworthy model
    for malformed in ({}, {"sources": None}, {"sources": [None]}, {"sources": 1}):
        record["package_graphs"] = [malformed]
        premap.path(checkout).write_text(json.dumps(record), encoding="utf-8")
        assert engine_pass.configured_languages(checkout, entries) == entries
    graph["sources"].insert(0, None)
    record["package_graphs"] = [graph]
    assert engine_pass._model_options(engine_pass.ENGINE_LANGUAGES["python"], python, record)[2]
