"""The language versions of the pre-map: Renovate's packages that are the language or its build tool, the files that
declare the language version as data (Package.swift, .csproj), and Gradle's model of the Java and Kotlin targets.

Renovate's answers are the recorded ones of the corpus (`tests/fixtures/benchmarks/project-model/results/premap-runs/`), Gradle's
are recorded on Modal by `tests/fixtures/premap/versions/gradle/record.py` (`<fixture>.json` beside it).
"""
from __future__ import annotations

import gzip
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import premap  # noqa: E402
from daodan.core.premap import gradle, jvm_files, project_files, renovate  # noqa: E402
from daodan.core import snapshot  # noqa: E402

CORPUS = ROOT / "tests/fixtures/benchmarks/project-model/fixtures"
RUNS = ROOT / "tests/fixtures/benchmarks/project-model/results/premap-runs"
ANSWERS = Path(__file__).with_name("fixtures") / "premap" / "versions"


def recorded(name: str) -> dict:
    own = ANSWERS / f"{name}.json"
    return json.loads(own.read_text(encoding="utf-8") if own.is_file() else
                      gzip.decompress((RUNS / f"{name}.json.gz").read_bytes()).decode("utf-8"))


# The folders of the commands a recording predates whose answer the source does not read: Gradle's own run in an
# included build with settings of its own, which `gradle.read` leaves to the answer of the build including it. Such a
# command gets `UNREAD`, a status that says no kill (`premap._killed`); any other command no recording holds fails.
UNRECORDED = {"gradle/computed-include": {"tooling"}, "gradle/jvm-gradle-kts-catalog-composite": {"libs/money"}}
UNREAD = {"returncode": 0, "stdout": "", "stderr": "", "root": "/work"}


def replay(*names: str):
    table = {json.dumps(run["command"], sort_keys=True): run["result"] for name in names for run in recorded(name)["runs"]}
    unread = {folder for name in names for folder in UNRECORDED.get(name, ())}

    def answer(command: dict) -> dict:
        key = json.dumps(command, sort_keys=True)
        return UNREAD if key not in table and command["cwd"] in unread else table[key]
    return lambda commands: [answer(command) for command in commands]


def build(tmp_path, name: str, sources, files: dict | None = None, answers: str | None = None) -> dict:
    project = tmp_path / "proj"
    if files is None:
        own = ANSWERS / name
        shutil.copytree(own if own.is_dir() else CORPUS / name, project, ignore=shutil.ignore_patterns("expected.json"))
    else:
        for rel, text in files.items():
            (project / rel).parent.mkdir(parents=True, exist_ok=True)
            (project / rel).write_text(text, encoding="utf-8", newline="\n")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return premap.write(manifest, sources=sources, runner=replay(answers or name) if answers or files is None else None)


def toolchains(record: dict, *tools: str) -> list[tuple]:
    return sorted((t["tool"], t.get("version"), t["declared_in"]) for t in record.get("toolchains", [])
                  if t["tool"] in tools)


# ------------------------------------------------------------------ Renovate

def test_the_typescript_a_manifest_declares_is_a_toolchain(tmp_path):
    record = build(tmp_path, "js-vite-react-ts", (renovate,))
    assert toolchains(record, "typescript") == [("typescript", "~5.6.2", "package.json")]
    assert "dependencies" not in record


def test_a_catalog_reference_is_no_version_and_the_catalog_states_it(tmp_path):
    record = build(tmp_path, "js-pnpm-workspace", (renovate,))
    assert toolchains(record, "typescript") == [("typescript", "^5.6.2", "pnpm-workspace.yaml")]


def test_bun_reads_the_same_manifest(tmp_path):
    record = build(tmp_path, "js-bun", (renovate,))
    assert toolchains(record, "typescript") == [("typescript", "^5.6.0", "package.json")]


def test_a_kotlin_gradle_plugin_gives_the_kotlin_version_and_other_plugins_none(tmp_path):
    record = build(tmp_path, "jvm-android-app-lib", (renovate,))
    assert toolchains(record, "kotlin", "com.android.application") == [("kotlin", "2.0.21", "build.gradle.kts")]


def test_the_kotlin_plugins_of_one_catalog_are_one_kotlin_version(tmp_path):
    """KotlinConf's version catalog: six org.jetbrains.kotlin.* plugins share `kotlin`; kotlin-wrappers and
    kotlinx are libraries."""
    record = build(tmp_path, "kotlinconf-catalog", (renovate,))
    assert toolchains(record, "kotlin") == [("kotlin", "2.5.0-RC", "gradle/libs.versions.toml")]


def test_sbt_gives_the_scala_version_and_its_own(tmp_path):
    record = build(tmp_path, "jvm-sbt-two-subprojects", (renovate,))
    assert toolchains(record, "scala", "sbt", "org.typelevel:cats-core") == [
        ("sbt", "1.10.5", "project/build.properties"), ("scala", "3.3.4", "build.sbt")]


# ------------------------------------------------------------- project files

def test_package_swift_declares_its_tools_version_on_the_first_line(tmp_path):
    record = build(tmp_path, "mix-swift-spm", (project_files,))
    assert [t for t in record["toolchains"] if t["tool"] == "swift"] == [
        {"tool": "swift", "version": "5.9", "declared_in": "Package.swift", "line": 1,
         "sources": [premap.label(project_files)]}]


def test_the_tools_version_line_takes_spaces_and_a_line_further_down_is_no_declaration(tmp_path):
    record = build(tmp_path, "swift", (project_files,), files={
        "a/Package.swift": "// swift-tools-version: 6.0\nimport PackageDescription\n",
        "b/Package.swift": "import PackageDescription\n// swift-tools-version:5.9\n"})
    assert toolchains(record, "swift") == [("swift", "6.0", "a/Package.swift")]


def test_the_target_framework_of_directory_build_props(tmp_path):
    record = build(tmp_path, "mix-dotnet-central", (project_files,))
    # the framework a project targets is not the SDK that builds it (`global.json`, tool `dotnet`)
    assert toolchains(record, "dotnet-target", "c#") == [
        ("dotnet-target", "net8.0", "Directory.Build.props#TargetFramework")]


def test_a_csproj_gives_each_target_framework_and_the_language_version(tmp_path):
    csproj = ('<Project Sdk="Microsoft.NET.Sdk">\n  <PropertyGroup>\n    <TargetFrameworks>net8.0;netstandard2.0'
              '</TargetFrameworks>\n    <LangVersion>12</LangVersion>\n  </PropertyGroup>\n</Project>\n')
    computed = ('<Project Sdk="Microsoft.NET.Sdk">\n  <PropertyGroup>\n    <TargetFramework>$(NetCurrent)'
                '</TargetFramework>\n  </PropertyGroup>\n</Project>\n')
    record = build(tmp_path, "csproj", (project_files,), files={"lib/Lib.csproj": csproj, "app/App.csproj": computed})
    assert toolchains(record, "dotnet-target", "c#") == [
        ("c#", "12", "lib/Lib.csproj#LangVersion"), ("dotnet-target", "net8.0", "lib/Lib.csproj#TargetFrameworks"),
        ("dotnet-target", "netstandard2.0", "lib/Lib.csproj#TargetFrameworks")]
    lang = next(t for t in record["toolchains"] if t["tool"] == "c#")
    assert lang["line"] == 4
    [gap] = [g for g in record["gaps"] if g["kind"] == "toolchain_undeclared"]
    assert gap["path"] == "app/App.csproj" and "$(NetCurrent)" in gap["detail"]
    assert "literal" in gap["remedy"] and "cause" not in gap  # the source's own: its kind has none in `_REMEDIES`


# -------------------------------------------------------------------- Gradle

def gradle_build(tmp_path, name: str, sources=(gradle,)) -> dict:
    return build(tmp_path, name, sources, answers=f"gradle/{name}")


def projects(record: dict) -> dict:
    return {u["name"]: u for u in record["units"] if u["kind"] == "gradle-project"}


def test_each_gradle_answer_records_the_current_script_and_init_file():
    for path in (ANSWERS / "gradle").glob("*.json"):
        runs = recorded(f"gradle/{path.stem}")["runs"]
        assert runs, path
        for run in runs:
            assert run["command"]["argv"] == ["sh", "-c", gradle.SCRIPT, "gradle", gradle.INIT], path
            # Klaxon exercises the failed configuration path. The other fixtures require a complete model.
            assert run["result"]["returncode"] == (1 if path.stem == "klaxon" else 0), path


def test_gradle_runs_in_each_build_s_root_with_the_registries_open():
    """Gradle stops at the nearest settings file: `libs/money` is a build of its own, which the root may include or not;
    buildSrc and a nested script are the root build's."""
    class Context:
        class inventory:  # noqa: N801 - the shape Context gives a source
            files = ["settings.gradle.kts", "app/build.gradle.kts", "buildSrc/build.gradle.kts",
                     "libs/money/settings.gradle.kts", "tools/gen/build.gradle", "web/package.json"]

    commands = gradle.commands(Context())
    assert [command["cwd"] for command in commands] == [".", "libs/money"]
    assert all(c["phase"] == "prepare" and c["argv"] == ["sh", "-c", gradle.SCRIPT, "gradle", gradle.INIT]
               for c in commands)


def test_a_build_with_its_own_settings_is_configured_in_its_folder_unless_a_build_above_configured_it(tmp_path):
    """`samples/demo` has its own settings and the root build does not include it: Gradle configures it in its own
    folder, so its project is a unit, its start is stated and the Java gap at its root is answered. `tooling`, which
    the root includes and configured, keeps the root's answer: its own run (which fails alone) is not read. `sub`,
    a project of the root build with settings of its own, is the root's project: its own run is not a second unit."""
    files = {"settings.gradle.kts": 'rootProject.name = "shop"\ninclude("sub")\nincludeBuild("tooling")\n',
             "build.gradle.kts": "plugins { java }\n", "tooling/settings.gradle.kts": 'rootProject.name = "tooling"\n',
             "tooling/build.gradle.kts": "plugins { java }\n", "sub/settings.gradle.kts": 'rootProject.name = "sub"\n',
             "sub/build.gradle.kts": "plugins { application }\n",
             "samples/demo/settings.gradle.kts": 'rootProject.name = "demo"\n',
             "samples/demo/build.gradle.kts": "plugins { application }\n"}
    project = tmp_path / "proj"
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)

    def build(folder, name, nested, *subprojects):
        return {"kind": "build", "root": f"/work{folder}", "name": name, "nested": nested, "gradle": "9.9.1",
                "projects": [{"path": path, "dir": f"/work{folder}{sub}", "buildFileExists": True,
                              "buildFile": f"/work{folder}{sub}/build.gradle.kts"}
                             for path, sub in ((":", ""), *subprojects)]}

    def configured(folder, name, *applies, path=":"):
        return {"kind": "project", "build": name, "path": path, "buildFile": f"/work{folder}/build.gradle.kts",
                "uses": [], "facts": {}, "applies": list(applies)}

    def answer(returncode, *records):
        return {"returncode": returncode, "root": "/work", "stderr": "alone it fails" if returncode else "",
                "stdout": "".join(gradle.SEPARATOR + json.dumps(record) + "\n" for record in records)}
    answers = {".": answer(0, build("", "shop", False, (":sub", "/sub")), build("/tooling", "tooling", True),
                           configured("", None), configured("/sub", None, "application", path=":sub"),
                           configured("/tooling", "tooling")),
               "sub": answer(0, build("/sub", "sub", False), configured("/sub", None, "application")),
               "tooling": answer(1), "samples/demo": answer(0, build("/samples/demo", "demo", False),
                                                            configured("/samples/demo", None, "application"))}
    record = premap.write(manifest, sources=(jvm_files, gradle),
                          runner=lambda commands: [answers[command["cwd"]] for command in commands])
    assert sorted((u["root"], u["name"], u.get("display_name")) for u in record["units"]
                  if u["kind"] == "gradle-project") == [
        (".", ":", "shop"), ("samples/demo", ":", "demo"), ("sub", ":sub", None), ("tooling", ":tooling", "tooling")]
    assert [(s["root"], s["argv"]) for s in record["starts"]] == [("sub", ["gradle", ":sub:run"]),
                                                                  ("samples/demo", ["gradle", ":run"])]
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_") or g["kind"] == "toolchain_undeclared"]


def test_an_included_build_that_fails_alone_keeps_what_the_build_including_it_printed():
    """The root build fails while configuring and has printed its settings, `tooling` among its builds; `tooling`'s own
    run stops before its settings. Its unit stands, and its gap says what is unknown of it, not that its settings did
    not evaluate."""
    def build(folder, name, nested):
        return {"kind": "build", "root": f"/w{folder}", "name": name, "nested": nested, "gradle": "9.9.1",
                "projects": [{"path": ":", "dir": f"/w{folder}", "buildFile": f"/w{folder}/build.gradle.kts",
                              "buildFileExists": True}]}

    def answer(*records):
        return {"root": "/w", "returncode": 1, "stderr": "Could not resolve a plugin",
                "stdout": "".join(gradle.SEPARATOR + json.dumps(record) + "\n" for record in records)}
    read = gradle.read(None, [{"cwd": "."}, {"cwd": "tooling"}],
                       [answer(build("", "app", False), build("/tooling", "tooling", True)), answer()])
    assert sorted(unit["name"] for unit in read["facts"]["units"]) == [":", ":tooling"]
    assert [(gap["kind"], gap["path"]) for gap in read["gaps"]] == [("model_partial", "."),
                                                                    ("model_partial", "tooling")]


def test_an_included_build_read_in_its_own_folder_names_its_edges_as_its_units_are():
    """The root includes `lib` and does not configure it; `lib`'s own command does, as a root build: `:` uses `:core`
    there, which is `:lib:core` in the build tree the units are named by."""
    def build(name, nested):
        return {"kind": "build", "root": "/w/lib", "name": name, "nested": nested, "gradle": "9.9.1", "projects": [
            {"path": path, "dir": f"/w/lib{folder}", "buildFile": f"/w/lib{folder}/build.gradle.kts",
             "buildFileExists": True} for path, folder in ((":", ""), (":core", "/core"))]}

    def answer(*records):
        return {"root": "/w", "returncode": 0, "stderr": "",
                "stdout": "".join(gradle.SEPARATOR + json.dumps(record) + "\n" for record in records)}
    root = {"kind": "build", "root": "/w", "name": "app", "nested": False, "gradle": "9.9.1", "projects": []}
    own = [{"kind": "project", "build": None, "path": path, "buildFile": f"/w/lib{folder}/build.gradle.kts",
            "uses": uses, "facts": {}} for path, folder, uses in ((":", "", [":core"]), (":core", "/core", []))]
    facts = gradle.read(None, [{"cwd": "."}, {"cwd": "lib"}], [answer(root, build("lib", True)),
                                                               answer(build("lib", False), *own)])["facts"]
    assert {u["name"]: u.get("depends_on") for u in facts["units"]} == {":lib": [":lib:core"], ":lib:core": []}


def test_the_repositories_a_gradle_build_resolves_from_are_registries():
    """Gradle's model names the repositories the settings (plugin management, dependency resolution management),
    each project and its buildscript resolve from: their origins are the project's registries, credentials left
    out, a local folder no host."""
    def record(**fields):
        return "\x1e" + json.dumps(fields)
    project = {"buildFileExists": True}
    stdout = "\n".join([
        record(kind="build", root="/work", name="shop", nested=False, gradle="9.9.1", projects=[
            {**project, "path": ":", "dir": "/work", "buildFile": "/work/build.gradle"},
            {**project, "path": ":app", "dir": "/work/app", "buildFile": "/work/app/build.gradle"}],
            repositories=["https://plugins.gradle.org/m2", "https://repo.maven.apache.org/maven2/"]),
        record(kind="project", build=None, path=":", buildFile="/work/build.gradle", uses=[], facts={},
               repositories=[]),
        record(kind="project", build=None, path=":app", buildFile="/work/app/build.gradle", uses=[], facts={},
               repositories=["https://user:token@jitpack.io/", "file:/root/.m2/repository/"])])
    command = {"tool": "gradle", "argv": ["sh", "-c", gradle.SCRIPT, "gradle", gradle.INIT], "cwd": "."}
    facts = gradle.read(None, [command], [{"returncode": 0, "stdout": stdout, "stderr": "", "root": "/work"}])["facts"]
    assert {u["name"]: u.get("registries") for u in facts["units"]} == {
        ":": ["https://plugins.gradle.org", "https://repo.maven.apache.org"],
        ":app": ["https://jitpack.io", "https://plugins.gradle.org", "https://repo.maven.apache.org"]}


def test_two_gradle_builds_of_one_repository_keep_their_projects_of_the_same_path():
    """`android/` and `backend/` each have `:app` and `:lib`: both builds' units, repositories and edges stay, and
    an edge names the project of its own build by its root, since the name is the other build's too."""
    def answer(top, repository):
        files = {":": f"/work/{top}", ":app": f"/work/{top}/app", ":lib": f"/work/{top}/lib"}
        lines = [{"kind": "build", "root": f"/work/{top}", "name": top, "nested": False, "gradle": "9.9.1",
                  "projects": [{"path": path, "dir": folder, "buildFile": f"{folder}/build.gradle",
                                "buildFileExists": True} for path, folder in files.items()], "repositories": []}]
        lines += [{"kind": "project", "build": None, "path": path, "buildFile": f"{folder}/build.gradle",
                   "uses": [":lib"] if path == ":app" else [], "facts": {},
                   "repositories": [repository] if path == ":app" else []} for path, folder in files.items()]
        return {"returncode": 0, "stderr": "", "root": "/work",
                "stdout": "\n".join("\x1e" + json.dumps(line) for line in lines)}
    facts = gradle.read(None, [{"cwd": "android"}, {"cwd": "backend"}],
                        [answer("android", "https://maven.google.com/"), answer("backend", "https://jitpack.io/")])["facts"]
    assert {u["root"]: (u["name"], u.get("depends_on"), u.get("registries")) for u in facts["units"]} == {
        "android": (":", [], None), "android/app": (":app", ["android/lib"], ["https://maven.google.com"]),
        "android/lib": (":lib", [], None),
        "backend": (":", [], None), "backend/app": (":app", ["backend/lib"], ["https://jitpack.io"]),
        "backend/lib": (":lib", [], None)}


def test_two_nested_builds_of_one_name_keep_their_own_edges_and_repositories():
    """The root build's `buildSrc` and the included build `lib`'s are both named `buildSrc`, and Gradle prints both in
    one command: each project's record reaches its own unit by its build file, so the edges and the repositories stay
    with the build that states them."""
    def folder(root, path):  # `:core` of the build at `/lib/buildSrc` is in `/w/lib/buildSrc/core`
        return f"/w{root}{path.replace(':', '/').rstrip('/')}"

    def build(root, name, nested, *paths):
        return {"kind": "build", "root": f"/w{root}", "name": name, "nested": nested, "gradle": "9.9.1", "projects": [
            {"path": path, "dir": folder(root, path), "buildFile": f"{folder(root, path)}/build.gradle.kts",
             "buildFileExists": True} for path in paths]}

    def project(root, name, path, uses, repository):
        return {"kind": "project", "build": name, "path": path, "buildFile": f"{folder(root, path)}/build.gradle.kts",
                "uses": uses, "facts": {}, "repositories": [repository]}
    records = [build("", "app", False, ":"), build("/buildSrc", "buildSrc", True, ":", ":core"),
               build("/lib", "lib", True, ":"), build("/lib/buildSrc", "buildSrc", True, ":", ":core")]
    records += [project("/buildSrc", "buildSrc", ":", [":core"], "https://plugins.gradle.org/m2/"),
                project("/buildSrc", "buildSrc", ":core", [], "https://plugins.gradle.org/m2/"),
                project("/lib/buildSrc", "buildSrc", ":", [":core"], "https://jitpack.io/"),
                project("/lib/buildSrc", "buildSrc", ":core", [], "https://jitpack.io/")]
    stdout = "".join(gradle.SEPARATOR + json.dumps(record) + "\n" for record in records)
    result = {"root": "/w", "returncode": 0, "stdout": stdout, "stderr": ""}
    facts = gradle.read(None, [{"cwd": "."}], [result])["facts"]
    assert {u["root"]: (u.get("depends_on"), u.get("registries")) for u in facts["units"]
            if u["root"].endswith("buildSrc")} == {"buildSrc": (["buildSrc/core"], ["https://plugins.gradle.org"]),
                                                   "lib/buildSrc": (["lib/buildSrc/core"], ["https://jitpack.io"])}


def test_the_projects_the_settings_make_by_code_are_the_units(tmp_path):
    """The settings include `modules/*` by a loop that leaves `legacy` out, move `:api` to another folder and
    include a build: the parent `:modules` exists without a build file, `modules/legacy` is no project; `:api`
    uses `:modules:a`, an edge only the configured project states."""
    record = gradle_build(tmp_path, "computed-include")
    units = projects(record)
    assert {n: (u["root"], u["manifest"], u.get("depends_on")) for n, u in units.items()} == {
        ":": (".", None, []), ":modules": ("modules", None, []),
        ":modules:a": ("modules/a", "modules/a/build.gradle.kts", []),
        ":modules:b": ("modules/b", "modules/b/build.gradle.kts", []),
        ":api": ("services/api-v2", "services/api-v2/build.gradle.kts", [":modules:a"]),
        ":tooling": ("tooling", "tooling/build.gradle.kts", [])}
    assert all(u["sources"] == ["gradle@9.9.1"] and u["run"]["executes_project_code"] for u in units.values())
    assert {w["root"]: sorted(w["members"]) for w in record["workspace"] if w["tool"] == "gradle"} == {
        ".": [".", "modules", "modules/a", "modules/b", "services/api-v2"], "tooling": ["tooling"]}
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]


def test_only_gradle_puts_computed_project_paths_and_the_build_name_on_the_map(tmp_path):
    readers = tuple(s for s in premap.SOURCES if not hasattr(s, "commands"))
    assert not projects(gradle_build(tmp_path / "fast", "computed-include", sources=readers))
    record = gradle_build(tmp_path / "whole", "computed-include", sources=(*readers, gradle))
    units = projects(record)
    assert units[":"]["display_name"] == "shop"
    assert units[":api"]["root"] == "services/api-v2"
    assert units[":api"]["depends_on"] == [":modules:a"]
    assert all(unit["sources"] == [premap.label(gradle)] for unit in units.values())


def test_the_java_version_a_gradle_build_sets_and_where(tmp_path):
    record = gradle_build(tmp_path, "jvm-gradle-groovy-wrapper")
    assert toolchains(record, "java") == [("java", "17", "build.gradle#java.sourceCompatibility"),
                                          ("java", "17", "build.gradle#java.targetCompatibility")]
    assert all(t["sources"] == ["gradle@9.9.1"] for t in record["toolchains"])


def test_a_toolchain_set_by_kotlin_or_a_convention_plugin_is_stated_per_project(tmp_path):
    assert toolchains(gradle_build(tmp_path / "k", "jvm-kotlin-source-sets"), "java") == [
        ("java", "21", "build.gradle.kts#java.toolchain.languageVersion")]
    assert toolchains(gradle_build(tmp_path / "c", "jvm-gradle-kts-catalog-composite"), "java") == [
        ("java", "17", "libs/money/build.gradle.kts#java.toolchain.languageVersion"),  # an included build
        ("java", "21", "api/build.gradle.kts#java.toolchain.languageVersion"),  # buildSrc's convention plugin
        ("java", "21", "domain/build.gradle.kts#java.toolchain.languageVersion")]


def test_the_kotlin_jvm_target_and_the_release_a_build_sets_and_no_convention(tmp_path):
    """`plain` applies Kotlin and sets nothing: its jvmTarget is a convention, and reading it would look up a JDK."""
    record = gradle_build(tmp_path, "gradle-jvm-target")
    assert toolchains(record, "java") == [("java", "17", "app/build.gradle.kts#kotlin.compilerOptions.jvmTarget"),
                                          ("java", "17", "app/build.gradle.kts#options.release")]


def test_a_failed_configure_keeps_the_projects_and_states_no_target(tmp_path):
    """Klaxon's buildSrc calls `jcenter()`, which Gradle 9 removed: the settings evaluated, the configure failed."""
    project = tmp_path / "proj"
    (project / "buildSrc").mkdir(parents=True)
    (project / "settings.gradle.kts").write_text('rootProject.name = "klaxon"\n', encoding="utf-8")
    (project / "buildSrc/build.gradle.kts").write_text("repositories {\n    jcenter()\n}\n", encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(gradle,), runner=replay("gradle/klaxon"))
    assert "toolchains" not in record
    gaps = [g for g in record["gaps"] if g["kind"].startswith("model_")]
    assert [(g["kind"], g["path"]) for g in gaps] == [("model_partial", ".")] and "jcenter" in gaps[0]["detail"]


def test_gradle_s_model_closes_the_reader_s_java_gap_where_the_build_configured_and_not_the_dependency_gap(tmp_path):
    """jvm-files cannot read a Gradle build's Java version: a `toolchain_undeclared` gap at the build's folder. Gradle's
    model answers for it where the build configured (`covers`): the gap goes and the target the build sets stays. Where
    the configure failed (Klaxon's `jcenter()`) the gap stays beside `model_partial`. `kotlin("test")` stays a
    `manifest_partial` gap: the model states only platforms, and the remedy says what closes it."""
    record = gradle_build(tmp_path / "orders", "jvm-kotlin-source-sets", sources=(jvm_files, gradle))
    assert toolchains(record, "java") == [("java", "21", "build.gradle.kts#java.toolchain.languageVersion")]
    assert not [g for g in record["gaps"] if g["kind"] == "toolchain_undeclared"]
    [partial] = [g for g in record["gaps"] if g["kind"] == "manifest_partial"]
    assert (partial["path"], partial["detail"].split(" are ")[0]) == ("build.gradle.kts", "Dependencies at lines 28")
    assert partial["remedy"] == "Declare the dependency as a literal coordinate or a libs catalog entry."
    failed = build(tmp_path / "klaxon", "klaxon", (jvm_files, gradle), answers="gradle/klaxon", files={
        "settings.gradle.kts": 'rootProject.name = "klaxon"\n', "buildSrc/build.gradle.kts": "repositories {\n    jcenter()\n}\n"})
    assert sorted((g["kind"], g["path"]) for g in failed["gaps"]
                  if g["kind"] in ("model_partial", "toolchain_undeclared")) == [("model_partial", "."),
                                                                                  ("toolchain_undeclared", ".")]


def test_gradle_answers_for_each_build_it_configured_by_its_build_files_in_every_command():
    """Every buildSrc is named `buildSrc`: the root build's and an included build's each answer for their Java version
    once the command configured them, and only then (the root build does not need `lib`, which prints no record). A
    build the first command failed to configure answers in its own command."""
    def build(root, name, nested):
        return {"kind": "build", "root": f"/w{root}", "name": name, "nested": nested, "gradle": "9.9.1", "projects": [
            {"path": ":", "dir": f"/w{root}", "buildFile": f"/w{root}/build.gradle.kts", "buildFileExists": True}]}

    def project(root, name):
        return {"kind": "project", "build": name, "path": ":", "buildFile": f"/w{root}/build.gradle.kts", "uses": [],
                "facts": {}}

    def result(returncode, *records):
        stdout = "".join(gradle.SEPARATOR + json.dumps(record) + "\n" for record in records)
        return {"root": "/w", "returncode": returncode, "stdout": stdout, "stderr": "x"}
    builds = (("", "app", False, None), ("/buildSrc", "buildSrc", True, "buildSrc"), ("/lib", "lib", True, "lib"),
              ("/lib/buildSrc", "buildSrc", True, "buildSrc"))
    records = [build(root, name, nested) for root, name, nested, _ in builds]
    records += [project(root, name) for root, _, _, name in builds]
    read = gradle.read(None, [{"cwd": "."}], [result(0, *records)])
    assert read["covers"] == {"toolchain_undeclared": [".", "buildSrc", "lib", "lib/buildSrc"]}
    read = gradle.read(None, [{"cwd": "."}], [result(0, *records[:6])])
    assert read["covers"] == {"toolchain_undeclared": [".", "buildSrc"]}
    read = gradle.read(None, [{"cwd": "app"}, {"cwd": "lib"}], [
        result(1, build("/app", "app", False), build("/lib", "lib", True)),
        result(0, build("/lib", "lib", False), project("/lib", None))])
    assert read["covers"] == {"toolchain_undeclared": ["lib"]}


def test_the_android_platform_and_build_tools_an_android_project_compiles_with(tmp_path):
    """The Android plugin's `compileSdk`, as the corpus names it (`android-sdk`), and the build tools it runs (its
    own default when the build sets none): the SDK packages the preparation installs (`preparation.android`)."""
    record = gradle_build(tmp_path, "jvm-android-app-lib")
    assert toolchains(record, "android-sdk", "android-build-tools") == [
        ("android-build-tools", "34.0.0", "app/build.gradle.kts#android.buildToolsVersion"),
        ("android-build-tools", "34.0.0", "core/build.gradle.kts#android.buildToolsVersion"),
        ("android-sdk", "35", "app/build.gradle.kts#android.compileSdk"),
        ("android-sdk", "35", "core/build.gradle.kts#android.compileSdk")]


def test_an_android_value_the_model_does_not_give_is_a_gap_naming_the_package():
    """An add-on's target (`compileSdkAddon`) has no API level: Gradle's model gives the plugin's value empty."""
    build = {"kind": "build", "root": "/w", "name": "x", "nested": False, "gradle": "9.9.1", "projects": [
        {"path": ":", "dir": "/w", "buildFile": "/w/build.gradle.kts", "buildFileExists": True}]}
    project = {"kind": "project", "build": None, "path": ":", "buildFile": "/w/build.gradle.kts", "uses": [],
               "facts": {"android.compileSdk": "", "android.buildToolsVersion": "35.0.0"}}
    stdout = "".join(gradle.SEPARATOR + json.dumps(record) + "\n" for record in (build, project))
    read = gradle.read(None, [{"cwd": "."}], [{"root": "/w", "returncode": 0, "stdout": stdout, "stderr": ""}])
    assert read["facts"]["toolchains"] == [{"tool": "android-build-tools", "version": "35.0.0",
                                            "declared_in": "build.gradle.kts#android.buildToolsVersion"}]
    [gap] = read["gaps"]
    assert (gap["kind"], gap["path"]) == ("toolchain_undeclared", "build.gradle.kts")
    assert "android.compileSdk" in gap["detail"] and "platforms;android-" in gap["detail"]
    assert "SDK manager" in gap["remedy"]


def test_a_platform_a_gradle_project_imports_is_a_package_with_the_bom_role():
    """The model's `platforms` (`org.gradle.category` `platform` or `enforced-platform`) are `maven` packages of the
    project's build file with `role` `bom`; a configure that failed states none."""
    build = {"kind": "build", "root": "/w", "name": "x", "nested": False, "gradle": "9.9.1", "projects": [
        {"path": ":", "dir": "/w", "buildFile": "/w/build.gradle.kts", "buildFileExists": True}]}
    project = {"kind": "project", "build": None, "path": ":", "buildFile": "/w/build.gradle.kts", "uses": [],
               "platforms": ["org.junit:junit-bom", "org.springframework.boot:spring-boot-dependencies"], "facts": {}}
    stdout = "".join(gradle.SEPARATOR + json.dumps(record) + "\n" for record in (build, project))
    read = gradle.read(None, [{"cwd": "."}], [{"root": "/w", "returncode": 0, "stdout": stdout, "stderr": ""}])
    assert read["facts"]["packages"] == [
        {"ecosystem": "maven", "name": "org.junit:junit-bom", "declared_in": "build.gradle.kts", "role": "bom"},
        {"ecosystem": "maven", "name": "org.springframework.boot:spring-boot-dependencies",
         "declared_in": "build.gradle.kts", "role": "bom"}]
    failed = gradle.read(None, [{"cwd": "."}], [{"root": "/w", "returncode": 1, "stdout": stdout, "stderr": "x"}])
    assert "packages" not in failed["facts"]


def test_gradle_s_platform_gives_the_role_to_renovate_s_entry_at_its_line_or_in_the_catalog(tmp_path):
    """`testImplementation platform('org.junit:junit-bom:5.11.3')`, `implementation(platform("...firebase-bom..."))`
    and `testImplementation(platform(libs.junit.bom))`: Renovate states the line and the version, Gradle's model that
    the dependency is a platform; in a catalog the entry is the catalog's, its use the project's build file."""
    def boms(name: str) -> list:
        return [p for p in premap_of(tmp_path, name)["packages"] if p.get("role")]

    [groovy] = boms("jvm-gradle-groovy-wrapper")
    assert (groovy["name"], groovy["declared_in"].split("#")[0], groovy["version"], groovy["role"]) == (
        "org.junit:junit-bom", "build.gradle", "5.11.3", "bom")
    assert {"gradle", "renovate"} <= {s.partition("@")[0] for s in groovy["sources"]}
    [android] = boms("jvm-android-app-lib")
    assert (android["name"], android["declared_in"].split("#")[0], android["version"]) == (
        "com.google.firebase:firebase-bom", "app/build.gradle.kts", "33.7.0")
    [catalog] = boms("jvm-gradle-kts-catalog-composite")
    assert (catalog["name"], catalog["declared_in"].split("#")[0]) == (
        "org.junit:junit-bom", "gradle/libs.versions.toml")
    assert [place.split("#")[0] for place in catalog["used_in"]] == ["domain/build.gradle.kts"]


def premap_of(tmp_path, name: str) -> dict:
    """The pre-map of a corpus fixture from Renovate's recorded answer, Gradle's (`gradle/<name>`) and the build files."""
    project = tmp_path / name / "proj"
    shutil.copytree(CORPUS / name, project, ignore=shutil.ignore_patterns("expected.json"))
    manifest = tmp_path / name / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return premap.write(manifest, sources=(renovate, jvm_files, gradle), runner=replay(name, f"gradle/{name}"))


# ------------------------------------------------------------ CMake and Cargo

def test_the_c_and_cxx_standard_cmake_applies_is_a_toolchain_where_the_target_is_defined(tmp_path):
    """`set(CMAKE_C_STANDARD 90)` and `set(CMAKE_CXX_STANDARD 17)` at the top reach each target's compile group as
    `languageStandard`; CMake's backtrace names the CMakeLists.txt that defines the target."""
    from daodan.core.premap import cmake
    import test_codebase_map_premap_cmake as cmake_tests
    project = tmp_path / "proj"
    shutil.copytree(CORPUS / "sys-c-macro-annotations", project, ignore=shutil.ignore_patterns("expected.json"))
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(cmake,), runner=cmake_tests.replay("sys-c-macro-annotations"))
    assert [(t["tool"], t["version"], t["declared_in"], t["line"]) for t in record["toolchains"]
            if t["tool"] in ("c", "c++")] == [("c", "90", "c/CMakeLists.txt#C_STANDARD", 1),
                                              ("c++", "17", "cpp/CMakeLists.txt#CXX_STANDARD", 1)]


def test_the_rust_edition_a_manifest_writes_is_a_toolchain_and_an_inherited_one_is_the_workspace_s(tmp_path):
    from daodan.core.premap import cargo
    record = build(tmp_path, "sys-rust-workspace", (cargo,))
    assert toolchains(record, "rust-edition") == [("rust-edition", "2021", "Cargo.toml"),
                                                  ("rust-edition", "2021", "crates/experimental/Cargo.toml")]


def test_gradle_syntax_keeps_only_declared_literals_and_catalog_uses(tmp_path):
    files = {
        "settings.gradle.kts": 'rootProject.name = "shop"\n',
        "gradle/libs.versions.toml": '# acme:core\n[libraries]\ncore = "acme:core:7"\n',
        "build.gradle.kts": (
            'val sample = """id("demo.fake") version "0"\nimplementation("fake:dep:1")"""\n'
            'plugins {\n  id(\n    "demo.real"\n  ) version "2"\n}\n'
            'dependencies {\n  // implementation(libs.core)\n  implementation(\n    libs.core\n  )\n'
            '  implementation(platform(\n    "acme:bom:1"\n  ))\n'
            '  implementation("real:lib:9") { because("reason:why") }\n'
            '  println("fake:pkg:1")\n}\n'),
        "other/build.gradle": (
            "/* plugins { id 'demo.fake' version '7' } */\n"
            "plugins { id 'demo.groovy' version '3' }\n"
            "dependencies {\n  implementation 'org.example:artifact:4'\n"
            "  implementation('real:other:8') { because('reason:why') }\n}\n"),
        "gradle/gradle-daemon-jvm.properties": "# toolchainVersion=7\ntoolchainVersion=17\ntoolchainVersion=21\n",
    }
    record = build(tmp_path, "scripts", (jvm_files,), files=files)
    assert not record["units"]
    assert not [g for g in record["gaps"] if g["kind"] == "manifest_unreadable"]
    packages = {p["name"]: p for p in record["packages"]}
    assert {name: p["version"] for name, p in packages.items()} == {
        "demo.real": "2", "demo.groovy": "3", "acme:bom": "1", "acme:core": "7", "org.example:artifact": "4",
        "real:lib": "9", "real:other": "8"}
    assert packages["acme:core"]["declared_in"] == "gradle/libs.versions.toml#L3"
    assert packages["acme:core"]["used_in"] == ["build.gradle.kts#L11"]
    assert packages["acme:bom"]["declared_in"] == "build.gradle.kts#L14"
    assert [(t["version"], t["line"]) for t in record["toolchains"]] == [("21", 3)]


def test_a_broken_build_script_leaves_a_local_gap_and_does_not_hide_the_other_build(tmp_path):
    record = build(tmp_path, "bad", (jvm_files,), files={
        "build.gradle.kts": 'dependencies { implementation("unfinished:one:2"\n',
        "nested/build.gradle": "dependencies { implementation 'known:dep:3' }\n",
    })
    [gap] = [g for g in record["gaps"] if g["kind"] == "manifest_unreadable"]
    assert gap["path"] == "build.gradle.kts" and "kotlin" in gap["detail"] and gap["cause"] and gap["remedy"]
    assert [p["name"] for p in record["packages"]] == ["known:dep"]
