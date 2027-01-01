"""A cited endpoint is evidence of a mention, never sufficient to select a tool or to claim use."""
import json
from pathlib import Path

from daodan.core import pipeline, service_registry, snapshot, stack_analyser, stack_recognition, technologies


def test_static_candidates_survive_the_real_scanners_catalogue_filter(real_stack, tmp_path):
    from daodan.core import address_sites

    project = tmp_path / "input"
    project.mkdir()
    (project / "shop.py").write_text(
        'def pay(): return "https://api.stripe.com/v1"\ndef alert(): return "https://api.telegram.org/"\n',
        encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    pipeline.run(manifest, discovery_only=True, stop="find_entry_points", fast_scan=True)
    stack = stack_recognition.recorded(manifest)
    mentioned = {s["value"] for t in stack["found"] for s in t["signs"] if s["sign"] == "host"}
    assert "api.telegram.org" in mentioned and "api.stripe.com" not in mentioned
    record = address_sites.for_inventory(manifest, stack["inventory_digest"])
    assert [(s["function"], s["pattern"]) for s in record["sites"]] == [
        ("shop.py::pay", "https://api.stripe.com/v1"), ("shop.py::alert", "https://api.telegram.org/")]


def test_every_catalogue_host_matches_only_its_exact_authority(real_stack, tmp_path):
    pairs = {(e["id"], host) for e in service_registry.load()["entries"] for host in e.get("hosts", ())}
    hosts = sorted({host for _, host in pairs})
    values = [f"https://user:canary@{host.upper()}.:443/a?canary#canary" for host in hosts]
    values += [f"https://{host}.example.org" for host in hosts]
    (tmp_path / "endpoints.json").write_text(json.dumps(values, indent=2), encoding="utf-8")
    payload = stack_analyser.run(tmp_path)
    assert payload["hostGaps"] == [] and "canary" not in json.dumps(payload)
    assert sorted((m["tech"], m["host"], m["line"]) for m in payload["mentions"]) == sorted(
        (tech, host, hosts.index(host) + 2) for tech, host in pairs)


def test_the_fork_covers_all_original_literal_grammars_and_configuration_formats(real_stack, tmp_path):
    project = tmp_path / "input"
    project.mkdir()
    files = json.loads((Path(__file__).parent / "fixtures/host-literals.json").read_bytes())
    for name in ("pyw", "jsx", "mjs", "cjs", "mts", "cts", "exs", "kts"):
        original = {"pyw": "py", "mts": "ts", "cts": "ts", "exs": "ex", "kts": "kt"}.get(name, "js")
        files[f"client.{name}"] = files[f"client.{original}"]
    files.update({
        "urls.json": '{"url": "https://user:canary@API.TELEGRAM.ORG.:443/v2?canary"}',
        "config.yaml": 'url: &url https://api.telegram.org\ncopy: *url\n---\nurl: https://api.telegram.org',
        "config.yml": 'url: https://api.telegram.org/',
        ".env.example": 'URL="https://api.telegram.org/"',
    })
    for name, source in files.items():
        (project / name).write_text(source, encoding="utf-8")
    (project / ".env").write_text("URL=https://api.telegram.org/canary", encoding="utf-8")
    (project / "invalid.json").write_text("url: https://api.telegram.org/canary", encoding="utf-8")
    (project / "big.js").write_text('const url = "https://api.telegram.org";' + ' ' * 2_000_000)
    manifest = tmp_path / "snapshot/manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = stack_recognition.ensure(manifest)
    signs = next(e["signs"] for e in record["found"] if e["id"] == "telegram")
    expected = {(name, 2 if name.startswith("client.") else 1) for name in files}
    assert {(s["path"], s["line"]) for s in signs} == expected | {("config.yaml", 4), ("client.vue", 3)}
    assert all(s["value"] == "api.telegram.org" and s["strength"] == "mentioned" for s in signs)
    assert "telegram" not in stack_recognition.ids(record)
    assert {(g["path"], g["reason"]) for g in record["gaps"] if g["kind"] == "host_values_unreadable"} == {
        ("invalid.json", "invalid"), ("big.js", "too-large")}
    assert "canary" not in stack_recognition.path(manifest).read_text(encoding="utf-8")


def test_dynamic_authorities_never_become_static_sites_across_the_grammar_matrix(real_stack, tmp_path):
    js = 'const u = `https://${canary}.telegram.org/`;'
    files = {f"client.{ext}": js for ext in ("js", "jsx", "mjs", "cjs", "ts", "mts", "cts", "tsx")}
    files["client.vue"] = f"<script>{js}</script>"
    files.update({f"client.{ext}": 'u = f"https://{canary}.telegram.org/"' for ext in ("py", "pyw")})
    expected = set(files) | {"client.rb", "client.ex", "client.exs"}
    files.update({
        "client.rb": 'u = "https://#{canary}.telegram.org/"',
        "client.cs": 'class C { string u = $"https://{canary}.telegram.org/"; }',
        "client.ex": 'u = "https://#{canary}.telegram.org/"',
        "client.go": 'package c\nvar u = fmt.Sprintf("https://%s.telegram.org/", canary)',
        "client.java": 'class C { String u = "https://%s.telegram.org/".formatted(canary); }',
        "client.kt": 'val u = "https://${canary}.telegram.org/"',
        "client.php": '<?php $u = "https://{$canary}.telegram.org/";',
        "client.rs": 'fn f() { let u = format!("https://{canary}.telegram.org/"); }',
        "client.dart": 'final u = "https://${canary}.telegram.org/";',
        "client.swift": r'let u = "https://\(canary).telegram.org/"',
        "client.json": '{"url": "https://${canary}.telegram.org/"}',
        "client.yaml": 'url: https://${canary}.telegram.org/',
        "client.yml": 'url: https://${canary}.telegram.org/',
        ".env.example": 'URL=https://${canary}.telegram.org/',
    })
    files["client.exs"] = files["client.ex"]
    files["client.kts"] = files["client.kt"]
    for name, source in files.items():
        (tmp_path / name).write_text(source, encoding="utf-8")
    answer = stack_analyser.run(tmp_path)
    assert not answer["mentions"] and not answer["hostGaps"] and "canary" not in json.dumps(answer)
    hints = answer["hostHints"]
    assert {(h["tech"], h["host"], h["basis"], h["line"]) for h in hints} == {
        ("telegram", "api.telegram.org", "domain", 1)}
    matched = {h["path"] for h in hints}
    print("HOST-DYNAMIC", sorted(matched))
    assert matched == expected and len(hints) == len(matched)


def test_host_evidence_reaches_the_stack_without_claiming_a_configured_service(real_stack, tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "package.json").write_text('{"name":"worker"}', encoding="utf-8")
    (project / "settings.yaml").write_text('url: https://api.telegram.org/bot/credential', encoding="utf-8")
    (project / ".env").write_text('URL=https://api.telegram.org/not-read', encoding="utf-8")
    manifest = tmp_path / "output" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    pipeline.run(manifest, stop="find_modules", fast_scan=True)
    result = technologies.ensure(manifest)
    mention = next(e for e in result["mentioned"] if e["id"] == "telegram")
    (sign,) = mention["signs"]
    assert sign.pop("scan")  # the pre-map's digest of this scan: its value is not this test's
    assert sign == {"sign": "host", "strength": "mentioned", "value": "api.telegram.org", "path": "settings.yaml",
                    "line": 1, "source": f"stack-analyser@{stack_analyser.VERSION}"}
    assert "telegram" not in {e["id"] for e in result["technologies"]}
    assert not any("telegram" in unit["services"] for unit in result["units"])
    assert result["configured_services"] == []
    assert "credential" not in json.dumps(result) and "credential" not in technologies.path(manifest).read_text(encoding="utf-8")


def test_mercury_does_not_read_addresses_even_for_catalogue_hosts(real_stack, tmp_path):
    (tmp_path / "client.ts").write_text(
        'process.exit(92); const u = "https://api.telegram.org/a"; const v = `https://${TELEGRAM_HOST}/`;')
    payload = stack_analyser.run(tmp_path)
    assert not {"hostHints", "hostGaps", "mentions"}.intersection(payload)
    assert "api.telegram.org" not in json.dumps(payload)
    assert any("api.telegram.org" in tech.get("hosts", []) for tech in service_registry.load()["entries"])
