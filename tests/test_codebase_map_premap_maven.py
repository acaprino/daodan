"""The Maven source of the pre-map: `help:effective-pom` answers, recorded once in a Linux container, read into units.

The answers are in `tests/fixtures/premap/maven/<case>.json`, captured with Maven 3.10.0 from the project beside them
(`tests/fixtures/premap/maven/<case>/`) by the steps of `record.py` there; `image` says where.
"""
from __future__ import annotations

import gzip
import json
from pathlib import Path
import shutil
import sys
import tracemalloc

import pytest

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import premap  # noqa: E402
from daodan.core.build_units import TEXT_LIMIT, pom_value  # noqa: E402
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


def test_every_recorded_answer_of_maven_is_to_the_command_the_source_asks_today():
    """A replay finds an answer by its command: one to an older command leaves the project's model `model_not_run`."""
    corpus = ROOT / "tests/fixtures/benchmarks/project-model/results/premap-runs"
    stored = {path.name: gzip.decompress(path.read_bytes()) for path in corpus.glob("*.json.gz")}
    stored |= {path.name: path.read_bytes() for path in ANSWERS.glob("*.json")}
    asked = {name: {run["command"]["argv"][2] for run in json.loads(text)["runs"] if run["command"]["tool"] == "maven"}
             for name, text in stored.items()}
    assert {name for name, scripts in asked.items() if scripts - {maven.SCRIPT}} == set() and sum(map(len, asked.values())) == 7


def read(tmp_path, files, answer=None):
    """The record of a project made of `files`, by the static readers and, with `answer` (Maven's effective poms in one
    string, the project at /work), the Maven model."""
    project = tmp_path / "proj"
    for rel, text in files.items():
        path = project / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return premap.write(manifest, sources=(premap.jvm_files, maven), runner=answer and (lambda commands: [
        {"returncode": 0, "stdout": answer, "stderr": "", "root": "/work"}]))


def pom(artifact, body, parent=""):
    return (f'<project xmlns="http://maven.apache.org/POM/4.0.0">{parent}\n<groupId>com.acme</groupId>'
            f"<artifactId>{artifact}</artifactId><version>1</version>\n{body}</project>\n")


def managed(*entries):
    return f"<dependencyManagement><dependencies>\n{''.join(entries)}</dependencies></dependencyManagement>\n"


def entry(group, artifact, version, kind="<type>pom</type><scope>import</scope>"):
    return f"<dependency><groupId>{group}</groupId><artifactId>{artifact}</artifactId>{version and f'<version>{version}</version>'}{kind}</dependency>\n"


def effective(artifact, folder, body, parent=""):
    """A project of `help:effective-pom -Dverbose`: Maven takes the imports out of `dependencyManagement` and puts what
    each BOM manages in, every value with the model and line it comes from."""
    return (f'<project xmlns="http://maven.apache.org/POM/4.0.0">{parent}<groupId>com.acme</groupId>'
            f"<artifactId>{artifact}</artifactId><version>1</version>{body}"
            f"<build><directory>{folder}/target</directory></build></project>")


def library(name, version, model, line, used=""):
    group, artifact = name.split(":")
    return (f"<dependency><groupId>{group}</groupId><!-- {used or model}, line {line} --><artifactId>{artifact}</artifactId>"
            f"<!-- {used or model}, line {line} --><version>{version}</version><!-- {model}, line {line} --></dependency>")


def rows(record):
    return {(p["name"], p["declared_in"]): (p.get("role"), p.get("version")) for p in record["packages"]}


def test_a_bom_whose_coordinates_are_properties_of_its_pom_keeps_site_role_and_version(tmp_path):
    """Maven interpolates a dependency before it imports it (`DefaultModelBuilder`): a property names the group, the
    artifact or the version as well as a literal does, and a property's value can name another."""
    record = read(tmp_path, {"pom.xml": pom("orders", "<properties>\n<platform.group>org.invented</platform.group>"
                                            "<platform.artifact>platform-bom</platform.artifact>\n<line>7.2</line>"
                                            "<platform.version>${line}.1</platform.version></properties>\n"
                                            + managed(entry("${platform.group}", "${platform.artifact}", "${platform.version}")))})
    assert rows(record) == {("org.invented:platform-bom", "pom.xml#L7"): ("bom", "7.2.1")}
    assert record["packages"][0]["expression"] == "${platform.group}:${platform.artifact}:${platform.version}"
    assert not [g for g in record["gaps"] if g["kind"] == "manifest_partial"]


def test_a_bom_this_pom_does_not_resolve_keeps_its_expression_and_invents_nothing(tmp_path):
    """A version that the pom does not define stays the expression. A group it does not define leaves no name: the import
    is a gap that quotes it, as the effective pom never shows one. An entry of type pom that is not imported, one of scope
    import that is no pom (Maven warns and takes it for a library) and a managed library are no BOM."""
    files = {"pom.xml": pom("orders", managed(
        entry("${platform.group}", "platform-bom", "${platform.version}"), entry("org.invented", "known-bom", "${known}"),
        entry("org.invented", "parts", "3", "<type>pom</type>"), entry("org.invented", "core", "4", ""),
        entry("org.invented", "jar", "6", "<scope>import</scope>")))}
    record = read(tmp_path / "files", files)
    others = {("org.invented:parts", "pom.xml#L6"): (None, "3"), ("org.invented:core", "pom.xml#L7"): (None, "4"),
              ("org.invented:jar", "pom.xml#L8"): (None, "6")}
    assert rows(record) == {("org.invented:known-bom", "pom.xml#L5"): ("bom", None), **others}
    assert [p["expression"] for p in record["packages"] if "expression" in p] == ["org.invented:known-bom:${known}"]
    [gap] = [g for g in record["gaps"] if g["kind"] == "manifest_partial"]
    assert (gap["path"], gap["cause"]) == ("pom.xml", "unresolved POM value")
    assert gap["detail"].endswith("does not define: line 4: ${platform.group}:platform-bom:${platform.version}.")
    # Maven gives the properties of the parents too: it names both BOMs, and the gap is answered.
    record = read(tmp_path / "model", files, effective(
        "orders", "/work", "<properties><platform.group>org.invented</platform.group><platform.version>7</platform.version>"
        "<known>2</known></properties><dependencyManagement><dependencies>"
        + library("org.invented:core", "4", "org.invented:platform-bom:7", 20) + "</dependencies></dependencyManagement>"))
    assert rows(record) == {("org.invented:platform-bom", "pom.xml#L4"): ("bom", "7"),
                            ("org.invented:known-bom", "pom.xml#L5"): ("bom", "2"), **others}
    assert not [g for g in record["gaps"] if g["kind"] == "manifest_partial"]


@pytest.mark.parametrize("prefix, group, version", [
    (prefix, *(("com.acme", "1") if prefix in ("project.", "pom.", "") else ("org.invented", "3")))
    for prefix in ("project.", "pom.", "", "project.parent.", "pom.parent.", "parent.")])
def test_a_bom_can_take_its_group_and_version_from_the_pom_or_its_parent(tmp_path, prefix, group, version):
    """Maven's model gives them under three prefixes (`AbstractStringBasedModelInterpolator.createValueSources`), for the
    pom and for the effective one, which keeps the parent."""
    parent = "<parent><groupId>org.invented</groupId><artifactId>platform-parent</artifactId><version>3</version></parent>"
    files = {"pom.xml": pom("orders", managed(entry(f"${{{prefix}groupId}}", "platform-bom", f"${{{prefix}version}}")), parent)}
    body = "<dependencyManagement><dependencies>" + library(
        "org.invented:core", "5", f"{group}:platform-bom:{version}", 20) + "</dependencies></dependencyManagement>"
    for answer, sources in ((None, 1), (effective("orders", "/work", body, parent), 2)):
        [bom] = [p for p in read(tmp_path / str(sources), files, answer)["packages"] if p["role"] == "bom"]
        assert (bom["name"], bom["version"], bom["declared_in"], len(bom["sources"])) == (
            f"{group}:platform-bom", version, "pom.xml#L4", sources)


def test_a_property_is_read_after_the_prefixed_coordinates_and_before_the_bare_ones(tmp_path):
    """Maven 3.10.0 gives these values to this pom: a property named `project.version` is never read, one named `version` is."""
    names = ("project.version", "pom.version", "version", "parent.version")
    versions = lambda own: {p["name"]: p["version"] for p in read(tmp_path / own, {"pom.xml": pom("orders", own + managed(  # noqa: E731
        *(entry("org.forms", name, f"${{{name}}}", "") for name in names)),
        "<parent><groupId>org.invented</groupId><artifactId>line</artifactId><version>3</version></parent>")})["packages"]
        if p["name"].startswith("org.forms:")}
    of = lambda *values: dict(zip((f"org.forms:{name}" for name in names), values))  # noqa: E731
    assert versions("") == of("1", "1", "1", "3")
    assert versions("<properties>" + "".join(f"<{name}>own</{name}>" for name in names) + "</properties>") == of("1", "1", "own", "own")


def test_a_bom_manages_versions_and_only_the_modules_that_ask_for_a_library_use_it(tmp_path):
    """One BOM that the parent imports with a version its own parent states, and one no module uses. Maven's effective
    pom says which release of each is in force, in the place each managed version comes from: it is the import's version.
    What a BOM manages is no package, and a library is one of each module that asks for it, at that module's pom."""
    shared = "org.invented:platform-bom:7.2.1"
    parts = (library("org.invented:core", "4.5", shared, 20) + library("org.invented:unused", "4.5", shared, 24)
             + library("org.other:alone", "9", "org.other:alone-bom:2", 12))
    body = ("<properties><platform.version>7.2.1</platform.version></properties>"
            f"<dependencyManagement><dependencies>{parts}</dependencies></dependencyManagement>")
    uses = lambda module: body + "<dependencies>" + library(  # noqa: E731
        "org.invented:core", "4.5", shared, 20, f"com.acme:{module}:1") + "</dependencies>"
    files = {"pom.xml": pom("shop", "<packaging>pom</packaging><modules><module>api</module><module>web</module></modules>\n"
                            + managed(entry("org.invented", "platform-bom", "${platform.version}"),
                                      entry("org.other", "alone-bom", "2"))),
             **{f"{module}/pom.xml": pom(module, "<dependencies>\n" + entry("org.invented", "core", "", "") + "</dependencies>")
                for module in ("api", "web")}}
    record = read(tmp_path, files, "<projects>" + effective(
        "shop", "/work", "<modules><module>api</module><module>web</module></modules>" + body)
        + effective("api", "/work/api", uses("api")) + effective("web", "/work/web", uses("web")) + "</projects>")
    assert rows(record) == {("org.invented:platform-bom", "pom.xml#L5"): ("bom", "7.2.1"),
                            ("org.other:alone-bom", "pom.xml#L6"): ("bom", "2"),
                            ("org.invented:core", "api/pom.xml#L4"): (None, None),
                            ("org.invented:core", "web/pom.xml#L4"): (None, None)}
    assert not [g for g in record["gaps"] if g["kind"] == "manifest_partial"]


@pytest.mark.parametrize("release, mark, own", [("1", "1", True), ("${project.version}", "${revision}", True), ("0.9", "0.9", False)],
                         ids=["the one of the sources", "a property", "a published one"])
def test_a_module_can_import_a_published_release_of_a_bom_of_the_project(tmp_path, release, mark, own):
    """The BOM of the project is a module, and what it manages is used from the line of its pom. Maven takes another
    release of it from a registry: that one is an external BOM, and the version it manages is not the one of the sources.
    A mark has the release as its pom writes it, before a property has its value (`ModelProblemUtils.toId`)."""
    files = {"pom.xml": pom("shop", "<packaging>pom</packaging><modules><module>shop-bom</module><module>api</module></modules>"),
             "shop-bom/pom.xml": pom("shop-bom", managed(entry("org.invented", "core", "4.5", ""))),
             "api/pom.xml": pom("api", managed(entry("com.acme", "shop-bom", release)) + "<dependencies>\n"
                                + entry("org.invented", "core", "", "") + "</dependencies>\n")}
    shown = ("org.invented:core", "4.5" if own else "4", f"com.acme:shop-bom:{mark}", 4)
    record = read(tmp_path, files, "<projects>" + effective("shop", "/work", "<modules><module>shop-bom</module>"
        "<module>api</module></modules>") + effective("shop-bom", "/work/shop-bom", "") + effective("api", "/work/api",
        f"<dependencyManagement><dependencies>{library(*shown)}</dependencies></dependencyManagement>"
        f"<dependencies>{library(*shown, 'com.acme:api:1')}</dependencies>") + "</projects>")
    bom, asked = ("com.acme:shop-bom", "api/pom.xml#L4"), ("org.invented:core", "api/pom.xml#L7")
    assert rows(record) == {("org.invented:core", "shop-bom/pom.xml#L4"): (None, "4.5"),
                            **({} if own else {bom: ("bom", "0.9"), asked: (None, None)})}
    assert {(p["name"], p["declared_in"]) for p in record["packages"] if LABEL in p["sources"]} == (
        {("org.invented:core", "shop-bom/pom.xml#L4")} if own else {bom, asked})


@pytest.mark.parametrize("release, own", [("1", True), ("[1,2)", True), ("0.9", False)],
                         ids=["the one of the sources", "a range", "a published one"])
def test_a_module_depends_on_another_only_at_the_release_of_its_sources(tmp_path, release, own):
    """Maven takes a dependency from the reactor at the release of that project, or for a range (`ProjectSorter`), and
    another release from a registry: that one is a package, and no edge to the module."""
    modules = "<modules><module>core</module><module>compat</module></modules>"
    files = {"pom.xml": pom("shop", f"<packaging>pom</packaging>{modules}"), "core/pom.xml": pom("core", ""),
             "compat/pom.xml": pom("compat", "<dependencies>\n" + entry("com.acme", "core", release, "") + "</dependencies>\n")}
    record = read(tmp_path, files, "<projects>" + effective("shop", "/work", modules) + effective("core", "/work/core", "")
                  + effective("compat", "/work/compat", "<dependencies>" + library(
                      "com.acme:core", release, "com.acme:compat:1", 4) + "</dependencies>") + "</projects>")
    assert {u["name"]: u["depends_on"] for u in record["units"]} == {
        "com.acme:shop": [], "com.acme:core": [], "com.acme:compat": ["com.acme:core"] if own else []}
    assert [(p["name"], p["version"], p["declared_in"], LABEL in p["sources"]) for p in record.get("packages", ())] == (
        [] if own else [("com.acme:core", "0.9", "compat/pom.xml#L4", True)])


def test_the_model_states_the_release_in_force_over_the_one_the_pom_writes(tmp_path):
    """An active profile gives the property another value, in the effective pom too: the release Maven imported stays and
    the one this pom writes is the conflict. Where the model shows only another release of the BOM (a `-D` of
    `.mvn/maven.config`, a BOM that another one imports), it does not say which the import took: the pom's stays."""
    files = {"pom.xml": pom("orders", "<properties><platform.version>7.2.1</platform.version></properties>\n"
                            + managed(entry("org.invented", "platform-bom", "${platform.version}")))}
    body = "<dependencyManagement><dependencies>" + library(
        "org.invented:core", "5", "org.invented:platform-bom:8.0", 20) + "</dependencies></dependencyManagement>"
    for value, version, conflicts, sources in (("8.0", "8.0", ["7.2.1"], 2), ("7.2.1", "7.2.1", [], 1)):
        [bom] = read(tmp_path / value, files, effective(
            "orders", "/work", f"<properties><platform.version>{value}</platform.version></properties>{body}"))["packages"]
        assert (bom["role"], bom["version"], bom["declared_in"]) == ("bom", version, "pom.xml#L5")
        assert [c["value"] for c in bom.get("conflicts", ())] == conflicts and len(bom["sources"]) == sources


@pytest.mark.parametrize("version, config, profile, proven", [
    ("${line}", {}, "", True),
    ("${line}", {"maven.config": "-T4\n-DskipTests=true\n"}, "", True),
    ("${line}", {"maven.config": "-Dline=2\n"}, "", False),
    ("${line}", {"maven.config": "--define\nline=2\n"}, "", False),
    ("1", {"maven.config": "-Dline=2\n"}, "", True),
    ("${line}", {}, "umbrella-bom", False),
    ("${line}", {}, "other-bom", True),
    ("${line}", {}, "${undefined}", False),
], ids=["nothing else", "another option", "-D", "--define", "a literal", "a profile", "another bom", "an unknown bom"])
def test_a_bom_without_a_mark_is_in_force_only_where_nothing_wins_over_the_pom(tmp_path, version, config, profile, proven):
    """A BOM that only imports others leaves no mark of its release in the effective pom. Maven reads a `-D` before the
    properties of the pom (`AbstractStringBasedModelInterpolator.createValueSources`) and the effective pom does not show
    it. An active profile replaces the import (`DefaultProfileInjector`), and which one is active is not shown either. The
    gap on the group, which only the parent defines, closes with the proof."""
    files = {"pom.xml": pom("orders", "<properties><line>1</line></properties>\n" + managed(
        entry("${platform.group}", "umbrella-bom", version)) + (profile and "<profiles><profile><id>next</id>\n" + managed(
            entry("org.invented", profile, "2")) + "</profile></profiles>\n")),
        **{f".mvn/{name}": text for name, text in config.items()}}
    record = read(tmp_path, files, effective(
        "orders", "/work", "<properties><line>1</line><platform.group>org.invented</platform.group></properties>"
        "<dependencyManagement><dependencies>" + library("org.invented:core", "4", "org.invented:parts-bom:2", 9)
        + "</dependencies></dependencyManagement>"))
    stated = [(p["version"], p["declared_in"]) for p in record.get("packages", ())
              if p["name"] == "org.invented:umbrella-bom" and LABEL in p["sources"]]
    assert stated == ([("1", "pom.xml#L5")] if proven else [])
    assert bool([g for g in record["gaps"] if g["kind"] == "manifest_partial"]) is not proven


def profiled(*entries, name="next"):
    return f"<profiles><profile><id>{name}</id>\n{managed(*entries)}</profile></profiles>\n"


def in_force(record):
    return {(p["version"], p["declared_in"]) for p in record.get("packages", ()) if LABEL in p["sources"]}


def shows(*releases):
    """Maven's effective pom of `orders` where the BOM `platform-bom` of each of `releases` manages a library."""
    return effective("orders", "/work", "<dependencyManagement><dependencies>" + "".join(
        library(f"org.invented:part-{release}", "5", f"org.invented:platform-bom:{release}", 20) for release in releases)
        + "</dependencies></dependencyManagement>")


# Maven's effective pom of `orders` where another BOM manages a library: `platform-bom` leaves no mark.
ANOTHER = effective("orders", "/work", "<dependencyManagement><dependencies>" + library(
    "org.invented:core", "4", "org.invented:parts-bom:2", 9) + "</dependencies></dependencyManagement>")


@pytest.mark.parametrize("version, profile, answer, named", [
    ("7.2.1", "", shows("8.0"), True),
    ("7.2.1", profiled(entry("org.invented", "other-bom", "8.0")), shows("8.0", "9.0"), True),
    ("7.2.1", "", shows("7.2.1", "8.0"), False),
    ("7.2.1", profiled(entry("org.invented", "platform-bom", "8.0")), shows("8.0"), False),
    ("7.2.1", "", ANOTHER, False),
    ("[7,8)", "", shows("7.2.1"), False),
    ("7.2.1", "", shows("${revision}"), False),
], ids=["another release", "two others", "in force beside another", "a profile in its place", "no mark", "a range", "a property"])
def test_a_bom_in_force_only_at_another_release_than_the_pom_writes_is_a_gap_that_names_it(tmp_path, version, profile, answer, named):
    """A `-D` of `.mvn/maven.config`, or a BOM that another one imports first, puts another release in force. The row keeps
    the one that the pom writes, which the model does not prove: the gap says which one Maven uses."""
    record = read(tmp_path, {"pom.xml": pom("orders", managed(entry("org.invented", "platform-bom", version)) + profile)}, answer)
    assert ("org.invented:platform-bom", "pom.xml#L4") in rows(record)
    gaps = [(g["path"], g["detail"]) for g in record["gaps"] if g["kind"] == "model_partial"]
    used = "8.0, 9.0" if profile else "8.0"
    assert gaps == ([("pom.xml", f"Maven takes the versions of org.invented:platform-bom from release {used}, not from 7.2.1, "
                                 "which this POM writes.")] if named else [])


@pytest.mark.parametrize("answer, proven", [
    (effective("orders", "/work", ""), set()), (ANOTHER, set()), (shows("8.0"), {("8.0", "pom.xml#L5")})],
    ids=["nothing managed", "another bom", "profile on"])
def test_a_bom_of_a_profile_is_in_force_only_when_maven_imports_it(tmp_path, answer, proven):
    record = read(tmp_path, {"pom.xml": pom("orders", profiled(entry("org.invented", "platform-bom", "8.0")))}, answer)
    assert rows(record) == {("org.invented:platform-bom", "pom.xml#L5"): ("bom", "8.0")}
    assert in_force(record) == proven


@pytest.mark.parametrize("answer, proven", [
    (None, set()), (shows("1"), {("1", "pom.xml#L4")}), (shows("2"), {("2", "pom.xml#L8")})],
    ids=["files", "profile off", "profile on"])
def test_the_bom_that_a_profile_puts_in_the_place_of_another_has_its_own_row(tmp_path, answer, proven):
    """An active profile replaces the import (`DefaultProfileInjector`): the pom writes two, each with its line and its
    release, and the effective pom shows which one Maven took. Neither release contradicts the other."""
    files = {"pom.xml": pom("orders", managed(entry("org.invented", "platform-bom", "1"))
                            + profiled(entry("org.invented", "platform-bom", "2")))}
    record = read(tmp_path, files, answer)
    assert rows(record) == {("org.invented:platform-bom", "pom.xml#L4"): ("bom", "1"),
                            ("org.invented:platform-bom", "pom.xml#L8"): ("bom", "2")}
    assert in_force(record) == proven and not [p for p in record["packages"] if "conflicts" in p or "expression" in p]


@pytest.mark.parametrize("answer, proven", [
    (shows("1", "2"), {("1", "pom.xml#L4"), ("2", "pom.xml#L5")}), (shows("1"), {("1", "pom.xml#L4")}), (ANOTHER, set())],
    ids=["both manage something", "the first manages all", "neither leaves a mark"])
def test_each_release_of_a_bom_that_a_pom_imports_twice_is_in_force_where_maven_shows_it(tmp_path, answer, proven):
    """Maven imports both, and the second manages what the first does not (`DefaultDependencyManagementImporter`). Without
    a mark nothing says which one decided a version."""
    record = read(tmp_path, {"pom.xml": pom("orders", managed(*(entry("org.invented", "platform-bom", v) for v in "12")))}, answer)
    assert rows(record) == {("org.invented:platform-bom", f"pom.xml#L{3 + int(v)}"): ("bom", v) for v in "12"}
    assert in_force(record) == proven


def test_a_pom_that_maven_reads_and_xml_does_not_is_unread_and_states_no_import(tmp_path):
    """Maven's parser knows the entities of HTML, which XML does not define: the model answers for a file that no reader opens."""
    files = {"pom.xml": pom("orders", "<name>caf&eacute;</name>" + managed(entry("org.invented", "platform-bom", "1")))}
    record = read(tmp_path, files, shows("1"))
    assert [(g["path"], g["cause"]) for g in record["gaps"] if g["kind"] == "manifest_unreadable"] == [("pom.xml", "ExpatError")]
    assert "packages" not in record and [u["name"] for u in record["units"]] == ["com.acme:orders"]


def test_a_bom_of_a_profile_whose_name_the_pom_does_not_define_is_a_gap_until_maven_imports_it(tmp_path):
    """The effective pom gives the property of a parent. With the profile off it is no import, and no row says its name."""
    files = {"pom.xml": pom("orders", managed(entry("org.invented", "other-bom", "1"))
                            + profiled(entry("${platform.group}", "platform-bom", "2")))}
    group = "<properties><platform.group>org.invented</platform.group></properties>"
    for answer, open_ in ((None, True), (shows("3"), True), (shows("2"), False)):
        record = read(tmp_path / str((answer or "")[-400:].__hash__()), files, answer and answer.replace("<dependencyM", f"{group}<dependencyM", 1))
        gaps = [g["detail"] for g in record["gaps"] if g["kind"] == "manifest_partial"]
        assert [g.split("define: ")[1] for g in gaps] == ["line 8: ${platform.group}:platform-bom:2."] * open_
        assert ("org.invented:platform-bom" in {p["name"] for p in record["packages"]}) is not open_


@pytest.mark.parametrize("text, properties, value", [
    ("${a}", {"a": "${b}.1", "b": "2"}, "2.1"), ("${a}", {"a": "${b}", "b": "${a}"}, None), ("${a}-${c}", {"a": "1"}, None),
    ("x" * TEXT_LIMIT, {}, "x" * TEXT_LIMIT), ("x" * (TEXT_LIMIT + 1), {}, None),
    ("${a}", {"a": "x" * TEXT_LIMIT}, "x" * TEXT_LIMIT), ("${a}", {"a": "x" * (TEXT_LIMIT + 1)}, None),
    ("${a}${a}", {"a": "x" * TEXT_LIMIT}, None), ("", {}, None), (None, {}, None)])
def test_a_text_of_a_pom_has_its_whole_value_or_none(text, properties, value):
    assert pom_value(text, properties) == value


def test_a_long_property_is_not_written_out_for_each_time_a_text_names_it():
    tracemalloc.start()
    try:
        assert pom_value("${a}" * 200, {"a": "x" * 100_000}) is None
        assert tracemalloc.get_traced_memory()[1] < 1_000_000  # twenty times less than the text it would be
    finally:
        tracemalloc.stop()


def test_the_text_of_a_pom_has_a_bound_in_a_row_and_in_a_gap(tmp_path):
    """The one of a value (`build_units.pom_value`): the file decides neither the size of a row nor that of a gap."""
    long = "${" + "x" * 5000 + "}"
    record = read(tmp_path, {"pom.xml": pom("orders", f"<properties><java.version>{long}</java.version></properties>"
                                            + managed(entry("org.invented", "platform-bom", long),
                                                      entry(long, "other-bom", "1"), entry(long, "third-bom", "1")))})
    [bom] = record["packages"]
    assert (bom["name"], len(bom["expression"]), "version" in bom) == ("org.invented:platform-bom", TEXT_LIMIT, False)
    for kind in ("manifest_partial", "toolchain_undeclared"):
        [gap] = [g for g in record["gaps"] if g["kind"] == kind]
        assert TEXT_LIMIT < len(gap["detail"]) < TEXT_LIMIT + 200


@pytest.mark.parametrize("modelled", [False, True], ids=["files", "with the model"])
def test_a_bom_a_parent_and_a_dependency_of_one_name_are_three_declarations(tmp_path, modelled):
    """Each keeps its role and its line. Maven takes an import out of `dependencyManagement` before it gives a dependency
    the managed version (`DefaultModelBuilder`): the dependency does not get the release of the import."""
    files = {"pom.xml": pom("orders", managed(entry("org.invented", "platform", "7")) + "<dependencies>\n"
                            + entry("org.invented", "platform", "", "<type>pom</type>") + "</dependencies>\n",
                            "<parent><groupId>org.invented</groupId><artifactId>platform</artifactId><version>6</version></parent>")}
    shown = library("org.invented:platform", "8", "org.invented:platform:7", 20)
    record = read(tmp_path, files, modelled and effective(
        "orders", "/work", f"<dependencyManagement><dependencies>{shown}</dependencies></dependencyManagement>"
        f"<dependencies>{shown}</dependencies>"))
    assert rows(record) == {("org.invented:platform", "pom.xml#L1"): ("parent", "6"),
                            ("org.invented:platform", "pom.xml#L4"): ("bom", "7"),
                            ("org.invented:platform", "pom.xml#L7"): (None, None)}
    assert not [p for p in record["packages"] if "conflicts" in p]
    assert {p["declared_in"] for p in record["packages"] if LABEL in p["sources"]} == (
        {"pom.xml#L4", "pom.xml#L7"} if modelled else set())


def test_a_managed_library_of_the_name_of_a_dependency_still_gives_it_its_version(tmp_path):
    """Of type pom and not imported, it is managed as any other: one declaration, at the dependency's line."""
    record = read(tmp_path, {"pom.xml": pom("orders", managed(entry("org.invented", "parts", "3", "<type>pom</type>"))
                                            + "<dependencies>\n" + entry("org.invented", "parts", "", "<type>pom</type>") + "</dependencies>\n")})
    assert rows(record) == {("org.invented:parts", "pom.xml#L7"): (None, "3")}


def test_a_library_that_a_profile_manages_is_no_declaration_and_gives_no_version(tmp_path):
    """The file does not say whether the profile is active: of what it manages, only a BOM is read."""
    record = read(tmp_path, {"pom.xml": pom("orders", "<dependencies>\n" + entry("org.invented", "parts", "", "")
                                            + "</dependencies>\n" + profiled(entry("org.invented", "parts", "3", ""),
                                                                             entry("org.invented", "core", "4", "")))})
    assert rows(record) == {("org.invented:parts", "pom.xml#L4"): (None, None)}


def test_an_extension_of_the_build_is_a_package_as_a_plugin_is(tmp_path):
    """Maven resolves the artifacts of `build/extensions` and loads them in the build (`Build.getExtensions`). The
    `extensions` of a plugin is a flag, no artifact."""
    record = read(tmp_path, {"pom.xml": pom("orders", "<properties><os.extension>1.7</os.extension></properties>\n"
                                            "<build><extensions><extension><groupId>org.invented</groupId>\n"
                                            "<artifactId>os-extension</artifactId><version>${os.extension}</version></extension></extensions>\n"
                                            "<plugins><plugin><groupId>org.invented</groupId><artifactId>flagged-plugin</artifactId>"
                                            "<version>2</version><extensions>true</extensions></plugin></plugins></build>")})
    assert rows(record) == {("org.invented:os-extension", "pom.xml#L5"): (None, "1.7"),
                            ("org.invented:flagged-plugin", "pom.xml#L6"): (None, "2")}
