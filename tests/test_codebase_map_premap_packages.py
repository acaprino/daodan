"""Task 2: Step 1 `packages` facet in `premap.json` across static readers and container model outputs."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from jvm_answers import gradle_answer

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core import premap  # noqa: E402
from daodan.core import modules  # noqa: E402
from daodan.core.pipeline import Context, FindModules, RecognizeStack, events  # noqa: E402
from daodan.core.premap import dotnet, gradle, jvm_files, maven, module_graph, project_files, mercury_manifests, requirements  # noqa: E402
from daodan.core import service_registry  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core import stack_analyser  # noqa: E402
from daodan.core import technologies  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402


def test_fast_scan_preserves_node_declarations_without_resolving_the_workspace(tmp_path):
    files = {
        "package.json": '{"name":"root","workspaces":["packages/**/client"]}',
        "packages/client/package.json": '{"name":"direct"}',
        "packages/team/client/package.json": '{"name":"nested"}',
        "a/package.json": '{"name":"worker","dependencies":{"left":"file:../l"}}',
        "b/package.json": '{"name":"worker","dependencies":{"right":"file:../r"}}',
        "l/package.json": '{"name":"left"}',
        "r/package.json": '{"name":"right"}',
        "samples/react/package.json": '{"name":"@sample/widget"}',
        "web/package.json": '{"name":"web","dependencies":{"react":"^18"}}',
        "packages/sdk/pyproject.toml": '[project]\nname="sentry_sdk"\n',
        "separate/pyproject.toml": '[project]\nname="separate"\ndependencies=["sentry-sdk"]\n'
                                  '[tool.uv.sources]\nsentry-sdk={workspace=true}\n',
        "app/pyproject.toml": '[project]\nname="remote"\ndependencies=["sentry-sdk>=2"]\n'
                              '[tool.uv.sources]\nsentry-sdk={index="public"}\n'
                              '[[tool.uv.index]]\nname="public"\nurl="https://pypi.org/simple"\n',
    }
    project = tmp_path / "project"
    for rel, text in files.items():
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    context = Context(manifest, events.Bus(), fast_scan=True)
    RecognizeStack.run(context)  # the stack first: its build tools choose the pre-map's sources
    graph = modules.load_graph(Path(FindModules.run(context)["graph"]))
    record = json.loads(technologies.path(manifest).read_text(encoding="utf-8"))
    assert not [m for m in graph["modules"] if m["provenance"] == "build" and "npm" in m["ecosystems"]]
    fast = json.loads(premap.path(manifest).read_text(encoding="utf-8"))
    assert not any(w["tool"] == "npm" for w in fast.get("workspace", ()))
    assert any(g["kind"] == "model_not_run" and g["source"].startswith("npm@") for g in fast["gaps"])
    assert {d["root"]: d["path_dependencies"] for d in fast["node_declarations"]} == {
        "a": [{"name": "left", "path": "l"}], "b": [{"name": "right", "path": "r"}]}
    assert any(p["name"] == "react" and p["declared_in"].startswith("web/package.json")
               for p in module_graph.package_facts(manifest))
    libs = {unit["id"]: {lib["name"] for lib in unit["libraries"]} for unit in record["units"]}
    assert libs["remote"] == {"sentry-sdk"}


def _snapshot(tmp_path, files) -> Path:
    project = tmp_path / "proj"
    for rel, text in files.items():
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return manifest


def _versions(tmp_path, files, source) -> dict:
    """(ecosystem, name, declared file) -> the `version` one source states for that package, None for none."""
    manifest = _snapshot(tmp_path, files)
    with open_snapshot(manifest) as store:
        result = source.run(premap.Context(manifest, store)) or {}
    return {(p["ecosystem"], p["name"], p["declared_in"].split("#", 1)[0]): p.get("version")
            for p in (result.get("facts") or {}).get("packages") or []}


@pytest.mark.parametrize("source", ['workspace = true', 'path = "../sdk"'])
def test_local_python_distribution_is_internal_only_for_its_declaring_consumer(real_stack, tmp_path, source):
    project = tmp_path / "project"
    local_manifest = "packages/app/pyproject.toml"
    external_manifest = "remote/requirements.txt"
    files = {
        "pyproject.toml": '[tool.uv.workspace]\nmembers = ["packages/*"]\n',
        local_manifest: '[project]\nname = "app"\ndependencies = ["sentry-sdk"]\n'
                        f'[tool.uv.sources]\nsentry-sdk = {{ {source} }}\n',
        "packages/sdk/pyproject.toml": '[project]\nname = "sentry_sdk"\n',
        "remote/pyproject.toml": '[project]\nname = "remote"\ndependencies = ["sentry-sdk"]\n'
                                 '[tool.uv.sources]\nsentry-sdk = { index = "public" }\n',
        external_manifest: 'sentry-sdk>=2\n',
        "web/package.json": '{"name": "web", "dependencies": {"sentry_sdk": "1"}}',
    }
    for rel, body in files.items():
        path = project / rel
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(body, encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    from daodan.core import stack_recognition
    stack_recognition.ensure(manifest)

    def replay(commands):
        said = {"returncode": 0, "stdout": json.dumps([{"name": "web", "location": ""}]), "stderr": ""}
        model = json.dumps({"web": {"lock": said, "tree": said, "links": {**said, "stdout": "[]"}}})  # `npm.MODEL`
        return [{"returncode": 0, "stderr": "", "stdout": "11.6" if cmd["argv"][-1] == "--version" else model}
                for cmd in commands]

    facts = premap.write(manifest, sources=(module_graph, requirements, premap.stack_packages, premap.npm_lock, premap.npm),
                         runner=replay)
    assert not any(item["state"] == "failed" for item in facts["sources"])
    assert any(unit["name"] == "app" and "sentry_sdk" in unit["depends_on"] for unit in facts["units"])
    assert {p["declared_in"].split("#")[0] for p in facts["packages"] if p["ecosystem"] == "pypi"} == {
        external_manifest, "remote/pyproject.toml"}
    assert not any(p["declared_in"].split("#")[0] == local_manifest for p in module_graph.package_facts(manifest))
    stack = technologies.ensure(manifest, facts=facts)
    units = {m["name"]: m for m in stack["units"]}
    assert "sentry" not in units["app"]["services"] and not units["app"]["libraries"]
    assert "sentry" in units["remote"]["services"]
    assert [lib["name"] for lib in units["web"]["libraries"]] == ["sentry_sdk"]


def test_module_graph_packages_carry_the_version_each_manifest_writes(tmp_path):
    files = {
        "web/package.json": '{"name": "web", "dependencies": {"react": "^18.2.0", "lodash": "catalog:",'
                            ' "left": "github:acme/left"}, "devDependencies": {"vitest": "1.6.0"}}',
        "deno/deno.json": '{"name": "@acme/deno", "imports": {"preact": "npm:preact@^10.19.0",'
                          ' "assert": "jsr:@std/assert@^1.0.0", "oak": "https://deno.land/x/oak@v12/mod.ts"}}',
        "py/pyproject.toml": '[project]\nname = "py"\ndependencies = ["requests>=2.31,<3", "rich",'
                             ' "httpx[http2] (>=0.27) ; python_version >= \'3.9\'", "wheel @ https://x.org/w.whl"]\n'
                             '[tool.poetry.dependencies]\npython = "^3.11"\nclick = "^8.1"\n'
                             'pydantic = { version = "^2.0", extras = ["email"] }\n',
        "cfg/setup.cfg": "[metadata]\nname = cfg\n[options]\ninstall_requires =\n    attrs>=23\n",
        "rs/Cargo.toml": '[package]\nname = "rs"\n[dependencies]\nserde = "1.0"\n'
                         'tokio = { version = "1", features = ["full"] }\nshared = { workspace = true }\n',
        "go/go.mod": "module example.com/go\n\ngo 1.22\n\nrequire (\n\tgithub.com/gin-gonic/gin v1.9.1\n)\n",
        "php/composer.json": '{"name": "acme/php", "require": {"php": ">=8.1", "symfony/console": "^7.0"}}',
        "dart/pubspec.yaml": "name: dart\ndependencies:\n  dio: ^5.0.0\n  http:\n    hosted: https://pub.dev\n"
                             "    version: ^1.2.0\n  local:\n    path: ../local\n",
        "rb/Gemfile": 'source "https://rubygems.org"\ngem "rails", "~> 7.1"\ngem "puma", ">= 6", "< 7"\ngem "pry"\n',
        "gem/acme.gemspec": 'Gem::Specification.new do |s|\n  s.name = "acme"\n  s.add_dependency "thor", "~> 1.3"\nend\n',
        "ex/mix.exs": 'defmodule Ex.MixProject do\n  def project, do: [app: :ex, deps: deps()]\n'
                      '  defp deps, do: [{:phoenix, "~> 1.7.0"}, {:jason, ">= 0.0.0", only: :test}]\nend\n',
        "swift/Package.swift": '// swift-tools-version:5.9\nimport PackageDescription\nlet package = Package(name: "sw",'
                               ' dependencies: [.package(url: "https://github.com/apple/swift-nio.git", from: "2.62.0")])\n',
        "jvm/pom.xml": '<project xmlns="http://maven.apache.org/POM/4.0.0"><groupId>com.acme</groupId>'
                       "<artifactId>jvm</artifactId><properties><jackson.version>2.17.0</jackson.version></properties>"
                       "<dependencies>"
                       "<dependency><groupId>com.fasterxml.jackson.core</groupId><artifactId>jackson-databind</artifactId>"
                       "<version>${jackson.version}</version></dependency>"
                       "<dependency><groupId>com.google.guava</groupId><artifactId>guava</artifactId>"
                       "<version>33.0.0-jre</version></dependency>"
                       "<dependency><groupId>org.slf4j</groupId><artifactId>slf4j-api</artifactId>"
                       "<version>${slf4j.version}</version></dependency>"
                       "<dependency><groupId>org.springframework</groupId><artifactId>spring-web</artifactId></dependency>"
                       "</dependencies></project>",
        "cs/App.csproj": '<Project Sdk="Microsoft.NET.Sdk"><ItemGroup>'
                         '<PackageReference Include="Serilog" Version="3.1.1" />'
                         '<PackageReference Include="Polly"><Version>8.2.0</Version></PackageReference>'
                         '<PackageReference Include="Dapper" Version="$(DapperVersion)" />'
                         '<PackageReference Include="xunit" /></ItemGroup></Project>',
    }
    got = {**_versions(tmp_path, files, module_graph), **_versions(tmp_path / "npm", files, premap.npm_lock)}
    got.update(_versions(tmp_path / "jvm", files, jvm_files))
    assert {key: version for key, version in got.items() if version} == {
        ("npm", "react", "web/package.json"): "^18.2.0",
        ("npm", "vitest", "web/package.json"): "1.6.0",
        ("pypi", "requests", "py/pyproject.toml"): "<3,>=2.31",
        ("pypi", "httpx", "py/pyproject.toml"): ">=0.27",
        ("pypi", "click", "py/pyproject.toml"): "^8.1",
        ("pypi", "pydantic", "py/pyproject.toml"): "^2.0",
        ("pypi", "attrs", "cfg/setup.cfg"): ">=23",
        ("composer", "symfony/console", "php/composer.json"): "^7.0",
        ("pub", "dio", "dart/pubspec.yaml"): "^5.0.0",
        ("pub", "http", "dart/pubspec.yaml"): "^1.2.0",
        ("rubygems", "rails", "rb/Gemfile"): "~> 7.1",
        ("rubygems", "puma", "rb/Gemfile"): ">= 6, < 7",
        ("rubygems", "thor", "gem/acme.gemspec"): "~> 1.3",
        ("hex", "phoenix", "ex/mix.exs"): "~> 1.7.0",
        ("hex", "jason", "ex/mix.exs"): ">= 0.0.0",
        ("swiftpm", "swift-nio", "swift/Package.swift"): "from 2.62.0",
        ("maven", "com.fasterxml.jackson.core:jackson-databind", "jvm/pom.xml"): "2.17.0",
        ("maven", "com.google.guava:guava", "jvm/pom.xml"): "33.0.0-jre",
    }
    # Cargo's tables are the stack scanner's declarations (`test_build_unit_evidence`), no reader's.
    assert not any(key[0] == "crates" for key in got)
    for unstated in [("npm", "preact", "deno/deno.json"), ("npm", "assert", "deno/deno.json"),
                     ("npm", "oak", "deno/deno.json")]:
        assert unstated not in got, unstated  # Deno specifiers name packages JSON does not read
    for absent in [("npm", "lodash", "web/package.json"), ("npm", "left", "web/package.json"),
                   ("pypi", "rich", "py/pyproject.toml"),
                   ("pypi", "wheel", "py/pyproject.toml"),
                   ("rubygems", "pry", "rb/Gemfile"), ("maven", "org.slf4j:slf4j-api", "jvm/pom.xml"),
                   ("maven", "org.springframework:spring-web", "jvm/pom.xml")]:
        assert absent in got and got[absent] is None, absent


def test_a_repository_dependency_is_a_package_of_its_ecosystem_and_never_a_unit_of_the_same_name(tmp_path):
    """Repository dependencies keep their ecosystem and any declared requirement."""
    files = {
        "ex/mix.exs": 'defmodule Ex.MixProject do\n  def project, do: [app: :ex, deps: [{:plug, github: "elixir-plug/plug"}]]\nend\n',
        "plug/mix.exs": 'defmodule Plug.MixProject do\n  def project, do: [app: :plug]\nend\n',
        "rb/Gemfile": 'gem "tool", git: "https://example.test/tool.git"\n',
        "tool/tool.gemspec": 'Gem::Specification.new do |s|\n  s.name = "tool"\nend\n',
        "sw/Package.swift": 'let package = Package(name: "App", dependencies: ['
                            '.package(url: "https://repo.example/Lib.git", from: "1.0.0")])\n',
        "lib/Package.swift": 'let package = Package(name: "Lib")\n',
    }
    assert _versions(tmp_path, files, module_graph) == {
        ("hex", "plug", "ex/mix.exs"): None, ("rubygems", "tool", "rb/Gemfile"): None,
        ("swiftpm", "Lib", "sw/Package.swift"): "from 1.0.0"}
    with open_snapshot(tmp_path / "out" / "manifest.sqlite") as store:
        units = module_graph.run(premap.Context(tmp_path / "out" / "manifest.sqlite", store))["facts"]["units"]
    assert {(u["kind"], u["name"]) for u in units} >= {("mix-project", "plug"), ("gem", "tool"),
                                                      ("swift-package", "Lib")}
    assert all(unit["depends_on"] == [] for unit in units)  # the repository gives them, not the folder


def test_pub_explicit_sources_keep_their_packages_and_only_the_path_links(tmp_path):
    files = {
        "app/pubspec.yaml": "name: app\ndependencies:\n  kit:\n    git: {url: https://repo.example/kit.git}\n"
                            "  core: {path: ../core}\ndev_dependencies:\n"
                            "  util: {hosted: https://pub.example, version: ^2.0.0}\n",
        "kit/pubspec.yaml": "name: kit\n", "util/pubspec.yaml": "name: util\n", "core/pubspec.yaml": "name: core\n",
    }
    assert _versions(tmp_path, files, module_graph) == {
        ("pub", "kit", "app/pubspec.yaml"): None, ("pub", "util", "app/pubspec.yaml"): "^2.0.0"}
    manifest = tmp_path / "out" / "manifest.sqlite"
    with open_snapshot(manifest) as store:
        units = module_graph.run(premap.Context(manifest, store))["facts"]["units"]
    assert {u["name"]: u["depends_on"] for u in units} == {"app": ["core"], "core": [], "kit": [], "util": []}


def test_requirements_files_carry_each_line_s_specifier(tmp_path):
    files = {"requirements.txt": "fastapi>=0.115,<1\nuvicorn[standard] == 0.30.1 ; python_version >= '3.9'\n"
                                 "httpx==0.27.0 --hash=sha256:abc\nanyio==4.4.0 \\\n    --hash=sha256:def\n"
                                 "rich\npkg @ https://x.org/pkg.whl\n-r dev.txt\n",
             "dev.txt": "pytest~=8.0  # tests\n"}
    got = _versions(tmp_path, files, requirements)
    assert got == {("pypi", "fastapi", "requirements.txt"): "<1,>=0.115",
                   ("pypi", "uvicorn", "requirements.txt"): "==0.30.1",
                   ("pypi", "httpx", "requirements.txt"): "==0.27.0",
                   ("pypi", "anyio", "requirements.txt"): "==4.4.0",
                   ("pypi", "rich", "requirements.txt"): None,
                   ("pypi", "pkg", "requirements.txt"): None,
                   ("pypi", "pytest", "dev.txt"): "~=8.0"}


def test_gradle_dependencies_of_any_configuration_are_read_and_other_forms_are_one_gap(tmp_path):
    """A call by a bare name in a `dependencies` block names a configuration, but for DependencyHandler's own methods
    and print; a form that is no literal coordinate, no catalog use and no project or file dependency is Gradle's to
    resolve: one gap with its lines."""
    script = ('dependencies {\n  detektPlugins("io.gitlab.arturbosch.detekt:detekt-formatting:1.23.6")\n'
              '  kaptTest("com.google.dagger:dagger-compiler:2.51")\n  implementation(project(":core"))\n'
              '  implementation(projects.shared)\n  testImplementation(kotlin("test"))\n'
              '  implementation(group = "a.b", name = "c", version = "1")\n  implementation(other.lib)\n'
              '  logger.info("x:y:1")\n  "custom"("p.q:r:1")\n}\n')
    files = {"settings.gradle.kts": 'rootProject.name = "g"\n', "build.gradle.kts": script,
             "groovy/build.gradle": "dependencies {\n  developmentOnly 'org.springframework.boot:spring-boot-devtools'\n"
                                    "  implementation group: 'a.b', name: 'd', version: '2'\n"
                                    "  implementation files('libs/x.jar')\n  add('implementation', 'e.f:g:5')\n"
                                    "  implementation('h.i:j:6', 'k.l:m:7')\n  println 'x:y:1'\n}\n"}
    assert _versions(tmp_path / "v", files, jvm_files) == {
        ("maven", "io.gitlab.arturbosch.detekt:detekt-formatting", "build.gradle.kts"): "1.23.6",
        ("maven", "com.google.dagger:dagger-compiler", "build.gradle.kts"): "2.51",
        ("maven", "p.q:r", "build.gradle.kts"): "1",
        ("maven", "org.springframework.boot:spring-boot-devtools", "groovy/build.gradle"): None,
        ("maven", "e.f:g", "groovy/build.gradle"): "5", ("maven", "h.i:j", "groovy/build.gradle"): "6",
        ("maven", "k.l:m", "groovy/build.gradle"): "7"}
    project = tmp_path / "proj"
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        gaps = [g for g in jvm_files.run(premap.Context(manifest, store))["gaps"] if g["kind"] == "manifest_partial"]
    assert {g["path"]: g["detail"].split(" are ")[0] for g in gaps} == {
        "build.gradle.kts": "Dependencies at lines 6, 7, 8", "groovy/build.gradle": "Dependencies at lines 3"}
    assert {g["remedy"] for g in gaps} == {"Declare the dependency as a literal coordinate or a libs catalog entry."}


def _gradle(tmp_path, files) -> tuple[set, dict]:
    """(name, version, line of declaration or use) of each package that `jvm_files` reads in the scripts of a build, and the
    lines of each of its `manifest_partial` gaps, by script and cause."""
    with open_snapshot(manifest := _snapshot(tmp_path, {"settings.gradle": "", **files})) as store:
        result = jvm_files.run(premap.Context(manifest, store))
    rows = {(p["name"], p.get("version"), site) for p in result["facts"].get("packages", ())
            for site in p.get("used_in", [p["declared_in"]]) if ".toml" not in site}
    assert all(g["remedy"] for g in result["gaps"])
    return rows, {(g["path"], g["cause"]): [int(n) for n in g["detail"].split(" lines ")[1].split(" are ")[0].split(", ")]
                  for g in result["gaps"] if g["kind"] == "manifest_partial"}


@pytest.mark.parametrize("script, text", [
    ("build.gradle.kts",
     'dependencies {\n'
     '  listOf("org.invented:kit:1", "org.invented:clock:2").forEach { testImplementation(it) }\n'
     '  if (!onCi()) {\n    api("org.invented:trace:3") { exclude(group = "a.b") }\n  } else api(libs.plain)\n'
     '  for (name in names)\n    api(name)\n'
     '  shared()\n'
     '  listOf("core").forEach { implementation(project(":$it")) }\n'
     '  api("org.invented:sure:4") { because("it:is:small") }\n'
     '  components.all { allVariants { attribute(KEY, "x") } }\n'
     '  logger.info("x:y:1")\n  val line = "1"\n}\n'),
    ("build.gradle",
     "dependencies {\n"
     "  def kits = ['org.invented:kit:1', 'org.invented:clock:2']; kits.each { testImplementation it }\n"
     "  if (!onCi()) {\n    api('org.invented:trace:3') { exclude group: 'a.b' }\n  } else api libs.plain\n"
     "  names.each { name ->\n    api name }\n"
     "  shared()\n"
     "  modules.each { implementation project(it) }\n"
     "  api('org.invented:sure:4') { because 'it:is:small' }\n"
     "  components.all { details -> attribute KEY, 'x' }\n"
     "  logger.info('x:y:1')\n  def line = '1'\n}\n")], ids=["kotlin", "groovy"])
def test_a_gradle_dependency_inside_another_statement_leaves_a_gap_and_its_coordinate_where_it_is_written(tmp_path, script, text):
    """A condition, a loop or a function of the script can hold the call: Gradle alone knows whether it runs, and what it
    asks for when the value is no literal. What declares no package (the closure of a dependency, a project, a method of
    `DependencyHandler`, a log) leaves none."""
    rows, gaps = _gradle(tmp_path, {script: text, "gradle/libs.versions.toml": '[libraries]\nplain = "org.invented:plain:5"\n'})
    assert rows == {("org.invented:kit", "1", f"{script}#L2"), ("org.invented:clock", "2", f"{script}#L2"),
                    ("org.invented:trace", "3", f"{script}#L4"), ("org.invented:plain", "5", f"{script}#L5"),
                    ("org.invented:sure", "4", f"{script}#L10")}
    assert gaps == {(script, "dependency form not read"): [2, 7, 8], (script, "conditional dependency"): [4, 5]}


@pytest.mark.parametrize("statement, rows, gaps", [
    ("@Suppress(\"x\")\n  api(compose.runtime)", set(), {"dependency form not read": [3]}),
    ("val bom = platform(\"org.invented:bom:1\")\n  api(bom)", {("org.invented:bom", "1", 2)}, {"dependency form not read": [3]}),
    ("names.forEach(::api)", set(), {"dependency form not read": [2]}),
    ("when (os) { \"mac\" -> api(\"org.invented:mac:1\") }", {("org.invented:mac", "1", 2)}, {"conditional dependency": [2]}),
    ("try { api(\"org.invented:kit:1\") } catch (e: Exception) { }", {("org.invented:kit", "1", 2)}, {"conditional dependency": [2]}),
    ("constraints { if (old) api(\"org.invented:kit:1\") }", {("org.invented:kit", "1", 2)}, {"conditional dependency": [2]}),
    ("if (has(\"a:b:1\", \"x\")) println(\"c:d:2\")", set(), {}),
    ("modules { module(\"a.b:c\") { replacedBy(\"d.e:f\", \"why\") } }", set(), {}),
    ("registerTransform(Unzip::class) { from.attribute(type, \"jar\") }", set(), {}),
    ("desktopKit {\n    plugin(\"org.invented.scala:2024.3\")\n    if (old) { bundled(\"a.b:1\") }\n"
     "    pluginModule(implementation(project(\":editor\")))\n  }\n  api(\"org.invented:kit:1\")",
     {("org.invented:kit", "1", 7)}, {"dependency form not read": [3, 4]}),
], ids=["an annotation", "a value", "a reference", "when", "try", "constraints", "a question", "modules", "transform",
        "the block of a plugin"])
def test_what_a_kotlin_statement_holds_is_read_by_the_grammar(tmp_path, statement, rows, gaps):
    got, left = _gradle(tmp_path, {"build.gradle.kts": f"dependencies {{\n  {statement}\n}}\n"})
    assert got == {(name, version, f"build.gradle.kts#L{line}") for name, version, line in rows}
    assert left == {("build.gradle.kts", cause): lines for cause, lines in gaps.items()}


@pytest.mark.parametrize("statement, rows, gaps", [
    ("if (old) api 'org.invented:kit:1'", {("org.invented:kit", "1", 2)}, {"conditional dependency": [2]}),
    ("if (old)\n    api 'org.invented:kit:1'", {("org.invented:kit", "1", 3)}, {"conditional dependency": [2]}),
    ("names.each { name, line -> api name }", set(), {"dependency form not read": [2]}),
    ("def bom = platform('org.invented:bom:1')\n  api bom", {("org.invented:bom", "1", 2)}, {"dependency form not read": [3]}),
    ("switch (os) {\n    case 'mac': api 'org.invented:mac:1'; break\n    default: api name\n  }",
     {("org.invented:mac", "1", 3)}, {"conditional dependency": [3], "dependency form not read": [4]}),
    ("try { api 'org.invented:kit:1' } catch (e) { }", {("org.invented:kit", "1", 2)}, {"conditional dependency": [2]}),
    ("api 'org.invented:kit:1',  // why\n      \"org.invented:clock:$line\",\n      name, { transitive = false }",
     {("org.invented:kit", "1", 2), ("org.invented:clock", None, 3)}, {"dependency form not read": [4]}),
    ("if (old) { api 'org.invented:kit:1',\n      'org.invented:clock:2' }",
     {("org.invented:kit", "1", 2), ("org.invented:clock", "2", 3)}, {"conditional dependency": [2, 3]}),
    ("if (old) api 'org.invented:kit:1',\n      'org.invented:clock:2'",
     {("org.invented:kit", "1", 2), ("org.invented:clock", "2", 3)}, {"conditional dependency": [2, 3]}),
    ("api 'org.invented:kit:' + line, 'org.invented:clock:2'",
     {("org.invented:kit", None, 2), ("org.invented:clock", "2", 2)}, {}),
    ("modules { module('a.b:c') { replacedBy 'd.e:f', 'why' } }", set(), {}),
    ("desktopKit {\n    plugin 'org.invented.scala:2024.3'\n    if (old) { bundled 'a.b:1' }\n"
     "    pluginModule(implementation(project(':editor')))\n  }\n  api 'org.invented:kit:1'",
     {("org.invented:kit", "1", 7)}, {"dependency form not read": [3, 4]}),
], ids=["if", "if on its own line", "parameters", "a value", "switch", "try", "arguments",
        "arguments in a block", "arguments after a condition", "a sum", "modules", "the block of a plugin"])
def test_what_a_groovy_statement_holds_is_read_by_the_grammar(tmp_path, statement, rows, gaps):
    got, left = _gradle(tmp_path, {"build.gradle": f"dependencies {{\n  {statement}\n}}\n"})
    assert got == {(name, version, f"build.gradle#L{line}") for name, version, line in rows}
    assert left == {("build.gradle", cause): lines for cause, lines in gaps.items()}


@pytest.mark.parametrize("script, old, sure", [
    ("build.gradle.kts", 'if (old) {\n    api("org.invented:kit:2")\n  }', 'api("org.invented:kit:1")'),
    ("build.gradle", "if (old) {\n    api 'org.invented:kit:2'\n  }", "api 'org.invented:kit:1'")], ids=["kotlin", "groovy"])
def test_the_dependency_of_a_script_is_the_one_that_applies_for_certain_wherever_a_condition_writes_another(
        tmp_path, script, old, sure):
    """A package has one row in a script. The line of the one in a condition stays in the gap, and is the row where no
    other names the package."""
    gap = lambda line: {(script, "conditional dependency"): [line]}  # noqa: E731
    assert _gradle(tmp_path / "after", {script: f"dependencies {{\n  {old}\n  {sure}\n}}\n"}) == (
        {("org.invented:kit", "1", f"{script}#L5")}, gap(3))
    assert _gradle(tmp_path / "before", {script: f"dependencies {{\n  {sure}\n  {old}\n}}\n"}) == (
        {("org.invented:kit", "1", f"{script}#L2")}, gap(4))
    assert _gradle(tmp_path / "alone", {script: f"dependencies {{\n  {old}\n}}\n"}) == (
        {("org.invented:kit", "2", f"{script}#L3")}, gap(3))


def test_a_link_of_a_chain_of_calls_is_not_read_with_all_that_comes_before_it(tmp_path, monkeypatch):
    """What the grammar gives as the name of a link is the whole chain up to it: a short script would cost the square of its length."""
    parse, read = jvm_files.gradle_syntax.tree, []

    def tree(*of):
        root, said, picked = parse(*of)
        return root, lambda node: read.append(len(text := said(node))) or text, picked

    monkeypatch.setattr(jvm_files.gradle_syntax, "tree", tree)
    script = f"dependencies {{\n  names{'.sorted()' * 1000}\n}}\n"
    assert _gradle(tmp_path, {"build.gradle.kts": script}) == (set(), {})
    assert sum(read) < 10 * len(script)


def test_every_gradle_script_of_the_project_is_read_and_one_it_does_not_hold_is_a_gap(tmp_path):
    """A build can keep dependencies in a script that it applies, and `--init-script` in one that none applies: each is read
    with its own line. Gradle resolves the path against the folder of the project (`Project.uri`), also for a script that
    another one applies, and an expression can give that folder. A script elsewhere leaves a gap at the line that applies it."""
    rows, gaps = _gradle(tmp_path, {
        "build.gradle": "apply from: 'gradle/release.gradle'\n",
        "gradle/release.gradle": "apply from: 'gradle/publish.gradle'\nbuildscript { dependencies { classpath 'org.invented:ship:1' } }\n",
        "gradle/publish.gradle": "ext.target = 'shop'\n",
        "gradle/init.gradle.kts": 'initscript {\n  dependencies { classpath("org.invented:lint:$line") }\n}\n',
        "app/build.gradle": "apply plugin: 'java'\napply from: '../common.gradle'\n"
                            "apply from: 'https://shop.example/publish.gradle'\n"
                            "if (release) { apply from: rootProject.file('signing.gradle') }\n"
                            'apply from: "$rootDir/common.gradle"\nproject.apply(from: new File(rootDir, "common.gradle"))\n'
                            "apply from: choose('common.gradle', 'other.gradle')\n",
        "common.gradle": "dependencies {\n  implementation 'org.invented:kit:1'\n  api name\n}\nrelease from: 'stable'\n",
        "web/build.gradle.kts": 'apply(plugin = "java")\napply(from = "../quality.gradle.kts")\napply(from = "missing.gradle.kts")\n'
                                'apply(from = rootProject.file("quality.gradle.kts"))\ntasks.jar { from("docs") }\nrelease(from = "stable")\n',
        "quality.gradle.kts": 'plugins { @Suppress("x") id("com.acme.lint") version "2" }\n'})
    assert rows == {("org.invented:ship", "1", "gradle/release.gradle#L2"), ("org.invented:lint", None, "gradle/init.gradle.kts#L2"),
                    ("org.invented:kit", "1", "common.gradle#L2"),
                    ("com.acme.lint:com.acme.lint.gradle.plugin", "2", "quality.gradle.kts#L1")}
    assert gaps == {("app/build.gradle", "applied script not read"): [3, 4, 7], ("common.gradle", "dependency form not read"): [3],
                    ("web/build.gradle.kts", "applied script not read"): [3]}


@pytest.mark.parametrize("script, text, unread", [
    ("gradle/publish.gradle", "def user = known ? given : 'nobody'\npublish {\n  repo = 'maven'\n}\n", False),
    ("kit/plugin.gradle", "/// Taken from the dependencies of another kit\napply plugin: Kit\nclass Kit {\n"
     "  def os = mac ? 'mac' : 'linux'\n  void apply(Project project) { project.plugins.hasPlugin('java') }\n}\n", False),
    ("gradle/publish.gradle.kts", "// the dependencies\nfun (\n", False),
    ("gradle/common.gradle", "def user = known ? given : 'nobody'\ndependencies { api 'org.invented:kit:1' }\n", True),
    ("gradle/quoted.gradle", "def name = text =~ /it's/\ndependencies {\n  api 'org.invented:kit:1'\n}\n", True),
    ("gradle/more.gradle", "def user = known ? given : 'nobody'\napply from: 'common.gradle'\n", True),
    ("buildSrc/src/main/groovy/shop.gradle", "plugins { id 'com.acme.lint' }\ndef user = known ? given : 'nobody'\n", True),
    ("gradle/common.gradle.kts", 'dependencies { api("org.invented:kit:1") }\nfun (\n', True),
    ("app/build.gradle", "def user = known ? given : 'nobody'\n", True),
], ids=["nothing", "a comment and a member", "kotlin, nothing", "dependencies", "in an open text", "another script", "plugins",
        "kotlin, dependencies", "a build"])
def test_a_script_its_grammar_does_not_read_is_a_gap_where_it_can_declare_something(tmp_path, script, text, unread):
    """A script that is no build's holds other things too (a task, a publication): where it names no dependency, no plugin
    and no other script, nothing is missing from the map."""
    with open_snapshot(manifest := _snapshot(tmp_path, {"settings.gradle": "", script: text})) as store:
        result = jvm_files.run(premap.Context(manifest, store))
    assert [g["path"] for g in result["gaps"] if g["kind"] == "manifest_unreadable"] == [script] * unread
    assert "packages" not in result["facts"]


def test_a_script_that_is_no_build_s_asks_for_no_wrapper_nor_java_version(tmp_path):
    with open_snapshot(manifest := _snapshot(tmp_path, {"tools/release.gradle": "dependencies { api 'org.invented:kit:1' }\n"})) as store:
        result = jvm_files.run(premap.Context(manifest, store))
    assert [p["declared_in"] for p in result["facts"]["packages"]] == ["tools/release.gradle#L1"]
    assert result["gaps"] == [] and result["facts"]["toolchains"] == []


def test_the_dependencies_of_a_kotlin_source_set_are_read(tmp_path):
    """Kotlin Multiplatform's `KotlinSourceSet.dependencies`, by the source set's accessor or inside its block."""
    rows, gaps = _gradle(tmp_path, {"build.gradle.kts": (
        'kotlin {\n  sourceSets {\n    commonMain.dependencies {\n      implementation("org.invented:kit:1")\n'
        '      implementation(compose.runtime)\n    }\n    jvmMain { dependencies { api("org.invented:clock:2") } }\n  }\n}\n'
        'tasks.proto { all().forEach { it.plugins { id("com.acme.grpc") } } }\n')})
    assert rows == {("org.invented:kit", "1", "build.gradle.kts#L4"), ("org.invented:clock", "2", "build.gradle.kts#L7")}
    assert gaps == {("build.gradle.kts", "dependency form not read"): [5]}


def test_jvm_files_carry_pom_and_gradle_versions_and_the_catalog_s(tmp_path):
    files = {
        "pom.xml": '<project xmlns="http://maven.apache.org/POM/4.0.0">'
                   "<parent><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-parent</artifactId>"
                   "<version>3.2.0</version></parent><groupId>com.acme</groupId><artifactId>api</artifactId>"
                   "<properties><jackson.version>2.17.0</jackson.version></properties><dependencies>"
                   "<dependency><groupId>com.fasterxml.jackson.core</groupId><artifactId>jackson-databind</artifactId>"
                   "<version>${jackson.version}</version></dependency>"
                   "<dependency><groupId>org.slf4j</groupId><artifactId>slf4j-api</artifactId>"
                   "<version>${slf4j.version}</version></dependency>"
                   "<dependency><groupId>org.springframework</groupId><artifactId>spring-web</artifactId></dependency>"
                   "<dependency><groupId>org.springframework</groupId><artifactId>spring-core</artifactId></dependency>"
                   "</dependencies><dependencyManagement><dependencies><dependency><groupId>org.springframework</groupId>"
                   "<artifactId>spring-core</artifactId><version>6.1.0</version></dependency></dependencies>"
                   "</dependencyManagement><build><plugins><plugin><artifactId>maven-compiler-plugin</artifactId>"
                   "<version>3.13.0</version></plugin><plugin><artifactId>maven-surefire-plugin</artifactId></plugin>"
                   "</plugins><pluginManagement><plugins><plugin><artifactId>maven-surefire-plugin</artifactId>"
                   "<version>3.2.5</version></plugin></plugins></pluginManagement></build></project>\n",
        "g/settings.gradle.kts": 'rootProject.name = "g"\n',
        "g/gradle/libs.versions.toml": (
            '[versions]\nktor = "3.0.0"\n[libraries]\n'
            'ktor-core = { module = "io.ktor:ktor-server-core", version.ref = "ktor" }\n'
            'junit = { group = "org.junit.jupiter", name = "junit-jupiter", version = "5.11.0" }\n'
            'slf4j = { module = "org.slf4j:slf4j-api" }\n'
            'strict = { module = "a.b:c", version = { strictly = "1.0" } }\n'
            '[plugins]\nspring = { id = "org.springframework.boot", version = "3.4.0" }\n'),
        "g/build.gradle.kts": (
            'plugins {\n  id("org.springframework.boot") version "3.4.0"\n  kotlin("plugin.serialization") version "2.0.0"\n'
            '  id("io.spring.dependency-management")\n}\n'
            'dependencies {\n  implementation("org.junit.jupiter:junit-jupiter:5.11.0")\n'
            '  implementation("com.squareup.okhttp3:okhttp")\n  implementation("io.x:y:$yVersion")\n'
            '  implementation(libs.ktor.core)\n}\n'),
        "h/settings.gradle": "rootProject.name = 'h'\n",
        "h/build.gradle": "plugins {\n  id 'org.flywaydb.flyway' version '10.0.0'\n}\n",
    }
    got = _versions(tmp_path, files, jvm_files)
    toml, kts = "g/gradle/libs.versions.toml", "g/build.gradle.kts"
    assert got == {
        ("maven", "org.springframework.boot:spring-boot-starter-parent", "pom.xml"): "3.2.0",
        ("maven", "com.fasterxml.jackson.core:jackson-databind", "pom.xml"): "2.17.0",
        ("maven", "org.slf4j:slf4j-api", "pom.xml"): None,
        ("maven", "org.springframework:spring-web", "pom.xml"): None,
        ("maven", "org.springframework:spring-core", "pom.xml"): "6.1.0",  # the managed section's version
        ("maven", "org.apache.maven.plugins:maven-compiler-plugin", "pom.xml"): "3.13.0",
        ("maven", "org.apache.maven.plugins:maven-surefire-plugin", "pom.xml"): "3.2.5",
        ("maven", "io.ktor:ktor-server-core", toml): "3.0.0",
        ("maven", "org.junit.jupiter:junit-jupiter", toml): "5.11.0",
        ("maven", "org.slf4j:slf4j-api", toml): None,
        ("maven", "a.b:c", toml): None,
        ("maven", jvm_files._marker("org.springframework.boot"), toml): "3.4.0",
        ("maven", jvm_files._marker("org.springframework.boot"), kts): "3.4.0",
        ("maven", jvm_files._marker("org.jetbrains.kotlin.plugin.serialization"), kts): "2.0.0",
        ("maven", jvm_files._marker("io.spring.dependency-management"), kts): None,
        ("maven", "org.junit.jupiter:junit-jupiter", kts): "5.11.0",
        ("maven", "com.squareup.okhttp3:okhttp", kts): None,
        ("maven", "io.x:y", kts): None,
        ("maven", jvm_files._marker("org.flywaydb.flyway"), "h/build.gradle"): "10.0.0",
    }


def test_a_gradle_plugin_is_one_package_with_the_artifact_gradle_publishes_for_it(tmp_path):
    """Gradle looks a plugin up by its id as `<id>:<id>.gradle.plugin` (Plugin Marker Artifacts), the name Mercury gives:
    a script's plugin and a catalog's, with its uses, are one package each. One of Gradle's own distribution is none."""
    files = {
        "settings.gradle.kts": 'rootProject.name = "shop"\n',
        "gradle/libs.versions.toml": '[plugins]\ncodegen = { id = "com.acme.codegen", version = "2.0" }\n'
                                     'java = { id = "org.gradle.java", version = "1" }\n',
        "build.gradle.kts": 'plugins {\n  alias(libs.plugins.codegen)\n  id("com.acme.publish") version "1.1"\n'
                            '  kotlin("jvm") version "2.0.0"\n  id("org.gradle.java")\n'
                            '  id("org.gradle.toolchains.foojay-resolver") version "0.9"\n}\n'}
    asked = {"com.acme.codegen": "2.0", "com.acme.publish": "1.1", "org.jetbrains.kotlin.jvm": "2.0.0",
             "org.gradle.toolchains.foojay-resolver": "0.9"}
    said = [{"ecosystem": "maven", "name": f"{name}:{name}.gradle.plugin", "version": version,
             "declared_in": "build.gradle.kts"} for name, version in asked.items()]
    with open_snapshot(_snapshot(tmp_path, files)) as store:
        found = premap.derive(tmp_path / "out" / "manifest.sqlite", store, sources=(jvm_files, premap.stack_packages),
                              stack={"package_source": stack_analyser.VERSION, "ran": ["stack-analyser"], "packages": said})
    assert [(p["name"], p["version"], p["declared_in"], p.get("used_in"), len(p["sources"])) for p in found["packages"]] == [
        ("com.acme.codegen:com.acme.codegen.gradle.plugin", "2.0", "gradle/libs.versions.toml#L2", ["build.gradle.kts#L2"], 2),
        ("com.acme.publish:com.acme.publish.gradle.plugin", "1.1", "build.gradle.kts#L3", None, 2),
        ("org.jetbrains.kotlin.jvm:org.jetbrains.kotlin.jvm.gradle.plugin", "2.0.0", "build.gradle.kts#L4", None, 2),
        ("org.gradle.toolchains.foojay-resolver:org.gradle.toolchains.foojay-resolver.gradle.plugin", "0.9",
         "build.gradle.kts#L6", None, 2)]
    assert [(t["tool"], t["version"], t["declared_in"]) for t in found["toolchains"]] == [
        ("kotlin", "2.0.0", "build.gradle.kts")]


def test_a_package_of_the_version_catalog_is_one_entry_used_by_each_build_script(tmp_path):
    """The catalog writes the version: one package, declared at the catalog's line, used at each script's `libs.*`."""
    project = tmp_path / "proj"
    files = {
        "settings.gradle.kts": 'rootProject.name = "inventory"\ninclude(":domain", ":api")\n',
        "gradle/libs.versions.toml": (
            '[versions]\njackson = "2.18.1"\n\n[libraries]\n'
            'jackson-databind = { module = "com.fasterxml.jackson.core:jackson-databind", version.ref = "jackson" }\n'),
        "domain/build.gradle.kts": "dependencies {\n    implementation(libs.jackson.databind)\n}\n",
        "api/build.gradle.kts": "dependencies {\n    implementation(libs.jackson.databind)\n}\n",
    }
    for rel, text in files.items():
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest)
    assert [(p["declared_in"], p["version"], p["used_in"]) for p in record["packages"]
            if p["name"] == "com.fasterxml.jackson.core:jackson-databind"] == [
        ("gradle/libs.versions.toml#L5", "2.18.1", ["api/build.gradle.kts#L2", "domain/build.gradle.kts#L2"])]


def test_two_groups_that_take_a_package_from_a_catalog_are_two_requests():
    """The reader of the project's files has the version of the catalog. The scanner has only the group of each request:
    what it gives with another version is one more."""
    asked = [{"ecosystem": "npm", "name": "react", "declared_in": "web/package.json", "group": group}
             for group in ("devDependencies", "peerDependencies")]
    read = [{**row, "catalog": "catalog:default", "version": "^18.3.1"} for row in asked]
    joined = premap.join([{"source": "npm-files@1", "rank": "reader", "facts": {"packages": read}},
                          {"source": "stack-analyser@1", "rank": "scanner", "facts": {"packages": [
                              {**asked[0], "version": "^17.0.2"}, *asked[::-1]]}}])["packages"]
    assert [(p["group"], p["version"], p["sources"]) for p in joined] == [
        *((row["group"], "^18.3.1", ["npm-files@1", "stack-analyser@1"]) for row in asked),
        ("devDependencies", "^17.0.2", ["stack-analyser@1"])]


@pytest.mark.parametrize("ecosystem,central,member,own", [
    ("npm", {"declared_in": "pnpm-workspace.yaml", "catalog": "catalog:default"}, "web/package.json",
     {"group": "peerDependencies", "version": "^2.1.0"}),
    ("crates", {"declared_in": "Cargo.toml"}, "core/Cargo.toml", {"version": "0.9"}),
], ids=["the version of the catalog, written in place", "another version"])
def test_a_request_of_its_own_stays_beside_the_one_taken_from_the_shared_file(ecosystem, central, member, own):
    package = {"ecosystem": ecosystem, "name": "kit"}
    joined = premap.join([
        {"source": "stack-analyser@1", "rank": "reader", "facts": {"packages": [
            {**package, **central, "version": "^2.1.0", "used_in": [member]}]}},
        {"source": "files@1", "rank": "reader", "facts": {"packages": [{**package, **own, "declared_in": f"{member}#L5"}]}},
    ])["packages"]
    assert [(p["declared_in"], p["version"]) for p in joined] == [
        (central["declared_in"], "^2.1.0"), (f"{member}#L5", own["version"])]


def _pom_sources(model, read):
    """What Maven's model, the reader of the poms (`read`, with lines) and the scanner (the same, without) state."""
    return [{"source": source, "rank": rank, "facts": {"packages": rows}} for source, rank, rows in (
        ("maven@1", "model", model), ("jvm-files@1", "reader", read),
        ("stack-analyser@1", "scanner", [{**row, "declared_in": row["declared_in"].split("#")[0]} for row in read]))]


def test_the_role_a_pom_gives_an_artifact_keeps_its_requests_apart():
    """A pom can depend on the artifact that is its parent or a BOM it imports: three requests, each with its line, its
    version and the sources that read it."""
    kit = {"ecosystem": "maven", "name": "org.invented:platform"}
    parent, bom, asked = ({**kit, "declared_in": "pom.xml#L4", "version": "6", "role": "parent"},
                          {**kit, "declared_in": "pom.xml#L9", "version": "7", "role": "bom"}, {**kit, "declared_in": "pom.xml#L15"})
    joined = premap.join(_pom_sources([{**kit, "declared_in": "pom.xml"}, bom], [parent, bom, asked]))["packages"]
    assert {p["declared_in"]: (p.get("role"), p.get("version"), len(p["sources"]), "conflicts" in p) for p in joined} == {
        "pom.xml#L4": ("parent", "6", 2, False), "pom.xml#L9": ("bom", "7", 3, False), "pom.xml#L15": (None, None, 3, False)}


@pytest.mark.parametrize("model, expected", [
    ([], {("pom.xml#L5", "1", 2), ("pom.xml#L10", "2", 2)}),
    ([("pom.xml#L10", "2")], {("pom.xml#L5", "1", 2), ("pom.xml#L10", "2", 3)}),
    ([("pom.xml#L5", "1"), ("pom.xml#L10", "2")], {("pom.xml#L5", "1", 3), ("pom.xml#L10", "2", 3)}),
], ids=["not run", "the second in force", "both in force"])
def test_two_imports_of_one_bom_are_two_requests_each_at_its_line(model, expected):
    """A profile can import the release that replaces the one of the pom, and the model then states that one alone."""
    bom = {"ecosystem": "maven", "name": "org.invented:platform-bom", "role": "bom"}
    rows = [[{**bom, "declared_in": place, "version": version} for place, version in said]
            for said in (model, [("pom.xml#L5", "1"), ("pom.xml#L10", "2")])]
    joined = premap.join(_pom_sources(*rows))["packages"]
    assert {(p["declared_in"], p["version"], len(p["sources"])) for p in joined} == expected
    assert len(joined) == 2 and not [p for p in joined if "conflicts" in p]


def test_another_release_at_the_line_of_an_import_is_a_conflict_of_that_import():
    """An active profile can give the property of the version another value: one import, and what the pom writes for it."""
    bom = {"ecosystem": "maven", "name": "org.invented:platform-bom", "role": "bom", "declared_in": "pom.xml#L5"}
    [joined] = premap.join(_pom_sources([{**bom, "version": "8"}], [{**bom, "version": "7"}]))["packages"]
    assert (joined["version"], [(c["value"], c["source"]) for c in joined["conflicts"]]) == (
        "8", [("7", "jvm-files@1"), ("7", "stack-analyser@1")])


def test_the_join_folds_a_unit_s_entry_into_the_central_package_it_uses():
    """Another source's entry at a file of `used_in` is that use (its line kept); its entry at the central file joins."""
    model = {"ecosystem": "nuget", "name": "Serilog", "declared_in": "Directory.Packages.props", "version": "4.1.0",
             "used_in": ["a/A.csproj", "b/B.csproj"]}
    readers = [{"ecosystem": "nuget", "name": "Serilog", "declared_in": "Directory.Packages.props#L6", "version": "4.1.0"},
               {"ecosystem": "nuget", "name": "serilog", "declared_in": "a/A.csproj#L7", "version": "4.1.0"},
               {"ecosystem": "nuget", "name": "Serilog", "declared_in": "c/C.csproj#L3", "version": "3.0.0"}]
    other_csproj = [{"ecosystem": "nuget", "name": "Serilog", "declared_in": "b/B.csproj"}]
    joined = premap.join([{"source": "dotnet@1", "rank": "model", "facts": {"packages": [model]}},
                          {"source": "project-files@1", "rank": "reader", "facts": {"packages": readers}},
                          {"source": "stack-analyser@1", "rank": "reader", "facts": {"packages": other_csproj}}])["packages"]
    assert [(p["declared_in"], p.get("used_in"), p["sources"]) for p in joined] == [
        ("Directory.Packages.props#L6", ["a/A.csproj#L7", "b/B.csproj"], ["dotnet@1", "project-files@1", "stack-analyser@1"]),
        ("c/C.csproj#L3", None, ["project-files@1"])]
    assert service_registry.step1_packages(Path("unused"), {"packages": joined}) == [
        ("nuget", "Serilog", "Directory.Packages.props", 6, "4.1.0"), ("nuget", "Serilog", "a/A.csproj", 7, "4.1.0"),
        ("nuget", "Serilog", "b/B.csproj", None, "4.1.0"), ("nuget", "Serilog", "c/C.csproj", 3, "3.0.0")]


@pytest.mark.parametrize("first,written,version,conflicts", [
    (("dotnet@1", "model", "1.2.3"), "$(KitVersion)", "1.2.3", None),
    (("dotnet@1", "model", "1.2.3"), "1.2.0", "1.2.3", ["1.2.0"]), (None, "$(KitVersion)", "$(KitVersion)", None),
    # No evaluation answers here: a reader that evaluates nothing holds another version, and the file says both.
    (("project-files@1", "reader", "1.0.0"), "$(KitVersion)", "1.0.0", ["$(KitVersion)"])],
    ids=["evaluated", "another version", "not evaluated", "a reader's version"])
def test_an_msbuild_expression_is_no_version_beside_the_one_it_evaluates_to(first, written, version, conflicts):
    package = {"ecosystem": "nuget", "name": "Kit", "declared_in": "App.csproj"}
    parts = [{"source": source, "rank": rank, "facts": {"packages": [{**package, "version": said}]}}
             for source, rank, said in filter(None, [first])]
    [joined] = premap.join([*parts, {"source": "stack-analyser@1", "rank": "scanner",
                                     "facts": {"packages": [{**package, "version": written}]}}])["packages"]
    assert joined["version"] == version
    assert conflicts == ([c["value"] for c in joined["conflicts"]] if "conflicts" in joined else None)


@pytest.mark.parametrize("read,scanned,conflicts", [
    (">=4,<8", "<8,>=4", None), ("<8,>=4", "(>=4,<8)", None), ("^8.1", "^8.1", None),
    (">=4,<8", "<9,>=4", ["<9,>=4"]), ("^8.1", "^8.2", ["^8.2"])],
    ids=["another order", "in parentheses", "Poetry's own", "another constraint", "another one of Poetry"])
def test_two_spellings_of_a_python_constraint_are_one_request(read, scanned, conflicts):
    package = {"ecosystem": "pypi", "name": "till", "declared_in": "pyproject.toml"}
    [joined] = premap.join([
        {"source": "modules.py@1", "rank": "reader", "facts": {"packages": [{**package, "version": read}]}},
        {"source": "stack-analyser@1", "rank": "scanner", "facts": {"packages": [{**package, "version": scanned}]}},
    ])["packages"]
    assert joined["version"] == read
    assert conflicts == ([c["value"] for c in joined["conflicts"]] if "conflicts" in joined else None)


@pytest.mark.parametrize("address", ["https://shop:s3cr3t@host/till", "git+ssh://shop:s3cr3t@host/till.git#v2"])
@pytest.mark.parametrize("manifest, text", [
    ("pyproject.toml", '[project]\nname="a"\n[tool.poetry.dependencies]\ntill = "VERSION"\n'),
    ("Pipfile", '[packages]\ntill = "VERSION"\n'),
    ("composer.json", '{"name":"s/a","require":{"s/till":"VERSION"}}'),
    ("pubspec.yaml", "name: a\ndependencies:\n  till: VERSION\n"),
    ("Gemfile", 'source "https://rubygems.org"\ngem "till", "VERSION"\n'),
    ("mix.exs", 'defmodule A.MixProject do\n  use Mix.Project\n  def project, do: [app: :a, deps: deps()]\n'
                '  defp deps, do: [{:till, "VERSION"}]\nend\n'),
    ("pom.xml", "<project><groupId>s</groupId><artifactId>a</artifactId><version>1</version><dependencies><dependency>"
                "<groupId>s</groupId><artifactId>till</artifactId><version>VERSION</version></dependency></dependencies></project>"),
    ("build.gradle.kts", 'plugins {\n    id("s.till") version "VERSION"\n}\n'),
], ids=["Poetry", "Pipfile", "Composer", "Pub", "Bundler", "Hex", "Maven", "Gradle"])
def test_an_address_given_as_a_version_is_none(tmp_path, manifest, text, address):
    """No tool takes it, and it can hold a password. The package stays, and so does a version that is one."""
    def found(folder, version):
        given = _snapshot(tmp_path / folder, {manifest: text.replace("VERSION", version)})
        sources = (premap.module_graph, premap.jvm_files, premap.project_files)
        with open_snapshot(given) as store:
            record = premap.derive(given, store, sources=sources, stack={"package_source": stack_analyser.VERSION, "ran": [], "packages": []})
        assert "s3cr3t" not in json.dumps(record)
        return [(package["name"], package.get("version")) for package in record["packages"]]

    [(name, version)] = found("address", address)
    assert "till" in name and version is None
    assert found("version", "1.2.3") == [(name, "1.2.3")]


def test_an_address_is_no_version_of_a_toolchain_nor_of_an_imported_bom(tmp_path):
    """The reader keeps what a BOM's version writes when a property of another pom is in it (`expression`)."""
    address = "https://shop:s3cr3t@host/till"
    manifest = _snapshot(tmp_path, {"pom.xml": (
        f"<project><groupId>s</groupId><artifactId>a</artifactId><version>1</version><properties><java.version>{address}"
        "</java.version></properties><dependencyManagement><dependencies><dependency><groupId>s</groupId><artifactId>bom"
        f"</artifactId><version>{address}/${{of.another}}</version><type>pom</type><scope>import</scope></dependency>"
        "</dependencies></dependencyManagement></project>")})
    with open_snapshot(manifest) as store:
        record = premap.derive(manifest, store, sources=(jvm_files,))
    assert "s3cr3t" not in json.dumps(record)
    assert [(p["name"], p["role"]) for p in record["packages"]] == [("s:bom", "bom")]
    assert [t["tool"] for t in record["toolchains"]] == ["java"]


@pytest.mark.parametrize("version", ["npm:till@1.2", "workspace:^1.2", "file:../till", "1.2.3+build", "${revision}",
                                     "3.24@sha256:f59abe", "dev-main#1a2b3c", "git@host:shop/till.git#v2"])
def test_a_version_with_a_colon_or_a_sign_stays(version):
    row = {"ecosystem": "npm", "name": "till", "declared_in": "package.json", "version": version}
    [joined] = premap.join([{"source": "npm-files@1", "rank": "reader", "facts": {"packages": [row]}}])["packages"]
    assert joined["version"] == version


def test_a_python_package_that_two_groups_ask_for_stays_two_rows_however_each_source_spells_it():
    package = {"ecosystem": "pypi", "name": "till", "declared_in": "pyproject.toml"}
    joined = premap.join([
        {"source": "modules.py@1", "rank": "reader", "facts": {"packages": [
            {**package, "group": "main", "version": ">=4,<8"}, {**package, "group": "dev", "version": ">=5,<9"}]}},
        {"source": "stack-analyser@1", "rank": "scanner", "facts": {"packages": [
            {**package, "version": version} for version in ("<9,>=5", "<8,>=4", "<10,>=6")]}},
    ])["packages"]
    assert [(p.get("group"), p["version"], len(p["sources"])) for p in joined] == [
        ("main", ">=4,<8", 2), ("dev", ">=5,<9", 2), (None, "<10,>=6", 1)]


NET8, NET9 = "'$(TargetFramework)' == 'net8.0'", "'$(TargetFramework)' == 'net9.0'"
IN8, IN9 = (f'<Version Condition="{one}">{version}</Version>' for one, version in ((NET8, "8.0.1"), (NET9, "9.0.0")))


def _joined(*parts):
    """The rows of one reference to Kit, as (version, condition, sources, conflicts). Each part: (source, rank, [(version, condition)])."""
    package = {"ecosystem": "nuget", "name": "Kit", "declared_in": "App.csproj"}
    joined = premap.join([{"source": source, "rank": rank, "facts": {"packages": [
        {**package, **{key: value for key, value in (("version", version), ("target", target)) if value}}
        for version, target in rows]}} for source, rank, rows in parts])["packages"]
    return [(row.get("version"), row.get("target"), row["sources"], [c["value"] for c in row.get("conflicts", ())]) for row in joined]


def test_two_conditions_of_an_msbuild_file_are_two_requests_in_every_source():
    """The row that MSBuild evaluated joins the one with its condition. The other alternative is no conflict with it."""
    written = [("8.0.1", NET8), ("9.0.0", NET9)]
    assert _joined(("dotnet@1", "model", [("9.0.0", NET9)]), ("project-files@1", "reader", written),
                   ("stack-analyser@1", "scanner", written[::-1])) == [
        ("9.0.0", NET9, ["dotnet@1", "project-files@1", "stack-analyser@1"], []),
        ("8.0.1", NET8, ["project-files@1", "stack-analyser@1"], [])]


@pytest.mark.parametrize("evaluated,rows", [
    ("1.8.0", [("1.8.0", None, ["dotnet@1"], []), ("$(Kit8)", NET8, ["project-files@1", "stack-analyser@1"], []),
               ("9.0.0", NET9, ["project-files@1", "stack-analyser@1"], [])]),
    ("9.0.0", [("9.0.0", NET9, ["dotnet@1", "project-files@1", "stack-analyser@1"], []),
               ("$(Kit8)", NET8, ["project-files@1", "stack-analyser@1"], [])])], ids=["of neither row", "of one row"])
def test_a_version_that_msbuild_evaluated_without_its_condition_is_not_given_one_by_chance(evaluated, rows):
    assert _joined(("dotnet@1", "model", [(evaluated, None)]), ("project-files@1", "reader", [(None, NET8), ("9.0.0", NET9)]),
                   ("stack-analyser@1", "scanner", [("$(Kit8)", NET8), ("9.0.0", NET9)])) == rows


def test_a_reference_with_a_condition_whose_versions_another_file_gives_is_no_request_of_its_own():
    """Each row of the reader has the condition of the reference and that of the version. The scanner has the first alone."""
    ci = "'$(CI)' == ''"
    both = [("8.0.1", f"({ci}) and ({NET8})"), ("9.0.0", f"({ci}) and ({NET9})")]
    assert _joined(("project-files@1", "reader", both), ("stack-analyser@1", "scanner", [(None, ci)])) == [
        (*both[0], ["project-files@1", "stack-analyser@1"], []), (*both[1], ["project-files@1"], [])]


def test_the_references_to_one_package_join_in_a_time_that_grows_with_their_number():
    """A file of an untrusted repository can ask for a package under many conditions, with one version for them all."""
    import time

    asked = [f"'$(Kit)' == '{i}'" for i in range(20_000)]
    reader = [("8.0.1", f"({one}) and ({NET8})") for one in asked]
    start = time.perf_counter()
    found = _joined(("project-files@1", "reader", reader), ("stack-analyser@1", "scanner", [(None, one) for one in asked]))
    assert [(version, target) for version, target, *_ in found] == reader
    assert time.perf_counter() - start < 10


def test_a_reference_whose_versions_another_file_gives_is_no_request_of_its_own():
    """The scanner reads the project alone. The reader has one row for each version that the central file gives it."""
    assert _joined(("project-files@1", "reader", [("8.0.1", NET8), ("9.0.0", NET9)]),
                   ("stack-analyser@1", "scanner", [(None, None)])) == [
        ("8.0.1", NET8, ["project-files@1", "stack-analyser@1"], []), ("9.0.0", NET9, ["project-files@1"], [])]


def test_a_catalog_or_workspace_entry_is_one_package_used_by_each_member(tmp_path, real_stack):
    from test_mercury import recognize
    _, facts = recognize(tmp_path, {
        "pnpm-workspace.yaml": "catalog:\n  react: ^18.3.1\ncatalogs:\n  legacy:\n    react: ^17.0.2\n",
        "apps/web/package.json": '{"peerDependencies": {\n  "react": "catalog:",\n  "zod": "catalog:"}}\n',
        "apps/old/package.json": '{"dependencies": {\n  "react": "catalog:legacy"}}\n',
        "tools/pnpm-workspace.yaml": "catalog:\n  react: ^19.0.0\n",
        "tools/cli/package.json": {"dependencies": {"react": "catalog:"}},
        "Cargo.toml": '[workspace]\nmembers = ["crates/core"]\n[workspace.dependencies]\nserde = "1.0.210"\n',
        "crates/core/Cargo.toml": '[package]\nname = "core"\n[dependencies]\nserde.workspace = true\n'})
    assert sorted((p["name"], p["declared_in"], p.get("version"), p.get("used_in", [])) for p in facts["packages"]) == [
        ("react", "pnpm-workspace.yaml", "^17.0.2", ["apps/old/package.json#L2"]),
        ("react", "pnpm-workspace.yaml", "^18.3.1", ["apps/web/package.json#L2"]),
        ("react", "tools/pnpm-workspace.yaml", "^19.0.0", ["tools/cli/package.json#L1"]),
        ("serde", "Cargo.toml#L4", "1.0.210", ["crates/core/Cargo.toml#L4"]),
        ("zod", "apps/web/package.json#L3", None, [])]
    sites = service_registry.package_sites(Path("unused"), facts)
    assert {(path, p["version"], p.get("group")) for _, name, path, _, p in sites
            if name == "react" and path.startswith("apps/")} == {
        ("apps/web/package.json", "^18.3.1", "peerDependencies"),
        ("apps/old/package.json", "^17.0.2", "dependencies")}


def test_project_files_carry_the_project_s_version_or_the_central_one(tmp_path):
    files = {
        "Directory.Packages.props": '<Project><ItemGroup><PackageVersion Include="xunit" Version="2.9.0" />'
                                    '<PackageVersion Include="Polly" Version="8.2.0" /></ItemGroup></Project>',
        "src/App/App.csproj": '<Project Sdk="Microsoft.NET.Sdk.Web"><ItemGroup>'
                              '<PackageReference Include="Serilog" Version="3.1.1" />'
                              '<PackageReference Include="Dapper"><Version>2.1.35</Version></PackageReference>'
                              '<PackageReference Include="xunit" />'
                              '<PackageReference Include="Polly" VersionOverride="8.4.0" />'
                              '<PackageReference Include="Npgsql" Version="$(NpgsqlVersion)" />'
                              '<PackageReference Include="Humanizer" /></ItemGroup></Project>',
        "other/Other.csproj": '<Project Sdk="Microsoft.NET.Sdk"><ItemGroup><PackageReference Include="xunit" />'
                              "</ItemGroup></Project>",
        "other/Directory.Packages.props": '<Project><ItemGroup><PackageVersion Include="xunit" Version="2.8.0" />'
                                          "</ItemGroup></Project>",
    }
    got = _versions(tmp_path, files, project_files)
    app = "src/App/App.csproj"
    assert got == {
        ("nuget", "xunit", "Directory.Packages.props"): "2.9.0",
        ("nuget", "Polly", "Directory.Packages.props"): "8.2.0",
        ("nuget", "Serilog", app): "3.1.1",
        ("nuget", "Dapper", app): "2.1.35",
        ("nuget", "xunit", app): "2.9.0",
        ("nuget", "Polly", app): "8.4.0",
        ("nuget", "Npgsql", app): None,
        ("nuget", "Humanizer", app): None,
        ("nuget", "xunit", "other/Directory.Packages.props"): "2.8.0",
        ("nuget", "xunit", "other/Other.csproj"): "2.8.0",  # the nearest Directory.Packages.props above the project
    }


def _items(*rows):
    """An MSBuild file whose items are `rows`, one on each line from the second."""
    return "<Project><ItemGroup>\n" + "\n".join(rows) + "\n</ItemGroup></Project>\n"


def _read(central, project) -> dict:
    """What the reader states of a central file and of the project below it: {file: [(name, version, condition, line)]}."""
    from types import SimpleNamespace

    texts = {"Directory.Packages.props": central, "App/App.csproj": project}
    result = project_files.run(SimpleNamespace(inventory=SimpleNamespace(files=list(texts), text=texts.__getitem__)))
    out = {"Directory.Packages.props": [], "App/App.csproj": []}
    for row in result["facts"]["packages"] if result else ():
        path, _, line = row["declared_in"].partition("#L")
        out[path].append((row["name"], row.get("version"), row.get("target"), int(line)))
    return out


@pytest.mark.parametrize("central,project,given,asked", [
    # The form that NuGet's documentation gives for a project with several target frameworks.
    (_items(f'<PackageVersion Include="Kit" Version="8.0.1" Condition="{NET8}" />',
            f'<PackageVersion Include="Kit" Version="9.0.0" Condition="{NET9}" />'),
     _items('<PackageReference Include="Kit" />'),
     [("Kit", "8.0.1", NET8, 2), ("Kit", "9.0.0", NET9, 3)], [("Kit", "8.0.1", NET8, 2), ("Kit", "9.0.0", NET9, 2)]),
    (f'<Project><Choose><When Condition="{NET8}"><ItemGroup><PackageVersion Include="Kit" Version="8.0.1" /></ItemGroup>'
     '</When>\n<Otherwise><ItemGroup><PackageVersion Include="Kit" Version="9.0.0" /></ItemGroup></Otherwise></Choose></Project>',
     _items('<PackageReference Include="Kit" />'),
     [("Kit", "8.0.1", NET8, 1), ("Kit", "9.0.0", f"!({NET8})", 2)],
     [("Kit", "8.0.1", NET8, 2), ("Kit", "9.0.0", f"!({NET8})", 2)]),
    # MSBuild takes the first branch whose condition holds: each keeps the one it writes, the last the negation of them all.
    ("<Project />", f'<Project><Choose><When Condition="{NET8}"><ItemGroup><PackageReference Include="Kit" Version="8.0.1" /></ItemGroup></When>\n'
                    f'<When Condition="{NET9}"><ItemGroup><PackageReference Include="Kit" Version="9.0.0" /></ItemGroup></When>\n'
                    '<Otherwise><ItemGroup><PackageReference Include="Kit" Version="10.0.0" /></ItemGroup></Otherwise></Choose></Project>',
     [], [("Kit", "8.0.1", NET8, 1), ("Kit", "9.0.0", NET9, 2), ("Kit", "10.0.0", f"!({NET8}) and !({NET9})", 3)]),
    # A project that gives its own version to a reference, in a group with a condition.
    ("<Project />", '<Project><ItemGroup><PackageReference Include="Kit" /></ItemGroup>\n'
                    f'<ItemGroup Condition="{NET8}">\n<PackageReference Update="Kit" Version="8.0.1" /></ItemGroup></Project>',
     [], [("Kit", "8.0.1", NET8, 3)]),
    # The reference and the version have a condition each: both must hold.
    (_items(f'<PackageVersion Include="Kit" Version="8.0.1" Condition="{NET8}" />'),
     _items("<PackageReference Include=\"Kit\" Condition=\"'$(CI)' == ''\" />"),
     [("Kit", "8.0.1", NET8, 2)], [("Kit", "8.0.1", f"('$(CI)' == '') and ({NET8})", 2)]),
    # A version of the project's own in one case: the central one holds in the others.
    (_items('<PackageVersion Include="Kit" Version="1.0.0" />'),
     _items(f'<PackageReference Include="Kit">{IN9.replace("Version", "VersionOverride")}</PackageReference>'),
     [("Kit", "1.0.0", None, 2)], [("Kit", "1.0.0", None, 2), ("Kit", "9.0.0", NET9, 2)]),
    (_items(f'<PackageVersion Include="Kit" Version="8.0.1" Condition="{NET8}" />',
            f'<PackageVersion Include="Kit" Version="9.0.0" Condition="{NET9}" />'),
     _items("<PackageReference Include=\"Kit\"><VersionOverride Condition=\"'$(CI)' == ''\">7.0.0</VersionOverride></PackageReference>"),
     [("Kit", "8.0.1", NET8, 2), ("Kit", "9.0.0", NET9, 3)],
     [("Kit", "8.0.1", NET8, 2), ("Kit", "9.0.0", NET9, 2), ("Kit", "7.0.0", "'$(CI)' == ''", 2)]),
    # Two conditions in each file: most pairs exclude each other, and no version is given to either reference.
    (_items(f'<PackageVersion Include="Kit" Version="8.0.1" Condition="{NET8}" />',
            f'<PackageVersion Include="Kit" Version="9.0.0" Condition="{NET9}" />'),
     _items(f'<PackageReference Include="Kit" Condition="{NET8}" />', f'<PackageReference Include="Kit" Condition="{NET9}" />'),
     [("Kit", "8.0.1", NET8, 2), ("Kit", "9.0.0", NET9, 3)], [("Kit", None, NET8, 2), ("Kit", None, NET9, 3)]),
    # More versions than each project below can repeat: the central file alone says them.
    (_items(*(f"<PackageVersion Include=\"Kit\" Version=\"1.0.{i}\" Condition=\"'$(Kit)' == '{i}'\" />" for i in range(40))),
     _items('<PackageReference Include="Kit" />'),
     [("Kit", f"1.0.{i}", f"'$(Kit)' == '{i}'", i + 2) for i in range(40)], [("Kit", None, None, 2)]),
    # MSBuild alone knows the value: the request stays, with its condition and no version.
    ("<Project />", _items(f'<PackageReference Include="Kit" Version="$(KitVersion)" Condition="{NET8}" />'),
     [], [("Kit", None, NET8, 2)]),
    # A literal condition needs no evaluation, and a version without a condition has none to keep.
    (_items('<PackageVersion Include="Kit" Version="1.2.3" Condition="true" />',
            """<PackageVersion Include="Kit" Version="1.0.0" Condition="'false'" />"""),
     _items('<PackageReference Include="Kit" />'), [("Kit", "1.2.3", None, 2)], [("Kit", "1.2.3", None, 2)]),
], ids=["central alternatives", "branches", "three branches", "an update", "two conditions", "an override", "an override of two",
        "two conditions in each file", "too many central alternatives", "an expression", "literal conditions"])
def test_each_condition_of_an_msbuild_file_has_its_version_and_none_is_chosen(central, project, given, asked):
    assert _read(central, project) == {"Directory.Packages.props": given, "App/App.csproj": asked}


def test_a_condition_longer_than_daodan_reads_leaves_its_package_without_it_and_its_version():
    def long(length):
        return "'$(Kit)' == '" + "k" * (length - 14) + "'"

    project = _items(f'<PackageReference Include="Kept" Version="1.0.0" Condition="{long(512)}" />',
                     f'<PackageReference Include="Long" Version="1.0.0" Condition="{long(513)}" />',
                     f'</ItemGroup><ItemGroup Condition="{long(300)}">',
                     f'<PackageReference Include="Nested" Version="1.0.0" Condition="{long(300)}" />',
                     f'<PackageReference Remove="Kept" Condition="{long(300)}" />')
    assert _read("<Project />", project)["App/App.csproj"] == [
        ("Kept", "1.0.0", long(512), 2), ("Long", None, None, 3), ("Nested", None, None, 5)]


@pytest.mark.parametrize("rows,asked", [
    ([f'<PackageReference Include="Kit">{IN8}{IN9}</PackageReference>'], [("Kit", "8.0.1", NET8, 2), ("Kit", "9.0.0", NET9, 2)]),
    ([f'<PackageReference Include="Kit" Version="1.0.0">{IN9}</PackageReference>'], [("Kit", "1.0.0", None, 2), ("Kit", "9.0.0", NET9, 2)]),
    # MSBuild reads the attribute, then the elements, and the last one whose condition holds wins.
    ([f'<PackageReference Include="Kit" Version="1.0.0">{IN9}<Version>2.0.0</Version></PackageReference>'], [("Kit", "2.0.0", None, 2)]),
    ([f'<PackageReference Include="Kit" Version="1.0.0">{IN9.replace("Version", "VersionOverride")}</PackageReference>'],
     [("Kit", "1.0.0", None, 2), ("Kit", "9.0.0", NET9, 2)]),
    (["<PackageReference Include=\"Kit\" Condition=\"'$(CI)' == ''\">" + f"{IN9}</PackageReference>"],
     [("Kit", None, "'$(CI)' == ''", 2), ("Kit", "9.0.0", f"('$(CI)' == '') and ({NET9})", 2)]),
    (['<PackageReference Include="Kit" Version="1.0.0" />', f'<PackageReference Update="Kit">{IN9}</PackageReference>'],
     [("Kit", "1.0.0", None, 2), ("Kit", "9.0.0", NET9, 3)]),
    # The package is there whatever the condition of its version, so a later version without one holds everywhere.
    ([f'<PackageReference Include="Kit">{IN9}</PackageReference>', '<PackageReference Update="Kit" Version="2.0.0" />'],
     [("Kit", "2.0.0", None, 3), ("Kit", "2.0.0", NET9, 3)]),
], ids=["one for each", "a default", "the last", "an override", "two conditions", "an update", "an update after it"])
def test_a_condition_on_the_version_inside_an_item_counts_as_one_on_the_item(rows, asked):
    assert _read("<Project />", _items(*rows)) == {"Directory.Packages.props": [], "App/App.csproj": asked}


@pytest.mark.parametrize("change", [
    f"<PackageReference Update=\"Kit\" Version=\"2.0.0\" Condition=\"'$(Kit)' == '{'k' * 512}'\" />",
    "<PackageReference Update=\"Kit\" Version=\"2.0.0\" Condition=\"'$(Feed)' == 'https://packages.example.org/'\" />",
    '<PackageReference Update="Kit">' + "".join(f"<Version Condition=\"'$(Kit)' == '{i}'\">2.0.{i}</Version>" for i in range(40))
    + "</PackageReference>",
], ids=["a long condition", "an address", "many conditions"])
def test_a_version_whose_condition_is_left_out_leaves_none_for_the_package(change):
    """The version of before would seem to hold everywhere."""
    assert _read("<Project />", _items('<PackageReference Include="Kit" Version="1.0.0" />', change)) == {
        "Directory.Packages.props": [], "App/App.csproj": [("Kit", None, None, 3)]}


def _branch(i, content=""):
    return f"<When Condition=\"'$(Kit)' == '{i}'\"><ItemGroup>{content}</ItemGroup></When>"


def _kit(i, condition="true"):
    return f'<PackageReference Include="Kit{i}" Version="1.0.0" Condition="{condition}" />'


@pytest.mark.parametrize("rows", [
    f"<Choose>{''.join(_branch(i, _kit(i)) for i in range(1000))}</Choose>",
    f"<Choose>{''.join(map(_branch, range(1000)))}<Otherwise><ItemGroup>{''.join(map(_kit, range(1000)))}</ItemGroup></Otherwise></Choose>",
    f"<ItemGroup Condition=\"'$(Kit)' == '{'k' * 50_000}'\">"
    + "".join(_kit(i, f"'$(CI)' == '{i}'") for i in range(1000)) + "</ItemGroup>",
    f"<ItemGroup><PackageReference Include=\"{';'.join(f'Kit{i}' for i in range(1000))}\">"
    + "".join(f"<Version Condition=\"'$(Kit)' == '{i}'\">1.0.{i}</Version>" for i in range(1000)) + "</PackageReference></ItemGroup>",
], ids=["its branches", "its last branch", "a group with a long condition", "an item with many names and versions"])
def test_the_packages_of_a_project_have_less_text_than_its_file(rows):
    """A file of an untrusted repository: a condition that went with every package below it would grow with its square."""
    found = _read("<Project />", f"<Project>{rows}</Project>")["App/App.csproj"]
    assert len(found) == 1000 and len(json.dumps(found)) < len(rows)


def test_the_updates_of_a_package_take_a_time_that_grows_with_their_file():
    import time

    rows = "".join(f"<PackageReference Include=\"Kit\" Version=\"1.0.0\" Condition=\"'$(Kit)' == '{i}'\" />" for i in range(20_000))
    updates = "".join(f'<PackageReference Update="Kit" Version="2.0.{i}" />' for i in range(20_000))
    start = time.perf_counter()
    found = _read("<Project />", f"<Project><ItemGroup>{rows}{updates}</ItemGroup></Project>")["App/App.csproj"]
    assert len(found) == 20_000 and {version for _, version, *_ in found} == {"2.0.19999"}
    assert time.perf_counter() - start < 10


@pytest.mark.parametrize("fields", ["Version=\"1.0.0\" Condition=\"'$(Feed)' == 'https://user:invented@packages.example.org/'\"",
                                    'Version="https://user:invented@packages.example.org/"'], ids=["condition", "version"])
def test_a_package_keeps_neither_an_address_nor_the_version_that_depends_on_it(fields):
    assert _read("<Project />", _items(f'<PackageReference Include="Kit" {fields} />')) == {
        "Directory.Packages.props": [], "App/App.csproj": [("Kit", None, None, 2)]}


@pytest.mark.parametrize("rows,asked", [
    (['<PackageReference Include="Kit" Version="1.0.0" />', '<PackageReference Update="Kit" Version="1.5.0" />'],
     [("Kit", "1.5.0", None, 3)]),
    (['<PackageReference Include="Kit" Version="1.0.0" />', '<PackageReference Update="Kit" PrivateAssets="all" />'],
     [("Kit", "1.0.0", None, 2)]),
    # An `Update` changes the items before it: what it says first is for the item of a file that this one imports.
    (['<PackageReference Update="Kit" Version="1.5.0" />', '<PackageReference Include="Kit" Version="1.0.0" />'],
     [("Kit", "1.0.0", None, 3)]),
    (['<PackageReference Update="Kit" PrivateAssets="all" />', '<PackageReference Include="Kit" Version="1.0.0" />'],
     [("Kit", "1.0.0", None, 3)]),
    ([f'<PackageReference Update="Kit" Version="1.5.0" Condition="{NET8}" />', '<PackageReference Include="Kit" Version="1.0.0" />'],
     [("Kit", "1.0.0", None, 3)]),
    (['<PackageReference Include="Kit" Version="1.0.0" />', '<PackageReference Update="Other.Kit" Version="1.5.0" />'],
     [("Kit", "1.0.0", None, 2), ("Other.Kit", "1.5.0", None, 3)]),
    (['<PackageReference Include="Kit" Version="1.0.0" />', '<PackageReference Remove="kit" />'], []),
    (['<PackageReference Include="Kit" Version="1.0.0" />', f'<PackageReference Remove="Kit" Condition="{NET8}" />'],
     [("Kit", "1.0.0", None, 2)]),
    (['<PackageReference Include="Kit; Other.Kit" Version="1.0.0" />'], [("Kit", "1.0.0", None, 2), ("Other.Kit", "1.0.0", None, 2)]),
    (['<PackageReference Include="Kit" Version="1.0.0" />', '<PackageReference Include="Kit" Version="2.0.0" />'],
     [("Kit", "1.0.0", None, 2)]),
], ids=["updated", "updated without a version", "updated before", "updated before without a version", "updated before in one case",
        "another updated alone", "removed", "removed in one case", "two names", "twice"])
def test_the_items_of_an_msbuild_file_are_read_in_its_order(rows, asked):
    """The last `Update` and `Remove` win, as MSBuild evaluates them. Of two references to one package NuGet keeps the first."""
    assert _read("<Project />", _items(*rows, '<PackageReference Include="Last" Version="1.0.0" />')) == {
        "Directory.Packages.props": [], "App/App.csproj": [*asked, ("Last", "1.0.0", None, len(rows) + 2)]}


@pytest.mark.parametrize("rows,names", [
    (['<GlobalPackageReference Include="Kit" Version="1.0.0" />'], ["Kit"]),
    (['<GlobalPackageReference Include="Kit" Version="1.0.0" Condition="false" />'], []),
    (['<GlobalPackageReference Include="Kit" Version="1.0.0" />', '<GlobalPackageReference Remove="Kit" />'], []),
    (['<GlobalPackageReference Include="Kit;Other" Version="1.0.0" />'], ["Kit", "Other"]),
], ids=["given", "excluded", "removed", "two names"])
def test_a_global_package_reference_that_msbuild_drops_is_no_package(rows, names):
    assert [name for name, *_ in _read(_items(*rows), "<Project />")["Directory.Packages.props"]] == names


@pytest.mark.parametrize("settings,names", [
    ([("", "false")], ["Pinned"]),
    # Another value, or a condition, leaves it to MSBuild.
    ([("", "true")], ["Kit", "Pinned"]), ([("", "false"), (NET8, "true")], ["Kit", "Pinned"]), ([(NET8, "false")], ["Kit", "Pinned"]),
], ids=["off", "on", "on in one case", "off in one case"])
def test_a_file_that_turns_central_management_off_gives_no_global_package(settings, names):
    """A project below can turn it on again for itself, so the versions that the file pins stay."""
    field = "ManagePackageVersionsCentrally"
    written = "".join(f'<{field} Condition="{condition}">{value}</{field}>' for condition, value in settings)
    central = _items('<GlobalPackageReference Include="Kit" Version="1.0.0" />', '<PackageVersion Include="Pinned" Version="1.0.0" />')
    read = _read(central.replace("<Project>", f"<Project><PropertyGroup>{written}</PropertyGroup>"), "<Project />")
    assert [name for name, *_ in read["Directory.Packages.props"]] == names


def test_the_reader_states_the_references_a_project_file_writes_and_none_its_sdk_implies():
    """`dotnet new blazorwasm` writes its package with a version, at its line; what an SDK or `UseMaui` references
    for a project only MSBuild's evaluation states (`dotnet`): the reader adds nothing at the Project line."""
    from types import SimpleNamespace

    texts = {"Client/Client.csproj": '<Project Sdk="Microsoft.NET.Sdk.BlazorWebAssembly">\n  <ItemGroup>\n'
                                     '    <PackageReference Include="Microsoft.AspNetCore.Components.WebAssembly" '
                                     'Version="8.0.11" />\n  </ItemGroup>\n</Project>\n',
             "Server/Server.csproj": '<Project Sdk="Microsoft.NET.Sdk.Web">\n  <Sdk Name="Aspire.AppHost.Sdk" />\n'
                                     '  <PropertyGroup><UseMaui>true</UseMaui></PropertyGroup>\n</Project>\n'}
    result = project_files.run(SimpleNamespace(inventory=SimpleNamespace(files=list(texts), text=texts.__getitem__)))
    assert [(p["name"], p["declared_in"], p.get("version")) for p in result["facts"]["packages"]] == [
        ("Microsoft.AspNetCore.Components.WebAssembly", "Client/Client.csproj#L3", "8.0.11")]


def test_readers_collect_declared_packages_across_jvm_dotnet_flutter_pip_and_docker(tmp_path):
    project = tmp_path / "proj"
    files = {
        "pom.xml": (
            '<project xmlns="http://maven.apache.org/POM/4.0.0">'
            "<parent><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-parent</artifactId></parent>"
            "<groupId>com.acme</groupId><artifactId>api</artifactId>"
            "<dependencies><dependency><groupId>com.fasterxml.jackson.core</groupId>"
            "<artifactId>jackson-databind</artifactId></dependency></dependencies>"
            "</project>\n"
        ),
        "gradle-app/settings.gradle.kts": 'rootProject.name = "gapp"\n',
        "gradle-app/gradle/libs.versions.toml": (
            '[libraries]\nktor-core = { module = "io.ktor:ktor-server-core", version = "3.0.0" }\n'
            '[plugins]\nspring = { id = "org.springframework.boot", version = "3.4.0" }\n'
        ),
        "gradle-app/build.gradle.kts": (
            'plugins {\n  id("org.springframework.boot") version "3.4.0"\n  kotlin("plugin.serialization") version "2.0.0"\n}\n'
            'dependencies {\n  implementation("org.junit.jupiter:junit-jupiter:5.11.0")\n}\n'
        ),
        "dotnet-app/App.csproj": (
            '<Project Sdk="Microsoft.NET.Sdk.Web">\n'
            '  <PropertyGroup><TargetFramework>net8.0</TargetFramework></PropertyGroup>\n'
            '  <ItemGroup><PackageReference Include="Microsoft.EntityFrameworkCore" Version="8.0.0" /></ItemGroup>\n'
            "</Project>\n"
        ),
        "dotnet-app/Directory.Packages.props": (
            '<Project><ItemGroup><PackageVersion Include="xunit" Version="2.9.0" /></ItemGroup></Project>\n'
        ),
        "mobile/pubspec.yaml": "name: mob\ndependencies:\n  flutter:\n    sdk: flutter\n  dio: ^5.0.0\n",
        "mobile_test/pubspec.yaml": "name: mob_test\ndev_dependencies:\n  flutter_test:\n    sdk: flutter\n",
        "py/requirements.txt": "fastapi>=0.115\n# comment\n-r extra.txt\n",
        "py/extra.txt": "sqlmodel==0.0.22\n",
        "Dockerfile": "FROM node:22-alpine AS build\nFROM build AS final\nFROM postgres:16-alpine\n",
        "docker-compose.yml": "services:\n  cache:\n    image: redis:7-alpine\n",
    }
    for rel, text in files.items():
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest)
    got = {(p["ecosystem"], p["name"], p["declared_in"].split("#", 1)[0]) for p in record.get("packages") or []}
    assert ("maven", "org.springframework.boot:spring-boot-starter-parent", "pom.xml") in got
    assert ("maven", "com.fasterxml.jackson.core:jackson-databind", "pom.xml") in got
    assert ("maven", "io.ktor:ktor-server-core", "gradle-app/gradle/libs.versions.toml") in got
    assert ("maven", jvm_files._marker("org.springframework.boot"), "gradle-app/build.gradle.kts") in got
    assert ("maven", "org.junit.jupiter:junit-jupiter", "gradle-app/build.gradle.kts") in got
    assert ("nuget", "Microsoft.AspNetCore.App", "dotnet-app/App.csproj") not in got  # the Web SDK's: MSBuild's
    assert ("nuget", "Microsoft.EntityFrameworkCore", "dotnet-app/App.csproj") in got
    assert ("nuget", "xunit", "dotnet-app/Directory.Packages.props") in got
    assert ("pub", "flutter", "mobile/pubspec.yaml") not in got  # the SDK itself: a toolchain
    assert ("pub", "flutter_test", "mobile_test/pubspec.yaml") in got  # a package the SDK ships
    assert ("pub", "flutter", "mobile_test/pubspec.yaml") not in got
    assert {(t["tool"], t["declared_in"]) for t in record["toolchains"] if t["tool"] == "flutter"} == {
        ("flutter", "mobile/pubspec.yaml"), ("flutter", "mobile_test/pubspec.yaml")}
    assert ("pub", "dio", "mobile/pubspec.yaml") in got
    assert ("pypi", "fastapi", "py/requirements.txt") in got
    assert ("pypi", "sqlmodel", "py/extra.txt") in got
    assert {name for _, name, path in got if path == "Dockerfile"} == {"node", "postgres"}
    assert any(g["kind"] == "model_not_run" and g["source"].startswith("buildkit@") for g in record["gaps"])
    assert ("docker", "build", "Dockerfile") not in got
    assert ("docker", "redis", "docker-compose.yml") in got
    assert {(p["ecosystem"], p["name"]) for p in module_graph.package_facts(manifest)} >= {
        ("pub", "dio"), ("pypi", "fastapi"), ("docker", "redis")
    }


def test_model_sources_emit_packages_without_changing_recorded_commands(tmp_path, real_stack):
    class Inv:
        files = ["pom.xml", "build.gradle.kts", "App.csproj"]
        directories = {"."}
        def text(self, _rel):
            return ""
    class Ctx:
        root = tmp_path
        inventory = Inv()
        stated = {}

    assert dotnet.ITEMS == ("ProjectReference", "Compile", "PackageReference", "PackageVersion", "FrameworkReference")
    assert [c["argv"][0] for c in maven.commands(Ctx())] == ["sh"]
    assert [c["tool"] for c in gradle.commands(Ctx())] == ["gradle"]
    from test_mercury import recognize
    stack, _ = recognize(tmp_path, {
        "build.gradle.kts": 'dependencies { implementation("org.hibernate.orm:hibernate-core:6.6.0") }',
        "App.csproj": '<Project><ItemGroup><PackageReference Include="Serilog.AspNetCore" Version="8.0.0" /></ItemGroup></Project>',
        "mix.exs": 'defmodule Demo do\n defp deps, do: [{:phoenix, "~> 1.7.0"}]\nend\n'})
    assert {(p["ecosystem"], p["name"]) for p in stack["packages"]} >= {
        ("maven", "org.hibernate.orm:hibernate-core"), ("nuget", "Serilog.AspNetCore"), ("hex", "phoenix")}

    pom_xml = (
        '<project xmlns="http://maven.apache.org/POM/4.0.0">'
        "<groupId>com.acme</groupId><artifactId>svc</artifactId>"
        "<build><directory>/work/target</directory></build>"
        "<dependencies><dependency><groupId>org.postgresql</groupId><artifactId>postgresql</artifactId></dependency></dependencies>"
        "</project>"
    )
    mvn_read = maven.read(Ctx(), [{"cwd": "."}], [{"returncode": 0, "stdout": pom_xml, "stderr": "", "root": "/work"}])
    assert ("maven", "org.postgresql:postgresql", "pom.xml") in {
        (p["ecosystem"], p["name"], p["declared_in"]) for p in mvn_read["facts"]["packages"]
    }


def test_mercury_carries_the_value_the_file_writes_and_maven_s_effective_pom_none(tmp_path):
    class Ctx:
        root, stated = tmp_path, {}
        inventory = type("Inv", (), {"files": ["pom.xml"], "directories": {"."}, "text": lambda self, _rel: ""})()

    files = {"package.json": json.dumps({"dependencies": {"react": "^18.2.0", "@acme/lib": "file:../lib",
                                                              "is-number": "git+https://example.org/o/is-number#7.0.0",
                                                              "vitest": ""}}),
             "Dockerfile": "FROM docker.io/library/postgres:16-alpine\nFROM registry.internal:5000/library/postgres:16\n"
                           "FROM redis@sha256:" + "a" * 64 + "\n"}
    got = {**_versions(tmp_path, files, premap.npm_lock), **_versions(tmp_path / "docker", files, mercury_manifests)}
    assert {(name, value) for (_, name, _), value in got.items()} == {
        ("react", "^18.2.0"), ("@acme/lib", None), ("is-number", None), ("vitest", None),
        ("postgres", "16-alpine"), ("registry.internal:5000/library/postgres", "16"), ("redis", None)}

    effective = ('<project xmlns="http://maven.apache.org/POM/4.0.0"><groupId>com.acme</groupId><artifactId>svc</artifactId>'
                 "<build><directory>/work/target</directory></build><dependencies><dependency><groupId>com.fasterxml"
                 ".jackson.core</groupId><artifactId>jackson-databind</artifactId><version>2.17.2</version></dependency>"
                 "</dependencies></project>")
    model = maven.read(Ctx(), [{"cwd": "."}], [{"returncode": 0, "stdout": effective, "stderr": "", "root": "/work"}])
    assert [p.get("version") for p in model["facts"]["packages"]] == [None]  # inherited and interpolated: not written
    reader = {"ecosystem": "maven", "name": "com.fasterxml.jackson.core:jackson-databind", "declared_in": "pom.xml",
              "version": "2.17.0"}
    joined = premap.join([{"source": "maven@3.10.0", "rank": "model", "facts": model["facts"]},
                          {"source": "jvm_files@1", "rank": "reader", "facts": {"packages": [reader]}}])["packages"]
    assert [(p["version"], p.get("conflicts")) for p in joined] == [("2.17.0", None)]


def test_a_package_a_unit_depends_on_as_a_unit_of_the_project_is_not_external():
    """The edges the model sources state (Go's `replace`, Cargo's path dependencies, npm's links, the Maven reactor) say
    which declared package is the project's own unit: its sign at the declaring unit's manifest leaves, the others stay."""
    units = [{"root": "api", "kind": "go-module", "name": "example.com/api", "manifest": "api/go.mod",
              "depends_on": ["example.com/lib"]},
             {"root": "lib", "kind": "go-module", "name": "example.com/lib", "manifest": "lib/go.mod", "depends_on": []},
             {"root": "web", "kind": "npm-package", "name": "@acme/web", "manifest": "web/package.json",
              "depends_on": ["@Acme/UI", "react"]},
             {"root": "ui", "kind": "npm-package", "name": "@acme/ui", "manifest": "ui/package.json", "depends_on": []}]
    packages = [{"ecosystem": "go", "name": "example.com/lib", "declared_in": "api/go.mod#L5"},
                {"ecosystem": "go", "name": "example.com/lib", "declared_in": "tools/go.mod#L3"},  # not that unit's edge
                {"ecosystem": "go", "name": "github.com/x/y", "declared_in": "api/go.mod#L6"},
                {"ecosystem": "npm", "name": "@acme/ui", "declared_in": "web/package.json#L4"},
                {"ecosystem": "npm", "name": "react", "declared_in": "web/package.json#L5"},  # no unit of the project
                {"ecosystem": "docker", "name": "example.com/lib", "declared_in": "api/go.mod"}]
    kept = module_graph.external_packages({"modules": [], "edges": []}, packages, units)
    assert [(p["name"], p["declared_in"]) for p in kept] == [
        ("example.com/lib", "tools/go.mod#L3"), ("github.com/x/y", "api/go.mod#L6"), ("react", "web/package.json#L5"),
        ("example.com/lib", "api/go.mod")]
    assert module_graph.external_packages({"modules": [], "edges": []}, packages) == packages  # no unit, nothing leaves


def test_the_maven_modules_of_the_project_and_their_parents_are_no_external_packages(tmp_path):
    """The poms say which coordinates are the project's own, whether Maven ran or not: what asks for one leaves, whoever
    read it and wherever in the pom (a profile, which Mercury alone reads). A published parent stays, and so does a
    release of a module that is not the one of the sources: Maven takes that from a registry."""
    def pom(artifact, body="", parent="<groupId>com.acme</groupId><artifactId>shop</artifactId><version>2.0</version>"):
        return f"<project><parent>{parent}</parent><artifactId>{artifact}</artifactId>{body}</project>"

    def asks(name, version):
        return (f"<dependencies><dependency><groupId>com.acme</groupId><artifactId>{name}</artifactId>"
                f"<version>{version}</version></dependency></dependencies>")

    files = {
        "pom.xml": pom("shop", "<groupId>com.acme</groupId><version>2.0</version>", "<groupId>org.springframework.boot"
                       "</groupId><artifactId>spring-boot-starter-parent</artifactId><version>3.4.0</version>"),
        "catalog/pom.xml": pom("catalog"),
        "checkout/pom.xml": pom("checkout", asks("catalog", "${project.version}")),
        "stock/pom.xml": pom("stock", f"<profiles><profile><id>all</id>{asks('catalog', '${revision}')}</profile></profiles>"),
        "compat/pom.xml": pom("compat", asks("catalog", "1.4")),
    }
    row = {"ecosystem": "maven"}
    shop = {**row, "name": "com.acme:shop", "version": "2.0", "role": "parent"}
    catalog = {**row, "name": "com.acme:catalog"}
    boot = {**row, "name": "org.springframework.boot:spring-boot-starter-parent", "version": "3.4.0", "role": "parent"}
    said = [{**boot, "declared_in": "pom.xml"}, {**catalog, "version": "2.0", "declared_in": "checkout/pom.xml"},
            {**catalog, "declared_in": "stock/pom.xml"}, {**catalog, "version": "1.4", "declared_in": "compat/pom.xml"},
            *({**shop, "declared_in": f"{name}/pom.xml"} for name in ("catalog", "checkout", "stock", "compat"))]
    manifest = _snapshot(tmp_path, files)
    with open_snapshot(manifest) as store:
        for sources in ((jvm_files,), (premap.stack_packages,), (jvm_files, premap.stack_packages)):
            found = premap.derive(manifest, store, sources=sources, stack={
                "package_source": stack_analyser.VERSION, "ran": ["stack-analyser"], "packages": said})
            assert sorted((p["name"], p["version"], p.get("role"), p["declared_in"].split("#")[0])
                          for p in found["packages"]) == [
                ("com.acme:catalog", "1.4", None, "compat/pom.xml"),
                ("org.springframework.boot:spring-boot-starter-parent", "3.4.0", "parent", "pom.xml")]


@pytest.mark.parametrize("version", ["33.0.0-jre", "${guava.version}"])
def test_a_pom_that_neither_a_module_nor_a_parent_ties_to_the_project_hides_no_library(tmp_path, version):
    """A test's own pom can have the name of a published library, and the program asks for that one. A module is the
    project's whichever way its pom is tied: `<module>` alone, in a profile too, or the parent's `relativePath`."""
    def pom(artifact, body="", group="com.acme", version="1.0"):
        return (f"<project><groupId>{group}</groupId><artifactId>{artifact}</artifactId><version>{version}</version>"
                f"{body}</project>")

    def asks(*names):
        return "<dependencies>" + "".join(
            f"<dependency><groupId>{group}</groupId><artifactId>{name}</artifactId><version>{its}</version></dependency>"
            for group, name, its in names) + "</dependencies>"

    guava = ("com.google.guava", "guava", "33.0.0-jre")
    base = ("<parent><groupId>com.acme</groupId><artifactId>base</artifactId><version>1.0</version>"
            "<relativePath>../base</relativePath></parent>")
    manifest = _snapshot(tmp_path, {
        "pom.xml": pom("shop", "<modules><module>app</module><module>base</module></modules><profiles><profile><id>all</id>"
                               "<modules><module>till</module></modules></profile></profiles>"),
        "app/pom.xml": pom("app", base + asks(guava, ("com.acme", "till", "1.0"), ("com.acme", "stock", "1.0"))),
        "base/pom.xml": pom("base"),
        "till/pom.xml": pom("till"),
        "stock/pom.xml": pom("stock", base),
        "app/src/test/resources/fixture/pom.xml": pom(guava[1], group=guava[0], version=version),
    })
    with open_snapshot(manifest) as store:
        record = premap.derive(manifest, store, sources=(jvm_files,))
    assert [(p["name"], p["version"]) for p in record["packages"]] == [(":".join(guava[:2]), guava[2])]


def test_a_catalog_library_the_registry_knows_is_used_by_each_build_script_that_names_it(real_stack, tmp_path):
    """Jackson, a library of the registry whose version the Gradle catalog writes, is used by each build script at its
    `libs.*` line: one entry, two modules, two uses with the entry's id."""
    project = tmp_path / "proj"
    files = {
        "settings.gradle.kts": 'rootProject.name = "inventory"\ninclude(":domain", ":api")\n',
        "gradle/libs.versions.toml": (
            '[versions]\njackson = "2.18.1"\n\n[libraries]\n'
            'jackson-databind = { module = "com.fasterxml.jackson.core:jackson-databind", version.ref = "jackson" }\n'),
        "domain/build.gradle.kts": "dependencies {\n    implementation(libs.jackson.databind)\n}\n",
        "api/build.gradle.kts": "dependencies {\n    implementation(libs.jackson.databind)\n}\n",
    }
    for rel, text in files.items():
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    runner = gradle_answer("inventory", {":": None, ":domain": "domain/build.gradle.kts", ":api": "api/build.gradle.kts"})
    stack = technologies.ensure(manifest, facts=premap.write(manifest, sources=(jvm_files, gradle), runner=runner))
    assert "jackson" in {item["id"] for item in stack["technologies"]}
    uses = sorted((lib["path"], lib["line"], lib.get("id")) for unit in stack["modules"] for lib in unit["libraries"]
                  if lib["name"] == "com.fasterxml.jackson.core:jackson-databind")
    assert uses == [("api/build.gradle.kts", 2, "jackson"), ("domain/build.gradle.kts", 2, "jackson")]
    arrows = sorted(unit["technology_evidence"]["jackson"]["path"] for unit in stack["modules"]
                    if "jackson" in unit["technology_evidence"])
    assert arrows == ["api/build.gradle.kts", "domain/build.gradle.kts"]


def test_julia_dependency_uuid_is_not_a_release(tmp_path):
    project = 'name = "App"\n[deps]\nExample = "7876af07-990d-54b4-ab0e-23690620f79a"\n'
    packages = _versions(tmp_path, {"Project.toml": project}, module_graph)
    assert packages["julia", "Example", "Project.toml"] is None


def test_composer_platform_names_match_without_backtracking_on_a_long_requirement():
    import time

    from daodan.core.premap.mercury_manifests import COMPOSER_PLATFORM

    start = time.perf_counter()
    assert not COMPOSER_PLATFORM.match("ext-" + "a" * 5000 + "!")
    assert time.perf_counter() - start < 1
    assert all(COMPOSER_PLATFORM.match(name) for name in ("php", "ext-pdo_mysql", "lib-icu-uc", "composer-plugin-api"))
    assert not any(COMPOSER_PLATFORM.match(name) for name in ("ext-", "ext-a__b", "ext-a-", "monolog/monolog",
                                                               "ext-\u017f", "ext-json\n"))
