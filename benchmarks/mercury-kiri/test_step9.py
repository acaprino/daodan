"""The record of step 9 on invented evidence: what it keeps, that it gives the product's own report, and what the
comparison of two reports says. The shop is a project with one package of every kind that step 9 must tell apart.

python -B -m pytest benchmarks/mercury-kiri/test_step9.py -q
"""

from __future__ import annotations

import csv
import io
import json
import sqlite3
import subprocess
import sys
import tarfile
from pathlib import Path
from types import SimpleNamespace

import pytest

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE), str(REPO), str(REPO / "tests")]

import step9  # noqa: E402
import step9_pairs  # noqa: E402
from daodan.core import engine_pass, pipeline, premap, snapshot, technologies  # noqa: E402
from daodan.security import catalog, scan  # noqa: E402
from test_security import _feeds, _record, _update, _zip  # noqa: E402

FIRST_SIDE = "22ec9e842f4d2cc70a8eaa97b824e7ce779dd5fb"  # Mercury .35 with Renovate

SITE = {"declared_in": "app/pyproject.toml#L4", "sources": ["uv@1"]}
FACTS = {
    "inputs_digest": "facts",
    "starts": [{"command": ["run", "--token", "SECRET-start"]}],
    "units": [
        {
            "name": "app",
            "kind": "python-project",
            "root": "app",
            "manifest": "app/pyproject.toml",
            "config": {"scripts": {"serve": "SECRET-script"}, "requirements": ["app/requirements.txt"]},
        }
    ],
    "packages": [
        {"ecosystem": "pypi", "name": "our-lib", "version": ">=1", **SITE},
        {"ecosystem": "pypi", "name": "tool", "version": "git+https://user:SECRET-url@git.example/tool", **SITE},
        {"ecosystem": "crates", "name": "widget", "version": "^1", "declared_in": "Cargo.toml#L3"},
    ],
    "configured_services": [
        {
            "name": "db",
            "image": "postgres:16",
            "image_line": 3,
            "environment": ["SECRET-env"],
            "declared_in": "compose.yml.services.db",
        }
    ],
    "docker_builds": [
        {
            "dockerfile": "Dockerfile",
            "stages": [
                {
                    "name": "build",
                    "base": "node:24",
                    "line": 1,
                    "commands": [
                        {"kind": "COPY", "line": 2, "from": "registry.example/tool:2", "paths": ["SECRET-path"]},
                        {
                            "kind": "RUN",
                            "line": 3,
                            "cmd": ["SECRET-run"],
                            "mounts": [{"from": "busybox:1", "target": "/x"}],
                        },
                    ],
                }
            ],
        }
    ],
    "toolchains": [{"tool": "python", "version": "3.13.1", "declared_in": ".python-version", "detail": "SECRET-tool"}],
    "gaps": [{"kind": "model_failed", "source": "cargo@1", "path": "Cargo.toml", "detail": "SECRET-stderr"}],
}
STACK = {
    "inputs_digest": "stack",
    "technologies": [{"id": "python", "reason": "SECRET-stack"}],
    "modules": [
        {
            "id": "app",
            "name": "SECRET-module",
            "libraries": [{"ecosystem": "crates", "name": "widget", "version": "^1", "path": "Cargo.toml", "line": 3}],
            "resolved_libraries": [
                {
                    "ecosystem": "crates",
                    "name": "widget",
                    "version": "1.5.0",
                    "direct": True,
                    "path": "Cargo.lock",
                    "declared_in": "Cargo.toml",
                }
            ],
        }
    ],
}
ENVIRONMENT = {"source": "scip-python", "packages": {"app": {"our-lib": "1.9"}}}
REFERENCES = [
    {
        "manager": "npm",
        "package": "@scope/example",
        "version": "2.1.0",
        "path": "web/a.js",
        "source": "scip-typescript",
        "language": "typescript",
    }
]


@pytest.fixture
def side(tmp_path, monkeypatch):
    manifest = tmp_path / "map/manifest.sqlite"
    manifest.parent.mkdir()
    manifest.write_bytes(b"")
    monkeypatch.setattr(premap, "current", lambda _: FACTS)
    monkeypatch.setattr(technologies, "fresh", lambda _, facts: STACK)
    monkeypatch.setattr(engine_pass, "indexed_dependencies", lambda _: (ENVIRONMENT, REFERENCES, True))
    return manifest


def test_a_record_gives_the_report_of_the_product(side, tmp_path):
    catalogue = tmp_path / "advisories.sqlite3"
    _update(catalogue, _feeds())
    product = scan._analyze(catalogue, side, STACK, FACTS)
    assert {row["name"] for row in product["findings"]} == {"our-lib", "widget", "@scope/example"}
    assert step9.replay(step9.inputs(side), REPO, catalogue) == json.loads(json.dumps(product))


def test_a_record_holds_no_command_setting_or_credential(side):
    text = json.dumps(step9.inputs(side))
    assert "SECRET" not in text
    assert "git+https://git.example/tool" in text  # the address stays, without who asks


def test_a_field_the_step_needs_is_never_dropped_in_silence(side, monkeypatch):
    monkeypatch.delitem(step9.FACTS, "packages")
    with pytest.raises(ValueError, match="does not give the report"):
        step9.inputs(side)


def test_evidence_the_product_refuses_has_its_reason_and_the_product_is_left_as_it_was(side, monkeypatch):
    report = scan.report
    monkeypatch.setattr(technologies, "fresh", lambda _, facts: None)
    with pytest.raises(ValueError, match="stale dependency evidence"):
        step9.inputs(side)
    assert scan.report is report


def _npm(name, version, url=None, **more):
    url = url or f"https://registry.npmjs.org/{name}/-/{name}-{version}.tgz"
    return {"version": version, "resolved": url, "integrity": "sha512-x", **more}


def _crate(name, version, source="registry+https://github.com/rust-lang/crates.io-index"):
    return f'[[package]]\nname = "{name}"\nversion = "{version}"\n' + (f'source = "{source}"\n\n' if source else "\n")


def _wheel(name, version, source):
    return f'[[package]]\nname = "{name}"\nversion = "{version}"\nsource = {{ {source} }}\n\n'


COMMIT = "0123456789abcdef0123456789abcdef01234567"
WEB = {
    "name": "web",
    "version": "1.0.0",
    "workspaces": ["packages/*"],
    "dependencies": {
        "affected": "^2.0.0",
        "repaired": "^2.0.0",
        "nickname": "npm:aliased@^2.0.0",
        "corporate": "^2.0.0",
        "from-git": "git+https://git.example/from-git.git",
        "from-folder": "file:vendor/from-folder",
        "member": "^2.0.0",
    },
}
KIOSK = """lockfileVersion: '9.0'

settings:
  autoInstallPeers: true
  excludeLinksFromLockfile: false

patchedDependencies:
  patched@2.1.0:
    hash: abc
    path: patches/patched@2.1.0.patch

importers:

  .:
    dependencies:
      affected:
        specifier: ^2.0.0
        version: 2.1.0
      patched:
        specifier: ^2.0.0
        version: 2.1.0(patch_hash=abc)

packages:

  affected@2.1.0:
    resolution: {integrity: sha512-x}

  patched@2.1.0:
    resolution: {integrity: sha512-x}

snapshots:

  affected@2.1.0: {}

  patched@2.1.0(patch_hash=abc): {}
"""
SHOP = {
    "web/package.json": json.dumps(WEB, indent=2),
    "web/packages/member/package.json": '{"name": "member", "version": "2.0.0"}',
    "web/vendor/from-folder/package.json": '{"name": "from-folder", "version": "2.0.0"}',
    "web/package-lock.json": json.dumps(
        {
            "name": "web",
            "lockfileVersion": 3,
            "packages": {
                "": WEB,
                "node_modules/affected": _npm("affected", "2.1.0"),
                "node_modules/repaired": _npm("repaired", "2.5.0"),
                "node_modules/nickname": {"name": "aliased", **_npm("aliased", "2.1.0")},
                "node_modules/corporate": _npm("corporate", "2.1.0", "https://corp.example/corporate-2.1.0.tgz"),
                "node_modules/from-git": _npm("from-git", "2.1.0", f"git+https://git.example/from-git.git#{COMMIT}"),
                "node_modules/from-folder": {"resolved": "vendor/from-folder", "link": True},
                "vendor/from-folder": {"version": "2.0.0"},
                "node_modules/member": {"resolved": "packages/member", "link": True},
                "packages/member": {"version": "2.0.0"},
            },
        },
        indent=2,
    ),
    "kiosk/package.json": json.dumps(
        {
            "name": "kiosk",
            "version": "1.0.0",
            "dependencies": {"affected": "^2.0.0", "patched": "^2.0.0", "left-open": "^2.0.0"},
            "pnpm": {"patchedDependencies": {"patched@2.1.0": "patches/patched@2.1.0.patch"}},
        },
        indent=2,
    ),
    "kiosk/patches/patched@2.1.0.patch": "--- a/index.js\n+++ b/index.js\n",
    "kiosk/pnpm-lock.yaml": KIOSK,
    "api/pyproject.toml": '[project]\nname = "api"\nversion = "1"\ndependencies = ["ranged>=2"]\n',
    "till/pyproject.toml": '[project]\nname = "till"\nversion = "1"\n'
    'dependencies = ["affected-py", "corporate-py", "folder-py"]\n\n'
    '[tool.uv.sources]\nfolder-py = { path = "../folder-py" }\n\n'
    '[[tool.uv.index]]\nname = "corp"\nurl = "https://corp.example/simple"\n',
    "till/uv.lock": 'version = 1\nrequires-python = ">=3.12"\n\n'
    + _wheel("affected-py", "2.1.0", 'registry = "https://pypi.org/simple"')
    + _wheel("corporate-py", "2.1.0", 'registry = "https://corp.example/simple"')
    + _wheel("folder-py", "2.0.0", 'directory = "../folder-py"')
    + _wheel("till", "1", 'virtual = "."').rstrip()
    + '\ndependencies = [\n  { name = "affected-py" },\n  { name = "corporate-py" },\n  { name = "folder-py" },\n]\n',
    "engine/Cargo.toml": '[workspace]\nmembers = ["core"]\n\n[package]\nname = "engine"\nversion = "1.0.0"\n\n'
    '[dependencies]\naffected-rs = "2"\npatched-rs = "2"\n'
    'git-rs = { git = "https://git.example/git-rs" }\nmember-rs = { path = "core" }\n\n'
    '[patch.crates-io]\npatched-rs = { path = "patched-rs" }\n',
    "engine/src/lib.rs": "",
    "engine/core/Cargo.toml": '[package]\nname = "member-rs"\nversion = "2.0.0"\n',
    "engine/core/src/lib.rs": "",
    "engine/patched-rs/Cargo.toml": '[package]\nname = "patched-rs"\nversion = "2.1.0"\n',
    "engine/patched-rs/src/lib.rs": "",
    "engine/Cargo.lock": "version = 4\n\n"
    + _crate("affected-rs", "2.1.0")
    + _crate("engine", "1.0.0", None).rstrip()
    + '\ndependencies = [\n "affected-rs",\n "git-rs",\n "member-rs",\n "patched-rs",\n]\n\n'
    + _crate("git-rs", "2.1.0", f"git+https://git.example/git-rs#{COMMIT}")
    + _crate("member-rs", "2.0.0", None)
    + _crate("patched-rs", "2.1.0", None),
    "tools/go.mod": "module shop.example/tools\n\ngo 1.24\n\nrequire example.com/affected v1.2.0\n",
    "tools/main.go": "package main\n\nfunc main() {}\n",
}
# Every package of the shop has a public homonym, and each of them an advisory: a wrong attribution is a wrong finding.
HOMONYMS = {
    "npm": (
        *("affected", "repaired", "aliased", "nickname", "corporate", "from-git", "from-folder", "member"),
        *("patched", "left-open"),
    ),
    "pypi": ("affected-py", "corporate-py", "folder-py", "ranged"),
    "crates": ("affected-rs", "patched-rs", "git-rs", "member-rs"),
}
ANSWERS = {
    ("npm", "affected", "2.1.0"): ("checked", None),
    ("npm", "aliased", "2.1.0"): ("checked", None),  # `nickname` is the project's own name for it
    ("npm", "repaired", "2.5.0"): ("checked", None),
    ("npm", "left-open", "^2.0.0"): ("unresolved_version", None),
    ("npm", "corporate", "2.1.0"): ("unsupported_source", "https://corp.example"),
    ("npm", "from-folder", None): ("unsupported_source", "file:"),
    ("npm", "from-git", "2.1.0"): ("unsupported_source", "https://git.example"),
    ("npm", "member", "^2.0.0"): ("unsupported_source", "file:"),
    ("npm", "patched", "2.1.0"): ("unsupported_source", "patch"),
    ("npm", "patched", "^2.0.0"): ("unresolved_version", None),  # what package.json asks for, before the patch
    ("pypi", "affected-py", "2.1.0"): ("checked", None),
    ("pypi", "corporate-py", "2.1.0"): ("unsupported_source", "https://corp.example"),
    ("pypi", "folder-py", None): ("unsupported_source", "file:"),
    ("pypi", "ranged", ">=2"): ("unresolved_version", None),
    ("crates", "affected-rs", "2.1.0"): ("checked", None),
    ("crates", "git-rs", "2.1.0"): ("unsupported_source", "https://git.example"),
    ("crates", "git-rs", None): ("unsupported_source", "https://git.example"),
    ("crates", "patched-rs", "2"): ("unsupported_source", "file:"),
    ("go", "example.com/affected", "v1.2.0"): ("unsupported_ecosystem", None),
    ("toolchain", "go", "1.24"): ("unsupported_ecosystem", None),
}


def _shop_feeds():
    events = [{"introduced": "0"}, {"fixed": "2.5.0"}]
    twin = _record("pypi", "PYSEC-affected-py", "affected-py", events=events, aliases=["GHSA-affected-py"])
    rows = {eco: [_record(eco, f"GHSA-{one}", one, events=events) for one in names] for eco, names in HOMONYMS.items()}
    return _feeds() | {eco: _zip(*found, *([twin] if eco == "pypi" else [])) for eco, found in rows.items()}


@pytest.fixture(scope="module")
def shop(tmp_path_factory):
    """Read once by the readers of steps 1 to 4, with no model source: nothing of the project runs."""
    folder = tmp_path_factory.mktemp("shop")
    for name, text in SHOP.items():
        (folder / "project" / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / "project" / name).write_text(text, encoding="utf-8")
    manifest = folder / "map/manifest.sqlite"
    manifest.parent.mkdir()
    snapshot.read_project(folder / "project", manifest)
    pipeline.run(manifest, stop="find_modules", fast_scan=True)
    _update(folder / "advisories.sqlite3", _shop_feeds())
    return SimpleNamespace(record=step9.inputs(manifest), catalogue=folder / "advisories.sqlite3")


def _without(record, *facts):
    return {**record, "facts": {name: value for name, value in record["facts"].items() if name not in facts}}


def _named(rows):
    return {(row["ecosystem"], row["name"], row.get("version") or row.get("requirement")) for row in rows}


def test_every_package_of_the_shop_has_its_own_answer(shop):
    report = step9.replay(shop.record, REPO, shop.catalogue)
    assert {
        (row["ecosystem"], row["name"], row.get("version") or row.get("requirement")): (row["state"], row.get("origin"))
        for row in report["components"]
    } == ANSWERS
    assert {row["id"]: set(row["sources"]) for row in report["findings"]} == {
        "GHSA-affected": {"GHSA-affected"},
        "GHSA-aliased": {"GHSA-aliased"},
        "GHSA-affected-py": {"GHSA-affected-py", "PYSEC-affected-py"},
        "GHSA-affected-rs": {"GHSA-affected-rs"},
    }
    possible = {(row["name"], one["id"]) for row in report["unresolved"] for one in row["candidates"]}
    assert possible == {("left-open", "GHSA-left-open"), ("patched", "GHSA-patched"), ("ranged", "GHSA-ranged")}


def test_what_a_lockfile_adds_is_a_gain_and_each_possible_advisory_it_settles_is_no_loss(shop):
    """A revision that does not read `pnpm-lock.yaml`, `uv.lock` and `Cargo.lock`, then one that does."""
    sides = [_without(shop.record, "lockfiles", "node_lockfiles"), shop.record]
    delta = step9.compare(*(step9.replay(side, REPO, shop.catalogue) for side in sides))
    gained = {("crates", "affected-rs", "2.1.0"), ("pypi", "affected-py", "2.1.0")}
    for kind, sides in {"asked": [3, 5], "advisories": [2, 4]}.items():
        assert delta[kind]["sides"] == sides
        assert (_named(delta[kind]["lost"]), _named(delta[kind]["added"])) == (set(), gained)
    assert delta["records"] == [2, 5]  # PyPI says the same one twice, and it is one advisory
    assert {(row["name"], row["id"]): row["answered"] for row in delta["possible"]["lost"]} == {
        ("affected-rs", "GHSA-affected-rs"): {"engine/Cargo.toml": "2.1.0"},
        ("affected", "GHSA-affected"): {"kiosk/package.json": "2.1.0"},
    }
    [moved] = delta["advisories"]["reclassified"]
    assert moved["name"] == "affected" and moved["scope"] == [["runtime"], ["runtime"]]
    lost, added = moved["sites"]
    assert not lost
    assert {(site["role"], site["file"]) for site in added} == {
        ("locked", "kiosk/pnpm-lock.yaml"),
        ("declared", "kiosk/package.json"),
    }
    assert not list(step9.doubts(delta))


def test_what_a_side_no_longer_finds_is_a_doubt(shop):
    sides = [shop.record, _without(shop.record, "lockfiles", "node_lockfiles")]
    delta = step9.compare(*(step9.replay(side, REPO, shop.catalogue) for side in sides))
    assert sorted((why, row["name"]) for why, row in step9.doubts(delta)) == [
        ("advisory lost", "affected-py"),
        ("advisory lost", "affected-rs"),
        ("advisory no longer given to a file", "affected"),  # the shop front still has it, the kiosk does not
        ("release no longer asked about", "affected-py"),
        ("release no longer asked about", "affected-rs"),
    ]
    [kept] = delta["advisories"]["reclassified"]
    assert kept["gone"] == ["kiosk/package.json", "kiosk/pnpm-lock.yaml"]


def test_a_package_of_another_source_taken_for_the_public_one_is_a_doubt_both_ways(shop):
    """Only where the packages come from changes, and every homonym has an advisory."""
    known, unknown = (
        step9.replay(side, REPO, shop.catalogue) for side in (shop.record, _without(shop.record, "package_origins"))
    )
    found = list(step9.doubts(step9.compare(known, unknown)))
    assert {why for why, _ in found} == {"package of another source taken for the public one"}
    assert {(row["name"], row.get("id"), *row["elsewhere"]) for _, row in found} == {
        ("corporate", None, "https://corp.example"),
        ("corporate-py", None, "https://corp.example"),
        ("from-git", None, "https://git.example"),
        ("git-rs", None, "https://git.example"),
        ("member", "GHSA-member", "file:"),  # a request alone: the advisory is a possible one
        ("patched-rs", "GHSA-patched-rs", "file:"),
    }
    back = step9.compare(unknown, known)
    lost = {row["name"]: row["elsewhere"] for why, row in step9.doubts(back) if why == "advisory lost"}
    assert lost["corporate"] == ["https://corp.example"]  # and here the first side was wrong: its lockfile says so


def test_a_source_that_is_missing_leaves_its_ecosystem_unverified(shop, tmp_path):
    feeds = _shop_feeds()
    del feeds["crates"]
    _update(tmp_path / "advisories.sqlite3", feeds)
    report = step9.replay(shop.record, REPO, tmp_path / "advisories.sqlite3")
    [crate] = [row for row in report["components"] if row["name"] == "affected-rs"]
    assert crate["state"] == "missing_feed" and report["state"] == "partial" and report["gaps"]["missing_feed"] == 1
    assert step9.edition(tmp_path / "advisories.sqlite3")["feeds"]["crates"]["state"] == "missing"
    delta = step9.compare(step9.replay(shop.record, REPO, shop.catalogue), report)
    assert {why for why, row in step9.doubts(delta) if row["name"] == "affected-rs"} == {
        "advisory lost",
        "release no longer asked about",
    }


def test_the_step_of_the_first_side_says_the_same_of_the_same_record(shop, tmp_path):
    """Step 9 of `.35` needs no adapter: on what `.35` collects, the two differ in the scope and in the places alone."""
    if subprocess.run(["git", "-C", REPO, "cat-file", "-e", FIRST_SIDE], capture_output=True).returncode:
        pytest.skip(f"the checkout has no commit {FIRST_SIDE}")
    archive = subprocess.run(["git", "-C", REPO, "archive", FIRST_SIDE, "daodan"], capture_output=True, check=True)
    with tarfile.open(fileobj=io.BytesIO(archive.stdout)) as files:
        files.extractall(tmp_path, filter="data")
    record = _without(shop.record, "lockfiles", "node_lockfiles")
    delta = step9.compare(*(step9.replay(record, root, shop.catalogue) for root in (tmp_path, REPO)))
    for kind in ("asked", "advisories", "possible", "undecided", "cycles"):
        assert delta[kind]["sides"][0] == delta[kind]["sides"][1], kind
        assert not delta[kind]["lost"] and not delta[kind]["added"], kind
    moved = delta["advisories"]["reclassified"]
    assert moved and all(row["scope"] == [None, ["runtime"]] and not row["sites"][0] for row in moved)


def test_two_spellings_of_a_release_are_one(side, tmp_path, monkeypatch):
    catalogue = tmp_path / "advisories.sqlite3"
    _update(catalogue, _feeds())
    first = step9.replay(step9.inputs(side), REPO, catalogue)
    longer = {**ENVIRONMENT, "packages": {"app": {"our-lib": "1.9.0"}}}
    monkeypatch.setattr(engine_pass, "indexed_dependencies", lambda _: (longer, REFERENCES, True))
    delta = step9.compare(first, step9.replay(step9.inputs(side), REPO, catalogue))
    assert not any(delta[kind][way] for kind in ("asked", "advisories") for way in ("lost", "added"))


def test_an_ended_release_of_a_toolchain_that_is_lost_is_a_doubt(side, tmp_path):
    """Python and Node come from the toolchains alone: no other list of the comparison has them."""
    product = {"name": "python", "identifiers": [{"type": "purl", "id": "pkg:generic/python"}]}
    product["releases"] = [{"name": "3.13", "latest": {"name": "3.13.9"}, "isEol": True, "eolFrom": "2026-10-31"}]
    cycles = {"cycles": json.dumps({"total": 1, "result": [product]}).encode()}
    _update(tmp_path / "advisories.sqlite3", _feeds() | cycles)
    record = step9.inputs(side)
    less = _without(record, "toolchains")
    sides = [step9.replay(one, REPO, tmp_path / "advisories.sqlite3") for one in (record, less)]
    [(why, row)] = step9.doubts(step9.compare(*sides))
    assert (why, row["purl"], row["version"]) == ("ended or outdated release lost", "pkg:generic/python", "3.13.1")


def test_a_frozen_edition_answers_at_its_own_date(side, tmp_path):
    catalogue = tmp_path / "advisories.sqlite3"
    _update(catalogue, _feeds())
    record = step9.inputs(side)
    fresh, rows = step9.replay(record, REPO, catalogue), step9.edition(catalogue)["feeds"]
    with sqlite3.connect(catalogue) as db:
        db.execute("UPDATE feeds SET checked = checked - 30 * 86400, updated = updated - 30 * 86400")
    db.close()
    later = step9.replay(record, REPO, catalogue)
    assert later["components"] == fresh["components"] and later["findings"] == fresh["findings"]
    assert {row["state"] for row in later["feeds"].values()} == {"ready"}
    for feed, row in step9.edition(catalogue)["feeds"].items():
        assert (row["state"], row["rows_sha256"]) == ("ready", rows[feed]["rows_sha256"])


def test_a_broken_edition_is_an_error_and_never_an_answer_with_no_advisory(side, tmp_path):
    catalogue = tmp_path / "advisories.sqlite3"
    _update(catalogue, _feeds())
    record = step9.inputs(side)
    with sqlite3.connect(catalogue) as db:
        db.execute("DELETE FROM records WHERE feed='crates'")
    db.close()
    with pytest.raises(RuntimeError, match="incomplete local feed: crates"):
        step9.replay(record, REPO, catalogue)


def test_an_edition_is_its_rows_whoever_copies_or_reorders_them(tmp_path):
    def rows(name, *order):
        _update(tmp_path / name / "advisories.sqlite3", _feeds() | {"npm": _zip(*order)})
        return step9.edition(tmp_path / name / "advisories.sqlite3")

    one, two = (_record("npm", ident, "tool", versions=["1.0.0"]) for ident in ("GHSA-one", "GHSA-two"))
    first, turned, less = rows("first", one, two), rows("turned", two, one), rows("less", one)
    digests = [{feed: row["rows_sha256"] for feed, row in found["feeds"].items()} for found in (first, turned, less)]
    assert digests[0] == digests[1]
    assert {feed for feed in digests[0] if digests[0][feed] != digests[2][feed]} == {"npm"}
    catalog.copy_catalog(tmp_path / "first/advisories.sqlite3", tmp_path / "copy/advisories.sqlite3")
    assert step9.edition(tmp_path / "copy/advisories.sqlite3")["feeds"] == first["feeds"]
    assert first["feeds"]["npm"]["from"] == [
        {"source": "GHSA", "rows": 2, "title": "GitHub Advisory Database", "licence": "CC-BY-4.0"}
        | {"address": "https://github.com/advisories"}
    ]


def _said(components, unresolved=()):
    return {"components": components, "unresolved": list(unresolved), "findings": [], "releases": [], "gaps": {}}


@pytest.mark.parametrize(
    ("ecosystem", "request_", "read", "settled"),
    [("npm", "7.0.6", True, True), ("npm", "7.0.6", False, False), ("npm", "^7.0.0", True, False), ("crates", "7.0.6", True, False)],
)
def test_only_a_request_for_one_release_is_answered_from_another_file(ecosystem, request_, read, settled):
    """`pnpm.overrides` pins a release that a lockfile of another folder holds. For Cargo `7.0.6` is a range. A file that
    the second side no longer reads took its request with it: the release of another project is no answer to it."""
    tool = {"ecosystem": ecosystem, "name": "cross-spawn"}
    asked = {"kind": "declared", "path": "package.json", "requirement": request_}
    lock = {"kind": "locked", "path": "web/pnpm-lock.yaml"}
    held = {**tool, "version": "7.0.6", "state": "checked", "evidence": [lock]}
    before = _said(
        [{**tool, "requirement": request_, "state": "unresolved_version", "evidence": [asked]}, held],
        [{**tool, "requirement": request_, "evidence": asked, "candidates": [{"id": "GHSA-x", "malware": False}]}],
    )
    other = {**tool, "name": "left-pad", "requirement": "*", "state": "unresolved_version", "evidence": [asked]}
    delta = step9.compare(before, _said([held, *([other] if read else [])]))
    assert [row["id"] for row in delta["possible"]["lost"]] == ["GHSA-x"]
    assert not list(step9.doubts(delta)) if settled else [why for why, _ in step9.doubts(delta)]


def test_a_request_that_one_file_no_longer_makes_is_a_doubt_until_a_release_answers_it():
    tool = {"ecosystem": "npm", "name": "cross-spawn"}
    sites = [{"kind": "declared", "path": f"{one}/package.json", "requirement": "^7.0.0"} for one in ("shop", "kiosk")]

    def asks(sites, *held):
        request = {**tool, "requirement": "^7.0.0"}
        possible = [{**request, "evidence": site, "candidates": [{"id": "GHSA-x", "malware": False}]} for site in sites]
        return _said([{**request, "state": "unresolved_version", "evidence": sites}, *held], possible)

    delta = step9.compare(asks(sites), asks(sites[:1]))
    [(why, row)] = step9.doubts(delta)
    assert (why, row["gone"]) == ("possible advisory no longer given to a file", ["kiosk/package.json"])
    answer = {**tool, "version": "7.0.6", "state": "checked", "evidence": sites[1:]}
    for before, after in ((asks(sites), asks(sites[:1], answer)), (asks(sites[:1]), asks(sites))):
        delta = step9.compare(before, after)
        assert not delta["possible"]["reclassified"] and not list(step9.doubts(delta))


def test_a_public_release_for_a_private_request_is_a_doubt():
    """The first side knows the request alone, the second the release of a lockfile and no longer where it comes from."""
    pay = {"ecosystem": "npm", "name": "@acme/pay", "evidence": [{"kind": "declared", "path": "web/package.json"}]}
    private = {**pay, "requirement": "^2.0.0", "state": "unsupported_source", "origin": "https://corp.example"}
    public = {**pay, "version": "2.1.0", "state": "checked"}
    [(why, row)] = step9.doubts(step9.compare(_said([private]), _said([public])))
    assert (why, row["elsewhere"]) == ("package of another source taken for the public one", ["https://corp.example"])


def test_an_ended_release_that_leaves_one_of_its_files_is_a_doubt():
    def ended(*files):
        node = {"purl": "pkg:generic/node", "version": "16.20.0", "cycle": "16", "eol": True, "newer": "16.20.2"}
        return {**_said([]), "releases": [{**node, "evidence": [{"kind": "toolchain", "path": one}]} for one in files]}

    files = ("till/.nvmrc", "web/.nvmrc", "web/package.json")
    for gone in files:
        [(why, row)] = step9.doubts(step9.compare(ended(*files), ended(*(one for one in files if one != gone))))
        assert (why, row["gone"]) == ("ended or outdated release no longer given to a file", [gone])
        assert not list(step9.doubts(step9.compare(ended(gone), ended(*files))))


@pytest.mark.parametrize(
    "said", [{"severity": "LOW", "fixed": ["2.5.0"]}, {"severity": "HIGH", "fixed": []}, None], ids=["severity", "fixed", "record"]
)
def test_an_advisory_that_no_longer_says_the_same_is_a_doubt(said):
    pay = {"ecosystem": "npm", "name": "pay", "version": "2.1.0"}
    held = {**pay, "state": "checked", "evidence": [{"kind": "locked", "path": "web/package-lock.json"}]}
    high = {"severity": "HIGH", "fixed": ["2.5.0"]}

    def found(**sources):
        return {**_said([held]), "findings": [{**pay, "id": "GHSA-x", "malware": False, "sources": sources}]}

    before = found(first=high, second=high)
    after = found(first=high, **({"second": said} if said else {}))
    assert [why for why, _ in step9.doubts(step9.compare(before, after))] == [
        "advisory with another severity, fixed release or record"
    ]
    assert not list(step9.doubts(step9.compare(before, before)))


HEAD = subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True, encoding="utf-8").stdout.strip()


@pytest.fixture
def run(shop, tmp_path, monkeypatch):
    """The command on the logs of a driver, with the shop's catalogue as the frozen edition."""
    monkeypatch.setattr(step9_pairs, "EDITION", tmp_path / "catalogue.json")
    step9_pairs.EDITION.write_text(json.dumps(step9.edition(shop.catalogue)))

    def log(run, case, arm, **side):
        kept = {"case": case, "order": "ab", "arm": arm, "project": {"commit": "1" * 40}, "pin": {"commit": HEAD}}
        folder = tmp_path / "logs" / run
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{case}.step9-{arm}.log").write_text(json.dumps({**kept, **side}))

    def command(*more, catalogue=shop.catalogue):
        out = tmp_path / "out"
        where = ["--a", REPO, "--b", REPO, "--catalogue", catalogue, "--out", out, *more, tmp_path / "logs"]
        code = step9_pairs.main([str(one) for one in where])
        files = [(out / name).open(encoding="utf-8") for name in ("pairs.csv", "changes.csv")]
        return code, *(list(csv.DictReader(file)) for file in files)

    return SimpleNamespace(log=log, command=command, tmp=tmp_path)


def test_a_pair_has_its_counts_at_each_level_and_each_change_the_level_it_comes_from(run, shop, capsys):
    run.log("one", "shop", "a", state="ran", inputs=_without(shop.record, "lockfiles", "node_lockfiles"))
    run.log("one", "shop", "b", state="ran", inputs=shop.record)
    register = run.tmp / "corpus.csv"
    text = 'caso,nomi,sha256_catalogo,esito_passo_9\r\nshop,"1,2",,\r\n'
    register.write_bytes(text.encode("utf-8-sig"))
    assert run.command("--register", register)[0] == 0
    assert capsys.readouterr().out.strip() == "1 pairs compared, 0 doubts, 0 incomplete"
    register.write_bytes(f"{text}kept,3,,\r\n".encode("utf-8-sig"))
    code, pairs, changes = run.command("--register", register)
    said = capsys.readouterr().out.splitlines()  # a case with no pair at hand is named, and keeps the command from 0
    assert code == 1 and said == ["1 pairs compared, 0 doubts, 0 incomplete", "1 cases of the register have no record: kept"]
    shown = ("level", "asked_a", "asked_b", "advisories_added", "records_b")
    assert [tuple(row[name] for name in shown) for row in pairs] == [
        ("engine", "3", "3", "0", "2"),
        ("collection", "3", "5", "2", "5"),
        ("product", "3", "5", "2", "5"),
    ]
    assert all(float(row["step9_seconds_b"]) > 0 for row in pairs)
    [gain] = [row for row in changes if row["kind"] == "advisories" and row["name"] == "affected-py"]
    assert (gain["comes_from"], gain["change"], gain["version"], gain["doubt"]) == ("collection", "added", "2.1.0", "")
    records = ("GHSA-affected-py", "PYSEC-affected-py")
    assert gain["records"] == "; ".join(f"{one} severity not said fixed in 2.5.0" for one in records)
    assert "locked till/uv.lock" in gain["sites"] and "declared till/pyproject.toml" in gain["sites"]
    digest = step9.edition(shop.catalogue)["file_sha256"]
    said = "confrontato, componenti 3->5 (-0 +2), avvisi 2->4 (-0 +2), possibili 5->3 (-2 +0), dubbi 0"
    text = f'caso,nomi,sha256_catalogo,esito_passo_9\r\nshop,"1,2",{digest},"{said}"\r\nkept,3,,\r\n'
    assert (run.tmp / "out/register.csv").read_bytes() == text.encode("utf-8-sig")


def test_a_doubt_or_a_pair_that_is_not_whole_keeps_the_command_from_ending_well(run, shop, capsys):
    assert run.command()[0] == 1  # no pair is no proof
    less = _without(shop.record, "lockfiles", "node_lockfiles")
    run.log("one", "shop", "a", state="ran", inputs=shop.record)
    run.log("one", "shop", "b", state="ran", inputs=less)
    code, _, changes = run.command()
    assert code == 1 and "1 pairs compared, 5 doubts, 0 incomplete" in capsys.readouterr().out
    lost = [row for row in changes if row["kind"] == "advisories" and row["change"] == "lost"]
    assert len(lost) == 2 and {row["doubt"] for row in lost} == {"advisory lost"}
    for case, side in {
        "fell": {"state": "failed", "cause": "ValueError: no module evidence"},
        "moved": {"state": "ran", "inputs": less, "pin": {"commit": "2" * 40}},
        "other": {"state": "ran", "inputs": less, "project": {"commit": "2" * 40}},
        "broken": {"state": "ran", "inputs": {**less, "stack": {"modules": [1]}}},
    }.items():
        run.log("one", case, "a", state="ran", inputs=less)
        run.log("one", case, "b", **side)
    run.log("one", "alone", "a", state="ran", inputs=less)
    for arm in "ab":
        run.log("one", "cut", arm, state="ran", inputs=less)
    cut = run.tmp / "logs/one/cut.step9-b.log"
    cut.write_bytes(cut.read_bytes()[:-9])
    code, pairs, _ = run.command()
    assert code == 1 and "1 pairs compared, 5 doubts, 6 incomplete" in capsys.readouterr().out
    causes = {row["case"]: row["cause"] for row in pairs if row["state"] == "incomplete"}
    assert causes.pop("broken") and causes.pop("cut").startswith("b: unreadable cut.step9-b.log: ")
    assert causes == {
        "alone": "b: no record",
        "fell": "b: failed ValueError: no module evidence",
        "moved": f"b: measured at {'2' * 40}",
        "other": "two commits of the project",
    }


def test_a_case_measured_again_counts_once_and_never_by_choice(run, shop):
    run.log("one", "shop", "a", state="ran", inputs=shop.record)
    run.log("one", "shop", "b", state="not_run")
    for arm in "ab":
        run.log("two", "shop", arm, state="ran", inputs=shop.record)
    code, pairs, _ = run.command()
    assert code == 0 and {row["state"] for row in pairs} == {"compared"}
    run.log("two", "half", "a", state="ran", inputs=shop.record)
    assert run.command()[0] == 1  # with no doubt, a pair still to measure is enough
    for arm in "ab":
        run.log("three", "shop", arm, state="ran", inputs=shop.record)
    with pytest.raises(ValueError, match="shop: 2 complete pairs"):
        run.command()


def test_another_edition_of_the_catalogue_is_refused(run, shop, tmp_path, capsys):
    _update(tmp_path / "other/advisories.sqlite3", _feeds())
    with pytest.raises(SystemExit):
        run.command(catalogue=tmp_path / "other/advisories.sqlite3")
    assert "is not the edition of catalogue.json" in capsys.readouterr().err
