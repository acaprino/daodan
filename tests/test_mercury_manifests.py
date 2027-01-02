"""Read the declarations of the verified snapshot without a report, registry or project execution."""
import json

import pytest

from daodan.core import mercury, premap, stack_analyser, stack_recognition
from daodan.core.premap import mercury_manifests, npm_lock, stack_packages
from test_security_sources import record


def test_only_constraint_fields_count_even_when_another_value_matches(tmp_path):
    _, facts = record(tmp_path, {
        "package.json": {"description": ">=7", "engines": {"node": ">=18"}},
        "web/package.json": {"description": ">=18"},
        "pyproject.toml": '# python = "^3.10"\n',
        "pubspec.yaml": "description: '>=3'\nenvironment:\n  sdk: '>=3'\n",
        "app/Pipfile": '[requires]\npython_full_version = "3.13.4"\n',
        "rust-toolchain.toml": '[toolchain]\nchannel = "1.90.0"\n',
        ".tool-versions": "nodejs 22 # release\npython 3.13 3.12\n",
        ".prototools": 'bun = "1.3.2"\n',
        "mise.toml": '[tools]\ngo = {version = "1.23.1"}\n',
    }, (mercury_manifests,))
    assert {(t["tool"], t["version"], t["declared_in"]) for t in facts["toolchains"]} == {
        ("node", ">=18", "package.json"), ("dart", ">=3", "pubspec.yaml"),
        ("python", "3.13.4", "app/Pipfile"), ("rust", "1.90.0", "rust-toolchain.toml"),
        ("node", "22", ".tool-versions"), ("python", "3.13", ".tool-versions"),
        ("python", "3.12", ".tool-versions"), ("bun", "1.3.2", ".prototools"), ("go", "1.23.1", "mise.toml")}


def test_mise_installs_a_tool_from_the_registry_of_a_package_manager(tmp_path):
    """`<backend>:<name>` is that package, and `core:` a tool mise has built in. Two numbers are the newest release that
    starts with them, three that one: each as a manifest of the ecosystem says it."""
    _, facts = record(tmp_path, {
        "mise.toml": '''[tools]
"core:node" = "24"
go = "1.26"
"npm:shop-types" = "16.0.0"
"npm:@shop/cli" = ["3.1", "latest"]
"pipx:shop-scan" = {version = "1.185.0", uvx_args = "--python 3.12"}
"pypi:shop-lint[extras=jupyter]" = "24"
"cargo:shop-sql" = {version = "0.23.5", features = ["postgres"]}
"gem:shop-cop" = "1.80.0"
"dotnet:Shop.Tool" = "6.0.5"
"npm:shop-next" = "prefix:1.20"
''', "docs/.tool-versions": "npm:shop-docs 2.0.0 # the site\n"}, (mercury_manifests,))
    assert {(p["ecosystem"], p["name"], p.get("version"), p["declared_in"]) for p in facts["packages"]} == {
        ("npm", "shop-types", "16.0.0", "mise.toml"), ("npm", "@shop/cli", "3.1.*", "mise.toml"),
        ("npm", "@shop/cli", "latest", "mise.toml"), ("pypi", "shop-scan", "1.185.0", "mise.toml"),
        ("pypi", "shop-lint", "24.*", "mise.toml"), ("crates", "shop-sql", "=0.23.5", "mise.toml"),
        ("rubygems", "shop-cop", "1.80.0", "mise.toml"), ("nuget", "Shop.Tool", "6.0.5", "mise.toml"),
        ("npm", "shop-next", None, "mise.toml"), ("npm", "shop-docs", "2.0.0", "docs/.tool-versions")}
    assert {p["group"] for p in facts["packages"]} == {"tools"}
    assert {(t["tool"], t["version"]) for t in facts["toolchains"]} == {("node", "24"), ("go", "1.26")}


@pytest.mark.parametrize("name, options", [
    # a repository, an archive or a path in the place of a name of the registry
    ("npm:git+https://example.test/shop.git", ""), ("npm:github:acme/shop", ""), ("npm:https://example.test/shop.tgz", ""),
    ("pypi:acme/shop", ""), ("pypi:git+https://example.test/shop", ""), ("cargo:acme/shop", ""),
    ("cargo:https://example.test/shop", ""), ("spm:acme/Shop", ""),
    ("go:example.test/shop/cmd/shop", ""),  # a program of a module, whose own path only the proxy tells
    ("aqua:acme/shop", ""), ("github:acme/shop", ""), ("ubi:acme/shop", ""), ("http:shop", ""), ("conda:shop", ""),
    ("asdf:acme/shop", ""), ("vfox:acme/shop", ""),
    # the package of another registry, which has the name of a public one and is not it
    ("pypi:shop", ", registry_url = 'https://pypi.example.test/{}/json'"), ("gem:shop", ", source = 'https://gems.example.test'")])
def test_a_tool_that_mise_takes_from_elsewhere_names_no_package(tmp_path, name, options):
    _, facts = record(tmp_path, {"mise.toml": f'[tools]\nnode = "24"\n"{name}" = {{version = "1.2.3"{options}}}\n'},
                      (mercury_manifests,))
    assert not facts.get("packages")
    assert [(t["tool"], t["version"]) for t in facts["toolchains"]] == [("node", "24")]


def test_the_long_term_line_an_nvmrc_names_is_a_constraint(tmp_path):
    _, facts = record(tmp_path, {
        ".nvmrc": "lts/hydrogen # the line of Electron\n", "docs/.nvmrc": "lts/*\n", "old/.nvmrc": "lts/-1\n",
        "a/.nvmrc": "https://example.test/node\n", "b/.nvmrc": "../lts/iron\n", "c/.nvmrc": "lts/../../iron\n",
    }, (mercury_manifests,))
    assert {(t["tool"], t["version"], t["declared_in"]) for t in facts["toolchains"]} == {
        ("node", "lts/hydrogen", ".nvmrc"), ("node", "lts/*", "docs/.nvmrc"), ("node", "lts/-1", "old/.nvmrc")}


def test_parse_failures_are_local_and_redacted(tmp_path):
    _, facts = record(tmp_path, {"package.json": "{", "pyproject.toml": "[bad secret", ".nvmrc": "22"},
                      (npm_lock, mercury_manifests))
    assert [(t["tool"], t["version"]) for t in facts["toolchains"]] == [("node", "22")]
    assert {g["path"] for g in facts["gaps"] if g["kind"] == "manifest_unreadable"} == {
        "package.json", "pyproject.toml"}
    assert "bad secret" not in json.dumps(facts)


def test_deno_jsr_is_not_npm_and_python_recipes_are_never_loaded(tmp_path):
    marker = tmp_path / "ran"
    _, facts = record(tmp_path, {
        "deno.jsonc": '{"imports":{"one":"npm:@scope/one@^1.0/sub","two":"jsr:@scope/two@2","no":"./x.ts"}}',
        "conanfile.py": f'open({str(marker)!r}, "w")\nclass Demo(ConanFile):\n'
                        '    requires = "fmt/10.2.1"\n    def requirements(self):\n        self.requires("zlib/1.3")\n',
        "renovate.json": {"extends": ["github>org/preset"]},
    }, (mercury_manifests,), lambda *_: (_ for _ in ()).throw(AssertionError("unexpected command")))
    assert not marker.exists()
    assert {(p["ecosystem"], p["name"], p["version"]) for p in facts["packages"]} == {
        ("npm", "@scope/one", "^1.0"), ("jsr", "@scope/two", "2"),
        ("conan", "fmt", "10.2.1"), ("conan", "zlib", "1.3")}


def test_image_digest_is_not_the_runtime_version_and_aliases_are_local(tmp_path):
    digest = "sha256:" + "a" * 64
    _, facts = record(tmp_path, {
        "Dockerfile": f"FROM node:22-alpine@{digest} AS build\nFROM build\n",
        "Dockerfile.dockerignore": "FROM python:3.13\n",
        "{{cookiecutter.name}}/compose.yml": "services:\n  app:\n    image: python:3.13\n",
    }, (mercury_manifests,))
    [image] = facts["packages"]
    assert (image["name"], image["version"], image["digest"]) == ("node", "22-alpine", digest)
    assert [t["version"] for t in facts["toolchains"]] == ["22"]


def test_an_earthfile_gives_the_images_its_targets_start_from(tmp_path, monkeypatch):
    """Earthly takes a word with a `+` for a target of this file, of another folder or of another repository, and any other
    word after `FROM` or `--pull` for an image. An `ARG` in the tag leaves the image without a version, as in a Dockerfile."""
    files = {"shop/Earthfile": """VERSION 0.8
IMPORT ./lib AS lib
FROM --platform=linux/amd64 alpine:3.21  # for the targets without one of their own
ARG --global RELEASE=1.90

deps:
    FROM "golang:1.24.2-alpine"
    SAVE IMAGE --push shop/deps:latest

api:
    FROM +deps
    RUN echo "
FROM ruby:3.4
" > Dockerfile

plugin:
    FROM \\
        rust:$RELEASE
    BUILD ./web+dist

check:
    ARG BASE=node:22
    FROM $BASE
    FROM ../tools+lint
    FROM lib+base
    FROM github.com/acme/shop:v2+image
    WITH DOCKER --load shop/api:test=+api --pull postgres:17.2 --pull registry.example.test:5000/shop/mail:2
        RUN docker run shop/api:test
    END

empty:
    FROM scratch

image:
    FROM DOCKERFILE -f Dockerfile .
""", "Earthfile.md": "FROM node:22\n", "docs/Earthfile": "VERSION 0.8\nsite:\n    FROM node:22\n    IF [ -f index.md ]\n"}
    manifest, facts = record(tmp_path, files, (mercury_manifests,))
    images = {("alpine", "3.21"), ("golang", "1.24.2-alpine"), ("rust", None), ("postgres", "17.2"),
              ("registry.example.test:5000/shop/mail", "2")}
    assert {(p["name"], p.get("version")) for p in facts["packages"]} == images
    assert [(t["tool"], t["version"], t["declared_in"]) for t in facts["toolchains"]] == [("go", "1.24.2", "shop/Earthfile")]
    assert [gap["path"] for gap in facts["gaps"] if gap["kind"] == "manifest_unreadable"] == ["docs/Earthfile"]
    monkeypatch.setattr(stack_analyser, "run", lambda *a, **kw: {
        "childs": [], "evidence": [], "mentions": [], "hostGaps": [], "declarations": []})
    stack_recognition.ensure(manifest)  # the scan reads no Earthfile: what it names there does not depend on one
    assert {(p["name"], p.get("version")) for p in premap.write(manifest, sources=(mercury_manifests,))["packages"]} == images


def test_the_scan_gives_the_images_of_a_dockerfile_the_host_grammar_refuses(tmp_path, monkeypatch):
    digest = "sha256:" + "b" * 64
    manifest, alone = record(tmp_path, {
        "Dockerfile": "ARG CI=\nFROM python:3.14-slim\nCOPY --link . .\n",  # BuildKit takes an empty default
        "api/Dockerfile.gpu": "ARG V=1.27\nFROM golang:${V}\n",
        "base/Dockerfile": f"ARG CI=\nFROM gcr.io/acme/base@{digest}\n",
        "empty/Dockerfile": "ARG CI=\nFROM scratch\n",
        "test/dockerfile-copy.test.js": "const text = `\nFROM ruby:3.4\n`\n",
    }, (mercury_manifests,))
    unreadable = lambda facts: {gap["path"] for gap in facts["gaps"] if gap["kind"] == "manifest_unreadable"}
    assert unreadable(alone) == {"Dockerfile", "base/Dockerfile", "empty/Dockerfile"} and not alone.get("toolchains")
    rows = (("python", "Dockerfile", "3.14-slim"), ("golang", "api/Dockerfile.gpu", "1.27"),
            ("gcr.io/acme/base", "base/Dockerfile", digest))
    monkeypatch.setattr(stack_analyser, "run", lambda *a, **kw: {
        "childs": [], "evidence": [], "mentions": [], "hostGaps": [], "declarations": [
            {"type": "docker", "name": name, "path": path, "version": version, "source": "stack-analyser"}
            for name, path, version in rows]})
    stack_recognition.ensure(manifest)
    assert premap.state(manifest, (mercury_manifests,))["state"] == "stale"
    facts = premap.write(manifest, sources=(mercury_manifests, stack_packages))
    assert not unreadable(facts)
    assert {(t["tool"], t["version"], t["declared_in"]) for t in facts["toolchains"]} == {
        ("python", "3.14", "Dockerfile"), ("go", "1.27", "api/Dockerfile.gpu")}
    assert {(p["name"], p.get("version"), p.get("digest"), p["declared_in"]) for p in facts["packages"]} == {
        ("python", "3.14-slim", None, "Dockerfile"), ("golang", "1.27", None, "api/Dockerfile.gpu"),
        ("gcr.io/acme/base", digest, digest, "base/Dockerfile")}


@pytest.mark.parametrize("images", ([], [("golang", "web/Dockerfile", "1.27")]))  # a scan that names no image is a scan
def test_a_dockerfile_follows_the_scan_that_read_it(tmp_path, monkeypatch, images):
    """The scan says which file is a Dockerfile, as BuildKit does, and which images it names. The grammar says it only for
    a file the scan leaves out, as the folder of the documentation."""
    refused = {"Dockerfile": "FROM node:22.1.0 build\nRUN npm ci\n", "api/Dockerfile-py3.12": "FROM python:3.12 build\n"}
    manifest, _ = record(tmp_path, {
        **refused, "web/Dockerfile": "FROM golang:1.27\n", "jobs/Dockerfile": "FROM ruby:3.4\n",
        "api/dockerfile.py": "from fastapi import APIRouter\n", "shop/Dockerfile.md": "From the shop, run it.\n",
        "docs/Dockerfile": "FROM python:3.13\n", "docs/Dockerfile.j2": "FROM node:{{ node }} AS web\n"}, (mercury_manifests,))
    monkeypatch.setattr(stack_analyser, "run", lambda *a, **kw: {
        "childs": [], "evidence": [], "mentions": [], "hostGaps": [], "declarations": [
            {"type": "docker", "name": name, "path": path, "version": version, "source": "stack-analyser"}
            for name, path, version in images],
        "readerGaps": [{"path": path, "reason": "invalid-or-unsupported"} for path in refused]})
    stack_recognition.ensure(manifest)
    assert premap.state(manifest, (mercury_manifests,))["state"] == "stale"
    facts = premap.write(manifest, sources=(mercury_manifests, stack_packages))
    assert {gap["path"] for gap in facts["gaps"] if gap["kind"] == "manifest_unreadable"} == {*refused, "docs/Dockerfile.j2"}
    declared = sorted([("python", "docs/Dockerfile", "3.13"), *images])
    assert sorted((p["name"], p["declared_in"], p["version"]) for p in facts["packages"]) == declared
    assert sorted(t["declared_in"] for t in facts["toolchains"]) == sorted(path for _, path, _ in declared)


def test_an_image_that_a_build_only_copies_from_is_no_second_version_of_a_runtime(tmp_path, monkeypatch):
    """The code runs on the images a Dockerfile starts from. A file taken from `node:16` is no other Node of the project,
    whose two versions would stop its installation. A tool that no `FROM` gives is one the build needs."""
    manifest, _ = record(tmp_path, dict.fromkeys(("Dockerfile", "old/Dockerfile", "tools/Dockerfile"), "FROM scratch\n"),
                         (mercury_manifests,))
    monkeypatch.setattr(stack_analyser, "run", lambda *a, **kw: {
        "childs": [], "evidence": [], "mentions": [], "hostGaps": [], "declarations": [
            {"type": "docker", "name": name, "path": path, "source": "stack-analyser", **said} for path, name, said in (
                ("Dockerfile", "node", {"version": "16", "group": "COPY"}), ("Dockerfile", "node", {"version": "22.1.0"}),
                ("old/Dockerfile", "python", {}), ("old/Dockerfile", "python", {"version": "3.9", "group": "RUN"}),
                ("tools/Dockerfile", "alpine", {"version": "3.20"}),
                ("tools/Dockerfile", "golang", {"version": "1.27", "group": "COPY"}))]})
    stack_recognition.ensure(manifest)
    facts = premap.write(manifest, sources=(mercury_manifests,))
    assert {(t["tool"], t["version"], t["declared_in"]) for t in facts["toolchains"]} == {
        ("node", "22.1.0", "Dockerfile"), ("go", "1.27", "tools/Dockerfile")}


def images_of(tmp_path, monkeypatch, files, declared):
    """The rows of the images in a fast scan, `declared` the declarations of Mercury: (path, name, version)."""
    manifest, _ = record(tmp_path, files, (mercury_manifests,))
    monkeypatch.setattr(stack_analyser, "run", lambda *a, **kw: {
        "childs": [], "evidence": [], "mentions": [], "hostGaps": [], "declarations": [
            {"type": "docker", "name": name, "path": path, "version": version, "source": "stack-analyser"}
            for path, name, version in declared]})
    stack_recognition.ensure(manifest)
    facts = premap.write(manifest, sources=(mercury_manifests, stack_packages))
    assert not any(row.get("conflicts") for row in facts["packages"])
    return facts, sorted((row["declared_in"], row["name"], row["version"], row.get("digest"),
                          [source.partition("@")[0] for source in row["sources"]]) for row in facts["packages"])


def test_two_images_of_one_name_in_a_dockerfile_are_two_rows_each_with_its_digest(tmp_path, monkeypatch):
    """A build stage and the one that runs take two tags of one image. Mercury alone read them: nobody signs as a second
    source of what it copies from there."""
    jdk, jre = "sha256:" + "a" * 64, "sha256:" + "b" * 64
    facts, rows = images_of(tmp_path, monkeypatch, {
        "Dockerfile": f"FROM eclipse-temurin:24-jdk@{jdk} AS build\nFROM eclipse-temurin:24-jre@{jre}\n"},
        [("Dockerfile", "eclipse-temurin", f"24-jdk@{jdk}"), ("Dockerfile", "eclipse-temurin", f"24-jre@{jre}")])
    assert rows == [("Dockerfile", "eclipse-temurin", "24-jdk", jdk, ["stack-analyser"]),
                    ("Dockerfile", "eclipse-temurin", "24-jre", jre, ["stack-analyser"])]
    assert [(tool["tool"], tool["version"]) for tool in facts["toolchains"]] == [("java", "24")]


def test_the_digest_of_an_image_is_apart_from_its_tag_wherever_it_stands(tmp_path, monkeypatch):
    """Also in the `container:` of a workflow, which only Mercury reads, and in a Compose file, which two readers read. An
    image with its digest alone has it as its version too, and one without a digest has none."""
    digest = "sha256:" + "c" * 64
    _, rows = images_of(tmp_path, monkeypatch, {
        "Dockerfile": f"FROM gcr.io/acme/base@{digest}\n",
        "compose.yml": f"services:\n  db:\n    image: postgres:17@{digest}\n",
        ".github/workflows/ci.yml": f"jobs:\n  test:\n    container: alpine:3.24@{digest}\n"},
        [(".github/workflows/ci.yml", "alpine", f"3.24@{digest}"), (".github/workflows/ci.yml", "ubuntu", "24.04"),
         ("Dockerfile", "gcr.io/acme/base", digest), ("compose.yml", "postgres", f"17@{digest}")])
    assert rows == [(".github/workflows/ci.yml", "alpine", "3.24", digest, ["stack-analyser"]),
                    (".github/workflows/ci.yml", "ubuntu", "24.04", None, ["stack-analyser"]),
                    ("Dockerfile", "gcr.io/acme/base", digest, digest, ["stack-analyser"]),
                    ("compose.yml", "postgres", "17", digest, ["mercury-manifests", "stack-analyser"])]


def test_the_name_of_a_dockerfile_goes_on_in_any_way_and_its_content_decides(tmp_path):
    """Without a scan. A name as `Dockerfile-py3.12` has nothing of a file's extension, and a file about a Dockerfile, which
    has the extension of another language, is no Dockerfile that nothing can read."""
    named = ("Dockerfile-py3.12", "docker/Dockerfile-ubuntu22.04", "Dockerfile-dev.amd64", "dockerfile-node-18.x",
             "Containerfile-f41.1", "Dockerfile.go", "web.Containerfile")
    about = {"Dockerfile.md": "# The image\n\nFROM node:22.1.0\n\nThe shop runs on it.\n",
             "dockerfile.py": "from shop import orders\n",
             "test/dockerfile-copy.test.js": "const text = `\nFROM ruby:3.4\n`\n",
             "Dockerfile-py3.12.dockerignore": "FROM ruby:3.4\n"}
    refused = {"Dockerfile-alpine3.19": "FROM node:22.1.0 build\n", "Dockerfile.j2": "FROM node:{{ node }} AS web\n"}
    _, facts = record(tmp_path, {**dict.fromkeys(named, "FROM python:3.12-slim\n"), **about, **refused}, (mercury_manifests,))
    assert {(p["declared_in"], p["name"], p["version"]) for p in facts["packages"]} == {
        (path, "python", "3.12-slim") for path in named}
    assert {(t["declared_in"], t["tool"], t["version"]) for t in facts["toolchains"]} == {
        (path, "python", "3.12") for path in named}
    assert {gap["path"] for gap in facts["gaps"] if gap["kind"] == "manifest_unreadable"} == set(refused)


def test_unsafe_locations_are_not_trusted_even_with_a_valid_lock_path():
    path = "package-lock.json"
    for location in ("../node_modules/pkg", "node_modules/../pkg", "node_modules/pkg/other", "/node_modules/pkg"):
        gaps = []
        row = {"path": path, "nodes": [{"location": location, "name": "pkg", "version": "1"}], "skipped": 0}
        assert not mercury.facts({"npmLocks": [row]}, {path}, gaps, premap.stack_packages.NAME)
        assert [g["kind"] for g in gaps] == ["evidence_malformed"]


def test_a_request_of_an_npm_lock_enters_with_its_place_and_range_only():
    path = "package-lock.json"
    request = {"location": "", "group": "peerDependencies", "name": "pkg", "range": "^1 || ^2"}

    def read(changes):
        gaps = []
        row = {"path": path, "nodes": [], "skipped": 0, "requests": [{**request, **changes}]}
        return mercury.facts({"npmLocks": [row]}, {path}, gaps, premap.stack_packages.NAME), [g["kind"] for g in gaps]

    assert read({}) == ({"npm_selections": [{"path": path, "requests": [request]}]}, [])
    for changes in ({"location": "../web"}, {"group": "engines"}, {"name": "https://host"}, {"text": "^1"},
                    {"range": "https://user:secret@host/pkg.tgz"}):
        assert read(changes) == ({}, ["evidence_malformed"])
