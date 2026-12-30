"""The snapshot in two writes, the inventory and the reading (`docs/specs/pipeline-contract.md`, «Order and dependencies»).

`read_project` stages the inventory and reads it: the reading takes the files and their language from the inventory and
keeps its rows. Proof 1 of 8.10 compared that with the single pass (`build_manifest`), removed on 24 November 2026; what is
compared now is the reading with `read_project` and with the JSON snapshot, and the inventory's order with the walk's.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"
from daodan.core import snapshot  # noqa: E402
from daodan.core import snapshot_store  # noqa: E402

FIXTURES = Path(__file__).resolve().parent / "fixtures"
GRAPHS = sorted(path for base in ("code-graph", "css-graph", "clang-reader")
                for path in (FIXTURES / base).iterdir() if path.is_dir())


def _keys(store) -> list[str]:
    return sorted((set(store.metadata) | {"files"}) - {"created_at", "metrics"})


class SnapshotSplitTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="map-split-")
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()

    def tree(self, fixture: Path) -> Path:
        root = self.base / fixture.parent.name / fixture.name
        shutil.copytree(fixture, root)
        return root

    def test_inventory_then_reading_is_what_read_project_writes_in_both_formats_and_keeps_the_walk(self):
        """On the graph fixtures: the inventory lists the files in the walk's order, and its reading, `read_project` (the
        two writes in one call) and the JSON snapshot have the same keys and the same logical digest."""
        from daodan.core import file_inventory
        for fixture in GRAPHS:
            with self.subTest(fixture=f"{fixture.parent.name}/{fixture.name}"):
                root = self.tree(fixture)
                inventory, split, together, as_json = (root.parent / f"{root.name}.{name}" for name in
                                                       ("inventory.sqlite", "split.sqlite", "together.sqlite", "json"))
                file_inventory.write(root, inventory)
                with snapshot_store.open_snapshot(inventory) as store:
                    self.assertEqual(store.file_count, 0, "the inventory holds no reading")
                    rows = dict(store.iter_inventory())
                top = snapshot.repo_root(root).resolve()
                self.assertEqual(list(rows), [snapshot.relative_to_root(path, top) for path in snapshot.iter_files(root)])
                snapshot.write_reading(inventory, split)
                snapshot.read_project(root, together)
                snapshot.read_project(root, as_json, format="json")
                seen = {}
                for name, path in (("split", split), ("together", together), ("json", as_json)):
                    with snapshot_store.open_snapshot(path) as store:
                        keys = _keys(store)
                        seen[name] = (set(keys), snapshot_store.logical_digest(store, keys=keys))
                        if name == "split":
                            entries = dict(store.iter_files())
                            self.assertEqual(dict(store.iter_inventory()), rows, "the store keeps the inventory it read")
                self.assertEqual(seen["together"], seen["split"])
                self.assertEqual(seen["json"], seen["split"])
                self.assertEqual(sorted(entries), sorted(rows), "every file of the inventory")
                for path, row in rows.items():  # the reading measures the bytes again: the inventory's numbers hold
                    self.assertEqual({key: row[key] for key in ("size", "mtime", "raw_hash")},
                                     {key: entries[path][key] for key in ("size", "mtime", "raw_hash")}, path)

    def test_the_reading_takes_files_and_language_from_the_inventory(self):
        from daodan.core import file_inventory
        root = self.base / "tree"
        root.mkdir()
        (root / "shape.h").write_text("int area(int side);\n", encoding="utf-8")
        (root / "main.py").write_text("def main():\n    return 1\n", encoding="utf-8")
        inventory, out = self.base / "inventory.sqlite", self.base / "manifest.sqlite"
        detect = file_inventory.detect_language
        with mock.patch.object(file_inventory, "detect_language",
                               side_effect=lambda path, text: "cpp" if path.suffix == ".h" else detect(path, text)):
            file_inventory.write(root, inventory)
        with mock.patch.object(snapshot, "iter_files", side_effect=AssertionError("the reading walked the tree")), \
                mock.patch.object(snapshot, "detect_language", side_effect=AssertionError("the reading chose a language")):
            snapshot.write_reading(inventory, out)
        with snapshot_store.open_snapshot(out) as store:
            self.assertEqual(sorted(store.iter_paths()), ["main.py", "shape.h"])
            self.assertEqual(store.get_file("shape.h")["language"], "cpp")
            self.assertEqual(store.get_file("shape.h")["parser_profile"], snapshot.parser_profile(root / "shape.h", "cpp"))
            self.assertEqual(store.get_file("main.py")["language"], "python")

    def test_the_header_counts_the_files_no_reader_reads_by_linguists_name_and_type(self):
        """`.nim` stays outside the inventory. Ruby and PHP are inventoried only for the stack, and so is Zig, whose
        suffix a rule of Stack Analyzer gives (`source_files.is_stack_file`). All are counted from their names alone: a suffix several languages list stays under the suffix, a name Linguist
        does not give is `Unknown`, and a file Daodan reads is not counted."""
        from daodan.core import file_inventory
        root = self.base / "tree"
        root.mkdir()
        for name in ("app.rb", "lib.rb", "app.zig", "app.nim", "index.php", "main.py", "data.xyzzy", "Dockerfile", "docs/guide.txt"):
            (root / name).parent.mkdir(exist_ok=True)
            (root / name).write_text("x = 1\n", encoding="utf-8")
        inventory = self.base / "inventory.sqlite"
        header = file_inventory.write(root, inventory)
        self.assertEqual(header["excluded"], [{"path": "docs/", "why": "documentation"}])  # Linguist's `^[Dd]ocs?/`
        with snapshot_store.open_snapshot(inventory) as store:
            rows = dict(store.iter_inventory())
        self.assertIn("app.rb", rows)
        self.assertIn("app.zig", rows)  # no reader of Daodan's reads Zig: the row is for the stack step
        self.assertNotIn("app.nim", rows)
        self.assertEqual(header["metrics"]["files_read"], len(rows))  # `.nim` and `.xyzzy` are not among the reads
        self.assertEqual(header["unread"]["Zig"], {"type": "programming", "files": 1})
        self.assertEqual(header["unread"]["Nim"], {"type": "programming", "files": 1})
        self.assertEqual(header["unread"]["Ruby"], {"type": "programming", "files": 2})
        self.assertEqual(header["unread"][".php"], {"type": "programming", "files": 1, "candidates": ["Hack", "PHP"]})
        self.assertEqual(header["unread"]["Unknown"], {"type": "Unknown", "files": 1})
        self.assertNotIn("Python", header["unread"])
        split = self.base / "manifest.sqlite"
        snapshot.write_reading(inventory, split)
        with snapshot_store.open_snapshot(split) as store:
            self.assertEqual(store.get("unread"), header["unread"], "the snapshot keeps what the inventory counted")
            self.assertEqual(store.get("excluded"), header["excluded"], "and what it left out")

    def test_a_file_changed_between_the_two_writes_is_recorded_as_read(self):
        from daodan.core import file_inventory
        root = self.base / "tree"
        root.mkdir()
        (root / "one.py").write_text("VALUE = 1\n", encoding="utf-8")
        inventory, out = self.base / "inventory.sqlite", self.base / "manifest.sqlite"
        file_inventory.write(root, inventory)
        (root / "one.py").write_text("VALUE = 22\n\ndef later():\n    return VALUE\n", encoding="utf-8")
        snapshot.write_reading(inventory, out)
        with snapshot_store.open_snapshot(out) as store:
            entry = store.get_file("one.py")
            row = dict(store.iter_inventory())["one.py"]
        data = (root / "one.py").read_bytes()
        self.assertEqual(entry["raw_hash"], hashlib.sha256(data).hexdigest())
        self.assertIn("later", entry["symbols"])
        self.assertEqual({key: row[key] for key in ("size", "mtime", "raw_hash", "language")},
                         {key: entry[key] for key in ("size", "mtime", "raw_hash", "language")})

    def test_combined_read_reuses_inventory_bytes_with_a_bounded_capture(self):
        root = self.base / "proj"
        root.mkdir()
        for name in ("a.py", "b.py"):
            (root / name).write_bytes(b"pass\n")
        with mock.patch.object(snapshot, "CAPTURE_BYTES", 5):
            report = snapshot.read_project(root, self.base / "snapshot.sqlite")
        self.assertEqual(report["metrics"]["files_read"], 2)
        self.assertEqual(report["metrics"]["reading_files_read"], 1)
        self.assertEqual(report["metrics"]["reading_source_bytes_read"], 5)

    def test_missing_source_after_inventory_is_a_reading_gap(self):
        from daodan.core import file_inventory
        root = self.base / "proj"
        root.mkdir()
        source = root / "main.py"
        source.write_bytes(b"pass\n")
        inventory, out = self.base / "inventory.sqlite", self.base / "snapshot.sqlite"
        file_inventory.write(root, inventory)
        source.unlink()
        report = snapshot.write_reading(inventory, out)
        self.assertEqual(report["file_count"], 0)
        self.assertEqual([(gap["path"], gap["kind"]) for gap in report["gaps"]],
                         [("main.py", "file_unreadable")])


    def test_a_previous_store_is_reused_only_where_the_file_and_its_language_still_hold(self):
        """Between the two writes one file is edited, one removed, one grows past the size limit: none of them keeps
        its previous entry, even on the bulk copy from a SQLite snapshot. A header from the inventory with another
        language than the previous entry's is read again in the inventory's language."""
        from daodan.core import file_inventory
        root = self.base / "tree"
        root.mkdir()
        for name, text in (("a.py", "A = 1\n"), ("b.py", "B = 1\n"), ("c.py", "C = 1\n"), ("d.py", "D = 1\n"),
                           ("shape.h", "int area(int side);\n")):
            (root / name).write_text(text, encoding="utf-8")
        previous_path, inventory, out = (self.base / f"{name}.sqlite" for name in ("previous", "inventory", "out"))
        snapshot.read_project(root, previous_path)
        detect = file_inventory.detect_language
        with mock.patch.object(file_inventory, "detect_language",
                               side_effect=lambda path, text: "cpp" if path.suffix == ".h" else detect(path, text)):
            file_inventory.write(root, inventory)
        (root / "b.py").write_text("B = 22\n\ndef later():\n    return B\n", encoding="utf-8")
        (root / "c.py").unlink()
        (root / "d.py").write_text("D = 1\n" + "# padding\n" * 50, encoding="utf-8")
        with mock.patch.object(file_inventory, "MAX_FILE_BYTES", 200), \
                snapshot_store.open_snapshot(previous_path) as previous:
            kept = previous.get_file("a.py")
            snapshot.write_reading(inventory, out, previous=previous)
        with snapshot_store.open_snapshot(out) as store:
            files, rows = dict(store.iter_files()), dict(store.iter_inventory())
        self.assertEqual(sorted(files), ["a.py", "b.py", "shape.h"])
        self.assertEqual(sorted(rows), sorted(files))
        self.assertEqual(files["a.py"], kept)
        self.assertEqual(files["b.py"]["raw_hash"], hashlib.sha256((root / "b.py").read_bytes()).hexdigest())
        self.assertIn("later", files["b.py"]["symbols"])
        self.assertEqual(files["shape.h"]["language"], "cpp", "the inventory's language, not the previous entry's")
        for path, entry in files.items():
            self.assertEqual({key: rows[path][key] for key in ("size", "mtime", "raw_hash", "language")},
                             {key: entry[key] for key in ("size", "mtime", "raw_hash", "language")}, path)

    def test_json_and_sqlite_give_the_same_store_and_supplied_content_is_read(self):
        root = self.base / "tree"
        root.mkdir()
        (root / "one.py").write_text("def one():\n    return 1\n", encoding="utf-8")
        (root / "two.py").write_text("def two():\n    return 2\n", encoding="utf-8")
        supplied = {str(root / "two.py"): ("def edited():\n    return 22\n", None)}
        digests = {}
        for format in ("sqlite", "json"):
            with self.subTest(format=format):
                out = self.base / f"manifest.{format}"
                snapshot.read_project(root, out, format=format, parse_results=supplied)
                with snapshot_store.open_snapshot(out) as store:
                    digests[format] = snapshot_store.logical_digest(store, keys=_keys(store))
                    self.assertIn("edited", store.get_file("two.py")["symbols"])
        self.assertEqual(digests["json"], digests["sqlite"])

    def test_a_refused_write_creates_nothing(self):
        out = self.base / "absent" / "deeper" / "manifest.sqlite"
        with self.assertRaisesRegex(ValueError, "does not exist"):
            snapshot.read_project(self.base / "missing", out)
        self.assertFalse((self.base / "absent").exists())

    def test_the_reading_refuses_a_store_that_is_not_an_inventory(self):
        root = self.base / "tree"
        root.mkdir()
        (root / "one.py").write_text("VALUE = 1\n", encoding="utf-8")
        read = self.base / "read.sqlite"
        snapshot.read_project(root, read)
        with self.assertRaisesRegex(ValueError, "inventory"):
            snapshot.write_reading(read, self.base / "again.sqlite")
        self.assertFalse((self.base / "again.sqlite").exists())

    def test_the_reading_is_written_by_read_project_alone(self):
        """One path reads the files (the owner's decision of 24 November 2026): no module of the product calls
        `write_reading` but `snapshot.py`, whose `read_project` stages the inventory and reads it, and none defines, calls
        or exports `build_manifest` (nor the old name of `read_project`), the single pass that read them a second way. The names are found in each module's
        syntax tree (`ast`, Python's own parser)."""
        import ast
        product = SCRIPTS.parent
        found = []
        for path in sorted(product.rglob("*.py")):
            names = {"build_manifest", "write_" + "snapshot"} | (set() if path == Path(snapshot.__file__).resolve() else {"write_reading"})
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                name = (node.name if isinstance(node, (ast.FunctionDef, ast.alias)) else node.attr
                        if isinstance(node, ast.Attribute) else node.id if isinstance(node, ast.Name)
                        else node.value if isinstance(node, ast.Constant) else None)
                if name in names:
                    found.append(f"{path.relative_to(product).as_posix()}:{node.lineno} {name}")
        self.assertEqual(found, [])


    def test_what_the_inventory_could_not_read_is_in_the_snapshot_and_is_not_added_while_it_holds(self):
        """A file too large or that cannot be opened is a gap of the published snapshot's header, and no comparison
        calls it added until it can be read."""
        from daodan.core import confinement, file_inventory
        root, out = self.base / "proj", self.base / "out.sqlite"
        root.mkdir()
        (root / "a.py").write_text("A = 1\n", encoding="utf-8")
        (root / "locked.py").write_text("L = 1\n", encoding="utf-8")
        (root / "big.py").write_text("B = 1\n" + "# padding\n" * 50, encoding="utf-8")

        def refusing(real):  # `chmod 000` does not stop root, which runs the tests in a container
            def call(path, *args, **kwargs):
                if path.name == "locked.py":
                    raise PermissionError(13, "Permission denied", str(path))
                return real(path, *args, **kwargs)
            return call

        limits = (mock.patch.object(file_inventory, "MAX_FILE_BYTES", 200), mock.patch.object(snapshot, "MAX_FILE_BYTES", 200))
        with limits[0], limits[1]:
            with mock.patch.object(confinement, "_source_stream", refusing(confinement._source_stream)):
                snapshot.read_project(root, out)
                with snapshot_store.open_snapshot(out) as store:
                    self.assertEqual({(gap["kind"], gap["path"]) for gap in store.metadata["gaps"]},
                                     {("file_unreadable", "locked.py"), ("file_too_large", "big.py")})
                    self.assertEqual(sorted(dict(store.iter_files())), ["a.py"])
                    still = snapshot.compare_files(store, root, verify=True)
            with snapshot_store.open_snapshot(out) as store:
                readable = snapshot.compare_files(store, root, verify=True)
        self.assertEqual((still["added"], still["removed"], still["modified"]), ([], [], []))
        self.assertEqual(readable["added"], ["locked.py"], "it can be read now: the snapshot is behind")

    def test_additional_metadata_cannot_take_the_name_of_the_gaps(self):
        root = self.base / "proj"
        root.mkdir()
        (root / "a.py").write_text("A = 1\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            snapshot.read_project(root, self.base / "out.sqlite", extra_metadata={"gaps": []})

    @unittest.skipIf(sys.platform in ("win32", "darwin"), "the file system refuses a name that is not UTF-8")
    def test_a_name_that_is_not_utf8_is_a_gap_and_the_other_files_are_listed(self):
        """Such a name reaches Python with surrogates: it is not bound to SQLite, and Git is given its bytes."""
        import subprocess
        root, out = self.base / "proj", self.base / "out.sqlite"
        root.mkdir()
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        (root / "a.py").write_text("A = 1\n", encoding="utf-8")
        folder = os.fsencode(root) + b"/caf\xe9"
        os.makedirs(folder + b"/node_modules")  # a dependency folder Git is asked the attributes of
        for name in (os.fsencode(root) + b"/caf\xe9.py", folder + b"/b.py", folder + b"/node_modules/x.js"):
            with open(name, "wb") as stream:
                stream.write(b"B = 1\n")
        snapshot.read_project(root, out)
        with snapshot_store.open_snapshot(out) as store:
            self.assertEqual(sorted(dict(store.iter_files())), ["a.py"])
            self.assertEqual({(gap["kind"], gap["path"]) for gap in store.metadata["gaps"]},
                             {("file_name_not_utf8", "caf\\udce9.py"), ("file_name_not_utf8", "caf\\udce9/b.py")})
            self.assertIn({"path": "caf\\udce9/", "why": "vendored"}, store.metadata["excluded"])
            comparison = snapshot.compare_files(store, root, verify=True)
        self.assertEqual((comparison["added"], comparison["removed"], comparison["modified"]), ([], [], []))

    @unittest.skipUnless(hasattr(os, "mkfifo"), "no FIFO on this system")
    def test_a_file_that_is_not_regular_is_never_opened(self):
        """A FIFO named as source never answers its reader: it is a gap, and neither the inventory nor a comparison
        opens it."""
        from daodan.core import source_files
        root, out = self.base / "proj", self.base / "out.sqlite"
        root.mkdir()
        (root / "a.py").write_text("A = 1\n", encoding="utf-8")
        os.mkfifo(root / "x.py")
        read_bytes = Path.read_bytes

        def read(path):
            self.assertNotEqual(path.name, "x.py", "the FIFO was read")
            return read_bytes(path)

        with mock.patch.object(Path, "read_bytes", read), \
                mock.patch.object(source_files, "open", side_effect=AssertionError("the FIFO was opened"), create=True):
            snapshot.read_project(root, out)
            with snapshot_store.open_snapshot(out) as store:
                self.assertEqual(sorted(dict(store.iter_files())), ["a.py"])
                self.assertIn(("file_unreadable", "x.py"), {(gap["kind"], gap["path"]) for gap in store.metadata["gaps"]})
                self.assertNotIn("excluded_unknown", store.metadata, "Git told the binary files apart")
                comparison = snapshot.compare_files(store, root, verify=True)
        self.assertEqual((comparison["added"], comparison["removed"], comparison["modified"]), ([], [], []))

    def test_a_directory_that_cannot_be_listed_is_a_gap(self):
        root, out = self.base / "proj", self.base / "out.sqlite"
        (root / "locked").mkdir(parents=True)
        (root / "a.py").write_text("A = 1\n", encoding="utf-8")
        (root / "locked/b.py").write_text("B = 1\n", encoding="utf-8")
        scandir = os.scandir

        def refusing(path="."):  # `chmod 000` does not stop root, which runs the tests in a container
            if Path(os.fsdecode(path)).name == "locked":
                raise PermissionError(13, "Permission denied", os.fsdecode(path))
            return scandir(path)

        with mock.patch.object(os, "scandir", refusing):
            snapshot.read_project(root, out)
        with snapshot_store.open_snapshot(out) as store:
            self.assertEqual(sorted(dict(store.iter_files())), ["a.py"])
            self.assertEqual([(gap["kind"], gap["path"]) for gap in store.metadata["gaps"]],
                             [("directory_unreadable", "locked")])

    def test_tampered_file_json_cache_falls_back_cleanly_without_crashing(self):
        import sqlite3

        root = self.base / "proj"
        root.mkdir()
        (root / "a.py").write_text("def a():\n    return 1\n", encoding="utf-8")
        (root / "b.py").write_text("def b():\n    return 2\n", encoding="utf-8")
        prev_path, out_path = self.base / "prev.sqlite", self.base / "out.sqlite"
        snapshot.read_project(root, prev_path)
        conn = sqlite3.connect(prev_path)
        try:
            conn.execute("DELETE FROM file_json_cache WHERE path='a.py'")
            conn.commit()
        finally:
            conn.close()
        with snapshot_store.open_snapshot(prev_path) as previous:
            self.assertIsNone(previous.verified_reusable_headers())
            snapshot.read_project(root, out_path, previous=previous)
        with snapshot_store.open_snapshot(out_path) as store:
            self.assertEqual(sorted(store.iter_paths()), ["a.py", "b.py"])
            self.assertIn("a", store.get_file("a.py")["symbols"])
            self.assertIn("b", store.get_file("b.py")["symbols"])

    def test_tsconfig_base_edit_invalidates_incremental_semantic_imports(self):
        from daodan.core.languages import _treesitter

        if _treesitter.get_parser("typescript") is None:
            self.skipTest("typescript grammar unavailable")
        root = self.base / "ts_base"
        for rel, text in (
            ("tsconfig.json", '{"extends": "./tsconfig.base.json"}\n'),
            ("tsconfig.base.json", '{"compilerOptions": {"baseUrl": ".", "paths": {"@core/*": ["v1/*"]}}}\n'),
            ("v1/util.ts", "export function compute() { return 1; }\n"),
            ("v2/util.ts", "export function compute() { return 2; }\n"),
            ("app.ts", 'import { compute } from "@core/util";\nexport function run() { return compute(); }\n'),
        ):
            target = root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        snap, inc, clean = self.base / "s1.sqlite", self.base / "inc.sqlite", self.base / "clean.sqlite"
        snapshot.read_project(root, snap)
        (root / "tsconfig.base.json").write_text(
            '{"compilerOptions": {"baseUrl": ".", "paths": {"@core/*": ["v2/*"]}}}\n',
            encoding="utf-8",
        )
        with snapshot_store.open_snapshot(snap) as previous:
            snapshot.read_project(root, inc, previous=previous)
        snapshot.read_project(root, clean)
        for query in (
            "SELECT module, target FROM sem_modules WHERE file='app.ts' ORDER BY module, target",
            "SELECT resolution, target_id FROM sem_references WHERE file='app.ts' AND kind='call' ORDER BY id",
        ):
            with snapshot_store.open_snapshot(inc) as left, snapshot_store.open_snapshot(clean) as right:
                got = left.connection.execute(query).fetchall()
                expected = right.connection.execute(query).fetchall()
                self.assertEqual(got, expected, query)
        with snapshot_store.open_snapshot(inc) as store:
            targets = [r[0] for r in store.connection.execute(
                "SELECT target FROM sem_modules WHERE file='app.ts' AND module='@core/util'"
            )]
            self.assertEqual(targets, ["v2/util.ts"])

    def test_two_hop_python_mro_edit_invalidates_transitive_child_references(self):
        root = self.base / "mro"
        root.mkdir()
        (root / "grand.py").write_text("class Grand:\n    def action(self):\n        return 1\n", encoding="utf-8")
        (root / "parent.py").write_text("from grand import Grand\n\nclass Parent(Grand):\n    pass\n", encoding="utf-8")
        (root / "child.py").write_text(
            "from parent import Parent\n\nclass Child(Parent):\n    def run(self):\n        return self.action()\n",
            encoding="utf-8",
        )
        snap, inc, clean = self.base / "m1.sqlite", self.base / "m_inc.sqlite", self.base / "m_clean.sqlite"
        snapshot.read_project(root, snap)
        with snapshot_store.open_snapshot(snap) as store:
            before = store.connection.execute(
                "SELECT resolution, target_id FROM sem_references "
                "WHERE file='child.py' AND kind='call' AND last_name='action'"
            ).fetchall()
            self.assertEqual(len(before), 1)
            self.assertEqual(before[0][0], "resolved")
            self.assertTrue(before[0][1].startswith("grand.py::"))
        (root / "grand.py").write_text(
            "class Grand:\n    def renamed_action(self):\n        return 1\n", encoding="utf-8"
        )
        with snapshot_store.open_snapshot(snap) as previous:
            snapshot.read_project(root, inc, previous=previous)
        snapshot.read_project(root, clean)
        query = ("SELECT resolution, target_id FROM sem_references "
                 "WHERE file='child.py' AND kind='call' AND last_name='action'")
        with snapshot_store.open_snapshot(inc) as left, snapshot_store.open_snapshot(clean) as right:
            got = left.connection.execute(query).fetchall()
            expected = right.connection.execute(query).fetchall()
        self.assertEqual(got, expected)
        self.assertEqual(got, [("unresolved", None)])

    def test_kotlin_declaring_fallback_invalidates_importers_on_duplicate_declaration(self):
        from daodan.core.languages import _treesitter

        if _treesitter.get_parser("kotlin") is None:
            self.skipTest("kotlin grammar unavailable")
        root = self.base / "kt_decl"
        (root / "src").mkdir(parents=True)
        (root / "src/Ledger.kt").write_text(
            "package demo.core\n\nfun record(amount: Int): Boolean {\n    return true\n}\n", encoding="utf-8"
        )
        (root / "src/Extra.kt").write_text("package demo.other\n\nfun unused(): Int = 1\n", encoding="utf-8")
        (root / "src/Invoice.kt").write_text(
            "package demo.billing\n\nimport demo.core.record\n\nfun run(): Boolean {\n    return record(10)\n}\n",
            encoding="utf-8",
        )
        snap, inc, clean = self.base / "k1.sqlite", self.base / "k_inc.sqlite", self.base / "k_clean.sqlite"
        snapshot.read_project(root, snap)
        with snapshot_store.open_snapshot(snap) as store:
            before = store.connection.execute(
                "SELECT resolution, target_id FROM sem_references "
                "WHERE file='src/Invoice.kt' AND kind='call' AND last_name='record'"
            ).fetchall()
            self.assertEqual(len(before), 1)
            self.assertEqual(before[0][0], "resolved")
            self.assertTrue(before[0][1].startswith("src/Ledger.kt::"))
        (root / "src/Extra.kt").write_text(
            "package demo.other\n\nfun record(amount: Int): Boolean {\n    return false\n}\n", encoding="utf-8"
        )
        with snapshot_store.open_snapshot(snap) as previous:
            snapshot.read_project(root, inc, previous=previous)
        snapshot.read_project(root, clean)
        for query in (
            "SELECT module, target FROM sem_modules WHERE file='src/Invoice.kt' ORDER BY module, target",
            "SELECT resolution, target_id FROM sem_references WHERE file='src/Invoice.kt' AND kind='call' ORDER BY id",
        ):
            with snapshot_store.open_snapshot(inc) as left, snapshot_store.open_snapshot(clean) as right:
                self.assertEqual(left.connection.execute(query).fetchall(), right.connection.execute(query).fetchall(), query)
        with snapshot_store.open_snapshot(inc) as store:
            after = store.connection.execute(
                "SELECT resolution, target_id FROM sem_references "
                "WHERE file='src/Invoice.kt' AND kind='call' AND last_name='record'"
            ).fetchall()
            self.assertEqual(after, [("unresolved", None)])

    def test_python_newer_reuse_invalidates_when_version_file_removed(self):
        import ast
        from daodan.core.languages import python_newer

        root = self.base / "py_newer"
        root.mkdir()
        (root / ".python-version").write_text("3.99\n", encoding="utf-8")
        (root / "app.py").write_text("def broken(:\n    return 1\n", encoding="utf-8")
        snap1, snap2 = self.base / "pn1.sqlite", self.base / "pn2.sqlite"
        note = "parsed by Python 3.99.0, the interpreter uv provides for 3.99 (.python-version)"
        with mock.patch.object(
            python_newer, "reread",
            return_value={"app.py": (ast.parse("def broken():\n    return 1\n"), note)},
        ):
            snapshot.read_project(root, snap1)
        with snapshot_store.open_snapshot(snap1) as store:
            self.assertEqual(store.get_file("app.py")["status"], "parsed")
        (root / ".python-version").unlink()
        with snapshot_store.open_snapshot(snap1) as previous:
            snapshot.read_project(root, snap2, previous=previous)
        with snapshot_store.open_snapshot(snap2) as store:
            self.assertEqual(store.get_file("app.py")["status"], "parse-error")

    def test_meta_changeset_records_git_head_from_git_commit(self):
        from daodan.core import file_inventory, semantic_store

        root = self.base / "git_head_proj"
        root.mkdir()
        (root / "app.py").write_text("def f():\n    return 1\n", encoding="utf-8")
        snap = self.base / "git_head.sqlite"
        git_meta = {"commit": "deadbeef1234", "branch": "main", "dirty": False}
        with mock.patch.object(file_inventory, "git_info", return_value=git_meta), \
                mock.patch.object(snapshot, "git_info", return_value=git_meta):
            snapshot.read_project(root, snap)
            (root / "app.py").write_text("def f():\n    return 2\n", encoding="utf-8")
            with snapshot_store.open_snapshot(snap) as previous:
                snapshot.read_project(root, snap, previous=previous)
        with snapshot_store.open_snapshot(snap) as store:
            changesets = semantic_store.query_meta_code(store)["changesets"]
        self.assertEqual(len(changesets), 1)
        self.assertEqual(changesets[0]["git_head"], "deadbeef1234")
        self.assertIs(changesets[0]["git_dirty"], False)

    def test_missing_sfc_markup_grammar_does_not_emit_ast_semantics_and_single_parse_reuses_tree(self):
        from daodan.core.languages import _treesitter, get_adapter

        vue_src = (
            '<script setup lang="ts">\nconst count = 1;\nfunction inc() { return count; }\n</script>\n'
            '<template><button @click="inc">{{ count }}</button></template>\n'
            '<style>.btn { color: red; }</style>\n'
        )
        real_get_parser = _treesitter.get_parser

        def without_markup(name):
            return None if name in ("vue", "html") else real_get_parser(name)

        with mock.patch.object(_treesitter, "get_parser", without_markup):
            result = get_adapter("vue").parse(vue_src, "Comp.vue")
            self.assertIsNone(result.semantic)
            self.assertFalse(any(n.startswith("parser=sfc-no-script") for n in result.notes))
            self.assertTrue(any("markup grammar unavailable" in n for n in result.notes))

            root = self.base / "sfc_missing"
            root.mkdir()
            (root / "Comp.vue").write_text(vue_src, encoding="utf-8")
            entry = snapshot.file_entry(root / "Comp.vue")
            if real_get_parser("typescript") is not None:
                self.assertEqual(entry["status"], "parse-error")
            else:
                self.assertEqual(entry["status"], "parse-skipped")
            self.assertNotIn("semantic", entry)

        pair = real_get_parser("vue")
        if pair is not None:
            counted = mock.Mock(wraps=pair[0])
            with mock.patch.object(
                _treesitter, "get_parser",
                lambda name: (counted, pair[1]) if name == "vue" else real_get_parser(name),
            ):
                parsed = get_adapter("vue").parse(vue_src, "Comp.vue")
            self.assertEqual(counted.parse.call_count, 1)
            self.assertTrue(any(c.name == ".btn" for c in parsed.classes))

    def test_change_set_extensionless_and_mixed_citations_plus_single_file_walk_and_jade(self):
        from daodan.core import change_set, source_files
        from daodan.core.tree_scope import Perimeter

        view = change_set._ChangeView(
            {"unchanged": ["keep.py"], "modified": ["src/svc.py", "Dockerfile", ".env"], "added": [], "removed": []},
            {
                "changed": [{"file": "src/svc.py", "symbol": "a", "kind": "function"}],
                "removed": [],
                "renumber": {},
                "fresh": {"src/svc.py": {"symbols": {"a": {}, "b": {}}}},
            },
            [],
        )
        cites, reason = view.judge("- `src/svc.py::b` uses `Dockerfile`.")
        self.assertEqual(reason, "file-modified")
        self.assertIn("Dockerfile", cites)
        self.assertEqual(view.judge("- `src/svc.py::b` in `src/svc.py`.")[1], None)
        env_cites, env_reason = view.judge("- Configured by `.env`.")
        self.assertEqual(env_reason, "file-modified")
        self.assertIn(".env", env_cites)

        root = self.base / "single_file"
        (root / "sub").mkdir(parents=True)
        target_file = root / "a.py"
        target_file.write_text("x = 1\n", encoding="utf-8")
        (root / "sub/b.py").write_text("y = 2\n", encoding="utf-8")
        with mock.patch.object(Perimeter, "walk", side_effect=AssertionError("walked parent directory")):
            self.assertEqual(list(source_files.iter_walked(target_file)), [target_file])

        jade = root / "view.jade"
        jade.write_text("div hello\n", encoding="utf-8")
        self.assertIn("not read: no Pug reader in the product", snapshot.file_entry(jade)["parser_notes"])


if __name__ == "__main__":
    unittest.main()
