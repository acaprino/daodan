"""Deterministic shared in-memory stores deduced from non-local SCIP `project-value` containers."""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS))

from daodan.core import code_graph  # noqa: E402
from daodan.core.analyzer_strategy import ModuleIndexerAdapter  # noqa: E402
from daodan.core import edge_view  # noqa: E402
from daodan.core import engine_pass  # noqa: E402
from daodan.core import flows  # noqa: E402
from daodan.core import resolve_edges  # noqa: E402
from daodan.core import system_map  # noqa: E402
import test_codebase_map_code_graph as graph_tests  # noqa: E402
from test_codebase_map_flows import read_project  # noqa: E402

DEFINITION, READ = 1, 8
PY_PREFIX = "scip-python python app 0.1.0 "
TS_PREFIX = "scip-typescript npm app 1.0.0 "
JV_PREFIX = "maven com.example app 1.0.0 "


def _occurrence(line: int, start: int, end: int, symbol: str, role: int) -> bytes:
    return (
        graph_tests._field(1, b"".join(graph_tests._varint(n) for n in (line - 1, start, end)))
        + graph_tests._field(2, symbol)
        + graph_tests._field(3, role)
    )


def _line_of(text: str, marker: int | str) -> int:
    if isinstance(marker, int):
        return marker
    [number] = [num for num, line in enumerate(text.split("\n"), 1) if marker in line]
    return number


def _build_scip(sources: dict[str, str], occurrences: dict[str, list[tuple]], prefix: str) -> bytes:
    documents = []
    for rel, items in occurrences.items():
        lines = sources[rel].split("\n")
        encoded = []
        for marker, word, nth, symbol, role in items:
            line = _line_of(sources[rel], marker)
            start = -1
            for _ in range(nth):
                start = lines[line - 1].index(word, start + 1)
            full_symbol = symbol if " " in symbol else prefix + symbol
            encoded.append(_occurrence(line, start, start + len(word), full_symbol, role))
        documents.append(graph_tests._field(2, graph_tests._field(1, rel) + b"".join(graph_tests._field(2, o) for o in encoded)))
    return b"".join(documents)


def _write_indexed_project(work: Path, language: str, sources: dict[str, str], occurrences: dict[str, list[tuple]], prefix: str) -> Path:
    manifest = read_project(work, sources)
    scip_path = work / "index.scip"
    scip_path.write_bytes(_build_scip(sources, occurrences, prefix))
    spec = engine_pass.ENGINE_LANGUAGES[language]
    strategy = ModuleIndexerAdapter(spec.indexer)
    adapter, version = strategy.module, strategy.version()
    with code_graph.Snapshot(manifest) as snap:
        index = code_graph.Index(snap.root)
        index.load(scip_path)
        hops, traversal, _prepared = code_graph.adapter_traversal(adapter, index, snap)
        static_sites = adapter.static(index) if hasattr(adapter, "static") else None
        built = code_graph.build(
            index, snap, language, hops, {"name": spec.name, "version": version}, {}, traversal, static_sites,
        )
        code_graph.write_store(
            snap, resolve_edges.default_edge_store(manifest), {language: built}, f"{spec.name}@{version}",
        )
    return manifest


class NonLocalSymbolGrammarTests(unittest.TestCase):
    def test_scip_grammar_accepts_module_and_type_terms_and_rejects_locals_parameters_and_callables(self):
        accept = (
            "scip-python python app 0.1 `app.cache`/USERS_CACHE.",
            "scip-python python app 0.1 `app.repo`/Repo#cache.",
            "scip-typescript npm app 1.0 src/`session.ts`/sessions.",
            "scip-typescript npm app 1.0 src/`Store.ts`/Store#items.",
            "maven com.example app 1.0 sample/LedgerController#cache.",
            "scip-go gomod app . `pkg/store`/sessions.",
            "rust-analyzer cargo app 0.1 store/SESSIONS.",
            "scip-dotnet nuget App 1.0 App/Store#_cache.",
        )
        for symbol in accept:
            with self.subTest(symbol=symbol):
                self.assertTrue(code_graph.non_local_value_symbol(symbol, "variable"))
                self.assertTrue(code_graph.non_local_value_symbol(symbol, "property"))

        reject = (
            ("local 4", "variable"),
            ("src/a.ts#local 2", "variable"),
            ("scip-python python app 0.1 `app.cache`/load().(uid)", "parameter"),
            ("scip-python python app 0.1 `app.cache`/load().buf.", "variable"),
            ("scip-python python app 0.1 `app.cache`/load().", "function"),
            ("scip-python python app 0.1 `app.cache`/Repo#", "class"),
            ("scip-python python app 0.1 `app.cache`/__init__:", "module"),
        )
        for symbol, detail in reject:
            with self.subTest(symbol=symbol, detail=detail):
                self.assertFalse(code_graph.non_local_value_symbol(symbol, detail))


class PythonMemoryStoreTests(unittest.TestCase):
    SOURCES = {
        "app/cache.py": (
            "USERS_CACHE = {}\n"
            "LIMITS = {'max': 5}\n"
            "EVENTS = []\n"
            "SCALAR = 'users'\n\n"
            "def save_user(uid, user):\n"
            "    USERS_CACHE[uid] = user\n\n"
            "def evict_user(uid):\n"
            "    del USERS_CACHE[uid]\n\n"
            "def get_user(uid):\n"
            "    return USERS_CACHE.get(uid)\n\n"
            "def has_user(uid):\n"
            "    return uid in USERS_CACHE\n\n"
            "def read_limit():\n"
            "    return LIMITS['max']\n\n"
            "def record_event(item):\n"
            "    EVENTS.append(item)\n\n"
            "def set_scalar(name):\n"
            "    global SCALAR\n"
            "    SCALAR = name\n\n"
            "def get_scalar():\n"
            "    return SCALAR\n\n"
            "def local_scratch(key, val):\n"
            "    buf = {}\n"
            "    buf[key] = val\n"
            "    return buf[key]\n"
        ),
        "app/service.py": (
            "class Helper:\n"
            "    def run(self, x):\n"
            "        pass\n"
            "    def fetch(self, x):\n"
            "        return x\n\n"
            "class Service:\n"
            "    helper: Helper\n"
            "    def __init__(self, helper: Helper):\n"
            "        self.helper = helper\n"
            "    def execute(self, item):\n"
            "        self.helper.run(item)\n"
            "    def query(self, item):\n"
            "        return self.helper.fetch(item)\n"
        ),
        "app/external_sdk.py": (
            "import broker\n\n"
            "CLIENT = None\n\n"
            "def push_job(job):\n"
            "    CLIENT.publish(job)\n\n"
            "def pull_job():\n"
            "    return CLIENT.consume()\n"
        ),
        "tests/test_cache.py": (
            "from app import cache\n\n"
            "TEST_ONLY = {}\n\n"
            "def test_roundtrip():\n"
            "    TEST_ONLY['k'] = 1\n"
            "    assert TEST_ONLY['k'] == 1\n"
            "    cache.EVENTS.pop()\n"
        ),
    }

    STDLIB_DICT_GET = "scip-python python python-stdlib 3.12 builtins/dict#get()."
    STDLIB_LIST_APPEND = "scip-python python python-stdlib 3.12 builtins/list#append()."
    STDLIB_LIST_POP = "scip-python python python-stdlib 3.12 builtins/list#pop()."
    BROKER_PUB = "scip-python python broker 1.0 `broker`/Client#publish()."
    BROKER_SUB = "scip-python python broker 1.0 `broker`/Client#consume()."

    OCCURRENCES = {
        "app/cache.py": [
            (1, "USERS_CACHE", 1, "`app.cache`/USERS_CACHE.", DEFINITION),
            (2, "LIMITS", 1, "`app.cache`/LIMITS.", DEFINITION),
            (3, "EVENTS", 1, "`app.cache`/EVENTS.", DEFINITION),
            (4, "SCALAR", 1, "`app.cache`/SCALAR.", DEFINITION),
            ("def save_user", "save_user", 1, "`app.cache`/save_user().", DEFINITION),
            ("def save_user", "uid", 1, "`app.cache`/save_user().(uid)", DEFINITION),
            ("def save_user", "user", 2, "`app.cache`/save_user().(user)", DEFINITION),
            ("USERS_CACHE[uid] = user", "USERS_CACHE", 1, "`app.cache`/USERS_CACHE.", READ),
            ("USERS_CACHE[uid] = user", "uid", 1, "`app.cache`/save_user().(uid)", READ),
            ("USERS_CACHE[uid] = user", "user", 1, "`app.cache`/save_user().(user)", READ),
            ("def evict_user", "evict_user", 1, "`app.cache`/evict_user().", DEFINITION),
            ("def evict_user", "uid", 1, "`app.cache`/evict_user().(uid)", DEFINITION),
            ("del USERS_CACHE[uid]", "USERS_CACHE", 1, "`app.cache`/USERS_CACHE.", READ),
            ("del USERS_CACHE[uid]", "uid", 1, "`app.cache`/evict_user().(uid)", READ),
            ("def get_user", "get_user", 1, "`app.cache`/get_user().", DEFINITION),
            ("def get_user", "uid", 1, "`app.cache`/get_user().(uid)", DEFINITION),
            ("return USERS_CACHE.get(uid)", "USERS_CACHE", 1, "`app.cache`/USERS_CACHE.", READ),
            ("return USERS_CACHE.get(uid)", "get", 1, STDLIB_DICT_GET, READ),
            ("return USERS_CACHE.get(uid)", "uid", 1, "`app.cache`/get_user().(uid)", READ),
            ("def has_user", "has_user", 1, "`app.cache`/has_user().", DEFINITION),
            ("def has_user", "uid", 1, "`app.cache`/has_user().(uid)", DEFINITION),
            ("return uid in USERS_CACHE", "uid", 1, "`app.cache`/has_user().(uid)", READ),
            ("return uid in USERS_CACHE", "USERS_CACHE", 1, "`app.cache`/USERS_CACHE.", READ),
            ("def read_limit", "read_limit", 1, "`app.cache`/read_limit().", DEFINITION),
            ("return LIMITS['max']", "LIMITS", 1, "`app.cache`/LIMITS.", READ),
            ("def record_event", "record_event", 1, "`app.cache`/record_event().", DEFINITION),
            ("def record_event", "item", 1, "`app.cache`/record_event().(item)", DEFINITION),
            ("EVENTS.append(item)", "EVENTS", 1, "`app.cache`/EVENTS.", READ),
            ("EVENTS.append(item)", "append", 1, STDLIB_LIST_APPEND, READ),
            ("EVENTS.append(item)", "item", 1, "`app.cache`/record_event().(item)", READ),
            ("def set_scalar", "set_scalar", 1, "`app.cache`/set_scalar().", DEFINITION),
            ("def set_scalar", "name", 1, "`app.cache`/set_scalar().(name)", DEFINITION),
            ("SCALAR = name", "SCALAR", 1, "`app.cache`/SCALAR.", READ),
            ("SCALAR = name", "name", 1, "`app.cache`/set_scalar().(name)", READ),
            ("def get_scalar", "get_scalar", 1, "`app.cache`/get_scalar().", DEFINITION),
            ("return SCALAR", "SCALAR", 1, "`app.cache`/SCALAR.", READ),
            ("def local_scratch", "local_scratch", 1, "`app.cache`/local_scratch().", DEFINITION),
            ("def local_scratch", "key", 1, "`app.cache`/local_scratch().(key)", DEFINITION),
            ("def local_scratch", "val", 1, "`app.cache`/local_scratch().(val)", DEFINITION),
            ("buf = {}", "buf", 1, "`app.cache`/local_scratch().buf.", DEFINITION),
            ("buf[key] = val", "buf", 1, "`app.cache`/local_scratch().buf.", READ),
            ("buf[key] = val", "key", 1, "`app.cache`/local_scratch().(key)", READ),
            ("buf[key] = val", "val", 1, "`app.cache`/local_scratch().(val)", READ),
            ("return buf[key]", "buf", 1, "`app.cache`/local_scratch().buf.", READ),
            ("return buf[key]", "key", 1, "`app.cache`/local_scratch().(key)", READ),
        ],
        "app/service.py": [
            ("class Helper:", "Helper", 1, "`app.service`/Helper#", DEFINITION),
            ("def run", "run", 1, "`app.service`/Helper#run().", DEFINITION),
            ("def fetch", "fetch", 1, "`app.service`/Helper#fetch().", DEFINITION),
            ("def fetch", "x", 1, "`app.service`/Helper#fetch().(x)", DEFINITION),
            ("return x", "x", 1, "`app.service`/Helper#fetch().(x)", READ),
            ("class Service:", "Service", 1, "`app.service`/Service#", DEFINITION),
            ("    helper: Helper", "helper", 1, "`app.service`/Service#helper.", DEFINITION),
            ("    helper: Helper", "Helper", 1, "`app.service`/Helper#", READ),
            ("def __init__", "__init__", 1, "`app.service`/Service#__init__().", DEFINITION),
            ("def __init__", "helper", 1, "`app.service`/Service#__init__().(helper)", DEFINITION),
            ("def __init__", "Helper", 1, "`app.service`/Helper#", READ),
            ("self.helper = helper", "helper", 1, "`app.service`/Service#helper.", READ),
            ("self.helper = helper", "helper", 2, "`app.service`/Service#__init__().(helper)", READ),
            ("def execute", "execute", 1, "`app.service`/Service#execute().", DEFINITION),
            ("def execute", "item", 1, "`app.service`/Service#execute().(item)", DEFINITION),
            ("self.helper.run(item)", "self", 1, "`app.service`/Service#execute().(self)", READ),
            ("self.helper.run(item)", "helper", 1, "`app.service`/Service#helper.", READ),
            ("self.helper.run(item)", "run", 1, "`app.service`/Helper#run().", READ),
            ("self.helper.run(item)", "item", 1, "`app.service`/Service#execute().(item)", READ),
            ("def query", "query", 1, "`app.service`/Service#query().", DEFINITION),
            ("def query", "item", 1, "`app.service`/Service#query().(item)", DEFINITION),
            ("return self.helper.fetch(item)", "self", 1, "`app.service`/Service#query().(self)", READ),
            ("return self.helper.fetch(item)", "helper", 1, "`app.service`/Service#helper.", READ),
            ("return self.helper.fetch(item)", "fetch", 1, "`app.service`/Helper#fetch().", READ),
            ("return self.helper.fetch(item)", "item", 1, "`app.service`/Service#query().(item)", READ),
        ],
        "app/external_sdk.py": [
            ("import broker", "broker", 1, "scip-python python broker 1.0 `broker`/__init__:", READ),
            ("CLIENT = None", "CLIENT", 1, "`app.external_sdk`/CLIENT.", DEFINITION),
            ("def push_job", "push_job", 1, "`app.external_sdk`/push_job().", DEFINITION),
            ("def push_job", "job", 2, "`app.external_sdk`/push_job().(job)", DEFINITION),
            ("CLIENT.publish(job)", "CLIENT", 1, "`app.external_sdk`/CLIENT.", READ),
            ("CLIENT.publish(job)", "publish", 1, BROKER_PUB, READ),
            ("CLIENT.publish(job)", "job", 1, "`app.external_sdk`/push_job().(job)", READ),
            ("def pull_job", "pull_job", 1, "`app.external_sdk`/pull_job().", DEFINITION),
            ("return CLIENT.consume()", "CLIENT", 1, "`app.external_sdk`/CLIENT.", READ),
            ("return CLIENT.consume()", "consume", 1, BROKER_SUB, READ),
        ],
        "tests/test_cache.py": [
            ("from app import cache", "cache", 1, "`app.cache`/__init__:", READ),
            ("TEST_ONLY = {}", "TEST_ONLY", 1, "`tests.test_cache`/TEST_ONLY.", DEFINITION),
            ("def test_roundtrip", "test_roundtrip", 1, "`tests.test_cache`/test_roundtrip().", DEFINITION),
            ("TEST_ONLY['k'] = 1", "TEST_ONLY", 1, "`tests.test_cache`/TEST_ONLY.", READ),
            ("assert TEST_ONLY['k'] == 1", "TEST_ONLY", 1, "`tests.test_cache`/TEST_ONLY.", READ),
            ("cache.EVENTS.pop()", "cache", 1, "`app.cache`/__init__:", READ),
            ("cache.EVENTS.pop()", "EVENTS", 1, "`app.cache`/EVENTS.", READ),
            ("cache.EVENTS.pop()", "pop", 1, STDLIB_LIST_POP, READ),
        ],
    }

    @classmethod
    def setUpClass(cls):
        cls.work = Path(tempfile.mkdtemp(prefix="memory-stores-py-")).resolve()
        cls.manifest = _write_indexed_project(cls.work, "python", cls.SOURCES, cls.OCCURRENCES, PY_PREFIX)
        # Tie package `broker` to an external service so `CLIENT` in `external_sdk.py` is recognized as a service SDK.
        cls.manifest.with_name("technologies.json").write_text(
            json.dumps({
                "schema": "daodan/technologies/v1",
                "technologies": [{
                    "id": "rabbitmq", "name": "RabbitMQ", "kind": "service", "type": "coda",
                    "signs": [{"sign": "package", "strength": "declared", "path": "requirements.txt", "line": 1, "value": "broker"}],
                }],
                "modules": [{"libraries": [{"ecosystem": "pypi", "name": "broker", "path": "requirements.txt", "id": "rabbitmq"}]}],
            }),
            encoding="utf-8",
        )
        cls.links = flows.link_facts(cls.manifest, [])

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.work, True)

    def test_only_the_shared_product_container_becomes_a_memory_store(self):
        self.assertEqual(
            self.links["stores"],
            {
                "memory/app/cache.py/USERS_CACHE": {
                    "writes": ["app/cache.py::evict_user", "app/cache.py::save_user"],
                    "reads": ["app/cache.py::get_user", "app/cache.py::has_user"],
                },
            },
        )

    def test_memory_store_edges_carry_analysis_provenance_without_model_rule_flag(self):
        store_node = "store:memory/app/cache.py/USERS_CACHE"
        store_edges = [e for e in self.links["edges"] if e["type"] in ("scrive", "legge")]
        self.assertEqual(len(store_edges), 4)
        for edge in store_edges:
            self.assertNotIn("rule", edge)
            self.assertEqual(edge["origin"], "dedotto")
            self.assertEqual(edge_view.generators(edge), ["analysis"])
        traced = flows.trace(self.links, "app/cache.py::save_user", "from")
        self.assertIn(store_node, traced["nodes"])
        self.assertIn("app/cache.py::get_user", traced["nodes"])
        self.assertIn("app/cache.py::has_user", traced["nodes"])

    def test_explicit_store_rules_on_wrapper_callees_suppress_backing_memory_store(self):
        rules = flows.validate_rules([
            {"callee": "app/cache.py::save_user", "link": "scrive", "store": "users", "key": "arg0"},
            {"callee": "app/cache.py::evict_user", "link": "scrive", "store": "users", "key": "arg0"},
            {"callee": "app/cache.py::get_user", "link": "legge", "store": "users", "key": "arg0"},
            {"callee": "app/cache.py::has_user", "link": "legge", "store": "users", "key": "arg0"},
        ])
        ruled_links = flows.link_facts(self.manifest, rules)
        self.assertNotIn("memory/app/cache.py/USERS_CACHE", ruled_links["stores"])


class JavaAndTypeScriptMemoryStoreTests(unittest.TestCase):
    JAVA_SOURCES = {
        "src/OrderRepo.java": (
            "package sample;\n"
            "public interface OrderRepo {\n"
            "    void save(String id);\n"
            "    String find(String id);\n"
            "}\n"
        ),
        "src/LedgerController.java": (
            "package sample;\n"
            "import java.util.Deque;\n"
            "import java.util.Map;\n"
            "public class LedgerController {\n"
            "    private CacheBox<String, String> cache;\n"
            "    private CacheBox<String, Deque<String>> history;\n"
            "    private OrderRepo repo;\n"
            "    public String submit(String uuid, String tx) {\n"
            "        this.repo.save(uuid);\n"
            "        if (this.cache.asMap().containsKey(uuid)) {\n"
            "            return this.repo.find(uuid);\n"
            "        }\n"
            "        this.cache.put(uuid, tx);\n"
            "        return tx;\n"
            "    }\n"
            "    public void appendHistory(String accountId, String tx) {\n"
            "        this.history.get(accountId).addFirst(tx);\n"
            "    }\n"
            "    public Deque<String> readHistory(String accountId) {\n"
            "        return this.history.get(accountId);\n"
            "    }\n"
            "}\n"
        ),
    }

    EXT_AS_MAP = "maven org.cachebox cachebox 2.0 org/cachebox/CacheBox#asMap()."
    EXT_CONTAINS = "maven jdk java 21 java/util/Map#containsKey()."
    EXT_PUT = "maven org.cachebox cachebox 2.0 org/cachebox/CacheBox#put()."
    EXT_GET = "maven org.cachebox cachebox 2.0 org/cachebox/CacheBox#get()."
    EXT_ADD_FIRST = "maven jdk java 21 java/util/Deque#addFirst()."

    JAVA_OCCURRENCES = {
        "src/OrderRepo.java": [
            ("public interface OrderRepo", "OrderRepo", 1, "sample/OrderRepo#", DEFINITION),
            ("void save", "save", 1, "sample/OrderRepo#save().", DEFINITION),
            ("String find", "find", 1, "sample/OrderRepo#find().", DEFINITION),
        ],
        "src/LedgerController.java": [
            ("public class LedgerController", "LedgerController", 1, "sample/LedgerController#", DEFINITION),
            ("private CacheBox<String, String> cache;", "cache", 1, "sample/LedgerController#cache.", DEFINITION),
            ("private CacheBox<String, Deque<String>> history;", "history", 1, "sample/LedgerController#history.", DEFINITION),
            ("private OrderRepo repo;", "OrderRepo", 1, "sample/OrderRepo#", READ),
            ("private OrderRepo repo;", "repo", 1, "sample/LedgerController#repo.", DEFINITION),
            ("public String submit", "submit", 1, "sample/LedgerController#submit().", DEFINITION),
            ("public String submit", "uuid", 1, "sample/LedgerController#submit().(uuid)", DEFINITION),
            ("public String submit", "tx", 1, "sample/LedgerController#submit().(tx)", DEFINITION),
            ("this.repo.save(uuid);", "repo", 1, "sample/LedgerController#repo.", READ),
            ("this.repo.save(uuid);", "save", 1, "sample/OrderRepo#save().", READ),
            ("this.repo.save(uuid);", "uuid", 1, "sample/LedgerController#submit().(uuid)", READ),
            ("this.cache.asMap().containsKey(uuid)", "cache", 1, "sample/LedgerController#cache.", READ),
            ("this.cache.asMap().containsKey(uuid)", "asMap", 1, EXT_AS_MAP, READ),
            ("this.cache.asMap().containsKey(uuid)", "containsKey", 1, EXT_CONTAINS, READ),
            ("this.cache.asMap().containsKey(uuid)", "uuid", 1, "sample/LedgerController#submit().(uuid)", READ),
            ("return this.repo.find(uuid);", "repo", 1, "sample/LedgerController#repo.", READ),
            ("return this.repo.find(uuid);", "find", 1, "sample/OrderRepo#find().", READ),
            ("return this.repo.find(uuid);", "uuid", 1, "sample/LedgerController#submit().(uuid)", READ),
            ("this.cache.put(uuid, tx);", "cache", 1, "sample/LedgerController#cache.", READ),
            ("this.cache.put(uuid, tx);", "put", 1, EXT_PUT, READ),
            ("this.cache.put(uuid, tx);", "uuid", 1, "sample/LedgerController#submit().(uuid)", READ),
            ("this.cache.put(uuid, tx);", "tx", 1, "sample/LedgerController#submit().(tx)", READ),
            ("return tx;", "tx", 1, "sample/LedgerController#submit().(tx)", READ),
            ("public void appendHistory", "appendHistory", 1, "sample/LedgerController#appendHistory().", DEFINITION),
            ("public void appendHistory", "accountId", 1, "sample/LedgerController#appendHistory().(accountId)", DEFINITION),
            ("public void appendHistory", "tx", 1, "sample/LedgerController#appendHistory().(tx)", DEFINITION),
            ("this.history.get(accountId).addFirst(tx);", "history", 1, "sample/LedgerController#history.", READ),
            ("this.history.get(accountId).addFirst(tx);", "get", 1, EXT_GET, READ),
            ("this.history.get(accountId).addFirst(tx);", "accountId", 1, "sample/LedgerController#appendHistory().(accountId)", READ),
            ("this.history.get(accountId).addFirst(tx);", "addFirst", 1, EXT_ADD_FIRST, READ),
            ("this.history.get(accountId).addFirst(tx);", "tx", 1, "sample/LedgerController#appendHistory().(tx)", READ),
            ("public Deque<String> readHistory", "readHistory", 1, "sample/LedgerController#readHistory().", DEFINITION),
            ("public Deque<String> readHistory", "accountId", 1, "sample/LedgerController#readHistory().(accountId)", DEFINITION),
            ("return this.history.get(accountId);", "history", 1, "sample/LedgerController#history.", READ),
            ("return this.history.get(accountId);", "get", 1, EXT_GET, READ),
            ("return this.history.get(accountId);", "accountId", 1, "sample/LedgerController#readHistory().(accountId)", READ),
        ],
    }

    TS_SOURCES = {
        "web/session.ts": (
            "const sessions = new Map<string, string>();\n\n"
            "export function saveSession(token: string, user: string): void {\n"
            "  sessions.set(token, user);\n"
            "}\n\n"
            "export function readSession(token: string): string | undefined {\n"
            "  return sessions.get(token);\n"
            "}\n"
        ),
    }

    TS_MAP_CTOR = "scip-typescript npm typescript 5.6.0 lib/`lib.es2015.collection.d.ts`/Map#"
    TS_MAP_SET = "scip-typescript npm typescript 5.6.0 lib/`lib.es2015.collection.d.ts`/Map#set()."
    TS_MAP_GET = "scip-typescript npm typescript 5.6.0 lib/`lib.es2015.collection.d.ts`/Map#get()."

    TS_OCCURRENCES = {
        "web/session.ts": [
            (1, "sessions", 1, "web/`session.ts`/sessions.", DEFINITION),
            (1, "Map", 1, TS_MAP_CTOR, READ),
            ("export function saveSession", "saveSession", 1, "web/`session.ts`/saveSession().", DEFINITION),
            ("export function saveSession", "token", 1, "web/`session.ts`/saveSession().(token)", DEFINITION),
            ("export function saveSession", "user", 1, "web/`session.ts`/saveSession().(user)", DEFINITION),
            ("sessions.set(token, user);", "sessions", 1, "web/`session.ts`/sessions.", READ),
            ("sessions.set(token, user);", "set", 1, TS_MAP_SET, READ),
            ("sessions.set(token, user);", "token", 1, "web/`session.ts`/saveSession().(token)", READ),
            ("sessions.set(token, user);", "user", 1, "web/`session.ts`/saveSession().(user)", READ),
            ("export function readSession", "readSession", 1, "web/`session.ts`/readSession().", DEFINITION),
            ("export function readSession", "token", 1, "web/`session.ts`/readSession().(token)", DEFINITION),
            ("return sessions.get(token);", "sessions", 1, "web/`session.ts`/sessions.", READ),
            ("return sessions.get(token);", "get", 1, TS_MAP_GET, READ),
            ("return sessions.get(token);", "token", 1, "web/`session.ts`/readSession().(token)", READ),
        ],
    }

    def test_java_field_containers_and_symbol_owned_entity_nodes_verify_in_system_map(self):
        work = Path(tempfile.mkdtemp(prefix="memory-stores-java-")).resolve()
        self.addCleanup(shutil.rmtree, work, True)
        manifest = _write_indexed_project(work, "java", self.JAVA_SOURCES, self.JAVA_OCCURRENCES, JV_PREFIX)
        links = flows.link_facts(manifest, [])

        self.assertEqual(
            links["stores"],
            {
                "memory/src/LedgerController.java/LedgerController.cache": {
                    "writes": ["src/LedgerController.java::LedgerController.submit"],
                    "reads": ["src/LedgerController.java::LedgerController.submit"],
                },
                "memory/src/LedgerController.java/LedgerController.history": {
                    "writes": ["src/LedgerController.java::LedgerController.appendHistory"],
                    "reads": ["src/LedgerController.java::LedgerController.readHistory"],
                },
            },
        )

        proposal = system_map.validate({
            "nodes": [
                {"name": "API scrittura", "type": "servizio o API", "members": ["src/LedgerController.java"]},
                {"name": "Cache duplicati", "type": "entità", "members": ["src/LedgerController.java::cache"]},
            ],
            "flows": [{
                "name": "Invio transazione deduplicata",
                "area": "pagamenti e abbonamenti",
                "types": ["funzionale"],
                "nodes": ["API scrittura", "Cache duplicati"],
                "entries": ["API scrittura"],
                "effects": ["Cache duplicati"],
                "arrows": [
                    {"from": "Cache duplicati", "to": "API scrittura", "data": "controllo UUID"},
                    {"from": "API scrittura", "to": "Cache duplicati", "data": "registrazione UUID"},
                ],
            }],
            "areas": [{"name": area, "present": area == "pagamenti e abbonamenti"} for area in system_map.AREAS],
        })
        nodes, flow_records = system_map._by_key(proposal)
        report, _items = system_map._verify(manifest, links, nodes, flow_records, system_map._headers(manifest))
        flow = report["flows"][0]
        self.assertEqual((flow["status"], flow["reachability"]), ("accepted", "verified"))
        self.assertEqual([arrow["asserts"] for arrow in flow["arrows"]], [["legge"], ["scrive"]])
        self.assertEqual(
            flow["arrows"][1]["via"],
            ["memory/src/LedgerController.java/LedgerController.cache"],
        )

    def test_typescript_module_map_links_writer_and_reader_without_rules(self):
        work = Path(tempfile.mkdtemp(prefix="memory-stores-ts-")).resolve()
        self.addCleanup(shutil.rmtree, work, True)
        manifest = _write_indexed_project(work, "typescript", self.TS_SOURCES, self.TS_OCCURRENCES, TS_PREFIX)
        links = flows.link_facts(manifest, [])
        self.assertEqual(
            links["stores"],
            {
                "memory/web/session.ts/sessions": {
                    "writes": ["web/session.ts::saveSession"],
                    "reads": ["web/session.ts::readSession"],
                },
            },
        )


if __name__ == "__main__":
    unittest.main()
