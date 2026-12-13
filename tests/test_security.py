"""Public feeds and two synthetic applications. No project code or live service is needed."""
import gzip
import io
import json
import os
import threading
import time
import zipfile

import pytest
from cryptography.exceptions import InvalidSignature

from daodan.security import catalog, cli, distribution, scan


def _record(eco, ident, name, *, events=None, versions=(), aliases=(), withdrawn=False):
    data = {"id": ident, "modified": "2026-01-02T00:00:00Z", "aliases": aliases,
            "affected": [{"package": {"ecosystem": catalog.ECOSYSTEMS[eco], "name": name},
                          "versions": versions, "ranges": ([{"type": "SEMVER" if eco != "pypi" else "ECOSYSTEM",
                                                              "events": events}] if events else [])}]}
    if withdrawn:
        data["withdrawn"] = data["modified"]
    return data


def _zip(*items):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as archive:
        for record in items:
            archive.writestr(record["id"] + ".json", json.dumps(record))
    return out.getvalue()


def _feeds():
    return {
        "pypi": _zip(_record("pypi", "GHSA-p", "Our.Lib", events=[{"introduced": "0"}, {"fixed": "1.10"}],
                             aliases=["CVE-2000-0001"]),
                     _record("pypi", "PYSEC-p", "our-lib", versions=["1.9"], aliases=["CVE-2000-0001"]),
                     _record("pypi", "OTHER-x", "our-lib", versions=["1.9"]),
                     _record("pypi", "GHSA-old", "our-lib", versions=["1.9"], withdrawn=True)),
        "crates": _zip(_record("crates", "RUSTSEC-test", "widget", events=[{"introduced": "0"}, {"fixed": "2.0.0"}])),
        "npm": _zip(_record("npm", "MAL-a", "@scope/example", versions=["2.1.0"])),
        "kev": json.dumps({"count": 1, "vulnerabilities": [
            {"cveID": "CVE-2000-0001", "dateAdded": "2025-01-01"}]}).encode(),
        "cycles": json.dumps({"total": 1, "result": [{"name": "example", "identifiers": [
            {"type": "purl", "id": "pkg:npm/%40scope/example"}], "releases": [
            {"name": "2", "latest": {"name": "2.1.1"}, "isEol": True, "eolFrom": "2025-01-02"}]}]}).encode(),
        "epss": gzip.compress(b"#model_version:vX\ncve,epss,percentile\nCVE-2000-0001,0.42,0.9\n"),
    }


def _update(path, data):
    def fetch(url, stream, etag):
        feed = next(key for key, address in catalog.FEEDS.items() if address == url)
        if feed not in data:
            assert etag
            return None
        stream.write(data[feed])
        stream.seek(0)
        return {"ETag": f'"{len(data[feed])}"'}

    return catalog.update(path, fetch=fetch)


@pytest.fixture
def local(tmp_path, monkeypatch):
    path = tmp_path / "cache/security.sqlite3"
    monkeypatch.setattr(catalog, "database", lambda: path)
    assert all(f["state"] == "ready" for f in _update(path, _feeds()).values())
    return path


def test_resolutions_and_installations_are_distinct_and_grouped_by_cve(local):
    stack = {"modules": [{"id": "backend", "libraries": [{"ecosystem": "pypi", "name": "other", "version": ">=1"}],
                          "resolved_libraries": [
                              {"ecosystem": "pypi", "name": "our_lib", "version": "1.9", "marker": "linux",
                               "path": "pyproject.toml", "direct": False},
                              {"ecosystem": "pypi", "name": "our_lib", "version": "1.10"},
                              {"ecosystem": "crates", "name": "widget", "version": "2.0.0-beta.1"},
                              {"ecosystem": "crates", "name": "widget", "version": "^2"}]}]}
    environment = {"packages": {"backend": {"our-lib": "1.9"}}, "source": "index"}
    result = scan.report(local, stack, {}, environment)
    assert result["checked"] == 3
    assert result["gaps"] == {"unresolved_version": 1, "declarations_without_resolution": 1}
    first, second = result["findings"]
    assert first["id"] == "CVE-2000-0001" and first["kev"][first["id"]] == "2025-01-01"
    assert first["epss"][first["id"]] == 0.42
    assert set(first["sources"]) == {"GHSA-p", "PYSEC-p"}
    assert first["sources"]["GHSA-p"]["fixed"] == ["1.10"]
    assert first["evidence"][0]["marker"] == "linux"
    assert [r["kind"] for r in first["evidence"]] == ["resolved", "installed"]
    assert second["id"] == "RUSTSEC-test"


@pytest.mark.parametrize("version,hit,fix", [("0.9.9", False, []), ("1.0.0", True, ["1.9.0"]),
                                              ("1.9.0", False, []), ("2.0.1", True, []),
                                              ("2.0.2", False, []), ("3.0.0", True, []), ("4.0.0", False, [])])
def test_osv_boundaries_and_disjoint_ranges(version, hit, fix):
    item = _record("npm", "GHSA-x", "a", events=[
        {"introduced": "1.0.0"}, {"fixed": "1.9.0"}, {"introduced": "2.0.0"}, {"last_affected": "2.0.1"},
        {"introduced": "3.0.0"}, {"limit": "4.0.0"}])["affected"][0]
    assert scan.affected("npm", version, item) == (hit, fix)


def test_failed_update_keeps_previous_edition_and_marks_age(local, monkeypatch):
    now = int(time.time())
    monkeypatch.setattr(time, "time", lambda: now + 90000)
    state = _update(local, {"npm": b"damaged", "crates": _zip()})
    assert state["npm"]["state"] == "stale" and state["crates"]["error"]
    assert state["pypi"]["state"] == "ready"
    with catalog.connect(local) as db:
        assert scan._lookup(db, "npm", "@scope/example")[0]["id"] == "MAL-a"
    assert _update(local, {})["npm"]["state"] == "ready"


def test_signed_sync_no_project_requests_and_no_rollback_or_tampering(local, tmp_path):
    key = distribution.signing_key(tmp_path / "secret")
    public = key.public_key().public_bytes_raw().hex()
    original = distribution.publish(local, key, {})
    client = tmp_path / "other/client.db"
    requested = []

    def fetch(url, stream):
        route = url.removeprefix("https://example.org")
        requested.append(route)
        tag, body = files[route]
        stream.write(body)
        stream.seek(0)
        return {"X-Daodan-Signature": tag}

    def sync():
        return distribution.sync(client, "https://example.org", public, fetch=fetch)

    files = dict(original)
    files["/v1/index.json"] = ("00" * 64, original["/v1/index.json"][1])
    with pytest.raises(InvalidSignature):
        sync()
    assert not client.exists()
    files = dict(original)
    files["/v1/npm.jsonl.gz"] = (None, b"tampered")
    with pytest.raises(ValueError, match="digest"):
        sync()
    with catalog.connect(client) as db:
        assert db.execute("SELECT COUNT(*) FROM records").fetchone()[0] == 0
    files = original
    assert sync()["npm"]["count"] == 1
    requested.clear()
    sync()
    assert requested == ["/v1/index.json"]
    with catalog.connect(client, write=True) as db, db:
        db.execute("UPDATE feeds SET checked=checked+10")
    with pytest.raises(ValueError, match="rollback"):
        sync()


def test_loopback_service_and_client(local, tmp_path):
    key = distribution.signing_key(tmp_path / "secret")
    with distribution.ThreadingHTTPServer(("127.0.0.1", 0), distribution.Handler) as server:
        server.files = distribution.publish(local, key, {})
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            target = tmp_path / "consumer/catalog.sqlite"
            feeds = distribution.sync(target, f"http://127.0.0.1:{server.server_port}",
                                      key.public_key().public_bytes_raw().hex())
            assert set(feeds) == set(catalog.FEEDS)
            with catalog.connect(target) as db:
                assert scan._lookup(db, "epss", "CVE-2000-0001") == [0.42]
        finally:
            server.shutdown()


@pytest.mark.parametrize("prefix", ["", "apps/shop/"])
@pytest.mark.security_integration
def test_offline_pipeline_and_cached_modules_recheck_the_feed(local, prefix, tmp_path, monkeypatch):
    from daodan.core import snapshot, pipeline
    project = tmp_path / "app"
    folder = project / prefix
    folder.mkdir(parents=True)
    (folder / "package.json").write_text(json.dumps({"name": "app", "dependencies": {"alias": "^2"}}))
    (folder / "package-lock.json").write_text(json.dumps({"lockfileVersion": 3, "packages": {
        "": {"version": "1.0.0"},
        "node_modules/alias": {"name": "@scope/example", "version": "2.1.0"},
        "node_modules/private": {"version": "1.2.3", "resolved": "https://user:token@private.example/x.tgz"},
        "node_modules/link": {"link": True, "resolved": "shared"},
    }}))
    manifest = tmp_path / "map/manifest.sqlite"
    snapshot.read_project(project, manifest)
    first = pipeline.run(manifest, stop="find_modules", fast_scan=True)["find_modules"]
    assert first["security"]["findings"] == 1
    path = manifest.with_name("security.json")
    data = json.loads(path.read_text())
    [finding] = data["findings"]
    [release] = data["releases"]
    assert release["eol"] and release["latest"] == "2.1.1" and release["newer"]
    assert finding["malware"] and finding["evidence"][0]["path"] == prefix + "package-lock.json"
    assert "private.example" not in path.read_text() and "token@" not in path.read_text()
    assert data["gaps"]["ignored_lock_entries"] == 1
    assert cli.main(["scan", str(manifest)]) == 1
    _update(local, {"npm": _zip(_record("npm", "MAL-b", "other", versions=["1.0.0"]))})
    again = pipeline.run(manifest, stop="find_modules", fast_scan=True)["find_modules"]
    assert again["action"] == "none" and again["security"]["findings"] == 0
    assert not json.loads(path.read_text())["findings"]


def test_catalog_failure_does_not_break_module_discovery(local, monkeypatch, tmp_path):
    def broken(*args, **kwargs):
        raise ValueError("damaged catalog")

    monkeypatch.setattr(scan, "report", broken)
    result = scan.run(tmp_path / "manifest.sqlite", {"modules": []}, {})
    assert result["state"] == "unavailable" and "damaged catalog" in result["reason"]


def test_explicit_cold_start_and_toolchain_release(tmp_path, local, monkeypatch):
    empty = tmp_path / "empty.sqlite"
    with catalog.connect(empty, write=True):
        pass
    with catalog.connect(local, write=True) as db, db:
        db.execute("INSERT INTO records VALUES (?,?,?)", ("cycles", "pkg:generic/python", json.dumps({
            "product": "python", "cycles": [{"cycle": "3.10", "latest": "3.10.8", "eol": False}]})))
    facts = {"toolchains": [{"tool": "python", "declared_in": ".python-version", "version": version}
                            for version in ("3.10.5", "3.10", ">=3.9", "3.1.0")]}
    [notice] = scan.report(local, {}, facts)["releases"]
    assert notice["version"] == "3.10.5"
    one = {"modules": [{"id": "test", "resolved_libraries": [
        {"ecosystem": "crates", "name": "a", "version": "1.0.0"}]}]}
    result = scan.report(empty, one, {})
    assert result["state"] == "partial" and result["gaps"]["missing_feed"] == 1
    monkeypatch.setattr(catalog, "database", lambda: tmp_path / "absent")
    assert scan.run(tmp_path / "manifest.sqlite", {}, {}) is None
    assert cli.main(["scan", str(tmp_path / "manifest.sqlite")]) == 2


@pytest.mark.skipif(os.environ.get("DAODAN_SECURITY_LIVE") != "1", reason="live public feeds")
@pytest.mark.security_integration
def test_live_public_feeds_and_signed_round_trip(tmp_path):
    source, client = tmp_path / "source.db", tmp_path / "client.db"
    current = catalog.update(source)
    print("Source refresh", json.dumps(current))
    assert all(s["state"] == "ready" and s["count"] > 0 for s in current.values())
    key = distribution.signing_key(tmp_path / "private.key")
    with distribution.ThreadingHTTPServer(("127.0.0.1", 0), distribution.Handler) as server:
        server.files = distribution.publish(source, key, {})
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            synced = distribution.sync(client, f"http://127.0.0.1:{server.server_port}",
                                       key.public_key().public_bytes_raw().hex())
            assert {k: v["count"] for k, v in current.items()} == {k: v["count"] for k, v in synced.items()}
        finally:
            server.shutdown()


def test_watch_reports_added_and_cleared_findings_once_even_when_checked_again(local, monkeypatch, capsys):
    versions = iter((1, 1, 0))

    def result(manifest):
        try:
            count = next(versions)
        except StopIteration:
            raise KeyboardInterrupt
        return {"state": "ready", "feeds": {"npm": {"state": "ready", "checked": time.time()}},
                "findings": [{"id": "MAL-a"}] * count}

    monkeypatch.setattr(scan, "snapshot", result)
    monkeypatch.setattr(time, "sleep", lambda _: None)
    assert cli.main(["scan", "manifest.sqlite", "--watch"]) == 0
    assert [len(json.loads(line)["findings"]) for line in capsys.readouterr().out.splitlines()] == [1, 0]


def test_two_sources_have_independent_refreshes_and_updates_see_consistent_snapshots(local):
    changed = {"npm": _zip(_record("npm", "MAL-new", "other", versions=["1.0.0"])), "kev": b"invalid"}
    with catalog.connect(local) as reader:
        assert scan._lookup(reader, "npm", "@scope/example")
        feeds = _update(local, changed)
        assert feeds["kev"]["state"] == "error" and feeds["npm"]["state"] == "ready"
        assert not scan._lookup(reader, "npm", "other")
        assert scan._lookup(reader, "npm", "@scope/example")
    with catalog.connect(local) as reader:
        assert scan._lookup(reader, "npm", "other") and not scan._lookup(reader, "npm", "@scope/example")
        assert scan._lookup(reader, "kev", "CVE-2000-0001")


@pytest.mark.security_integration
def test_bound_service_uses_active_project_and_offline_catalog(local, tmp_path):
    from daodan.core import mcp_service
    project = tmp_path / "workspace"
    folder = project / "src"
    folder.mkdir(parents=True)
    (folder / "main.py").write_text("value = 1\n")
    (folder / "package.json").write_text('{"name":"web"}')
    (folder / "package-lock.json").write_text(json.dumps({"lockfileVersion": 3, "packages": {
        "node_modules/@scope/example": {"version": "2.1.0"}}}))
    service = mcp_service.MapService(project)
    service.create_run("src", "example", engine=False)
    found = service.security("example")
    assert found["run_id"] == "example" and found["findings"][0]["id"] == "MAL-a"
    with pytest.raises(ValueError):
        service.security("../another")
