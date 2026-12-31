"""Step 6 reads public address evidence. Configuration cannot prove a call or select a profile."""
import json
from pathlib import Path

import pytest

from daodan.core import flows, premap
from test_address_sites import discover
from test_codebase_map_container_runner import manifest_of


@pytest.mark.parametrize("ext,grammar", [
    ("dart", "dart"), ("ex", "elixir"), ("php", "php"), ("rb", "ruby"), ("swift", "swift"), ("vue", "vue"),
])
def test_additional_address_literals(tmp_path, ext, grammar):
    from daodan.core.languages import _treesitter

    file = f"client.{ext}"
    source = json.loads(Path(__file__).with_name("fixtures").joinpath("host-literals.json").read_bytes())[file]
    _, manifest = manifest_of(tmp_path, {file: source})
    premap.write(manifest)
    record = discover(manifest)
    lines = [2, 3] if ext == "vue" else [2]
    found = sorted(record["sites"], key=lambda site: site["line"])
    if [site["line"] for site in found] != lines:
        # Report grammar node types on this public fixture only, never snippets from a project.
        import tree_sitter_language_pack as pack
        if not _treesitter._ensure_grammars(pack):
            root = pack.get_parser(grammar).parse(source.encode()).root_node
            pytest.fail(f"{grammar} {root} {record['gaps']}", pytrace=False)
    assert [site["line"] for site in found] == lines and not record["gaps"]
    assert all(site["pattern"].startswith("https://api.telegram.org/") for site in found)
    if ext != "vue":
        assert found[0]["pattern"].endswith("${}") and len(found[0]["parts"]) == 1
    links = flows.cached_links(manifest, [])
    assert [row["services"] for row in links["addresses"]] == [["telegram"]] * len(lines)
    assert not any(row["function"] for row in links["addresses"])


def test_public_configuration_hosts_keep_provenance_without_values(tmp_path, monkeypatch):
    monkeypatch.setenv("BILLING_URL", "https://private-canary.example")
    _, manifest = manifest_of(tmp_path, {
        "shop.json": '{"payments": {"url": "https://user:canary@api.telegram.org.:443/private?canary"}}',
        "shop.yaml": '# https://canary.example\nurl: https://one.example/order\n---\nurl: "https://two.example/pay"',
        "shop.yml": 'sites: ["https://three.example/path"]\n"https://canary.example": none',
        ".env.example": '# https://canary.example\nBILLING_URL="https://pay.example/path" # example',
    })
    premap.write(manifest)
    record = discover(manifest)
    rows = flows.cached_links(manifest, [])["addresses"]
    assert not record["gaps"]
    assert {(row["file"], row["line"], row["host"]) for row in rows} == {
        ("shop.json", 1, "api.telegram.org"), ("shop.yaml", 2, "one.example"), ("shop.yaml", 4, "two.example"),
        ("shop.yml", 1, "three.example"), (".env.example", 2, "pay.example")}
    assert len(rows) == 5 and all(r["grade"] == "mentioned" and r["function"] is None for r in rows)
    assert next(r for r in rows if r["file"] == ".env.example")["configuration"] == {
        "key": "BILLING_URL", "file": ".env.example", "line": 2, "example": True}
    encoded = json.dumps([rows, record])
    assert all(word not in encoded for word in ("canary", "user:", "/private", "/path", "/order"))


def test_unread_private_changed_and_malformed_settings_are_not_evidence(tmp_path):
    project, manifest = manifest_of(tmp_path, {
        ".env": "URL=https://canary.example", "broken.json": "url: https://canary.example",
        "broken.yaml": "url: https://canary.example\nbad: [", "changed.yml": "url: https://old.example",
        "private.json": '{"password":"https://canary.example"}',
        "links.yaml": "secret: &hidden {password: https://canary.example}\nrepeat: *hidden\nloop: &loop [*loop]",
    })
    premap.write(manifest)
    (project / "changed.yml").write_text("url: https://changed.example", encoding="utf-8")
    record = discover(manifest)
    assert "canary" not in json.dumps(record) and not record["sites"]
    missing = {path for gap in record["gaps"] for path in gap.get("paths", [gap.get("path")])}
    assert {".env", "broken.json", "broken.yaml", "changed.yml"} <= missing


def test_aliases_do_not_publicise_secrets_or_duplicate_values(tmp_path):
    _, manifest = manifest_of(tmp_path, {
        "shop.yml": """password: &p https://canary.example/path
alias: *p
url: &u https://public.example/path
copy: *u
loop: &loop [*loop]
""",
        "shop.json": '{"password":"https://canary.example", "url":"https://shop.example/path"}',
    })
    premap.write(manifest)
    record = discover(manifest)
    assert "canary" not in json.dumps(record)
    rows = flows.cached_links(manifest, [])["addresses"]
    assert sorted(row["host"] for row in rows) == ["public.example", "shop.example"]


def test_address_settings_keep_an_unknown_host_variable_unresolved(tmp_path, monkeypatch):
    monkeypatch.setenv("BILLING_HOST", "private-canary.example")
    _, manifest = manifest_of(tmp_path, {
        ".env.example": "URL=https://${BILLING_HOST}/orders",
        "shop.yaml": 'url: "https://${BILLING_HOST}/canary"',
    })
    premap.write(manifest)
    record = discover(manifest)
    assert len(record["sites"]) == 2 and "canary" not in json.dumps(record)
    rows = flows.cached_links(manifest, [])["addresses"]
    assert all(row["host"] is None and row["grade"] == "unresolved" for row in rows)
