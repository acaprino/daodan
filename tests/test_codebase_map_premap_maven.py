"""The Maven source of the pre-map: `help:effective-pom` answers, recorded once in a Linux container, read into units.

The answers are in `tests/fixtures/premap/maven/<case>.json`, captured on Modal with Maven 3.10.0 on OpenJDK 17 from the
project beside them (`tests/fixtures/premap/maven/<case>/`) by `record.py` there.
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import premap  # noqa: E402
from daodan.core.premap import maven  # noqa: E402
from daodan.core import snapshot  # noqa: E402

ANSWERS = Path(__file__).with_name("fixtures") / "premap" / "maven"
LABEL = "maven@3.10.0"


def replay(name):
    stored = json.loads((ANSWERS / f"{name}.json").read_text(encoding="utf-8"))
    table = {json.dumps(run["command"], sort_keys=True): run["result"] for run in stored["runs"]}
    return lambda commands: [table[json.dumps(command, sort_keys=True)] for command in commands]


def build(tmp_path, name, sources=(maven,)):
    project = tmp_path / "proj"
    shutil.copytree(ANSWERS / name, project)
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return premap.write(manifest, sources=sources, runner=replay(name))


def test_the_reactor_holds_the_module_a_default_profile_adds_and_not_the_others(tmp_path):
    """`extras` is a module only through a profile active by default; `legacy` only with `-Dlegacy`."""
    record = build(tmp_path, "profile-module")
    units = {u["name"]: u for u in record["units"] if u["kind"] == "maven-module"}
    assert {n: (u["root"], u["manifest"]) for n, u in units.items()} == {
        "com.example:shop": (".", "pom.xml"), "com.example:core": ("core", "core/pom.xml"),
        "com.example:extras": ("extras", "extras/pom.xml")}
    assert units["com.example:extras"]["depends_on"] == ["com.example:core"]
    assert units["com.example:core"]["depends_on"] == []
    assert all(u["sources"] == [LABEL] and u["run"]["executes_project_code"] for u in units.values())
    [workspace] = record["workspace"]
    assert (workspace["tool"], workspace["root"], workspace["members"]) == ("maven", ".", ["core", "extras"])
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]


def test_only_the_model_supplies_the_reactor_including_its_active_profile(tmp_path):
    readers = tuple(s for s in premap.SOURCES if not hasattr(s, "commands"))
    fast = build(tmp_path / "fast", "profile-module", sources=readers)
    assert not [u for u in fast["units"] if u["kind"] == "maven-module"]
    record = build(tmp_path, "profile-module", sources=(*readers, maven))
    [workspace] = [w for w in record["workspace"] if w["tool"] == "maven"]
    assert workspace["members"] == ["core", "extras"] and workspace["sources"] == [LABEL]
    units = {u["name"]: u for u in record["units"] if u["kind"] == "maven-module"}
    assert units["com.example:extras"]["display_name"] == "extras"
    assert units["com.example:extras"]["depends_on"] == ["com.example:core"]
    assert all(unit["sources"] == [LABEL] for unit in units.values())


def test_commands_evaluate_each_top_reactor_with_the_registries_open():
    class Inventory:
        files = ["pom.xml", "core/pom.xml", "tools/gen/pom.xml"]

    class Context:
        inventory = Inventory()

    commands = maven.commands(Context())
    assert [c["cwd"] for c in commands] == ["."] and commands[0]["phase"] == "prepare"


def test_the_source_folders_are_the_ones_the_build_and_its_plugins_declare(tmp_path):
    """Maven's effective pom states where the code is: `sourceDirectory`, `testSourceDirectory`, and the folders
    a plugin of the build is given to compile (kotlin-maven-plugin's `sourceDirs`, build-helper's `sources`)."""
    project = tmp_path / "proj"
    for folder in ("src/main/java", "src/main/kotlin", "src/test/kotlin", "src/generated/java"):
        (project / folder).mkdir(parents=True)
        (project / folder / "A.txt").write_text("x\n", encoding="utf-8")
    (project / "pom.xml").write_text("<project/>\n", encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    pom = f'''<project xmlns="http://maven.apache.org/POM/4.0.0"><groupId>g</groupId><artifactId>a</artifactId>
<build><sourceDirectory>/work/src/main/java</sourceDirectory><testSourceDirectory>/work/src/test/java</testSourceDirectory>
<directory>/work/target</directory><plugins>
<plugin><artifactId>kotlin-maven-plugin</artifactId><executions>
<execution><id>compile</id><configuration><sourceDirs><sourceDir>/work/src/main/kotlin</sourceDir>
<sourceDir>/work/src/main/java</sourceDir></sourceDirs></configuration></execution>
<execution><id>test-compile</id><configuration><sourceDirs><sourceDir>/work/src/test/kotlin</sourceDir>
</sourceDirs></configuration></execution></executions></plugin>
<plugin><artifactId>build-helper-maven-plugin</artifactId><executions><execution><configuration><sources>
<source>/work/src/generated/java</source><source>/elsewhere/x</source></sources></configuration></execution>
</executions></plugin></plugins></build></project>'''
    answer = lambda commands: [{"returncode": 0, "stdout": pom, "stderr": "", "root": "/work"}]  # noqa: E731
    record = premap.write(manifest, sources=(maven,), runner=answer)
    [unit] = [u for u in record["units"] if u["kind"] == "maven-module"]
    assert unit["source_roots"] == ["src/generated/java", "src/main/java", "src/main/kotlin", "src/test/kotlin"]


def test_the_files_the_compiler_plugin_leaves_out_are_the_module_s(tmp_path):
    """jhipster-sample (6b000b5d23a3, D-111): its profile `dev`, active by default, gives maven-compiler-plugin
    `<testExcludes><testExclude>io/github/jhipster/sample/config/DatabaseTestcontainer.java</testExclude>`, which
    Maven's effective pom repeats in each execution (measured on Modal with Maven 3.10.0). Each pattern is
    relative to the source folder it excludes from: `excludes` the build's sourceDirectory, `testExcludes` its
    testSourceDirectory."""
    project = tmp_path / "proj"
    for folder in ("src/main/java", "src/test/java"):
        (project / folder).mkdir(parents=True)
        (project / folder / "A.java").write_text("class A {}\n", encoding="utf-8")
    (project / "pom.xml").write_text("<project/>\n", encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    excluded = "<testExcludes><testExclude>io/github/jhipster/sample/config/DatabaseTestcontainer.java</testExclude>" \
               "</testExcludes>"
    pom = f'''<project xmlns="http://maven.apache.org/POM/4.0.0"><groupId>g</groupId><artifactId>a</artifactId>
<build><sourceDirectory>/work/src/main/java</sourceDirectory><testSourceDirectory>/work/src/test/java</testSourceDirectory>
<directory>/work/target</directory><plugins>
<plugin><artifactId>maven-compiler-plugin</artifactId><executions>
<execution><id>default-compile</id><configuration><excludes><exclude>**/legacy/**</exclude></excludes>{excluded}
</configuration></execution>
<execution><id>default-testCompile</id><configuration>{excluded}</configuration></execution></executions>
<configuration>{excluded}</configuration></plugin></plugins></build></project>'''
    answer = lambda commands: [{"returncode": 0, "stdout": pom, "stderr": "", "root": "/work"}]  # noqa: E731
    record = premap.write(manifest, sources=(maven,), runner=answer)
    [unit] = [u for u in record["units"] if u["kind"] == "maven-module"]
    assert unit["compile_excludes"] == {
        "src/main/java": ["**/legacy/**"],
        "src/test/java": ["io/github/jhipster/sample/config/DatabaseTestcontainer.java"]}


def test_the_repositories_maven_resolves_from_are_registries(tmp_path):
    """The effective pom names every repository a module resolves its dependencies and plugins from: Central from
    the super POM, and the ones the pom or a parent declares (JitPack here), credentials left out."""
    record = build(tmp_path, "profile-module")
    units = [u for u in record["units"] if u["kind"] == "maven-module"]
    assert units and all(u["registries"] == ["https://repo.maven.apache.org"] for u in units)
    [run] = json.loads((ANSWERS / "profile-module.json").read_text(encoding="utf-8"))["runs"]
    jitpack = "<repository><id>jitpack</id><url>https://user:token@jitpack.io</url></repository>"
    stdout = run["result"]["stdout"].replace("<repositories>", "<repositories>" + jitpack)
    project = tmp_path / "jitpack"
    shutil.copytree(ANSWERS / "profile-module", project)
    manifest = tmp_path / "jitpack-out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(maven,), runner=lambda commands: [{**run["result"], "stdout": stdout}])
    assert all(u["registries"] == ["https://jitpack.io", "https://repo.maven.apache.org"]
               for u in record["units"] if u["kind"] == "maven-module")


def reactor(tmp_path, modules: dict[str, str]) -> dict:
    """The pre-map of a reactor whose effective pom is `modules` (folder -> the plugins of its `build`), its root an
    aggregator: the help plugin's `<projects>`, written in the POM's documented model, as the tests above write a pom."""
    project = tmp_path / "proj"
    for folder in ("", *modules):
        (project / folder).mkdir(parents=True, exist_ok=True)
        (project / folder / "pom.xml").write_text("<project/>\n", encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    poms = "".join(f'<project xmlns="http://maven.apache.org/POM/4.0.0"><groupId>com.acme</groupId><artifactId>{name}</artifactId>'
                   f"<build><directory>/work/{folder}/target</directory><plugins>{plugins}</plugins></build></project>"
                   for folder, name, plugins in (("", "shop", ""), *((f, f, p) for f, p in modules.items())))
    answer = lambda commands: [{"returncode": 0, "stdout": f"<projects>{poms}</projects>", "stderr": "", "root": "/work"}]  # noqa: E731
    return premap.write(manifest, sources=(maven,), runner=answer)


def test_a_module_with_spring_boot_s_plugin_or_exec_s_with_its_main_class_starts_by_the_plugin_s_goal_on_the_reactor(tmp_path):
    """`spring-boot:run` forks the lifecycle to `test-compile`; `exec:java` forks none, so `compile` runs before it, and it
    needs `mainClass`: exec's plugin without it (a module that runs `exec:exec` in a phase) starts nothing."""
    boot = "<plugin><groupId>org.springframework.boot</groupId><artifactId>spring-boot-maven-plugin</artifactId></plugin>"
    main = ("<plugin><groupId>org.codehaus.mojo</groupId><artifactId>exec-maven-plugin</artifactId>"
            "<configuration><mainClass>com.acme.Cli</mainClass></configuration></plugin>")
    plain = "<plugin><groupId>org.codehaus.mojo</groupId><artifactId>exec-maven-plugin</artifactId></plugin>"
    record = reactor(tmp_path, {"api": boot + main, "cli": main, "lib": plain})
    assert [{k: v for k, v in s.items() if k != "sources"} for s in sorted(record["starts"], key=lambda s: s["root"])] == [
        {"root": "api", "mode": "start", "runner": "mvn", "argv": ["mvn", "-f", "..", "-pl", "com.acme:api", "spring-boot:run"],
         "declared_in": "api/pom.xml#build.plugins.spring-boot-maven-plugin", "port": None, "needs_build": False},
        {"root": "cli", "mode": "start", "runner": "mvn", "argv": ["mvn", "-f", "..", "-pl", "com.acme:cli", "compile", "exec:java"],
         "declared_in": "cli/pom.xml#build.plugins.exec-maven-plugin", "port": None, "needs_build": False}]
    assert all(s["sources"] == [LABEL] for s in record["starts"])


def test_a_module_with_javafx_s_plugin_and_its_main_class_starts_on_the_desktop_surface(tmp_path):
    """`javafx:run` needs `mainClass`, in the plugin's configuration or in that of the execution `default-cli`, the one
    Maven gives a goal of the command line (the form JavaFX's archetype writes). It comes before exec's; without the
    class, in another execution alone, or in the plugin of JavaFX 8 (`com.zenjava`), nothing starts."""
    configuration = "<configuration><mainClass>com.acme.Desk</mainClass></configuration>"

    def javafx(inside, group="org.openjfx"):
        return f"<plugin><groupId>{group}</groupId><artifactId>javafx-maven-plugin</artifactId>{inside}</plugin>"

    def execution(name):
        return f"<executions><execution><id>{name}</id>{configuration}</execution></executions>"

    runner = f"<plugin><groupId>org.codehaus.mojo</groupId><artifactId>exec-maven-plugin</artifactId>{configuration}</plugin>"
    record = reactor(tmp_path, {"desk": runner + javafx(configuration), "kiosk": javafx(execution("default-cli")),
                                "bare": javafx(""), "phase": javafx(execution("package")),
                                "old": javafx(configuration, "com.zenjava")})
    assert [{k: v for k, v in s.items() if k != "sources"} for s in sorted(record["starts"], key=lambda s: s["root"])] == [
        {"root": root, "mode": "start", "runner": "mvn", "argv": ["mvn", "-f", "..", "-pl", f"com.acme:{root}", "javafx:run"],
         "declared_in": f"{root}/pom.xml#build.plugins.javafx-maven-plugin", "port": None, "needs_build": False,
         "surface": "desktop"} for root in ("desk", "kiosk")]


def test_a_module_at_the_reactor_s_folder_starts_there_with_no_other_pom_and_the_recorded_reactors_start_nothing(tmp_path):
    boot = "<plugin><artifactId>spring-boot-maven-plugin</artifactId></plugin>"
    project = tmp_path / "proj"
    project.mkdir()
    (project / "pom.xml").write_text("<project/>\n", encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    pom = (f'<project xmlns="http://maven.apache.org/POM/4.0.0"><groupId>g</groupId><artifactId>app</artifactId>'
           f"<build><directory>/work/target</directory><plugins>{boot}</plugins></build></project>")
    record = premap.write(manifest, sources=(maven,), runner=lambda commands: [
        {"returncode": 0, "stdout": pom, "stderr": "", "root": "/work"}])
    assert [(s["root"], s["argv"]) for s in record["starts"]] == [(".", ["mvn", "-pl", "g:app", "spring-boot:run"])]
    assert "starts" not in build(tmp_path / "managed", "managed")


def test_a_version_the_parent_s_dependency_management_writes_is_one_package_used_by_each_module(tmp_path):
    """`managed`: the parent's `dependencyManagement` writes jackson-databind's and guava's versions; `core` and `api`
    name them without one. Maven's `verbose` comments locate each version: one package at the parent's line, `used_in`
    each module's dependency; slf4j-api, with its own version, stays core's."""
    record = build(tmp_path, "managed")
    got = {(p["name"], p["declared_in"]): p.get("used_in") for p in record["packages"]}
    assert got == {
        ("com.fasterxml.jackson.core:jackson-databind", "pom.xml#L20"): ["api/pom.xml#L18", "core/pom.xml#L17"],
        ("com.google.guava:guava", "pom.xml#L25"): ["core/pom.xml#L13"],
        ("org.slf4j:slf4j-api", "core/pom.xml"): None}
    readers = tuple(s for s in premap.SOURCES if not hasattr(s, "commands"))
    joined = build(tmp_path / "with-readers", "managed", sources=(*readers, maven))
    jackson = [p for p in joined["packages"] if p["name"] == "com.fasterxml.jackson.core:jackson-databind"]
    assert [(p["declared_in"].split("#")[0], p.get("version"), p["used_in"]) for p in jackson] == [
        ("pom.xml", "2.17.2", ["api/pom.xml#L18", "core/pom.xml#L17"])]


def test_pom_locations_come_from_elements_and_plugin_paths_keep_their_versions(tmp_path):
    from jvm_answers import maven_answer

    project = tmp_path / "proj"
    (project / "broken").mkdir(parents=True)
    (project / "broken/pom.xml").write_text("<project>", encoding="utf-8")
    (project / "pom.xml").write_text("""<project xmlns="http://maven.apache.org/POM/4.0.0">
<!-- <java.version>7</java.version> <artifactId>processor</artifactId> -->
<groupId>com.acme</groupId><artifactId>lib</artifactId>
<properties>
  <java.version>21</java.version>
  <processor.version>3</processor.version>
</properties>
<build><plugins><plugin><artifactId>maven-compiler-plugin</artifactId>
<configuration><annotationProcessorPaths><path>
  <groupId>com.external</groupId>
  <artifactId>processor</artifactId>
  <version>${processor.version}</version>
</path></annotationProcessorPaths></configuration></plugin></plugins></build>
</project>
""", encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    sources = (premap.module_graph, premap.jvm_files, maven)
    fast = premap.write(manifest, sources=sources)
    assert not fast["units"]
    [gap] = [g for g in fast["gaps"] if g["kind"] == "manifest_unreadable"]
    assert gap["path"] == "broken/pom.xml" and gap["cause"] == "ExpatError" and gap["remedy"]
    assert {g["path"] for g in fast["gaps"] if g["kind"] == "model_unit_missing"} == {"pom.xml"}  # broken: its gap
    assert [(t["line"], t["version"]) for t in fast["toolchains"]] == [(5, "21")]
    [processor] = [p for p in fast["packages"] if p["name"] == "com.external:processor"]
    assert (processor["declared_in"], processor["version"]) == ("pom.xml#L11", "3")
    complete = premap.write(manifest, sources=sources, runner=maven_answer({".": "lib"}))
    [unit] = complete["units"]
    assert (unit["name"], unit["display_name"], unit["description"]) == ("com.acme:lib", "lib", "Module lib")
    [missing] = [g for g in complete["gaps"] if g["kind"] == "model_unit_missing"]  # Maven ran: its answer decides
    assert (missing["path"], missing["remedy"]) == ("broken/pom.xml", premap.module_graph.REMEDIES["ran"])
