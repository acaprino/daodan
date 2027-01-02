"""Public feeds and two synthetic applications. No project code or live service is needed."""
import gzip
import hashlib
import http.client
import io
import json
import os
import sqlite3
import threading
import time
import zipfile

import pytest
from cryptography.exceptions import InvalidSignature

from daodan.security import catalog, cli, distribution, scan, service, sources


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


def _origins(eco, stated):
    return [{"ecosystem": eco, "path": path, "origins": rows} for path, rows in stated.items()]


# D09.1: one recorded selection, without a checkout, package manager or live feed.
@pytest.mark.parametrize("eco,name,affected,fixed,advisory,kind,manifest", [
    ("npm", "@scope/example", "2.1.0", "2.1.1", "MAL-a", "npm-package", "package.json"),
    ("pypi", "our_lib", "1.9", "1.10", "CVE-2000-0001", "python-project", "pyproject.toml"),
    ("crates", "widget", "1.9.9", "2.0.0", "RUSTSEC-test", "cargo-crate", "Cargo.toml"),
], ids=["npm", "pypi", "crates"])
@pytest.mark.parametrize("case", ["affected", "fixed", "no-catalog", "private"])
def test_minimum_product_recorded_selection(local, eco, name, affected, fixed, advisory, kind, manifest, case):
    selected = {"ecosystem": eco, "name": name, "version": fixed if case == "fixed" else affected,
                "path": manifest, "direct": True}
    stack = {"modules": [{"id": "app", "paths": ["."], "resolved_libraries": [selected]}]}
    unit = {"name": "app", "kind": kind, "root": ".", "manifest": manifest}
    facts = {"units": [unit]}
    if case == "private":
        # The only declared source is private. A coincident public name and release prove no identity.
        origins = ["https://packages.example.invalid"]
        facts["package_origins"] = _origins(eco, {".": {"*": origins[0]}})
        (unit if eco != "npm" else facts.setdefault("node_declarations", [{"root": "."}])[0])["registries"] = origins

    report = scan.report(None if case == "no-catalog" else local, stack, facts)
    component, = report["components"]
    assert component["evidence"][0]["path"] == manifest
    if case == "no-catalog":
        assert report["state"] == "unavailable" and not report["findings"]
        assert component["state"] == "missing_feed" and report["coverage"]["incomplete"] == 1
    elif case == "private":
        assert not report["findings"] and report["state"] != "ready" and report["checked"] == 0
        assert (component["state"], component["origin"]) == ("unsupported_source", origins[0])
        assert report["coverage"]["incomplete"] == 1
    else:
        assert component["state"] == "checked" and report["coverage"]["checked"] == 1
        assert [row["id"] for row in report["findings"]] == ([advisory] if case == "affected" else [])
        assert report["coverage"]["affected"] == int(case == "affected")


PRIVATE = "https://packages.example.invalid"


# D09.2, DR-D17: the module's own folder states where it takes the package from.
@pytest.mark.parametrize("eco,name,version,kind", [
    ("npm", "@scope/example", "2.1.0", "npm-package"), ("pypi", "our_lib", "1.9", "python-project"),
    ("crates", "widget", "1.9.9", "cargo-crate")], ids=["npm", "pypi", "crates"])
@pytest.mark.parametrize("order", [("web", "tool"), ("tool", "web")])
def test_one_release_from_two_sources_is_checked_only_where_it_is_the_public_one(local, eco, name, version, kind, order):
    stack = {"modules": [{"id": module, "resolved_libraries": [
        {"ecosystem": eco, "name": name, "version": version, "path": f"{module}/lock"}]} for module in order]}
    unit = {"kind": kind, "root": "tool", "registries": [PRIVATE]}
    report = scan.report(local, stack, {"units": [unit], "package_origins": _origins(eco, {"tool": {name: PRIVATE}})})
    public, private = sorted(report["components"], key=lambda row: "origin" in row)
    assert (public["state"], public["affected"], "origin" in public) == ("checked", True, False)
    assert (private["state"], private["origin"], "affected" in private) == ("unsupported_source", PRIVATE, False)
    assert [[site["module"] for site in row["evidence"]] for row in (public, private)] == [["web"], ["tool"]]
    [finding] = report["findings"]
    assert [site["module"] for site in finding["evidence"]] == ["web"]
    assert not any("tool" in json.dumps(row) for row in report["releases"])
    [gap] = [row for row in report["coverage_gaps"] if row["kind"] == "unsupported_source"]
    assert (gap["module"], gap["name"], gap["version"], gap["origin"]) == (
        "tool", catalog.key(eco, name), version, PRIVATE)
    assert report["state"] == "partial" and report["gaps"]["unsupported_source"] == 1
    assert (report["checked"], report["coverage"]["checked"], report["coverage"]["incomplete"]) == (1, 1, 1)


NPM = "https://registry.npmjs.org"


@pytest.mark.parametrize("stated,origin", [
    ({"web": {"other": PRIVATE}}, None),  # another package's
    ({"web": {"@scope/example": PRIVATE}}, PRIVATE),
    ({"web": {"@scope/": PRIVATE}}, PRIVATE),
    ({"web": {"@else/": PRIVATE}}, None),
    ({"web": {"*": PRIVATE}}, PRIVATE),
    ({"web": {"*": PRIVATE, "@scope/example": NPM}}, None),
    ({"web": {"@scope/example": "file:"}}, "file:"),
    ({".": {"*": PRIVATE}}, PRIVATE),  # the workspace's
    ({"web": {"*": PRIVATE, "@scope/": NPM}}, None),
    ({"web": {"*": PRIVATE, "@scope/example": "http://registry.npmjs.org"}}, None),
    ({".": {"*": PRIVATE}, "web": {"*": NPM}}, None),
    ({"tool": {"*": PRIVATE}}, None),  # a folder beside it
    ({".": {"@scope/example": PRIVATE}, "web": {"*": NPM}}, PRIVATE),  # the root's lock names it, the member's settings not
    ({".": {"@scope/": PRIVATE}, "web": {"*": NPM}}, PRIVATE),
    ({"web": {"*": PRIVATE, "==": NPM}}, None),  # the lock was made before the registry was set
    ({"web": {"*": PRIVATE, "==": NPM, "@scope/example": PRIVATE}}, PRIVATE),
    ({".": {"==": NPM}, "web": {"*": PRIVATE}}, PRIVATE),  # a folder that the lock above does not hold
    ({"web/package.json": {"*": PRIVATE}, "web": {"==": NPM}}, PRIVATE),  # the file itself
    ({".": {"@scope/": PRIVATE, "==": NPM}, "web": {"@scope/example": "?"}}, PRIVATE),  # npm's lockfile above was left behind
    ({".": {"==": NPM}, "web": {"@scope/example": "?"}}, None),
])
def test_the_nearest_place_that_states_a_source_decides(local, stated, origin):
    stack = {"modules": [{"id": "web", "resolved_libraries": [
        {"ecosystem": "npm", "name": "@scope/example", "version": "2.1.0", "path": "web/package.json"}]}]}
    report = scan.report(local, stack, {"package_origins": _origins("npm", stated)})
    [component] = report["components"]
    assert component.get("origin") == origin
    assert component["state"] == ("unsupported_source" if origin else "checked")
    assert len(report["findings"]) == (origin is None)


def test_the_scope_of_an_alias_does_not_say_where_the_package_it_names_comes_from(local):
    tree = {"root": ".", "observed_at": 1, "installed": [{"name": "@scope/example", "alias": "@acme/example",
                                                          "version": "2.1.0", "direct": True, "location": "x"}]}
    facts = {"node_installations": [tree], "package_origins": _origins("npm", {".": {"@acme/": PRIVATE}})}
    [component] = scan.report(local, {"modules": []}, facts)["components"]
    assert component["state"] == "checked"


def test_each_member_of_a_shared_lock_states_its_own_origins(local):
    graph = {"ecosystem": "crates", "path": "Cargo.lock", "nodes": [
        {"name": root, "version": "1", "manifest": f"{root}/Cargo.toml", "dependencies": [{"to": 2}]}
        for root in ("app", "core")] + [{"name": "widget", "version": "1.9.9", "dependencies": []}]}
    facts = {"package_graphs": [graph], "package_origins": _origins("crates", {"core": {"widget": PRIVATE}})}
    rows = scan.report(local, {"modules": []}, facts)["components"]
    assert {site["declared_in"]: row["state"] for row in rows for site in row["evidence"]} == {
        "app/Cargo.toml": "checked", "core/Cargo.toml": "unsupported_source"}


PYPI = "https://pypi.org"


@pytest.mark.parametrize("stated,private", [
    # A lock, beside a requirements file with its own index: what no file selects by name is the lock's.
    ({".": {"==": PYPI}, "requirements.txt": {"*": PRIVATE}}, {"our-lib"}),
    ({".": {"*": PRIVATE}, "requirements.txt": {"*": PYPI}}, {"six", "loose"}),
    ({"svc": {"*": PRIVATE}}, {"our-lib", "six", "loose"}),  # a project that the environment of the folder above installs
    ({"svc": {"six": PRIVATE}}, {"six"}),  # its lock names a package that the root declares too
    ({"docs/requirements.txt": {"*": PRIVATE}}, set()),  # a file that the environment does not install
    ({".": {"*": PRIVATE, "==": PYPI}, "svc": {"our-lib": "?"}}, set()),  # the settings above are of another manager
])
def test_an_installed_python_package_comes_from_where_the_file_that_selects_it_takes_it(local, stated, private):
    selecting = "svc/pyproject.toml" if "svc" in stated else "requirements.txt"
    facts = {"units": [{"kind": "python-project", "root": "."}], "package_origins": _origins("pypi", stated),
             "packages": [{"ecosystem": "pypi", "name": "our-lib", "version": "==1.9", "declared_in": selecting},
                          {"ecosystem": "pypi", "name": "six", "version": "==1.0", "declared_in": "pyproject.toml"}]}
    locked = {"id": "svc", "resolved_libraries": [{"ecosystem": "pypi", "name": "six", "version": "1.0",
                                                   "path": "svc/poetry.lock", "declared_in": "svc/pyproject.toml"}]}
    environment = {"source": "index", "packages": {".": {"our-lib": "1.9", "six": "1.0", "loose": "1.0"}}}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("daodan.core.technologies.python_environments", lambda _: {selecting: ".", "pyproject.toml": "."})
        report = scan.report(local, {"modules": [locked] if "svc" in stated else []}, facts, environment)
    assert {row["name"] for row in report["components"] if row["state"] == "unsupported_source"} == private
    assert bool(report["findings"]) == ("our-lib" not in private)


def test_several_files_select_an_installed_or_an_imported_python_package(local):
    """`docs/requirements.txt` selects it too and is not installed. `requirements.txt` takes it from its own index: the
    lock's word, which the resolution declared in `pyproject.toml` has, comes first."""
    facts = {"units": [{"kind": "python-project", "root": "."}],
             "packages": [{"ecosystem": "pypi", "name": "our-lib", "version": "==1.9", "declared_in": path}
                          for path in ("requirements.txt", "docs/requirements.txt")],
             "package_origins": _origins("pypi", {
                 ".": {"==": PYPI}, "requirements.txt": {"*": PRIVATE}, "docs/requirements.txt": {"*": PRIVATE}})}
    locked = {"id": ".", "resolved_libraries": [{"ecosystem": "pypi", "name": "our-lib", "version": "1.9",
                                                 "path": "poetry.lock", "declared_in": "pyproject.toml"}]}
    environment = {"source": "index", "packages": {".": {"our-lib": "1.9"}}}
    imports = [{"manager": "pip", "package": "our-lib", "version": "1.9", "path": path, "source": "scip-python",
                "language": "python"} for path in ("app.py", "docs/conf.py")]

    def origins(files, modules=(locked,)):
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr("daodan.core.technologies.python_environments", lambda _: dict.fromkeys(files, "."))
            rows = scan.report(local, {"modules": modules}, facts, environment, references=imports)["components"]
        return {site.get("path") or site["kind"]: row.get("origin") for row in rows for site in row["evidence"]
                if site["kind"] in ("installed", "referenced")}

    assert origins(["pyproject.toml", "requirements.txt"]) == {"installed": None, "app.py": None, "docs/conf.py": PRIVATE}
    assert origins(["requirements.txt"])["installed"] == PRIVATE
    facts["package_origins"].pop(1)
    assert origins(["requirements.txt"], ())["installed"] is None  # not from the index of `docs/requirements.txt`


def test_a_python_environment_changes_no_other_origin_and_one_of_several_is_always_the_same(local):
    """`src/lib.rs` belongs to the crate of `native`, beside a Python project. Its requirements files have an index each."""
    files = [f"requirements-{letter}.txt" for letter in "hgfedcba"]
    facts = {"units": [{"kind": "python-project", "root": "."}],
             "packages": [{"ecosystem": "crates", "name": "widget", "version": "1.9.9", "declared_in": "native/Cargo.toml"},
                          *({"ecosystem": "pypi", "name": "our-lib", "version": "==1.9", "declared_in": f} for f in files)],
             "package_origins": [*_origins("crates", {"native": {"widget": PRIVATE}}),
                                 *_origins("pypi", {f: {"*": f"https://{f[13]}.example"} for f in files})]}
    reference = {"manager": "cargo", "package": "widget", "version": "1.9.9", "path": "src/lib.rs", "source": "rust-analyzer",
                 "language": "rust"}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("daodan.core.technologies.python_environments", lambda _: dict.fromkeys(files, "."))
        report = scan.report(local, {"modules": []}, facts, {"source": "index", "packages": {".": {"our-lib": "1.9"}}},
                             references=[reference])
    seen = {site["kind"]: row.get("origin") for row in report["components"] for site in row["evidence"]
            if site["kind"] != "declared"}
    assert seen == {"referenced": PRIVATE, "installed": "https://a.example"}


def test_a_request_or_a_tag_for_another_registry_gets_no_public_candidate(local):
    request = {"ecosystem": "npm", "name": "pretty", "package_name": "@scope/example"}
    tree = {"root": "web", "observed_at": 1, "installed": [
        {"name": "@scope/example", "alias": "pretty", "version": "2.1.0", "tag": "latest", "direct": True,
         "location": "web/node_modules/pretty"}]}
    facts = {"packages": [{**request, "version": "^2", "declared_in": "api/package.json"}],
             "package_origins": _origins("npm", {root: {"pretty": PRIVATE} for root in ("api", "web")}),
             "node_installations": [tree]}
    report = scan.report(local, {"modules": []}, facts)
    assert not (report["findings"] or report["unresolved"] or report["tags"] or report["releases"])
    assert [(row["state"], row["origin"]) for row in report["components"]] == [("unsupported_source", PRIVATE)] * 2
    facts["package_origins"] = []
    report = scan.report(local, {"modules": []}, facts)
    assert report["findings"] and report["unresolved"][0]["candidates"] and report["tags"]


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


def test_osv_single_version_inclusive_range_matches_exact_version():
    item = _record("npm", "GHSA-single", "a", events=[
        {"introduced": "1.2.3"}, {"last_affected": "1.2.3"}])["affected"][0]
    assert scan.affected("npm", "1.2.3", item) == (True, [])
    assert scan.affected("npm", "1.2.2", item) == (False, [])
    assert scan.affected("npm", "1.2.4", item) == (False, [])


@pytest.mark.parametrize("version,hit,fix", [("0.23.0", False, []), ("0.23.12", False, []), ("0.23.13", True, ["0.23.18"]),
                                              ("0.23.17", True, ["0.23.18"]), ("0.23.18", False, []), ("0.23.34", False, [])])
def test_osv_range_that_one_release_introduces_and_fixes_is_empty(version, hit, fix):
    """RUSTSEC-2024-0399, rustls: OSV reads the events in order, and the fix of a series that it has just opened closes it."""
    item = _record("crates", "RUSTSEC-empty", "a", events=[
        {"introduced": "0.23.0"}, {"fixed": "0.23.0"}, {"introduced": "0.23.13"}, {"fixed": "0.23.18"}])["affected"][0]
    assert scan.affected("crates", version, item) == (hit, fix)


@pytest.mark.parametrize("version,hit,fix", [("1.6.3", True, ["1.6.4"]), ("1.6.5", False, []), ("1.7.2", True, ["1.7.4"]),
                                              ("1.8.0", False, [])])
def test_osv_event_said_twice_counts_once(version, hit, fix):
    series = [{"introduced": "1.6.0"}, {"fixed": "1.6.4"}]
    item = _record("npm", "GHSA-twice", "a", events=[
        *series, {"introduced": "1.7.0"}, {"fixed": "1.7.4"}, *series])["affected"][0]
    assert scan.affected("npm", version, item) == (hit, fix)


def test_osv_adjacent_ranges_stay_joined_in_any_order():
    item = _record("npm", "GHSA-joined", "a", events=[
        {"introduced": "2.0.0"}, {"fixed": "3.0.0"}, {"introduced": "1.0.0"}, {"fixed": "2.0.0"}])["affected"][0]
    found = {version: scan.affected("npm", version, item)[0] for version in ("1.5.0", "2.0.0", "2.5.0", "3.0.0")}
    assert found == {"1.5.0": True, "2.0.0": True, "2.5.0": True, "3.0.0": False}


@pytest.mark.parametrize("events", [
    [{"fixed": "1.0.0"}],
    [{"fixed": "1.0.0"}, {"introduced": "1.0.0"}],  # its order says affected from 1.0.0, and never fixed
    [{"introduced": "2.0.0"}, {"fixed": "1.0.0"}],  # GHSA-4627-w373-375v
    [{"introduced": "0"}, {"last_affected": "1.0.0"}, {"last_affected": "1.1.0"}],
    [{"last_affected": "1.0.0"}, {"fixed": "1.0.0"}]])
def test_osv_events_that_contradict_each_other_stay_uncomparable(events):
    item = _record("npm", "GHSA-odd", "a", events=events)["affected"][0]
    with pytest.raises(ValueError, match="uncomparable"):
        scan.affected("npm", "3.0.0", item)


def test_osv_feed_skips_record_without_affected_field():
    raw = io.BytesIO(_zip(
        {"id": "GHSA-no-affected", "modified": "2026-01-01T00:00:00Z"},
        {"id": "GHSA-no-pkg", "modified": "2026-01-01T00:00:00Z", "affected": [{}]},
    ))
    assert list(sources.rows(raw, "npm")) == []


def test_failed_update_keeps_previous_edition_and_marks_age(local, monkeypatch):
    now = int(time.time())
    monkeypatch.setattr(time, "time", lambda: now + 90000)
    state = _update(local, {"npm": b"damaged", "crates": _zip()})
    assert state["npm"]["state"] == "stale" and state["crates"]["error"]
    assert state["pypi"]["state"] == "ready"
    with catalog.connect(local) as db:
        assert scan.lookup(db, "npm", "@scope/example")[0]["id"] == "MAL-a"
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
    with service.Publisher(0) as server:
        server.files = distribution.publish(local, key, {})
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            target = tmp_path / "consumer/catalog.sqlite"
            feeds = distribution.sync(target, f"http://127.0.0.1:{server.server_port}",
                                      key.public_key().public_bytes_raw().hex())
            assert set(feeds) == set(catalog.FEEDS)
            with catalog.connect(target) as db:
                assert scan.lookup(db, "epss", "CVE-2000-0001") == [0.42]
        finally:
            server.shutdown()


@pytest.mark.parametrize("prefix", ["", "apps/shop/"])
@pytest.mark.security_integration
def test_offline_pipeline_and_cached_modules_recheck_the_feed(local, prefix, tmp_path, monkeypatch):
    from daodan.core import snapshot, pipeline
    project = tmp_path / "app"
    folder = project / prefix
    folder.mkdir(parents=True)
    marker = tmp_path / "executed"
    (folder / "offline.py").write_text(f"from pathlib import Path\nPath({str(marker)!r}).touch()\n")
    (folder / "package.json").write_text(json.dumps({"name": "app", "dependencies": {"alias": "^2"}}))
    (folder / "package-lock.json").write_text(json.dumps({"lockfileVersion": 3, "packages": {
        "": {"version": "1.0.0"},
        "node_modules/alias": {"name": "@scope/example", "version": "2.1.0"},
        "node_modules/private": {"version": "1.2.3", "resolved": "https://user:token@private.example/x.tgz"},
        "node_modules/link": {"link": True, "resolved": "shared"},
    }}))
    manifest = tmp_path / "map/manifest.sqlite"
    snapshot.read_project(project, manifest)
    first = pipeline.run(manifest, discovery_only=True, fast_scan=True)
    assert list(first) == ["recognize_stack", "find_modules", "find_entry_points", "check_dependencies"]
    assert "security" not in first["find_modules"]
    assert first["check_dependencies"]["findings"] == 1
    assert first["check_dependencies"]["alerts"][0]["scope"] == ["runtime"]
    path = manifest.with_name("security.json")
    data = json.loads(path.read_text())
    [finding] = data["findings"]
    [release] = data["releases"]
    assert release["eol"] and release["latest"] == "2.1.1" and release["newer"]
    assert finding["malware"] and finding["evidence"][0]["path"] == prefix + "package-lock.json"
    assert "token" not in path.read_text() and "x.tgz" not in path.read_text()
    [private] = [row for row in data["coverage_gaps"] if row["kind"] == "unsupported_source"]
    assert (private["name"], private["version"], private["origin"]) == ("private", "1.2.3", "https://private.example")
    assert cli.main(["scan", str(manifest)]) == 1
    _update(local, {"npm": _zip(_record("npm", "MAL-b", "other", versions=["1.0.0"]))})
    again = pipeline.run(manifest, discovery_only=True, fast_scan=True)
    assert again["find_modules"]["action"] == "none" and again["check_dependencies"]["findings"] == 0
    assert not json.loads(path.read_text())["findings"]
    from daodan.core import flows
    monkeypatch.setattr(flows, "cached_links", lambda *args: pytest.fail("must not build missing links"))
    manifest.with_name("engine-edges.sqlite").touch()
    manifest.with_name("flow-links.json").write_text("{}")
    result = scan.snapshot(manifest)
    assert result["state"] == "partial" and result["gaps"]["installed_evidence_unavailable"] == 1
    assert manifest.with_name("flow-links.json").read_text() == "{}"
    assert not marker.exists()
    with catalog.connect(local, write=True) as db, db:
        db.execute("DELETE FROM records WHERE feed='npm'")
    assert cli.main(["scan", str(manifest)]) == 2
    broken = tmp_path / "broken.db"
    broken.write_bytes(b"damaged")
    monkeypatch.setattr(catalog, "database", lambda: broken)
    assert scan.snapshot(manifest)["state"] == "unavailable"
    assert cli.main(["scan", str(manifest)]) == 2


def test_catalog_failure_does_not_break_module_discovery(local, monkeypatch, tmp_path):
    def broken(*args, **kwargs):
        raise ValueError("damaged catalog")

    monkeypatch.setattr(catalog, "database", broken)
    result = scan.run(tmp_path / "manifest.sqlite")
    assert result["state"] == "unavailable" and "damaged catalog" in result["reason"]


def test_explicit_cold_start_and_toolchain_release(tmp_path, local, monkeypatch):
    empty = tmp_path / "empty.sqlite"
    with catalog.connect(empty, write=True):
        pass
    with catalog.connect(local, write=True) as db, db:
        db.execute("UPDATE feeds SET count=count+1 WHERE feed='cycles'")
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
    assert scan.run(tmp_path / "manifest.sqlite")["state"] == "unavailable"
    assert cli.main(["scan", str(tmp_path / "manifest.sqlite")]) == 2


@pytest.mark.skipif(os.environ.get("DAODAN_SECURITY_LIVE") != "1", reason="live public feeds")
@pytest.mark.security_integration
def test_live_public_feeds_and_signed_round_trip(tmp_path):
    source, client = tmp_path / "source.db", tmp_path / "client.db"
    current = catalog.update(source)
    print("Source refresh", json.dumps(current))
    assert all(s["state"] == "ready" and s["count"] > 0 for s in current.values())
    key = distribution.signing_key(tmp_path / "private.key")
    with service.Publisher(0) as server:
        server.refresh(source, key, cached=True)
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
        assert scan.lookup(reader, "npm", "@scope/example")
        feeds = _update(local, changed)
        assert feeds["kev"]["state"] == "error" and feeds["npm"]["state"] == "ready"
        assert not scan.lookup(reader, "npm", "other")
        assert scan.lookup(reader, "npm", "@scope/example")
    with catalog.connect(local) as reader:
        assert scan.lookup(reader, "npm", "other") and not scan.lookup(reader, "npm", "@scope/example")
        assert scan.lookup(reader, "kev", "CVE-2000-0001")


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


def test_the_app_the_cli_and_the_mcp_server_give_one_report_with_every_excluded_component(local, tmp_path, capsys, monkeypatch):
    """D09.2: one inventory and one catalogue, asked from the three surfaces."""
    import importlib.util
    from daodan.core import app, mcp_service
    from test_codebase_map_reactive_server import _load_mcp_server, _run_mcp_check  # a stub of `mcp` without it
    project = tmp_path / "workspace"
    files = {
        "src/main.py": "value = 1\n",
        "src/web/package.json": json.dumps({"name": "web", "dependencies": {"@scope/example": "2.1.0"}}),
        "src/web/package-lock.json": json.dumps({"lockfileVersion": 3, "packages": {"node_modules/@scope/example": {
            "version": "2.1.0", "resolved": "https://registry.npmjs.org/@scope/example/-/example-2.1.0.tgz"}}}),
        "src/tool/package.json": json.dumps({"name": "tool", "dependencies": {"@scope/example": "2.1.0"}}),
        "src/tool/.yarnrc.yml": f"npmScopes:\n  scope:\n    npmRegistryServer: {PRIVATE}\n",
        "src/compose.yaml": "services:\n  cache:\n    image: redis:7.2\n",
    }
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    service = mcp_service.MapService(project)
    service.create_run("src", "one", engine=False)
    monkeypatch.setattr(app.engines, "recalled", lambda *_: {})  # it reads the person's own deposit of secrets
    launcher = app.App(tmp_path / "app", environment={})
    launcher.service, launcher.context = service, {"run_id": "one"}
    report = json.loads(json.dumps(launcher.security({})))
    assert cli.main(["scan", str(service.root / "runs/one/snapshot/manifest.sqlite")]) == 1
    assert {"run_id": "one", **json.loads(capsys.readouterr().out)} == report

    async def check():
        server, call = _load_mcp_server().create_server(project), ("codebase_map_security", {"run_id": "one"})
        if importlib.util.find_spec("mcp") is None:
            answer = await server.call_tool(*call)
        else:
            from mcp import Client
            async with Client(server) as client:
                answer = json.loads((await client.call_tool(*call)).content[0].text)
        assert json.loads(json.dumps(answer)) == report

    _run_mcp_check(check())
    assert {(row["name"], row.get("origin")): row["state"] for row in report["components"]} == {
        ("@scope/example", None): "checked", ("@scope/example", PRIVATE): "unsupported_source",
        ("redis", None): "unsupported_ecosystem"}
    assert report["findings"][0]["id"] == "MAL-a"
    assert {row["kind"] for row in report["coverage_gaps"]} >= {"unsupported_source", "unsupported_ecosystem"}


def _mirror(client, key, files, *, inspect=None):
    """Serve a synthetic signed edition, optionally observing the database during the transfer."""
    def fetch(url, stream):
        route = url.removeprefix("https://mirror.example.org")
        if inspect:
            inspect(route)
        tag, body = files[route]
        stream.write(body)
        stream.seek(0)
        return {distribution.SIGNATURE: tag}

    return distribution.sync(client, "https://mirror.example.org", key.public_key().public_bytes_raw().hex(),
                             fetch=fetch)


def _resign(key, files, index):
    body = json.dumps(index).encode()
    files[distribution.INDEX] = key.sign(body).hex(), body


@pytest.mark.parametrize("change", ["expired", "future", "regression", "count", "hash", "flag", "unknown"])
def test_signed_but_invalid_manifest_never_starts_a_transfer(local, tmp_path, change):
    key = distribution.signing_key(tmp_path / "secret")
    files = distribution.publish(local, key, {})
    index = json.loads(files[distribution.INDEX][1])
    row = index["feeds"]["npm"]
    if change == "expired":
        index["issued"] -= catalog.STALE + 1
    elif change == "future":
        index["issued"] += 600
    elif change == "regression":
        row["updated"] = row["checked"] + 1
    elif change == "count":
        row["count"] = True
    elif change == "hash":
        row["sha256"] = "z" * 64
    elif change == "flag":
        row["failed"] = 1
    else:
        index["feeds"]["other"] = row
    _resign(key, files, index)
    requested = []
    client = tmp_path / "client.db"
    with pytest.raises(ValueError):
        _mirror(client, key, files, inspect=requested.append)
    assert requested == [distribution.INDEX] and not client.exists()


def test_no_sql_lock_during_transfers_and_signer_pinning_survives_restart(local, tmp_path):
    key = distribution.signing_key(tmp_path / "secret")
    client = tmp_path / "replica/cache.db"
    original = distribution.publish(local, key, {})
    checked = []

    def inspect(route):
        if route != distribution.INDEX:
            db = sqlite3.connect(client, timeout=0)
            try:
                db.execute("BEGIN IMMEDIATE")
                db.rollback()
                checked.append(route)
            finally:
                db.close()

    _mirror(client, key, original, inspect=inspect)
    assert len(checked) == len(catalog.FEEDS)
    newer = dict(original)
    index = json.loads(original[distribution.INDEX][1])
    index["issued"] += 1
    _resign(key, newer, index)
    _mirror(client, distribution.signing_key(tmp_path / "secret"), newer)
    with pytest.raises(ValueError, match="rollback"):
        _mirror(client, key, original)
    replacement = distribution.signing_key(tmp_path / "second")
    with pytest.raises(ValueError, match="key changed"):
        _mirror(client, replacement, distribution.publish(local, replacement, {}))
    with pytest.raises(ValueError, match="signed mirror"):
        _update(client, {})
    with pytest.raises(ValueError, match="publish"):
        distribution.publish(client, key, {})


@pytest.mark.parametrize("bad_row", [["CVE-2000-0001", 1.5], ["CVE-2000-0001"], {"name": "CVE-2000-0001"}])
def test_bad_row_rolls_back_every_source_even_after_valid_hashes(local, tmp_path, bad_row):
    key = distribution.signing_key(tmp_path / "secret")
    client = tmp_path / "client.db"
    files = distribution.publish(local, key, {})
    _mirror(client, key, files)
    index = json.loads(files[distribution.INDEX][1])
    for name, row in [("kev", ["CVE-2000-0001", "2026-03-10"]), ("epss", bad_row)]:
        body = gzip.compress(json.dumps(row).encode())
        files[distribution.resource(name)] = None, body
        index["feeds"][name]["sha256"] = hashlib.sha256(body).hexdigest()
    index["feeds"] = {name: index["feeds"][name] for name in ("kev", "epss")}
    _resign(key, files, index)
    with pytest.raises(ValueError, match="invalid"):
        _mirror(client, key, files)
    with catalog.connect(client) as db:
        assert scan.lookup(db, "kev", "CVE-2000-0001") == ["2025-01-01"]
        assert scan.lookup(db, "epss", "CVE-2000-0001") == [0.42]
        assert all(r["state"] == "ready" for r in catalog.status(db).values())


def test_verify_repair_and_partial_mirror(local, tmp_path, capsys):
    key = distribution.signing_key(tmp_path / "secret")
    files = distribution.publish(local, key, {})
    client = tmp_path / "client.db"
    _mirror(client, key, files)
    with catalog.connect(client, write=True) as db, db:
        db.execute("DELETE FROM records WHERE feed='kev'")
    with pytest.raises(ValueError, match="incomplete"):
        catalog.verify(client)
    requested = []
    _mirror(client, key, files, inspect=requested.append)
    assert requested == [distribution.INDEX, distribution.resource("kev")]
    assert catalog.verify(client)["kev"]["count"] == 1
    index = json.loads(files[distribution.INDEX][1])
    del index["feeds"]["kev"]
    _resign(key, files, index)
    assert _mirror(client, key, files)["kev"]["state"] == "error"
    with catalog.connect(client) as db:
        assert scan.lookup(db, "kev", "CVE-2000-0001") == ["2025-01-01"]
    assert cli.main(["verify"]) == 0
    assert json.loads(capsys.readouterr().out)["feeds"]["npm"]["count"] == 1
    with catalog.connect(local, write=True) as db, db:
        db.execute("DELETE FROM records WHERE feed='npm'")
    assert cli.main(["verify"]) == 2
    assert "incomplete" in capsys.readouterr().err
    assert _update(local, {})["npm"]["state"] == "error"
    assert _update(local, _feeds())["npm"]["state"] == "ready"


def test_overlapping_cycles_are_refused_and_writer_is_released(local):
    from daodan.core.confinement import ProjectBusy
    with catalog.writer(local):
        with pytest.raises(ProjectBusy):
            _update(local, {})
    assert _update(local, {})["npm"]["state"] == "ready"


def test_publisher_readiness_last_good_and_recovery(local, tmp_path, monkeypatch):
    key = distribution.signing_key(tmp_path / "secret")
    with service.Publisher(0) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()

        def request(route, method="GET"):
            conn = http.client.HTTPConnection(*server.server_address, timeout=3)
            try:
                conn.request(method, route)
                response = conn.getresponse()
                return response.status, response.read()
            finally:
                conn.close()

        try:
            assert request("/healthz")[0] == 200 and request("/readyz")[0] == 503
            assert request(distribution.INDEX)[0] == 503 and request("/signing.key")[0] == 404
            server.refresh(local, key, cached=True)
            original = request(distribution.INDEX)
            assert request("/readyz")[0] == 200 and request(distribution.INDEX, "HEAD") == (200, b"")
            with pytest.raises(sqlite3.Error):
                server.refresh(tmp_path / "missing.db", key, cached=True)
            assert request("/readyz")[0] == 503 and request(distribution.INDEX) == original
            server.refresh(local, key, cached=True)
            assert request("/readyz")[0] == 200
            now = time.time()
            monkeypatch.setattr(time, "time", lambda: now + catalog.STALE + 1)
            code, data = request("/readyz")
            assert code == 503 and set(json.loads(data)["feeds"].values()) == {"stale"}
        finally:
            server.shutdown()


def test_unattended_update_retries_after_failure_and_stops_cleanly(local, monkeypatch, capsys):
    results = iter([OSError("disk unavailable"), catalog.verify(local)])

    def refresh(path):
        result = next(results, None)
        if result is None:
            raise KeyboardInterrupt
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr(catalog, "update", refresh)
    monkeypatch.setattr(time, "sleep", lambda _: None)
    assert cli.main(["update", "--watch"]) == 0
    output = capsys.readouterr()
    assert json.loads(output.err)["error"] == "OSError"
    assert json.loads(output.out)["feeds"]["crates"]["state"] == "ready"


def test_catalog_isolation(tmp_path, monkeypatch):
    monkeypatch.setenv("DAODAN_SECURITY_DIR", "relative")
    with pytest.raises(ValueError, match="absolute"):
        catalog.database()
    monkeypatch.setenv("DAODAN_SECURITY_DIR", str(tmp_path))
    assert catalog.database().parent == tmp_path


def test_bridge_aliases_normalized_python_versions_and_incomparable_bounds(local):
    _update(local, {"pypi": _zip(
        _record("pypi", "PYSEC-x", "our-lib", versions=["1.9.0"], aliases=["GHSA-a"]),
        _record("pypi", "GHSA-a", "Our.Lib", versions=["1.9"], aliases=["CVE-2000-0001"]),
        _record("pypi", "GHSA-other", "our-lib", events=[{"introduced": "unreadable"}]))})
    stack = {"modules": [{"id": "test", "resolved_libraries": [
        {"ecosystem": "pypi", "name": "our_lib", "version": "1.9"}]}]}
    data = scan.report(local, stack, {})
    [finding] = data["findings"]
    assert set(finding["sources"]) == {"PYSEC-x", "GHSA-a"}
    assert finding["id"] == "CVE-2000-0001" and finding["epss"][finding["id"]] == 0.42
    assert data["state"] == "partial" and data["gaps"]["uncomparable_advisories"] == 1
    assert scan.affected("npm", "1.0.0+build", {"versions": ["1.0.0"], "ranges": []}) == (False, [])


def test_lib_ciao_only_selected_versions_are_findings(local):
    _update(local, {"npm": _zip(_record("npm", "MAL-ciao", "lib-ciao", versions=["20.1.7"]),
                                 _record("npm", "GHSA-old", "lib-ciao", events=[
                                     {"introduced": "19.0.0"}, {"fixed": "20.0.0"}]))})
    def declared(spec):
        return {"ecosystem": "npm", "name": "lib-ciao", "version": spec, "path": "package.json"}

    stack = {"modules": [{"id": "test", "libraries": [declared("^20.1.0")]}]}
    data = scan.report(local, stack, {})
    assert data["state"] == "partial" and not data["findings"] and data["checked"] == 0
    [uncertain] = data["unresolved"]
    assert uncertain["candidates"] == [{"id": "MAL-ciao", "malware": True, "version": "20.1.7"}]
    for request, reason in [("20.1.7", "possible_match"), ("19.x", "possible_match"), ("20.1.8", "not_resolved"),
                            ("latest", "unsupported_version"), (None, "missing_version")]:
        stack["modules"][0]["libraries"] = [declared(request)]
        assert scan.report(local, stack, {})["unresolved"][0]["reason"] == reason
    stack["modules"][0]["libraries"] = [declared("^20.1.0")]
    for version, count in [("20.1.7", 1), ("20.1.8", 0)]:
        facts = {"node_declarations": [{"locked": [{"name": "lib-ciao", "version": version,
                  "location": "node_modules/lib-ciao", "path": "package-lock.json"}]}]}
        result = scan.report(local, stack, facts)
        assert not result["unresolved"] and result["checked"] == 1 and len(result["findings"]) == count


def test_a_tool_that_mise_installs_is_checked_and_no_module_depends_on_it(local, tmp_path):
    """mise puts each tool in a folder of its own: what the module asks for, or has installed, is another copy. The release
    that `mise.toml` writes meets the advisories. `latest` names none."""
    from daodan.core import technologies
    from daodan.core.premap import mercury_manifests, npm_lock
    from test_security_sources import record as scanned
    _update(local, {"npm": _zip(_record("npm", "MAL-ciao", "lib-ciao", versions=["20.1.7"]))})
    manifest, facts = scanned(tmp_path / "shop", {
        "package.json": {"name": "shop", "devDependencies": {"lib-ciao": "19.0.0"}},
        "mise.toml": '[tools]\n"npm:lib-ciao" = "20.1.7"\n"npm:shop-docs" = "latest"\n"pypi:shop-scan" = "1"\n',
    }, (npm_lock, mercury_manifests))
    unit = {"id": "shop", "name": "shop", "kind": "npm-package", "provenance": "build", "paths": ["."],
            "manifests": ["package.json"], "files": ["package.json", "mise.toml"]}
    stack = technologies.derive(manifest, {"entries": []}, facts, recognized={
        "found": [], "ran": ["stack-analyser"], "inputs_digest": "stack", "gaps": [], "checkers": []},
        inputs=("digest", str(tmp_path / "shop/project"), {}, {"modules": [unit]}))
    [module] = stack["units"]
    assert [(row["name"], row["version"], row["path"]) for row in module["libraries"]] == [
        ("lib-ciao", "19.0.0", "package.json")]
    report = scan.report(local, stack, facts, {"source": "indexer", "packages": {".": {"shop-scan": "1.4.0"}}})
    tools = {row["name"]: (row["reason"], row["requirement"] if "requirement" in row else None, row["candidates"])
             for row in report["unresolved"] if row["evidence"]["path"] == "mise.toml"}
    assert tools == {
        "lib-ciao": ("possible_match", "20.1.7", [{"id": "MAL-ciao", "malware": True, "version": "20.1.7"}]),
        "shop-docs": ("unsupported_version", None, []), "shop-scan": ("not_resolved", "1.*", [])}
    assert {row["name"]: row["scope"] for row in report["components"] if row["evidence"][0].get("path") == "mise.toml"} == {
        "lib-ciao": ["dev"], "shop-docs": ["dev"], "shop-scan": ["dev"]}


def test_cli_publishes_last_edition_during_an_outage(local, tmp_path, monkeypatch):
    from daodan.security import runtime
    events, errors = [], []

    def interrupted(path):
        raise OSError("offline")

    def first_pause(seconds):
        boot = events[0]
        feeds = distribution.sync(tmp_path / "consumer/data.db", boot["url"], boot["public_key"])
        assert feeds["npm"]["state"] == "ready"
        raise KeyboardInterrupt

    monkeypatch.setattr(catalog, "update", interrupted)
    monkeypatch.setattr(runtime, "emit", events.append)
    monkeypatch.setattr(runtime, "failure", errors.append)
    monkeypatch.setattr(time, "sleep", first_pause)
    assert cli.main(["serve", "--port", "0"]) == 0
    assert len(errors) == 1 and str(errors[0]) == "offline"
    assert (local.parent / "signing.key").is_file()


def test_a_replica_cannot_replace_the_publishers_database(local, tmp_path):
    key = distribution.signing_key(tmp_path / "secret")
    files = distribution.publish(local, key, {})
    with pytest.raises(ValueError, match="separate"):
        _mirror(local, key, files)
    assert catalog.verify(local)["npm"]["count"] == 1


@pytest.mark.security_integration
def test_declaration_only_scan_reaches_the_user_with_the_specific_release(local, tmp_path):
    from daodan.core import snapshot, pipeline
    _update(local, {"npm": _zip(_record("npm", "MAL-ciao", "lib-ciao", versions=["20.1.7"]))})
    project = tmp_path / "project"
    project.mkdir()
    (project / "package.json").write_text(json.dumps({"name": "demo", "dependencies": {"lib-ciao": "^20.1.0"}}))
    manifest = tmp_path / "out/manifest.sqlite"
    snapshot.read_project(project, manifest)
    summary = pipeline.run(manifest, discovery_only=True, fast_scan=True)["check_dependencies"]
    result = scan.snapshot(manifest)
    assert summary["findings"] == 0 and summary["possible"] >= 1, (result.get("gaps"), result.get("unresolved"))
    assert result["state"] == "partial" and not result["findings"]
    assert any(row["name"] == "lib-ciao" and row["candidates"][0]["version"] == "20.1.7"
               for row in result["unresolved"] if row["candidates"])


@pytest.mark.parametrize("installed,available", [("2.1.0", "2.1.1"), ("2.1.1", "2.1.0"), ("2.1.0", "2.1.0"),
                                                  ("2.1.0", None)])
def test_tag_moves_do_not_relabel_a_kiri_installation(local, installed, available):
    declaration = {"ecosystem": "npm", "name": "chosen", "package_name": "@scope/example",
                   "version": "latest", "path": "web/package.json"}
    stack = {"modules": [{"id": "web", "libraries": [declaration]}]}
    package = {"name": "@scope/example", "alias": "chosen", "tag": "latest", "version": installed,
               "location": "node_modules/chosen", "direct": True, **({"available": available} if available else {})}
    facts = {"node_installations": [{"root": "web", "observed_at": 123, "installed": [package]}]}
    report = scan.report(local, stack, facts)
    assert not report["unresolved"] and report["checked"] == 1
    assert bool(report["findings"]) == (installed == "2.1.0")
    if report["findings"]:
        assert report["findings"][0]["evidence"][0]["kind"] == "installed"
    [tag] = report["tags"]
    assert tag["version"] == available and tag["installed_version"] == installed and tag["observed_at"] == 123
    assert bool(tag["findings"]) == (available == "2.1.0" and installed != available)
    assert bool(report["gaps"].get("unresolved_tag")) == (available is None)
    # A same-named dependency declared elsewhere remains independent.
    stack["modules"].append({"id": "other", "libraries": [{**declaration, "path": "other/package.json"}]})
    assert scan.report(local, stack, facts)["unresolved"][0]["evidence"]["module"] == "other"


@pytest.mark.parametrize("projected", [False, True])
def test_alias_advisories_use_the_registry_name_and_keep_the_local_site(local, projected):
    request = {"ecosystem": "npm", "name": "pretty", "package_name": "@scope/example", "version": "^2"}
    stack = {"modules": [{"id": "web", "libraries": [{**request, "path": "web/package.json"}]}] if projected else []}
    pin = {"name": "another", "version": "2.1.0", "location": "node_modules/pretty", "path": "web/package-lock.json"}
    facts = {"packages": [{**request, "declared_in": "web/package.json#L4"}],
             "node_declarations": [{"locked": [pin]}]}

    report = scan.report(local, stack, facts)
    [missing] = report["unresolved"]
    assert (missing["name"], missing["requirement"], missing["evidence"]["alias"]) == ("@scope/example", "^2", "pretty")
    assert [candidate["id"] for candidate in missing["candidates"]] == ["MAL-a"]
    assert not report["findings"]

    pin["name"] = "@scope/example"
    report = scan.report(local, stack, facts)
    assert not report["unresolved"]
    [finding] = report["findings"]
    assert finding["name"] == "@scope/example"
    assert [(site["kind"], site["alias"], site.get("requirement")) for site in finding["evidence"]] == [
        ("locked", "pretty", None), ("declared", "pretty", "^2")]


def _lockfile(path, *releases, ecosystem="npm", name="@scope/example", groups=()):
    return {"path": path, "ecosystem": ecosystem, "packages": [[name, release, *groups] for release in releases]}


@pytest.mark.parametrize("groups,section,scope", [
    (["prod"], None, ["runtime"]), (["dev"], None, ["dev"]), (["dev", "optional"], None, ["dev", "optional"]),
    (["prod"], "devDependencies", ["runtime", "dev"]), (["docs"], None, ["dev"]), (["build-requires"], None, ["build"]),
    ([], "dependencies", ["runtime"]), ([], "devDependencies", ["dev", "unknown"]), ([], None, None)])
def test_the_scope_of_a_release_is_what_its_evidence_proves(local, groups, section, scope):
    request = {"ecosystem": "npm", "name": "@scope/example", "version": "^2", "group": section, "declared_in": "package.json#L3"}
    facts = {"packages": [request] if section else [], "lockfiles": [_lockfile("yarn.lock", "2.1.0", groups=groups)]}
    report = scan.report(local, {"modules": []}, facts)
    [component], [finding] = report["components"], report["findings"]
    assert component.get("scope") == finding.get("scope") == scope and not report["unresolved"]
    assert [(site["kind"], site["path"], site.get("requirement")) for site in component["evidence"]] == [
        *[("locked", "yarn.lock", None)] * (len(groups) or 1), *([("declared", "package.json", "^2")] if section else [])]


def test_a_second_lockfile_that_marks_nothing_leaves_the_other_uses_of_a_release_unknown(local):
    marked, silent = _lockfile("a/package-lock.json", "2.1.0", groups=["dev"]), _lockfile("b/yarn.lock", "2.1.0")
    for lockfiles, scope in (([marked], ["dev"]), ([marked, silent], ["dev", "unknown"])):
        [component] = scan.report(local, {"modules": []}, {"lockfiles": lockfiles})["components"]
        assert component["scope"] == scope


@pytest.mark.parametrize("ecosystem,lockfile,installed,members,scope", [
    ("npm", "api/pnpm-lock.yaml", "api", [], ["dev"]),
    ("npm", "api/pnpm-lock.yaml", "web", [], ["dev", "unknown"]),
    ("npm", "package-lock.json", "web", [], ["dev", "unknown"]),  # below it, and installed by itself
    ("npm", "pnpm-lock.yaml", "web", ["web"], ["dev"]),
    ("pypi", "api/poetry.lock", "api", [], ["dev"]),
    ("pypi", "api/poetry.lock", "web", [], ["dev", "unknown"]),
    ("pypi", "poetry.lock", "web", [], ["dev", "unknown"])])
def test_a_lockfile_says_what_needs_a_release_only_in_its_own_project(local, ecosystem, lockfile, installed, members, scope):
    """The project that has no lockfile can need the same release in production."""
    name, version = {"npm": ("@scope/example", "2.1.0"), "pypi": ("our-lib", "1.9")}[ecosystem]
    facts = {"lockfiles": [_lockfile(lockfile, version, ecosystem=ecosystem, name=name, groups=["dev"])],
             "workspace": [{"root": ".", "tool": "pnpm", "members": members}] if members else [],
             "node_installations": [{"root": installed, "observed_at": 1, "installed": [
                 {"name": name, "version": version, "direct": False, "location": f"{installed}/node_modules/{name}"}]}]
             if ecosystem == "npm" else []}
    environment = {"source": "index", "packages": {installed: {name: version}}} if ecosystem == "pypi" else None
    [component] = scan.report(local, {"modules": []}, facts, environment)["components"]
    assert component["scope"] == scope and [site["kind"] for site in component["evidence"]] == ["installed", "locked"][
        ::-1 if ecosystem == "pypi" else 1]


@pytest.mark.parametrize("lockfile,files,scope", [
    ("e2e/poetry.lock", ["e2e/pyproject.toml"], ["dev"]),
    ("e2e/poetry.lock", ["e2e/pyproject.toml", "requirements.txt"], ["dev", "unknown"]),
    ("e2e/poetry.lock", ["e2e/pyproject.toml", "web/requirements.txt"], ["dev", "unknown"]),
    ("poetry.lock", ["pyproject.toml", "docs/requirements.txt"], ["dev"])])  # below the lockfile
def test_a_lockfile_does_not_speak_for_an_environment_that_a_project_without_one_shares(local, lockfile, files, scope):
    """`requirements.txt` can need the same release in production, and no lockfile says so."""
    facts = {"units": [{"kind": "python-project", "root": "."}],
             "lockfiles": [_lockfile(lockfile, "1.9", ecosystem="pypi", name="our-lib", groups=["dev"])]}
    environment = {"source": "index", "packages": {".": {"our-lib": "1.9"}}}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("daodan.core.technologies.python_environments", lambda _: dict.fromkeys(files, "."))
        [component] = scan.report(local, {"modules": []}, facts, environment)["components"]
    assert component["scope"] == scope


@pytest.mark.parametrize("path,scope", [("api/src/main.py", ["dev"]), ("web/main.py", ["dev", "unknown"])])
def test_a_lockfile_says_what_needs_the_packages_that_the_code_of_its_project_imports(local, path, scope):
    """`requirements/base.txt` of `web` has an environment of its own, and the lockfile of the folder above is not its own."""
    facts = {"units": [{"kind": "python-project", "root": "web", "config": {"requirements": ["web/requirements/base.txt"]}}],
             "lockfiles": [_lockfile("poetry.lock", "1.9", ecosystem="pypi", name="our-lib", groups=["dev"])]}
    imported = {"manager": "pip", "package": "our-lib", "version": "1.9", "path": path, "source": "scip-python", "language": "python"}
    environment = {"source": "index", "packages": {"web": {"six": "1.0"}}}
    components = scan.report(local, {"modules": []}, facts, environment, references=[imported])["components"]
    assert [row["scope"] for row in components if row["name"] == "our-lib"] == [scope]


@pytest.mark.parametrize("manifest,lockfiles,answered", [
    ("web/package.json", [_lockfile("web/yarn.lock", "2.1.0")], True),
    ("web/package.json", [_lockfile("web/yarn.lock", "1.9.0", "2.1.0")], True),
    ("web/package.json", [_lockfile("web/yarn.lock", "1.9.0")], False),  # the lockfile is older than the request
    ("web/package.json", [_lockfile("web/yarn.lock", "2.1.0", "2.2.0")], False),  # it does not say which of the two
    ("web/package.json", [_lockfile("yarn.lock", "2.1.0")], False),  # another project's, as far as is known
    ("web/package.json", [_lockfile("web/uv.lock", "2.1.0", ecosystem="pypi")], False),
    ("api/package.json", [_lockfile("yarn.lock", "2.1.0")], True),  # its workspace's
])
def test_a_lockfile_answers_the_requests_of_its_folder_and_of_its_workspace(local, manifest, lockfiles, answered):
    facts = {"packages": [{"ecosystem": "npm", "name": "@scope/example", "version": "^2", "declared_in": manifest}],
             "lockfiles": lockfiles, "workspace": [{"root": ".", "tool": "yarn", "members": ["api"]},
                                                   {"root": ".", "tool": "cargo", "members": ["web"]}]}
    report = scan.report(local, {"modules": []}, facts)
    assert [row["requirement"] for row in report["unresolved"]] == ([] if answered else ["^2"])
    assert {(row["version"], len(row["evidence"])) for row in report["components"] if "version" in row} == {
        (release, 1 + (answered and release == "2.1.0")) for lock in lockfiles for _, release in lock["packages"]}


@pytest.mark.parametrize("tool,ecosystem,lockfile,own,manifest,answer", [
    ("pnpm", "npm", "pnpm-lock.yaml", "pnpm-lock.yaml", "package.json", "1.9.0"),
    ("pnpm", "npm", "pnpm-lock.yaml", "yarn.lock", "package.json", "2.1.0"),  # of the manager it had before
    ("yarn", "npm", "yarn.lock", "yarn.lock", "package.json", "2.1.0"),
    ("uv", "pypi", "uv.lock", "uv.lock", "pyproject.toml", "2.1.0"),
    ("cargo", "crates", "Cargo.lock", "Cargo.lock", "Cargo.toml", "2.1.0")])
def test_only_pnpm_gives_a_member_of_a_workspace_a_lockfile_of_its_own(local, tool, ecosystem, lockfile, own, manifest, answer):
    """The other tools read the workspace's alone. The one in the member's folder was left behind."""
    facts = {"packages": [{"ecosystem": ecosystem, "name": "demo", "version": ">=1", "declared_in": f"api/{manifest}"}],
             "lockfiles": [_lockfile(path, release, ecosystem=ecosystem, name="demo")
                           for path, release in ((lockfile, "2.1.0"), (f"api/{own}", "1.9.0"))],
             "workspace": [{"root": ".", "tool": tool, "members": ["api"]}]}
    report = scan.report(local, {"modules": []}, facts)
    assert [row["version"] for row in report["components"] if len(row["evidence"]) == 2] == [answer]
    assert len(report["components"]) == 2


@pytest.mark.parametrize("ecosystem,lockfile,manifest,group,asked,answered", [
    ("npm", "yarn.lock", "package.json", "dependencies", {"version": "*"}, True),
    ("npm", "yarn.lock", "package.json", "dependencies", {}, False),  # a repository, an address or a folder
    ("crates", "Cargo.lock", "Cargo.toml", "dependencies", {}, False),
    ("crates", "Cargo.lock", "Cargo.toml", "dependencies", {"inherited": True}, True),  # the workspace says the version
    ("pypi", "uv.lock", "pyproject.toml", "project.dependencies", {}, True),  # any version
    ("pypi", "uv.lock", "setup.cfg", "options.install_requires", {"version": ">=1"}, True),  # of the same project
    ("pypi", "uv.lock", "setup.py", "setup.install_requires", {"version": ">=1"}, True),
    ("pypi", "uv.lock", "pyproject.toml", "build-system.requires", {"version": ">=1"}, False),  # the build installs its own
    ("pypi", "uv.lock", "pyproject.toml", "tool.hatch.envs.docs", {"version": ">=1"}, False),  # so does Hatch
    ("pypi", "pylock.toml", "pyproject.toml", "project.dependencies", {"version": ">=1"}, True)])
def test_a_lockfile_answers_only_the_requests_it_holds(local, ecosystem, lockfile, manifest, group, asked, answered):
    request = {"ecosystem": ecosystem, "name": "demo", "group": group, "declared_in": manifest, **asked}
    lock = _lockfile(lockfile, "2.1.0", ecosystem=ecosystem, name="demo")
    report = scan.report(local, {"modules": []}, {"packages": [request], "lockfiles": [lock]})
    assert [len(row["evidence"]) for row in report["components"]] == ([2] if answered else [1, 1])
    assert len(report["unresolved"]) == (not answered)


def test_an_export_answers_nothing_beside_the_lockfile_it_comes_from(local):
    """`uv export` writes pylock.toml from uv.lock, and nobody made it again after the update."""
    facts = {"packages": [{"ecosystem": "pypi", "name": "our-lib", "version": ">=1", "declared_in": "pyproject.toml"}],
             "lockfiles": [_lockfile(path, release, ecosystem="pypi", name="our-lib")
                           for path, release in (("pylock.toml", "1.9"), ("uv.lock", "1.10"))]}
    report = scan.report(local, {"modules": []}, facts)
    assert {row["version"]: len(row["evidence"]) for row in report["components"]} == {"1.9": 1, "1.10": 2}


@pytest.mark.parametrize("installed,answer", [(True, "2.1.0"), (False, "2.0.0")])
def test_the_installed_release_answers_before_the_one_of_a_lockfile_left_behind(local, installed, answer):
    release = {"name": "@scope/example", "location": "node_modules/@scope/example"}
    facts = {"packages": [{"ecosystem": "npm", "name": "@scope/example", "version": "^2", "declared_in": "package.json"}],
             "node_declarations": [{"root": ".", "locked": [{**release, "version": "2.0.0", "path": "package-lock.json"}]}],
             "node_installations": [{"root": ".", "observed_at": 123, "installed": [
                 {**release, "version": "2.1.0", "direct": True}]}] if installed else []}
    report = scan.report(local, {"modules": []}, facts)
    assert [row["version"] for row in report["components"] if "declared" in {site["kind"] for site in row["evidence"]}] == [
        answer]


@pytest.mark.parametrize("slot,other,answer", [
    ("2.1.0", None, "2.1.0"), ("2.1.0", "2.1.0", "2.1.0"), ("2.1.0", "2.2.0", None), ("1.9.0", "2.2.0", "2.2.0"),
    ("2.1.0", "1.9.0", "2.1.0")])
def test_npm_s_lockfile_and_another_one_that_disagree_leave_a_request_open(local, slot, other, answer):
    """One of the two was left behind, and they do not say which."""
    facts = {"packages": [{"ecosystem": "npm", "name": "demo", "version": "^2", "declared_in": "package.json"}],
             "node_declarations": [{"root": ".", "locked": [
                 {"name": "demo", "version": slot, "path": "package-lock.json", "location": "node_modules/demo"}]}],
             "lockfiles": [_lockfile("yarn.lock", other, name="demo")] if other else []}
    report = scan.report(local, {"modules": []}, facts)
    assert [row.get("version") for row in report["components"] if "declared" in {site["kind"] for site in row["evidence"]}] == [
        answer]


def test_npm_s_lockfile_answers_a_request_for_a_repository(local):
    """It holds what npm installs at the place of the request, whatever the request names."""
    facts = {"packages": [{"ecosystem": "npm", "name": "demo", "declared_in": "package.json"}],
             "node_declarations": [{"root": ".", "locked": [
                 {"name": "demo", "version": "2.1.0", "path": "package-lock.json", "location": "node_modules/demo"}]}],
             "lockfiles": [_lockfile("yarn.lock", "2.2.0", name="demo")]}
    report = scan.report(local, {"modules": []}, facts)
    assert {row.get("version"): len(row["evidence"]) for row in report["components"]} == {"2.1.0": 2, "2.2.0": 1}


@pytest.mark.parametrize("tool,left", [("npm", "npm"), ("yarn", "npm"), ("npm", "yarn")])
def test_a_lockfile_in_the_folder_of_a_member_of_an_npm_or_yarn_workspace_was_left_behind(local, tool, left):
    """The package manager reads the one of the workspace."""
    def pin(folder, release):
        return {"root": folder, "locked": [{"name": "demo", "version": release, "location": "node_modules/demo",
                                            "path": "package-lock.json" if folder == "." else f"{folder}/package-lock.json"}]}

    facts = {"packages": [{"ecosystem": "npm", "name": "demo", "version": ">=1", "declared_in": "api/package.json"}],
             "node_declarations": [pin(folder, release) for manager, folder, release in (
                 (left, "api", "1.9.0"), (tool, ".", "2.1.0")) if manager == "npm"],
             "lockfiles": [_lockfile(path, release, name="demo") for manager, path, release in (
                 (left, "api/yarn.lock", "1.9.0"), (tool, "yarn.lock", "2.1.0")) if manager == "yarn"],
             "workspace": [{"root": ".", "tool": tool, "members": ["api"]}]}
    report = scan.report(local, {"modules": []}, facts)
    assert {row["version"]: len(row["evidence"]) for row in report["components"]} == {"1.9.0": 1, "2.1.0": 2}


@pytest.mark.parametrize("location,answered", [
    ("node_modules/@scope/example", True), ("node_modules/other/node_modules/@scope/example", False)])
def test_a_member_of_an_npm_workspace_takes_the_release_at_the_root(local, location, answered):
    """npm puts there what the member has not in a folder of its own. A release under another package is that one's."""
    facts = {"packages": [{"ecosystem": "npm", "name": "@scope/example", "version": "^2", "declared_in": "web/package.json"}],
             "node_declarations": [{"root": ".", "locked": [
                 {"name": "@scope/example", "version": "2.1.0", "path": "package-lock.json", "location": location}]}],
             "workspace": [{"root": ".", "tool": "npm", "members": ["web"]}]}
    report = scan.report(local, {"modules": []}, facts)
    assert [row["requirement"] for row in report["unresolved"]] == ([] if answered else ["^2"])


@pytest.mark.parametrize("why,found", [("submodule", 0), ("generated", 2)])
def test_the_lockfiles_of_a_submodule_are_of_another_project(local, why, found):
    """One that `.gitattributes` marks as generated is still what the project locks."""
    pin = {"name": "@scope/example", "version": "2.1.0", "path": "vendor/theme/app/package-lock.json",
           "location": "node_modules/@scope/example"}
    facts = {"excluded": [{"path": "vendor/theme/", "why": why}],
             "node_declarations": [{"root": "vendor/theme/app", "locked": [pin], "ignored_lock_entries": 1}],
             "lockfiles": [{**_lockfile("vendor/theme/yarn.lock", "2.1.0"), "ignored": 2}]}
    report = scan.report(local, {"modules": []}, facts)
    assert sum(len(row["evidence"]) for row in report["components"]) == found
    assert report["gaps"].get("ignored_lock_entries", 0) == (3 if found else 0)


def test_a_request_for_another_source_than_the_locked_release_stays(local):
    """The lockfile of the workspace holds the public release, and the member asks for a private one."""
    facts = {"packages": [{"ecosystem": "npm", "name": "@scope/example", "version": "^2", "declared_in": "web/package.json"}],
             "lockfiles": [_lockfile("pnpm-lock.yaml", "2.1.0")],
             "workspace": [{"root": ".", "tool": "pnpm", "members": ["web"]}],
             "package_origins": _origins("npm", {"web": {"@scope/example": PRIVATE}})}
    report = scan.report(local, {"modules": []}, facts)
    assert [(row.get("version"), row.get("requirement"), row["state"], row.get("origin"), [site["path"] for site in row["evidence"]])
            for row in report["components"]] == [
        ("2.1.0", None, "checked", None, ["pnpm-lock.yaml"]),
        (None, "^2", "unsupported_source", PRIVATE, ["web/package.json"])]


def test_a_python_lockfile_answers_for_every_marker_and_never_for_a_requirements_file(local):
    requests = [{"ecosystem": "pypi", "name": "our_lib", "version": version, "marker": marker, "declared_in": path,
                 "group": "project.dependencies"}
                for version, marker, path in (("<1.10", "python_version < '3.12'", "pyproject.toml"),
                                              (">=1.10", "python_version >= '3.12'", "pyproject.toml"),
                                              ("<1.10", "python_version < '3.12'", "requirements.txt"))]
    locked = _lockfile("uv.lock", "1.9", "1.10", ecosystem="pypi", name="our-lib")
    report = scan.report(local, {"modules": []}, {"packages": requests, "lockfiles": [locked]})
    assert [row["evidence"]["path"] for row in report["unresolved"]] == ["requirements.txt"]
    assert [(row["version"], row["scope"], [site.get("requirement") for site in row["evidence"]])
            for row in report["components"] if "version" in row] == [
                ("1.10", ["runtime"], [None, ">=1.10"]), ("1.9", ["runtime"], [None, "<1.10"])]


def test_an_inactive_python_declaration_does_not_restore_the_group_of_a_filtered_uv_path(local):
    marker = "sys_platform == 'win32'"
    request = {"ecosystem": "pypi", "name": "our-lib", "version": "==1.9", "marker": marker,
               "declared_in": "app/pyproject.toml", "group": "project.dependencies"}
    lock = _lockfile("app/uv.lock", "1.9", ecosystem="pypi", name="our-lib", groups=["prod", "dev"])
    lock["uv_graph"] = {"roots": [[0, "dev"]], "markers": [marker], "conditional": [["prod", 0, 0]]}
    facts = {"packages": [request], "lockfiles": [lock]}
    for platform, expected in (("linux", ["dev"]), ("win32", ["runtime", "dev"])):
        environment = {"source": "scip-python", "uv_targets": {"app/uv.lock": {"sys_platform": platform}}}
        report = scan.report(local, {"modules": []}, facts, environment)
        [release] = report["components"]
        assert release["scope"] == expected
        assert {site["kind"] for site in release["evidence"]} == {"declared", "locked"}
        assert all(hit["scope"] == expected for hit in report["findings"])


def test_a_locked_release_of_a_private_registry_is_not_checked_as_the_public_one(local):
    facts = {"packages": [{"ecosystem": "npm", "name": "@scope/example", "version": "^2", "declared_in": "package.json"}],
             "lockfiles": [{**_lockfile("yarn.lock", "2.1.0"), "ignored": 3}],
             "package_origins": _origins("npm", {".": {"@scope/": PRIVATE}})}
    report = scan.report(local, {"modules": []}, facts)
    [component] = report["components"]
    assert (component["state"], component["origin"], len(component["evidence"])) == ("unsupported_source", PRIVATE, 2)
    assert not report["findings"] and report["gaps"]["ignored_lock_entries"] == 3


def test_a_lockfile_without_advisories_stays_visible(local):
    lock = _lockfile("Gemfile.lock", "3.2.3", ecosystem="rubygems", name="rack")
    report = scan.report(local, {"modules": []}, {"lockfiles": [lock]})
    [component] = report["components"]
    assert (component["name"], component["version"], component["state"]) == ("rack", "3.2.3", "unsupported_ecosystem")
    assert "no_resolved_packages" not in report["gaps"]


def test_alias_installation_only_satisfies_the_tag_of_its_target(local):
    request = {"ecosystem": "npm", "name": "pretty", "version": "latest"}
    installed = {"name": "another", "alias": "pretty", "version": "2.1.0", "tag": "latest",
                 "location": "node_modules/pretty", "direct": True}
    facts = {"packages": [{**request, "package_name": "@scope/example", "declared_in": "web/package.json"}],
             "node_installations": [{"root": "web", "observed_at": 123, "installed": [installed]}]}
    stack = {"modules": [{"id": "web", "libraries": [{**request, "package_name": "another", "path": "web/package.json"}]}]}
    [missing] = scan.report(local, stack, facts)["unresolved"]
    assert missing["name"] == "@scope/example" and missing["evidence"]["alias"] == "pretty"


def test_stale_lock_and_installation_cannot_hide_a_replacement_of_an_alias(local):
    release = {"name": "@scope/example", "version": "2.1.0", "location": "node_modules/pretty"}
    facts = {"packages": [{"ecosystem": "npm", "name": "pretty", "version": "^2", "declared_in": "package.json"}],
             "node_declarations": [{"locked": [{**release, "path": "package-lock.json"}]}],
             "node_installations": [{"root": ".", "observed_at": 123, "installed": [
                 {**release, "alias": "pretty", "direct": True}]}]}
    report = scan.report(local, {"modules": []}, facts)
    [missing] = report["unresolved"]
    assert (missing["name"], missing["requirement"]) == ("pretty", "^2")
    [finding] = report["findings"]
    assert finding["name"] == "@scope/example"
    assert {site["kind"] for site in finding["evidence"]} == {"locked", "installed"}


@pytest.mark.parametrize("other", [{"direct": False}, {"declared_in": "other/pyproject.toml"},
                                   {"version": "2.1"}, {"marker": "win32"}])
def test_an_unrelated_selection_does_not_hide_a_requirement(local, other):
    library = {"ecosystem": "pypi", "name": "our_lib", "path": "api/pyproject.toml", "version": "<2"}
    selection = {"ecosystem": "pypi", "name": "our-lib", "version": "1.9", "path": "uv.lock",
                 "declared_in": library["path"], "direct": True}
    module = {"id": "test", "libraries": [library], "resolved_libraries": [{**selection, **other}]}
    report = scan.report(local, {"modules": [module]}, {})
    assert report["checked"] == 1
    assert [row["requirement"] for row in report["unresolved"]] == ["<2"]
    module["resolved_libraries"] = [selection]
    assert scan.report(local, {"modules": [module]}, {})["unresolved"] == []


def test_python_observation_refines_only_its_own_environment(local):
    stack = {"modules": [{"id": root, "libraries": [{"ecosystem": "pypi", "name": "our_lib",
               "path": root + "/requirements.txt", "version": ">=1"}]} for root in ("api", "tools")]}
    data = scan.report(local, stack, {}, {"packages": {"api": {"our-lib": "1.9"}}, "source": "index"})
    assert [row["evidence"]["module"] for row in data["unresolved"]] == ["tools"]
    assert data["findings"][0]["evidence"][0]["root"] == "api"


def test_nested_requirements_use_the_indexer_run_and_never_a_same_named_sibling(local):
    roots = ("web", "tools")
    facts = {"units": [{"kind": "python-project", "root": root,
                        "config": {"requirements": [root + "/requirements/base.txt"]}} for root in roots],
             "packages": [{"ecosystem": "pypi", "name": "our-lib", "version": ">=1",
                           "declared_in": root + "/requirements/base.txt#L1"} for root in roots]}
    environment = {"source": "index", "packages": {"web": {"our-lib": "1.9"}, "tools/requirements": {"our-lib": "1.9"}}}
    report = scan.report(local, {"modules": []}, facts, environment)
    assert [row["evidence"]["path"] for row in report["unresolved"]] == ["tools/requirements/base.txt"]


def test_equivalent_releases_are_checked_once_and_keep_the_observed_spelling(local):
    stack = {"modules": [{"id": "app", "resolved_libraries": [
        {"ecosystem": "pypi", "name": "our_lib", "version": "1.9"}]}]}
    data = scan.report(local, stack, {}, {"packages": {"app": {"our-lib": "1.9.0"}}, "source": "index"})
    assert data["checked"] == 1
    finding, = data["findings"]
    assert finding["version"] == "1.9.0"
    assert [site["kind"] for site in finding["evidence"]] == ["resolved", "installed"]


@pytest.mark.parametrize("dynamic", ["disabled", "failed", "ran"])
@pytest.mark.security_integration
def test_check_runs_once_after_assembly_without_http_links(local, tmp_path, monkeypatch, dynamic):
    from daodan.core import engine_pass, flows, pipeline, snapshot
    from daodan.core.pipeline import plan
    project, manifest = tmp_path / "app", tmp_path / "map/manifest.sqlite"
    project.mkdir()
    (project / "package.json").write_text('{"name":"app","dependencies":{"@scope/example":"latest"}}')
    (project / "package-lock.json").write_text(json.dumps({"lockfileVersion": 3, "packages": {
        "node_modules/@scope/example": {"version": "2.1.0"}}}))
    snapshot.read_project(project, manifest)

    def observe(ctx):
        if dynamic == "failed":
            raise RuntimeError("no recorder")
        return {"skipped": "off"} if dynamic == "disabled" else {"languages": {}}

    def unavailable(*args):
        raise ValueError("routes unavailable")

    monkeypatch.setattr(pipeline.LinkCalls, "run", lambda ctx: {"available": True, "languages": {}})
    monkeypatch.setattr(pipeline.RunAndObserve, "run", observe)
    monkeypatch.setattr(flows, "cached_links", unavailable)
    monkeypatch.setattr(engine_pass, "indexed_dependencies",
                        lambda m: ({"source": "index", "packages": {".": {"our-lib": "1.9"}}}, [], False))
    seen = []
    result = pipeline.run(manifest, listeners=[seen.append], fast_scan=True,
                          run_commands="none" if dynamic == "disabled" else "preselected")
    assert "routes" not in result["assemble_graph"]
    assert list(result)[-2:] == ["assemble_graph", "check_dependencies"]
    assert [e["step"] for e in seen if "security" in e["data"]] == ["check_dependencies"]
    assert result["check_dependencies"]["checked"] == 2
    report = json.loads(manifest.with_name("security.json").read_text())
    assert {f["name"] for f in report["findings"]} == {"@scope/example", "our-lib"}
    step = plan.current(manifest, history=True)["steps"][-1]
    assert step["security"]["findings"] == len(report["findings"])
    assert "path" not in step["security"] and step["outcome"] == "partial"
    local.unlink()
    last = pipeline.run(manifest, start="check_dependencies")
    assert list(last) == ["check_dependencies"] and last["check_dependencies"]["state"] == "unavailable"
    offline = json.loads(manifest.with_name("security.json").read_text())
    assert not offline["findings"] and offline["coverage"] == last["check_dependencies"]["coverage"]
    assert offline["coverage"]["incomplete"] == 2
    assert {row["name"] for row in offline["components"]} >= {"@scope/example", "our-lib"}
    local.write_bytes(b"corrupt")
    broken = scan.snapshot(manifest)
    assert broken["state"] == "unavailable" and "DatabaseError" in broken["reason"]
    assert broken["components"] == offline["components"] and not broken["findings"]
    assert plan.current(manifest, history=True)["steps"][-1]["outcome"] == "none"


@pytest.mark.security_integration
def test_python_installations_come_from_the_bound_index_without_route_cache(monkeypatch, tmp_path):
    from daodan.core import engine_pass
    manifest = tmp_path / "manifest.sqlite"
    manifest.with_name("engine-edges.sqlite").touch()
    entry = {"state": "fresh", "engine": "scip-python", "indexer": {"installed_packages": {".": {"our-lib": "1.9"}}}}
    binding = {"languages": {"python": entry}}
    monkeypatch.setattr(engine_pass, "_status_inventory", lambda *args: ("sqlite", ["python"], {}, binding, None, ()))
    monkeypatch.setattr(engine_pass, "from_source", lambda *args: True)
    assert engine_pass.indexed_dependencies(manifest) == (
        {"source": "scip-python", "packages": {".": {"our-lib": "1.9"}}}, [], False)
    targets = {"uv.lock": {"sys_platform": "linux"}}
    entry["indexer"] = {"uv_targets": targets}
    assert engine_pass.indexed_dependencies(manifest) == (
        {"source": "scip-python", "packages": {}, "uv_targets": targets}, [], False)
    monkeypatch.setattr(engine_pass, "from_source", lambda *args: False)
    assert engine_pass.indexed_dependencies(manifest) == (None, [], True)


@pytest.mark.parametrize("lock, mark", [("package-lock.json", ""), ("npm-shrinkwrap.json", ""),
                                        ("package-lock.json", "\ufeff")])  # npm skips a byte order mark
@pytest.mark.security_integration
def test_npm_refusal_excludes_only_affected_public_roots_before_install_and_rebuild(local, lock, mark):
    from daodan.core import preparation
    files = {}
    for folder, version, host in [("affected", "2.1.0", "registry.npmjs.org"), ("other", "2.1.1", "registry.npmjs.org"),
                                  ("private", "2.1.0", "example.org"), ("unknown", "2.1.0", None)]:
        files[f"{folder}/package.json"] = '{"dependencies":{"alias":"latest"}}'
        packages = {"node_modules/alias": {"name": "@scope/example", "version": version,
                                           **({"resolved": f"https://{host}/example.tgz"} if host else {})}}
        files[f"{folder}/{lock}"] = mark + json.dumps({"lockfileVersion": 3, "packages": packages})
    restore = preparation.node_prepare(files, files.get)
    assert set(restore["restores"]["npm"]) == {"other", "private", "unknown"}
    assert all("affected" not in command for command in [*restore["lines"], *restore["generate"]])
    [gap] = restore["gaps"]
    assert gap["kind"] == "malicious_dependency_refused" and gap["path"] == "affected"
    assert gap["file"] == f"affected/{lock}" and gap["advisory"] == "https://osv.dev/vulnerability/MAL-a"
    assert "MAL-a" in gap["detail"] and "@scope/example@2.1.0" in gap["detail"]


@pytest.mark.security_integration
def test_npm_refusal_uses_the_effective_lock_and_keeps_unverifiable_roots(local, monkeypatch):
    from daodan.core import preparation
    from daodan.core.premap import npm_lock
    release = {"version": "2.1.0", "resolved": "https://registry.npmjs.org/example.tgz"}
    files = {"package.json": "{}", "package-lock.json": '{"packages":{}}',
             "npm-shrinkwrap.json": json.dumps({"packages": {"node_modules/@scope/example": release}})}
    assert npm_lock.effective_locks(["./npm-shrinkwrap.json", "./package-lock.json"]) == {".": "./npm-shrinkwrap.json"}
    blocked = preparation.node_prepare(files, files.get)
    assert not blocked["lines"] and not blocked["generate"] and not blocked["restores"]
    assert blocked["gaps"][0]["file"] == "npm-shrinkwrap.json"
    newer = {**files, "package.json": '\ufeff{"engines": {"npm": ">=12"}}'}  # reads package-lock.json alone
    plan = preparation.node_prepare(newer, newer.get)
    assert plan["restores"]["npm"] == ["."] and plan["gaps"] == []
    for unreadable in ("{", "[" * 10000 + "]" * 10000):
        files["npm-shrinkwrap.json"] = unreadable
        plan = preparation.node_prepare(files, files.get)
        assert plan["restores"]["npm"] == ["."] and plan["gaps"][0]["kind"] == "dependency_check_unavailable"
        assert plan["gaps"][0]["reason_code"] == "lock_unreadable"
    files["npm-shrinkwrap.json"] = json.dumps({"lockfileVersion": 1, "dependencies": {"@scope/example": release}})
    plan = preparation.node_prepare(files, files.get)
    assert plan["restores"]["npm"] == ["."] and plan["gaps"][0]["reason_code"] == "lock_format_unsupported"
    files["npm-shrinkwrap.json"] = json.dumps({"packages": {"node_modules/@scope/example": release}})
    monkeypatch.setattr(catalog, "database", lambda: local.with_name("absent.db"))
    plan = preparation.node_prepare(files, files.get)  # fail-open, and the unchecked restore says so
    assert plan["restores"]["npm"] == ["."]
    assert [(g["kind"], g["reason_code"], g["path"]) for g in plan["gaps"]] == [
        ("dependency_check_unavailable", "catalog_missing", ".")]


@pytest.mark.security_integration
def test_a_failed_security_write_leaves_the_graph_usable(tmp_path, monkeypatch):
    from daodan.core import pipeline, run_store
    manifest = tmp_path / "manifest.sqlite"

    def fail(*args):
        raise OSError("no space left")
    monkeypatch.setattr(run_store, "_write_json_atomic", fail)
    monkeypatch.setattr(pipeline.AssembleGraph, "run", lambda context: {"assembly": {"state": "ready", "gaps": []}})
    result = pipeline.run(manifest, start="assemble_graph")
    assert result["assemble_graph"]["assembly"]["state"] == "ready"
    assert result["check_dependencies"] == {"state": "unavailable", "reason": "no space left"}


@pytest.mark.security_integration
def test_unassigned_declarations_outside_supported_feeds_limit_coverage(local):
    stack = {"modules": [{"id": "web", "resolved_libraries": [
        {"ecosystem": "npm", "name": "@scope/example", "version": "2.1.0"}]}]}
    data = scan.report(local, stack, {"packages": [
        {"ecosystem": "maven", "name": "org.example:library", "version": "1.0.0", "declared_in": "pom.xml"}]})
    assert data["checked"] == 1 and data["findings"][0]["id"] == "MAL-a"
    assert data["state"] == "partial" and data["gaps"]["unsupported_ecosystem"] == 1


@pytest.mark.security_integration
def test_a_changed_catalog_is_verified_before_reuse(local, tmp_path, monkeypatch):
    from daodan.security.preflight import refuse
    release = [("@scope/example", "2.1.0")]
    assert refuse("npm", release)["kind"] == "malicious_dependency_refused"
    key = distribution.signing_key(tmp_path / "secret")
    previous = distribution.publish(local, key, {})
    with catalog.connect(local, write=True) as db, db:
        db.execute("DELETE FROM records WHERE feed='npm'")
        db.commit()
        assert refuse("npm", release)["reason_code"] == "catalog_unreadable"
        with pytest.raises(ValueError, match="incomplete"):
            scan.report(local, {"modules": []}, {})
        with pytest.raises(ValueError, match="incomplete"):
            distribution.publish(local, key, previous)
        assert cli.main(["status"]) == 2


def test_missing_reader_and_independent_marker_are_visible_even_with_a_healthy_module(local):
    base = {"ecosystem": "pypi", "name": "our-lib", "path": "pyproject.toml"}
    module = {"id": "test", "libraries": [{**base, "marker": "win32", "version": "==1.9"}],
              "resolved_libraries": [{**base, "marker": "linux", "version": "2.0"}]}
    gaps = [{"kind": "manifest_unreadable", "source": "npm-files@v4", "path": "b/package.json"},
            {"kind": "model_failed", "source": "cargo@1", "path": "Cargo.toml"},
            {"kind": "source_failed", "source": "requirements@v1", "path": "requirements.txt"},
            {"kind": "dependency_unresolved", "source": None}]
    result = scan.report(local, {"modules": [module]}, {"gaps": gaps},
                         {"source": "index", "packages": {".": {"our-lib": "2.0"}}})
    assert result["state"] == "partial" and result["checked"] == 1
    assert result["gaps"]["model_failed"] == result["gaps"]["manifest_unreadable"] == 1
    assert result["gaps"]["dependency_unresolved"] == result["gaps"]["source_failed"] == 1
    [missing] = result["unresolved"]
    assert missing["evidence"]["marker"] == "win32" and missing["candidates"]


@pytest.mark.security_integration
@pytest.mark.parametrize("stop", [None, "assemble_graph"])
def test_a_fatal_graph_error_survives_the_independent_check(tmp_path, monkeypatch, stop):
    from daodan.core import pipeline
    manifest = tmp_path / "manifest.sqlite"

    def fail(context):
        raise RuntimeError("assembly failed")

    monkeypatch.setattr(pipeline.AssembleGraph, "run", fail)
    events = []
    with pytest.raises(RuntimeError, match="assembly failed"):
        pipeline.run(manifest, start="assemble_graph", stop=stop, listeners=[events.append])
    assert len([e for e in events if "security" in e["data"]]) == int(stop is None)
    assert manifest.with_name("security.json").is_file() == (stop is None)


@pytest.mark.security_integration
def test_bound_external_dependency_is_checked_without_running_a_resolver(local, tmp_path, monkeypatch):
    from daodan.core import analyzer_strategy, edge_store, engine_pass, pipeline, semantic_store, snapshot
    from daodan.core.snapshot_store import open_snapshot
    project, manifest = tmp_path / "web", tmp_path / "map/manifest.sqlite"
    project.mkdir()
    (project / "index.ts").write_text("import {action} from '@scope/example';\nfunction use(){ return action(); }\n")
    (project / "package.json").write_text('{"name":"web","dependencies":{"other":"1.0.0"}}')
    snapshot.read_project(project, manifest)
    pipeline.run(manifest, discovery_only=True, fast_scan=True)
    spec = engine_pass.ENGINE_LANGUAGES["typescript"]
    version = analyzer_strategy.adapter_for(spec.indexer).expected_version({})
    entry = {"engine": f"{spec.name}@{version}", "indexer": {"version": version}, "state": "fresh",
             "adapter_digest": engine_pass.adapter_fingerprint(spec.indexer)}
    with open_snapshot(manifest) as store:
        binding = edge_store.store_binding(store, manifest, store.metadata["parser_fingerprint"], {"typescript": entry}, {})
        with semantic_store.semantic_reader(store) as sem:
            rid, file, caller = sem.execute("SELECT id,file,caller FROM sem_references WHERE kind='call'").fetchone()
        edge = {"reference_id": rid, "file": file, "caller": caller, "l0": 1, "c0": 23, "kind": "call",
                "language": "typescript", "symbol": "scip-typescript npm @scope/example 2.1.0 action().",
                "external": {"manager": "npm", "package": "@scope/example", "version": "2.1.0"},
                "payload": {}, "verdict": "external", "resolver": "scip-typescript", "confidence": "confirmed"}
        edge_store.write_edge_store(edge_store.default_edge_store(manifest), [edge], binding)
    [alert] = scan.snapshot(manifest)["findings"]
    assert alert["id"] == "MAL-a" and alert["evidence"][0]["kind"] == "referenced"
    monkeypatch.setattr(engine_pass, "from_source", lambda *_: False)
    stale = scan.snapshot(manifest)
    assert not stale["findings"] and stale["gaps"]["installed_evidence_unavailable"]


def test_replacement_during_sync_retains_the_signed_generation(local, tmp_path):
    key = distribution.signing_key(tmp_path / "secret")
    public = key.public_key().public_bytes_raw().hex()
    with service.Publisher(0) as server:
        server.refresh(local, key, cached=True)
        old = server.files
        _update(local, {"npm": _zip(_record("npm", "MAL-second", "other", versions=["1.0.0"]))})
        server.refresh(local, key, cached=True)
        index = json.loads(old[distribution.INDEX][1])
        route = distribution.resource("npm", index["feeds"]["npm"]["sha256"])
        assert server.files[route] == old[route] != server.files[distribution.resource("npm")]
        server.files = {**server.files, distribution.INDEX: old[distribution.INDEX]}
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            target = tmp_path / "device/data.db"
            distribution.sync(target, f"http://127.0.0.1:{server.server_port}", public)
            with catalog.edition(target) as db:
                assert scan.lookup(db, "npm", "@scope/example")[0]["id"] == "MAL-a"
        finally:
            server.shutdown()


def test_legacy_mirror_retries_once_when_its_signed_manifest_changes(local, tmp_path):
    key = distribution.signing_key(tmp_path / "secret")
    old = distribution.publish(local, key, {})
    _update(local, {"npm": _zip(_record("npm", "MAL-new", "other", versions=["1.0.0"]))})
    new = distribution.publish(local, key, {})
    manifests = iter([old, new])

    def fetch(url, stream):
        route = url.removeprefix("https://mirror.example.org")
        files = next(manifests) if route == distribution.INDEX else new
        tag, body = files[route]
        stream.write(body)
        stream.seek(0)
        return {distribution.SIGNATURE: tag}

    dest = tmp_path / "replica/data.db"
    distribution.sync(dest, "https://mirror.example.org", key.public_key().public_bytes_raw().hex(), fetch=fetch)
    with catalog.edition(dest) as db:
        assert scan.lookup(db, "npm", "other")[0]["id"] == "MAL-new"


def test_access_quota_revocation_and_token_file(local, tmp_path, monkeypatch, capsys):
    # A test started on the hour boundary must not get a second quota halfway through the sync.
    now = time.time()
    monkeypatch.setattr(time, "time", lambda: now)
    grants, secret = tmp_path / "grants.json", tmp_path / "consumer.token"
    secret.write_text("test-only-token\n")
    digest = hashlib.sha256(secret.read_text().strip().encode()).hexdigest()
    grant = {"account": "test", "expires": int(time.time()) + 600, "hourly_requests": len(catalog.FEEDS) + 1}
    grants.write_text(json.dumps({digest: grant}))
    key = distribution.signing_key(tmp_path / "private.key")
    with service.Publisher(0, access_file=grants) as server:
        server.refresh(local, key, cached=True)
        threading.Thread(target=server.serve_forever, daemon=True).start()

        def request(route=distribution.INDEX, token="test-only-token"):
            conn = http.client.HTTPConnection(*server.server_address, timeout=3)
            try:
                conn.request("GET", route, headers={"Authorization": "Bearer " + token} if token else {})
                response = conn.getresponse()
                return response.status, response.read()
            finally:
                conn.close()

        try:
            monkeypatch.setattr(catalog, "database", lambda: tmp_path / "customer/database")
            assert request(token="")[0] == 401 and request(token="wrong")[0] == 403
            assert cli.main(["sync", "--server", f"http://127.0.0.1:{server.server_port}", "--public-key",
                             key.public_key().public_bytes_raw().hex(), "--token-file", str(secret)]) == 0
            assert request()[0] == 429
            grant["expires"] = 1
            grants.write_text(json.dumps({digest: grant}))
            assert request()[0] == 403
            grants.write_text("{}")
            assert request()[0] == 403
            grants.write_text("{")
            assert request()[0] == 503
            metrics = json.loads(request("/metrics", "")[1])
            assert metrics["responses"]["429"] == 1 and metrics["active_accounts"] == 1
            logs = capsys.readouterr()
            assert "test-only-token" not in logs.out + logs.err + str(metrics)
        finally:
            server.shutdown()


def test_private_catalog_copy_and_fresh_restore_with_independent_keys(local, tmp_path, monkeypatch, capsys):
    backup = tmp_path / "archive/catalog.db"
    assert cli.main(["public-key"]) == 0
    before = json.loads(capsys.readouterr().out)["public_key"]
    assert cli.main(["backup", "--out", str(backup)]) == 0
    assert cli.main(["backup", "--out", str(backup)]) == 2
    dest = tmp_path / "fresh/data.db"
    monkeypatch.setattr(catalog, "database", lambda: dest)
    assert cli.main(["restore", "--from", str(backup)]) == 0
    assert catalog.verify(dest) == catalog.verify(local)
    assert cli.main(["restore", "--from", str(backup)]) == 2
    assert not dest.with_name("signing.key").exists()
    capsys.readouterr()
    assert cli.main(["public-key"]) == 0
    assert json.loads(capsys.readouterr().out)["public_key"] != before


@pytest.mark.security_integration
def test_conflicting_groups_at_one_site_and_a_lock_projection_stay_distinct(local):
    pin = {"name": "@scope/example", "version": "2.1.0", "location": "node_modules/@scope/example", "path": "package-lock.json"}
    base = {"ecosystem": "npm", "name": pin["name"], "path": "package.json"}
    stack = {"modules": [{"id": "web", "resolved_libraries": [{**pin, "ecosystem": "npm"}], "libraries": [
        {**base, "version": "^2", "group": "dependencies"}, {**base, "version": "^3", "group": "peerDependencies"}]}]}
    data = scan.report(local, stack, {"node_declarations": [{"locked": [pin]}]})
    assert data["checked"] == 1
    assert [(site["kind"], site.get("group")) for site in data["findings"][0]["evidence"]] == [
        ("locked", None), ("declared", "dependencies")]
    [missing] = data["unresolved"]
    assert missing["requirement"] == "^3" and missing["evidence"]["group"] == "peerDependencies"


def test_refusal_reports_uncomparable_malware_records_but_keeps_checking_other_packages(local):
    from daodan.security.preflight import refuse
    _update(local, {"npm": _zip(_record("npm", "GHSA-a", "one", events=[{"introduced": "unknown"}]),
                                 _record("npm", "MAL-c", "three", events=[{"introduced": "unknown"}]),
                                 _record("npm", "MAL-b", "two", versions=["1.2.3"]))})
    releases = []
    for name, expected in (("one", None), ("three", ("dependency_check_unavailable", "uncomparable_record")),
                           ("two", ("malicious_dependency_refused", None))):
        releases.append((name, "1.2.3"))
        gap = refuse("npm", releases)
        assert (gap and (gap["kind"], gap.get("reason_code"))) == expected  # an ordinary record never stops it


OSV_FORMS = {"versions": {"versions": ["1.2.3"]},
             "fixed": {"events": [{"introduced": "1.0.0"}, {"fixed": "2.0.0"}]},
             "last_affected": {"events": [{"introduced": "0"}, {"last_affected": "1.2.3"}]},
             "limit": {"events": [{"introduced": "1.0.0"}, {"limit": "2.0.0"}]}}


@pytest.mark.parametrize("form", OSV_FORMS)
def test_refuse_stops_only_a_matching_malware_record_and_is_never_silent_without_a_check(local, form):
    """The decision table of the preventive check, on the local catalog alone: fast, and part of Verify."""
    from daodan.security.preflight import refuse
    _update(local, {"npm": _zip(_record("npm", "MAL-evil", "evil", **OSV_FORMS[form]),
                                 _record("npm", "GHSA-plain", "plain", versions=["1.2.3"]))})
    hit = refuse("npm", [("plain", "1.2.3"), ("evil", "1.2.3")])
    assert hit["kind"] == "malicious_dependency_refused" and "reason_code" not in hit
    assert hit["advisory"] == "https://osv.dev/vulnerability/MAL-evil" and "evil@1.2.3" in hit["detail"]
    assert refuse("npm", [("evil", "2.0.0"), ("plain", "1.2.3")]) is None  # no malware match; an ordinary one
    assert refuse("npm", []) is None
    with catalog.connect(local, write=True) as db, db:
        db.execute("UPDATE feeds SET checked=1 WHERE feed='npm'")
    stale = refuse("npm", [("evil", "1.2.3")])  # a malware record holds whatever the feed's age
    assert stale["kind"] == "malicious_dependency_refused" and stale["reason_code"] == "feed_stale"
    unverified = refuse("npm", [("evil", "2.0.0")])  # no match on a stale feed: fail-open, with the cause
    assert (unverified["kind"], unverified["reason_code"]) == ("dependency_check_unavailable", "feed_stale")
    with catalog.connect(local, write=True) as db, db:
        db.execute("UPDATE feeds SET checked=NULL WHERE feed='npm'")
    assert refuse("npm", [("evil", "1.2.3")])["reason_code"] == "feed_missing"
    absent = refuse("npm", [("evil", "1.2.3")], edition=local.with_name("absent.sqlite3"))
    assert (absent["kind"], absent["reason_code"]) == ("dependency_check_unavailable", "catalog_missing")
    with catalog.connect(local, write=True) as db, db:
        db.execute("UPDATE feeds SET checked=? WHERE feed='npm'", (int(time.time()),))
    for request in ("^1.2.3", "latest", "https://registry.npmjs.org/evil.tgz"):  # never compared, never silent
        assert refuse("npm", [("evil", request)])["reason_code"] == "not_a_release"
        assert refuse("npm", [("evil", request), ("evil", "1.2.3")])["kind"] == "malicious_dependency_refused"


def test_the_dependency_check_reads_no_lockfile():
    """No module of `daodan/security/` imports the npm lock reader or a preparation directly, and `refuse` opens and
    parses nothing (`ast`): the producers pass coordinates."""
    import ast
    from pathlib import Path
    folder = Path(__file__).resolve().parents[1] / "daodan" / "security"
    for path in sorted(folder.glob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"), str(path))):
            names = ([alias.name for alias in node.names] if isinstance(node, ast.Import) else
                     [node.module or ""] + [f"{node.module}.{alias.name}" for alias in node.names]
                     if isinstance(node, ast.ImportFrom) else [])
            assert not any(name.startswith(("daodan.core.preparation", "daodan.core.premap.npm_lock"))
                           for name in names), path.name
    refusal = ast.parse((folder / "preflight.py").read_text(encoding="utf-8"))
    called = {node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
              for node in ast.walk(refusal) if isinstance(node, ast.Call)}
    assert not called & {"open", "read_text", "read_bytes", "loads", "load"}


@pytest.mark.security_integration
def test_graph_failure_keeps_its_remedy_and_user_interruption_stops_the_check(tmp_path, monkeypatch):
    from daodan.core import pipeline

    def fail(context):
        raise pipeline.StepFailed("missing graph", "repeat indexing")

    def interrupt(context):
        raise KeyboardInterrupt

    monkeypatch.setattr(pipeline.AssembleGraph, "run", fail)
    results = pipeline.run(tmp_path / "manifest.sqlite", start="assemble_graph")
    assert results["assemble_graph"] == {"failed": "missing graph", "remedy": "repeat indexing"}
    assert "check_dependencies" in results
    monkeypatch.setattr(pipeline.AssembleGraph, "run", interrupt)
    monkeypatch.setattr(pipeline.CheckDependencies, "run", lambda context: pytest.fail("analysis was interrupted"))
    with pytest.raises(KeyboardInterrupt):
        pipeline.run(tmp_path / "manifest.sqlite", start="assemble_graph")


def test_component_buckets_keep_sites_versions_and_distinct_advisory_counts(local):
    component = {"ecosystem": "npm", "name": "@scope/example", "version": "2.1.0"}
    stack = {"modules": [
        {"id": "a", "resolved_libraries": [component, {**component, "version": "2.1.1"},
             {"ecosystem": "maven", "name": "org.acme:codec", "version": "1.0.0.Final"},
             {"ecosystem": "conan", "name": "fmt", "version": "10.1.1", "context": "build"}],
         "libraries": [{"ecosystem": "pypi", "name": "other", "version": ">=1"},
                       {"ecosystem": "rubygems", "name": "rack", "version": "~> 2.2"}]},
        {"id": "b", "resolved_libraries": [component]}]}
    data = scan.report(local, stack, {}, references=[
        {"manager": "gradle", "package": "org.acme:codec", "version": "1.0.0.Final",
         "path": "app/App.java", "source": "index", "language": "java"}])
    assert data["coverage"] == {"total": 6, "checked": 2, "uncertain": 1, "unsupported": 3,
                                "incomplete": 0, "affected": 1, "malware": 1}
    rows = {(r["ecosystem"], r.get("version") or r.get("requirement")): r for r in data["components"]}
    assert rows["conan", "10.1.1"]["evidence"][0]["context"] == "build"
    assert rows["rubygems", "~> 2.2"]["state"] == "unsupported_ecosystem"
    assert {e["kind"] for e in rows["maven", "1.0.0.Final"]["evidence"]} == {"resolved", "referenced"}
    assert [s["module"] for s in rows["npm", "2.1.0"]["evidence"]] == ["a", "b"]
    assert rows["npm", "2.1.1"]["state"] == "checked"
    assert data["state"] == "partial" and len(data["findings"]) == 1


@pytest.mark.security_integration
def test_external_inventory_without_a_catalog_uses_only_recorded_facts():
    digest, longer = "sha256:" + "a" * 64, "sha512:" + "b" * 128
    graph = {"ecosystem": "vcpkg", "path": "native/vcpkg.json", "nodes": [
        {"name": "client", "manifest": "native/vcpkg.json", "dependencies": [{"to": 1}]},
        {"name": "fmt", "version": "10.1.1#2", "dependencies": [{"to": 2}]},
        {"name": "vcpkg-cmake", "version": "2024-04-23", "dependencies": []},
        {"name": "unreachable", "version": "1.0", "dependencies": []}]}
    facts = {"package_graphs": [graph],
             "packages": [{"ecosystem": "apt", "name": "ffmpeg", "declared_in": "ci.yml#L4"},
                          {"ecosystem": "bundler", "name": "rack", "declared_in": "Gemfile", "version": "~> 3.0"},
                          {"ecosystem": "docker", "name": "redis", "declared_in": "compose.yaml#L9"},
                          {"ecosystem": "docker", "name": "alpine", "declared_in": "ci.yml", "version": "3.24", "digest": digest},
                          {"ecosystem": "docker", "name": "tool", "declared_in": "ci.yml", "version": digest, "digest": digest},
                          {"ecosystem": "docker", "name": "node", "declared_in": "ci.yml", "version": "24", "digest": longer}],
             "configured_services": [{"name": "cache", "declared_in": "compose.yaml#L8",
                                      "image": "redis:7.2", "image_line": 9}],
             "docker_builds": [{"dockerfile": "Dockerfile", "stages": [
                 {"base": "debian:12", "line": 1}, {"base": "build", "base_stage": 0}, {"base": "scratch"}]}],
             "toolchains": [{"tool": "java", "version": "21", "declared_in": ".java-version"}]}
    stack = {"modules": [{"id": "api", "resolved_libraries": [{"ecosystem": "npm", "name": "demo", "version": "1.0.0"}]}]}
    data = scan.report(None, stack, facts)
    assert data["state"] == "unavailable" and not data["findings"]
    assert data["coverage"]["total"] == 11 and data["coverage"]["incomplete"] == 1
    rows = {r["name"]: r for r in data["components"]}
    assert rows["demo"]["state"] == "missing_feed"
    assert rows["ffmpeg"]["category"] == "system" and rows["ffmpeg"]["evidence"][0]["line"] == 4
    assert "version" not in rows["ffmpeg"]
    assert rows["fmt"]["version"] == "10.1.1#2" and rows["fmt"]["category"] == "native"
    assert rows["vcpkg-cmake"]["evidence"][0]["direct"] is False
    assert rows["java"]["requirement"] == "21" and rows["java"]["category"] == "tool"
    assert rows["rack"]["ecosystem"] == "rubygems"
    assert {r["requirement"] for r in rows.values() if r["category"] == "image"} == {
        "redis:7.2", "debian:12", f"3.24@{digest}", digest, f"24@{longer}"}


def test_unknown_coordinates_and_distribution_versions_cannot_borrow_a_matching_feed(local):
    dist = {"ecosystem": "deb", "name": "ffmpeg", "version": "7:6.1.1-3ubuntu5"}
    data = scan.report(local, {"modules": [{"id": "system", "resolved_libraries": [
        dist, {**dist, "version": "7:6.1.1-3ubuntu6"},
        {"ecosystem": "future", "name": "@scope/example", "version": "2.1.0"}],
        "libraries": [{"ecosystem": "maven", "name": "x:y", "version": "https://u:secret@example.com/lib"},
                      {"ecosystem": "npm", "name": "other", "version": "file:/private/data"}]}]}, {})
    assert not data["findings"] and data["coverage"]["unsupported"] == 4
    assert "no_resolved_packages" not in data["gaps"]
    assert "secret" not in json.dumps(data) and "private/data" not in json.dumps(data)
    assert {r["version"] for r in data["components"] if r["name"] == "ffmpeg"} == {
        "7:6.1.1-3ubuntu5", "7:6.1.1-3ubuntu6"}


def test_stale_advisories_keep_positive_matches_without_claiming_full_coverage(local):
    with catalog.connect(local, write=True) as db, db:
        db.execute("UPDATE feeds SET checked=1 WHERE feed='pypi'")
    stack = {"modules": [{"id": "m", "resolved_libraries": [
        {"ecosystem": "pypi", "name": "Our_Lib", "version": "1.9"}]}]}
    data = scan.report(local, stack, {})
    assert data["checked"] == 1 and data["coverage"]["checked"] == 0
    assert data["coverage"]["incomplete"] == data["coverage"]["affected"] == 1
    assert data["components"][0]["state"] == "stale_feed" and data["findings"]


@pytest.mark.parametrize("source", ["maven", "gradle", "vcpkg", "cmake", "modules.py", "dotnet", "buildkit"])
def test_failed_readers_do_not_leave_a_false_complete_result(local, source):
    stack = {"modules": [{"id": "m", "resolved_libraries": [{"ecosystem": "npm", "name": "demo", "version": "1.0.0"}]}]}
    result = scan.report(local, stack, {"gaps": [{"kind": "model_partial", "source": source + "@v1"}]})
    assert result["state"] == "partial" and result["gaps"]["model_partial"] == 1


def test_catalog_free_ecosystem_registry(monkeypatch, capsys):
    monkeypatch.setattr(catalog, "database", lambda: pytest.fail("reading registry opened catalog"))
    assert cli.main(["ecosystems"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert {k: v["advisories"] for k, v in result.items() if v["advisories"]} == catalog.ECOSYSTEMS
    assert "gradle" in result["maven"]["aliases"]
    assert result["vcpkg"]["category"] == "native" and result["apt"]["category"] == "system"


@pytest.mark.security_integration
def test_projection_of_one_workspace_member_does_not_hide_the_others():
    from daodan.core import technologies
    graph = {"ecosystem": "crates", "path": "Cargo.lock", "nodes": [
        {"manifest": "a/Cargo.toml", "dependencies": [{"to": 2}]},
        {"manifest": "b/Cargo.toml", "dependencies": [{"to": 3}]},
        {"name": "codec", "version": "1.0.0", "dependencies": []},
        {"name": "codec", "version": "2.0.0", "dependencies": []}]}
    stack = {"modules": [{"id": "a", "resolved_libraries": technologies._resolved_libraries(graph, 0)}]}
    rows = scan.report(None, stack, {"package_graphs": [graph]})["components"]
    assert [(row["version"], [site["declared_in"] for site in row["evidence"]]) for row in rows] == [
        ("1.0.0", ["a/Cargo.toml"]), ("2.0.0", ["b/Cargo.toml"])]


def test_snapshot_uses_verified_fresh_technologies_without_raw_recorded(local, tmp_path, monkeypatch):
    from daodan.core import premap, technologies

    manifest = tmp_path / "manifest.sqlite"
    manifest.write_bytes(b"")
    verified = {"modules": [{"id": "app", "resolved_libraries": [
        {"ecosystem": "npm", "name": "@scope/example", "version": "2.1.0", "path": "package-lock.json", "direct": True}]}]}
    facts = {"inputs_digest": "premap-1"}

    monkeypatch.setattr(premap, "current", lambda path: facts)
    monkeypatch.setattr(technologies, "fresh", lambda path, *, facts=None: verified)
    monkeypatch.setattr(technologies, "recorded",
                        lambda path: pytest.fail("scan.snapshot must not call unverified technologies.recorded"))

    result = scan.snapshot(manifest)
    assert result["state"] == "ready"
    assert [finding["id"] for finding in result["findings"]] == ["MAL-a"]

    monkeypatch.setattr(technologies, "fresh", lambda path, *, facts=None: None)
    stale = scan.snapshot(manifest)
    assert stale["state"] == "unavailable" and "stale" in stale["reason"]
