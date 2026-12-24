"""Tests for runtime standard-protocol boundary probes and `flows.link_facts` / `system_map.verify` joining (4b)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
CORE = TESTS.parent / "daodan" / "core"
sys.path.insert(0, str(TESTS))

from daodan.core import dynamic  # noqa: E402
from daodan.core import edge_view  # noqa: E402
from daodan.core import entry_points  # noqa: E402
from daodan.core import flows  # noqa: E402
from daodan.core import observed_entries  # noqa: E402
from daodan.core import system_map  # noqa: E402
from daodan.core.dynamic import app as dynamic_app  # noqa: E402
from daodan.core.dynamic import jvm as dynamic_jvm  # noqa: E402
from daodan.core.dynamic import python as dynamic_python  # noqa: E402
from daodan.core.dynamic import python_record  # noqa: E402
from daodan.core.entry_points import noir  # noqa: E402
from daodan.core.snapshot_store import logical_digest, open_snapshot  # noqa: E402
from test_codebase_map_dynamic_jvm import PUBLIC, loaded, recording  # noqa: E402
from test_codebase_map_manifest_entries import noir_route  # noqa: E402
from test_codebase_map_memory_stores import (  # noqa: E402
    DEFINITION,
    PY_PREFIX,
    READ,
    _write_indexed_project,
)


def _write_noir_routes(manifest: Path, endpoints: list[dict]) -> None:
    entry_points.write(
        manifest,
        sources=(noir,),
        runner=lambda _commands: [
            {"root": "/work", "returncode": 0, "stdout": json.dumps({"endpoints": endpoints}), "stderr": ""}
        ],
    )


class SqlMaskingAndPep249StructuralTests(unittest.TestCase):
    def test_mask_sql_strips_all_literals_and_comments_while_preserving_table_identifiers(self):
        query = (
            'SELECT "b"."id" FROM "public"."bookmarks_bookmark" "b" '
            'JOIN "auth_user" ON "b"."owner_id" = "auth_user"."id" '
            "WHERE \"b\".\"token\" = 'CANARY_SINGLE_1' "
            "AND \"b\".\"alt\" = E'CANARY_ESCAPED_\\'2' "
            'AND "b"."dqs" = "CANARY_DQS_EQ_3" '
            'AND "b"."role" IN ("CANARY_DQS_IN_4", \'CANARY_IN_5\') '
            'AND "b"."note" LIKE "CANARY_DQS_LIKE_6" '
            "AND \"b\".\"body\" = $tag$CANARY_DOLLAR_7$tag$ "
            "AND \"b\".\"raw\" = $$CANARY_DOLLAR_8$$ "
            "AND \"b\".\" pin\" = 987654 -- CANARY_LINE_COMMENT_9\n"
            "/* CANARY_BLOCK_COMMENT_10 */"
        )
        masked = python_record.mask_sql(query)
        self.assertNotIn("CANARY_", masked)
        self.assertNotIn("987654", masked)
        from daodan.core.languages import sql
        rows, dyn_tbl, failed = sql.statement_tables(masked)
        self.assertFalse(dyn_tbl)
        self.assertFalse(failed)
        self.assertEqual(
            {(row["link"], row["schema"], row["table"]) for row in rows},
            {("legge", "public", "bookmarks_bookmark"), ("legge", "", "auth_user")},
        )

    def test_mask_sql_strips_double_quoted_values_inside_insert_values(self):
        insert_sql = 'INSERT INTO `accounts` (`email`, `secret`) VALUES ("CANARY_VAL_A", \'CANARY_VAL_B\')'
        masked = python_record.mask_sql(insert_sql)
        self.assertNotIn("CANARY_", masked)
        from daodan.core.languages import sql
        rows, _dyn, _failed = sql.statement_tables(masked)
        self.assertEqual([(r["link"], r["table"]) for r in rows], [("scrive", "accounts")])

    def test_quoted_sql_identifiers_preserve_schema_and_reject_broken_statements(self):
        from daodan.core.languages import sql

        for name in ("`line items`", "[line items]", '"line items"'):
            with self.subTest(name=name):
                query = f"SELECT id FROM shop.{name} WHERE id = 42"
                rows, dynamic, failed = sql.statement_tables(python_record.mask_sql(query))
                self.assertFalse(dynamic or failed)
                self.assertEqual([(r["link"], r["schema"], r["table"]) for r in rows],
                                 [("legge", "shop", "line items")])
        self.assertEqual(sql.statement_tables("SELECT * FROM `audit` WHERE ("), ([], False, True))

    def test_pep249_placeholders_ansi_escape_subquery_identifiers_and_tx_noise_are_handled(self):
        from daodan.core.languages import sql

        subquery_sql = (
            'SELECT DISTINCT "bookmarks_tag"."id" FROM "bookmarks_tag" '
            'INNER JOIN "bookmarks_bookmark_tags" ON ("bookmarks_tag"."id" = "bookmarks_bookmark_tags"."tag_id") '
            'WHERE "bookmarks_bookmark_tags"."bookmark_id" IN ('
            'SELECT U0."id" FROM "bookmarks_bookmark" U0 '
            "WHERE (U0.\"owner_id\" = %s AND (U0.\"title\" LIKE %s ESCAPE '\\' "
            "OR U0.\"description\" LIKE %(desc_pat)s ESCAPE '\\' "
            "OR U0.\"notes\" LIKE %s ESCAPE '\\')))"
        )
        masked = python_record.mask_sql(subquery_sql)
        self.assertNotIn("%s", masked)
        self.assertNotIn("desc_pat", masked)
        rows, dyn_tbl, failed = sql.statement_tables(masked)
        self.assertFalse(dyn_tbl)
        self.assertFalse(failed)
        self.assertEqual(
            {(r["link"], r["table"]) for r in rows},
            {
                ("legge", "bookmarks_tag"),
                ("legge", "bookmarks_bookmark_tags"),
                ("legge", "bookmarks_bookmark"),
            },
        )

        # Previously recorded unmasked PEP 249 `%s` / `%(name)s` strings also parse directly in `sql.statement_tables`,
        # while spaced (`a % s`) and unspaced (`a%s`) SQL modulo expressions stay intact.
        raw_pep249 = (
            'INSERT INTO "django_session" ("session_key", "session_data") VALUES (%s, %(payload)s); '
            "SELECT a % s, b%s FROM items WHERE k = %s AND pct = '100%%'"
        )
        rows2, dyn2, failed2 = sql.statement_tables(raw_pep249)
        self.assertFalse(dyn2)
        self.assertFalse(failed2)
        self.assertEqual(
            [(r["link"], r["table"]) for r in rows2],
            [("scrive", "django_session"), ("legge", "items")],
        )

        # Transaction-control and PRAGMA statements consume 0 protocol slots and trigger 0 parse failures.
        for tx_stmt in (
            'SAVEPOINT "s140619257558848_x61"',
            'RELEASE SAVEPOINT "s140619257558848_x61"',
            "ROLLBACK TO SAVEPOINT sp1",
            "BEGIN TRANSACTION",
            "COMMIT",
            "PRAGMA journal_mode='WAL'",
        ):
            self.assertEqual(python_record.mask_sql(tx_stmt), "")
            self.assertEqual(sql.statement_tables(tx_stmt), ([], False, False))

    def test_pep249_structural_check_accepts_cursors_wrappers_connections_and_rejects_non_db_objects(self):
        from unittest.mock import MagicMock

        class FakeCursor:
            def execute(self, sql, params=()):
                return None

            def fetchone(self):
                return None

            def fetchall(self):
                return []

        class FakeCursorWrapper:
            def __init__(self):
                self.cursor = FakeCursor()

        class FakeConnection:
            def execute(self, sql):
                return None

            def commit(self):
                return None

            def rollback(self):
                return None

        class TaskExecutor:
            def execute(self, job):
                return job

        self.assertTrue(python_record.is_db_target(FakeCursor()))
        self.assertTrue(python_record.is_db_target(FakeCursorWrapper()))
        self.assertTrue(python_record.is_db_target(FakeConnection()))
        self.assertFalse(python_record.is_db_target(FakeCursor))
        self.assertFalse(python_record.is_db_target(TaskExecutor()))
        self.assertFalse(python_record.is_db_target(MagicMock()))

    @unittest.skipIf(not hasattr(sys, "monitoring"), "python_record requires sys.monitoring (Python 3.12+)")
    def test_live_python_recorder_captures_pep249_sql_and_persistent_files_without_leaking_secrets(self):
        work = Path(tempfile.mkdtemp(prefix="py-record-4b-")).resolve()
        self.addCleanup(shutil.rmtree, work, True)
        project = work / "project"
        ext = work / "ext"
        site_dir = work / "site"
        out_dir = work / "out"
        (project / "data").mkdir(parents=True)
        ext.mkdir()
        out_dir.mkdir()

        (ext / "orm_driver.py").write_text(
            "class WrappedCursor:\n"
            "    def __init__(self, inner):\n"
            "        self.cursor = inner\n"
            "    def execute(self, sql, params=()):\n"
            "        return self.cursor.execute(sql, params)\n",
            encoding="utf-8",
        )
        (project / "helper_mod.py").write_text("VALUE = 1\n", encoding="utf-8")
        (project / "service.py").write_text(
            "import sqlite3\n"
            "import os\n"
            "import tempfile\n"
            "import helper_mod\n"
            "import orm_driver\n\n"
            "def run_workflow():\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE orders (id INTEGER PRIMARY KEY, secret TEXT)')\n"
            "    wrapped = orm_driver.WrappedCursor(conn.cursor())\n"
            "    wrapped.execute(\"INSERT INTO orders (id, secret) VALUES (77, 'CANARY_SQL_LIVE_1')\")\n"
            "    q = 'SELECT id FROM orders WHERE secret = \"CANARY_SQL_LIVE_2\"'\n"
            "    conn.cursor().execute(q)\n"
            "    with open('data/export.json', 'w', encoding='utf-8') as handle:\n"
            "        handle.write('CANARY_FILE_CONTENT_3')\n"
            "    with open(os.path.abspath('data/export.json'), 'r', encoding='utf-8') as handle:\n"
            "        _ = handle.read()\n"
            "    with tempfile.NamedTemporaryFile('w', delete=True) as tmp:\n"
            "        tmp.write('ephemeral')\n"
            "    return helper_mod.VALUE\n\n"
            "if __name__ == '__main__':\n"
            "    run_workflow()\n",
            encoding="utf-8",
        )
        subprocess.run([sys.executable, str(CORE / "dynamic" / "python_record.py"), "site", str(site_dir)], check=True)
        env = {
            **os.environ,
            "PYTHONPATH": os.pathsep.join([str(site_dir), str(ext), str(project)]),
            "DYN_ROOT": str(project),
            "DYN_OUT": str(out_dir / "observed-0-%p.json"),
        }
        done = subprocess.run([sys.executable, "service.py"], cwd=project, env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(done.returncode, 0, done.stderr)
        files = list(out_dir.glob("observed-0-*.json"))
        self.assertEqual(len(files), 1)
        raw_text = files[0].read_text(encoding="utf-8")
        self.assertNotIn("CANARY_", raw_text)
        events = dynamic_python.protocol_events(out_dir)
        file_events = [(ev["file"], ev["link"], ev["target"]) for ev in events if ev["kind"] == "file"]
        self.assertIn(("service.py", "scrive", "data/export.json"), file_events)
        self.assertIn(("service.py", "legge", "data/export.json"), file_events)
        self.assertFalse(any("helper_mod.py" in ev.get("target", "") for ev in events if ev["kind"] == "file"))
        sql_events = [ev for ev in events if ev["kind"] == "sql"]
        self.assertGreaterEqual(len(sql_events), 2)

        # Test-only SQL and file opens do not consume `MAX_PROTOCOL`, while calls from tests into non-test modules do.
        (project / "tests").mkdir(exist_ok=True)
        (project / "tests" / "test_runner_entry.py").write_text(
            "import sqlite3\n"
            "import service\n\n"
            "def run_test_fixture():\n"
            "    conn = sqlite3.connect(':memory:')\n"
            "    conn.execute('CREATE TABLE test_only_fixture (id INTEGER)')\n"
            "    conn.execute('SAVEPOINT sp_noise_1')\n"
            "    with open('data/from_test_only.txt', 'w', encoding='utf-8') as f:\n"
            "        f.write('CANARY_TEST_FIXTURE')\n"
            "    service.run_workflow()\n\n"
            "if __name__ == '__main__':\n"
            "    run_test_fixture()\n",
            encoding="utf-8",
        )
        out_dir2 = work / "out2"
        out_dir2.mkdir()
        scratch = project / "scratch"
        scratch.mkdir()
        env2 = {**env, "TMPDIR": str(scratch), "DYN_OUT": str(out_dir2 / "observed-0-%p.json")}
        done2 = subprocess.run(
            [sys.executable, str(project / "tests" / "test_runner_entry.py")],
            cwd=project, env=env2, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(done2.returncode, 0, done2.stderr)
        events2 = dynamic_python.protocol_events(out_dir2)
        self.assertIn(("scrive", "data/export.json"), [(e["link"], e["target"]) for e in events2 if e["kind"] == "file"])
        self.assertFalse(any(ev.get("target", "").startswith("scratch/") for ev in events2))
        self.assertTrue(all(ev["file"] == "service.py" for ev in events2), events2)
        self.assertFalse(any("test_only_fixture" in ev.get("sql", "") for ev in events2))
        self.assertFalse(any("from_test_only.txt" in ev.get("target", "") for ev in events2))


class JvmProtocolRecordingTests(unittest.TestCase):
    def test_jvm_read_and_place_protocol_map_smap_lines_and_reject_forged_rows(self):
        work = Path(tempfile.mkdtemp(prefix="jvm-proto-4b-")).resolve()
        self.addCleanup(shutil.rmtree, work, True)
        smap = (
            "SMAP\nRepo.kt\nKotlin\n*S Kotlin\n*F\n+ 1 Repo.kt\nfx/RepoKt\n"
            "+ 2 Queries.kt\nfx/db/QueriesKt\n*L\n1#1,10:1\n5#2,3:20\n*E\n"
        )
        recording(
            work,
            "1-1.jsonl",
            loaded("fx/RepoKt", "Repo.kt", [[1, "load", "()V", PUBLIC, 4]], [], smap=smap),
            {"sql": ["fx/RepoKt", "load", 21, "SELECT id FROM ledger_entries WHERE amount > 0"]},
            {"sql": ["fx/Unknown", "load", 4, "SELECT id FROM ignored_table"]},
            {"sql": ["fx/RepoKt", "load", 0, "SELECT id FROM bad_line"]},
            {"sql": ["fx/RepoKt", "load", 4, ""]},
            {"sql": ["fx/RepoKt", "load"]},
        )
        observed = dynamic_jvm.read(work)
        self.assertEqual(
            observed.get("sql"),
            [{
                "class": "fx/RepoKt",
                "method": "load",
                "package": "fx/db",
                "source": "QueriesKt" if False else "Queries.kt",
                "line": 6,
                "from": "target/classes/",
                "sql": "SELECT id FROM ledger_entries WHERE amount > 0",
            }],
        )
        sources = {"src/main/kotlin/fx/db/Queries.kt": "package fx.db\n\nfun query() = 1\n\n\nfun active() = 2\n"}
        placed = dynamic_jvm.place_protocol(observed, "", sorted(sources), sources.get)
        self.assertEqual(
            placed,
            [{
                "kind": "sql",
                "file": "src/main/kotlin/fx/db/Queries.kt",
                "line": 6,
                "sql": "SELECT id FROM ledger_entries WHERE amount > 0",
            }],
        )


class FlowsAndSystemMapObservedProtocolJoinTests(unittest.TestCase):
    SQLITE_EXEC = "scip-python python python-stdlib 3.12 sqlite3/Cursor#execute()."

    SOURCES = {
        "db/schema.sql": (
            "CREATE TABLE users (\n"
            "    id INTEGER PRIMARY KEY,\n"
            "    username TEXT NOT NULL\n"
            ");\n"
        ),
        "app/repo.py": (
            "def add_user(cur, username):\n"
            "    cur.execute(\"INSERT INTO users (username) VALUES (?)\", (username,))\n\n"
            "def query_by_orm(orm_session):\n"
            "    return orm_session.all()\n\n"
            "def write_backup(payload):\n"
            "    return len(payload)\n\n"
            "def read_backup():\n"
            "    return 'ok'\n"
        ),
        "app/auth.py": (
            "def login_route():\n"
            "    return 'signed-in'\n"
        ),
        "app/ui.py": (
            "def on_login_click():\n"
            "    return None\n"
        ),
        "tests/test_repo.py": (
            "def test_seed():\n"
            "    return None\n"
        ),
    }

    OCCURRENCES = {
        "app/repo.py": [
            ("def add_user", "add_user", 1, "`app.repo`/add_user().", DEFINITION),
            ("def add_user", "cur", 1, "`app.repo`/add_user().(cur)", DEFINITION),
            ("def add_user", "username", 1, "`app.repo`/add_user().(username)", DEFINITION),
            ("cur.execute(\"INSERT INTO users", "cur", 1, "`app.repo`/add_user().(cur)", READ),
            ("cur.execute(\"INSERT INTO users", "execute", 1, SQLITE_EXEC, READ),
            ("def query_by_orm", "query_by_orm", 1, "`app.repo`/query_by_orm().", DEFINITION),
            ("def write_backup", "write_backup", 1, "`app.repo`/write_backup().", DEFINITION),
            ("def read_backup", "read_backup", 1, "`app.repo`/read_backup().", DEFINITION),
        ],
        "app/auth.py": [
            ("def login_route", "login_route", 1, "`app.auth`/login_route().", DEFINITION),
        ],
        "app/ui.py": [
            ("def on_login_click", "on_login_click", 1, "`app.ui`/on_login_click().", DEFINITION),
        ],
        "tests/test_repo.py": [
            ("def test_seed", "test_seed", 1, "`tests.test_repo`/test_seed().", DEFINITION),
        ],
    }

    def test_observed_sql_files_cookies_and_web_storage_join_and_upgrade_static_stores(self):
        work = Path(tempfile.mkdtemp(prefix="flows-4b-")).resolve()
        self.addCleanup(shutil.rmtree, work, True)
        # The directory must exist in the inventory. The archive itself will only exist at runtime.
        sources = {**self.SOURCES, "data/backups/manifest.json": "{}"}
        manifest = _write_indexed_project(work, "python", sources, self.OCCURRENCES, PY_PREFIX)
        _write_noir_routes(manifest, [
            noir_route("/api/login", "POST", "app/auth.py", "login_route", 1),
        ])
        with open_snapshot(manifest) as snap_store:
            digest = logical_digest(snap_store)

        dynamic.record_protocol_stores(
            manifest,
            digest,
            "dynamic-record-python",
            "dynamic-record-python@2+2",
            "2026-12-23T11:00:00Z",
            [
                # Matches static add_user -> sql/users: must upgrade in place rather than duplicate!
                {"kind": "sql", "file": "app/repo.py", "line": 2, "sql": "INSERT INTO users (username) VALUES ('')"},
                # Runtime-only ORM query -> new osservato edge on the same canonical store:sql/users!
                {"kind": "sql", "file": "app/repo.py", "line": 5, "sql": 'SELECT "id", "username" FROM "users" WHERE "id" = 0'},
                # Persistent data file write & read:
                {"kind": "file", "file": "app/repo.py", "line": 8, "link": "scrive", "target": "data/backups/full.zip"},
                {"kind": "file", "file": "app/repo.py", "line": 11, "link": "legge", "target": "data/backups/full.zip"},
                # Read-only open of a code file: must be excluded!
                {"kind": "file", "file": "app/repo.py", "line": 11, "link": "legge", "target": "app/auth.py"},
                # Test caller: must be excluded!
                {"kind": "sql", "file": "tests/test_repo.py", "line": 2, "sql": "DELETE FROM users"},
                {"kind": "file", "file": "tests/test_repo.py", "line": 2, "link": "scrive", "target": "data/backups/test.zip"},
            ],
        )

        observed_entries.write(
            manifest,
            [{
                "root": ".",
                "digest": digest,
                "declared_in": "pyproject.toml",
                "pages": [{
                    "url": "http://127.0.0.1:8000/login",
                    "controls": [{
                        "role": "button",
                        "name": "Sign in",
                        "state": "pressed",
                        "occurrence": 0,
                        "handler": {
                            "name": "on_login_click",
                            "url": "http://127.0.0.1:8000/app/ui.py",
                            "source": "/app/ui.py",
                            "line": 1,
                            "start": {"line": 1, "column": 0},
                        },
                        "client_stores": [
                            {"store": "localStorage", "link": "scrive", "key": "ui.theme"},
                            {"store": "sessionStorage", "link": "legge", "key": "login.redirect"},
                            {"store": "cookies", "link": "scrive", "key": "client_pref"},
                        ],
                        "requests": [{
                            "method": "POST",
                            "url": "http://127.0.0.1:8000/api/login",
                            "path": "/api/login",
                            "status": 200,
                            "cookies_set": ["shop_session"],
                        }],
                    }],
                }],
            }],
        )

        links = flows.link_facts(manifest, [])

        self.assertEqual(
            links["stores"],
            {
                "cookies/client_pref": {"writes": ["app/ui.py::on_login_click"], "reads": []},
                "cookies/shop_session": {"writes": ["app/auth.py::login_route"], "reads": []},
                "files/data/backups/full.zip": {
                    "writes": ["app/repo.py::write_backup"],
                    "reads": ["app/repo.py::read_backup"],
                },
                "localStorage/ui.theme": {"writes": ["app/ui.py::on_login_click"], "reads": []},
                "sessionStorage/login.redirect": {"writes": [], "reads": ["app/ui.py::on_login_click"]},
                "sql/users": {
                    "writes": ["app/repo.py::add_user", "db/schema.sql::<module>"],
                    "reads": ["app/repo.py::query_by_orm"],
                },
            },
        )
        self.assertEqual(links["store_types"].get("sql"), "database")
        self.assertEqual(links["store_types"].get("files"), "filesystem")

        add_user_edges = [
            e for e in links["edges"]
            if e["from"] == "app/repo.py::add_user" and e["to"] == "store:sql/users"
        ]
        self.assertEqual(len(add_user_edges), 1)
        self.assertEqual(add_user_edges[0]["grades"], ["confirmed", "observed"])
        self.assertEqual(edge_view.generators(add_user_edges[0]), ["analysis", "run"])

        orm_edges = [
            e for e in links["edges"]
            if e["from"] == "store:sql/users" and e["to"] == "app/repo.py::query_by_orm"
        ]
        self.assertEqual(len(orm_edges), 1)
        self.assertEqual(orm_edges[0]["origin"], "osservato")
        self.assertEqual(edge_view.generators(orm_edges[0]), ["run"])

        proposal = system_map.validate({
            "scope": ["operazioni"],
            "nodes": [
                {"name": "Backup Writer", "type": "servizio o API", "members": ["app/repo.py::write_backup"]},
                {"name": "Backup Archive", "type": "filesystem", "members": ["data/backups"]},
            ],
            "flows": [{
                "name": "Esportazione archivio di backup",
                "area": "operazioni",
                "types": ["operativo"],
                "nodes": ["Backup Writer", "Backup Archive"],
                "entries": ["Backup Writer"],
                "effects": ["Backup Archive"],
                "arrows": [{"from": "Backup Writer", "to": "Backup Archive", "data": "archivio zip"}],
            }],
        })
        verified = system_map.verify(manifest, links, proposal)["flows"][0]
        self.assertEqual((verified["status"], verified["reachability"]), ("accepted", "verified"))
        self.assertEqual(verified["arrows"][0]["via"], ["files/data/backups/full.zip"])
        proposal["nodes"][1]["members"] = ["data/absent"]
        self.assertEqual(system_map.verify(manifest, links, proposal)["flows"][0]["status"], "refused")

    def test_stale_observed_stores_and_untrusted_exploration_values_are_rejected(self):
        work = Path(tempfile.mkdtemp(prefix="flows-4b-stale-")).resolve()
        self.addCleanup(shutil.rmtree, work, True)
        manifest = _write_indexed_project(work, "python", self.SOURCES, self.OCCURRENCES, PY_PREFIX)
        dynamic.record_protocol_stores(
            manifest,
            "stale-digest-000",
            "dynamic-record-python",
            "dynamic-record-python@2+2",
            "2026-12-23T11:00:00Z",
            [{"kind": "sql", "file": "app/repo.py", "line": 5, "sql": "SELECT id FROM ghost_table"}],
        )
        links = flows.link_facts(manifest, [])
        self.assertNotIn("sql/ghost_table", links["stores"])
        self.assertTrue(any(g["kind"] == "observations_stale" and g["source"] == "observed-stores.json"
                            for g in links["source_gaps"]))

        # Verify app._exploration drops any forged `cookies_set` entry containing `=` (a leaked value)
        exp_dir = work / "exp"
        exp_dir.mkdir()
        (exp_dir / "explore-0.json").write_text(
            json.dumps({
                "pages": [{
                    "url": "http://127.0.0.1:8000/",
                    "controls": [{
                        "role": "button",
                        "name": "Go",
                        "state": "pressed",
                        "requests": [{
                            "method": "POST",
                            "url": "http://127.0.0.1:8000/api/login",
                            "status": 200,
                            "cookies_set": ["valid_cookie", "bad=CANARY_VALUE", ""],
                        }],
                        "client_stores": [
                            {"store": "localStorage", "link": "scrive", "key": "good.key"},
                            {"store": "unknownStore", "link": "scrive", "key": "bad.key"},
                        ],
                        "server_protocol": [
                            {"kind": "file", "file": "../escape.py", "line": 1, "link": "scrive", "target": "a"},
                            {"kind": "sql", "file": "app/repo.py", "line": 2, "sql": "SELECT id FROM users"},
                        ],
                    }],
                }],
                "totals": {"pages": 1, "controls": 1, "pressed": 1, "skipped": 0, "failed": 0},
            }),
            encoding="utf-8",
        )
        cleaned = dynamic_app._exploration(exp_dir, 0)
        ctrl = cleaned["pages"][0]["controls"][0]
        self.assertEqual(ctrl["requests"][0]["cookies_set"], ["valid_cookie"])
        self.assertEqual(ctrl["client_stores"], [{"store": "localStorage", "link": "scrive", "key": "good.key"}])
        self.assertEqual(
            ctrl["server_protocol"],
            [{"kind": "sql", "file": "app/repo.py", "line": 2, "sql": "SELECT id FROM users"}],
        )

    def test_standing_proof_and_multi_profile_routes_and_premap_digest_freshening(self):
        from daodan.core import premap, protocol_stores

        # 1. C4: `_standing_proof` accepts static store and route pins enriched with runtime observations.
        saved_store = {
            "from": "app/repo.py::add_user", "to": "store:sql/users",
            "type": "scrive", "origin": "dedotto", "site": "app/repo.py:2",
        }
        enriched_store = {**saved_store, "confidence": "observed", "grades": ["confirmed", "observed"]}
        self.assertEqual(system_map._standing_proof(saved_store, [enriched_store]), enriched_store)

        saved_route = {
            "from": "web/ui.ts::pay", "to": "api/orders.py::create",
            "type": "chiama", "origin": "dichiarato", "confidence": "declared",
            "site": "web/ui.ts:10", "route": ["api", "POST", "/orders"], "offered": "api/orders.py:5",
            "profile": "k8s", "profile_site": "k8s/cfg.yaml:4", "condition": "ADDR=orders:80",
        }
        enriched_route = {
            **saved_route,
            "confidence": "observed",
            "grades": ["declared", "observed"],
            "observed": {"control": {"name": "Pay"}, "request": {"method": "POST", "path": "/orders"}},
        }
        self.assertEqual(system_map._standing_proof(saved_route, [enriched_route]), enriched_route)

        # 2. C4 + A6: `_join_observed_routes` preserves `"declared"` on a single profile, avoids smearing across
        # multiple profiles, and retains distinct presses in `observed["additional"]`.
        single_static = [dict(saved_route)]
        observed_asked = [
            {
                "symbol": "web/ui.ts::pay", "site": "web/ui.ts:10", "key": ("*", "POST", "/orders"),
                "control": {"name": "Pay now", "role": "button", "page": "/checkout", "press_id": 1},
                "request": {"method": "POST", "url": "http://127.0.0.1/orders", "path": "/orders", "status": 201},
            },
            {
                "symbol": "web/ui.ts::pay", "site": "web/ui.ts:10", "key": ("*", "POST", "/orders"),
                "control": {"name": "Pay express", "role": "button", "page": "/checkout", "press_id": 2},
                "request": {"method": "POST", "url": "http://127.0.0.1/orders", "path": "/orders", "status": 200},
            },
        ]
        observed_offered = [{"symbol": "api/orders.py::create", "key": ("*", "POST", "/orders"), "site": "api/orders.py:5"}]
        flows._join_observed_routes(observed_asked, observed_offered, single_static, [])
        self.assertEqual(single_static[0]["grades"], ["declared", "observed"])
        self.assertEqual(len(single_static[0]["observed"].get("additional", [])), 1)
        self.assertEqual(single_static[0]["observed"]["additional"][0]["control"]["name"], "Pay express")

        multi_static = [
            {**saved_route, "profile": "k8s"},
            {**saved_route, "profile": "monolith"},
        ]
        extra_edges = flows._join_observed_routes(observed_asked[:1], observed_offered, multi_static, [])
        self.assertEqual([e["confidence"] for e in multi_static], ["declared", "declared"])
        self.assertEqual(len(extra_edges), 1)
        self.assertEqual(extra_edges[0]["origin"], "osservato")

        # 3. A3: `observed-stores.json` bound to an outdated `exploration_digest` is rejected as stale.
        work = Path(tempfile.mkdtemp(prefix="flows-4b-expdigest-")).resolve()
        self.addCleanup(shutil.rmtree, work, True)
        manifest = _write_indexed_project(work, "python", self.SOURCES, self.OCCURRENCES, PY_PREFIX)
        premap.write(manifest)
        with open_snapshot(manifest) as snap_store:
            digest = logical_digest(snap_store)
        manifest.with_name(protocol_stores.OBSERVED_STORES_FILE).write_text(
            json.dumps({
                "digest": digest,
                "exploration_digest": "stale-package-graph-digest",
                "observers": {"py": {"resolver": "dyn@1", "at": "2026-12-24T00:00:00Z",
                                     "events": [{"kind": "sql", "file": "app/repo.py", "line": 5, "sql": "SELECT 1 FROM users"}]}},
            }),
            encoding="utf-8",
        )
        source_gaps: list[dict] = []
        self.assertEqual(protocol_stores._read_observed_stores(manifest, digest, source_gaps), [])
        self.assertTrue(any(g["kind"] == "observations_stale" for g in source_gaps))


if __name__ == "__main__":
    unittest.main()
