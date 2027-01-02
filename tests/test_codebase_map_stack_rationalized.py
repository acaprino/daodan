"""Task 3: Rationalized Step 2 (`stack`) — per-module frameworks, libraries, services, tools across concrete, logical, and virtual modules."""
from __future__ import annotations

import gzip
import json
from pathlib import Path
import shutil
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from jvm_answers import gradle_answer, maven_answer

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core import modules  # noqa: E402
from daodan.core import premap  # noqa: E402
from daodan.core import registry_build  # noqa: E402
from daodan.core import service_registry  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core import stack_analyser  # noqa: E402
from daodan.core import stack_recognition  # noqa: E402
from daodan.core import technologies  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
if str(HERE / "tests/fixtures/benchmarks/project-model") not in sys.path:
    sys.path.insert(0, str(HERE / "tests/fixtures/benchmarks/project-model"))
import score  # noqa: E402


READERS = tuple(s for s in premap.SOURCES if not hasattr(s, "commands"))


def _model(tool, **facts):
    """Supply a model's facts to the real join. The file readers still provide each package and its version."""
    return SimpleNamespace(NAME=tool.NAME, VERSION="fixture", RANK="model", run=lambda context: {"facts": facts})


def _npm(names, **facts):
    return _model(premap.npm, units=[
        {"kind": "npm-package", "root": root, "name": name, "manifest": (Path(root) / "package.json").as_posix()}
        for root, name in names.items()
    ], **facts)


def _git_project(root: Path, files: dict[str, str]) -> Path:
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    for cmd in (["git", "init", "-q"], ["git", "add", "-A"],
                ["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init"]):
        subprocess.run(cmd, cwd=root, check=True, capture_output=True)
    return root


def test_distributed_registry_names_jvm_dotnet_pub_hex_swift_and_passes_check():
    reg = service_registry.load()
    assert registry_build.check(reg) == []
    by_id = {e["id"]: e for e in reg["entries"]}
    for ident in ("spring-boot", "junit-jupiter", "jackson", "hibernate", "aspnetcore",
                  "entity-framework-core", "xunit", "flutter", "phoenix", "chi", "sqlmodel", "rails"):
        assert ident in by_id, ident
        assert "stack-analyser" in by_id[ident]["from"], ident  # Stack Analyzer has a rule for it
        assert "signs" not in by_id[ident], ident


def test_stack_emits_frameworks_libraries_services_and_tools_for_concrete_logical_and_virtual_modules(real_stack, tmp_path):
    project = _git_project(tmp_path / "poly", {
        "api/pom.xml": (
            '<project xmlns="http://maven.apache.org/POM/4.0.0">'
            "<parent><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-parent</artifactId></parent>"
            "<groupId>com.acme</groupId><artifactId>api</artifactId>"
            "<dependencies>"
            "<dependency><groupId>com.fasterxml.jackson.core</groupId><artifactId>jackson-databind</artifactId></dependency>"
            "<dependency><groupId>org.junit.jupiter</groupId><artifactId>junit-jupiter</artifactId></dependency>"
            "<dependency><groupId>org.postgresql</groupId><artifactId>postgresql</artifactId></dependency>"
            "<dependency><groupId>com.acme.internal</groupId><artifactId>custom-util</artifactId></dependency>"
            "</dependencies></project>\n"
        ),
        "api/src/main/java/com/acme/Api.java": "package com.acme;\npublic class Api {}\n",
        "dotnet/Web.csproj": (
            '<Project Sdk="Microsoft.NET.Sdk.Web">\n'
            '  <PropertyGroup><TargetFramework>net8.0</TargetFramework></PropertyGroup>\n'
            '  <ItemGroup>'
            '    <PackageReference Include="Microsoft.EntityFrameworkCore" Version="8.0.0" />'
            '    <PackageReference Include="xunit" Version="2.9.0" />'
            '    <PackageReference Include="Company.SecretLib" Version="1.0.0" />'
            "  </ItemGroup>\n</Project>\n"
        ),
        "dotnet/Program.cs": "class Program {}\n",
        "mobile/pubspec.yaml": "name: mob\ndependencies:\n  flutter:\n    sdk: flutter\n",
        "mobile/lib/main.dart": "void main() {}\n",
        "web/package.json": json.dumps({
            "name": "web",
            "dependencies": {"react": "^19.0.0", "passport-google-oauth20": "^2.0.0", "postman-collection": "^4.0.0"},
            "devDependencies": {"@playwright/test": "^1.48.0", "eslint": "^9.0.0"},
        }),
        "web/src/ui.tsx": "export const ZOOM_STEP = 2;\nexport const GHOST_CLASS = 'ghost';\n",
        "scripts/worker.py": "def run():\n    return 1\n",
        "Dockerfile": "FROM redis:7-alpine\n",
        "docs/examples/docker-compose.hosted.yml": "services:\n  proxy:\n    image: caddy:2\n",
        "renovate.json": "{}\n",
        "codebase-modules.json": json.dumps({
            "schema": "daodan/declared-modules/v1",
            "modules": [{
                "name": "Checkout Domain",
                "kind": "component",
                "location": "internal",
                "responsibility": "Handles API and web checkout",
                "members": ["api/src/main/java/com/acme/Api.java", "web/src/ui.tsx"],
                "evidence": ["api/pom.xml", "web/package.json"],
            }],
        }),
    })
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    stack_recognition.ensure(manifest)  # the stack first: its build tools choose the pre-map's sources
    dotnet = _model(premap.dotnet, units=[
        {"kind": "dotnet-project", "root": "dotnet", "name": "Web", "manifest": "dotnet/Web.csproj"},
    ])
    buildkit = _model(premap.dockerfile, docker_builds=[{
        "dockerfile": "Dockerfile", "context": ".",
        "stages": [{"base": "redis:7-alpine", "base_stage": None, "line": 1}],
    }])
    sources = (*READERS, premap.maven, dotnet, buildkit, _npm({"web": "web"}))
    facts = premap.write(manifest, sources=sources, runner=maven_answer({"api": "api"}))
    facts["excluded"] = [{"path": "docs/examples/", "why": "documentation"}]
    Path(premap.path(manifest)).write_text(json.dumps(facts), encoding="utf-8")
    modules.sync_with_premap(manifest, facts)

    record = technologies.ensure(manifest, facts=facts)
    by_id = {m["id"]: m for m in record["modules"]}

    # Concrete JVM module: frameworks, services, and uncataloged libraries all present
    api = by_id["api"]
    assert api["nature"] == "concrete"
    # three classes of the unit's stack: a framework, a library the registry knows, a test tool
    assert "spring-boot" in api["frameworks"] and "junit-jupiter" in api["tools"]
    assert "jackson" in {lib.get("id") for lib in api["libraries"]} and "jackson" not in api["frameworks"]
    assert {"spring-boot", "jackson", "junit-jupiter"} <= set(api["technologies"])
    assert "postgresql" in api["services"]
    assert any(lib["name"] == "com.acme.internal:custom-util" and lib["ecosystem"] == "maven" for lib in api["libraries"])

    # Concrete .NET module
    web_cs = next(m for m in record["modules"] if m["paths"] == ["dotnet"])
    assert web_cs["nature"] == "concrete" and web_cs["kind"] == "dotnet-project"
    assert "aspnetcore" in web_cs["frameworks"] and "xunit" in web_cs["tools"]
    assert {"aspnetcore", "entity-framework-core", "xunit"} <= set(web_cs["technologies"])
    assert any(lib["name"] == "Company.SecretLib" and lib["ecosystem"] == "nuget" for lib in web_cs["libraries"])

    # Concrete Flutter module
    mob = by_id["mob"]
    assert "flutter" in mob["frameworks"]

    # Web module: Playwright is framework/tool, NOT a service; ZOOM_STEP/GHOST_CLASS/passport-google/postman-collection NOT false services
    web = next(m for m in record["modules"] if m["paths"] == ["web"])
    assert web["nature"] == "concrete" and web["kind"] == "npm-package"
    assert "react" in web["frameworks"]
    assert "playwright" in set(web["frameworks"]) | set(web["tools"])
    all_services = {e["id"] for e in record["technologies"] if e.get("category") == "service"}
    assert not ({"playwright", "zoom", "ghost", "gcp", "postman", "caddy", "renovate"} & all_services)

    # Virtual source-tree module (owns scripts/worker.py + root Dockerfile)
    virt = next(m for m in record["modules"] if m["nature"] == "virtual" and m["provenance"] == "virtual")
    assert virt["languages"] == {"python": 1}
    assert "redis" in virt["services"]

    # Logical declared module ("Checkout Domain") inherits/projects stack of its files & evidence
    logical = by_id["checkout-domain"]
    assert logical["nature"] == "logical"
    assert {"spring-boot", "react"} <= set(logical["frameworks"])
    assert logical["languages"] == {"java": 1, "tsx": 1} or "java" in logical["languages"]

    # Score compatibility: Playwright is offered as framework, not service
    faces = score.technologies_faces(record)
    service_names = {s["name"].lower() for s in faces["services"]}
    assert "playwright" not in service_names and "caddy" not in service_names


def _stack(tmp_path, files: dict[str, str], *, runner=None, models=()) -> dict:
    project = _git_project(tmp_path / "proj", files)
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    sources = (*READERS, *models, premap.gradle, premap.maven)
    facts = premap.write(manifest, sources=sources, runner=runner)
    return technologies.ensure(manifest, facts=facts)


def test_stack_uses_recorded_cargo_resolution_only_for_its_own_crates(real_stack, tmp_path):
    bench = HERE / "tests/fixtures/benchmarks/project-model"
    fixture = tmp_path / "workspace"
    shutil.copytree(bench / "fixtures/sys-rust-workspace", fixture)
    manifest = tmp_path / "out/manifest.sqlite"
    snapshot.read_project(fixture, manifest)
    with gzip.open(bench / "results/premap-runs/sys-rust-workspace.json.gz", "rt", encoding="utf-8") as stream:
        recorded = {json.dumps(r["command"], sort_keys=True): r["result"] for r in json.load(stream)["runs"]}

    def replay(commands):
        return [recorded[json.dumps(command, sort_keys=True)] for command in commands]

    facts = premap.write(manifest, sources=[premap.cargo], runner=replay)
    assert facts.get("package_graphs"), facts["gaps"]
    [model] = facts["package_graphs"]
    assert model["sources"] == [premap.label(premap.cargo)]
    record = technologies.ensure(manifest, facts=facts)
    modules_by_name = {u["name"]: u for u in record["units"]}
    for member, direct in (("ledger-cli", False), ("ledger-core", True)):
        assert [(r["name"], r["version"], r["direct"]) for r in modules_by_name[member]["resolved_libraries"]] == [
            ("cfg-if", "1.0.0", direct), ("itoa", "1.0.19", direct)]
    assert modules_by_name["ledger-macros"]["resolved_libraries"] == []
    assert all(not m.get("resolved_libraries") for m in record["modules"] if m["provenance"] != "build")
    facts.pop("package_graphs")
    assert technologies.state(manifest, facts=facts) == "stale"
    assert all("resolved_libraries" not in m for m in technologies.ensure(manifest, facts=facts)["modules"])


def test_resolution_keeps_multiple_versions_and_follows_dev_dependencies_only_for_the_member():
    model = {"ecosystem": "crates", "path": "Cargo.toml", "nodes": [
        {"name": "app", "manifest": "app/Cargo.toml", "dependencies": [{"to": 1}, {"to": 2, "kind": "dev"}]},
        {"name": "core", "local": True, "dependencies": [{"to": 3}, {"to": 4, "kind": "dev"}]},
        {"name": "helper", "version": "2", "dependencies": [{"to": 0}]},
        {"name": "helper", "version": "1", "dependencies": []},
        {"name": "core-tests", "version": "1", "dependencies": []},
    ]}
    assert [(p["name"], p["version"], p["direct"]) for p in technologies._resolved_libraries(model, 0)] == [
        ("helper", "2", True), ("helper", "1", False)]


def test_local_registry_edit_invalidates_stack_and_matches_clean_rebuild(tmp_path, monkeypatch):
    project = _git_project(tmp_path / "proj", {
        "package.json": '{"name":"web","dependencies":{"widget-client":"^1"}}',
    })
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    facts = premap.write(manifest, sources=(*READERS, _npm({".": "web"})))
    entry = {"id": "widget", "name": "Widget", "category": "library", "signs": {}}
    registry = {"versions": {"upstream": "1"}, "entries": [entry]}
    monkeypatch.setattr(service_registry, "load", lambda: registry)
    evidence = {"tech": "widget", "kind": "package", "value": "widget-client", "path": "/package.json", "source": "stack-analyser"}
    monkeypatch.setattr(stack_analyser, "run", lambda project, **kwargs: {
        "name": "main", "path": ["/"], "techs": [], "childs": [], "evidence": [evidence]})  # the release's answer, not under test

    before = technologies.ensure(manifest, facts=facts)
    assert [e["name"] for e in before["technologies"]] == ["Widget"]
    entry["name"] = "Widget SDK"
    assert technologies.state(manifest, facts=facts) == "stale"
    updated = technologies.ensure(manifest, facts=facts)
    assert updated["inputs_digest"] != before["inputs_digest"]
    assert [e["name"] for e in updated["technologies"]] == ["Widget SDK"]
    assert updated["units"][0]["libraries"][0]["id"] == "widget"
    with patch.object(stack_recognition, "recorded", wraps=stack_recognition.recorded) as read:
        assert technologies.state(manifest, facts=facts) == "fresh"
    read.assert_called_once_with(manifest)

    technologies.path(manifest).unlink()
    assert technologies.ensure(manifest, facts=facts) == updated
    technologies.path(manifest).write_text("[]", encoding="utf-8")
    assert technologies.ensure(manifest, facts=facts) == updated


def test_a_unit_of_the_stack_is_named_as_the_pre_map_refers_to_it_and_keeps_its_module_name_as_an_alias(real_stack, tmp_path):
    """D-303: Maven's `groupId:artifactId`, Gradle's `:` for the root of a build, the root when two units share a
    name; the name of modules.json stays among the aliases."""
    record = _stack(tmp_path, {
        "pom.xml": '<project><groupId>com.acme</groupId><artifactId>shop</artifactId><packaging>pom</packaging>'
                   "<modules><module>svc</module></modules></project>\n",
        "svc/pom.xml": '<project><parent><groupId>com.acme</groupId><artifactId>shop</artifactId></parent>'
                       "<groupId>com.acme</groupId><artifactId>svc</artifactId><dependencies><dependency>"
                       "<groupId>org.junit.jupiter</groupId><artifactId>junit-jupiter</artifactId></dependency>"
                       "</dependencies></project>\n",
        "g/settings.gradle.kts": 'rootProject.name = "billing"\n',
        "g/build.gradle.kts": 'dependencies {\n    implementation("org.springframework.boot:spring-boot-starter-web:3.4.0")\n}\n',
        "tool/pyproject.toml": '[project]\nname = "kit"\ndependencies = ["fastapi"]\n',
        "ui/package.json": '{"name": "kit", "dependencies": {"vue": "^3.5.0"}}\n',
    }, models=(_npm({"ui": "kit"}),),
        runner=maven_answer({".": "shop", "svc": "svc"}, gradle_answer("billing", {":": "build.gradle.kts"})))
    units = {u["paths"][0]: u for u in record["units"]}
    assert {root: units[root]["name"] for root in ("svc", "g", "tool", "ui")} == {
        "svc": "com.acme:svc", "g": ":", "tool": "tool", "ui": "ui"}
    assert "svc" in units["svc"]["aliases"] and "billing" in units["g"]["aliases"] and "kit" in units["ui"]["aliases"]
    faces = {(f["name"], f.get("unit")) for f in score.technologies_faces(record)["frameworks"]}
    assert {("JUnit Jupiter", "com.acme:svc"), ("Spring MVC", ":"), ("FastAPI", "tool")} <= faces
    assert any(unit == "ui" and name.startswith("Vue") for name, unit in faces)


def test_a_package_of_the_version_catalog_goes_to_the_build_script_that_uses_it_not_to_the_catalog_s_build(real_stack, tmp_path):
    """D-303: `libs.junit.jupiter` in domain/build.gradle.kts is junit-jupiter declared there; the catalog only
    gives its version, so the root of the build, which holds the catalog, does not use it."""
    record = _stack(tmp_path, {
        "settings.gradle.kts": 'rootProject.name = "inventory"\ninclude(":domain", ":api")\n',
        "gradle/libs.versions.toml": (
            '[versions]\njackson = "2.18.1"\n\n[libraries]\n'
            'jackson-databind = { module = "com.fasterxml.jackson.core:jackson-databind", version.ref = "jackson" }\n'
            'junit_jupiter = { group = "org.junit.jupiter", name = "junit-jupiter", version = "5.11.3" }\n\n'
            '[plugins]\nspring-boot = { id = "org.springframework.boot", version = "3.4.0" }\n'),
        "domain/build.gradle.kts": "dependencies {\n    testImplementation(libs.junit.jupiter)\n}\n",
        "api/build.gradle.kts": ("plugins {\n    alias(libs.plugins.spring.boot)\n}\n"
                                 "dependencies {\n    implementation(libs.jackson.databind)\n}\n"),
    }, runner=gradle_answer("inventory", {":": None, ":domain": "domain/build.gradle.kts",
                                            ":api": "api/build.gradle.kts"}))
    units = {u["name"]: u for u in record["units"]}
    assert "junit-jupiter" in units[":domain"]["technologies"]
    assert {"jackson", "spring-boot"} <= set(units[":api"]["technologies"])
    assert not {"junit-jupiter", "jackson", "spring-boot"} & set(units[":"]["technologies"])
    assert [lib["path"] for lib in units[":domain"]["libraries"]] == ["domain/build.gradle.kts"]
    assert not units[":"]["libraries"]


def test_a_package_of_the_version_catalog_links_to_each_module_that_uses_it(real_stack, tmp_path):
    """One catalog entry used by two build scripts: each module has the library at its own line, with the catalog's
    version; the build holding the catalog has none."""
    record = _stack(tmp_path, {
        "settings.gradle.kts": 'rootProject.name = "inventory"\ninclude(":domain", ":api")\n',
        "gradle/libs.versions.toml": (
            '[versions]\njackson = "2.18.1"\n\n[libraries]\n'
            'jackson-databind = { module = "com.fasterxml.jackson.core:jackson-databind", version.ref = "jackson" }\n'),
        "domain/build.gradle.kts": "dependencies {\n    implementation(libs.jackson.databind)\n}\n",
        "api/build.gradle.kts": "dependencies {\n    implementation(libs.jackson.databind)\n}\n",
    }, runner=gradle_answer("inventory", {":": None, ":domain": "domain/build.gradle.kts",
                                            ":api": "api/build.gradle.kts"}))
    units = {u["name"]: u for u in record["units"]}
    assert {name: [(lib["path"], lib["line"], lib.get("version")) for lib in units[name]["libraries"]]
            for name in (":domain", ":api", ":")} == {
        ":domain": [("domain/build.gradle.kts", 2, "2.18.1")], ":api": [("api/build.gradle.kts", 2, "2.18.1")], ":": []}


@pytest.mark.parametrize("installed,used", [
    (["base.txt"], {"flask"}), (["base.txt", "limits.txt"], {"flask", "celery"})], ids=["a limit", "installed too"])
def test_a_package_that_pip_only_limits_is_no_technology_of_the_module(real_stack, tmp_path, installed, used):
    """`limits.txt` gives the versions of what `base.txt` asks for, and of celery, which the shop does not ask for: a
    limit makes no module use celery. Where a command of the shop installs `limits.txt` too, it does."""
    lists = " ".join(f"-r requirements/{name}" for name in installed)
    record = _stack(tmp_path, {
        "pyproject.toml": "[project]\nname = 'shop'\nversion = '1'\n", "shop.py": "import flask\n",
        "requirements/base.txt": "-c limits.txt\nflask\n", "requirements/limits.txt": "flask==3.0.0\ncelery==5.3.0\n",
        "Makefile": f"install:\n\tpip install {lists}\n"})
    [unit] = [unit for unit in record["units"] if unit["paths"] == ["."]]
    assert {"flask", "celery"} & set(unit["technologies"]) == used == {lib["id"] for lib in unit["libraries"]}


def test_a_package_of_a_pnpm_catalog_is_of_the_modules_that_take_its_version_not_of_the_catalog_s(real_stack, tmp_path):
    """The workspace's file gives the versions of react and vue. `ui` takes react's, nobody vue's, and the root, which
    holds the file, has neither: only its `overrides` ask for a package there, as they do for express."""
    record = _stack(tmp_path, {
        "package.json": '{"name": "shop", "private": true}\n',
        "pnpm-workspace.yaml": ("packages: [ui]\ncatalog:\n  react: ^19.0.0\n  vue: ^3.5.0\n  express: ^5.0.0\n"
                                "overrides:\n  express: 'catalog:'\n"),
        "pnpm-lock.yaml": "lockfileVersion: '9.0'\nimporters: {}\n",
        "ui/package.json": '{"name": "ui", "dependencies": {"react": "catalog:"}}\n',
    }, models=(_npm({".": "shop", "ui": "ui"}),))
    units = {u["paths"][0]: u for u in record["units"]}
    assert {path: [(lib["name"], lib["path"], lib.get("version")) for lib in unit["libraries"]]
            for path, unit in units.items()} == {
        ".": [("express", "pnpm-workspace.yaml", "^5.0.0")], "ui": [("react", "ui/package.json", "^19.0.0")]}
    assert "react" in units["ui"]["technologies"] and not {"react", "vue"} & set(units["."]["technologies"])


def test_a_library_has_the_version_its_package_fact_states_and_none_where_the_manifest_writes_none(real_stack, tmp_path):
    """The declared requirement, never resolved: a range as package.json writes it, the catalog's version of the
    `libs.*` accessor the build script uses; a Git reference has none, and the key is absent."""
    record = _stack(tmp_path, {
        "ui/package.json": '{"name": "ui", "dependencies": {"vue": "^3.5.0", "left": "github:acme/left"}}\n',
        "settings.gradle.kts": 'rootProject.name = "inventory"\ninclude(":domain")\n',
        "gradle/libs.versions.toml": (
            '[versions]\njackson = "2.18.1"\n\n[libraries]\n'
            'jackson-databind = { module = "com.fasterxml.jackson.core:jackson-databind", version.ref = "jackson" }\n'),
        "domain/build.gradle.kts": "dependencies {\n    implementation(libs.jackson.databind)\n}\n",
    }, models=(_npm({"ui": "ui"}),), runner=gradle_answer("inventory", {":": None, ":domain": "domain/build.gradle.kts"}))
    units = {u["paths"][0]: u for u in record["units"]}
    assert {lib["name"]: lib.get("version", "absent") for lib in units["ui"]["libraries"]} == {
        "vue": "^3.5.0", "left": "absent"}
    assert {lib["name"]: lib.get("version") for lib in units["domain"]["libraries"]} == {
        "com.fasterxml.jackson.core:jackson-databind": "2.18.1"}


def test_an_entry_a_line_only_mentions_is_no_module_s_and_stays_in_mentioned_with_its_signs(real_stack, tmp_path):
    """A package or file the project declares is a `declared` sign, a host in a line of the source a `mentioned` one;
    an entry with no declared sign is in no module's lists."""
    record = _stack(tmp_path, {
        "pyproject.toml": '[project]\nname = "app"\ndependencies = ["fastapi"]\n',
        "app.py": 'import os\n\nSALES = "https://api.lemonsqueezy.com/v1"\nPUSH = "https://api.pushbullet.com/v2"\n',
    })
    found = {e["id"]: e for e in record["technologies"]}
    mentioned = {e["id"]: e for e in record["mentioned"]}
    assert {s["strength"] for s in found["fastapi"]["signs"]} == {"declared"}
    assert {"lemonsqueezy", "pushbullet"} <= set(mentioned) and not {"lemonsqueezy", "pushbullet"} & set(found)
    assert [(s["sign"], s["value"], s["path"], s["line"], s["strength"]) for s in mentioned["lemonsqueezy"]["signs"]] == [
        ("host", "api.lemonsqueezy.com", "app.py", 3, "mentioned")]
    for module in record["modules"]:
        held = module["frameworks"] + module["services"] + module["tools"] + module["technologies"]
        assert not {"lemonsqueezy", "pushbullet"} & set(held), module["id"]
    assert "fastapi" in {i for module in record["modules"] for i in module["frameworks"]}


def test_the_record_gives_each_checker_s_status_and_a_package_the_release_does_not_know_has_no_id(real_stack, tmp_path):
    """MinIO has no PyPI rule: the package `minio` is a library of the unit, not a guess of the recogniser."""
    record = _stack(tmp_path, {"pyproject.toml": '[project]\nname = "app"\ndependencies = ["fastapi", "minio"]\n',
                               "app.py": "import minio\n"})
    assert [(c["checker"], c["state"]) for c in record["checkers"]] == [("stack-analyser", "ran")]
    assert "minio" not in {e["id"] for e in record["technologies"] + record["mentioned"]}
    assert any(lib["name"] == "minio" and "id" not in lib for m in record["modules"] for lib in m["libraries"])


@pytest.mark.parametrize(("declaring", "mentioning"), [
    ("backend", None), ("backend", "frontend"), ("frontend", "backend"),
])
def test_openai_belongs_only_to_the_module_that_declares_it(real_stack, tmp_path, declaring, mentioning):
    python_dependencies = '["openai"]' if declaring == "backend" else "[]"
    npm_dependencies = {"openai": "^4"} if declaring == "frontend" else {}
    files = {
        "backend/pyproject.toml": f'[project]\nname = "backend"\ndependencies = {python_dependencies}\n',
        "backend/app.py": "def start(): pass\n",
        "frontend/package.json": json.dumps({"name": "frontend", "dependencies": npm_dependencies}),
        "frontend/app.js": "export function start() {}\n",
    }
    comments = {
        "backend": ("backend/app.py", 'URL = "https://api.openai.com/v1"\n'),
        "frontend": ("frontend/app.js", 'export const URL = "https://api.openai.com/v1";\n'),
    }
    if mentioning:
        path, comment = comments[mentioning]
        files[path] += comment

    record = _stack(tmp_path, files, models=(_npm({"frontend": "frontend"}),))

    for field in ("services", "technologies"):
        assert {u["name"] for u in record["units"] if "openai" in u[field]} == {declaring}
    openai = next(entry for entry in record["technologies"] if entry["id"] == "openai")
    mentions = {sign["path"] for sign in openai["signs"] if sign["strength"] == "mentioned"}
    assert mentions == ({comments[mentioning][0]} if mentioning else set())
    owner = next(unit for unit in record["units"] if unit["name"] == declaring)
    manifest = "backend/pyproject.toml" if declaring == "backend" else "frontend/package.json"
    assert owner["technology_evidence"]["openai"] == {"path": manifest, "line": 3 if declaring == "backend" else 1}


def test_stack_and_app_cite_the_owning_module_even_when_both_next_configs_have_the_same_name(real_stack, tmp_path):
    from daodan.core import app_view

    record = _stack(tmp_path, {
        "package.json": '{"name": "root", "workspaces": ["apps/*"]}',
        "next.config.js": "export default {};",
        "apps/web/package.json": '{"name": "web"}',
        "apps/web/next.config.js": "export default {};",
        "apps/web/src/client.js": "export const title = 'Web';",
        "codebase-modules.json": json.dumps({"schema": "daodan/declared-modules/v1", "modules": [{
            "name": "Web UI", "kind": "component", "location": "internal",
            "responsibility": "Renders the web UI", "members": ["apps/web/src/client.js"],
            "evidence": ["apps/web/next.config.js"],
        }]}),
    }, models=(_npm({".": "root", "apps/web": "web"},
                    workspace=[{"tool": "npm", "root": ".", "members": ["apps/web"]}]),))
    expected = {"root": "next.config.js", "web": "apps/web/next.config.js", "web-ui": "apps/web/next.config.js"}
    by_id = {module["id"]: module for module in record["modules"]}
    for ident, path in expected.items():
        assert by_id[ident]["technology_evidence"]["nextjs"] == {"path": path}

    view = app_view.premap(record, {}, {})
    sites = {(row["unit"], row["source"]) for row in view["technologies"] if row["name"] == "Next.js"}
    assert sites == {(by_id[ident]["paths"][0], path) for ident, path in expected.items()}
