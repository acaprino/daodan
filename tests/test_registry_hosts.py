"""A cited endpoint is evidence of a mention, never sufficient to select a tool or to claim use."""
import json
from pathlib import Path

from daodan.core import service_registry, snapshot, stack_analyser, stack_recognition, technologies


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


def test_host_evidence_reaches_the_stack_without_claiming_a_configured_service(real_stack, tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "package.json").write_text('{"name":"worker"}', encoding="utf-8")
    (project / "settings.yaml").write_text('url: https://api.telegram.org/bot/credential', encoding="utf-8")
    (project / ".env").write_text('URL=https://api.telegram.org/not-read', encoding="utf-8")
    manifest = tmp_path / "output" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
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
