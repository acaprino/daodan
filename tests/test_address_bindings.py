"""Step 8 uses the indexed read, the declaration and only the arguments of reached calls."""
import json

import pytest

from daodan.core import address_sites, flows, premap
from daodan.core.premap import compose
from test_codebase_map_memory_stores import DEFINITION, READ, PY_PREFIX, _write_indexed_project
import test_codebase_map_protocol_stores as protocols


SOURCE = """import os
import requests
def endpoint(host):
    return f"https://{host}/orders"
def checkout():
    name = os.getenv("PAY_HOST")
    return endpoint(name)
def refund():
    return endpoint("refund.example")
def status():
    url = os.getenv("PAY_URL")
    return requests.get(url)
def unknown(value):
    return endpoint(value)
"""
FILE = "shop/web.py"
OCCURRENCES = [
    (3, "endpoint", 1, "`shop.web`/endpoint().", DEFINITION),
    (3, "host", 1, "`shop.web`/endpoint().(host)", DEFINITION),
    (4, "host", 1, "`shop.web`/endpoint().(host)", READ),
    (5, "checkout", 1, "`shop.web`/checkout().", DEFINITION),
    (6, "name", 1, "`shop.web`/checkout().name.", DEFINITION),
    (6, "getenv", 1, protocols.LexicalConfigAndEnvConstantUrlTests.OS_GETENV, READ),
    (7, "endpoint", 1, "`shop.web`/endpoint().", READ),
    (7, "name", 1, "`shop.web`/checkout().name.", READ),
    (8, "refund", 1, "`shop.web`/refund().", DEFINITION),
    (9, "endpoint", 1, "`shop.web`/endpoint().", READ),
    (10, "status", 1, "`shop.web`/status().", DEFINITION),
    (11, "url", 1, "`shop.web`/status().url.", DEFINITION),
    (11, "getenv", 1, protocols.LexicalConfigAndEnvConstantUrlTests.OS_GETENV, READ),
    (12, "get", 1, protocols.LexicalConfigAndEnvConstantUrlTests.REQ_GET, READ),
    (12, "url", 1, "`shop.web`/status().url.", READ),
    (13, "unknown", 1, "`shop.web`/unknown().", DEFINITION),
    (13, "value", 1, "`shop.web`/unknown().(value)", DEFINITION),
    (14, "endpoint", 1, "`shop.web`/endpoint().", READ),
    (14, "value", 1, "`shop.web`/unknown().(value)", READ),
]


def project(tmp_path, source=SOURCE, occurrences=OCCURRENCES):
    files = {FILE: source, ".env.example": "PAY_URL=https://sample.example",
             ".env": "PAY_HOST=private-canary.example"}
    starts, profiles = [], []
    for profile, host in (("live", "api.telegram.org"), ("test", "sandbox.example")):
        path = f"compose.{profile}.yaml"
        env = {"PAY_HOST": host, "PAY_URL": f"https://{host}/secret-path?private"}
        files[path] = f"""services:
  front:
    build: ./shop
    environment:
      PAY_HOST: {host}
      PAY_URL: {env['PAY_URL']}
  unrelated:
    environment:
      PAY_HOST: wrong.example
"""
        services = {"front": {"build": {"context": "shop"}, "environment": env},
                    "unrelated": {"environment": {"PAY_HOST": "wrong.example"}}}
        profiles.append(compose._profile_fact(path, profile, services))
        starts.append(compose._build_start(path, "", "front", services["front"], services, ""))
    manifest = _write_indexed_project(tmp_path, "python", files, {FILE: occurrences}, PY_PREFIX)
    record = premap.load_record(manifest)
    record.update(starts=starts, profiles=profiles)
    premap.path(manifest).write_text(json.dumps(record), encoding="utf-8")
    address_sites.write(manifest, record["binding"]["inventory_digest"])
    return manifest


@pytest.fixture
def links(tmp_path, monkeypatch):
    monkeypatch.setenv("PAY_HOST", "process-canary.example")
    return flows.cached_links(project(tmp_path), [])


def reached(links, function, profile=None, **options):
    return flows.trace(links, f"{FILE}::{function}", "from", profile=profile, **options).get("addresses", [])


def test_profile_and_argument_follow_only_the_selected_caller(links):
    checkout, = reached(links, "checkout", "live")
    assert checkout["function"] == f"{FILE}::endpoint" and checkout["line"] == 4
    assert (checkout["host"], checkout["grade"], checkout["services"]) == ("api.telegram.org", "inferred", ["telegram"])
    assert checkout["caller"] == {"function": f"{FILE}::checkout", "file": FILE, "line": 7, "column": 11}
    assert checkout["configuration"] == {"key": "PAY_HOST", "file": FILE, "line": 6}
    assert checkout["source"] == {"profile": "live", "unit": "front", "file": "compose.live.yaml", "line": 5}
    assert reached(links, "checkout", "test")[0]["host"] == "sandbox.example"
    assert reached(links, "checkout", "absent")[0]["host"] is None
    both = reached(links, "checkout")
    assert {row["source"]["profile"] for row in both} == {"test", "live"}
    assert "refund.example" not in json.dumps(both)
    assert reached(links, "checkout", max_edges=0) == []


def test_the_helper_alone_and_other_callers_never_inherit_checkout(links):
    refund, = reached(links, "refund")
    assert refund["host"] == "refund.example" and "configuration" not in refund
    for name in ("endpoint", "unknown"):
        row, = reached(links, name)
        assert row["host"] is None and row["grade"] == "unresolved" and "configuration" not in row
    assert "canary" not in json.dumps(links["addresses"])
    assert "secret-path" not in json.dumps(links["addresses"])


def test_an_indexed_client_receives_a_whole_url_without_a_source_literal(links):
    row, = reached(links, "status", "live")
    assert (row["function"], row["line"], row["host"]) == (f"{FILE}::status", 12, "api.telegram.org")
    assert row["configuration"] == {"key": "PAY_URL", "file": FILE, "line": 11}
    assert row["source"] == {"profile": "live", "unit": "front", "file": "compose.live.yaml", "line": 6}
    assert "sample.example" not in json.dumps(row)


def test_removing_the_build_binding_invalidates_cached_sources(tmp_path):
    manifest = project(tmp_path)
    before = flows.cached_links(manifest, [])
    assert reached(before, "status", "test")[0]["host"] == "sandbox.example"
    record = premap.load_record(manifest)
    record["starts"] = []
    premap.path(manifest).write_text(json.dumps(record), encoding="utf-8")
    after = flows.cached_links(manifest, [])
    assert after["edges"] == before["edges"]
    row, = reached(after, "status", "test")
    assert row["host"] is None and row["configuration"]["key"] == "PAY_URL"


def test_reassigned_parameter_has_no_caller_evidence(tmp_path):
    manifest = project(tmp_path, SOURCE.replace("    return f", "    host = transform(host); return f"))
    row, = reached(flows.cached_links(manifest, []), "refund")
    assert "caller" not in row and row["host"] is None


def test_whole_url_passed_to_a_client_wrapper_keeps_the_variable_chain(tmp_path):
    source = SOURCE + """def fetch(url):
    return requests.get(url)
def report():
    base = os.getenv("PAY_URL")
    destination = base
    return fetch(destination)
"""
    occurrences = OCCURRENCES + [
        (15, "fetch", 1, "`shop.web`/fetch().", DEFINITION),
        (15, "url", 1, "`shop.web`/fetch().(url)", DEFINITION),
        (16, "get", 1, protocols.LexicalConfigAndEnvConstantUrlTests.REQ_GET, READ),
        (16, "url", 1, "`shop.web`/fetch().(url)", READ),
        (17, "report", 1, "`shop.web`/report().", DEFINITION),
        (18, "getenv", 1, protocols.LexicalConfigAndEnvConstantUrlTests.OS_GETENV, READ),
        (18, "base", 1, "`shop.web`/report().base.", DEFINITION),
        (19, "destination", 1, "`shop.web`/report().destination.", DEFINITION),
        (19, "base", 1, "`shop.web`/report().base.", READ),
        (20, "fetch", 1, "`shop.web`/fetch().", READ),
        (20, "destination", 1, "`shop.web`/report().destination.", READ)]
    links = flows.cached_links(project(tmp_path, source, occurrences), [])
    row, = reached(links, "report", "live")
    assert row["host"] == "api.telegram.org" and row["configuration"]["line"] == 18
    assert row["caller"]["line"] == 20 and row["parameter"] == {"file": FILE, "name": "url", "line": 15}
    assert [(d["name"], d["line"]) for d in row["declarations"]] == [("destination", 19), ("base", 18)]
    assert "secret-path" not in json.dumps(row)


def test_plain_compose_and_ambiguous_build_contexts(tmp_path):
    manifest = project(tmp_path)
    record = premap.load_record(manifest)
    record["profiles"] = []
    second = record["starts"].pop()
    premap.path(manifest).write_text(json.dumps(record), encoding="utf-8")
    only, = reached(flows.cached_links(manifest, []), "status")
    assert only["host"] == "api.telegram.org"
    assert only["source"] == {"file": "compose.live.yaml", "unit": "front", "line": 6}
    record["starts"].append(second)
    premap.path(manifest).write_text(json.dumps(record), encoding="utf-8")
    ambiguous, = reached(flows.cached_links(manifest, []), "status")
    assert ambiguous["host"] is None and "source" not in ambiguous


def test_hidden_argument_never_survives_the_file_check(tmp_path, monkeypatch):
    from daodan.core import secret_mask
    protect = secret_mask.mask_prompt

    def mask(text, name=None):
        return text.replace("refund.example", "hidden") if name == FILE and "def refund" in text else protect(text, name)

    monkeypatch.setattr(secret_mask, "mask_prompt", mask)
    row, = reached(flows.cached_links(project(tmp_path), []), "refund")
    assert row["host"] is None and "refund.example" not in json.dumps(row)


def test_hidden_variable_cannot_fall_back_to_literal_inference(tmp_path, monkeypatch):
    from daodan.core import secret_mask
    from test_address_sites import discover
    from test_codebase_map_container_runner import manifest_of

    _, manifest = manifest_of(tmp_path, {"shop.py": """name = "canary.example"
def billed():
    return f"https://{name}/pay"
"""})
    protect = secret_mask.mask_prompt

    def mask(text, name=None):
        return text.replace("canary.example", "hidden") if name == "shop.py" else protect(text, name)

    monkeypatch.setattr(secret_mask, "mask_prompt", mask)
    premap.write(manifest)
    discover(manifest)
    row, = flows.cached_links(manifest, [])["addresses"]
    assert row["host"] is None and "canary" not in json.dumps(row)


def test_profile_filter_survives_a_saved_flow(tmp_path):
    from contextlib import closing
    from daodan.core import app_view, project_file, project_rows
    from test_codebase_map_project_rows import envelope

    data = envelope()
    data["flows"][0]["addresses"] = [
        {"function": "src/a.py::run", "file": "src/a.py", "line": 2, "column": 7,
         "source": {"file": "compose.yml", "profile": name, "unit": "front", "line": 3},
         "host": name + ".example", "grade": "inferred", "services": []} for name in ("live", "test")]
    target = tmp_path / "saved.daodan"
    project_file.create(target, name="shop", source={"tree_sha256": "0" * 64, "inventory_policy": "{}"},
                        analysis={"daodan_version": "test", "config": {}},
                        rows=project_rows.assign(project_rows.from_envelope(data), {}))
    with closing(project_file.open_project(target)) as db:
        restored = project_rows.to_envelope(db)
    flow, = restored["flows"]
    detail = app_view.flow(restored, flow["ref"], profile="live")
    assert [row["host"] for row in detail["addresses"]] == ["live.example"]


def test_visual_exposes_profiles_even_when_only_the_setting_changes(tmp_path, links, monkeypatch):
    from daodan.core import visual
    symbol = f"{FILE}::checkout"
    links["entries"] = [{"symbol": symbol, "site": f"{FILE}:5", "kind": "rotta"}]
    monkeypatch.setattr(flows, "cached_links", lambda *_: links)
    rows, _ = visual._flows(tmp_path / "manifest.sqlite", {}, {}, {}, [], lambda *args, **kwargs: None)
    flow, = rows
    assert {v["profile"] for v in flow["variants"]} == {"test", "live"}
    assert {row["host"] for row in flow["addresses"]} == {"api.telegram.org", "sandbox.example"}
    assert all(len(v["steps"]) == len(flow["steps"]) for v in flow["variants"])


def test_an_exclusive_call_cannot_pick_another_profiles_address(links):
    for edge in links["edges"]:
        if edge["from"] == f"{FILE}::checkout" and edge["to"] == f"{FILE}::endpoint":
            edge["profile"] = "live"
    assert [row["host"] for row in reached(links, "checkout")] == ["api.telegram.org"]
    assert reached(links, "checkout", "test") == []


@pytest.mark.parametrize("file,source", [
    ("client.ts", """function make(path: string, region: string) {
    return `https://${region}.shop.example/${path}`;
}
function us() { return make("orders", "us"); }
function eu() { return make("orders", "eu"); }
"""),
    ("client.py", """def make(path, region):
    return f"https://{region}.shop.example/{path}"
def us():
    return make("orders", "us")
def eu():
    return make("orders", "eu")
"""),
])
def test_lexically_bound_parameter_requires_no_index(tmp_path, file, source):
    links = lexical_links(tmp_path, file, source)
    for region in ("eu", "us"):
        row, = flows.trace(links, f"{file}::{region}", "from")["addresses"]
        assert row["host"] == f"{region}.shop.example"
        assert row["parameter"]["name"] == "region"
    assert flows.trace(links, f"{file}::make", "from")["addresses"][0]["host"] is None


def lexical_links(tmp_path, file, source):
    from test_address_sites import discover
    from test_codebase_map_container_runner import manifest_of

    _, manifest = manifest_of(tmp_path, {file: source})
    premap.write(manifest)
    discover(manifest)
    return flows.cached_links(manifest, [])


def test_python_binds_keywords_and_literal_defaults_per_call(tmp_path):
    links = lexical_links(tmp_path, FILE, """def url(zone, domain="shop.example", *, path="pay"):
    return f"https://{zone}.{domain}/{path}"
def orders():
    return url(path="orders", zone="uk")
def returns():
    return url(domain="other.example", zone="it")
def unknown(zone):
    return url(zone)
def invalid():
    return url("ca", zone="au")
def spread(options):
    return url("fr", **options)
""")
    orders, = reached(links, "orders")
    assert orders["host"] == "uk.shop.example"
    assert orders["parameters"][1]["default_line"] == 1
    other, = reached(links, "returns")
    assert other["host"] == "it.other.example"
    assert "default_line" not in other["parameters"][1]
    for name in ("url", "unknown", "invalid", "spread"):
        assert reached(links, name)[0]["host"] is None


def test_keyword_only_parameters_and_positional_only_separator(tmp_path):
    links = lexical_links(tmp_path, FILE, """def url(path, /, *, host="store.example"):
    return f"https://{host}/{path}"
def named():
    return url("checkout", host="pay.example")
def omitted():
    return url("stock")
def invalid():
    return url(path="stock")
""")
    assert reached(links, "named")[0]["host"] == "pay.example"
    assert reached(links, "omitted")[0]["host"] == "store.example"
    assert reached(links, "invalid")[0]["host"] is None


def test_keyword_after_variadic_parameters_still_needs_an_unambiguous_call(tmp_path):
    links = lexical_links(tmp_path, FILE, """def url(*parts, host: str = "shop.example", **options):
    return f"https://{host}/pay"
def simple():
    return url("a", "b", timeout=1)
def named():
    return url("a", host="other.example", timeout=1)
def spread(parts):
    return url(*parts)
def conflict():
    return url(host="east.example", host="west.example")
""")
    assert reached(links, "simple")[0]["host"] == "shop.example"
    assert reached(links, "named")[0]["host"] == "other.example"
    for name in ("spread", "conflict"):
        assert reached(links, name)[0]["host"] is None


@pytest.mark.parametrize("file,parameter", [
    ("store.ts", 'region: string = "east"'), ("store.js", 'region = "east"'),
])
def test_omission_is_distinct_from_an_unknown_argument(tmp_path, file, parameter):
    source = """function build(path, PARAM) {
    return `https://${region}.shop.example/${path}`;
}
function checkout() { return build("pay"); }
function refund() { return build("pay", "west"); }
function unknown(arg) { return build("pay", arg); }
function spread(args) { return build(...args); }
function shifted(args) { return build(...args, "north"); }
function trailing(args) { return build("pay", "south", ...args); }
function empty() { return build("pay", null); }
function explicit() { return build("pay", undefined); }
""".replace("PARAM", parameter)
    links = lexical_links(tmp_path, file, source)
    for name, region in (("checkout", "east"), ("refund", "west"), ("unknown", None),
                         ("spread", None), ("shifted", None), ("trailing", "south"),
                         ("empty", None), ("explicit", None), ("build", None)):
        row, = flows.trace(links, f"{file}::{name}", "from")["addresses"]
        assert row["host"] == (f"{region}.shop.example" if region else None)


def test_only_literal_public_defaults_are_eligible(tmp_path, monkeypatch):
    from daodan.core import secret_mask
    mask = secret_mask.mask_prompt
    monkeypatch.setattr(secret_mask, "mask_prompt", lambda text, name=None:
                        text.replace("hidden.example", "***") if name == FILE else mask(text, name))
    links = lexical_links(tmp_path, FILE, """def first(host="hidden.example"):
    return f"https://{host}/pay"
def second(host=lookup()):
    return f"https://{host}/pay"
def run():
    return first(), second()
""")
    assert [row["host"] for row in reached(links, "run")] == [None, None]
    assert "hidden.example" not in json.dumps(links["addresses"])


def test_only_module_calls_reached_by_the_trace_supply_arguments(tmp_path):
    links = lexical_links(tmp_path, "orders.ts", """const url = (region: string) => `https://${region}.example/pay`;
export const prepay = url("west");
export const postpay = url("east");
function refund() { return url("north"); }
""")
    module = "orders.ts::<module>"
    trace = flows.trace(links, module, "from")
    assert {(a["caller"]["line"], a["host"]) for a in trace["addresses"]} == {
        (2, "west.example"), (3, "east.example")}
    assert flows.trace(links, module, "from", max_edges=0).get("addresses", []) == []
    assert [a["host"] for a in flows.trace(links, "orders.ts::refund", "from")["addresses"]] == ["north.example"]
    assert flows.trace(links, "orders.ts::url", "from")["addresses"][0]["host"] is None


@pytest.mark.parametrize("lookup", ['os.environ["PAY_HOST"]', 'os.environ.get("PAY_HOST", "fallback.example")'])
def test_python_mapping_key_reaches_only_the_matching_deployment(tmp_path, monkeypatch, lookup):
    monkeypatch.setenv("PAY_HOST", "runner-canary.example")
    source = SOURCE.replace('os.getenv("PAY_HOST")', lookup)
    env = "scip-python python python-stdlib 3.11 os/environ.environ."
    occurrences = [item for item in OCCURRENCES if item[:2] != (6, "getenv")]
    occurrences.append((6, "environ", 1, env, READ))
    graph = flows.cached_links(project(tmp_path, source, occurrences), [])
    live, = reached(graph, "checkout", "live")
    assert live["configuration"] == {"key": "PAY_HOST", "file": FILE, "line": 6}
    assert live["host"] == "api.telegram.org" and live["source"]["unit"] == "front"
    assert reached(graph, "checkout", "test")[0]["host"] == "sandbox.example"
    assert reached(graph, "checkout", "absent")[0]["host"] is None
    assert reached(graph, "endpoint", "live")[0]["host"] is None
    assert all(value not in json.dumps(graph["addresses"]) for value in ("runner-canary", "fallback.example"))


def test_python_environment_mapping_requires_indexed_identity_and_a_public_key(tmp_path, monkeypatch):
    monkeypatch.setenv("STORE_HOST", "runner-canary.example")
    source = """import os
from os import environ as settings
def buy(): return f"https://{os.environ['STORE_HOST']}/pay"
def stock(): return f"https://{settings['STOCK_HOST']}/items"
def cart(): return f"https://{os.environ.get('CART_HOST', 'fallback.example')}/cart"
def shadow(os): return f"https://{os.environ['FAKE_HOST']}/pay"
def other(): return f"https://{otherlib.environ['OTHER_HOST']}/pay"
def missing(): return f"https://{os.environ['NO_INDEX']}/pay"
def dynamic(key): return f"https://{os.environ[key]}/pay"
def hidden(): return f"https://{os.environ['API_TOKEN']}/pay"
def tuple_key(): return f"https://{os.environ['ONE', 'TWO']}/pay"
def absent(): return f"https://{settings.get('SEARCH_HOST')}/search"
def changed(): return f"https://{os.environ.pop('POP_HOST')}/pay"
def binary(): return f"https://{os.environ[b'BIN_HOST']}/pay"
def formatted(key): return f"https://{os.environ[f'PART_{key}']}/pay"
"""
    env = "scip-python python python-stdlib 3.11 os/environ.environ."
    occurrences = [(line, "environ", 1, env, READ) for line in (3, 5, 9, 10, 11, 13, 14, 15)]
    occurrences.extend([(4, "settings", 1, env, READ), (12, "settings", 1, env, READ),
                        (6, "environ", 1, "local 1", READ),
                        (7, "environ", 1, "scip-python python other 1.0 os/environ.environ.", READ)])
    manifest = _write_indexed_project(tmp_path, "python", {FILE: source}, {FILE: occurrences}, PY_PREFIX)
    address_sites.write(manifest, premap.load_record(manifest)["binding"]["inventory_digest"])
    rows = flows.cached_links(manifest, [])["addresses"]
    assert {row["line"] for row in rows} == set(range(3, 16))
    assert {r["line"]: r["configuration"]["key"] for r in rows if "configuration" in r} == {
        3: "STORE_HOST", 4: "STOCK_HOST", 5: "CART_HOST", 12: "SEARCH_HOST"}
    assert all(r["host"] is None for r in rows)
    assert not any(word in json.dumps(rows) for word in ("runner-canary", "fallback.example", "API_TOKEN"))


def test_node_property_needs_the_index_and_a_public_static_key(tmp_path, monkeypatch):
    from test_codebase_map_memory_stores import TS_PREFIX
    monkeypatch.setenv("STORE_HOST", "local-canary.example")
    source = """function buy() { return `https://${process.env.STORE_HOST}/pay`; }
function stock() { return `https://${process.env['STOCK_HOST']}/store`; }
function unknown(name) { return `https://${process.env[name]}/pay`; }
function shadow(process) { return `https://${process.env.FAKE_HOST}/pay`; }
function hidden() { return `https://${process.env.API_TOKEN}/pay`; }
function absent() { return `https://${process.env.NO_INDEX}/pay`; }
function typed(process) { return `https://${process.env.LOCAL_HOST}/pay`; }
function other() { return `https://${process.env.UNRELATED}/pay`; }
function ambient() { return `https://${process.env.CATALOG_HOST}/pay`; }
function conflicting() { return `https://${process.env.CONFLICT}/pay`; }
function merged() { return `https://${process.env.SHIPPING_HOST}/pay`; }
function namespaceOnly() { return `https://${process.env.NO_VALUE}/pay`; }
"""
    node = "scip-typescript npm @types/node 22.19.8 `process.d.ts`/global/"
    ambient = "scip-typescript npm @types/node 26.6.12 `globals.d.ts`/process."
    global_block = 'scip-typescript npm @types/node 26.6.12 `process.d.ts`/`"node:process"`/global/process'
    occurrences = [(line, "env", 1, node + "NodeJS/Process#env.", READ) for line in (1, 2, 3, 5)]
    occurrences.extend((line, "process", 1, node + "process.", READ) for line in (1, 2, 3, 5))
    occurrences.append((4, "env", 1, "scip-typescript npm other 1.0.0 Process#env.", READ))
    occurrences.extend([(7, "process", 2, "local 1", READ),
                        (7, "env", 1, node + "NodeJS/Process#env.", READ),
                        (8, "process", 1, "scip-typescript npm other 1.0.0 global/process.", READ),
                        (9, "process", 1, ambient, READ),
                        (10, "process", 1, ambient, READ),
                        (10, "process", 1, "local 2", READ),
                        (11, "process", 1, ambient, READ),
                        (11, "process", 1, global_block + ".", READ),
                        (11, "process", 1, global_block + "/", READ),
                        (12, "process", 1, global_block + "/", READ)])
    manifest = _write_indexed_project(tmp_path, "typescript", {"shop.ts": source}, {"shop.ts": occurrences}, TS_PREFIX)
    address_sites.write(manifest, premap.load_record(manifest)["binding"]["inventory_digest"])
    rows = flows.cached_links(manifest, [])["addresses"]
    assert {r["line"] for r in rows} == set(range(1, 13))
    assert {r["line"]: r["configuration"]["key"] for r in rows if "configuration" in r} == {
        1: "STORE_HOST", 2: "STOCK_HOST", 9: "CATALOG_HOST", 11: "SHIPPING_HOST"}
    assert all(row["host"] is None for row in rows)
    assert "local-canary" not in json.dumps(rows)


def test_method_arguments_can_prove_the_start_of_a_dynamic_path(tmp_path):
    from test_codebase_map_memory_stores import TS_PREFIX

    source = """class Shop {
    build(method: string, region: string, path: string) {
        return `https://${region}.shop.example${path}`;
    }
    orders(id: string) { return this.build('GET', 'west', `/orders/${id}`); }
    refunds() { return this.build('POST', 'east', '/refunds'); }
    unsafe(path: string) { return this.build('GET', 'other', path); }
}"""
    # A TypeScript method needs a resolved receiver. The lexical graph alone has no this.build edge.
    method = "`client.ts`/Shop#build()."
    occurrences = [(1, "Shop", 1, "`client.ts`/Shop#", DEFINITION), (2, "build", 1, method, DEFINITION)]
    for field in ("region", "path"):
        occurrences.extend([(2, field, 1, f"{method}({field})", DEFINITION),
                            (3, field, 1, f"{method}({field})", READ)])
    for line, name in enumerate(("orders", "refunds", "unsafe"), 5):
        occurrences.extend([(line, name, 1, f"`client.ts`/Shop#{name}().", DEFINITION),
                            (line, "build", 1, method, READ)])
    manifest = _write_indexed_project(tmp_path, "typescript", {"client.ts": source}, {"client.ts": occurrences}, TS_PREFIX)
    address_sites.write(manifest, premap.load_record(manifest)["binding"]["inventory_digest"])
    links = flows.cached_links(manifest, [])
    for method, expected in (("orders", "west.shop.example"), ("refunds", "east.shop.example"), ("unsafe", None)):
        trace = flows.trace(links, f"client.ts::Shop.{method}", "from")
        assert "client.ts::Shop.build" in trace["nodes"], trace["nodes"]
        row, = trace["addresses"]
        assert row["host"] == expected
