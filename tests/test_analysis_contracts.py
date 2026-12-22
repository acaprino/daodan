"""Contract tests with temporary sources and recorded responses. No tool or project is started."""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest
from jsonschema import Draft202012Validator

from daodan.core import analysis, analyzer_strategy, delegated_tasks, dynamic, entry_points, languages, pipeline, premap
from daodan.core.analysis_services import NativeSource, StaticSource, observer_registry
from daodan.core.languages.base import LanguageAdapter
from daodan.core.pipeline import plan
from daodan.core.pipeline.contracts import VERSION, Product, Registry, Step


def test_the_catalog_describes_every_producer_and_is_detached_from_the_registry():
    catalog = json.loads(json.dumps(analysis.contracts()))
    assert catalog["schema"] == VERSION
    assert tuple(catalog["steps"]) == pipeline.IDS
    produced = {"target"}
    for step in pipeline.REGISTRY.steps:
        contract = catalog["steps"][step.NAME]
        for field in ("input", "output"):
            Draft202012Validator.check_schema(contract[field])
        assert set(contract["tasks"]).issubset(catalog["tasks"])
        assert contract["continuations"] == list(step.AFTER_FAILURE)
        assert contract["after_failure"] == next(iter(step.AFTER_FAILURE), None)
        inputs = contract["input"]["properties"]["inputs"]
        assert set(inputs["properties"]) == set(step.INPUTS) <= produced
        assert set(inputs["required"]) == set(step.INPUTS) - set(step.OPTIONAL)
        assert tuple(step.PRODUCTS) == step.OUTPUTS
        produced.update(step.OUTPUTS)
    assert [name for name, service in catalog["steps"].items() if service["discovery"]] == [
        "list_files", "read_code", "recognize_stack", "find_modules", "find_entry_points", "check_dependencies"]
    assert catalog["tasks"].keys() == delegated_tasks.TASKS.keys()
    for task in catalog["tasks"].values():
        for schema in [task["input"], task["output"], *task["auxiliary"].values()]:
            Draft202012Validator.check_schema(schema)
    original = analysis.contracts()
    original["steps"]["list_files"]["input"]["properties"].clear()
    original["tasks"]["hosts"]["input"].clear()
    assert analysis.contracts() == catalog


def test_incompatible_services_are_rejected_before_an_analysis():
    class Unsafe(pipeline.ReadCode):
        EXECUTES = "container"

    class Reinterpreted(pipeline.ReadCode):
        PRODUCTS = {"snapshot": Product({"files": {"type": "string"}}, lambda _: {})}

    with pytest.raises(TypeError):
        Registry((Step,))
    with pytest.raises(ValueError, match="missing producers"):
        Registry((pipeline.ReadCode,))
    with pytest.raises(ValueError, match="duplicate"):
        Registry((pipeline.ListFiles, pipeline.ListFiles))
    with pytest.raises(ValueError, match="duplicate"):
        pipeline.REGISTRY.replacing(pipeline.ReadCode, pipeline.ReadCode)
    for service in (Unsafe, Reinterpreted):
        with pytest.raises(ValueError, match="incompatible"):
            pipeline.REGISTRY.replacing(service)


@pytest.fixture
def checkout(tmp_path):
    root = tmp_path / "source-private"
    root.mkdir()
    (root / "inside.py").write_text("def example():\n    return 42\n")
    return root, tmp_path / "out" / "manifest.sqlite"


def test_invalid_replayed_and_foreign_requests_never_advance_the_session(checkout):
    root, manifest = checkout
    session = analysis.Session(root, manifest)
    with session, analysis.Session(root, manifest.with_name("other.sqlite")) as other:
        request = session.request()
        for bad in (other.request(), {**request, "run_commands": "chosen"},
                    {**request, "step": "read_code"}, {**request, "schema": "unknown"},
                    {**request, "inputs": {"target": {"ref": "a" * 32, "path": str(root)}}}):
            with pytest.raises(ValueError):
                session.invoke(bad)
            assert session.request() == request and not session.reports
        inventory = session.run_next()["outputs"]["inventory"]
        assert inventory["files"] == 1
        with pytest.raises(ValueError):
            session.invoke(request)
        altered = session.request()
        altered["inputs"]["inventory"]["files"] = 2
        with pytest.raises(ValueError):
            session.invoke(altered)
        assert session.request()["inputs"]["inventory"] == inventory
        assert not manifest.exists()
        assert session.run_next()["outputs"]["snapshot"]["files"] == 1
    assert list(manifest.parent.iterdir()) == [manifest]
    with pytest.raises(RuntimeError):
        session.request()
    with pytest.raises(RuntimeError):
        with other:
            pass


def _services(calls, **overrides):
    """Stand-ins for services after the reading. No native program, container or provider is needed."""
    reports = {
        "recognize_stack": {"technologies": 1, "path": "private-record"},
        "find_modules": {"modules": 1, "units": 1, "technologies": 1, "gaps": 0, "hosts_ready": True, "ui_ready": True},
        "link_calls": {"available": False, "languages": {}},
        "find_entry_points": {"gaps": 0},
        "run_and_observe": {"requested": False, "skipped": "disabled", "commands_ready": False},
        "assemble_graph": {"assembly": {"state": "partial", "gaps": ["private-record"]}},
        "check_dependencies": {"checked": 0, "findings": 0},
        **overrides,
    }

    def replace(step):
        def run(context):
            calls.append(step.NAME)
            assert context.run_commands == "none"
            if step is pipeline.AssembleGraph:
                assert context.results["link_calls"]["available"] is False
            report = reports[step.NAME]
            if isinstance(report, Exception):
                raise report
            return report
        return type("Recorded", (step,), {"run": staticmethod(run), "fresh": staticmethod(lambda context: None)})

    return pipeline.REGISTRY.replacing(*(replace(step) for step in pipeline.STEPS))


def test_programmatic_and_json_calls_share_order_history_and_partial_results(checkout):
    calls, states = [], {}
    registry = _services(calls)
    with analysis.Session(*checkout, registry=registry, fast_scan=True) as session:
        while (request := session.request()) is not None:
            if request["step"] == "run_and_observe":
                assert request["inputs"]["edges"]["available"] is False
            reply = session.invoke(json.loads(json.dumps(request))) if len(states) % 2 else session.run_next()
            assert "private" not in json.dumps([request, reply])
            Draft202012Validator(registry.contract(request["step"])["output"]).validate(reply)
            states[reply["step"]] = reply["state"]
        assert tuple(states) == pipeline.IDS
        assert calls == list(pipeline.IDS[2:])
        assert list(states.values()) == ["done"] * 4 + ["partial", "done", "skipped", "partial", "done"]
        assert session.reports["recognize_stack"]["path"] == "private-record"
        with pytest.raises(ValueError):
            session.run_next()


@pytest.mark.parametrize("discovery,failed,expected", [
    (True, "recognize_stack", ["recognize_stack", "find_modules", "find_entry_points", "check_dependencies"]),
    (False, "link_calls", ["recognize_stack", "find_modules", "link_calls", "find_entry_points", "check_dependencies"]),
    (False, "assemble_graph", list(pipeline.IDS[2:])),
])
def test_failure_continuation_is_scoped_to_the_plan(checkout, discovery, failed, expected):
    calls = []
    registry = _services(calls, **{failed: RuntimeError("private diagnostic")})
    with analysis.Session(*checkout, registry=registry, discovery_only=discovery, fast_scan=True) as session:
        while (request := session.request()) is not None:
            if failed == "recognize_stack" and request["step"] == "find_modules":
                assert "stack" not in request["inputs"]
            reply = session.run_next()
            if request["step"] == failed:
                assert reply["state"] == "failed" and reply["outputs"] == {}
                assert "private" not in json.dumps(reply)
        assert calls == expected
        assert "private diagnostic" in session.reports[failed]["failed"]


@pytest.mark.parametrize("batch", [False, True])
@pytest.mark.parametrize("failed", ["link_calls", "find_entry_points", "run_and_observe", "assemble_graph"])
def test_a_blocking_failure_keeps_only_the_selected_independent_steps(checkout, batch, failed):
    calls = []
    failures = {failed: pipeline.StepFailed("unavailable", "retry")}
    if failed == "link_calls":
        failures["find_entry_points"] = pipeline.StepFailed("missing entry data", "retry")
    registry = _services(calls, **failures)
    if batch:
        pipeline.run(checkout[1], registry=registry, fast_scan=True, run_commands="none")
    else:
        with analysis.Session(*checkout, registry=registry, fast_scan=True) as session:
            while session.request() is not None:
                session.run_next()
    assert calls == [*pipeline.IDS[2:pipeline.IDS.index(failed) + 1], *registry.require(failed).AFTER_FAILURE]
    assert calls.count("check_dependencies") == 1


@pytest.mark.parametrize("batch", [False, True])
def test_an_invalid_report_cannot_publish_an_artifact(checkout, batch):
    seen = []
    registry = _services([], find_modules={"modules": -1, "units": 0, "gaps": 0})
    if batch:
        with pytest.raises(ValueError, match="analysis contract"):
            pipeline.run(checkout[1], listeners=[seen.append], registry=registry, fast_scan=True, run_commands="none")
    else:
        with analysis.Session(*checkout, registry=registry, fast_scan=True, listeners=[seen.append]) as session:
            for _ in range(4):
                reply = session.run_next()
            assert reply["step"] == "find_modules" and reply["state"] == "failed"
            assert not reply["outputs"] and session.request() is None
    assert [e["kind"] for e in seen if e["step"] == "find_modules" and e["kind"].startswith("step.")] == [
        "step.started", "step.failed"]


def test_invalid_cached_projection_is_recomputed_before_publication(checkout):
    calls = []
    registry = _services(calls)
    registry.require("recognize_stack").fresh = staticmethod(lambda _: {"technologies": -1})
    with analysis.Session(*checkout, registry=registry, fast_scan=True) as session:
        for _ in range(3):
            reply = session.run_next()
        assert calls == ["recognize_stack"]
        assert reply["outputs"]["stack"]["technologies"] == 1


@pytest.mark.parametrize("filename,source", [
    ("main.py", "def target(): pass\ndef caller(): target()\n"),
    ("main.ts", "export function target() {}\nexport function caller() { target() }\n"),
])
def test_relative_and_absolute_files_publish_the_same_semantics(tmp_path, monkeypatch, filename, source):
    from pathlib import Path
    from daodan.core.analyze_file import analyze_single_file

    monkeypatch.chdir(tmp_path)
    path = Path("src") / filename
    path.parent.mkdir()
    path.write_text(source)
    relative = analyze_single_file(path, project_root=Path("."), find_usages=True)
    absolute = analyze_single_file(path.resolve(), project_root=tmp_path, find_usages=True)
    assert relative["semantic_analysis"]["counts"]["declarations"] == 2
    assert relative["semantic_analysis"]["counts"]["callsites"] == 1
    for key in ("semantic_analysis", "dependency_graph", "usages"):
        assert relative[key] == absolute[key]


@pytest.mark.parametrize("bad", [{"units": [{}]}, {"units": [{"kind": "python-project", "root": []}]},
                                 {"packages": [{"name": "x"}]}, {"command_files": [{"path": "x", "nodes": [{}]}]},
                                 {"units": [{"kind": "python-project", "root": ".", "registries": [{}]}]}])
def test_malformed_facts_fail_only_their_source(checkout, bad):
    from daodan.core import snapshot
    from daodan.core.snapshot_store import open_snapshot

    def reader(name, facts):
        return SimpleNamespace(NAME=name, VERSION="1", RANK="reader", run=lambda ctx: {"facts": facts})

    root, manifest = checkout
    snapshot.read_project(root, manifest)
    good = reader("valid", {"units": [{"root": ".", "kind": "python-project"}]})
    with open_snapshot(manifest) as store:
        result = premap.derive(manifest, store, sources=(reader("bad", bad), good))
    assert [unit["sources"] for unit in result["units"]] == [["valid@1"]]
    assert [gap["source"] for gap in result["gaps"] if gap["kind"] == "source_failed"] == ["bad@1"]


def test_installed_components_implement_their_interfaces_and_route_a_mixed_project():
    assert all(isinstance(languages.get_adapter(language), LanguageAdapter) for language in languages.READERS)
    assert all(isinstance(source, (StaticSource, NativeSource)) for source in (*premap.SOURCES, *entry_points.SOURCES))
    strategies = analyzer_strategy.strategies()
    assert all(isinstance(service, analyzer_strategy.CodeGraphStrategy) for service in strategies)
    observers = list(observer_registry(dynamic.observers()).values())
    with pytest.raises(ValueError, match="duplicate"):
        observer_registry([observers[0], observers[0]])
    with pytest.raises(TypeError):
        observer_registry([SimpleNamespace(NAME="missing")])
    nodes = plan.plan([("x.py", {"language": "python"}), ("x.vue", {"language": "vue"})])["nodes"]
    assert {node["adapter"] for node in nodes if node["step"] == "link_calls"} == {
        "scip-python", "scip-typescript", "stylesheet"}
    assert [node["on"]["languages"] for node in nodes if node["step"] == "run_and_observe"] == [["python"]]


def test_native_tool_without_a_runner_is_a_gap_and_static_walk_is_available():
    class Source:
        NAME, VERSION, RANK = "testing", "1", "model"

        @staticmethod
        def commands(context):
            return [{"tool": "native", "argv": ["native", "--report"]}]

        @staticmethod
        def read(context, commands, results):
            assert [r["returncode"] for r in results] == [0]
            return {"facts": {}}

    status, result, gaps = premap._run(Source, None, None)
    assert status["state"] == "not_run" and result is None and gaps[0]["kind"] == "model_not_run"
    status, result, gaps = premap._run(Source, None, lambda commands: [{"returncode": 0}])
    assert status["state"] == "ran" and not gaps
    reader = SimpleNamespace(NAME="reader", VERSION="1", RANK="file", run=lambda ctx: {"facts": {}})
    assert premap._run(reader, None, None)[0]["state"] == "ran"


@pytest.mark.parametrize("task", ["commands", "hosts", "runnable", "stack_review"])
def test_invalid_evidence_never_reaches_a_model(task):
    from importlib import import_module
    service = import_module(delegated_tasks.TASKS[task]).TASK
    engine = SimpleNamespace(NAME="fake", run=lambda *a, **kw: pytest.fail("unexpected provider call"))
    result = delegated_tasks.run(service, {"private": "do not echo"}, engine)
    assert result["state"] == "failed" and result["gaps"][0]["kind"] == "box_input_malformed"
    assert "do not echo" not in json.dumps(result)
    with pytest.raises(ValueError):
        delegated_tasks.first(service, {})


def test_stepwise_calls_use_the_installed_services_and_keep_the_final_verdict(checkout, monkeypatch):
    from daodan.core import resolve_edges, stack_analyser
    from daodan.core.container import Gap

    def missing(*args, **kwargs):
        raise Gap("fixture", "use a recorded result")

    monkeypatch.setattr(stack_analyser, "cli", missing)
    monkeypatch.setattr(stack_analyser, "node", missing)
    monkeypatch.setattr(resolve_edges, "run_pass", lambda *args, **kwargs: {
        "pass": True, "languages": {"python": {"state": "unavailable"}}, "available": False})
    for key in ("DAODAN_TASK", "DAODAN_TASK_HOSTS", "DAODAN_TASK_COMMANDS"):
        monkeypatch.delenv(key, raising=False)

    seen, replies = [], {}
    with analysis.Session(*checkout, fast_scan=True, listeners=[seen.append]) as session:
        while session.request() is not None:
            reply = session.run_next()
            replies[reply["step"]] = reply
        assert tuple(replies) == pipeline.IDS
        assert not {k: v["failed"] for k, v in session.reports.items() if "failed" in v}
        assert session.reports["link_calls"]["pipeline_complete"] is True
        assert replies["run_and_observe"]["state"] == "skipped"
        assert replies["assemble_graph"]["outputs"]["graph"]["verdict"] == "partial"
        assert len([e for e in seen if e["kind"] == "graph.ready"]) == 1


def test_a_known_blocking_failure_stops_even_a_normally_recoverable_step(checkout):
    registry = _services([], recognize_stack=pipeline.StepFailed("unreadable store", "refresh"))
    with analysis.Session(*checkout, registry=registry, fast_scan=True) as session:
        for _ in range(3):
            reply = session.run_next()
        assert reply["state"] == "failed"
        assert session.request() is None


def test_the_index_cache_tracks_all_languages_of_the_selected_stage(checkout):
    from daodan.core import code_graph, engine_pass, snapshot

    root, manifest = checkout
    (root / "helper.js").write_text("export const answer = 42;")
    snapshot.read_project(root, manifest)
    python = next(spec for spec in engine_pass.ENGINES if spec.name == "scip-python")
    with code_graph.Snapshot(manifest) as store:
        first = engine_pass._inputs(python, {}, store, {})
        both = engine_pass._inputs(python._replace(languages=("python", "javascript")), {}, store, {})
    assert set(first["files"]) == {"inside.py"}
    assert set(both["files"]) == {"inside.py", "helper.js"}


def test_a_new_language_can_specialize_the_graph_strategy_without_changing_the_engine(monkeypatch):
    import sys
    from daodan.core import engine_pass

    class Example(analyzer_strategy.ModuleIndexerAdapter):
        def build(self, result, snapshot, resolver, *, languages):
            assert languages == ("example",)
            return analyzer_strategy.GraphBatch({}, {}, frozenset(languages))

    class Unsafe(Example):
        @property
        def descriptor(self):
            from dataclasses import replace
            return replace(super().descriptor, policy=analyzer_strategy.ContainerPolicy(required=False))

    example = SimpleNamespace(STRATEGY=Example, NAME="example-index", LANGUAGES=("example",), UNIT_KINDS=(),
                              NEEDS_CONTAINER=True, MIN_FREE=1, index=lambda *args: {})
    monkeypatch.setitem(sys.modules, "daodan.core.indexers.example", example)
    try:
        strategy = analyzer_strategy.adapter_for("example")
        spec = engine_pass.EngineSpec.of(strategy)
        assert spec.strategy is strategy
        assert spec.strategy.build({}, None, spec.name, languages=spec.languages).quiet == {"example"}
        example.STRATEGY = Unsafe
        analyzer_strategy.adapter_for.cache_clear()
        with pytest.raises(ValueError, match="conflicts"):
            analyzer_strategy.adapter_for("example")
    finally:
        analyzer_strategy.adapter_for.cache_clear()


def test_component_catalog_tracks_the_registry_and_cli(monkeypatch, capsys):
    import sys
    from daodan.core import engine_pass, preparation

    installed = analysis.components()
    assert tuple(installed) == pipeline.IDS
    assert {row["name"] for row in installed["read_code"]["services"]} == languages.READERS.keys()
    for step, sources in (("find_modules", premap.SOURCES), ("find_entry_points", entry_points.SOURCES)):
        services = installed[step]["services"]
        assert [row["name"] for row in services] == [s.NAME for s in sources]
        assert [row["kind"] for row in services] == ["native" if isinstance(s, NativeSource) else "static"
                                                    for s in sources]
    assert [row["name"] for row in installed["link_calls"]["services"]] == [s.name for s in engine_pass.ENGINES]
    observe = installed["run_and_observe"]
    assert observe["preparation"] == list(preparation.TECHNOLOGIES)
    assert [row["name"] for row in observe["services"] if row["kind"] == "observer"] == [
        item.NAME for item in dynamic.observers()]
    assert analysis.components(_services([]))["link_calls"]["implementation"] == "Recorded"
    monkeypatch.setattr(sys, "argv", ["analysis", "--components", "link_calls"])
    analysis.main()
    assert json.loads(capsys.readouterr().out) == installed["link_calls"]


@pytest.mark.parametrize("language", languages.READERS)
def test_readers_own_their_result_and_reject_a_foreign_file(language):
    reader = languages.get_adapter(language)
    result = reader.parse("", "empty")
    assert result.file_path == "empty" and result.language == language
    with pytest.raises(ValueError, match="requested file"):
        reader.checked(result, "other")
    assert reader.extract_comments("", file_path="empty") == []
    assert reader.strip_comments_and_blanks("", file_path="empty") in (0, None)


def test_native_reread_keeps_the_file_identity_and_the_parser_note(tmp_path, monkeypatch):
    import ast
    from daodan.core.languages import python_newer

    reader = languages.get_adapter("python")
    source = "def run(): pass"
    assert reader.retryable(["syntax error: fixture"])
    monkeypatch.setattr(python_newer, "reread", lambda root, files: {
        path: (ast.parse(text), "fixture") for path, text in files})
    result, note = reader.reread(tmp_path, {"main.py": source})["main.py"]
    assert reader.checked(result, str(tmp_path / "main.py")).notes[-1] == note == "fixture"
    assert result.functions[0].name == "run"


def test_ambiguous_duplicate_and_malformed_sources_never_publish_facts():
    from daodan.core.analysis_services import fact_sources

    source = SimpleNamespace(NAME="reader", VERSION="1", RANK="reader", run=lambda ctx: {"facts": []})
    with pytest.raises(ValueError, match="duplicate"):
        fact_sources(source, source)
    status, part, gaps = premap._run(source, None, None)
    assert part is None and status["state"] == "failed" and gaps[0]["kind"] == "source_failed"
    source.commands = lambda ctx: [{"tool": "native", "argv": []}]
    source.read = lambda *args: pytest.fail("read invalid results")
    with pytest.raises(TypeError, match="invalid fact source"):
        fact_sources(source)
    del source.run
    status, part, _ = premap._run(source, None, lambda cmds: pytest.fail("ran an invalid command"))
    assert part is None and status["state"] == "failed"
    source.commands = lambda ctx: [{"tool": "native", "argv": ["native"]}]
    for invalid in ([], [{}], [{"returncode": "0"}]):
        status, part, _ = premap._run(source, None, lambda cmds: invalid)
        assert part is None and status["state"] == "failed"


def test_stage_cannot_write_a_foreign_language_or_publish_it_twice():
    batch = analyzer_strategy.GraphBatch
    batch({"python": ()}, {}).check_languages(("python",))
    for invalid in (batch({"go": ()}, {}), batch({"python": ()}, {"python": ()}),
                    batch({}, {}, frozenset({"go"}))):
        with pytest.raises(ValueError, match="selected languages"):
            invalid.check_languages(("python",))


def test_a_malformed_plan_or_receipt_does_not_authorize_or_confirm_work(tmp_path):
    from daodan.core.analysis_services import check_apps, check_stages
    from daodan.core.preparation.base import plan_technology

    observer = SimpleNamespace(plan=lambda *args: {"runs": [{"root": "."}], "gaps": []})
    with pytest.raises(ValueError, match="runs"):
        dynamic.offered(observer, {})
    with pytest.raises(ValueError, match="outcome"):
        check_stages({"runs": [], "gaps": []}, 1)
    with pytest.raises(ValueError, match="exploration"):
        check_apps({"state": "ran", "kept": -1, "apps": [], "gaps": []})
    expert = SimpleNamespace(used=lambda _: True, plan=lambda *args: {"lines": "invalid"})
    with pytest.raises(TypeError, match="lines"):
        plan_technology("fixture", expert, tmp_path, {})


def test_commands_variant_uses_the_installed_evidence_and_answer_schemas():
    from daodan.core.delegated_tasks import module_commands

    task = module_commands.TASK
    variant = analysis.contracts()["tasks"]["commands"]["variants"]["module_commands"]
    assert variant == task.contract()
    for key in ("input", "output"):
        Draft202012Validator.check_schema(variant[key])
    given = {"modules": {"web": {"module": {"root": "web"}, "prefix": 0, "text": "web"}},
             "base": {"revision": None}, "ci_steps": [{"declared_in": "ci.yml"}], "services": [{"name": "db"}]}
    assert task.accepts(given)
    assert not task.accepts({**given, "services": [{"name": 1}]})


def test_every_stylesheet_parser_uses_the_same_runner_and_is_listed():
    from daodan.core.indexers import css
    from daodan.core.indexers.css_contracts import ItemParser

    for parser in css.ITEM_PARSERS:
        assert isinstance(parser, ItemParser)
        assert set(parser.SUFFIXES) <= set(css.READS)
        report = parser.index(lambda *args: pytest.fail("nothing to parse"), [])
        assert report["indexer"] is None
        assert report["components" if parser in css.COMPONENTS.values() else "sheets"] == {}
    engines = analysis.components()["link_calls"]["services"]
    assert next(item["parsers"] for item in engines if item["name"] == css.NAME) == list(css.PARSERS)


def test_new_dialect_and_component_aliases_are_routed_once(tmp_path, monkeypatch):
    from daodan.core.indexers import css
    from daodan.core.indexers.css_contracts import ParserRegistry

    calls = []

    def components(runner, items):
        calls.append([item["path"] for item in items])
        return {"indexer": None, "components": {item["key"]: {
            "blocks": [{"lang": "alt", "line": 1, "text": ".example {}"}], "classes": []} for item in items}}

    def sheets(runner, items):
        calls.append([item["key"] for item in items])
        return {"indexer": None, "sheets": {item["key"]: {"tree": []} for item in items}}

    component = SimpleNamespace(SCRIPT=tmp_path / "widget.js", SUFFIXES=(".widget", ".view"), index=components)
    sheet = SimpleNamespace(SCRIPT=tmp_path / "sheet.js", SUFFIXES=(".sheet", ".alt"), index=sheets)
    registry = ParserRegistry({"css": css.css_csstree, "sheet": sheet}, (component,))
    monkeypatch.setattr(css, "REGISTRY", registry)
    files = ["a.widget", "b.VIEW", "c.sheet", "d.alt"]
    assert registry.dialects["alt"] == "sheet"
    assert registry.stylesheets == (*css.css_csstree.SUFFIXES, ".sheet", ".alt")
    graph = css.run(tmp_path, lambda *args: pytest.fail("unexpected native call"), files)
    assert graph["files"] == {"snapshot": 4, "indexed": 4, "missing": []}
    assert calls == [["c.sheet", "d.alt"], ["a.widget", "b.VIEW"], ["a.widget#0", "b.VIEW#0"]]
    with pytest.raises(ValueError, match="duplicate"):
        ParserRegistry({"sheet": sheet}, (component, component))
    with pytest.raises(ValueError, match="extension"):
        ParserRegistry({"sheet": sheet}, (SimpleNamespace(SCRIPT=tmp_path / "other.js", SUFFIXES=(".alt",),
                                                          index=components),))


def test_native_parser_batches_preserve_duplicates_and_never_repeat_incomplete_work():
    from daodan.core.indexers import css

    def runner(*args):
        pytest.fail("batch request repeated")

    call = (css.css_sass.SCRIPT, {"items": []})
    runner.ask = lambda calls: [({"order": i}, {}) for i, _ in enumerate(calls)]
    run = css._batched_runner(runner, [call, call])
    assert [run(*call)[0]["order"] for _ in range(2)] == [0, 1]
    runner.ask = lambda calls: [(None, {})]
    with pytest.raises(ValueError):
        css._batched_runner(runner, [call, call])


def test_server_calls_are_routed_to_one_control_observer_per_runtime():
    from daodan.core.analysis_services import control_observers
    from daodan.core.dynamic import javascript, python

    registered = control_observers(dynamic.observers())
    assert registered["node"] is javascript and registered["python"] is python
    with pytest.raises(ValueError, match="duplicate control recorder"):
        control_observers([javascript, javascript])
