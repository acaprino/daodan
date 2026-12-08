"""Binary snapshots preserve facts without retaining the whole inventory."""
from __future__ import annotations

from contextlib import closing
import hashlib
import importlib
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"
from daodan.core import snapshot
from read_manifest import read_manifest  # noqa: E402


class SnapshotStorageTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="map-storage-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        (self.root / "one.py").write_text("VALUE = 7\n\ndef answer():\n    return VALUE\n", encoding="utf-8")

    def api(self):
        self.assertTrue(hasattr(snapshot, "read_project"), "snapshot requires the streaming read_project API")
        return importlib.import_module("daodan.core.snapshot_store")

    def out(self, name="manifest.sqlite"):
        return self.root / ".daodan/map" / name

    def test_default_is_sqlite(self):
        storage = self.api()
        result = snapshot.read_project(self.root, self.out())
        self.assertEqual(self.out().read_bytes()[:16], b"SQLite format 3\x00")
        self.assertEqual(result["metrics"]["parsed_files"], 1)
        with storage.open_snapshot(self.out(), expected_format="sqlite") as store:
            self.assertEqual(store.format, "sqlite")
            self.assertEqual(store.file_count, 1)
            self.assertEqual(store.get_file("one.py")["language"], "python")
            self.assertIsNone(store.get_file("missing.py"))
        with self.assertRaisesRegex(ValueError, "closed"):
            store.get_file("one.py")

    def test_progress_reports_observed_work_and_additional_metadata_is_bound(self):
        storage = self.api()
        events = []
        snapshot.read_project(self.root, self.out(), extra_metadata={"host": {"checkout": "one", "generation": 1}},
                                progress=lambda phase, count: events.append((phase, count)))
        self.assertIn(("reading", 1), events)
        self.assertIn(("parsing", 1), events)
        self.assertEqual(events[-1], ("validating", 1))
        with storage.open_snapshot(self.out()) as store:
            self.assertEqual(store.metadata["host"], {"checkout": "one", "generation": 1})
        before = self.out().read_bytes()
        with self.assertRaisesRegex(ValueError, "metadata"):
            snapshot.read_project(self.root, self.out(), extra_metadata={"root": "foreign"})
        def cancel(phase, count):
            if phase == "reading":
                raise ValueError("cancelled")
        with self.assertRaisesRegex(ValueError, "cancelled"):
            snapshot.read_project(self.root, self.out(), progress=cancel)
        self.assertEqual(self.out().read_bytes(), before)
        self.assertEqual(list(self.out().parent.iterdir()), [self.out()])

    def test_explicit_json_roundtrip_and_reuse(self):
        storage = self.api()
        snapshot.read_project(self.root, self.out("first.json"), format="json")
        self.assertEqual(json.loads(self.out("first.json").read_text())["schema"], snapshot.SCHEMA)
        with storage.open_snapshot(self.out("first.json")) as previous:
            self.assertEqual(previous.format, "json")
            original = previous.get_file("one.py")
            with mock.patch.object(snapshot, "file_entry", side_effect=AssertionError("unchanged file parsed")):
                result = snapshot.read_project(self.root, self.out(), previous=previous)
            self.assertEqual(result["metrics"]["cache_hits"], 1)
        with storage.open_snapshot(self.out()) as current:
            self.assertEqual(current.get_file("one.py"), original)

    def test_unicode_and_fact_order_roundtrip(self):
        storage = self.api()
        (self.root / "caf\u00e9.py").write_text("def caf\u00e9():\n    return '\u4e2d\U0001f600'\n", encoding="utf-8")
        expected = read_manifest(self.root)["files"]
        for format in ("sqlite", "json"):
            out = self.out("facts." + format)
            snapshot.read_project(self.root, out, format=format)
            with storage.open_snapshot(out) as store:
                self.assertEqual(dict(store.iter_files()), expected)
                self.assertEqual(sorted(store.iter_symbols(path="caf\u00e9.py"), key=lambda row: row["name"])[0]["name"], "caf\u00e9")

    def test_unrecognized_header_and_schema_refused(self):
        storage = self.api()
        self.out().parent.mkdir(parents=True, exist_ok=True)
        self.out().write_bytes(b"not a snapshot")
        with self.assertRaises(ValueError):
            storage.open_snapshot(self.out())
        self.out().unlink()
        with closing(sqlite3.connect(self.out())) as database:
            database.execute("PRAGMA user_version=1")
            database.execute("CREATE TABLE unrelated(value)")
        with self.assertRaisesRegex(ValueError, "application|snapshot"):
            storage.open_snapshot(self.out())
        self.out().unlink()
        snapshot.read_project(self.root, self.out())
        with closing(sqlite3.connect(self.out())) as database:
            database.execute("PRAGMA user_version=99")
        with self.assertRaisesRegex(ValueError, "version"):
            storage.open_snapshot(self.out())

    def test_writer_releases_prior_entries(self):
        self.api()
        for number in range(18):
            (self.root / f"entry{number}.py").write_text(f"VALUE = {number}\n")
        original = snapshot.file_entry
        alive, peak = 0, 0
        class Observed(dict):
            def __init__(self, value):
                nonlocal alive, peak
                super().__init__(value)
                alive += 1
                peak = max(peak, alive)
            def __del__(self):
                nonlocal alive
                alive -= 1
        def entry(*args, **kwargs):
            return Observed(original(*args, **kwargs))
        with mock.patch.object(snapshot, "file_entry", side_effect=entry):
            result = snapshot.read_project(self.root, self.out())
        self.assertEqual(result["metrics"]["files_read"], 19)
        self.assertLessEqual(peak, 2, "writer retained previous parsed entries")

    def test_failed_write_preserves_current_and_cleans_temporary(self):
        self.api()
        snapshot.read_project(self.root, self.out())
        before = self.out().read_bytes()
        with mock.patch.object(snapshot, "file_entry", side_effect=RuntimeError("cancelled")):
            with self.assertRaisesRegex(RuntimeError, "cancelled"):
                snapshot.read_project(self.root, self.out())
        self.assertEqual(self.out().read_bytes(), before)
        self.assertEqual([path.name for path in self.out().parent.iterdir()], ["manifest.sqlite"])

    def test_logical_and_artifact_digests_are_distinct_and_streamed(self):
        storage = self.api()
        snapshot.read_project(self.root, self.out())
        with storage.open_snapshot(self.out()) as store:
            logical = {**store.metadata, "files": dict(store.iter_files())}
            for ascii in (True, False):
                expected = hashlib.sha256(json.dumps(logical, sort_keys=True, ensure_ascii=ascii,
                                                    separators=(",", ":")).encode()).hexdigest()
                self.assertEqual(storage.logical_digest(store, ensure_ascii=ascii), expected)
            self.assertEqual(storage.artifact_digest(self.out()), hashlib.sha256(self.out().read_bytes()).hexdigest())
            with mock.patch.object(Path, "read_text", side_effect=AssertionError("whole file text read")):
                self.assertEqual(store.get_file("one.py")["language"], "python")

    def test_unknown_semantic_fields_are_preserved(self):
        storage = self.api()
        original = snapshot.file_entry
        def extra(*args, **kwargs):
            value = original(*args, **kwargs)
            value["semantic"]["_stored_lists"] = ["retained"]
            value["semantic"]["future"] = {"flag": False, "notes": ["one", "two"]}
            return value
        with mock.patch.object(snapshot, "file_entry", side_effect=extra):
            snapshot.read_project(self.root, self.out())
        with storage.open_snapshot(self.out()) as store:
            self.assertEqual(store.get_file("one.py")["semantic"]["_stored_lists"], ["retained"])
            self.assertEqual(store.get_file("one.py")["semantic"]["future"]["flag"], False)

    def test_corrupt_compressed_record_is_refused(self):
        storage = self.api()
        snapshot.read_project(self.root, self.out())
        with closing(sqlite3.connect(self.out())) as database:
            database.execute("UPDATE files SET header=?", (b"znot-valid-zlib",))
            database.commit()
        with storage.open_snapshot(self.out()) as store:
            with self.assertRaises(ValueError):
                store.get_file("one.py")

    def test_corrupt_record_shapes_raise_storage_errors(self):
        storage = self.api()
        from daodan.core.snapshot_store import _pack
        snapshot.read_project(self.root, self.out())
        for column, value in (("header", []), ("semantic_header", {"header": [], "lists": ["references"]}),
                              ("semantic_header", {"header": {}, "lists": ["unknown"]})):
            with self.subTest(column=column, value=value):
                with closing(sqlite3.connect(self.out())) as database:
                    database.execute(f"UPDATE files SET {column}=? WHERE path='one.py'", (_pack(value),))
                    database.commit()
                with storage.open_snapshot(self.out()) as store:
                    with self.assertRaises(ValueError):
                        store.get_file("one.py")
                snapshot.read_project(self.root, self.out())

    def test_replacing_reused_path_closes_its_reader_before_publication(self):
        storage = self.api()
        snapshot.read_project(self.root, self.out())
        with storage.open_snapshot(self.out()) as previous:
            result = snapshot.read_project(self.root, self.out(), previous=previous)
            self.assertTrue(previous.closed)
            self.assertEqual(result["metrics"]["cache_hits"], 1)
        with storage.open_snapshot(self.out()) as current:
            self.assertEqual(current.file_count, 1)

    def test_nonstring_format_is_refused(self):
        self.api()
        with self.assertRaises(ValueError):
            snapshot.read_project(self.root, self.out(), format=[])

    def test_json_stream_handles_utf8_chunks_and_rejects_duplicates(self):
        storage = self.api()
        from daodan.core import json_snapshot
        (self.root / "caf\u00e9.py").write_text("def caf\u00e9():\n    return '\u4e2d\U0001f600'\n", encoding="utf-8")
        value = read_manifest(self.root)
        self.out().parent.mkdir(parents=True, exist_ok=True)
        self.out("unicode.json").write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
        with mock.patch.object(json_snapshot, "CHUNK_BYTES", 13):
            with storage.open_snapshot(self.out("unicode.json")) as store:
                self.assertEqual(dict(store.iter_files()), value["files"])
        duplicate = '{"schema":1,"root":".","target":".","files":{"a":{},"a":{}}}'
        self.out("duplicate.json").write_text(duplicate, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            storage.open_snapshot(self.out("duplicate.json"))

    def test_json_numbers_across_every_decimal_and_exponent_chunk_boundary(self):
        storage = self.api()
        from daodan.core import json_snapshot
        prefix = b'{"files":{},"schema":1,"root":".","target":".","score":'
        self.out().parent.mkdir(parents=True, exist_ok=True)
        path = self.out("numbers.json")
        for token in (b"1e3", b"1.25", b"-12.5e-2", b"123E+4"):
            for split in range(1, len(token)):
                with self.subTest(token=token, split=split):
                    payload = prefix + b" " * (json_snapshot.CHUNK_BYTES - len(prefix) - split) + token + b"}"
                    path.write_bytes(payload)
                    with storage.open_snapshot(path, expected_format="json") as store:
                        self.assertEqual(store.metadata["score"], json.loads(payload)["score"])

    def test_nonfinite_overflow_is_rejected_in_json_and_sqlite_records(self):
        storage = self.api()
        self.out().parent.mkdir(parents=True, exist_ok=True)
        for number in (b"1e400", b"-1e400", b"NaN", b"Infinity", b"-Infinity"):
            with self.subTest(number=number):
                path = self.out("invalid.json")
                path.write_bytes(b'{"files":{},"schema":1,"root":".","target":".","score":' + number + b'}')
                with self.assertRaisesRegex(ValueError, "non-finite"):
                    storage.open_snapshot(path, expected_format="json")
                with self.assertRaises(ValueError):
                    storage._unpack(b"j" + number)

    def test_format_mismatch_and_invalid_format_do_not_write(self):
        storage = self.api()
        snapshot.read_project(self.root, self.out())
        with self.assertRaisesRegex(ValueError, "format"):
            storage.open_snapshot(self.out(), expected_format="json")
        with self.assertRaisesRegex(ValueError, "format"):
            snapshot.read_project(self.root, self.out("invalid"), format="pickle")
        self.assertFalse(self.out("invalid").exists())

    def test_meta_code_says_so_when_the_snapshot_is_json(self):
        storage = self.api()
        from daodan.core import semantic_store
        legacy = self.out("legacy.json")
        snapshot.read_project(self.root, legacy, format="json")

        with storage.open_snapshot(legacy) as store:
            with self.assertRaisesRegex(ValueError, "SQLite"):
                semantic_store.query_meta_code(store)
            with self.assertRaisesRegex(ValueError, "SQLite"):
                semantic_store.upsert_meta_cards(
                    store, self.out("cards.sqlite"), [{"file": "one.py", "symbol": "answer", "purpose": "x"}])
        self.assertFalse(self.out("cards.sqlite").exists())

    def test_writing_cards_never_touches_a_run_snapshot(self):
        storage = self.api()
        from daodan.core import card_store
        from daodan.core import semantic_store
        from daodan.core.snapshot_store import artifact_digest
        store_root = self.root / ".daodan/map"
        run = store_root / "runs" / "example"
        (run / "snapshot").mkdir(parents=True)
        (run / "state.json").write_text("{}", encoding="utf-8")
        bound = run / "snapshot" / "manifest.sqlite"
        snapshot.read_project(self.root, bound)
        before = artifact_digest(bound)

        self.assertEqual(card_store.default_cards_path(bound), (store_root / "cards.sqlite").resolve())
        with storage.open_snapshot(bound) as store:
            result = semantic_store.upsert_meta_cards(
                store, card_store.default_cards_path(bound),
                [{"file": "one.py", "symbol": "answer", "purpose": "returns the answer"}])

        self.assertEqual(result["upserted"], 1)
        self.assertEqual(artifact_digest(bound), before, "inherited artifacts are bound to this digest")
        self.assertTrue((store_root / "cards.sqlite").is_file())

    def test_a_changeset_of_a_tree_whose_dirtiness_git_info_does_not_know_says_unknown(self):
        """`source_files.git_info` leaves `dirty` unknown where the checkout declares a Git filter: the changeset
        history says None, never clean."""
        storage = self.api()
        from daodan.core import semantic_store
        (self.root / "pkg").mkdir(exist_ok=True)
        (self.root / "pkg/b.py").write_text("def helper(value):\n    return value + 1\n", encoding="utf-8")
        snap_path, cards_path = self.out(), self.out("cards.sqlite")
        from daodan.core import file_inventory
        unknown = {"commit": "abc123", "branch": "main", "dirty": None,
                   "dirty_unknown": "the checkout declares a Git filter, which Daodan does not run on the host"}
        with mock.patch.object(snapshot, "git_info", return_value=unknown), \
             mock.patch.object(file_inventory, "git_info", return_value=unknown):
            snapshot.read_project(self.root, snap_path)
            with storage.open_snapshot(snap_path) as store:
                semantic_store.upsert_meta_cards(store, cards_path, [
                    {"file": "pkg/b.py", "symbol": "helper", "purpose": "Increments numeric value"}])
            (self.root / "pkg/b.py").write_text("def helper(value):\n    step = 2\n    return value + step\n",
                                                encoding="utf-8")
            with storage.open_snapshot(snap_path) as prev:
                snapshot.read_project(self.root, snap_path, previous=prev)
        with storage.open_snapshot(snap_path) as store:
            meta = semantic_store.query_meta_code(store, cards_path=cards_path)
        self.assertEqual(meta["summary"]["changesets"], 1)
        self.assertIsNone(meta["changesets"][0]["git_dirty"])

    def test_meta_code_triple_hash_cards_and_bounded_changesets(self):
        storage = self.api()
        from daodan.core import semantic_store
        (self.root / "pkg").mkdir(exist_ok=True)
        (self.root / "pkg/__init__.py").write_text("", encoding="utf-8")
        (self.root / "pkg/b.py").write_text(
            "def helper(value):\n    return value + 1\n\ndef extra():\n    return 10\n",
            encoding="utf-8",
        )
        (self.root / "pkg/a.py").write_text(
            "from .b import helper, extra\n\ndef run(x):\n    return helper(x)\n",
            encoding="utf-8",
        )
        snap_path = self.out()
        cards_path = self.out("cards.sqlite")
        snapshot.read_project(self.root, snap_path)

        # Upsert Meta-Code cards for both pkg/a.py::run and pkg/b.py::helper
        with storage.open_snapshot(snap_path) as store:
            upsert_res = semantic_store.upsert_meta_cards(store, cards_path, [
                {
                    "file": "pkg/a.py",
                    "symbol": "run",
                    "purpose": "Delegates x computation to helper",
                    "preconditions": ["x is numeric"],
                    "postconditions": ["returns helper(x)"],
                },
                {
                    "file": "pkg/b.py",
                    "symbol": "helper",
                    "purpose": "Increments numeric value",
                    "invariants": ["pure function"],
                },
            ])
        self.assertEqual(upsert_res["upserted"], 2)
        self.assertEqual(upsert_res["missing_symbols"], [])

        # Refresh 1: body-only edit in pkg/b.py::helper (signature unchanged, effects unchanged)
        (self.root / "pkg/b.py").write_text(
            "def helper(value):\n    step = 2\n    return value + step\n\ndef extra():\n    return 10\n",
            encoding="utf-8",
        )
        with storage.open_snapshot(snap_path) as prev:
            snapshot.read_project(self.root, snap_path, previous=prev)

        with storage.open_snapshot(snap_path) as store:
            meta1 = semantic_store.query_meta_code(store, cards_path=cards_path)
        self.assertEqual(meta1["summary"]["changesets"], 1)
        cs1 = meta1["changesets"][0]
        self.assertEqual(cs1["bodies_only_changed"], 1)
        self.assertEqual(cs1["interfaces_changed"], 0)
        self.assertEqual(cs1["deltas"][0]["symbol_id"], "pkg/b.py::helper")
        self.assertEqual(cs1["deltas"][0]["change_kind"], "body_only")

        by_id1 = {s["symbol_id"]: s for s in meta1["symbols"]}
        # Crucial invariant: pkg/b.py::helper is stale_body, while caller pkg/a.py::run stays fresh!
        self.assertEqual(by_id1["pkg/b.py::helper"]["freshness"], "stale_body")
        self.assertEqual(by_id1["pkg/b.py::helper"]["stale_reason"], "symbol-body-changed")
        self.assertEqual(by_id1["pkg/a.py::run"]["freshness"], "fresh")
        self.assertIsNone(by_id1["pkg/a.py::run"]["stale_reason"])

        # Refresh 2: effects-changed edit in pkg/b.py::helper (calls extra(), signature still unchanged)
        (self.root / "pkg/b.py").write_text(
            "def helper(value):\n    return value + extra()\n\ndef extra():\n    return 10\n",
            encoding="utf-8",
        )
        with storage.open_snapshot(snap_path) as prev:
            snapshot.read_project(self.root, snap_path, previous=prev)
        with storage.open_snapshot(snap_path) as store:
            meta2 = semantic_store.query_meta_code(store, cards_path=cards_path)
        self.assertEqual(meta2["summary"]["changesets"], 2)
        self.assertEqual(meta2["changesets"][0]["deltas"][0]["change_kind"], "effects_changed")
        by_id2 = {s["symbol_id"]: s for s in meta2["symbols"]}
        # Caller pkg/a.py::run STILL stays fresh because helper's interface_hash did not change!
        self.assertEqual(by_id2["pkg/a.py::run"]["freshness"], "fresh")

        # Refresh 3: interface change in pkg/b.py::helper (parameter added)
        (self.root / "pkg/b.py").write_text(
            "def helper(value, offset=1):\n    return value + offset\n\ndef extra():\n    return 10\n",
            encoding="utf-8",
        )
        with storage.open_snapshot(snap_path) as prev:
            snapshot.read_project(self.root, snap_path, previous=prev)
        with storage.open_snapshot(snap_path) as store:
            meta3 = semantic_store.query_meta_code(store, cards_path=cards_path)
        self.assertEqual(meta3["summary"]["changesets"], 3)
        self.assertEqual(meta3["changesets"][0]["deltas"][0]["change_kind"], "interface_changed")
        by_id3 = {s["symbol_id"]: s for s in meta3["symbols"]}
        self.assertEqual(by_id3["pkg/b.py::helper"]["freshness"], "stale_interface")
        self.assertEqual(by_id3["pkg/a.py::run"]["freshness"], "stale_callee")
        self.assertEqual(by_id3["pkg/a.py::run"]["stale_reason"], "callee-interface-changed")

        # Refresh 4..22: verify ring buffer caps changesets at MAX_META_CHANGESETS (16)
        for idx in range(20):
            (self.root / "pkg/b.py").write_text(
                f"def helper(value, offset=1):\n    return value + offset + {idx}\n\ndef extra():\n    return 10\n",
                encoding="utf-8",
            )
            with storage.open_snapshot(snap_path) as prev:
                snapshot.read_project(self.root, snap_path, previous=prev)
        with storage.open_snapshot(snap_path) as store:
            meta_capped = semantic_store.query_meta_code(store, cards_path=cards_path)
        self.assertEqual(meta_capped["summary"]["changesets"], semantic_store.MAX_META_CHANGESETS)
        self.assertEqual(len(meta_capped["changesets"]), semantic_store.MAX_META_CHANGESETS)

    def test_every_part_of_a_signature_is_an_interface_change(self):
        # A digest of parameter names alone called each of these a body-only
        # edit, and the decorator above the span no change at all.
        storage = self.api()
        from daodan.core import semantic_store
        base = "import functools\n\ndef helper(value, offset=1):\n    return value + offset\n"
        variants = {
            "default": base.replace("offset=1", "offset=2"),
            "annotation": base.replace("value,", "value: int,"),
            "return annotation": base.replace("offset=1)", "offset=1) -> int"),
            "async": base.replace("def helper", "async def helper"),
            "parameter kind": base.replace("value, offset=1", "value, *, offset=1"),
            "decorator above the span": base.replace("def helper", "@functools.cache\ndef helper"),
            "generator": base.replace("return value + offset", "yield value + offset"),
        }
        (self.root / "pkg").mkdir(exist_ok=True)
        (self.root / "pkg/__init__.py").write_text("", encoding="utf-8")
        (self.root / "pkg/a.py").write_text("from .b import helper\n\ndef run(x):\n    return helper(x)\n",
                                            encoding="utf-8")
        (self.root / "pkg/b.py").write_text(base, encoding="utf-8")
        snap_path = self.out()
        snapshot.read_project(self.root, snap_path)

        def edit(text):
            """Change kinds of the changesets this refresh recorded, by symbol name."""
            with storage.open_snapshot(snap_path) as store:
                seen = max((c["seq"] for c in semantic_store.query_meta_code(store)["changesets"]), default=0)
            (self.root / "pkg/b.py").write_text(text, encoding="utf-8")
            with storage.open_snapshot(snap_path) as prev:
                snapshot.read_project(self.root, snap_path, previous=prev)
            with storage.open_snapshot(snap_path) as store:
                changesets = semantic_store.query_meta_code(store)["changesets"]
            return {d["name"]: d["change_kind"] for c in changesets if c["seq"] > seen for d in c["deltas"]}

        for label, text in variants.items():
            with self.subTest(label):
                self.assertEqual(edit(text), {"helper": "interface_changed"})
            edit(base)
        body_only = base.replace("return value + offset", "total = value + offset\n    return total")
        self.assertEqual(edit(body_only), {"helper": "body_only"})


if __name__ == "__main__":
    unittest.main()
