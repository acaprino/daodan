"""The BOMs that a Maven build imports, as Maven itself resolves them in Daodan's container, beside the pre-map's rows.

The help plugin's effective pom leaves an import out and says which model wrote each value, so what is kept of a module is
the profiles Maven activated, the value of the properties its imports name, how many versions each model manages there, and
the libraries the module asks for, each with its version and the model that gives it. No text of the project, command or
address is kept. A real project comes from its `source.json`. `RULES` is a reactor with invented names that holds each rule
of Maven's model once, with what must come out written before the run.

Without `SMOKE` only the reduction runs, on a made-up answer. `windows-containers.yml` sets the variable:

    python -B -m pytest benchmarks/mercury-kiri/native/test_04_maven.py -q
"""
from __future__ import annotations

from collections import Counter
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
CASES = ("quarkus-super-heroes", "spring-boot-admin")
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


@real
@pytest.mark.parametrize("case", CASES)
def test_effective_pom(tmp_path, case):
    """Each import that a pom of the reactor writes outside a profile is a row at that pom, or a module of the project, and
    its version is a release that Maven's effective pom shows for that BOM, where it shows one."""
    from real_build_tools import checkout_source
    project = tmp_path / "project"
    checkout_source(project, json.loads((REPO / "examples" / case / "source.json").read_text(encoding="utf-8")))
    record, data = measure(project, tmp_path / "map")
    units = {(unit.get("name") or "").rpartition(":")[2] for unit in record["units"]}
    data["written"] = {}
    for rel in data["modules"]:
        root = ET.parse(project / rel).getroot()
        imports = [node for node in root.iterfind(MANAGED) if (node.findtext(f"{NS}type") or "").strip() == "pom"
                   and (node.findtext(f"{NS}scope") or "").strip() == "import"]
        if imports:
            data["written"][rel] = [(node.findtext(f"{NS}artifactId") or "").strip() for node in imports]
    keep(tmp_path, case, data)
    assert data["modules"], data["gaps"]
    for rel, artifacts in data["written"].items():
        stated = {(row.get("expression") or row["name"]).split(":")[1] for row in data["boms"]
                  if row["declared_in"].startswith(f"{rel}#L")}
        assert set(artifacts) - units <= stated, rel
    for row in data["boms"]:
        shown = {model.rpartition(":")[2] for model in data["modules"].get(row["declared_in"].partition("#")[0], {}).get("managed", ())
                 if model.rpartition(":")[0] == row["name"]}
        assert not shown or row["version"] in shown, (row, shown)


def rules(record: dict, data: dict) -> None:
    from_maven = {row["name"]: (row["declared_in"], row["version"]) for row in data["boms"]
                  if any(source.startswith(f"{maven.NAME}@") for source in row["sources"])}
    assert from_maven == {"org.junit:junit-bom": (line(RULES, "pom.xml", "junit-bom"), "5.10.2"),
                          "com.fasterxml.jackson:jackson-bom": (line(RULES, "stock/pom.xml", "jackson-bom"), "2.17.1"),
                          "org.mockito:mockito-bom": (line(RULES, "later/pom.xml", "mockito-bom"), "5.12.0")}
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
@pytest.mark.parametrize(("name", "files"), [("override", OVERRIDE), ("unresolved", UNRESOLVED)], ids=["override", "unresolved"])
def test_a_version_the_pom_does_not_decide(tmp_path, name, files):
    """A `-D` wins over the property of the pom: the model shows the other release and states no import, so the row keeps
    what the pom writes. A property nobody defines stops Maven: the row keeps the expression and has no version."""
    record, data = measure(write(tmp_path / "project", files), tmp_path / "map")
    keep(tmp_path, name, data)
    [row] = data["boms"]
    assert row["declared_in"] == line(files, "pom.xml", "junit-bom") and row["expression"] == "org.junit:junit-bom:${test.version}"
    assert not any(source.startswith(f"{maven.NAME}@") for source in row["sources"])
    if name == "override":
        assert row["version"] == "5.10.2" and data["modules"]["pom.xml"]["managed"].get("org.junit:junit-bom:5.9.3"), data["modules"]
    else:
        assert "version" not in row and data["gaps"].get("model_failed ."), data["gaps"]


def test_the_reduction_of_a_made_up_answer(tmp_path, monkeypatch):
    """The effective poms of `RULES` as the help plugin writes them, without a container: the log holds what the assertions
    of the real run read, and `rules` is a check that these values pass."""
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

    def container_stub(commands, toolchains=(), refused=()):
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
