"""Step 8 uses the indexed read, the declaration and only the arguments of reached calls."""
import json

import pytest

from daodan.core import address_links, address_sites, flows, premap
from daodan.core.premap import compose
from test_codebase_map_memory_stores import DEFINITION, READ, PY_PREFIX, _write_indexed_project
import test_codebase_map_protocol_stores as protocols


@pytest.mark.parametrize("port", ["²", "9" * 5000, "0", "65536"], ids=["unicode", "oversize", "zero", "overflow"])
def test_invalid_port_abstains_before_resolving_the_host(port):
    pattern = f"http://{address_sites.HOLE}:{port}/"
    assert address_links._inference(None, None, pattern, [None]) is None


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


def lexical_project(tmp_path, files):
    from test_address_sites import discover
    from test_codebase_map_container_runner import manifest_of

    _, manifest = manifest_of(tmp_path, files)
    premap.write(manifest)
    discover(manifest)
    return flows.cached_links(manifest, [])


def by_line(links, file):
    return {row["line"]: row for row in links["addresses"] if row["file"] == file}


def test_js_ts_imports_reexports_and_cjs_resolve_with_provenance(tmp_path):
    files = {
        "base.ts": 'export const DIRECT = "direct.example";\nconst LISTED = "listed.example";\nexport { LISTED };\n',
        "anon.ts": 'export default "anon.example";\n',
        "barrel.ts": (
            'export { DIRECT as ALIASED } from "./base";\n'
            'import { LISTED } from "./base";\n'
            'export { LISTED };\n'
            'export * from "./extra";\n'
            'export * as ns from "./extra";\n'
        ),
        "extra.ts": 'export const STAR = "star.example";\n',
        "cjs_obj.js": 'module.exports = { HOST: "cjs-obj.example" };\n',
        "cjs_prop.js": 'exports.HOST = "cjs-prop.example";\n',
        "app.ts": (
            'import { DIRECT } from "./base";\n'
            'import { DIRECT as RENAMED } from "./base";\n'
            'import anon from "./anon";\n'
            'import * as baseNs from "./base";\n'
            'import { ALIASED, LISTED, STAR, ns } from "./barrel";\n'
            'const cjsObj = require("./cjs_obj");\n'
            'const { HOST: cjsDestructured } = require("./cjs_obj");\n'
            'const cjsProp = require("./cjs_prop");\n'
            'const u1 = `https://${DIRECT}/a`;\n'
            'const u2 = `https://${RENAMED}/a`;\n'
            'const u3 = `https://${anon}/a`;\n'
            'const u4 = `https://${baseNs.LISTED}/a`;\n'
            'const u5 = `https://${ALIASED}/a`;\n'
            'const u6 = `https://${LISTED}/a`;\n'
            'const u7 = `https://${STAR}/a`;\n'
            'const u8 = `https://${ns.STAR}/a`;\n'
            'const u9 = `https://${cjsObj.HOST}/a`;\n'
            'const u10 = `https://${cjsDestructured}/a`;\n'
            'const u11 = `https://${cjsProp.HOST}/a`;\n'
        ),
    }
    rows = by_line(lexical_project(tmp_path, files), "app.ts")
    assert {line: rows[line]["host"] for line in range(9, 20)} == {
        9: "direct.example", 10: "direct.example", 11: "anon.example", 12: "listed.example",
        13: "direct.example", 14: "listed.example", 15: "star.example", 16: "star.example",
        17: "cjs-obj.example", 18: "cjs-obj.example", 19: "cjs-prop.example",
    }
    assert rows[9]["declarations"] == [{"file": "base.ts", "line": 1}]
    assert rows[11]["declarations"] == [{"file": "anon.ts", "line": 1}]
    assert rows[12]["declarations"] == [{"file": "base.ts", "line": 2}]
    assert rows[15]["declarations"] == [{"file": "extra.ts", "line": 1}]


def test_js_ts_ambiguous_cyclic_mutated_and_shadowed_imports_are_refused(tmp_path):
    files = {
        "a.ts": 'export const DUP = "a.example";\nexport let MUT = "mut.example";\nMUT = "other.example";\n',
        "b.ts": 'export const DUP = "b.example";\n',
        "dup_barrel.ts": 'export * from "./a";\nexport * from "./b";\n',
        "ext_barrel.ts": 'export * from "external-pkg";\nexport * from "./a";\n',
        "cyc1.ts": 'export { LOOP } from "./cyc2";\n',
        "cyc2.ts": 'export { LOOP } from "./cyc1";\n',
        "cond_cjs.js": 'if (globalThis.flag) { module.exports = { HOST: "cond.example" }; }\n',
        "ok_cjs.js": 'module.exports = { HOST: "ok.example" };\n',
        "app.ts": (
            'import { DUP } from "./dup_barrel";\n'
            'import { DUP as EXT } from "./ext_barrel";\n'
            'import { MUT } from "./a";\n'
            'import { LOOP } from "./cyc1";\n'
            'const cond = require("./cond_cjs");\n'
            'function shadowedRequire() {\n'
            '  function require(p: string) { return { HOST: "fake.example" }; }\n'
            '  const x = require("./ok_cjs");\n'
            '  return `https://${x.HOST}/a`;\n'
            '}\n'
            'const u1 = `https://${DUP}/a`;\n'
            'const u2 = `https://${EXT}/a`;\n'
            'const u3 = `https://${MUT}/a`;\n'
            'const u4 = `https://${LOOP}/a`;\n'
            'const u5 = `https://${cond.HOST}/a`;\n'
        ),
    }
    rows = by_line(lexical_project(tmp_path, files), "app.ts")
    assert {rows[line]["host"] for line in (9, 11, 12, 13, 14, 15)} == {None}


def test_python_cross_file_imports_submodules_and_reexports(tmp_path):
    files = {
        "pkg/__init__.py": 'from .settings import API_HOST\n',
        "pkg/settings.py": 'API_HOST = "api.example"\nSUB = "cdn"\n',
        "pkg/sub.py": 'HOST = "sub.example"\n',
        "pkg/app.py": (
            'from .settings import API_HOST as DIRECT\n'
            'from . import sub\n'
            'from . import API_HOST\n'
            'import pkg.settings as cfg\n'
            'U1 = f"https://{DIRECT}/v1"\n'
            'U2 = f"https://{sub.HOST}/v1"\n'
            'U3 = f"https://{API_HOST}/v1"\n'
            'U4 = f"https://{cfg.SUB}.{DIRECT}/v1"\n'
        ),
    }
    rows = by_line(lexical_project(tmp_path, files), "pkg/app.py")
    assert {line: rows[line]["host"] for line in (5, 6, 7, 8)} == {
        5: "api.example", 6: "sub.example", 7: "api.example", 8: "cdn.api.example",
    }
    assert rows[5]["declarations"] == [{"file": "pkg/settings.py", "line": 1}]
    assert rows[6]["declarations"] == [{"file": "pkg/sub.py", "line": 1}]


def test_python_mutation_conditional_dominance_dynamic_scopes_and_cycles_refused(tmp_path):
    files = {
        "mutated.py": 'HOST = "orig.example"\n',
        "mutator.py": 'import mutated\nmutated.HOST = "changed.example"\n',
        "setattred.py": 'HOST = "orig2.example"\n',
        "setter.py": 'import setattred\nsetattr(setattred, "HOST", "changed2.example")\n',
        "cond.py": 'if flag:\n    HOST = "cond.example"\n',
        "dyn_pkg/__init__.py": 'def __getattr__(name): return "dyn.example"\n',
        "dyn_pkg/real.py": 'HOST = "real.example"\n',
        "cyc_a.py": 'from cyc_b import X\n',
        "cyc_b.py": 'from cyc_a import X\n',
        "app.py": (
            'from mutated import HOST as M1\n'
            'from setattred import HOST as M2\n'
            'from cond import HOST as C1\n'
            'from dyn_pkg import real\n'
            'from cyc_a import X\n'
            'U1 = f"https://{M1}/a"\n'
            'U2 = f"https://{M2}/a"\n'
            'U3 = f"https://{C1}/a"\n'
            'U4 = f"https://{real.HOST}/a"\n'
            'U5 = f"https://{X}/a"\n'
            'def cond_same_branch(ok):\n'
            '    if ok:\n'
            '        h = "inside.example"\n'
            '        a = f"https://{h}/a"\n'
            '    b = f"https://{h}/b"\n'
            '    return a, b\n'
            'def with_exec():\n'
            '    h = "exec.example"\n'
            '    exec("h = 1")\n'
            '    return f"https://{h}/a"\n'
        ),
    }
    rows = by_line(lexical_project(tmp_path, files), "app.py")
    assert {line: rows[line]["host"] for line in (6, 7, 8, 9, 10, 14, 15, 20)} == {
        6: None, 7: None, 8: None, 9: None, 10: None, 14: "inside.example", 15: None, 20: None,
    }


def test_alias_writes_veto_only_the_affected_configuration(tmp_path):
    files = {
        "shop.py": """cfg = {"host": "before.example"}
alias = cfg
second = alias
second.update(payload)
url = f"https://{cfg['host']}/"
clean = {"host": "clean.example"}
url2 = f"https://{clean['host']}/"
""",
        "web.ts": """const config = { host: "before.example" };
const alias = config;
alias.host = runtime();
const a = `https://${config.host}/`;
const clean = { host: "clean.example" };
const b = `https://${clean.host}/`;
const computed = { host: "before.example", get [field]() { return runtime(); } };
const c = `https://${computed.host}/`;
""",
    }
    links = lexical_project(tmp_path, files)
    py, ts = by_line(links, "shop.py"), by_line(links, "web.ts")
    assert py[5]["host"] is None and ts[4]["host"] is None and ts[8]["host"] is None
    assert py[7]["host"] == ts[6]["host"] == "clean.example"


def test_centralized_configs_objects_dicts_classes_and_mutation_guards(tmp_path):
    files = {
        "cfg.ts": (
            'export const CONFIG = { api: { host: "obj.example" } };\n'
            'export const FROZEN = Object.freeze({ host: "frozen.example" });\n'
            'export class Endpoints { static HOST = "ts-cls.example"; }\n'
            'export const SPREAD = { ...other, host: "spread.example" };\n'
            'export const DUP = { host: "a.example", host: "b.example" };\n'
            'export const MUT_OBJ = { host: "mut.example" };\n'
            'MUT_OBJ.host = "other.example";\n'
        ),
        "app.ts": (
            'import { CONFIG, FROZEN, Endpoints, SPREAD, DUP, MUT_OBJ } from "./cfg";\n'
            'const { host: frozenHost } = FROZEN;\n'
            'const unrelated: Record<string, number> = {};\n'
            'unrelated["k"] = 1;\n'
            'const u1 = `https://${CONFIG.api.host}/a`;\n'
            'const u2 = `https://${CONFIG["api"]["host"]}/a`;\n'
            'const u3 = `https://${frozenHost}/a`;\n'
            'const u4 = `https://${Endpoints.HOST}/a`;\n'
            'const u5 = `https://${SPREAD.host}/a`;\n'
            'const u6 = `https://${DUP.host}/a`;\n'
            'const u7 = `https://${MUT_OBJ.host}/a`;\n'
        ),
        "py_cfg.py": (
            'CONFIG = {"api": {"host": "dict.example"}}\n'
            'MUT_DICT = {"host": "mut.example"}\n'
            'MUT_DICT["host"] = "other.example"\n'
            'SPREAD_DICT = {**other, "host": "spread.example"}\n'
            'class Base:\n'
            '    HOST = "py-cls.example"\n'
            'class Prod(Base):\n'
            '    pass\n'
            '@decorated\n'
            'class Dyn:\n'
            '    HOST = "dyn.example"\n'
        ),
        "py_app.py": (
            'from py_cfg import CONFIG, MUT_DICT, SPREAD_DICT, Prod, Dyn\n'
            'cache = {}\n'
            'cache["x"] = 1\n'
            'U1 = f"https://{CONFIG[\'api\'][\'host\']}/a"\n'
            'U2 = f"https://{Prod.HOST}/a"\n'
            'U3 = f"https://{MUT_DICT[\'host\']}/a"\n'
            'U4 = f"https://{SPREAD_DICT[\'host\']}/a"\n'
            'U5 = f"https://{Dyn.HOST}/a"\n'
        ),
    }
    links = lexical_project(tmp_path, files)
    ts_rows = by_line(links, "app.ts")
    assert {line: ts_rows[line]["host"] for line in range(5, 12)} == {
        5: "obj.example", 6: "obj.example", 7: "frozen.example", 8: "ts-cls.example",
        9: None, 10: None, 11: None,
    }
    py_rows = by_line(links, "py_app.py")
    assert {line: py_rows[line]["host"] for line in range(4, 9)} == {
        4: "dict.example", 5: "py-cls.example", 6: None, 7: None, 8: None,
    }


def test_compose_sequence_environment_dynamic_port_and_fallbacks(tmp_path, monkeypatch):
    from test_codebase_map_memory_stores import TS_PREFIX

    monkeypatch.setenv("BACKEND_HOST", "runner-canary.example")
    ts_source = (
        'export const TARGET = `http://${process.env.BACKEND_HOST}:${process.env.BACKEND_PORT || 8080}`;\n'
        'export const FALLBACK = `http://${process.env.BACKEND_HOST || "localhost"}:${process.env.BACKEND_PORT}`;\n'
        'export const NULLISH = `http://${process.env.BACKEND_HOST ?? "localhost"}/api`;\n'
        'export const AMBIG = `http://${process.env.BACKEND_HOST || process.env.ALT_HOST}/api`;\n'
        'const { BACKEND_HOST: destructured = "localhost", API_TOKEN } = process.env;\n'
        'export const DESTR = `http://${destructured}/api`;\n'
        'export const SECRET_KEY = `http://${API_TOKEN}/api`;\n'
        'export const CRED_PORT = `http://${process.env.BACKEND_HOST}:${API_PASSWORD}/api`;\n'
    )
    node = "scip-typescript npm @types/node 22.19.8 `process.d.ts`/global/process."
    occurrences = [
        (1, "process", 1, node, READ), (1, "process", 2, node, READ),
        (2, "process", 1, node, READ), (2, "process", 2, node, READ),
        (3, "process", 1, node, READ),
        (4, "process", 1, node, READ), (4, "process", 2, node, READ),
        (5, "process", 1, node, READ),
        (8, "process", 1, node, READ),
    ]
    compose_yaml = """services:
  ui:
    build: ./frontend
    environment:
      - BACKEND_HOST=backend
      - PASSTHROUGH_ONLY
      - DUP_HOST=one.example
      - DUP_HOST=two.example
      - API_SECRET=canary-secret
"""
    files = {"frontend/vite.config.ts": ts_source, "docker-compose.yml": compose_yaml}
    manifest = _write_indexed_project(tmp_path, "typescript", files, {"frontend/vite.config.ts": occurrences}, TS_PREFIX)
    services = {"ui": {"build": {"context": "frontend"},
                       "environment": {"BACKEND_HOST": "backend", "DUP_HOST": "two.example", "API_SECRET": "canary-secret"}}}
    record = premap.load_record(manifest)
    record["starts"] = [compose._build_start("docker-compose.yml", "", "ui", services["ui"], services, "")]
    record["profiles"] = []
    premap.path(manifest).write_text(json.dumps(record), encoding="utf-8")
    address_sites.write(manifest, record["binding"]["inventory_digest"])

    rows = by_line(flows.cached_links(manifest, []), "frontend/vite.config.ts")
    for line in (1, 2, 3, 6):
        assert rows[line]["host"] is None
        assert rows[line]["configuration"]["key"] == "BACKEND_HOST"
        assert rows[line]["profiles"][0]["host"] == "backend"
        assert rows[line]["profiles"][0]["source"] == {"file": "docker-compose.yml", "unit": "ui", "line": 5}
    for line in (4, 7, 8):
        assert rows[line]["host"] is None and "configuration" not in rows[line]
    assert "canary" not in json.dumps(rows) and "localhost" not in json.dumps(rows)


def test_cross_file_env_read_dynamic_port_and_mixed_authorities(tmp_path, monkeypatch):
    monkeypatch.setenv("API_HOST", "runner-canary.example")
    files = {
        "shared/config.py": (
            'import os\n'
            'PREFIX = "api"\n'
            'DOMAIN = "shop.example"\n'
            'ENV_HOST = os.getenv("API_HOST", "fallback.example")\n'
            'OR_HOST = os.getenv("ALT_HOST") or "fallback2.example"\n'
            'BAD_DUAL = os.getenv("API_HOST") or os.getenv("ALT_HOST")\n'
            'COMPOSED = PREFIX + "." + DOMAIN\n'
            'FSTR = f"{PREFIX}.{DOMAIN}"\n'
            'WITH_PORT = "api.example:8443"\n'
        ),
        "svc/app.py": (
            'from shared.config import PREFIX, DOMAIN, ENV_HOST, OR_HOST, BAD_DUAL, COMPOSED, FSTR, WITH_PORT\n'
            'def run(region, port):\n'
            '    u1 = f"http://{ENV_HOST}:{port}/v1"\n'
            '    u2 = f"http://{OR_HOST}/v1"\n'
            '    u3 = f"http://{BAD_DUAL}/v1"\n'
            '    u4 = f"https://{COMPOSED}/v1"\n'
            '    u5 = f"https://{FSTR}/v1"\n'
            '    u6 = f"https://{PREFIX}.{ENV_HOST}/v1"\n'
            '    u7 = f"https://{region}.{DOMAIN}/v1"\n'
            '    u8 = f"https://{WITH_PORT}/v1"\n'
            '    u9 = f"https://{WITH_PORT}:{port}/v1"\n'
            '    return u1, u2, u3, u4, u5, u6, u7, u8, u9\n'
            'def eu(): return run("eu", 8080)\n'
        ),
        "docker-compose.yml": "services:\n  svc:\n    build: ./svc\n    environment:\n      - API_HOST=backend.example\n",
    }
    getenv = protocols.LexicalConfigAndEnvConstantUrlTests.OS_GETENV
    occ = {
        "shared/config.py": [
            (4, "getenv", 1, getenv, READ),
            (5, "getenv", 1, getenv, READ),
            (6, "getenv", 1, getenv, READ), (6, "getenv", 2, getenv, READ),
        ],
    }
    manifest = _write_indexed_project(tmp_path, "python", files, occ, PY_PREFIX)
    services = {"svc": {"build": {"context": "svc"}, "environment": {"API_HOST": "backend.example"}}}
    record = premap.load_record(manifest)
    record["starts"] = [compose._build_start("docker-compose.yml", "", "svc", services["svc"], services, "")]
    record["profiles"] = []
    premap.path(manifest).write_text(json.dumps(record), encoding="utf-8")
    address_sites.write(manifest, record["binding"]["inventory_digest"])

    links = flows.cached_links(manifest, [])
    rows = by_line(links, "svc/app.py")
    # Shared config outside build context falls back to use_file ("svc/app.py") for Compose matching.
    assert rows[3]["configuration"] == {"key": "API_HOST", "file": "shared/config.py", "line": 4}
    assert rows[3]["profiles"][0]["host"] == "backend.example"
    assert rows[4]["configuration"] == {"key": "ALT_HOST", "file": "shared/config.py", "line": 5}
    assert rows[4]["host"] is None and "profiles" not in rows[4]
    assert rows[5]["host"] is None and "configuration" not in rows[5]
    assert rows[6]["host"] == "api.shop.example" and rows[7]["host"] == "api.shop.example"
    assert rows[8]["configuration"]["key"] == "API_HOST"
    assert rows[8]["profiles"][0]["host"] == "api.backend.example"
    assert rows[10]["host"] == "api.example"
    assert rows[11]["host"] is None  # host:port refused when URL template already has :port
    eu_rows = [r for r in flows.trace(links, "svc/app.py::eu", "from")["addresses"] if r["line"] == 9]
    assert [r["host"] for r in eu_rows] == ["eu.shop.example"]
    assert all(r["host"] is None for r in flows.trace(links, "svc/app.py::run", "from")["addresses"] if r["line"] == 9)
    assert all(w not in json.dumps(links["addresses"]) for w in ("runner-canary", "fallback.example", "fallback2.example"))


def test_multihop_caller_forwarding_verifies_full_chain_and_handles_cycles(tmp_path):
    files = {
        "client.py": (
            'def fetch(host):\n'
            '    return f"https://{host}/orders"\n'
            'def submit(host):\n'
            '    return fetch(host)\n'
            'def checkout():\n'
            '    return submit("pay.example")\n'
            'def passthrough(x):\n'
            '    return submit(x)\n'
            'def cyc_a(h):\n'
            '    return cyc_b(h)\n'
            'def cyc_b(h):\n'
            '    return cyc_a(h) if h else fetch(h)\n'
            'class Client:\n'
            '    def build(self, host):\n'
            '        return f"https://{host}/v1"\n'
            'def unbound(inst):\n'
            '    return Client.build(inst, "pay.example")\n'
        ),
    }
    links = lexical_project(tmp_path, files)
    checkout_rows = flows.trace(links, "client.py::checkout", "from")["addresses"]
    assert [r["host"] for r in checkout_rows] == ["pay.example"]
    assert len(checkout_rows[0]["chain"]) == 2
    assert flows.trace(links, "client.py::submit", "from")["addresses"][0]["host"] is None
    assert flows.trace(links, "client.py::fetch", "from")["addresses"][0]["host"] is None
    assert flows.trace(links, "client.py::passthrough", "from")["addresses"][0]["host"] is None
    assert flows.trace(links, "client.py::checkout", "from", max_edges=1).get("addresses", []) == []
    assert flows.trace(links, "client.py::cyc_a", "from")["addresses"][0]["host"] is None
    assert all(r["host"] is None for r in flows.trace(links, "client.py::unbound", "from").get("addresses", []))


def test_nested_compose_build_contexts_require_unique_nearest_and_no_ancestor_conflict(tmp_path):
    files = {
        "frontend/app.py": (
            'import os\n'
            'def endpoints():\n'
            '    return (\n'
            '        f"http://{os.getenv(\'BACKEND_HOST\')}:8080",\n'
            '        f"http://{os.getenv(\'ROOT_ONLY_HOST\')}:8080",\n'
            '        f"http://{os.getenv(\'SHARED_HOST\')}:8080",\n'
            '    )\n'
        ),
        "docker-compose.yml": (
            'services:\n'
            '  backend:\n'
            '    build: .\n'
            '    environment:\n'
            '      - ROOT_ONLY_HOST=root.example\n'
            '      - SHARED_HOST=root-shared.example\n'
            '  ui:\n'
            '    build: ./frontend\n'
            '    environment:\n'
            '      - BACKEND_HOST=backend.example\n'
            '      - SHARED_HOST=ui-shared.example\n'
        ),
    }
    occ = {
        "frontend/app.py": [
            (2, "endpoints", 1, "`frontend.app`/endpoints().", DEFINITION),
            (4, "getenv", 1, protocols.LexicalConfigAndEnvConstantUrlTests.OS_GETENV, READ),
            (5, "getenv", 1, protocols.LexicalConfigAndEnvConstantUrlTests.OS_GETENV, READ),
            (6, "getenv", 1, protocols.LexicalConfigAndEnvConstantUrlTests.OS_GETENV, READ),
        ],
    }
    manifest = _write_indexed_project(tmp_path, "python", files, occ, PY_PREFIX)
    services = {
        "backend": {"build": {"context": "."}, "environment": {
            "ROOT_ONLY_HOST": "root.example", "SHARED_HOST": "root-shared.example"}},
        "ui": {"build": {"context": "frontend"}, "environment": {
            "BACKEND_HOST": "backend.example", "SHARED_HOST": "ui-shared.example"}},
    }
    record = premap.load_record(manifest)
    record["starts"] = [
        compose._build_start("docker-compose.yml", "", "backend", services["backend"], services, ""),
        compose._build_start("docker-compose.yml", "", "ui", services["ui"], services, ""),
    ]
    record["profiles"] = []
    premap.path(manifest).write_text(json.dumps(record), encoding="utf-8")
    address_sites.write(manifest, record["binding"]["inventory_digest"])

    rows = {r["line"]: r for r in flows.cached_links(manifest, [])["addresses"] if r["file"] == "frontend/app.py"}
    # Child context `./frontend` resolves BACKEND_HOST cleanly while parent `.` does not declare it.
    assert rows[4]["profiles"][0]["host"] == "backend.example"
    assert rows[4]["profiles"][0]["source"] == {"file": "docker-compose.yml", "unit": "ui", "line": 10}
    # Parent-only ROOT_ONLY_HOST must NOT leak into child context `./frontend`.
    assert "profiles" not in rows[5] and rows[5]["host"] is None
    # Key declared in BOTH parent `.` and child `./frontend` is ambiguous and must abstain.
    assert "profiles" not in rows[6] and rows[6]["host"] is None

    # Adding a second service sharing `./frontend` makes the nearest context ambiguous too.
    services["ui_alt"] = {"build": {"context": "frontend"}, "environment": {"BACKEND_HOST": "backend.example"}}
    record["starts"].append(compose._build_start("docker-compose.yml", "", "ui_alt", services["ui_alt"], services, ""))
    premap.path(manifest).write_text(json.dumps(record), encoding="utf-8")
    rows2 = {r["line"]: r for r in flows.cached_links(manifest, [])["addresses"] if r["file"] == "frontend/app.py"}
    assert "profiles" not in rows2[4] and rows2[4]["host"] is None


def test_scip_scrub_retains_only_whole_unaffected_documents_and_never_marks_them_fresh(tmp_path):
    from daodan.core import container, engine_pass, scip_pb2

    source = scip_pb2.Index()
    source.metadata.tool_info.name = "scip-python"
    clean = source.documents.add(relative_path="shop.py")
    clean.occurrences.add(symbol="local 1", range=[0, 0, 4])
    source.documents.add(relative_path="other.py").occurrences.add(symbol="local 2", range=[0, 0, 4])
    source.documents.add(relative_path="other.py").symbols.add(symbol="local 2", documentation=["private-canary"])
    source.external_symbols.add(symbol="other", documentation=["prefix-short-suffix"])
    path = tmp_path / "out" / "index.scip"
    path.parent.mkdir()
    values = {".env": {"A": " private-canary ", "B": "short"}}

    def check(data, *, enabled=True):
        path.write_bytes(data)
        return container.scrubbed([str(path)], container.masker(values), values, tmp_path, scip_output=enabled)

    data = source.SerializeToString()
    kept, gaps = check(data)
    assert kept == [str(path)] and [g["kind"] for g in gaps] == ["scip_records_withheld"]
    assert engine_pass._incomplete_reason({"gaps": gaps})
    result = scip_pb2.Index.FromString(path.read_bytes())
    assert list(result.documents) == [clean] and not result.external_symbols
    for token in (b"private-canary", b"short"):
        assert token not in path.read_bytes() and token not in json.dumps(gaps).encode()
    assert check(data, enabled=False)[0] == [] and not path.exists()
    source.metadata.tool_info.name = "short"
    assert check(source.SerializeToString())[0] == [] and not path.exists()
    source.metadata.tool_info.name = "scip-python"
    source.documents[0].text = "short"
    for unsafe in (source.SerializeToString(), b"broken\0short", b"short"):
        kept, gaps = check(unsafe)
        assert not kept and not path.exists() and gaps[0]["kind"] == "output_withheld"


def test_indexer_outcome_surfaces_output_withheld_and_sites_digest_tracks_settings(monkeypatch):
    from pathlib import Path
    from daodan.core import address_settings, engine_pass
    from daodan.core.indexers import runtime

    withheld_gap = {
        "kind": "output_withheld",
        "path": "out/index.scip",
        "detail": "out/index.scip holds the value of .env:POSTGRES_USER",
    }
    out = runtime.outcome("scip-python", "0.6.8", [{
        "prefix": "", "index": None, "returncode": 0, "seconds": 0.1,
        "stderr_tail": "<unknown>:17: SyntaxWarning: invalid escape",
    }], gaps=[withheld_gap])
    assert out["state"] == "failed"
    assert out["reason"].startswith("scip-python output withheld:")
    assert ".env:POSTGRES_USER" in out["reason"]
    assert "wrote no index" not in out["reason"]

    # Single withheld run already named in `reason` must not emit a misleading stderr `build_not_indexed` gap.
    assert engine_pass._not_indexed({**out, "gaps": [withheld_gap]}, []) == []
    # Multi-unit run where one unit succeeded and another had its index withheld still records `output withheld`.
    partial_gaps = engine_pass._not_indexed({
        "runs": [
            {"prefix": "api", "index": "a.scip", "returncode": 0, "stderr_tail": ""},
            {"prefix": "web", "index": None, "returncode": 0, "stderr_tail": "SyntaxWarning"},
        ],
        "gaps": [withheld_gap],
    }, ["api", "web"])
    assert len(partial_gaps) == 1 and "output withheld:" in partial_gaps[0]["detail"]
    assert "SyntaxWarning" not in partial_gaps[0]["detail"]
    # Non-zero exit or unrelated non-.scip withheld file still reports `no index`.
    err_gaps = engine_pass._not_indexed({
        "runs": [{"prefix": "", "index": None, "returncode": 1, "stderr_tail": "fatal error"}],
        "gaps": [withheld_gap],
    }, [])
    assert len(err_gaps) == 1 and "no index (exit code 1): fatal error" in err_gaps[0]["detail"]
    other_gaps = engine_pass._not_indexed({
        "runs": [{"prefix": "", "index": None, "returncode": 0, "stderr_tail": "real problem"}],
        "gaps": [{"kind": "output_withheld", "path": "out/other.bin", "detail": "other.bin withheld"}],
    }, [])
    assert len(other_gaps) == 1 and "no index (exit code 0): real problem" in other_gaps[0]["detail"]

    before = address_sites._reader_digest()
    real_read = Path.read_text
    settings_path = Path(address_settings.__file__).resolve()
    monkeypatch.setattr(
        Path, "read_text",
        lambda self, *args, **kwargs: (real_read(self, *args, **kwargs) + "\n# changed")
        if self.resolve() == settings_path else real_read(self, *args, **kwargs),
    )
    assert address_sites._reader_digest() != before


def test_anonymous_callback_callers_attribute_only_their_enclosing_graph_node(tmp_path):
    files = {
        "nip.ts": (
            'export async function searchDomain(domain: string, queryName = "_") {\n'
            '  return `https://${domain}/.well-known/info?name=${queryName}`;\n'
            '}\n'
        ),
        "nip.test.ts": (
            'import { searchDomain } from "./nip";\n'
            'const FIXED = "wrong.example";\n'
            'test("one", async () => {\n'
            '  await searchDomain("example.com");\n'
            '});\n'
            'describe("suite", () => {\n'
            '  test("two", async () => {\n'
            '    await searchDomain("nested.example");\n'
            '  });\n'
            '});\n'
            'test("shadow", (FIXED: string) => {\n'
            '  searchDomain(FIXED);\n'
            '});\n'
            'if (globalThis.enabled) {\n'
            '  searchDomain("block.example");\n'
            '}\n'
            'function runBatch() {\n'
            '  [1].forEach(() => {\n'
            '    searchDomain("inside-fn.example");\n'
            '  });\n'
            '}\n'
            'function dyn(x: string) {\n'
            '  [1].forEach(() => {\n'
            '    searchDomain(x);\n'
            '  });\n'
            '}\n'
            'function callDyn() {\n'
            '  return dyn("never-forwarded.example");\n'
            '}\n'
        ),
        "dup.ts": (
            'import { searchDomain } from "./nip";\n'
            'function dup() {\n'
            '  [1].forEach(() => { searchDomain("ambig.example"); });\n'
            '}\n'
            'function dup() {}\n'
        ),
    }
    links = lexical_project(tmp_path, files)
    module_rows = flows.trace(links, "nip.test.ts::<module>", "from")["addresses"]
    module_by_caller = {r["caller"]["line"]: r["host"] for r in module_rows if "caller" in r}
    assert module_by_caller == {4: "example.com", 8: "nested.example", 15: "block.example"}
    assert "wrong.example" not in json.dumps(module_rows)

    batch_rows = flows.trace(links, "nip.test.ts::runBatch", "from")["addresses"]
    assert [(r["caller"]["function"], r["caller"]["line"], r["host"]) for r in batch_rows] == [
        ("nip.test.ts::runBatch", 19, "inside-fn.example"),
    ]
    assert all(r["host"] is None for r in flows.trace(links, "nip.ts::searchDomain", "from")["addresses"])
    assert all(r["host"] is None for r in flows.trace(links, "nip.test.ts::callDyn", "from")["addresses"])
    assert "never-forwarded.example" not in json.dumps(links["addresses"])
    assert "ambig.example" not in json.dumps(links["addresses"])


def test_node_process_imports_and_requires_honor_shadowing_and_scip_guards(tmp_path, monkeypatch):
    from test_codebase_map_memory_stores import TS_PREFIX

    monkeypatch.setenv("SD_HOST", "runner-canary.example")
    files = {
        "ns.ts": (
            'import * as process from "node:process";\n'
            'const host = process.env.SD_HOST || "127.0.0.1";\n'
            'const port = process.env.SD_PORT || "7860";\n'
            'export const u1 = `http://${host}:${port}`;\n'
            'const { DESTR_HOST = "fallback" } = process.env;\n'
            'export const u2 = `http://${DESTR_HOST}/a`;\n'
            'const e = process.env;\n'
            'export const u3 = `http://${e.ALIAS_HOST}/a`;\n'
            'export const u4 = `http://${process.env.API_TOKEN}/a`;\n'
            'export const u5 = `http://${process.env[dynKey]}/a`;\n'
            'function shadowProc(process: any) { return `http://${process.env.SHADOW_HOST}/a`; }\n'
        ),
        "eval_refused.ts": (
            'import * as process from "node:process";\n'
            'function withEval() { eval("1"); return `http://${process.env.EVAL_HOST}/a`; }\n'
        ),
        "def.ts": (
            'import proc from "node:process";\n'
            'export const u1 = `http://${proc.env["DEF_HOST"]}/a`;\n'
            'const { env } = proc;\n'
            'export const u2 = `http://${env.DESTR_PROC_HOST}/a`;\n'
            'function load<T>() { return `http://${proc.env.GENERIC_HOST}/a`; }\n'
        ),
        "named.ts": (
            'import { env as nodeEnv } from "node:process";\n'
            'export const u1 = `http://${nodeEnv.NAMED_HOST}/a`;\n'
            'const { FROM_ENV = "fb" } = nodeEnv;\n'
            'export const u2 = `http://${FROM_ENV}/a`;\n'
            'function shadowEnv(nodeEnv: any) { return `http://${nodeEnv.SHADOW_ENV_HOST}/a`; }\n'
        ),
        "cjs.js": (
            'const p = require("node:process");\n'
            'const { env } = require("node:process");\n'
            'const u1 = `http://${p.env.CJS_HOST}/a`;\n'
            'const u2 = `http://${env.CJS_ENV_HOST}/a`;\n'
            'const u3 = `http://${require("node:process").env.INLINE_CJS_HOST}/a`;\n'
            'let p2 = require("node:process");\n'
            'p2 = other;\n'
            'const u4 = `http://${p2.env.REASSIGNED_HOST}/a`;\n'
            'function shadowRequire() {\n'
            '  function require(m) { return { env: { FAKE_HOST: "x" } }; }\n'
            '  const q = require("node:process");\n'
            '  return `http://${q.env.FAKE_HOST}/a`;\n'
            '}\n'
        ),
        "refused.ts": (
            'import type * as typeProc from "node:process";\n'
            'import bareProc from "process";\n'
            'import { env as bareEnv } from "process";\n'
            'export const u1 = `http://${typeProc.env.TYPE_HOST}/a`;\n'
            'export const u2 = `http://${bareProc.env.UNINDEXED_BARE_HOST}/a`;\n'
            'export const u3 = `http://${bareEnv.UNINDEXED_ENV_HOST}/a`;\n'
        ),
    }
    links = lexical_project(tmp_path, files)
    ns_rows = by_line(links, "ns.ts")
    assert {ln: ns_rows[ln]["configuration"]["key"] for ln in ns_rows if "configuration" in ns_rows[ln]} == {
        4: "SD_HOST", 6: "DESTR_HOST", 8: "ALIAS_HOST",
    }
    assert ns_rows[4]["configuration"] == {"key": "SD_HOST", "file": "ns.ts", "line": 2}
    assert all("configuration" not in ns_rows[ln] for ln in (9, 10, 11))
    assert "configuration" not in by_line(links, "eval_refused.ts")[2]

    def_rows = by_line(links, "def.ts")
    assert {ln: def_rows[ln]["configuration"]["key"] for ln in def_rows if "configuration" in def_rows[ln]} == {
        2: "DEF_HOST", 4: "DESTR_PROC_HOST", 5: "GENERIC_HOST",
    }
    named_rows = by_line(links, "named.ts")
    assert {ln: named_rows[ln]["configuration"]["key"] for ln in named_rows if "configuration" in named_rows[ln]} == {
        2: "NAMED_HOST", 4: "FROM_ENV",
    }
    assert "configuration" not in named_rows[5]

    cjs_rows = by_line(links, "cjs.js")
    assert {ln: cjs_rows[ln]["configuration"]["key"] for ln in cjs_rows if "configuration" in cjs_rows[ln]} == {
        3: "CJS_HOST", 4: "CJS_ENV_HOST", 5: "INLINE_CJS_HOST",
    }
    assert all("configuration" not in cjs_rows[ln] for ln in (8, 12))
    assert all("configuration" not in row for row in by_line(links, "refused.ts").values())
    assert all(row["host"] is None for row in links["addresses"])
    assert all(w not in json.dumps(links["addresses"]) for w in ("runner-canary", "127.0.0.1", "fallback", "API_TOKEN"))

    # Unprefixed `'process'` is accepted only when SCIP certifies `@types/node`, never for an npm polyfill.
    indexed_src = (
        'import proc from "process";\n'
        'import { env } from "process";\n'
        'export const a = `http://${proc.env.BARE_PROC_HOST}/a`;\n'
        'export const b = `http://${env.BARE_ENV_HOST}/a`;\n'
        'export const c = `http://${proc.env.POLY_HOST}/a`;\n'
    )
    proc_mod = 'scip-typescript npm @types/node 22.19.8 `process.d.ts`/`"process"`/'
    env_sym = "scip-typescript npm @types/node 22.19.8 `process.d.ts`/NodeJS/Process#env."
    polyfill = "scip-typescript npm process 0.11.10 `index.js`/process."
    occ = [
        (3, "proc", 1, proc_mod, READ),
        (4, "env", 1, env_sym, READ),
        (5, "proc", 1, polyfill, READ),
    ]
    manifest = _write_indexed_project(tmp_path / "idx", "typescript", {"bare.ts": indexed_src}, {"bare.ts": occ}, TS_PREFIX)
    address_sites.write(manifest, premap.load_record(manifest)["binding"]["inventory_digest"])
    bare_rows = by_line(flows.cached_links(manifest, []), "bare.ts")
    assert {ln: bare_rows[ln]["configuration"]["key"] for ln in bare_rows if "configuration" in bare_rows[ln]} == {
        3: "BARE_PROC_HOST", 4: "BARE_ENV_HOST",
    }
    assert "configuration" not in bare_rows[5]


def test_python_post_star_import_bindings_require_strict_order_and_clean_module(tmp_path, monkeypatch):
    monkeypatch.setenv("RENDER_EXTERNAL_HOSTNAME", "runner-canary.example")
    files = {
        "base.py": 'BASE_HOST = "base.example"\n',
        "extra.py": 'EXTRA_HOST = "extra.example"\n',
        "settings_render.py": (
            'import os\n'
            'from base import *\n'
            '\n'
            'RENDER_EXTERNAL_HOSTNAME = os.environ.get("RENDER_EXTERNAL_HOSTNAME")\n'
            'STATIC_HOST = "render.shop.example"\n'
            'if RENDER_EXTERNAL_HOSTNAME:\n'
            '    CSRF_TRUSTED = [f"https://{RENDER_EXTERNAL_HOSTNAME}"]\n'
            'DIRECT = f"https://{STATIC_HOST}/v1"\n'
            'def inside_fn():\n'
            '    return f"https://{STATIC_HOST}/v2"\n'
        ),
        "consumer.py": (
            'from settings_render import STATIC_HOST\n'
            'URL = f"https://{STATIC_HOST}/v3"\n'
        ),
        "before_star.py": (
            'HOST = "before.example"\n'
            'from base import *\n'
            'URL = f"https://{HOST}/v1"\n'
        ),
        "late_star.py": (
            'from base import *\n'
            'HOST = "mid.example"\n'
            'URL = f"https://{HOST}/v1"\n'
            'if flag:\n'
            '    from extra import *\n'
        ),
        "from_star.py": (
            'from base import *\n'
            'URL = f"https://{BASE_HOST}/v1"\n'
        ),
        "cond_after_star.py": (
            'from base import *\n'
            'if flag:\n'
            '    HOST = "cond.example"\n'
            '    URL = f"https://{HOST}/v1"\n'
        ),
        "exec_then_star.py": (
            'exec("x = 1")\n'
            'from base import *\n'
            'HOST = "exec.example"\n'
            'URL = f"https://{HOST}/v1"\n'
        ),
        "globals_then_star.py": (
            'globals()["HOST"] = "x"\n'
            'from base import *\n'
            'HOST = "glob.example"\n'
            'URL = f"https://{HOST}/v1"\n'
        ),
        "global_write.py": (
            'from base import *\n'
            'HOST = "glob2.example"\n'
            'def mutate():\n'
            '    global HOST\n'
            '    HOST = "other.example"\n'
            'URL = f"https://{HOST}/v1"\n'
        ),
        "reassigned.py": (
            'from base import *\n'
            'HOST = "a.example"\n'
            'HOST = "b.example"\n'
            'URL = f"https://{HOST}/v1"\n'
        ),
    }
    env = "scip-python python python-stdlib 3.11 os/environ.environ."
    occ = {"settings_render.py": [(4, "environ", 1, env, READ)]}
    manifest = _write_indexed_project(tmp_path, "python", files, occ, PY_PREFIX)
    address_sites.write(manifest, premap.load_record(manifest)["binding"]["inventory_digest"])
    links = flows.cached_links(manifest, [])

    render_rows = by_line(links, "settings_render.py")
    assert render_rows[7]["host"] is None
    assert render_rows[7]["configuration"] == {
        "key": "RENDER_EXTERNAL_HOSTNAME", "file": "settings_render.py", "line": 4,
    }
    assert render_rows[8]["host"] == "render.shop.example"
    assert render_rows[10]["host"] == "render.shop.example"
    assert by_line(links, "consumer.py")[2]["host"] == "render.shop.example"

    for refused in ("before_star.py", "late_star.py", "from_star.py", "cond_after_star.py",
                    "exec_then_star.py", "globals_then_star.py", "global_write.py", "reassigned.py"):
        rows = by_line(links, refused)
        assert rows and all(r["host"] is None and "configuration" not in r for r in rows.values()), refused
    assert "runner-canary" not in json.dumps(links["addresses"])


def test_registry_suffix_never_decides_an_unknown_destination(tmp_path, monkeypatch):
    from daodan.core import service_registry

    catalog = service_registry.load()
    monkeypatch.setattr(service_registry, "load", lambda: {**catalog, "entries": [
        *catalog["entries"], {"id": "second", "hosts": ["shared.example"]},
        {"id": "first", "hosts": ["shared.example"]}]})
    links = lexical_links(tmp_path, FILE, """def url(tenant, tail):
    a = f"https://{tenant}.API.TELEGRAM.ORG:8443/path"
    b = f"https://{tenant}.shared.example/"
    c = f"https://{tenant}api.telegram.org/"
    d = f"https://{tenant}.unknown.example/"
    e = f"https://{tenant}.other.api.telegram.org/"
    f = f"https://user@{tenant}.api.telegram.org/"
    g = f"https://{tenant}.api.telegram.org:99999/"
    h = f"https://{tenant}.api.telegram.org{tail}/"
    i = "https://api.telegram.org/"
""")
    rows = by_line(links, FILE)
    assert rows[2]["registry_suffix"] == {"host": "api.telegram.org", "candidates": ["telegram"]}
    assert rows[3]["registry_suffix"] == {"host": "shared.example", "candidates": ["first", "second"]}
    assert [i for i, row in rows.items() if "registry_suffix" in row] == [2, 3]
    assert set(rows) == set(range(2, 11))
    for line in range(2, 10):
        row = rows[line]
        assert (row["function"], row["grade"], row["host"], row["services"]) == (
            f"{FILE}::url", "unresolved", None, [])
    assert rows[10]["services"] == ["telegram"]
    assert not [edge for edge in links["edges"] if edge.get("route")]


def test_graph_context_separates_callers_and_profiles(tmp_path, monkeypatch):
    from daodan.core import address_links

    monkeypatch.setenv("PAY_HOST", "process-canary.example")
    manifest = project(tmp_path)
    packets = address_links.contexts(manifest, flows.cached_links(manifest, []))
    row, = [p for p in packets if p["site"]["line"] == 4 and p["site"]["file"] == FILE]
    assert row["site"]["function"] == f"{FILE}::endpoint"
    assert [item["line"] for item in row["lines"]] == list(range(1, 8))
    by_call = {a["caller"]["line"]: a for a in row["arguments"]}
    assert set(by_call) == {7, 9}
    assert by_call[7]["configuration"] == {"key": "PAY_HOST", "file": FILE, "line": 6}
    assert {(p["profile"], p["line"]) for p in by_call[7]["profiles"]} == {("live", 5), ("test", 5)}
    assert by_call[7]["parameter"]["line"] == 3
    assert [item["line"] for item in by_call[9]["lines"]] == [9]
    assert "configuration" not in by_call[9] and "profiles" not in by_call[9]
    assert "refund.example" not in json.dumps(by_call[7])
    assert "canary" not in json.dumps(packets) and "secret-path" not in json.dumps(packets)


def test_graph_context_masks_whole_files_before_slicing_and_fails_closed(tmp_path, monkeypatch):
    from daodan.core import address_links, secret_mask

    links = lexical_project(tmp_path, {"base.ts": 'export const domain = "shop.example";\n',
                                       "use.ts": """import {domain} from "./base";
const example = 'nearby-canary';
export function target(tenant: string) {
  return `https://${tenant}.${domain}/`;
}
const home = 'https://shop.example/';
""", ".env": "KEY=private-canary"})
    manifest = tmp_path / "out" / "manifest.sqlite"
    mask = secret_mask.mask_prompt

    def protect(text, name=None):
        if name == "use.ts":
            assert text.startswith("import ") and "const home" in text
            return text.replace("nearby-canary", "*************")
        return mask(text, name)

    monkeypatch.setattr(secret_mask, "mask_prompt", protect)
    packet, = address_links.contexts(manifest, links)
    assert "canary" not in json.dumps(packet)
    assert ("base.ts", 1) in {(item["file"], item["line"]) for item in packet["lines"]}

    def unavailable(*args):
        raise ValueError("private diagnostic")

    monkeypatch.setattr(secret_mask, "mask_prompt", unavailable)
    assert address_links.contexts(manifest, links) == []


def test_graph_context_limits_lexical_evidence_to_the_authority(tmp_path):
    from daodan.core import address_links

    links = lexical_links(tmp_path, FILE, """def url(
    tenant,
    path,
):
    # The parameters are outside the window.
    pass
    pass
    return f"https://{tenant}.api.telegram.org/{path}"
""")
    packet, = address_links.contexts(tmp_path / "out" / "manifest.sqlite", links)
    assert {item["line"] for item in packet["lines"] if item["text"]} == {2, 5, 6, 7, 8}
    assert packet["site"]["function"] == f"{FILE}::url"
    (tmp_path / "proj" / FILE).write_text("changed", encoding="utf-8")
    assert address_links.contexts(tmp_path / "out" / "manifest.sqlite", links) == []
