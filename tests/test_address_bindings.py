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
    from test_address_sites import discover
    from test_codebase_map_container_runner import manifest_of

    _, manifest = manifest_of(tmp_path, {file: source})
    premap.write(manifest)
    discover(manifest)
    links = flows.cached_links(manifest, [])
    for region in ("eu", "us"):
        row, = flows.trace(links, f"{file}::{region}", "from")["addresses"]
        assert row["host"] == f"{region}.shop.example"
        assert row["parameter"]["name"] == "region"
    assert flows.trace(links, f"{file}::make", "from")["addresses"][0]["host"] is None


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
