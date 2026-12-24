"""Tests for the shared verified lexical + Jedi edge view (P1)."""
from __future__ import annotations

import contextlib
import hashlib
import importlib
import io
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from daodan.core import resolve_edges
from daodan.core import snapshot
from daodan.core.snapshot_store import open_snapshot
from edge_view_helpers import IMPLEMENTATION_SOURCES, end, outside, write_answers  # noqa: F401


class EdgeViewTests(unittest.TestCase):
    SOURCES = {
        "app/contracts.py": (
            "from typing import Protocol\n"
            "from abc import ABC, abstractmethod\n\n"
            "class RunnerProtocol(Protocol):\n"
            "    def run(self) -> int:\n"
            "        ...\n\n"
            "class AbstractRunner(ABC):\n"
            "    @abstractmethod\n"
            "    def execute(self) -> int:\n"
            "        raise NotImplementedError\n"
        ),
        "app/tool.py": (
            "class ConcreteRunner:\n"
            "    def run(self) -> int:\n"
            "        return 1\n\n"
            "def helper_fn() -> int:\n"
            "    return 2\n"
        ),
        "app/use.py": (
            "from app.tool import helper_fn\n\n"
            "def call_all(proto_runner, abs_runner, concrete_runner, mystery):\n"
            "    a = helper_fn()\n"
            "    b = proto_runner.run()\n"
            "    c = abs_runner.execute()\n"
            "    d = concrete_runner.run()\n"
            # Named after a project method, so the engine is asked and answers ambiguously.
            "    e = mystery.run()\n"
            "    return a + b + c + d + e\n"
        ),
    }

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve() / "proj"
        self.root.mkdir()
        for rel, text in self.SOURCES.items():
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.manifest = self.root.parent / "manifest.sqlite"
        snapshot.read_project(self.root, self.manifest)
        self.edges = self.root.parent / "engine-edges.sqlite"

    def test_load_edge_view_merges_lexical_and_confirmed_engine_edges_and_distinguishes_target_kinds(self):
        from daodan.core import edge_view

        manifest_digest_before = hashlib.sha256(self.manifest.read_bytes()).hexdigest()
        write_answers(self.manifest, self.edges, {
            ("app/use.py", 5): [end("app/contracts.py", "run", 5)],
            ("app/use.py", 6): [end("app/contracts.py", "execute", 10)],
            ("app/use.py", 7): [end("app/tool.py", "run", 2)],
            # Two ends a refine could not decide between: one uncertain answer.
            ("app/use.py", 8): [end("app/tool.py", "run", 2, uncertain="ambiguous-target"),
                                end("app/tool.py", "helper_fn", 5, uncertain="ambiguous-target")],
        })

        with open_snapshot(self.manifest) as store:
            view = edge_view.load_edge_view(store, engine_store=self.edges)

        self.assertEqual(view["schema"], edge_view.EDGE_VIEW_SCHEMA)
        self.assertEqual(view["version"], edge_view.EDGE_VIEW_VERSION)
        # The reads and the calls no engine answered are holes: a lower bound.
        self.assertEqual(view["coverage"]["status"], "lower-bound")
        python = view["coverage"]["languages"]["python"]
        # The three certain edges and the uncertain one.
        self.assertEqual((python["answered"].get("project-callable"), python["uncertain"]), (4, 1))
        self.assertEqual(view["profile"]["engine"], "stub@1.0")
        self.assertEqual(view["conflicts"], [])

        by_line = {ref["span"][0]: ref for ref in view["references"] if ref["file"] == "app/use.py"}
        # Line 4: lexical call to helper_fn()
        self.assertEqual(by_line[4]["resolution"], "resolved")
        self.assertEqual(by_line[4]["resolver"], "builtin-lexical")
        self.assertEqual(by_line[4]["target_kind"], "concrete")

        # Line 5: protocol method target
        self.assertEqual(by_line[5]["resolution"], "resolved")
        self.assertEqual(by_line[5]["resolver"], "stub@1.0")
        self.assertEqual(by_line[5]["target_kind"], "protocol")

        # Line 6: abstract / interface method target
        self.assertEqual(by_line[6]["resolution"], "resolved")
        self.assertEqual(by_line[6]["resolver"], "stub@1.0")
        self.assertEqual(by_line[6]["target_kind"], "interface")

        # Line 7: concrete class method target
        self.assertEqual(by_line[7]["resolution"], "resolved")
        self.assertEqual(by_line[7]["resolver"], "stub@1.0")
        self.assertEqual(by_line[7]["target_kind"], "concrete")

        # Line 8: the uncertain answer stays unresolved in effective references
        self.assertEqual(by_line[8]["resolution"], "unresolved")
        self.assertIsNone(by_line[8]["target_id"])
        self.assertEqual(by_line[8]["engine_candidate"]["verdict"], "ambiguous-target")

        self.assertEqual(hashlib.sha256(self.manifest.read_bytes()).hexdigest(), manifest_digest_before)

    def test_load_edge_view_distinguishes_missing_lower_bound_and_rejected_stores(self):
        from daodan.core import edge_view

        with open_snapshot(self.manifest) as store:
            missing_view = edge_view.load_edge_view(store, engine_store=self.edges)
        self.assertEqual(missing_view["coverage"]["status"], "missing_store")

        write_answers(self.manifest, self.edges, {})
        with open_snapshot(self.manifest) as store:
            holed_view = edge_view.load_edge_view(store, engine_store=self.edges)
        # An index that answers no call leaves them as holes: a lower bound.
        self.assertEqual(holed_view["coverage"]["status"], "lower-bound")
        python = holed_view["coverage"]["languages"]["python"]
        self.assertEqual((python["state"], python["holes"]["no-occurrence"]["count"] > 0), ("lower-bound", True))
        self.assertTrue(holed_view["profile"]["engine_available"])

        self.edges.write_bytes(b"corrupted")
        with open_snapshot(self.manifest) as store:
            rejected_view = edge_view.load_edge_view(store, engine_store=self.edges)
        self.assertEqual(rejected_view["coverage"]["status"], "rejected_store")
        self.assertTrue(rejected_view["gaps"])

    def test_implicit_edge_store_excludes_answers_with_stale_options(self):
        from daodan.core import edge_view, engine_pass, premap

        write_answers(self.manifest, self.edges, {("app/use.py", 5): [end("app/tool.py", "run", 2)]},
                      options_digest=engine_pass._key({"units": ["old layout"]}))
        with mock.patch.object(engine_pass, "from_source", return_value=True), \
                mock.patch.object(premap, "load_record", return_value={}), open_snapshot(self.manifest) as store:
            implicit = edge_view.load_edge_view(store)
            explicit = edge_view.load_edge_view(store, engine_store=self.edges)
        self.assertNotIn("python", implicit["coverage"]["languages"])
        self.assertTrue(any("model options changed for python" in gap for gap in implicit["gaps"]))
        self.assertIn("python", explicit["coverage"]["languages"])

    def test_load_edge_view_keeps_the_engine_answers_at_sites_the_snapshot_lists_no_reference_for(self):
        """A language server's index answers at positions no snapshot reference names (an attribute, a type's member):
        the store keeps them, and the view hands them over beside the references, whole, never merged into them."""
        from daodan.core import edge_view

        site = {"reference_id": None, "file": "app/use.py", "language": "python", "kind": "unknown", "caller": None,
                "c0": None, "resolver": "stub@1.0", "confidence": "confirmed", "payload": {"from": "owner"}}
        found = [
            {**site, "l0": 4, "verdict": "external", "target_id": None, "external": {"manager": "npm", "package": "@types/react", "version": "1"},
             "symbol": "scip-typescript npm @types/react 1 `index.d.ts`/React/DOMAttributes#onClick."},
            {**site, "l0": 5, "verdict": "project-callable", "target_id": "app/tool.py::function@5:4",
             "symbol": "scip-typescript npm app 1 src/`tool.py`/Props#onSave."},
        ]
        with open_snapshot(self.manifest) as store:
            binding = resolve_edges.store_binding(store, self.manifest, store.metadata.get("parser_fingerprint"),
                                                  {"python": {"engine": "stub", "state": "fresh"}}, {})
            self.assertEqual(edge_view.load_edge_view(store, engine_store=self.edges)["occurrences"], [])  # no store
            resolve_edges.write_edge_store(self.edges, found, binding)
            view = edge_view.load_edge_view(store, engine_store=self.edges)
        self.assertEqual([(o["file"], o["l0"], o["verdict"], o["symbol"], o["target_id"], (o.get("external") or {}).get("package"))
                          for o in view["occurrences"]],
                         [(e["file"], e["l0"], e["verdict"], e["symbol"], e["target_id"], (e.get("external") or {}).get("package"))
                          for e in found])
        self.assertEqual(view["coverage"]["status"], "lower-bound")  # still the store's coverage, untouched by them

    def test_cli_compact_mode_and_report_out_write_full_report_to_file_and_summary_to_stdout(self):
        report_file = self.root.parent / "full-engine-report.json"

        def stage(spec, manifest, project_root, out=None):
            write_answers(manifest, out, {("app/use.py", 7): [end("app/tool.py", "run", 2)]})
            return {"available": True, "engine": "stub@1.0", "indexer": {"name": "stub", "version": "1.0"},
                    "languages": {"python": {"state": "fresh"}}, "runs": [{"exit_code": 0}]}

        stdout = io.StringIO()
        with mock.patch.object(resolve_edges, "index_stage", side_effect=stage):
            with contextlib.redirect_stdout(stdout):
                code = resolve_edges.main([
                    str(self.manifest),
                    "--engine", "scip-python",
                    "--out", str(self.edges),
                    "--report-out", str(report_file),
                    "--compact",
                ])
        self.assertEqual(code, 0)
        compact = json.loads(stdout.getvalue())
        full = json.loads(report_file.read_text(encoding="utf-8"))
        self.assertTrue(compact["available"])
        self.assertEqual(compact["languages"], {"python": {"state": "fresh"}})
        self.assertEqual(compact["report_out"], report_file.as_posix())
        self.assertNotIn("runs", compact)
        self.assertIn("runs", full)
        with open_snapshot(self.manifest) as store:
            found, _binding, reason = resolve_edges.read_edge_store(self.edges, store)
        self.assertIsNone(reason)
        self.assertEqual([edge["l0"] for edge in found if edge["verdict"] == "project-callable"], [7])


class MethodTargetTests(unittest.TestCase):
    """An engine edge to a method, or to the method an interface declares, reaches the view."""

    SOURCES = {
        "app/contracts.ts": "export interface Checkout {\n  start(plan: string): void;\n}\n",
        "app/shop.ts": "export class Shop {\n  open(): number {\n    return 1;\n  }\n}\n",
        "app/use.ts": ('import { Shop } from "./shop";\n'
                       'import type { Checkout } from "./contracts";\n\n'
                       "export function buy(shop: Shop, checkout: Checkout): number {\n"
                       '  checkout.start("pro");\n'
                       "  return shop.open();\n"
                       "}\n"),
    }

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve() / "proj"
        for rel, text in self.SOURCES.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")
        manifest, edges = root.parent / "manifest.sqlite", root.parent / "engine-edges.sqlite"
        snapshot.read_project(root, manifest)
        write_answers(manifest, edges, {("app/use.ts", 5): [end("app/contracts.ts", "start", 2)],
                                        ("app/use.ts", 6): [end("app/shop.ts", "open", 2)]}, languages=("typescript",))
        self.root, self.manifest, self.edges = root, manifest, edges

    def test_a_method_and_a_contract_method_are_resolved_targets(self):
        from daodan.core import edge_view

        with open_snapshot(self.manifest) as store:
            view = edge_view.load_edge_view(store, engine_store=self.edges)
        by_line = {ref["span"][0]: ref for ref in view["references"] if ref["file"] == "app/use.ts"}
        self.assertEqual((by_line[5]["resolution"], by_line[5]["target_kind"]), ("resolved", "interface"))
        self.assertTrue(by_line[5]["target_id"].startswith("app/contracts.ts::"))
        self.assertEqual((by_line[6]["resolution"], by_line[6]["target_kind"]), ("resolved", "concrete"))
        self.assertTrue(by_line[6]["target_id"].startswith("app/shop.ts::"))
        self.assertEqual(view["coverage"]["languages"]["typescript"]["answered"]["project-callable"], 2)

    def test_graph_from_a_method_file_keeps_its_incoming_calls(self):
        from daodan.core import source_reader

        for path, name in (("app/shop.ts", "open"), ("app/contracts.ts", "start")):
            with self.subTest(path=path), open_snapshot(self.manifest) as store:
                packet = source_reader.graph_packet(store, [path], hops=1, engine_store=self.edges)
                method = next(item for item in packet["declarations"] if item["name"] == name)
                self.assertEqual(method["kind"], "method")
                self.assertEqual([call["target_id"] for call in packet["calls"]], [method["id"]])
                self.assertEqual(packet["calls"][0]["file"], "app/use.ts")

    def test_file_analysis_and_usages_keep_confirmed_method_calls(self):
        from daodan.core import store_consumers

        for path, name in (("app/shop.ts", "open"), ("app/contracts.ts", "start")):
            with self.subTest(path=path), open_snapshot(self.manifest) as store:
                with store_consumers.consumer_reader(store, engine_store=self.edges) as db:
                    analysis, _, _ = store_consumers.file_analysis(store, db, path)
                    self.assertEqual(analysis["counts"]["incoming_calls"], 1)
                    self.assertIn(name, [item["name"] for item in analysis["declarations"]])
                with store_consumers.consumer_reader(store, engine_store=self.edges) as db:
                    usages = store_consumers.find_usages(store, db, [name], self.root / path, self.root)
                    self.assertEqual(len(usages[name].usages), 1)
                    self.assertEqual(usages[name].usages[0].precision, "resolved-static")


class ImplementationTests(unittest.TestCase):
    """Where the definition is the method an interface declares, the engine is asked where it is implemented."""

    SOURCES = IMPLEMENTATION_SOURCES

    def test_only_a_bodyless_interface_method_is_a_contract(self):
        from daodan.core import edge_view

        sources = {
            "Dispatch.kt": "interface Reader {\n    fun get(): Int\n    fun fallback() = 0\n}\n"
                           "class Text : Reader {\n    override fun get() = 1\n}\n",
            "Dispatch.cs": "interface Reader {\n    int Get();\n    int Fallback() => 0;\n}\n"
                           "class Text : Reader {\n    public int Get() { return 1; }\n}\n",
            "Dispatch.java": "interface Reader {\n    int get();\n    default int fallback() { return 0; }\n}\n"
                             "class Text implements Reader {\n    public int get() { return 1; }\n}\n",
        }
        with tempfile.TemporaryDirectory() as work:
            project = Path(work) / "source"
            project.mkdir()
            for name, source in sources.items():
                (project / name).write_text(source, encoding="utf-8")
            manifest = project.parent / "manifest.sqlite"
            snapshot.read_project(project, manifest)
            with open_snapshot(manifest) as store:
                kinds = {(path, line): edge_view.classify_target_kind(store, identity)
                         for identity, path, line in store.connection.execute(
                             "SELECT id, file, l0 FROM sem_declarations WHERE kind IN ('function','method')")}
        self.assertEqual(kinds, {(name, line): "interface" if line == 2 else "concrete"
                                for name in sources for line in (2, 3, 6)})

    KINDS = {  # a declaration whose name starts with `own` runs its own body, or none: every other leaves it to another
        "ports.py": """import abc
import asyncio
import typing as t
from abc import ABC, abstractmethod as required
from typing import Protocol as Port
from twisted.internet.protocol import Protocol as Wire
from .compat import Protocol, abstract

class Aliased(Port):
    def documented(self): '''Read it.'''
    def empty(self): pass
    def dots(self): ...
    def refused(self): raise NotImplementedError("read")
    def own_guard(self): raise ValueError("read")
    def own_value(self):
        '''Read it.'''
        return 1

class Reexported(Protocol):
    def reexported(self): ...

class Generic(t.Protocol[t.Any]):
    def generic(self): ...

class OwnCallbacks(asyncio.Protocol):
    def own_lost(self, error): pass

class OwnWire(Wire):
    def own_made(self): pass

class Base(ABC):
    @required
    def aliased(self): return 0
    @abc.abstractmethod
    def dotted(self): return 0
    @property
    @abstract
    def by_reexport(self): return 0
    @classmethod
    def own_hook(cls): pass
    def own_plain(self): pass

def own_factory():
    class Inner(Port):
        def inner(self): ...
    return Inner
""",
        "compat.py": "from abc import abstractmethod as abstract\nfrom typing import Protocol\n",
        "native.pyi": "def load(path: str) -> bytes: ...\n",
        "Step.java": "abstract class Step {\n  abstract void isAbstract();\n  native void isNative();\n  Step() {}\n"
                     "  void own() { isAbstract(); }\n}\n",
        "Step.kt": "abstract class Step {\n    abstract fun isAbstract()\n    fun own() = 1\n    fun ownBlock() { own() }\n}\n"
                   "external fun isNative()\n",
        "Step.cs": "abstract class Step {\n  public abstract void IsAbstract();\n  static extern int IsNative(int a);\n"
                   "  public int Own() => 1;\n}\n",
        "step.go": "package step\n\nfunc inAssembly(a int) int\n\nfunc own() int { return inAssembly(1) }\n",
        "step.rs": "trait Step { fn required(&self); fn own_default(&self) {} }\nenum Own { OwnVariant(i32) }\n",
        "step.c": "int prototype(int a);\nint own(void) { return prototype(1); }\n",
    }

    def test_a_declaration_is_a_contract_only_where_the_body_that_runs_is_anothers(self):
        from daodan.core import edge_view
        from daodan.core.snapshot_store import _pack, _unpack

        with tempfile.TemporaryDirectory() as work:
            project = Path(work) / "source"
            project.mkdir()
            for name, source in self.KINDS.items():
                (project / name).write_text(source, encoding="utf-8")
            manifest = project.parent / "manifest.sqlite"
            snapshot.read_project(project, manifest)

            def contracts():
                with open_snapshot(manifest) as store:
                    return {f"{path}:{name}": edge_view.classify_target_kind(store, identity) != "concrete"
                            for identity, path, name, kind in store.connection.execute(
                                "SELECT id, file, name, kind FROM sem_declarations WHERE kind IN ('function','method','class')")
                            if kind != "class" and name != "Step"}  # a class and a constructor run what they declare
            read = contracts()
            self.assertEqual({name: not name.partition(":")[2].lower().startswith("own") for name in read}, read)
            self.assertEqual(len(read), 35)

            with contextlib.closing(sqlite3.connect(manifest)) as db, db:  # as saved before the reader recorded `trivial`
                for identity, blob in db.execute("SELECT id, payload FROM sem_declarations WHERE file='ports.py'").fetchall():
                    payload = _unpack(blob)
                    payload.pop("trivial", None)
                    db.execute("UPDATE sem_declarations SET payload=? WHERE id=?", (_pack(payload), identity))
            old = contracts()
            self.assertTrue(all(old[name] for name, contract in read.items() if contract))
            self.assertTrue(old["ports.py:own_value"])

    def test_one_implementation_is_the_target_and_several_keep_the_contract(self):
        from daodan.core import edge_view

        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve() / "proj"
        for rel, text in self.SOURCES.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")
        manifest, edges = root.parent / "manifest.sqlite", root.parent / "engine-edges.sqlite"
        snapshot.read_project(root, manifest)
        contract = end("app/contracts.ts", "start", 2)
        web = end("app/web.ts", "start", 3, "implementation")
        mobile = end("app/mobile.ts", "start", 3, "implementation")
        write_answers(manifest, edges, {("app/use.ts", 4): [contract, web], ("app/use.ts", 5): [contract, web, mobile],
                                        ("app/use.ts", 6): [contract, web, outside("vendor-checkout")]},
                      languages=("typescript",), files={"snapshot": 4, "indexed": 4, "missing": []})
        with open_snapshot(manifest) as store:
            view = edge_view.load_edge_view(store, engine_store=edges)
        by_line = {ref["span"][0]: ref for ref in view["references"] if ref["file"] == "app/use.ts"}
        # An implementation outside the project cannot be excluded: the contract stays the target.
        self.assertTrue(by_line[6]["target_id"].startswith("app/contracts.ts::"))
        self.assertEqual(by_line[6]["target_kind"], "interface")
        self.assertTrue(by_line[4]["target_id"].startswith("app/web.ts::"))
        self.assertEqual(by_line[4]["target_kind"], "concrete")
        self.assertTrue(by_line[5]["target_id"].startswith("app/contracts.ts::"))
        self.assertEqual(by_line[5]["target_kind"], "interface")
        self.assertEqual({i.partition("::")[0] for i in by_line[5]["implementation_candidates"]},
                         {"app/web.ts", "app/mobile.ts"})
        self.assertEqual(by_line[4]["declaration_id"], by_line[5]["target_id"])

        # A partial restore leaves only one visible implementation. The contract still holds.
        write_answers(manifest, edges, {("app/use.ts", i): [contract, web] for i in (4, 5, 6)},
                      languages=("typescript",), files={"missing": ["app/mobile.ts"]})
        with open_snapshot(manifest) as store:
            partial = edge_view.load_edge_view(store, engine_store=edges)
        for ref in partial["references"]:
            if ref["file"] == "app/use.ts":
                self.assertEqual(ref["target_id"], by_line[5]["target_id"])
                self.assertEqual(ref["implementation_candidates"], [by_line[4]["target_id"]])
                self.assertEqual(ref["implementation_gap"], "partial-index")


class IndexStoreTests(unittest.TestCase):
    """The store written from the graph of `fixtures/code-graph/ts`, read through the view: one source per reference."""

    FIXTURE = "ts"
    RESOLVER = "scip-typescript@0.5.2"
    ENDS = json.loads((Path(__file__).resolve().parent / "fixtures/code-graph/ts-ends.json").read_text(encoding="utf-8"))
    MEMBER = importlib.import_module("daodan.core.indexers.typescript").MEMBER  # the adapter's cause of a member's hole
    UNCERTAIN = "call src/web/tag.ts:5 closeTag"  # marked uncertain below, as an adapter's refine would

    @classmethod
    def setUpClass(cls):
        import shutil
        from daodan.core import code_graph
        import importlib
        cls.temp = tempfile.TemporaryDirectory()
        root = Path(cls.temp.name).resolve()
        shutil.copytree(Path(__file__).resolve().parent / "fixtures/code-graph" / cls.FIXTURE, root / "ts")
        cls.manifest, cls.edges = root / "manifest.sqlite", root / "engine-edges.sqlite"
        snapshot.read_project(root / "ts", cls.manifest)
        adapter = importlib.import_module("daodan.core.indexers.typescript")
        site = cls.UNCERTAIN.split(" ")[1]

        def refine(_index, graph):
            for edge in graph["edges"]:
                if edge["site"] == site:
                    edge["uncertain"] = {"reason": "test-overload", "candidates": [edge["to"]]}

        with code_graph.Snapshot(cls.manifest) as snap:
            index = code_graph.Index(snap.root)
            index.load(root / "ts/index.scip")
            # The adapter's hooks, as the driver passes them: the store is the one a pass writes.
            hops, traversal, _prepared = code_graph.adapter_traversal(adapter, index, snap)
            built = {language: code_graph.build(index, snap, language, hops, {"name": "scip-typescript",
                                                                              "version": "0.5.2"},
                                                None, traversal, refine=refine)
                     for language in ("javascript", "typescript")}
            code_graph.write_store(snap, cls.edges, built, cls.RESOLVER)
        with open_snapshot(cls.manifest) as store:
            cls.view = importlib.import_module("daodan.core.edge_view").load_edge_view(store, engine_store=cls.edges)
            cls.stored, _binding, cls.reason = resolve_edges.read_edge_store(cls.edges, store)
            cls.refs = {row[0]: row[1] for row in store.connection.execute(
                "SELECT r.id, r.kind FROM sem_references r JOIN sem_coverage c ON c.file=r.file "
                "WHERE r.kind IN ('call','read') AND c.language IN ('javascript','typescript')")}
        cls.holes = resolve_edges.read_edge_holes(cls.edges)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def record(self, site):
        kind, place, name = site.split(" ", 2)
        rel, line = place.rsplit(":", 1)
        found = [ref for ref in self.view["references" if kind == "call" else "reads"]
                 if ref["file"] == rel and ref["span"][0] == int(line) and ".".join(ref.get("parts") or []) == name]
        self.assertEqual(len(found), 1, site)
        return found[0]

    def test_every_expected_call_and_read_has_its_one_answer(self):
        self.assertIsNone(self.reason)
        lexical = {"call src/api/jobs.js:18 makeHandler", "call src/web/useCheckout.js:4 startCheckout",
                   "read src/web/App.jsx:14 handleClose"}
        for site, want in sorted(self.ENDS.items()):
            if site == self.UNCERTAIN:
                continue
            with self.subTest(site=site):
                ref, end = self.record(site), want["end"]
                if isinstance(end, list):
                    # Several ends: the contract the call names; its two implementations are no single target.
                    # The lexical resolver's same answer is no second source: it stays first in the provenance.
                    target = end[0]
                    self.assertEqual((ref["resolution"], ref["target_id"]), ("resolved", target))
                    sources = [resolve_edges.resolution.LEXICAL_RESOLVER] * (site in lexical) + [self.RESOLVER]
                    self.assertEqual((ref["resolver"], ref["provenance"]), (sources[0], sources))
                elif end.startswith("external"):
                    manager, package = end.split(" ")[1:]
                    self.assertEqual((ref["resolution"], ref["target_id"], ref["resolver"]),
                                     ("unresolved", None, self.RESOLVER))
                    self.assertEqual(ref["external"], {"manager": manager, "package": package.rsplit("@", 1)[0],
                                                       "version": package.rsplit("@", 1)[1]})
                elif end in ("dangling-local", "element", self.MEMBER):  # a hole: the lexical answer stands, with its class
                    self.assertEqual((ref["resolution"], ref["hole"], ref["resolver"]),
                                     ("unresolved", end, resolve_edges.resolution.LEXICAL_RESOLVER))
                else:
                    self.assertEqual((ref["resolution"], ref["reason"], ref["resolver"]),
                                     ("unresolved", "project-value", self.RESOLVER))
        self.assertEqual(self.record("call src/web/store.ts:15 store.save")["target_kind"], "interface")

    def test_resolved_ambiguous_and_unknown_need_no_field_beyond_target_candidate_and_hole(self):
        # A reference sits in exactly one of `target_id` (resolved), `engine_candidate` (ambiguous) and `hole`
        # (unknown, with its cause); an `external` end and a `project-value` one sit in none of the three:
        # the first carries `external`, the second the reason `project-value`, both unresolved with no target.
        seen = {"target_id": 0, "engine_candidate": 0, "hole": 0, "none": 0}
        for site, want in sorted(self.ENDS.items()):
            with self.subTest(site=site):
                ref, end = self.record(site), want["end"]
                placed = [name for name in ("target_id", "engine_candidate", "hole") if ref.get(name)]
                if site == self.UNCERTAIN:
                    self.assertEqual(placed, ["engine_candidate"])
                elif isinstance(end, list):
                    self.assertEqual(placed, ["target_id"])
                elif end in ("dangling-local", "element", self.MEMBER):
                    self.assertEqual((placed, ref["hole"]), (["hole"], end))
                else:
                    self.assertEqual(placed, [])
                    self.assertEqual((ref["resolution"], ref["target_id"]), ("unresolved", None))
                    if end.startswith("external"):
                        self.assertTrue(ref["external"])
                    else:
                        self.assertEqual((end, ref["reason"]), ("project-value", "project-value"))
                        self.assertFalse(ref.get("external"))
                self.assertLessEqual(len(placed), 1)
                seen[placed[0] if placed else "none"] += 1
        self.assertTrue(all(seen.values()), seen)  # the fixture holds every one of the four places

    def test_the_view_reports_each_languages_coverage_from_the_store(self):
        coverage = self.view["coverage"]
        self.assertEqual(sorted(coverage["languages"]), ["javascript", "typescript"])
        for language, entry in coverage["languages"].items():
            with self.subTest(language):
                sites = sum(1 for identity in self.refs if self.language_of(identity) == language)
                self.assertEqual(entry["sites"], sites)
                self.assertEqual(sum(entry["answered"].values()) + sum(hole["count"] for hole in entry["holes"].values()),
                                 sites)
                self.assertEqual((entry["state"], entry["files"]["missing"]), ("lower-bound", []))
        self.assertEqual(coverage["languages"]["typescript"]["uncertain"], 1)  # the edge `refine` marked
        self.assertEqual(coverage["status"], "lower-bound")

    def language_of(self, identity):
        with open_snapshot(self.manifest) as store:
            return store.connection.execute(
                "SELECT c.language FROM sem_references r JOIN sem_coverage c ON c.file=r.file WHERE r.id=?",
                (identity,)).fetchone()[0]

    def test_an_uncertain_end_is_a_candidate_and_no_target(self):
        ref = self.record(self.UNCERTAIN)
        self.assertEqual((ref["resolution"], ref["target_id"]), ("unresolved", None))
        self.assertEqual((ref["engine_candidate"]["verdict"], ref["engine_candidate"]["target_id"]),
                         ("test-overload", self.ENDS[self.UNCERTAIN]["end"][0]))
        self.assertIn(ref["engine_candidate"], self.view["candidates"])

    def test_the_store_holds_every_reference_and_the_sites_the_snapshot_does_not_list(self):
        answered = {edge["reference_id"] for edge in self.stored} | {hole["reference_id"] for hole in self.holes}
        self.assertEqual(set(self.refs) - answered, set())
        self.assertTrue(any(edge["reference_id"] is None and edge["kind"] == "unknown" for edge in self.stored))
        self.assertEqual({edge["kind"] for edge in self.stored if edge["reference_id"]}, {"call", "read"})
        self.assertTrue(all(edge["resolver"] == self.RESOLVER for edge in self.stored))

    def test_the_store_wins_over_a_different_lexical_target_and_the_difference_is_counted(self):
        from daodan.core import edge_view
        self.assertEqual(self.view["coverage"]["lexical_disagreements"], 0)
        ref = self.record("call src/api/jobs.js:18 makeHandler")
        other = self.record("call src/web/useCheckout.js:4 startCheckout")["target_id"]
        changed = Path(self.temp.name) / "changed.sqlite"
        changed.write_bytes(self.edges.read_bytes())
        connection = sqlite3.connect(changed)
        connection.execute("UPDATE edges SET target_id=? WHERE reference_id=?", (other, ref["id"]))
        connection.commit()
        connection.close()
        with open_snapshot(self.manifest) as store:
            view = edge_view.load_edge_view(store, engine_store=changed)
        moved = {item["id"]: item for item in view["references"]}[ref["id"]]
        self.assertEqual((moved["target_id"], moved["resolver"], moved["provenance"]),
                         (other, self.RESOLVER, [self.RESOLVER]))
        self.assertEqual(moved["lexical_target_id"], ref["target_id"])
        self.assertEqual(view["coverage"]["lexical_disagreements"], 1)
        self.assertEqual(view["conflicts"], [])

    def test_a_read_the_store_answers_reaches_the_effective_references(self):
        from daodan.core import semantic_store
        site = "read src/web/App.jsx:13 pay"
        read = self.record(site)
        self.assertEqual((read["lexical_resolution"], read["resolution"]), ("unresolved", "resolved"))
        with open_snapshot(self.manifest) as store, semantic_store.semantic_reader(store) as db:
            semantic_store.install_edge_view(db, store, engine_store=self.edges)
            row = db.execute("SELECT target_id, resolution FROM effective_references WHERE id=?", (read["id"],)).fetchone()
        self.assertEqual(tuple(row), (self.ENDS[site]["end"][0], "resolved"))

    def test_a_store_of_schema_4_is_refused_and_the_lexical_answers_stand(self):
        from daodan.core import edge_view
        from daodan.core.snapshot_store import _pack
        old = Path(self.temp.name) / "schema-4.sqlite"
        old.write_bytes(self.edges.read_bytes())
        connection = sqlite3.connect(old)
        connection.execute("UPDATE meta SET value=? WHERE key='schema'", (_pack(4),))
        connection.commit()
        connection.close()
        with open_snapshot(self.manifest) as store:
            self.assertEqual(resolve_edges.read_edge_store(old, store)[2], "engine edge store schema 4 is not 5")
            view = edge_view.load_edge_view(store, engine_store=old)
        self.assertEqual(view["coverage"]["status"], "rejected_store")
        ref = {item["id"]: item for item in view["references"]}[self.record("call src/api/jobs.js:18 makeHandler")["id"]]
        self.assertEqual(ref["provenance"], [resolve_edges.resolution.LEXICAL_RESOLVER])


class ChangedIndexStoreTests(IndexStoreTests):
    """The same store from `fixtures/code-graph/ts-changed`, `ts` with one file changed (`src/api/logService.js`: a
    symbol renamed, a new call to a file that imports it), with its own index and ends: the project the incremental
    index (T2.2) must answer as a full one does."""

    FIXTURE = "ts-changed"
    ENDS = json.loads((Path(__file__).resolve().parent / "fixtures/code-graph/ts-changed-ends.json")
                      .read_text(encoding="utf-8"))


class GeneratorsTests(unittest.TestCase):
    """Who generated a link is read from the facts it carries, in one place, for an edge, a step and a relation."""

    def test_the_generators_follow_the_rule_the_grades_and_the_origin(self):
        from daodan.core import edge_view
        for fact, expected in (
            ({"origin": "diretto"}, ["analysis"]),                                   # an analyzer's answer
            ({"origin": "dedotto", "resolver": "tauri-event"}, ["analysis"]),        # a join with no rule
            ({"origin": "dichiarato", "confidence": "declared"}, ["analysis"]),
            ({"status": "uncertain"}, ["analysis"]),
            ({"origin": "dedotto", "rule": True}, ["model"]),                        # a join a model's rule gives
            ({"status": "uncertain", "rule": True}, ["model"]),
            ({"origin": "dedotto", "rule": True, "confidence": "observed", "grades": ["confirmed", "observed"]},
             ["model", "run"]),
            ({"origin": "dedotto", "confidence": "observed", "grades": ["confirmed", "observed"]}, ["analysis", "run"]),
            ({"origin": "osservato", "confidence": "observed", "grades": ["observed"]}, ["run"]),
            ({"origin": "osservato", "confidence": "observed"}, ["run"]),
            ({"origin": "osservato"}, ["run"]),                                      # seen by a run, with no grade
            ({"origin": "osservato", "confidence": "observed", "rule": True}, ["model", "run"]),  # seen at a rule's route
            ({"status": "observed"}, ["run"]),                                       # a relation of the map
            ({"origin": "dedotto", "handler_confidence": "observed"}, ["run"]),      # a handler the browser isolated
        ):
            self.assertEqual(edge_view.generators(fact), expected, fact)
            self.assertLessEqual(set(expected), set(edge_view.GENERATORS))


class DeepReviewRegressionTests(unittest.TestCase):
    """Regression coverage for Step 5 edge-store, edge-view and semantic fixes."""

    @staticmethod
    def _write_project(root: Path, sources: dict[str, str]) -> Path:
        for rel, text in sources.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        manifest = root.parent / "manifest.sqlite"
        snapshot.read_project(root, manifest)
        return manifest

    def test_observed_closure_never_marks_coverage_complete_or_promotes_contract(self):
        from daodan.core import code_graph, edge_store, edge_view

        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve() / "proj"
            manifest = self._write_project(root, {
                "app/contracts.ts": "export interface Checkout {\n  start(plan: string): void;\n}\n",
                "app/web.ts": (
                    'import type { Checkout } from "./contracts";\n'
                    "export class WebCheckout implements Checkout {\n"
                    "  start(plan: string): void {\n    return;\n  }\n}\n"
                ),
                "app/use.ts": (
                    'import type { Checkout } from "./contracts";\n'
                    "export function buy(checkout: Checkout, dyn: any): void {\n"
                    '  checkout.start("pro");\n'
                    "  dyn.run();\n"
                    "}\n"
                ),
            })
            edges_path = root.parent / "engine-edges.sqlite"
            with code_graph.Snapshot(manifest) as snap:
                decls = {(f, n): i for i, f, n in snap.connection.execute("SELECT id, file, name FROM sem_declarations")}
                contract_id = decls[("app/contracts.ts", "start")]
                web_id = decls[("app/web.ts", "start")]
                refs = list(snap.references("typescript"))
                by_line = {span[0]: (identity, rel, kind, span) for identity, rel, kind, _r, _l, span, _p, _rs in refs
                           if rel == "app/use.ts" and kind == "call"}
                places = {identity: (caller, l0, c0) for identity, caller, l0, c0 in snap.connection.execute(
                    "SELECT id, caller, l0, c0 FROM sem_references")}
                id3 = by_line[3][0]
                id4 = by_line[4][0]
                c3, l3, col3 = places[id3]
                c4, l4, col4 = places[id4]
                edges = [
                    {"reference_id": id3, "file": "app/use.ts", "language": "typescript", "kind": "call",
                     "caller": c3, "l0": l3, "c0": col3, "verdict": "project-callable", "target_id": contract_id,
                     "symbol": f"stub {contract_id}", "resolver": "stub@1.0", "confidence": "confirmed",
                     "external": None, "payload": {"chain": [], "detail": ""}},
                    {"reference_id": id3, "file": "app/use.ts", "language": "typescript", "kind": "call",
                     "caller": c3, "l0": l3, "c0": col3, "verdict": "project-callable", "target_id": web_id,
                     "symbol": f"stub {web_id}", "resolver": "stub@1.0", "confidence": "confirmed",
                     "external": None, "payload": {"chain": ["implementation"], "detail": ""}},
                    {"reference_id": id4, "file": "app/use.ts", "language": "typescript", "kind": "call",
                     "caller": c4, "l0": l4, "c0": col4, "verdict": "project-callable", "target_id": web_id,
                     "symbol": f"stub {web_id}", "resolver": "run@1.0", "confidence": edge_store.OBSERVED,
                     "external": None, "payload": {"chain": [], "detail": ""}},
                ]
                holes = [{"reference_id": id4, "file": "app/use.ts", "language": "typescript", "kind": "call",
                          "l0": l4, "c0": col4, "class": "no-occurrence", "reason": "-", "resolver": "stub@1.0"}]
                files = {"snapshot": 3, "indexed": 3, "missing": []}
                cov = edge_store.language_coverage(code_graph._sites(snap, "typescript"), edges, holes, files=files)
                self.assertEqual(cov["state"], "lower-bound")
                self.assertEqual(cov[edge_store.OBSERVED]["closed"], {"no-occurrence": 1})
                code_graph.write_store(snap, edges_path, {}, "stub@1.0",
                                       {"typescript": (edges, holes, cov, {"name": "stub", "version": "1.0"})})
            with open_snapshot(manifest) as store:
                view = edge_view.load_edge_view(store, engine_store=edges_path)
            refs_by_line = {ref["span"][0]: ref for ref in view["references"] if ref["file"] == "app/use.ts"}
            self.assertEqual(refs_by_line[3]["target_id"], contract_id)
            self.assertEqual(refs_by_line[3]["implementation_gap"], "partial-index")
            self.assertEqual(refs_by_line[4]["target_id"], web_id)
            self.assertEqual(refs_by_line[4]["confidence"], edge_store.OBSERVED)
            self.assertEqual(refs_by_line[4]["hole"], "no-occurrence")

    def test_uncertain_or_missing_files_metadata_keeps_coverage_lower_bound(self):
        from daodan.core import edge_store

        site = [{"reference_id": 1, "kind": "call", "site": "a.ts:1 f", "lexical": False}]
        files = {"snapshot": 1, "indexed": 1, "missing": []}
        uncertain = edge_store.language_coverage(
            site, [{"reference_id": 1, "verdict": "project-callable", "confidence": "uncertain"}], [], files=files)
        self.assertEqual((uncertain["state"], uncertain["uncertain"]), ("lower-bound", 1))
        no_files = edge_store.language_coverage(
            site, [{"reference_id": 1, "verdict": "project-callable", "confidence": "confirmed"}], [], files=None)
        self.assertEqual(no_files["state"], "lower-bound")

    def test_incomplete_sibling_language_prevents_typescript_contract_promotion(self):
        from daodan.core import edge_view

        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve() / "proj"
            manifest = self._write_project(root, {
                "app/contracts.ts": "export interface Checkout {\n  start(plan: string): void;\n}\n",
                "app/web.ts": (
                    'import type { Checkout } from "./contracts";\n'
                    "export class WebCheckout implements Checkout {\n"
                    "  start(plan: string): void {\n    return;\n  }\n}\n"
                ),
                "app/use.ts": (
                    'import type { Checkout } from "./contracts";\n'
                    "export function buy(checkout: Checkout): void {\n"
                    '  checkout.start("pro");\n'
                    "}\n"
                ),
                "app/legacy.js": "export function legacy(x) {\n  return x.go();\n}\n",
            })
            edges_path = root.parent / "engine-edges.sqlite"
            contract = end("app/contracts.ts", "start", 2)
            web = end("app/web.ts", "start", 3, "implementation")
            # JavaScript is present and lower-bound (1 hole on legacy.js); TypeScript is complete.
            write_answers(manifest, edges_path, {("app/use.ts", 3): [contract, web]},
                          languages=("typescript", "javascript"),
                          files={"snapshot": 4, "indexed": 4, "missing": []})
            with open_snapshot(manifest) as store:
                view = edge_view.load_edge_view(store, engine_store=edges_path)
            self.assertEqual(view["coverage"]["languages"]["typescript"]["state"], "complete")
            self.assertEqual(view["coverage"]["languages"]["javascript"]["state"], "lower-bound")
            call = next(ref for ref in view["references"] if ref["file"] == "app/use.ts")
            self.assertTrue(call["target_id"].startswith("app/contracts.ts::"))
            self.assertEqual(call["implementation_gap"], "partial-index")

            # JavaScript missing from store altogether also blocks TypeScript contract promotion.
            write_answers(manifest, edges_path, {("app/use.ts", 3): [contract, web]},
                          languages=("typescript",),
                          files={"snapshot": 3, "indexed": 3, "missing": []})
            with open_snapshot(manifest) as store:
                missing_view = edge_view.load_edge_view(store, engine_store=edges_path)
            call_missing = next(ref for ref in missing_view["references"] if ref["file"] == "app/use.ts")
            self.assertTrue(call_missing["target_id"].startswith("app/contracts.ts::"))
            self.assertEqual(call_missing["implementation_gap"], "partial-index")

    def test_lone_non_concrete_implementation_without_direct_declaration_is_not_promoted(self):
        from daodan.core import edge_view

        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve() / "proj"
            manifest = self._write_project(root, {
                "app/contracts.ts": (
                    "export interface Base {\n  run(): void;\n}\n"
                    "export interface Sub extends Base {\n  run(): void;\n}\n"
                ),
                "app/use.ts": "export function go(x: any): void {\n  x.run();\n}\n",
            })
            edges_path = root.parent / "engine-edges.sqlite"
            write_answers(manifest, edges_path,
                          {("app/use.ts", 2): [end("app/contracts.ts", "run", 5, "implementation")]},
                          languages=("typescript",), files={"snapshot": 2, "indexed": 2, "missing": []})
            with open_snapshot(manifest) as store:
                view = edge_view.load_edge_view(store, engine_store=edges_path)
            call = next(ref for ref in view["references"] if ref["file"] == "app/use.ts")
            self.assertEqual((call["resolution"], call["target_id"]), ("unresolved", None))
            self.assertEqual(call["engine_candidate"]["verdict"], "declaration-only")
            self.assertIn(call["engine_candidate"], view["candidates"])

    def test_observed_closure_keeps_static_hole_and_never_pollutes_candidates(self):
        from daodan.core import code_graph, edge_store, edge_view

        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve() / "proj"
            manifest = self._write_project(root, {
                "app/impls.ts": "export function first(): void {}\nexport function second(): void {}\n",
                "app/use.ts": "export function go(x: any, y: any): void {\n  x.one();\n  y.two();\n}\n",
            })
            edges_path = root.parent / "engine-edges.sqlite"
            with code_graph.Snapshot(manifest) as snap:
                decls = {n: i for i, f, n in snap.connection.execute("SELECT id, file, name FROM sem_declarations")
                         if f == "app/impls.ts"}
                first_id, second_id = decls["first"], decls["second"]
                by_line = {span[0]: identity for identity, rel, kind, _r, _l, span, _p, _rs in
                           snap.references("typescript") if rel == "app/use.ts" and kind == "call"}
                places = {identity: (caller, l0, c0) for identity, caller, l0, c0 in snap.connection.execute(
                    "SELECT id, caller, l0, c0 FROM sem_references")}
                id2, id3 = by_line[2], by_line[3]
                c2, l2, col2 = places[id2]
                c3, l3, col3 = places[id3]
                edges = [
                    {"reference_id": id2, "file": "app/use.ts", "language": "typescript", "kind": "call",
                     "caller": c2, "l0": l2, "c0": col2, "verdict": "project-callable", "target_id": first_id,
                     "symbol": f"run {first_id}", "resolver": "run@1.0", "confidence": edge_store.OBSERVED,
                     "external": None, "payload": {"chain": [], "detail": ""}},
                    {"reference_id": id3, "file": "app/use.ts", "language": "typescript", "kind": "call",
                     "caller": c3, "l0": l3, "c0": col3, "verdict": "project-callable", "target_id": first_id,
                     "symbol": f"run {first_id}", "resolver": "run@1.0", "confidence": edge_store.OBSERVED,
                     "external": None, "payload": {"chain": [], "detail": ""}},
                    {"reference_id": id3, "file": "app/use.ts", "language": "typescript", "kind": "call",
                     "caller": c3, "l0": l3, "c0": col3, "verdict": "project-callable", "target_id": second_id,
                     "symbol": f"run {second_id}", "resolver": "run@1.0", "confidence": edge_store.OBSERVED,
                     "external": None, "payload": {"chain": [], "detail": ""}},
                ]
                holes = [
                    {"reference_id": id2, "file": "app/use.ts", "language": "typescript", "kind": "call",
                     "l0": l2, "c0": col2, "class": "no-occurrence", "reason": "-", "resolver": "stub@1.0"},
                    {"reference_id": id3, "file": "app/use.ts", "language": "typescript", "kind": "call",
                     "l0": l3, "c0": col3, "class": "no-occurrence", "reason": "-", "resolver": "stub@1.0"},
                ]
                files = {"snapshot": 2, "indexed": 2, "missing": []}
                cov = edge_store.language_coverage(code_graph._sites(snap, "typescript"), edges, holes, files=files)
                code_graph.write_store(snap, edges_path, {}, "stub@1.0",
                                       {"typescript": (edges, holes, cov, {"name": "stub", "version": "1.0"})})
            with open_snapshot(manifest) as store:
                view = edge_view.load_edge_view(store, engine_store=edges_path)
            refs = {ref["span"][0]: ref for ref in view["references"] if ref["file"] == "app/use.ts"}
            self.assertEqual((refs[2]["resolution"], refs[2]["target_id"], refs[2]["confidence"]),
                             ("resolved", first_id, edge_store.OBSERVED))
            self.assertEqual(refs[2]["hole"], "no-occurrence")
            self.assertEqual((refs[3]["resolution"], refs[3]["target_id"]), ("unresolved", None))
            self.assertEqual(refs[3]["hole"], "no-occurrence")
            self.assertNotIn("engine_candidate", refs[3])
            self.assertEqual({obs["target_id"] for obs in refs[3]["observations"]}, {first_id, second_id})
            self.assertEqual(view["candidates"], [])

    def test_ts_abstract_method_arrow_field_and_parameter_object_type_contracts(self):
        from daodan.core import edge_view
        from daodan.core.snapshot_store import _unpack

        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve() / "proj"
            manifest = self._write_project(root, {
                "app/service.ts": (
                    "function helper(n: number): number { return n; }\n"
                    "export abstract class Runner {\n"
                    "  abstract run(count: number): void;\n"
                    "  handle = (x: number) => helper(x);\n"
                    "}\n"
                    "export interface Service {\n"
                    "  exec(o: { cb(): void }): void;\n"
                    "}\n"
                ),
            })
            with open_snapshot(manifest) as store:
                decls = {payload["qualified_name"]: (ident, payload) for ident, blob in store.connection.execute(
                    "SELECT id, payload FROM sem_declarations WHERE file='app/service.ts'")
                    for payload in (_unpack(blob),)}
                self.assertIn("Runner.run", decls)
                run_id, run_decl = decls["Runner.run"]
                self.assertEqual(run_decl["kind"], "method")
                self.assertTrue(run_decl.get("contract"))
                self.assertIs(run_decl.get("lexical"), False)
                self.assertTrue(run_decl.get("name_span"))
                self.assertEqual(edge_view.classify_target_kind(store, run_id), "interface")

                self.assertIn("Runner.handle", decls)
                handle_id, handle_decl = decls["Runner.handle"]
                self.assertEqual(handle_decl["kind"], "method")
                self.assertIs(handle_decl.get("lexical"), False)
                self.assertTrue(handle_decl.get("name_span"))

                self.assertIn("Service.exec", decls)
                self.assertTrue(decls["Service.exec"][1].get("contract"))
                self.assertNotIn("Service.cb", decls)
                self.assertFalse(any(p.get("name") == "cb" for _i, p in decls.values()))

                refs = [_unpack(blob) for (blob,) in store.connection.execute(
                    "SELECT payload FROM sem_references WHERE file='app/service.ts'")]
                self.assertFalse(any(r["kind"] == "read" and r.get("parts") == ["count"] for r in refs))
                helper_calls = [r for r in refs if r["kind"] == "call" and r.get("parts") == ["helper"]]
                self.assertEqual(len(helper_calls), 1)
                self.assertEqual(helper_calls[0]["caller"], handle_id)

    def test_observed_external_keeps_observed_confidence_and_violations_prevent_complete_coverage(self):
        from daodan.core import code_graph, edge_store, edge_view

        with tempfile.TemporaryDirectory() as work:
            root = Path(work).resolve() / "proj"
            manifest = self._write_project(root, {"use.py": "def call_ext(client):\n    return client.get('/x')\n"})
            edges_path = root.parent / "engine-edges.sqlite"
            with code_graph.Snapshot(manifest) as snap:
                (ref_id, rel, caller, line, col), = snap.connection.execute(
                    "SELECT id, file, caller, l0, c0 FROM sem_references WHERE kind='call'"
                ).fetchall()
                place = {
                    "reference_id": ref_id, "file": rel, "language": "python",
                    "kind": "call", "caller": caller, "l0": line, "c0": col,
                }
                hole = {**place, "class": "no-occurrence", "reason": "missing", "resolver": "stub@1.0"}
                sites = code_graph._sites(snap, "python")
                files = {"snapshot": 1, "indexed": 1, "missing": [], "unread": []}
                self.assertEqual(edge_store.language_coverage(sites, [], [], files)["state"], "lower-bound")
                base = edge_store.language_coverage(sites, [], [hole], files)
                binding = edge_store.store_binding(
                    snap.store, manifest, snap.store.metadata["parser_fingerprint"],
                    {"python": {"engine": "stub@1.0", "state": "fresh", "coverage": base}}, {},
                )
                edge_store.write_edge_store(edges_path, [], binding, [hole])
                obs_ext = {
                    **place, "verdict": "external", "target_id": None,
                    "symbol": "scip-python python requests 2.32 requests/Session#get().",
                    "external": {"manager": "python", "package": "requests", "version": "2.32"},
                    "resolver": "dyn@1", "confidence": edge_store.OBSERVED, "payload": {"chain": []},
                }
                cov = code_graph.write_observed(snap, edges_path, "python", [obs_ext], {"resolver": "dyn@1"})
                self.assertEqual(cov["state"], "lower-bound")
            with open_snapshot(manifest) as store:
                view = edge_view.load_edge_view(store, engine_store=edges_path)
            [ref] = [r for r in view["references"] if r["id"] == ref_id]
            self.assertEqual(ref["confidence"], edge_view.OBSERVED)
            self.assertEqual(ref["provenance"], ["dyn@1"])
            self.assertEqual(ref["external"]["package"], "requests")
            self.assertEqual(edge_view.generators(ref), ["run"])


if __name__ == "__main__":
    unittest.main()
