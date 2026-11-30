"""The codebase-map script suite, exercised on small sources.

These scripts are what the Codebase Map method tells every phase to run instead of
reading files by hand, and until this file they had no test at all. Each case
here pins a behaviour the first review found wrong or unverified: the
classifier calling every file with an author line security-critical, the
TypeScript parser missing arrow-function methods, the Java parser missing
nested types, duplicate import modules in the CLI output, and a documentation
scan that shouted "ALL DOCUMENTATION SHOULD BE CONSIDERED UNVERIFIED" at any
project not born with this toolkit's marker convention.

The scripts read source from the Tree-sitter tree and from nothing else: where
the grammar is not installed the cases that need it are skipped, and the ones
that force its absence pin that a file is then reported unread.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import textwrap
import types
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "daodan/core"

from daodan.core import classifier  # noqa: E402
from daodan.core.ast_parser import parse_file  # noqa: E402
from daodan.core.languages import get_adapter  # noqa: E402
from daodan.core.languages._treesitter import get_parser  # noqa: E402
from daodan.core.usage_finder import find_all_usages  # noqa: E402

HAVE_TREE_SITTER = get_parser("typescript") is not None
HAVE_GIT = shutil.which("git") is not None

TYPESCRIPT = textwrap.dedent(
    """
    import { Router } from "express";
    import type { User } from "./types";
    const DEFAULT_TTL = 300;
    export interface Repo<T> { get(id: string): Promise<T | null>; }
    export enum Status { Active = "active", Archived = "archived" }
    export type Handler = (u: User) => void;
    export class UserService implements Repo<User> {
      private cache = new Map<string, User>();
      constructor(private readonly router: Router) {}
      async get(id: string): Promise<User | null> { return this.cache.get(id) ?? null; }
      onUser = (u: User): void => { this.cache.set(u.id, u); };
    }
    export const makeService = (r: Router) => new UserService(r);
    """
)

JAVA = textwrap.dedent(
    """
    package com.example;
    import java.util.Map;
    import java.util.HashMap;
    public class Svc<T extends Comparable<T>> {
        private static final int MAX = 10;
        private final Map<String, T> store = new HashMap<>();
        @Override
        public String toString() { return "Svc"; }
        public synchronized void put(String k,
                                     T v) { store.put(k, v); }
        public static class Inner { public int x; }
        interface Listener { void on(String s); }
    }
    """
)

RUST = textwrap.dedent(
    """
    use std::collections::HashMap;
    pub const MAX: usize = 10;
    pub struct Store<'a, T: Clone> { items: HashMap<&'a str, T> }
    pub trait Repo { fn get(&self, k: &str) -> Option<String>; }
    impl<'a, T: Clone> Repo for Store<'a, T> { fn get(&self, k: &str) -> Option<String> { None } }
    """
)

PYTHON = textwrap.dedent(
    """
    import os
    from pathlib import Path

    class Loader:
        def read(self, path: Path) -> str:
            return path.read_text()

    def helper(x: int) -> int:
        return x + 1
    """
)

# Span fixtures: every symbol body covers more than one line and starts on line
# 1 of the file, so each expected (first, last) pair below is read off the
# source by counting.
JS_SPANS = textwrap.dedent(
    """\
    export class Store {
      get(key) {
        return key;
      }
    }

    function load(path) {
      return path;
    }

    const save = (value) => {
      return value;
    };
    """
)

TS_SPANS = textwrap.dedent(
    """\
    export interface Repo {
      get(id: string): string;
    }
    export enum Status {
      Active = "active",
    }
    export type Handler = (
      u: string,
    ) => void;
    export class Cache {
      clear(): void {
        return;
      }
    }
    """
)

JAVA_SPANS = textwrap.dedent(
    """\
    public class Svc {
      public int put(int x) {
        return x;
      }
      interface Listener {
        void on();
      }
    }
    """
)

RUST_SPANS = textwrap.dedent(
    """\
    pub struct Store {
        items: Vec<u8>,
    }
    impl Store {
        pub fn len(&self) -> usize {
            self.items.len()
        }
    }
    pub trait Repo {
        fn get(&self) -> u8;
    }
    pub fn load() -> u8 {
        0
    }
    pub mod inner {
        pub fn helper() {}
    }
    pub type Id = u64;
    """
)


def _write(directory: Path, name: str, content: str) -> Path:
    path = directory / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def _spans(result) -> dict[tuple[str, str], tuple[int, int | None]]:
    """(qualified name, kind) to (first line, last line) for every symbol."""
    spans = {}
    for cls in result.classes:
        spans[(cls.name, cls.kind)] = (cls.line_number, cls.end_line)
        for method in cls.methods:
            spans[(f"{cls.name}.{method.name}", "method")] = (method.line_number, method.end_line)
    for func in result.functions:
        spans[(func.name, "function")] = (func.line_number, func.end_line)
    return spans


def _unreachable_grammar_pack():
    """The pinned grammar pack, configured on Daodan's cache, that cannot give a grammar.

    It mirrors tree-sitter-language-pack 1.x: `get_parser` raises the pack's
    own `DownloadError`, a plain Exception subclass, when the grammar is not in
    the cache it looks in and it cannot fetch it.
    Returns the module and the list of languages it was asked for.
    """
    from daodan.core.languages import _treesitter

    pack = types.ModuleType("tree_sitter_language_pack")
    pack.__version__ = _treesitter.PACK_VERSION
    pack.PackConfig = lambda **config: config
    pack.configure = lambda config: None
    calls: list[str] = []

    class Error(Exception):
        pass

    class DownloadError(Error):
        pass

    def get_parser(name):
        calls.append(name)
        raise DownloadError(f"Failed to fetch manifest for {name}: dns error")

    pack.Error = Error
    pack.DownloadError = DownloadError
    pack.get_parser = get_parser
    return pack, calls


class ClassifierTests(unittest.TestCase):
    def test_an_author_line_is_not_a_security_signal(self):
        result = classifier.classify_from_content(
            "author = 'someone'\nauthored_by = 'x'\nimport os\n", "meta.py"
        )
        self.assertNotEqual(result.classification, classifier.Classification.CRITICAL)
        self.assertEqual(result.critical_patterns_found, [])

    def test_authentication_still_is(self):
        result = classifier.classify_from_content(
            "def authenticate(user, token):\n    return True\n", "login.py"
        )
        self.assertEqual(result.classification, classifier.Classification.CRITICAL)

    def test_an_ordinary_import_count_is_not_high_complexity(self):
        imports = "\n".join(f"import mod{i}" for i in range(6))
        body = "\n".join(f"value_{i} = {i}" for i in range(150))
        source = f"{imports}\n{body}\n"
        result = classifier.classify_from_content(
            source, "plain.py", parse_result=get_adapter("python").parse(source, "plain.py"))
        self.assertEqual(result.num_dependencies, 6)
        self.assertEqual(result.classification, classifier.Classification.STANDARD)
        self.assertFalse(result.verification_required)

    def test_a_file_with_no_parse_is_never_a_small_file(self):
        result = classifier.classify_from_content("def id_of(x):\n    return x\n", "hub.py")
        self.assertEqual(result.classification, classifier.Classification.STANDARD)
        self.assertIsNone(result.num_dependencies)

    def test_high_fan_in_promotes_small_hub_file(self):
        small_src = "def id_of(x):\n    return x\n"
        parse = get_adapter("python").parse(small_src, "hub.py")
        low = classifier.classify_from_content(small_src, "hub.py", fan_in=0, parse_result=parse)
        self.assertEqual(low.classification, classifier.Classification.UTILITY)

        mid = classifier.classify_from_content(small_src, "hub.py", fan_in=8, parse_result=parse)
        self.assertEqual(mid.classification, classifier.Classification.HIGH_COMPLEXITY)
        self.assertTrue(mid.verification_required)

        high = classifier.classify_from_content(small_src, "hub.py", fan_in=16, parse_result=parse)
        self.assertEqual(high.classification, classifier.Classification.CRITICAL)
        self.assertTrue(high.verification_required)


class ParserTests(unittest.TestCase):
    def setUp(self):
        self.temp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(self.temp, ignore_errors=True))

    def test_python_uses_the_stdlib_parser(self):
        result = parse_file(_write(self.temp, "mod.py", PYTHON))
        self.assertIn("parser=stdlib-ast", result.notes)
        self.assertEqual([c.name for c in result.classes], ["Loader"])
        self.assertEqual([m.name for m in result.classes[0].methods], ["read"])
        self.assertIn("helper", [f.name for f in result.functions])

    @unittest.skipUnless(HAVE_TREE_SITTER, "tree-sitter not installed")
    def test_typescript_finds_the_class_and_its_members(self):
        result = parse_file(_write(self.temp, "svc.ts", TYPESCRIPT))
        self.assertIn("UserService", [c.name for c in result.classes])
        self.assertIn("UserService", result.exported_symbols)
        # Members too. Asserting only the class name was the gap that let a
        # reader ship with no member extraction at all: snapshot.py then
        # recorded one span for the whole class, so an edit to one method was
        # indistinguishable from an edit to any other, and every overload
        # collapsed into nothing to key a span on.
        service = next(c for c in result.classes if c.name == "UserService")
        self.assertEqual(
            {m.name for m in service.methods}, {"constructor", "get", "onUser"}
        )

    @unittest.skipUnless(HAVE_TREE_SITTER, "tree-sitter not installed")
    def test_typescript_tree_sitter_sees_arrow_methods_and_const_functions(self):
        result = parse_file(_write(self.temp, "svc.ts", TYPESCRIPT))
        self.assertIn("parser=tree-sitter (ts)", result.notes)
        service = next(c for c in result.classes if c.name == "UserService")
        self.assertIn("get", [m.name for m in service.methods])
        self.assertIn("onUser", [m.name for m in service.methods])
        self.assertIn("makeService", [f.name for f in result.functions])
        self.assertEqual(
            {c.kind for c in result.classes}, {"class", "interface", "enum", "type-alias"}
        )

    @unittest.skipUnless(HAVE_TREE_SITTER, "tree-sitter not installed")
    def test_java_finds_the_class(self):
        result = parse_file(_write(self.temp, "Svc.java", JAVA))
        self.assertIn("Svc", [c.name for c in result.classes])

    @unittest.skipUnless(HAVE_TREE_SITTER, "tree-sitter not installed")
    def test_java_tree_sitter_sees_nested_types_and_multiline_methods(self):
        result = parse_file(_write(self.temp, "Svc.java", JAVA))
        names = [c.name for c in result.classes]
        self.assertIn("Svc.Inner", names)
        self.assertIn("Svc.Listener", names)
        outer = next(c for c in result.classes if c.name == "Svc")
        self.assertEqual({m.name for m in outer.methods}, {"toString", "put"})
        listener = next(c for c in result.classes if c.name == "Svc.Listener")
        self.assertEqual(listener.kind, "interface")

    @unittest.skipUnless(HAVE_TREE_SITTER, "tree-sitter not installed")
    def test_rust_finds_struct_and_trait(self):
        result = parse_file(_write(self.temp, "lib.rs", RUST))
        names = [c.name for c in result.classes]
        self.assertIn("Store", names)
        self.assertIn("Repo", names)
        self.assertIn("MAX", result.constants)

    @unittest.skipUnless(HAVE_TREE_SITTER, "tree-sitter not installed")
    def test_cli_output_lists_each_import_module_once(self):
        source = _write(self.temp, "Svc.java", JAVA)
        completed = subprocess.run(
            [sys.executable, "-m", "daodan.core.ast_parser", str(source)],
            cwd=SCRIPTS.parents[1],
            check=True,
            capture_output=True,
            text=True,
        )
        payload = json.loads(completed.stdout)
        external = payload["imports"]["external"]
        self.assertEqual(len(external), len(set(external)), external)


class TreeSitterSpanTests(unittest.TestCase):
    """Tree-sitter knows where every symbol ends, and the result must say so.

    Without an end line snapshot.py spans a symbol to the line before the next
    one, so code between two symbols counts as the first one's body and an edit
    there re-derives claims about a symbol that did not change. Python carried
    exact ends from the stdlib parser; every Tree-sitter adapter had the same
    fact in each node and dropped it.
    """

    def setUp(self):
        self.temp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.temp, ignore_errors=True)

    @unittest.skipUnless(HAVE_TREE_SITTER, "tree-sitter not installed")
    def test_every_symbol_carries_its_last_line(self):
        cases = [
            ("svc.js", JS_SPANS, {
                ("Store", "class"): (1, 5),
                ("Store.get", "method"): (2, 4),
                ("load", "function"): (7, 9),
                ("save", "function"): (11, 13),
            }),
            ("svc.ts", TS_SPANS, {
                ("Repo", "interface"): (1, 3),
                ("Status", "enum"): (4, 6),
                ("Handler", "type-alias"): (7, 9),
                ("Cache", "class"): (10, 14),
                ("Cache.clear", "method"): (11, 13),
            }),
            ("Svc.java", JAVA_SPANS, {
                ("Svc", "class"): (1, 8),
                ("Svc.put", "method"): (2, 4),
                ("Svc.Listener", "interface"): (5, 7),
                ("Svc.Listener.on", "method"): (6, 6),
            }),
            ("lib.rs", RUST_SPANS, {
                ("Store", "struct"): (1, 3),
                ("Store", "impl"): (4, 8),
                ("Store.len", "method"): (5, 7),
                ("Repo", "trait"): (9, 11),
                ("Repo.get", "method"): (10, 10),
                ("load", "function"): (12, 14),
                ("inner", "mod"): (15, 17),
                ("Id", "type-alias"): (18, 18),
            }),
        ]
        for name, source, expected in cases:
            with self.subTest(name):
                result = parse_file(_write(self.temp, name, source))
                self.assertTrue(result.notes[0].startswith("parser=tree-sitter"), result.notes)
                spans = _spans(result)
                for key, span in expected.items():
                    self.assertEqual(spans.get(key), span, key)


class GrammarPackFailureTests(unittest.TestCase):
    """An installed grammar pack that fails is not a missing one.

    The 2026-10-10 analysis-speed pilot ran the scripts where the pack's
    grammar cache resolved to an empty directory. Its get_parser tried a
    download, raised DownloadError, and the loader, which caught only import
    and version errors, let it through: parse_file crashed, and snapshot.py
    recorded every JavaScript file with no symbols at all.
    """

    def setUp(self):
        self.temp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.temp, ignore_errors=True)
        # The loader caches per process: drop the real entries now and the
        # fake pack's entries once the real modules are back.
        get_parser.cache_clear()
        self.addCleanup(get_parser.cache_clear)
        # The pinned release is in Daodan's cache: what fails is the pack.
        from daodan.core.languages import _treesitter

        for name, value in (("place_grammars", lambda *args: None), ("_user_pack_home", lambda: None)):
            patcher = mock.patch.object(_treesitter, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def _install(self, pack) -> None:
        # None in sys.modules makes an import raise ImportError, which keeps
        # the per-grammar strategy out of the way wherever it is installed.
        patcher = mock.patch.dict(
            sys.modules, {"tree_sitter_language_pack": pack, "tree_sitter": None}
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_a_pack_that_cannot_fetch_a_grammar_reads_nothing_and_says_why(self):
        pack, _calls = _unreachable_grammar_pack()
        self._install(pack)
        for name, source in (("svc.js", JS_SPANS), ("svc.ts", TS_SPANS), ("Svc.java", JAVA_SPANS),
                             ("lib.rs", RUST_SPANS)):
            with self.subTest(name):
                result = parse_file(_write(self.temp, name, source))
                self.assertEqual(result.notes[0], "parser=none")
                self.assertEqual((result.classes, result.functions, result.imports), ([], [], []))
                self.assertTrue(
                    any(n.startswith("tree-sitter unavailable: DownloadError") for n in result.notes),
                    result.notes,
                )

    def test_a_failed_grammar_fetch_is_not_retried_for_every_file(self):
        pack, calls = _unreachable_grammar_pack()
        self._install(pack)
        parse_file(_write(self.temp, "a.js", JS_SPANS))
        parse_file(_write(self.temp, "b.js", JS_SPANS))
        self.assertEqual(calls, ["javascript"])

    def test_a_pack_that_is_not_installed_reads_nothing_and_says_no_grammar(self):
        self._install(None)
        result = parse_file(_write(self.temp, "svc.js", JS_SPANS))
        self.assertEqual(result.notes[0], "parser=none")
        self.assertEqual(result.classes, [])
        self.assertIn("tree-sitter unavailable: no tree-sitter grammar installed", result.notes)


class UsageFinderTests(unittest.TestCase):
    def test_finds_import_and_reference(self):
        temp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(temp, ignore_errors=True))
        _write(temp, "core.py", "class Engine:\n    pass\n")
        _write(temp, "app.py", "from core import Engine\n\nengine = Engine()\n")
        result = find_all_usages("Engine", temp / "core.py", temp)
        self.assertGreaterEqual(len(result.usages), 2)
        self.assertTrue(any("app.py" in str(u) for u in result.usages), result.usages)

    def test_a_usage_under_a_dot_directory_is_not_reported(self):
        temp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(temp, ignore_errors=True))
        _write(temp, "core.py", "class Engine:\n    pass\n")
        _write(temp, "app.py", "from core import Engine\n\nengine = Engine()\n")
        _write(temp, ".daodan/runs/r1/replay.py", "from core import Engine\n\nengine = Engine()\n")
        files = {Path(u.file_path).as_posix() for u in find_all_usages("Engine", temp / "core.py", temp).usages}
        self.assertTrue([f for f in files if f.endswith("/app.py")], files)
        self.assertFalse([f for f in files if "/.daodan/" in f], files)

    def test_an_importer_under_a_dot_directory_is_not_reported(self):
        temp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(temp, ignore_errors=True))
        _write(temp, "core.py", "class Engine:\n    pass\n")
        _write(temp, "app.py", "from core import Engine\n\nengine = Engine()\n")
        _write(temp, ".daodan/runs/r1/replay.py", "from core import Engine\n\nengine = Engine()\n")
        importers = find_all_usages("Engine", temp / "core.py", temp).importing_modules
        self.assertTrue([m for m in importers if m.endswith("app.py")], importers)
        self.assertFalse([m for m in importers if ".daodan" in m], importers)

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_a_usage_in_a_file_git_ignores_is_not_reported(self):
        temp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(temp, ignore_errors=True))
        subprocess.run(["git", "-C", str(temp), "init", "-q"], check=True, capture_output=True)
        _write(temp, ".gitignore", "generated/\n")
        _write(temp, "core.py", "class Engine:\n    pass\n")
        _write(temp, "app.py", "from core import Engine\n\nengine = Engine()\n")
        _write(temp, "generated/replay.py", "from core import Engine\n\nengine = Engine()\n")
        files = {Path(u.file_path).as_posix() for u in find_all_usages("Engine", temp / "core.py", temp).usages}
        self.assertTrue([f for f in files if f.endswith("/app.py")], files)
        self.assertFalse([f for f in files if "/generated/" in f], files)

    def test_batch_usage_lookup_matches_individual_results(self):
        from daodan.core.usage_finder import find_all_usages_batch

        temp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(temp, ignore_errors=True))
        _write(temp, "core.py", "class Engine:\n    pass\n\ndef start_engine():\n    pass\n")
        _write(temp, "app.py", "from core import Engine, start_engine\n\ne = Engine()\nstart_engine()\n")
        batched = find_all_usages_batch(["Engine", "start_engine"], temp / "core.py", temp)
        self.assertIn("Engine", batched)
        self.assertIn("start_engine", batched)
        self.assertGreaterEqual(len(batched["Engine"].usages), 2)
        self.assertGreaterEqual(len(batched["start_engine"].usages), 2)
        self.assertTrue(any(m.endswith("app.py") for m in batched["Engine"].importing_modules))


class AstDepthAndAccuracyTests(unittest.TestCase):
    def setUp(self):
        self.temp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.temp, ignore_errors=True)

    @unittest.skipUnless(HAVE_TREE_SITTER, "tree-sitter not installed")
    def test_typescript_reuses_ast_and_detects_syntax_errors(self):
        broken = _write(self.temp, "broken.ts", "export function broken(a: number {\n  return a;\n}\n")
        res = parse_file(broken)
        self.assertTrue(any(n.startswith("syntax error:") for n in res.notes), res.notes)

    @unittest.skipUnless(HAVE_TREE_SITTER, "tree-sitter not installed")
    def test_nested_classes_and_enums_are_extracted_in_java_and_rust(self):
        java_src = (
            "package com.acme;\n"
            "public class Outer {\n"
            "    public enum Mode {\n"
            "        FAST, SAFE;\n"
            "        public boolean isFast() { return this == FAST; }\n"
            "    }\n"
            "}\n"
        )
        j_res = parse_file(_write(self.temp, "Outer.java", java_src))
        j_classes = {c.name: c for c in j_res.classes}
        self.assertIn("Outer.Mode", j_classes)
        self.assertIn("FAST", j_classes["Outer.Mode"].class_variables)
        self.assertIn("isFast", [m.name for m in j_classes["Outer.Mode"].methods])

        rust_src = (
            "pub mod network {\n"
            "    pub struct Client {\n"
            "        pub timeout: u64,\n"
            "    }\n"
            "    impl Client {\n"
            "        pub fn connect(&self) -> bool { true }\n"
            "    }\n"
            "}\n"
        )
        r_res = parse_file(_write(self.temp, "lib.rs", rust_src))
        r_classes = {(c.name, c.kind): c for c in r_res.classes}
        self.assertIn(("network.Client", "struct"), r_classes)
        self.assertIn(("network.Client", "impl"), r_classes)
        self.assertIn("connect", [m.name for m in r_classes[("network.Client", "impl")].methods])

    def test_sql_ignores_ddl_inside_comments_and_strings(self):
        sql_src = (
            "-- CREATE TABLE fake_comment_table (id INT);\n"
            "/* CREATE VIEW fake_block_view AS SELECT 1; */\n"
            "CREATE TABLE real_orders (\n"
            "    id INT PRIMARY KEY,\n"
            "    note VARCHAR(100) DEFAULT 'CREATE TABLE fake_literal (x INT)'\n"
            ");\n"
        )
        res = parse_file(_write(self.temp, "schema.sql", sql_src))
        names = [c.name for c in res.classes]
        self.assertEqual(names, ["real_orders"])

    def test_thread_local_parsers_isolate_threads(self):
        import threading
        from daodan.core.languages._treesitter import get_parser

        results = []

        def worker():
            results.append(get_parser("javascript"))

        t1 = threading.Thread(target=worker)
        t2 = threading.Thread(target=worker)
        t1.start()
        t2.start()
        t1.join()
        t2.join()
        self.assertEqual(len(results), 2)
        if results[0] is not None and results[1] is not None:
            self.assertIsNot(results[0][0], results[1][0])
            self.assertIs(results[0][1], results[1][1])


class DocReviewTests(unittest.TestCase):
    def test_a_project_without_markers_is_not_shouted_at(self):
        temp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(temp, ignore_errors=True))
        docs = temp / "docs"
        docs.mkdir()
        _write(docs, "guide.md", "# Guide\n\nPlain documentation with no markers.\n")
        import os
        completed = subprocess.run(
            [sys.executable, "-m", "daodan.core.doc_review", "scan", "--path", "docs"],
            cwd=temp,
            env={**os.environ, "PYTHONPATH": str(SCRIPTS.parents[1])},
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertNotIn("ALL DOCUMENTATION SHOULD BE CONSIDERED UNVERIFIED", completed.stdout)
        self.assertIn("does not use the", completed.stdout)
        self.assertIn("not used by this project", completed.stdout)
        self.assertNotIn("Phase 8", completed.stdout + completed.stderr)

    def _docs_with_a_hidden_vault(self):
        from daodan.core.doc_review import DocReviewer

        temp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(temp, ignore_errors=True))
        _write(temp, "docs/guide.md", "# Guide\n\nPlain documentation.\n")
        _write(
            temp,
            "docs/.obsidian/note.md",
            "# Note\n\nSee [the plan](missing-plan.md). Checked [VERIFIED: src/gone.py::gone].\n",
        )
        return DocReviewer(str(temp))

    def test_a_scan_does_not_count_documents_under_a_dot_directory(self):
        self.assertEqual(self._docs_with_a_hidden_vault().scan("docs/").total_files, 1)

    def test_link_validation_does_not_read_documents_under_a_dot_directory(self):
        self.assertEqual(self._docs_with_a_hidden_vault().validate_links("docs/"), [])

    def test_marker_validation_does_not_read_documents_under_a_dot_directory(self):
        self.assertEqual(self._docs_with_a_hidden_vault().validate_markers("docs/"), [])


class CommentAnalysisTests(unittest.TestCase):
    def test_analyze_runs_on_a_python_file(self):
        temp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(temp, ignore_errors=True))
        source = _write(temp, "mod.py", '"""Module docstring."""\n\n# increment x\nx = 1\n')
        completed = subprocess.run(
            [sys.executable, "-m", "daodan.core.rewrite_comments", "analyze", str(source), "--report"],
            cwd=SCRIPTS.parents[1],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("Comment Analysis", completed.stdout)

    def test_a_recursive_scan_skips_source_under_a_dot_directory(self):
        temp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(temp, ignore_errors=True))
        _write(temp, "src/mod.py", '"""Module docstring."""\n\n# increment x\nx = 1\n')
        _write(temp, ".cache/copy.py", '"""Module docstring."""\n\n# increment x\nx = 1\n')
        completed = subprocess.run(
            [sys.executable, "-m", "daodan.core.rewrite_comments", "scan", str(temp), "--recursive", "--json"],
            cwd=SCRIPTS.parents[1],
            check=True,
            capture_output=True,
            text=True,
        )
        scanned = [Path(entry["file"]).as_posix() for entry in json.loads(completed.stdout)["files"]]
        self.assertEqual(len(scanned), 1, scanned)
        self.assertTrue(scanned[0].endswith("src/mod.py"), scanned)


if __name__ == "__main__":
    unittest.main()
