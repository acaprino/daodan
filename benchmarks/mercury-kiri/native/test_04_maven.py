"""The BOMs that a Maven build imports, as Maven itself resolves them in Daodan's container, beside the pre-map's rows.

The help plugin's effective pom leaves an import out and says which model wrote each value, so what is kept of a module is
the profiles Maven activated, the value of the properties its imports name, how many versions each model manages there, and
the libraries the module asks for, each with its version and the model that gives it. No text of the project, command or
address is kept. A real project comes from its `source.json`, and `IMPORTS` holds what its poms write. `RULES` is a reactor
with invented names that holds each rule of Maven's model once. What must come out is written before the run, from the poms.

Without `SMOKE` only the reduction runs, on a made-up answer. `windows-containers.yml` sets the variable:

    python -B -m pytest benchmarks/mercury-kiri/native/test_04_maven.py -q
"""
from __future__ import annotations

from collections import Counter
from functools import partial
import json
import os
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import pytest

REPO = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(REPO), str(REPO / "tests")]
from daodan.core import build_units, container, container_runner, egress, premap, snapshot, stack_analyser, stack_recognition  # noqa: E402
from daodan.core.premap import jvm_files, maven, stack_packages  # noqa: E402

SMOKE = "DAODAN_BUILD_TOOLS_SMOKE"
# What the poms of each case write at the commit of its `source.json`, read by hand: the line of the import's artifactId, the
# BOM and the value of the property that its version names, in the same pom or in a parent's. Neither project has a
# `.mvn/maven.config`, and no profile of theirs imports a BOM or sets one of those properties.
QUARKUS = "io.quarkus.platform:quarkus-bom"
SPRING_CLOUD = "org.springframework.cloud:spring-cloud-dependencies"
IMPORTS = {
    "quarkus-super-heroes": {
        "docs/pom.xml#L26": (QUARKUS, "3.40.1"),
        "event-statistics/pom.xml#L31": (QUARKUS, "3.40.1.2"),
        "grpc-locations/pom.xml#L32": (QUARKUS, "3.40.1.2"),
        "rest-fights/pom.xml#L36": (QUARKUS, "3.40.1"),
        "rest-heroes/pom.xml#L33": (QUARKUS, "3.40.1"),
        "rest-narration/pom.xml#L34": (QUARKUS, "3.40.1"),
        "rest-narration/pom.xml#L41": ("io.quarkiverse.langchain4j:quarkus-langchain4j-bom", "1.14.2"),
        "rest-villains/pom.xml#L33": (QUARKUS, "3.40.1"),
        "ui-super-heroes/pom.xml#L32": (QUARKUS, "3.40.1")},
    "spring-boot-admin": {
        "spring-boot-admin-build/pom.xml#L40": ("org.springframework.boot:spring-boot-dependencies", "4.1.2"),
        "spring-boot-admin-build/pom.xml#L47": (SPRING_CLOUD, "2025.1.5"),
        "spring-boot-admin-server-mcp/pom.xml#L38": ("org.springframework.ai:spring-ai-bom", "2.1.0"),
        "spring-boot-admin-samples/spring-boot-admin-sample-mcp/pom.xml#L38": ("org.springframework.ai:spring-ai-bom", "2.1.0")}}
# The only BOMs whose release Maven's effective pom may not show, each with the reason.
UNMARKED = {SPRING_CLOUD: "each entry of its dependencyManagement imports another BOM, and Maven shows what those manage"}
PROFILES = "org.apache.maven.plugins:maven-help-plugin:3.5.1:active-profiles"
NS = maven.NS
MANAGED = f"{NS}dependencyManagement/{NS}dependencies/{NS}dependency"
SHOP = "com.example.shop"
IMPORT = "<type>pom</type><scope>import</scope>"


def pom(artifact: str, *lines: str, parent: bool = True) -> str:
    """One element a line, so that a row's line says which element it is."""
    own = f"<groupId>{SHOP}</groupId><version>1.0.0</version>"
    return "\n".join(('<project xmlns="http://maven.apache.org/POM/4.0.0"><modelVersion>4.0.0</modelVersion>',
                      f"<parent><groupId>{SHOP}</groupId><artifactId>shop</artifactId><version>1.0.0</version></parent>"
                      if parent else own, f"<artifactId>{artifact}</artifactId>", *lines, "</project>", ""))


def entry(name: str, version: str = "", more: str = "") -> str:
    group, artifact = name.split(":")
    return (f"<dependency><groupId>{group}</groupId><artifactId>{artifact}</artifactId>"
            f"{version and f'<version>{version}</version>'}{more}</dependency>")


def managed(*entries: str) -> tuple[str, ...]:
    return ("<dependencyManagement><dependencies>", *entries, "</dependencies></dependencyManagement>")


def uses(*names: str) -> tuple[str, ...]:
    return ("<dependencies>", *(entry(name) for name in names), "</dependencies>")


def bom(artifact: str, *entries: str) -> str:
    return pom(artifact, "<packaging>pom</packaging>", *managed(*entries), parent=False)


MODULES = ("first-bom", "second-bom", "prices", "orders", "stock", "catalog", "later")
RULES = {
    # one BOM for two modules, its coordinates in properties of the pom that imports it
    "pom.xml": pom("shop", "<packaging>pom</packaging>", "<properties><test.group>org.junit</test.group>",
                   "<test.line>5.10</test.line><test.version>${test.line}.2</test.version></properties>",
                   f"<modules>{''.join(f'<module>{name}</module>' for name in MODULES)}</modules>",
                   *managed(entry("${test.group}:junit-bom", "${test.version}", IMPORT)), parent=False),
    "prices/pom.xml": pom("prices", *uses("org.junit.jupiter:junit-jupiter-api")),
    "orders/pom.xml": pom("orders", *uses("org.junit.jupiter:junit-jupiter-api")),
    # a BOM that no module uses a library of
    "stock/pom.xml": pom("stock", *managed(entry("com.fasterxml.jackson:jackson-bom", "2.17.1", IMPORT))),
    # two BOMs of the project that manage one library: the first import wins
    "first-bom/pom.xml": bom("first-bom", entry("org.slf4j:slf4j-api", "2.0.13")),
    "second-bom/pom.xml": bom("second-bom", entry("org.slf4j:slf4j-api", "1.7.36"), entry("org.slf4j:slf4j-simple", "1.7.36")),
    "catalog/pom.xml": pom("catalog", *managed(entry(f"{SHOP}:first-bom", "1.0.0", IMPORT),
                                               entry(f"{SHOP}:second-bom", "1.0.0", IMPORT)),
                           *uses("org.slf4j:slf4j-api", "org.slf4j:slf4j-simple")),
    # a profile that is active by default, and one that nothing activates
    "later/pom.xml": pom("later", "<profiles><profile><id>now</id><activation><activeByDefault>true</activeByDefault></activation>",
                         *managed(entry("org.mockito:mockito-bom", "5.12.0", IMPORT)), "</profile><profile><id>next</id>",
                         *managed(entry("org.testcontainers:testcontainers-bom", "1.19.8", IMPORT)), "</profile></profiles>"),
}
JUPITER = ["org.junit.jupiter:junit-jupiter-api", "5.10.2", "org.junit:junit-bom:5.10.2"]
# a version on the command line that the pom does not write, and a BOM whose version no pom defines: Maven refuses the build
OVERRIDE = {"pom.xml": pom("till", "<properties><test.version>5.10.2</test.version></properties>",
                           *managed(entry("org.junit:junit-bom", "${test.version}", IMPORT)),
                           *uses("org.junit.jupiter:junit-jupiter-api"), parent=False),
            ".mvn/maven.config": "-Dtest.version=5.9.3\n"}
# the same on a BOM that leaves no mark: the release of a BOM it imports says which one Maven took
UMBRELLA = {"pom.xml": pom("till", "<properties><cloud.version>2025.1.0</cloud.version></properties>",
                           *managed(entry(SPRING_CLOUD, "${cloud.version}", IMPORT)), parent=False),
            ".mvn/maven.config": "-Dcloud.version=2025.1.3\n"}
UNRESOLVED = {"pom.xml": pom("till", *managed(entry("org.junit:junit-bom", "${test.version}", IMPORT)), parent=False)}


def reduce(record: dict, text: str, profiles: str = "", versions: str = "") -> dict:
    """What `text`, the effective poms, and `profiles`, the plugin's `active-profiles`, say of each module, by its pom."""
    boms = [{key: row[key] for key in ("name", "version", "declared_in", "expression", "sources", "conflicts") if key in row}
            for row in record.get("packages", ()) if row.get("role") == "bom"]
    named = {name for row in boms for name in build_units._POM_EXPRESSION.findall(row.get("expression", ""))}
    active = {}
    for part in profiles.split("Active Profiles for Project '")[1:]:  # the plugin's own text, no grammar
        head, _, rest = part.partition("':")
        group, artifact, *_ = head.split(":")
        active[f"{group}:{artifact}"] = [line.strip()[2:] for line in rest.splitlines() if line.strip().startswith("- ")]
    modules = {}
    if "<project" in text:
        tree = ET.fromstring(text[text.index("<"):], ET.XMLParser(target=ET.TreeBuilder(insert_comments=True)))
        manifests = {unit["name"]: unit["manifest"] for unit in record["units"] if unit["kind"] == "maven-module"}
        for project in [tree] if tree.tag == f"{NS}project" else tree.findall(f"{NS}project"):
            ident = maven.model_id(project)
            name = ident.rpartition(":")[0]
            used = []
            for node in project.iterfind(f"{NS}dependencies/{NS}dependency"):
                model = maven._location(node, "version")[0]
                used.append([f"{maven._text(node, f'{NS}groupId')}:{maven._text(node, f'{NS}artifactId')}",
                             maven._text(node, f"{NS}version"), None if model == ident else model])
            modules[manifests.get(name, name)] = {
                "name": name, "profiles": active.get(name),
                "properties": {key: value for key in sorted(named) if (value := maven._text(project, f"{NS}properties/{NS}{key}"))},
                "managed": dict(Counter(maven._location(node, "version")[0] or "?" for node in project.iterfind(MANAGED))),
                "used": sorted(used, key=str)}
    gaps = Counter(f"{gap['kind']} {gap.get('path')}" for gap in record["gaps"]
                   if gap.get("source", "").partition("@")[0] in (jvm_files.NAME, maven.NAME))
    return {"analyzer": stack_analyser.VERSION, "kiri": container.KIRI_VERSION,
            "versions": [line.strip() for line in versions.splitlines() if line.startswith(("Apache Maven ", "Java version: "))],
            "sources": {row["source"]: row["state"] for row in record["sources"]},
            "boms": sorted(boms, key=lambda row: (row["declared_in"], row["name"])), "gaps": dict(gaps), "modules": modules}


def measure(project: Path, work: Path, runner=None) -> tuple[dict, dict]:
    """Steps 3 and 4 for Maven on `project`, every public host the build asks for allowed once for this analysis, and the
    reduced answer of Maven. `runner` stands for the container in the test of the reduction."""
    manifest = work / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    run, seen = runner or container_runner.runner(manifest), []

    def observe(commands, toolchains=(), refused=()):
        results = run(commands, toolchains=toolchains, refused=refused)
        seen.append((commands, toolchains, results))
        return results

    with egress.analysis(str(project.resolve()), allow_all_hosts=True):
        stack_recognition.ensure(manifest)
        record = premap.write(manifest, sources=(jvm_files, maven, stack_packages), runner=observe)
        assert seen, record["gaps"]  # no container, or a host refused before the run
        [(commands, toolchains, results)] = seen
        asked = [{**command, "argv": argv} for command in commands
                 for argv in (["sh", "-c", maven.SCRIPT.replace(maven.HELP, PROFILES)], ["mvn", "-B", "-version"])]
        try:
            more = [result["stdout"] or "" for result in run(asked, toolchains=toolchains, refused=())]
        except container.Gap as gap:  # the effective pom is there all the same: the log keeps it, and says what is missing
            more = []
            record["gaps"].append({"kind": "profiles_not_read", "path": gap.cause, "source": maven.NAME})
    [result] = results  # one reactor: every case has its pom at the root
    return record, reduce(record, (result["stdout"] or "") if result["returncode"] == 0 else "", *more)


def write(project: Path, files: dict[str, str]) -> Path:
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8", newline="\n")
    return project


def line(files: dict[str, str], rel: str, artifact: str) -> str:
    return f"{rel}#L{next(n for n, text in enumerate(files[rel].splitlines(), 1) if f'<artifactId>{artifact}<' in text)}"


def keep(tmp_path: Path, name: str, data: dict) -> None:
    (tmp_path / f"{name}.log").write_text(json.dumps(data, indent=1, sort_keys=True), encoding="utf-8")


real = pytest.mark.skipif(os.environ.get(SMOKE) != "1", reason=f"set {SMOKE}=1 to run Maven in a real container")


def proven(data: dict, expected: dict[str, tuple[str, str]]) -> None:
    """Maven states each import of `expected` (its line -> the BOM and the release) and no other, with no other value, and
    its effective pom marks every managed version: with that release of the BOM, but for the BOMs of `UNMARKED`."""
    assert {row["declared_in"]: (row["name"], row.get("version")) for row in data["boms"]
            if any(source.startswith(f"{maven.NAME}@") for source in row["sources"])} == expected, data["gaps"]
    assert not [row for row in data["boms"] if "conflicts" in row]
    assert not {rel: module["managed"]["?"] for rel, module in data["modules"].items() if "?" in module["managed"]}
    silent = {name for place, (name, version) in expected.items()
              if f"{name}:{version}" not in data["modules"][place.partition("#")[0]]["managed"]}
    assert silent == {name for name, _ in expected.values()} & set(UNMARKED)


@real
@pytest.mark.parametrize("case", IMPORTS)
def test_effective_pom(tmp_path, case):
    """Each import that the poms of the reactor write is a row that Maven states, at its line and with its release."""
    from real_build_tools import checkout_source
    project = tmp_path / "project"
    checkout_source(project, json.loads((REPO / "examples" / case / "source.json").read_text(encoding="utf-8")))
    _, data = measure(project, tmp_path / "map")
    keep(tmp_path, case, data)
    proven(data, IMPORTS[case])


def rules(record: dict, data: dict) -> None:
    proven(data, {line(RULES, "pom.xml", "junit-bom"): ("org.junit:junit-bom", "5.10.2"),
                  line(RULES, "stock/pom.xml", "jackson-bom"): ("com.fasterxml.jackson:jackson-bom", "2.17.1"),
                  line(RULES, "later/pom.xml", "mockito-bom"): ("org.mockito:mockito-bom", "5.12.0")})
    [shared] = [row for row in data["boms"] if row["name"] == "org.junit:junit-bom"]
    assert shared["expression"] == "${test.group}:junit-bom:${test.version}"
    used = {rel: module["used"] for rel, module in data["modules"].items() if module["used"]}
    assert used == {"prices/pom.xml": [JUPITER], "orders/pom.xml": [JUPITER],
                    "catalog/pom.xml": [["org.slf4j:slf4j-api", "2.0.13", f"{SHOP}:first-bom:1.0.0"],
                                        ["org.slf4j:slf4j-simple", "1.7.36", f"{SHOP}:second-bom:1.0.0"]]}
    assert [profile.partition(" ")[0] for profile in data["modules"]["later/pom.xml"]["profiles"]] == ["now"]
    # what a BOM manages is no package: the only libraries are those a module asks for
    own = {unit["name"] for unit in record["units"]}
    assert {row["name"] for row in record["packages"] if row.get("role") != "bom"} - own == {
        "org.junit.jupiter:junit-jupiter-api", "org.slf4j:slf4j-api", "org.slf4j:slf4j-simple"}


@real
def test_rules_of_the_model(tmp_path):
    record, data = measure(write(tmp_path / "project", RULES), tmp_path / "map")
    keep(tmp_path, "rules", data)
    rules(record, data)


@real
@pytest.mark.parametrize(("name", "files", "version", "taken"), [
    ("override", OVERRIDE, "5.10.2", "org.junit:junit-bom:5.9.3"),
    ("umbrella", UMBRELLA, "2025.1.0", "org.springframework.cloud:spring-cloud-commons-dependencies:5.0.3"),
    ("unresolved", UNRESOLVED, None, None)], ids=["override", "umbrella", "unresolved"])
def test_a_version_the_pom_does_not_decide(tmp_path, name, files, version, taken):
    """A `-D` wins over the property of the pom: Maven takes the other release (`taken`) and states no import, so the row
    keeps what the pom writes. A property nobody defines stops Maven: the row keeps the expression and has no version."""
    _, data = measure(write(tmp_path / "project", files), tmp_path / "map")
    keep(tmp_path, name, data)
    [row] = data["boms"]
    assert row["declared_in"] == line(files, "pom.xml", row["name"].partition(":")[2]) and row["expression"].startswith(f"{row['name']}:${{")
    assert not any(source.startswith(f"{maven.NAME}@") for source in row["sources"])
    assert row.get("version") == version
    if taken:
        assert data["modules"]["pom.xml"]["managed"].get(taken), data["modules"]
    else:
        assert data["gaps"].get("model_failed ."), data["gaps"]


def test_the_reduction_of_a_made_up_answer(tmp_path, monkeypatch):
    """The effective poms of `RULES` as the help plugin writes them, without a container: the log holds what the assertions
    of the real run read, and these values pass. They no longer pass when Maven's model states no import, when a managed
    version has no mark, as with a BOM that a build extension read first, or when only other models have one."""
    def library(name, version, model, user=""):
        group, artifact = name.split(":")
        return (f"<dependency><groupId>{group}</groupId><!-- {user or model}, line 9 --><artifactId>{artifact}</artifactId>"
                f"<!-- {user or model}, line 9 --><version>{version}</version><!-- {model}, line 9 --></dependency>")
    junit = library(*JUPITER) + library("org.junit.platform:junit-platform-engine", "1.10.2", JUPITER[2])
    first, second = f"{SHOP}:first-bom:1.0.0", f"{SHOP}:second-bom:1.0.0"
    slf4j = library("org.slf4j:slf4j-api", "2.0.13", first) + library("org.slf4j:slf4j-simple", "1.7.36", second)
    given = {"shop": (junit, ""), "prices": (junit, library(*JUPITER, f"{SHOP}:prices:1.0.0")),
             "orders": (junit, library(*JUPITER, f"{SHOP}:orders:1.0.0")),
             "stock": (junit + library("com.fasterxml.jackson.core:jackson-core", "2.17.1", "com.fasterxml.jackson:jackson-bom:2.17.1"), ""),
             "first-bom": (library("org.slf4j:slf4j-api", "2.0.13", first), ""), "second-bom": (slf4j, ""),
             "catalog": (slf4j + junit, slf4j), "later": (library("org.mockito:mockito-core", "5.12.0", "org.mockito:mockito-bom:5.12.0"), "")}
    answer = "<projects>" + "".join(
        f'<project xmlns="http://maven.apache.org/POM/4.0.0"><groupId>{SHOP}</groupId><artifactId>{name}</artifactId>'
        "<version>1.0.0</version><properties><test.group>org.junit</test.group><test.version>5.10.2</test.version></properties>"
        f"<dependencyManagement><dependencies>{versions}</dependencies></dependencyManagement><dependencies>{used}</dependencies>"
        f"<build><directory>/work/{'' if name == 'shop' else f'{name}/'}target</directory></build></project>"
        for name, (versions, used) in given.items()) + "</projects>"
    profiles = "\n".join(f"Active Profiles for Project '{SHOP}:{name}:jar:1.0.0':\n\n" + (
        "The following profiles are active:\n\n - now (source: pom)\n" if name == "later" else "There are no active profiles.\n")
        for name in given)

    def container_stub(commands, toolchains=(), refused=(), answer=answer):
        texts = {maven.SCRIPT: answer, "-version": "Apache Maven 3.10.0 (abc)\nMaven home: /secret\nJava version: 21.0.4, vendor: x\n"}
        return [{"returncode": 0, "stdout": texts.get(command["argv"][-1], profiles), "stderr": "", "root": "/work", "memory": None}
                for command in commands]
    monkeypatch.setattr(stack_recognition, "ensure", lambda manifest: None)
    monkeypatch.setattr(egress, "shared_cache_dir", lambda: tmp_path / "shared")
    record, data = measure(write(tmp_path / "project", RULES), tmp_path / "map", container_stub)
    keep(tmp_path, "sample", data)
    rules(record, data)
    assert data["modules"]["stock/pom.xml"]["managed"] == {"org.junit:junit-bom:5.10.2": 2, "com.fasterxml.jackson:jackson-bom:2.17.1": 1}
    assert data["modules"]["pom.xml"]["properties"] == {"test.group": "org.junit", "test.version": "5.10.2"}
    assert data["versions"] == ["Apache Maven 3.10.0 (abc)", "Java version: 21.0.4, vendor: x"]
    assert "/secret" not in (tmp_path / "sample.log").read_text(encoding="utf-8")

    jackson = "com.fasterxml.jackson:jackson-bom:2.17.1"
    for name, text, imported in (("model", answer, lambda *_: ([], False)), ("marks", answer.replace(f"<!-- {jackson}, line 9 -->", ""), None),
                                 ("others", answer.replace(jackson, "com.fasterxml.jackson:parts-bom:2.17.1"), None)):
        with monkeypatch.context() as broken, pytest.raises(AssertionError):
            if imported:
                broken.setattr(jvm_files, "imported", imported)
            rules(*measure(tmp_path / "project", tmp_path / name, partial(container_stub, answer=text)))
