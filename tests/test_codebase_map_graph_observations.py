"""The same dynamic destinations and evidence in the store, flows, graph packet and UI."""
import hashlib
import json
import sys
from pathlib import Path

import pytest


from daodan.core import app_view
from daodan.core import code_graph
from daodan.core import dynamic
from daodan.core import edge_store
from daodan.core import edge_view
from daodan.core import engine_pass
from daodan.core import entry_points
from daodan.core import flow_paths
from daodan.core import flows
from daodan.core import module_derive
from daodan.core import modules
from daodan.core import node_model
from daodan.core import premap
from daodan.core import snapshot
from daodan.core import source_reader
from daodan.core import system_brief
from daodan.core import visual
from daodan.core.snapshot_store import STORAGE_VERSION
from test_codebase_map_container_runner import manifest_of
from test_codebase_map_dynamic import observer
from test_codebase_map_edge_view import end, outside, write_answers
from test_codebase_map_manifest_entries import noir_route


def test_polymorphic_call_keeps_its_observed_ends_in_both_directions(tmp_path):
    root = tmp_path / "src"
    root.mkdir()
    (root / "dispatch.py").write_text("def dispatch(fn): return fn()\n", encoding="utf-8")
    (root / "handlers.py").write_text("def first(): pass\ndef second(): pass\n", encoding="utf-8")
    manifest = tmp_path / "run" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    premap.write(manifest)
    resolver = "test-recorder@1"
    with code_graph.Snapshot(manifest) as snap:
        (ident, file, caller, line, col), = snap.connection.execute(
            "SELECT id,file,caller,l0,c0 FROM sem_references WHERE kind='call'").fetchall()
        place = dict(reference_id=ident, file=file, language="python", kind="call", l0=line, c0=col)
        hole = {**place, "class": "no-occurrence", "resolver": "scip-python", "reason": "missing occurrence"}
        sites = code_graph._sites(snap, "python")
        base = edge_store.language_coverage(sites, [], [hole])
        out = edge_store.default_edge_store(manifest)
        binding = edge_store.store_binding(snap.store, manifest, snap.store.metadata["parser_fingerprint"],
                                           {"python": {"engine": "scip-python", "state": "fresh", "coverage": base}}, {})
        edge_store.write_edge_store(out, [], binding, [hole])
        targets = dict(snap.connection.execute("SELECT name,id FROM sem_declarations WHERE file='handlers.py'"))
        counts = [("first", "observed"), ("second", "observed")]
        rows = [{**place, "caller": caller, "verdict": "project-callable", "symbol": targets[name],
                 "target_id": targets[name], "resolver": resolver, "confidence": confidence, "payload": {}}
                for name, confidence in counts]
        code_graph.write_observed(snap, out, "python", rows, {"resolver": resolver})
        expected = {(targets[name], confidence) for name, confidence in counts}
        owners = {"dispatch.py": ["sender"], "handlers.py": ["receivers"]}
        calls = module_derive._call_edges(snap.store, {}, owners)
        assert sorted(c["callee"] for c in calls) == ["handlers.py::first", "handlers.py::second"]
        for seed in ("dispatch.py", "handlers.py"):
            call, = source_reader.graph_packet(snap.store, [seed], 1, 30)["calls"]
            assert {(end["target_id"], end["confidence"]) for end in edge_view.call_ends(call)} == expected
            assert call["target_id"] is None  # The call has no single exclusive destination.
    links = flows.link_facts(manifest, [])
    assert system_brief.brief(manifest, [])["steps"]["dinamico"]
    physical = flows.trace(links, "dispatch.py::dispatch", "from")
    assert {(edge["to"], edge["origin"], edge["confidence"], edge["resolver"]) for edge in physical["edges"]} == {
        (f"handlers.py::{name}", "osservato", confidence, resolver) for name, confidence in counts}
    logical = flows.at_level(physical, "moduli", {"dispatch.py": "sender", "handlers.py": "handlers"})
    assert {(edge["confidence"], edge["links"]) for edge in logical["edges"]} == {("observed", 2)}
    relations = {}
    for end in edge_view.call_ends(call):
        visual._call(relations, "file:dispatch.py", "file:handlers.py", {**call, **end})
    app_edges = app_view._edges(list(relations.values()), {"file:dispatch.py", "file:handlers.py"}, {})
    assert {(edge["status"], edge["counts"]["calls"]) for edge in app_edges} == {("observed", 2)}
    assert all(site["resolver"] == resolver for edge in app_edges for site in edge["evidence"])


def test_unread_intervals_and_missing_language_lower_coverage(tmp_path):
    files = {"snapshot": 1, "indexed": 1, "missing": [], "unread": [{"path": "ui.ts", "lines": [[1, 4]]}]}
    assert edge_store.language_coverage([], [], [], files)["state"] == "lower-bound"
    root = tmp_path / "project"
    root.mkdir()
    (root / "ui.ts").write_text("export const answer = 42;\n", encoding="utf-8")
    (root / "logic.py").write_text("answer = 42\n", encoding="utf-8")
    manifest = tmp_path / "run" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    with code_graph.Snapshot(manifest) as snap:
        binding = edge_store.store_binding(snap.store, manifest, snap.store.metadata["parser_fingerprint"],
            {"python": {"engine": "scip-python", "state": "fresh", "coverage": {"state": "complete"}}}, {})
        edge_store.write_edge_store(edge_store.default_edge_store(manifest), [], binding, [])
        view = edge_view.load_edge_view(snap.store)
        assert view["coverage"]["status"] == "lower-bound"
        assert "no engine coverage for typescript" in view["gaps"]


def test_links_reject_old_cache_and_follow_the_engine_wal_and_module_inputs(tmp_path, monkeypatch):
    root = tmp_path / "project"
    root.mkdir()
    (root / "app.py").write_text("answer = 42\n", encoding="utf-8")
    manifest = tmp_path / "run" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    with code_graph.Snapshot(manifest) as snap:
        binding = edge_store.store_binding(snap.store, manifest, snap.store.metadata["parser_fingerprint"], {}, {})
        edges = edge_store.default_edge_store(manifest)
        edge_store.write_edge_store(edges, [], binding, [])
    path = manifest.with_name("flow-links.json")
    old = ["daodan/flow-links/v2", "[]", str(manifest.stat().st_mtime_ns), str(edges.stat().st_mtime_ns)]
    old_key = hashlib.sha256("\0".join(old).encode()).hexdigest()
    path.write_text(json.dumps({"key": old_key, "links": {"generation": 0}}), encoding="utf-8")
    generations = []
    def count(*args, **kwargs):
        generations.append(len(generations) + 1)
        return {"generation": generations[-1]}
    monkeypatch.setattr(flows, "link_facts", count)
    assert flows.cached_links(manifest, []) == {"generation": 1}
    assert flows.cached_links(manifest, []) == {"generation": 1}
    monkeypatch.setattr(engine_pass, "adapter_fingerprint", lambda name: f"new-{name}")
    assert flows.cached_links(manifest, []) == {"generation": 2}
    edges.with_name(edges.name + "-wal").write_bytes(b"synthetic WAL stamp")
    assert flows.cached_links(manifest, []) == {"generation": 3}
    modules.write_ledger(manifest, [], replace=True)
    assert flows.cached_links(manifest, []) == {"generation": 4}
    assert flows.cached_links(manifest, []) == {"generation": 4}
    monkeypatch.setattr(flows, "_links_reader_digest", lambda: "next-reader")
    assert flows.cached_links(manifest, []) == {"generation": 5}


def test_the_start_of_an_app_and_the_tests_are_two_runs_that_never_erase_each_other(tmp_path):
    """`write_observed` with `run`: the rows of an app's start (`edge_store.RUNS`) replace only the rows of that run,
    and the tests' rows only theirs, so the two, each run again on its own, both stay; their facts too."""
    root = tmp_path / "src"
    root.mkdir()
    (root / "dispatch.py").write_text("def dispatch(fn): return fn()\n", encoding="utf-8")
    (root / "handlers.py").write_text("def first(): pass\ndef second(): pass\n", encoding="utf-8")
    manifest = tmp_path / "run" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    with code_graph.Snapshot(manifest) as snap:
        (ident, file, caller, line, col), = snap.connection.execute(
            "SELECT id,file,caller,l0,c0 FROM sem_references WHERE kind='call'").fetchall()
        place = dict(reference_id=ident, file=file, language="python", kind="call", l0=line, c0=col, caller=caller)
        out = edge_store.default_edge_store(manifest)
        binding = edge_store.store_binding(snap.store, manifest, snap.store.metadata["parser_fingerprint"], {
            "python": {"engine": "scip-python", "state": "fresh",
                       "coverage": edge_store.language_coverage(code_graph._sites(snap, "python"), [], [])}}, {})
        edge_store.write_edge_store(out, [], binding, [])
        targets = dict(snap.connection.execute("SELECT name,id FROM sem_declarations WHERE file='handlers.py'"))

        def row(name):
            return {**place, "verdict": "project-callable", "symbol": targets[name], "target_id": targets[name],
                    "resolver": "rec@1", "confidence": edge_store.OBSERVED, "payload": {"chain": []}}

        def observed():
            edges, binding, _ = edge_store.read_edge_store(out, snap.store)
            ends = {(edge["target_id"], (edge["payload"] or {}).get("run")) for edge in edges}
            return ends, binding["languages"]["python"]["coverage"][edge_store.OBSERVED]

        code_graph.write_observed(snap, out, "python", [row("first")], {"resolver": "rec@1", "tests": ["t"]})
        code_graph.write_observed(snap, out, "python", [row("first"), row("second")], {"resolver": "rec@1", "joined": 1},
                                  run="app")
        ends, facts = observed()
        assert ends == {(targets["first"], None), (targets["first"], "app"), (targets["second"], "app")}
        assert facts["tests"] == ["t"] and facts["app"] == {"resolver": "rec@1", "joined": 1}
        assert facts["edges"] == 2 and facts["by_run"] == {"app": 2, "tests": 1}  # an end both runs saw is one edge
        code_graph.write_observed(snap, out, "python", [], {"resolver": "rec@1", "tests": []})  # the tests, again
        ends, facts = observed()
        assert ends == {(targets["first"], "app"), (targets["second"], "app")} and facts["tests"] == []
        assert facts["app"]["joined"] == 1 and facts["by_run"] == {"app": 2}
        code_graph.write_observed(snap, out, "python", [], {"resolver": "rec@1", "joined": 0}, run="app")
        ends, facts = observed()
        assert ends == set() and "by_run" not in facts and facts["edges"] == 0  # no count of a run kept
        with pytest.raises(ValueError, match="unknown run"):
            code_graph.write_observed(snap, out, "python", [], {}, run="other")


def test_a_proven_call_a_test_executed_keeps_its_link_and_gains_an_observed_one(tmp_path):
    """Which statically proven calls a run executed reaches both map answers: the graph packet's call keeps its
    proven target and lists the run's end in `observations`, the trace gives a second link `osservato` at the same
    site, and the files whose calls no run executed are in the coverage the packet carries (`files.not_executed`).
    A proven call in such a file has no observed end."""
    root = tmp_path / "src"
    root.mkdir()
    (root / "main.py").write_text("from handlers import first\ndef main(): first()\n", encoding="utf-8")
    (root / "other.py").write_text("from handlers import first\ndef other(): first()\n", encoding="utf-8")
    (root / "handlers.py").write_text("def first(): pass\n", encoding="utf-8")
    manifest = tmp_path / "run" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    with code_graph.Snapshot(manifest) as snap:
        refs = {row[1]: row for row in snap.connection.execute(
            "SELECT id,file,caller,l0,c0,target_id FROM sem_references WHERE kind='call'")}
        ident, file, caller, line, col, target = refs["main.py"]
        assert refs["other.py"][5] == target  # both calls are proven before any run
        proven = dict(reference_id=ident, file=file, language="python", kind="call", l0=line, c0=col, caller=caller,
                      verdict="project-callable", symbol=target, target_id=target, resolver="scip-python",
                      confidence="confirmed", payload={"chain": []})
        out = edge_store.default_edge_store(manifest)
        binding = edge_store.store_binding(snap.store, manifest, snap.store.metadata["parser_fingerprint"], {
            "python": {"engine": "scip-python", "state": "fresh",
                       "coverage": edge_store.language_coverage(code_graph._sites(snap, "python"), [proven], [])}}, {})
        edge_store.write_edge_store(out, [proven], binding, [])
        executed = {**proven, "resolver": "rec@1", "confidence": edge_store.OBSERVED}
        code_graph.write_observed(snap, out, "python", [executed], {
            "resolver": "rec@1", "agree": 1, "files": {"executed": 1, "not_executed": ["other.py"]}})
        packet = source_reader.graph_packet(snap.store, ["main.py", "other.py"], 1, 30)
    calls = {call["file"]: call for call in packet["calls"]}
    assert (calls["main.py"]["target_id"], calls["main.py"]["confidence"]) == (target, "confirmed")
    assert calls["main.py"]["observations"] == [{"target_id": target, "confidence": "observed", "resolver": "rec@1"}]
    assert calls["other.py"]["target_id"] == target and "observations" not in calls["other.py"]
    seen = packet["edge_view"]["coverage"]["languages"]["python"][edge_store.OBSERVED]
    assert seen["files"] == {"executed": 1, "not_executed": ["other.py"]}
    links = flows.link_facts(manifest, [])
    assert {(edge["origin"], edge.get("confidence"), edge["site"])
            for edge in flows.trace(links, "main.py::main", "from")["edges"]} == {
        ("diretto", None, "main.py:2"), ("osservato", "observed", "main.py:2")}
    assert [edge["origin"] for edge in flows.trace(links, "other.py::other", "from")["edges"]] == ["diretto"]


# One call of each kind: a contract with two implementations, a name two methods answer, a callable value, a proven
# call, a call a link rule reads as a write, and a proven call a run contradicts.
NOTIFY = {
    "contracts.py": "from typing import Protocol\n\nclass Sender(Protocol):\n    def send(self, text): ...\n",
    "channels.py": ("from ledger import bill\n\nclass Mail:\n    def send(self, text): pass\n\n"
                    "class Sms:\n    def send(self, text):\n        bill(text)\n"),
    "ledger.py": "def audit(text): pass\ndef bill(text): pass\ndef record(text): pass\ndef save(key): pass\n",
    "app.py": ("from ledger import audit, record, save\n\n@command('notify')\ndef notify(sender, channel, hook):\n"
               "    sender.send('a')\n    channel.send('b')\n    hook('c')\n    record('d')\n    save('orders')\n"
               "    audit('e')\n"),
}
NOTIFY_RULES = [{"link": "ingresso", "written": "command", "entry": "comando", "decorates": True},
                {"link": "scrive", "callee": "ledger.py::save", "store": "db", "key": "arg0"}]
MAIL, SMS = "channels.py::Mail.send", "channels.py::Sms.send"


@pytest.fixture
def notify(tmp_path, monkeypatch):
    """The snapshot of `NOTIFY` with a static analyzer's answers, and a function that joins a run's: the first
    implementation at line 5, nothing at line 6, `record` at the others."""
    monkeypatch.setattr(engine_pass, "superseded_languages", lambda *args, **kwargs: set())  # the hand-written answers
    root = tmp_path / "src"
    root.mkdir()
    for rel, text in NOTIFY.items():
        (root / rel).write_text(text, encoding="utf-8")
    manifest = tmp_path / "run" / "snapshot" / "manifest.sqlite"
    manifest.parent.mkdir(parents=True)
    snapshot.read_project(root, manifest)
    premap.write(manifest)
    out = edge_store.default_edge_store(manifest)
    first, second = ("channels.py", "send", 4), ("channels.py", "send", 7)
    write_answers(manifest, out, {
        ("app.py", 5): [end("contracts.py", "send", 4), end(*first, "implementation"), end(*second, "implementation")],
        ("app.py", 6): [end(*first, uncertain="ambiguous-target"), end(*second, uncertain="ambiguous-target")],
        ("app.py", 8): [end("ledger.py", "record", 3)], ("app.py", 9): [end("ledger.py", "save", 4)],
        ("app.py", 10): [end("ledger.py", "audit", 1)]}, languages=("python",))

    def run():
        ledger = ("ledger.py", "record", 3)
        lines = NOTIFY["app.py"].splitlines()
        sites = [{"file": "app.py", "line": line - 1, "column": lines[line - 1].index(name + "("), "name": name,
                  "role": "call", "callees": [{"kind": "project", "file": file, "name": callee, "line": at - 1}]}
                 for line, name, (file, callee, at) in ((5, "send", first), (7, "hook", ledger), (8, "record", ledger),
                                                        (10, "audit", ledger))]
        with code_graph.Snapshot(manifest) as snap:
            static, _, _ = edge_store.read_edge_store(out, snap.store)
            rows, facts = dynamic.join(snap, "python", sites, static, observer)
            code_graph.write_observed(snap, out, "python", rows, {"resolver": "recorder", **facts})
        return facts
    return manifest, run


def undecided(links):
    return {gap["site"]: gap for gap in links["undecided"]}


def test_every_link_of_a_small_graph_names_its_source_and_its_state(notify):
    manifest, run = notify
    assert run()["conflicts"]["count"] == 1
    links = flows.link_facts(manifest, NOTIFY_RULES)
    found = {(edge["site"].rpartition(":")[2], edge["to"], edge["origin"], node_model.step_status(edge),
              *edge_view.generators(edge), *(("conflict",) if edge.get("conflict") else ()))
             for edge in links["edges"] if edge["from"] == "app.py::notify"}
    assert found == {
        ("5", "contracts.py::Sender.send", "diretto", "confirmed", "analysis"),  # the declaration, never the body that runs
        ("5", MAIL, "osservato", "observed", "run"),
        ("7", "ledger.py::record", "osservato", "observed", "run"),  # no static answer: a run alone names the value called
        ("8", "ledger.py::record", "diretto", "confirmed", "analysis"),
        ("8", "ledger.py::record", "osservato", "observed", "run"),
        ("9", "ledger.py::save", "diretto", "confirmed", "analysis"),
        ("9", "store:db/orders", "dedotto", "confirmed", "model"),  # a rule proposed where to look
        ("10", "ledger.py::audit", "diretto", "confirmed", "analysis", "conflict"),  # both sources of a divergence
        ("10", "ledger.py::record", "osservato", "observed", "run", "conflict")}
    (manifest.parent.parent / "state.json").write_text(json.dumps({"snapshot": {
        "format": "sqlite", "storage_version": STORAGE_VERSION, "path": "snapshot/manifest.sqlite"}}), encoding="utf-8")
    manifest.with_name("flow-rules.json").write_text(
        json.dumps({"schema": flows.RULES_SCHEMA, "rules": NOTIFY_RULES}), encoding="utf-8")
    envelope = visual.build_envelope(manifest.parent.parent)
    visual.validate_envelope(envelope)
    assert all(item["status"] in node_model.STATUSES and item["generators"] for item in envelope["relations"])
    [flow] = envelope["flows"]
    assert {(step["site"].rpartition(":")[2], step["target"].partition(":")[2], step["origin"], *step["generators"])
            for step in flow["steps"] if step["source"] == "symbol:app.py::notify"} == {
        (site, to.removeprefix("store:"), origin, generator) for site, to, origin, _, generator, *_ in found}
    assert not flow["complete"]
    assert {gap["site"]: (gap["kind"], gap["candidates"], gap["confidence"], gap["resolver"], gap["generators"])
            for gap in flow["gaps"] if gap.get("candidates")} == {
        site: ("unproved_destination", [MAIL, SMS], "uncertain", "stub@1.0", ["analysis"]) for site in ("app.py:5", "app.py:6")}
    assert not [gap for gap in envelope["gaps"] if gap.get("candidates")]  # a path's evidence, not the project's list


def test_a_call_the_analyzer_leaves_open_stays_a_candidate_after_a_run_saw_one_destination(notify):
    manifest, run = notify
    before = undecided(flows.link_facts(manifest, []))
    assert {site: gap["candidates"] for site, gap in before.items()} == {"app.py:5": [MAIL, SMS], "app.py:6": [MAIL, SMS]}
    assert [before[site]["reason"] for site in ("app.py:5", "app.py:6")] == [
        "call to send: undecided destination, partial-index", "call to send: undecided destination, ambiguous-target"]
    assert not flows.trace(flows.link_facts(manifest, []), "app.py::notify", "from")["complete"]
    run()
    links = flows.link_facts(manifest, [])
    assert undecided(links) == before  # what a run saw is a link of its own: the static answer is as it was
    trace = flows.trace(links, "app.py::notify", "from")
    assert MAIL in trace["nodes"] and not {SMS, "ledger.py::bill"} & set(trace["nodes"])  # no run took that path
    assert {gap["site"] for gap in trace["gaps"] if gap.get("candidates")} == {"app.py:5", "app.py:6"}
    costs = {(edge["from"], edge["to"]): edge["uncertain_steps"] for edge in flows.investigate(links, "app.py::notify")["edges"]
             if edge["to"] in (SMS, "ledger.py::bill")}
    assert costs == {("app.py::notify", SMS): 1, (SMS, "ledger.py::bill"): 1}
    [card] = flow_paths.page(manifest, NOTIFY_RULES)["cards"]  # the numbered path of the command
    assert {step["site"] for step in flow_paths.page(manifest, NOTIFY_RULES, card_id=card["card_id"])["steps"]
            if step["end"] == "lacuna" and "undecided destination" in step["reason"]} == {"app.py:5", "app.py:6"}


def test_a_contract_with_no_known_body_ends_a_trace_as_an_open_destination(notify):
    manifest, _ = notify
    write_answers(manifest, edge_store.default_edge_store(manifest), {
        ("app.py", 5): [end("contracts.py", "send", 4)], ("app.py", 8): [end("ledger.py", "record", 3)]}, languages=("python",))
    links = flows.link_facts(manifest, [])
    [gap] = links["undecided"]
    assert gap["site"] == "app.py:5" and "candidates" not in gap
    trace = flows.trace(links, "app.py::notify", "from")
    assert "contracts.py::Sender.send" in trace["nodes"] and trace["gaps"] == [gap] and not trace["complete"]


def answered(tmp_path, monkeypatch, sources, answers=None, *, language="python", **options):
    """The snapshot of `sources`, with an analyzer's hand-written `answers` or, without them, the lexical resolver alone."""
    monkeypatch.setattr(engine_pass, "superseded_languages", lambda *args, **kwargs: set())
    _, manifest = manifest_of(tmp_path, sources)
    if answers is not None:
        write_answers(manifest, edge_store.default_edge_store(manifest), answers, languages=(language,), **options)
    return manifest


JOBS = "from vendor import Job\n\nclass A(Job):\n    def run(self): pass\n\nclass B(Job):\n    def run(self): pass\n"
RUN_A, RUN_B = end("jobs.py", "run", 4, "implementation"), end("jobs.py", "run", 7, "implementation")


@pytest.mark.parametrize("known, candidates, reason", [
    ([RUN_A], ["jobs.py::A.run"], "external-alternative"),
    ([RUN_A, RUN_B], ["jobs.py::A.run", "jobs.py::B.run"], "several-targets")])
def test_a_contract_of_a_package_keeps_its_project_implementations_as_candidates(
        tmp_path, monkeypatch, known, candidates, reason):
    """The body that runs can be the package's own: one project implementation is a candidate, no proved end."""
    manifest = answered(tmp_path, monkeypatch, {
        "app.py": "from vendor import Job\n\ndef go(job: Job):\n    job.run()\n", "jobs.py": JOBS},
        {("app.py", 4): [outside("vendor"), *known]})
    links = flows.link_facts(manifest, [])
    [gap] = links["undecided"]
    assert (gap["site"], gap["candidates"], gap["resolver"]) == ("app.py:4", candidates, "stub@1.0")
    assert gap["reason"] == f"call to run: undecided destination, {reason}"
    trace = flows.trace(links, "app.py::go", "from")
    assert not trace["edges"] and not trace["complete"]


STEPS = "interface Steps {\n  void step();\n  default void run() {\n    step();\n  }\n}\n"


@pytest.mark.parametrize("answers, resolver", [
    (None, "builtin-lexical"), ({("Steps.java", 4): [end("Steps.java", "step", 2)]}, "stub@1.0")])
def test_a_call_of_a_contract_is_open_also_where_only_the_lexical_resolver_read_it(tmp_path, monkeypatch, answers, resolver):
    links = flows.link_facts(answered(tmp_path, monkeypatch, {"Steps.java": STEPS}, answers, language="java"), [])
    [gap] = links["undecided"]
    assert (gap["site"], gap["resolver"]) == ("Steps.java:4", resolver)  # the analyzer's name where the two agree
    assert gap["reason"] == "call to step: undecided destination, declaration-only"
    trace = flows.trace(links, "Steps.java::Steps.run", "from")
    assert [edge["to"] for edge in trace["edges"]] == ["Steps.java::Steps.step"] and not trace["complete"]


ECHO = """import asyncio
from abc import ABC, abstractmethod
from typing import Protocol

class Echo(asyncio.Protocol):
    def data_received(self, data):
        return self.reply(data)
    def reply(self, data):
        return data

class Registry(ABC):
    @classmethod
    def make(cls):
        return cls
    @abstractmethod
    def put(self):
        return 0

class Greeter(Protocol):
    def hello(self):
        return "hello"

def serve(greeter):
    Echo()
    Registry()
    Registry.make()
    greeter.hello()
"""
ENUM = "enum Msg {\n    Text(String),\n    Quit,\n}\n\nfn make(text: String) -> Msg {\n    Msg::Text(text)\n}\n"


@pytest.mark.parametrize("language, sources, answers, start, ends", [
    ("python", {"echo.py": ECHO}, None, "echo.py::serve", ["echo.py::Echo", "echo.py::Registry"]),
    ("python", {"echo.py": ECHO}, {
        ("echo.py", 7): [end("echo.py", "reply", 8)], ("echo.py", 24): [end("echo.py", "Echo", 5)],
        ("echo.py", 25): [end("echo.py", "Registry", 11)], ("echo.py", 26): [end("echo.py", "make", 13)],
        ("echo.py", 27): [end("echo.py", "hello", 20)]},
     "echo.py::serve", ["echo.py::Echo", "echo.py::Registry", "echo.py::Registry.make", "echo.py::Greeter.hello"]),
    ("rust", {"src/lib.rs": ENUM}, {("src/lib.rs", 7): [end("src/lib.rs", "Text", 2)]},
     "src/lib.rs::make", ["src/lib.rs::Msg::Text"])], ids=["lexical", "analyzer", "rust-variant"])
def test_a_call_that_builds_a_class_or_a_variant_or_reaches_a_body_is_not_open(
        tmp_path, monkeypatch, language, sources, answers, start, ends):
    links = flows.link_facts(answered(tmp_path, monkeypatch, sources, answers, language=language), [])
    assert links["undecided"] == []
    trace = flows.trace(links, start, "from")
    assert sorted(edge["to"] for edge in trace["edges"]) == sorted(ends)
    if answers is not None:  # the lexical resolver alone leaves the untyped receiver out
        assert trace["complete"]


def test_a_method_without_behaviour_in_a_protocol_or_an_abstract_method_stays_a_contract(tmp_path, monkeypatch):
    sources = {"echo.py": ECHO, "ports.py": SENDER, "app.py": "def go(port, registry):\n    port.send()\n    registry.put()\n"}
    links = flows.link_facts(answered(tmp_path, monkeypatch, sources, {
        ("app.py", 2): [end("ports.py", "send", 4)], ("app.py", 3): [end("echo.py", "put", 16)]}), [])
    assert [gap["site"] for gap in links["undecided"]] == ["app.py:2", "app.py:3"]


SENDER = "from typing import Protocol\n\nclass Sender(Protocol):\n    def send(self): ...\n    def close(self): ...\n"


def test_two_open_calls_on_one_line_stay_two(tmp_path, monkeypatch):
    impl = "class Mail:\n    def send(self): pass\n    def close(self): pass\n"
    files = {"ports.py": SENDER, "mail.py": impl, "app.py": "def go(port):\n    port.send(); port.close()\n"}
    contract = {("app.py", 2, name): [end("ports.py", name, line)] for name, line in (("send", 4), ("close", 5))}
    links = flows.link_facts(answered(tmp_path / "bodyless", monkeypatch, files, contract), [])
    assert [gap["reason"].partition(":")[0] for gap in links["undecided"]] == ["call to close", "call to send"]
    alone = {("app.py", 2, name): [end("mail.py", name, line, "implementation")] for name, line in (("send", 2), ("close", 3))}
    unread = {"snapshot": 3, "indexed": 3, "missing": [], "unread": [{"path": "mail.py", "lines": [[1, 1]]}]}
    links = flows.link_facts(answered(tmp_path / "partial", monkeypatch, files, alone, files=unread), [])
    assert [(gap["candidates"], gap["reason"].rpartition(", ")[2]) for gap in links["undecided"]] == [
        (["mail.py::Mail.close"], "partial-index"), (["mail.py::Mail.send"], "partial-index")]


def test_a_write_below_an_open_call_names_the_call_that_stops_its_path(tmp_path, monkeypatch):
    files = {"ports.py": SENDER, "db.py": "def save(key): pass\n", "app.py": "@command('go')\ndef go(port):\n    port.send()\n",
             "impl.py": ("from db import save\n\nclass Sql:\n    def send(self):\n        keep()\n\n"
                         "class Mem:\n    def send(self): pass\n\ndef keep(port=None):\n    save('orders')\n    port.close()\n\n"
                         "class Log:\n    def close(self):\n        save('log')\n\n"
                         "class Off:\n    def close(self): pass\n")}
    manifest = answered(tmp_path, monkeypatch, files, {
        ("app.py", 3): [end("ports.py", "send", 4), end("impl.py", "send", 4, "implementation"),
                        end("impl.py", "send", 8, "implementation")],
        ("impl.py", 5): [end("impl.py", "keep", 10)], ("impl.py", 11): [end("db.py", "save", 1)],
        ("impl.py", 12): [end("ports.py", "close", 5), end("impl.py", "close", 15, "implementation"),
                          end("impl.py", "close", 19, "implementation")],  # a second open call, below the first
        ("impl.py", 16): [end("db.py", "save", 1)]})
    effects = flow_paths.orphan_effects(manifest, [
        {"link": "ingresso", "written": "command", "entry": "comando", "decorates": True},
        {"link": "scrive", "callee": "db.py::save", "store": "db", "key": "arg0"}])["effects"]
    assert {effect["writer"]: effect.get("stopped_at") for effect in effects} == {
        "impl.py::keep": "app.py:3", "impl.py::Log.close": "app.py:3"}
    assert all(effect["reason"].startswith("call to send: undecided destination") for effect in effects)


def test_an_answer_only_the_runs_give_leaves_no_static_alternative(notify):
    """Two ends of a call no analyzer answers are two observed links: nothing is hidden, and no candidate is invented."""
    manifest, _ = notify
    out = edge_store.default_edge_store(manifest)
    with code_graph.Snapshot(manifest) as snap:
        (ident, line, col, caller), = snap.connection.execute(
            "SELECT id,l0,c0,caller FROM sem_references WHERE file='app.py' AND last_name='hook' AND kind='call'")
        targets = [identity for identity, in snap.connection.execute(
            "SELECT id FROM sem_declarations WHERE file='ledger.py' AND name IN ('audit','bill')")]
        code_graph.write_observed(snap, out, "python", [
            {"reference_id": ident, "file": "app.py", "language": "python", "kind": "call", "l0": line, "c0": col,
             "caller": caller, "verdict": "project-callable", "symbol": target, "target_id": target, "resolver": "rec@1",
             "confidence": edge_store.OBSERVED, "payload": {"chain": []}} for target in targets], {"resolver": "rec@1"})
    links = flows.link_facts(manifest, [])
    assert {edge["to"] for edge in links["edges"] if edge["site"] == "app.py:7"} == {"ledger.py::audit", "ledger.py::bill"}
    assert "app.py:7" not in undecided(links)


def test_two_modules_with_the_same_route_and_handler_name_stay_two_entries_and_a_call_of_either_a_candidate(tmp_path):
    """`GET /health` of two services: each entry keeps the calls of its own module, and the client reaches neither."""
    service = "from {0}.db import ping\n\ndef health():\n    ping()\n"
    files = {**{f"{name}/api.py": service.format(name) for name in ("billing", "shipping")},
             **{f"{name}/db.py": "def ping(): pass\n" for name in ("billing", "shipping")},
             "web/client.ts": "declare function apiGet(url: string): void;\nexport function check() { apiGet('/health'); }\n"}
    _, manifest = manifest_of(tmp_path, files)
    premap.write(manifest)
    routes = json.dumps({"endpoints": [noir_route("/health", "GET", f"{name}/api.py", "health", 3)
                                       for name in ("billing", "shipping")]})
    entry_points.write(manifest, sources=(entry_points.noir,), runner=lambda commands: [
        {"root": "/work", "returncode": 0, "stdout": routes, "stderr": ""} for _ in commands])
    links = flows.link_facts(manifest, [{"written": "apiGet", "in": ["web"], "link": "rotta",
                                         "route": {"service": "api", "method": "GET", "path": "arg0"}}])
    assert [entry["symbol"] for entry in links["entries"]] == ["billing/api.py::health", "shipping/api.py::health"]
    for name, other in (("billing", "shipping"), ("shipping", "billing")):
        nodes = flows.trace(links, f"{name}/api.py::health", "from")["nodes"]
        assert f"{name}/db.py::ping" in nodes and not [node for node in nodes if node.startswith(other)]
    call = flows.trace(links, "web/client.ts::check", "from")
    assert not [edge for edge in call["edges"] if edge.get("route")] and not call["complete"]
    assert [gap["candidates"] for gap in call["gaps"]] == [["billing/api.py::health", "shipping/api.py::health"]]
