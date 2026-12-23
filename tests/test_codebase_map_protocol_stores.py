"""Deterministic standard-protocol boundaries (`protocol_stores.py`, `languages/markup.py`, `languages/sql.py`)."""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))

from daodan.core import edge_view  # noqa: E402
from daodan.core import entry_points  # noqa: E402
from daodan.core import flows  # noqa: E402
from daodan.core import system_map  # noqa: E402
from daodan.core.entry_points import noir  # noqa: E402
from test_codebase_map_flows import read_project  # noqa: E402
from test_codebase_map_manifest_entries import noir_route  # noqa: E402
from test_codebase_map_memory_stores import (  # noqa: E402
    DEFINITION,
    JV_PREFIX,
    PY_PREFIX,
    READ,
    TS_PREFIX,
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


class Html5FormBoundaryTests(unittest.TestCase):
    SOURCES = {
        "templates/login.html": (
            "<!doctype html>\n"
            '<form action="/login?next={{ next_url }}" method="post">\n'
            '  <input name="username">\n'
            '  <button type="submit">Sign in</button>\n'
            '  <button type="submit" formaction="/orders/{{ order.id }}/cancel" formmethod="post">Cancel</button>\n'
            "</form>\n"
            '<form method="dialog" action="/ignored-dialog"><button>Close</button></form>\n'
            "<form><button>Current page</button></form>\n"
            '<form action="#local"><button>Anchor</button></form>\n'
            '<form action="?/create" method="post"><button>Query action</button></form>\n'
            '<form action="mailto:help@shop.example"><button>Email</button></form>\n'
        ),
        "templates/dynamic.html": (
            '<form action="{% url \'orders:create\' %}" method="post"><button>Save</button></form>\n'
            '<form action="{{ dynamic_action }}" method="post"><button>Run</button></form>\n'
        ),
        "app/routes.py": (
            "def login():\n"
            "    return 'ok'\n\n"
            "def cancel_order(order_id):\n"
            "    return order_id\n\n"
            "def root_wildcard(slug):\n"
            "    return slug\n"
        ),
    }

    @classmethod
    def setUpClass(cls):
        cls.work = Path(tempfile.mkdtemp(prefix="protocol-html-")).resolve()
        cls.manifest = read_project(cls.work, cls.SOURCES)
        _write_noir_routes(cls.manifest, [
            noir_route("/login", "POST", "app/routes.py", "login", 1),
            noir_route("/orders/{order_id}/cancel", "POST", "app/routes.py", "cancel_order", 4),
            noir_route("/{slug}", "POST", "app/routes.py", "root_wildcard", 7),
        ])
        cls.links = flows.link_facts(cls.manifest, [])

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work, True)

    def test_html5_form_and_formaction_join_declared_routes_without_rules(self):
        route_edges = [
            (edge["from"], edge["to"], edge["route"], edge_view.generators(edge))
            for edge in self.links["edges"]
            if edge.get("route")
        ]
        self.assertEqual(
            route_edges,
            [
                ("templates/login.html::<module>", "app/routes.py::cancel_order", ["*", "POST", "/orders/{}/cancel"], ["analysis"]),
                ("templates/login.html::<module>", "app/routes.py::login", ["*", "POST", "/login"], ["analysis"]),
            ],
        )

    def test_dialog_empty_anchor_query_and_mailto_forms_emit_no_routes_or_gaps(self):
        login_gaps = [gap for gap in self.links["gaps"] if gap["site"].startswith("templates/login.html:")]
        self.assertEqual(login_gaps, [])

    def test_template_helper_and_computed_first_segment_emit_gaps_never_matching_wildcard_route(self):
        targets = {edge["to"] for edge in self.links["edges"] if edge.get("route")}
        self.assertNotIn("app/routes.py::root_wildcard", targets)
        dyn_gaps = [(gap["site"], gap["reason"]) for gap in self.links["gaps"] if gap["site"].startswith("templates/dynamic.html:")]
        self.assertEqual(
            dyn_gaps,
            [
                ("templates/dynamic.html:1", "rotta: route not a literal"),
                ("templates/dynamic.html:2", "rotta: route not a literal"),
            ],
        )


class WebStorageAndCookieProtocolTests(unittest.TestCase):
    DOM_LOCAL = "scip-typescript npm typescript 5.6.0 lib/`lib.dom.d.ts`/WindowLocalStorage#localStorage."
    DOM_SESSION = "scip-typescript npm typescript 5.6.0 lib/`lib.dom.d.ts`/WindowSessionStorage#sessionStorage."
    DOM_SET = "scip-typescript npm typescript 5.6.0 lib/`lib.dom.d.ts`/Storage#setItem()."
    DOM_GET = "scip-typescript npm typescript 5.6.0 lib/`lib.dom.d.ts`/Storage#getItem()."
    DOM_REMOVE = "scip-typescript npm typescript 5.6.0 lib/`lib.dom.d.ts`/Storage#removeItem()."
    DOM_COOKIE_STORE = "scip-typescript npm typescript 5.6.0 lib/`lib.dom.d.ts`/cookieStore."
    DOM_COOKIE_SET = "scip-typescript npm typescript 5.6.0 lib/`lib.dom.d.ts`/CookieStore#set()."
    DOM_COOKIE_GET = "scip-typescript npm typescript 5.6.0 lib/`lib.dom.d.ts`/CookieStore#get()."

    TS_SOURCES = {
        "web/prefs.ts": (
            "const THEME_KEY = 'ui.theme';\n\n"
            "export function saveTheme(): void {\n"
            "  localStorage.setItem(THEME_KEY, 'CANARY-SECRET-VALUE-1');\n"
            "  sessionStorage.setItem('tab.draft', 'CANARY-SECRET-VALUE-2');\n"
            "  cookieStore.set({ name: 'sid', value: 'CANARY-COOKIE-TOKEN' });\n"
            "}\n\n"
            "export function loadTheme(dynamicKey: string, genericBox: Storage): string | null {\n"
            "  void cookieStore.get('sid');\n"
            "  void sessionStorage.getItem('tab.draft');\n"
            "  void localStorage.getItem(dynamicKey);\n"
            "  void genericBox.removeItem('orphan');\n"
            "  return localStorage.getItem(THEME_KEY);\n"
            "}\n"
        ),
    }

    TS_OCCURRENCES = {
        "web/prefs.ts": [
            (1, "THEME_KEY", 1, "web/`prefs.ts`/THEME_KEY.", DEFINITION),
            ("export function saveTheme", "saveTheme", 1, "web/`prefs.ts`/saveTheme().", DEFINITION),
            ("localStorage.setItem(THEME_KEY", "localStorage", 1, DOM_LOCAL, READ),
            ("localStorage.setItem(THEME_KEY", "setItem", 1, DOM_SET, READ),
            ("localStorage.setItem(THEME_KEY", "THEME_KEY", 1, "web/`prefs.ts`/THEME_KEY.", READ),
            ("sessionStorage.setItem('tab.draft'", "sessionStorage", 1, DOM_SESSION, READ),
            ("sessionStorage.setItem('tab.draft'", "setItem", 1, DOM_SET, READ),
            ("cookieStore.set({ name: 'sid'", "cookieStore", 1, DOM_COOKIE_STORE, READ),
            ("cookieStore.set({ name: 'sid'", "set", 1, DOM_COOKIE_SET, READ),
            ("export function loadTheme", "loadTheme", 1, "web/`prefs.ts`/loadTheme().", DEFINITION),
            ("export function loadTheme", "dynamicKey", 1, "web/`prefs.ts`/loadTheme().(dynamicKey)", DEFINITION),
            ("export function loadTheme", "genericBox", 1, "web/`prefs.ts`/loadTheme().(genericBox)", DEFINITION),
            ("void cookieStore.get('sid')", "cookieStore", 1, DOM_COOKIE_STORE, READ),
            ("void cookieStore.get('sid')", "get", 1, DOM_COOKIE_GET, READ),
            ("void sessionStorage.getItem('tab.draft')", "sessionStorage", 1, DOM_SESSION, READ),
            ("void sessionStorage.getItem('tab.draft')", "getItem", 1, DOM_GET, READ),
            ("void localStorage.getItem(dynamicKey)", "localStorage", 1, DOM_LOCAL, READ),
            ("void localStorage.getItem(dynamicKey)", "getItem", 1, DOM_GET, READ),
            ("void localStorage.getItem(dynamicKey)", "dynamicKey", 1, "web/`prefs.ts`/loadTheme().(dynamicKey)", READ),
            ("void genericBox.removeItem('orphan')", "genericBox", 1, "web/`prefs.ts`/loadTheme().(genericBox)", READ),
            ("void genericBox.removeItem('orphan')", "removeItem", 1, DOM_REMOVE, READ),
            ("return localStorage.getItem(THEME_KEY)", "localStorage", 1, DOM_LOCAL, READ),
            ("return localStorage.getItem(THEME_KEY)", "getItem", 1, DOM_GET, READ),
            ("return localStorage.getItem(THEME_KEY)", "THEME_KEY", 1, "web/`prefs.ts`/THEME_KEY.", READ),
        ],
    }

    def test_web_storage_and_cookie_store_link_keys_without_recording_values(self):
        work = Path(tempfile.mkdtemp(prefix="protocol-dom-")).resolve()
        self.addCleanup(shutil.rmtree, work, True)
        manifest = _write_indexed_project(work, "typescript", self.TS_SOURCES, self.TS_OCCURRENCES, TS_PREFIX)
        links = flows.link_facts(manifest, [])

        self.assertEqual(
            links["stores"],
            {
                "cookies/sid": {
                    "writes": ["web/prefs.ts::saveTheme"],
                    "reads": ["web/prefs.ts::loadTheme"],
                },
                "localStorage/ui.theme": {
                    "writes": ["web/prefs.ts::saveTheme"],
                    "reads": ["web/prefs.ts::loadTheme"],
                },
                "sessionStorage/tab.draft": {
                    "writes": ["web/prefs.ts::saveTheme"],
                    "reads": ["web/prefs.ts::loadTheme"],
                },
            },
        )
        serialized = json.dumps(links)
        self.assertNotIn("CANARY-", serialized)
        gap_reasons = sorted(gap["reason"] for gap in links["gaps"])
        self.assertIn("legge localStorage: key not a literal", gap_reasons)
        self.assertIn("scrive Storage: receiver is neither localStorage nor sessionStorage", gap_reasons)


class SqlProtocolAndSystemMapOwnershipTests(unittest.TestCase):
    SQLITE_EXEC = "scip-python python python-stdlib 3.12 sqlite3/Cursor#execute()."
    JDBC_PREP_OVERLOAD = "scip-java maven jdk 21 java/sql/Connection#prepareStatement(+1)."

    PY_SQL_SOURCES = {
        "db/schema.sql": (
            "CREATE TABLE public.users (\n"
            "    id INTEGER PRIMARY KEY,\n"
            "    username TEXT NOT NULL\n"
            ");\n"
            "CREATE TABLE contacts (\n"
            "    id INTEGER PRIMARY KEY,\n"
            "    owner_id INTEGER REFERENCES users(id)\n"
            ");\n"
            "CREATE INDEX idx_contacts_owner ON contacts(owner_id);\n"
        ),
        "app/repo.py": (
            "def add_user(cur, username):\n"
            "    cur.execute(\"INSERT INTO users (username) VALUES ('CANARY_SQL_SECRET')\")\n\n"
            "def find_user(cur, uid):\n"
            "    cur.execute(f'WITH recent AS (SELECT id, username FROM users WHERE id = {uid}) SELECT * FROM recent')\n\n"
            "def dynamic_table(cur, tbl):\n"
            "    cur.execute(f'SELECT * FROM {tbl}')\n"
        ),
    }

    PY_SQL_OCCURRENCES = {
        "app/repo.py": [
            ("def add_user", "add_user", 1, "`app.repo`/add_user().", DEFINITION),
            ("def add_user", "cur", 1, "`app.repo`/add_user().(cur)", DEFINITION),
            ("def add_user", "username", 1, "`app.repo`/add_user().(username)", DEFINITION),
            ("cur.execute(\"INSERT INTO users", "cur", 1, "`app.repo`/add_user().(cur)", READ),
            ("cur.execute(\"INSERT INTO users", "execute", 1, SQLITE_EXEC, READ),
            ("def find_user", "find_user", 1, "`app.repo`/find_user().", DEFINITION),
            ("def find_user", "cur", 1, "`app.repo`/find_user().(cur)", DEFINITION),
            ("def find_user", "uid", 1, "`app.repo`/find_user().(uid)", DEFINITION),
            ("cur.execute(f'WITH recent", "cur", 1, "`app.repo`/find_user().(cur)", READ),
            ("cur.execute(f'WITH recent", "execute", 1, SQLITE_EXEC, READ),
            ("cur.execute(f'WITH recent", "uid", 1, "`app.repo`/find_user().(uid)", READ),
            ("def dynamic_table", "dynamic_table", 1, "`app.repo`/dynamic_table().", DEFINITION),
            ("def dynamic_table", "cur", 1, "`app.repo`/dynamic_table().(cur)", DEFINITION),
            ("def dynamic_table", "tbl", 1, "`app.repo`/dynamic_table().(tbl)", DEFINITION),
            ("cur.execute(f'SELECT * FROM {tbl}')", "cur", 1, "`app.repo`/dynamic_table().(cur)", READ),
            ("cur.execute(f'SELECT * FROM {tbl}')", "execute", 1, SQLITE_EXEC, READ),
            ("cur.execute(f'SELECT * FROM {tbl}')", "tbl", 1, "`app.repo`/dynamic_table().(tbl)", READ),
        ],
    }

    def test_sql_ddl_and_dml_exclude_ctes_fk_references_and_verify_database_nodes(self):
        work = Path(tempfile.mkdtemp(prefix="protocol-sql-")).resolve()
        self.addCleanup(shutil.rmtree, work, True)
        manifest = _write_indexed_project(work, "python", self.PY_SQL_SOURCES, self.PY_SQL_OCCURRENCES, PY_PREFIX)
        links = flows.link_facts(manifest, [])

        self.assertEqual(
            links["stores"],
            {
                "sql/contacts": {
                    "writes": ["db/schema.sql::<module>"],
                    "reads": [],
                },
                "sql/users": {
                    "writes": ["app/repo.py::add_user", "db/schema.sql::<module>"],
                    "reads": ["app/repo.py::find_user"],
                },
            },
        )
        self.assertEqual(links["store_types"].get("sql"), "database")
        self.assertNotIn("CANARY_SQL_SECRET", json.dumps(links))
        self.assertIn(
            ("app/repo.py:8", "sql: table name is not a literal"),
            [(g["site"], g["reason"]) for g in links["gaps"]],
        )

        proposal = system_map.validate({
            "scope": ["accesso e identità"],
            "nodes": [
                {"name": "User Repo", "type": "servizio o API", "members": ["app/repo.py"]},
                {"name": "Accounts DB", "type": "database", "members": ["db/schema.sql"]},
            ],
            "flows": [
                {
                    "name": "Registrazione nuovo utente",
                    "area": "accesso e identità",
                    "types": ["funzionale"],
                    "nodes": ["User Repo", "Accounts DB"],
                    "entries": ["User Repo"],
                    "effects": ["Accounts DB"],
                    "arrows": [{"from": "User Repo", "to": "Accounts DB", "data": "riga utente"}],
                },
            ],
        })
        verified = system_map.verify(manifest, links, proposal)["flows"][0]
        self.assertEqual((verified["status"], verified["reachability"]), ("accepted", "verified"))
        self.assertEqual(verified["arrows"][0]["asserts"], ["scrive"])
        self.assertEqual(verified["arrows"][0]["via"], ["sql/users"])

    def test_java_jdbc_overloaded_prepare_statement_matches_declarative_descriptor(self):
        java_sources = {
            "src/LedgerDao.java": (
                "package sample;\n"
                "import java.sql.Connection;\n"
                "public class LedgerDao {\n"
                "    public void insertTx(Connection conn) throws Exception {\n"
                '        conn.prepareStatement("INSERT INTO transactions (amount) VALUES (?)", 1);\n'
                "    }\n"
                "}\n"
            ),
        }
        java_occ = {
            "src/LedgerDao.java": [
                ("public class LedgerDao", "LedgerDao", 1, "sample/LedgerDao#", DEFINITION),
                ("public void insertTx", "insertTx", 1, "sample/LedgerDao#insertTx().", DEFINITION),
                ("public void insertTx", "conn", 1, "sample/LedgerDao#insertTx().(conn)", DEFINITION),
                ("conn.prepareStatement", "conn", 1, "sample/LedgerDao#insertTx().(conn)", READ),
                ("conn.prepareStatement", "prepareStatement", 1, self.JDBC_PREP_OVERLOAD, READ),
            ],
        }
        work = Path(tempfile.mkdtemp(prefix="protocol-jdbc-")).resolve()
        self.addCleanup(shutil.rmtree, work, True)
        manifest = _write_indexed_project(work, "java", java_sources, java_occ, JV_PREFIX)
        links = flows.link_facts(manifest, [])
        self.assertEqual(
            links["stores"],
            {"sql/transactions": {"writes": ["src/LedgerDao.java::LedgerDao.insertTx"], "reads": []}},
        )


class LexicalConfigAndEnvConstantUrlTests(unittest.TestCase):
    REQ_GET = "scip-python python requests 2.32.3 `requests.api`/get()."
    REQ_POST = "scip-python python requests 2.32.3 `requests.api`/post()."
    REQ_POST_URL_PARAM = "scip-python python requests 2.32.3 `requests.api`/post().(url)"
    OS_GETENV = "scip-python python python-stdlib 3.12 os/getenv()."

    SOURCES = {
        "app/web.py": (
            "import os\n"
            "import requests\n\n"
            "GLOBAL_CFG = {}\n"
            "GLOBAL_CFG['url'] = '/internal/health'\n\n"
            "def create_app():\n"
            "    box = Holder()\n"
            "    box.settings['BALANCES_URI'] = f\"http://{os.getenv('BALANCES_ADDR')}/balances\"\n"
            "    box.settings['ORDERS_URI'] = os.getenv('ORDERS_ENDPOINT')\n\n"
            "    def read_balance(account_id):\n"
            "        return requests.get(f\"{box.settings['BALANCES_URI']}/{account_id}\")\n\n"
            "    def submit_order(body):\n"
            "        return requests.post(url=box.settings['ORDERS_URI'])\n\n"
            "    return read_balance, submit_order\n\n"
            "def untrusted_webhook(payload):\n"
            "    return requests.get(payload['url'])\n"
        ),
        "services/ledger.py": (
            "def get_balance(account_id):\n"
            "    return 100\n\n"
            "def create_order():\n"
            "    return 'created'\n\n"
            "def health():\n"
            "    return 'ok'\n"
        ),
    }

    OCCURRENCES = {
        "app/web.py": [
            ("GLOBAL_CFG = {}", "GLOBAL_CFG", 1, "`app.web`/GLOBAL_CFG.", DEFINITION),
            ("GLOBAL_CFG['url'] = '/internal/health'", "GLOBAL_CFG", 1, "`app.web`/GLOBAL_CFG.", READ),
            ("def create_app", "create_app", 1, "`app.web`/create_app().", DEFINITION),
            ("box = Holder()", "box", 1, "`app.web`/create_app().box.", DEFINITION),
            ("box.settings['BALANCES_URI'] =", "box", 1, "`app.web`/create_app().box.", READ),
            ("os.getenv('BALANCES_ADDR')", "getenv", 1, OS_GETENV, READ),
            ("box.settings['ORDERS_URI'] =", "box", 1, "`app.web`/create_app().box.", READ),
            ("os.getenv('ORDERS_ENDPOINT')", "getenv", 1, OS_GETENV, READ),
            ("def read_balance", "read_balance", 1, "`app.web`/create_app().read_balance().", DEFINITION),
            ("def read_balance", "account_id", 1, "`app.web`/create_app().read_balance().(account_id)", DEFINITION),
            ("requests.get(f\"{box.settings['BALANCES_URI']}/{account_id}\")", "get", 1, REQ_GET, READ),
            ("requests.get(f\"{box.settings['BALANCES_URI']}/{account_id}\")", "box", 1, "`app.web`/create_app().box.", READ),
            ("requests.get(f\"{box.settings['BALANCES_URI']}/{account_id}\")", "account_id", 1, "`app.web`/create_app().read_balance().(account_id)", READ),
            ("def submit_order", "submit_order", 1, "`app.web`/create_app().submit_order().", DEFINITION),
            ("requests.post(url=box.settings['ORDERS_URI'])", "post", 1, REQ_POST, READ),
            ("requests.post(url=box.settings['ORDERS_URI'])", "url", 1, REQ_POST_URL_PARAM, READ),
            ("requests.post(url=box.settings['ORDERS_URI'])", "box", 1, "`app.web`/create_app().box.", READ),
            ("def untrusted_webhook", "untrusted_webhook", 1, "`app.web`/untrusted_webhook().", DEFINITION),
            ("def untrusted_webhook", "payload", 1, "`app.web`/untrusted_webhook().(payload)", DEFINITION),
            ("requests.get(payload['url'])", "get", 1, REQ_GET, READ),
            ("requests.get(payload['url'])", "payload", 1, "`app.web`/untrusted_webhook().(payload)", READ),
        ],
    }

    def test_closure_map_entries_and_premap_env_constants_fold_without_false_parameter_matches(self):
        work = Path(tempfile.mkdtemp(prefix="protocol-const-")).resolve()
        self.addCleanup(shutil.rmtree, work, True)
        manifest = _write_indexed_project(work, "python", self.SOURCES, self.OCCURRENCES, PY_PREFIX)
        manifest.with_name("premap.json").write_text(
            json.dumps({
                "schema": "daodan/premap/v1",
                "profiles": [
                    {
                        "profile": "default",
                        "tool": "compose",
                        "declared_in": "docker-compose.yml",
                        "units": ["web", "ledger"],
                        "config": {
                            "environment": {
                                "web": {
                                    "BALANCES_ADDR": "ledger:8080",
                                    "ORDERS_ENDPOINT": "http://ledger:8080/api/orders",
                                }
                            }
                        },
                    }
                ],
            }),
            encoding="utf-8",
        )
        _write_noir_routes(manifest, [
            noir_route("/balances/{account_id}", "GET", "services/ledger.py", "get_balance", 1),
            noir_route("/api/orders", "POST", "services/ledger.py", "create_order", 4),
            noir_route("/internal/health", "GET", "services/ledger.py", "health", 7),
        ])
        links = flows.link_facts(manifest, [])
        route_edges = sorted(
            (edge["from"], edge["to"], tuple(edge["route"]))
            for edge in links["edges"]
            if edge.get("route")
        )
        self.assertEqual(
            route_edges,
            [
                ("app/web.py::create_app.read_balance", "services/ledger.py::get_balance", ("*", "GET", "/balances/{}")),
                ("app/web.py::create_app.submit_order", "services/ledger.py::create_order", ("*", "POST", "/api/orders")),
            ],
        )
        # Parameter `payload['url']` must NEVER match unrelated `GLOBAL_CFG['url'] = '/internal/health'`.
        self.assertFalse([e for e in links["edges"] if e["from"] == "app/web.py::untrusted_webhook" and e.get("route")])
        webhook_gaps = [g for g in links["gaps"] if g["symbol"] == "app/web.py::untrusted_webhook"]
        self.assertEqual(len(webhook_gaps), 1)
        self.assertEqual(webhook_gaps[0]["reason"], "rotta: route not a literal")


if __name__ == "__main__":
    unittest.main()
