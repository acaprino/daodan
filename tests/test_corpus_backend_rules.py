"""Package declarations behind stack labels in the benchmark corpus and in Daodan itself."""

import json
import sys
from pathlib import Path

import pytest

CORE = Path(__file__).resolve().parents[1] / "daodan/core"
from daodan.core import premap  # noqa: E402
from daodan.core import service_registry  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core import technologies  # noqa: E402
from daodan.core.pipeline import Context, FindModules, RecognizeStack, events  # noqa: E402
from model_answers import answered  # noqa: E402
from test_codebase_map_stack_recognition import declared, package_signs, recognized  # noqa: E402


@pytest.fixture(scope="module")
def entries():
    return service_registry.load()["entries"]


DECLARED = [
    # fixtures/jvm-spring-boot-managed/build.gradle.kts lines 21 and 25.
    ("maven", "org.springframework.boot:spring-boot-starter-web", {"spring-boot": "framework"}),
    ("maven", "org.springframework.boot:spring-boot-starter-test", {"spring-boot": "framework", "mockito": "tool"}),
    # Up to Spring Boot 2.1 the starter brings JUnit 4, from 2.2 JUnit Jupiter: its pom.xml at the tags v2.1.18.RELEASE and
    # v2.2.0.RELEASE of spring-projects/spring-boot.
    ("maven", "org.springframework.boot:spring-boot-starter-test:2.2.0.RELEASE", {"junit-jupiter": "tool"}),
    ("maven", "org.springframework.boot:spring-boot-starter-data-jpa", {"spring-boot": "framework", "hibernate": "library"}),
    ("maven", "org.springframework.boot:org.springframework.boot.gradle.plugin", {"spring-boot": "framework"}),
    # quarkusio/quarkus-super-heroes@f2404b0510d0 rest-heroes/pom.xml lines 64 and 110.
    ("maven", "io.quarkus:quarkus-hibernate-reactive-panache",
     {"quarkus": "framework", "hibernate-reactive": "library", "panache": "library"}),
    ("maven", "io.quarkus:quarkus-rest-qute",
     {"quarkus": "framework", "quarkus-rest": "framework", "qute": "library"}),
    ("maven", "tech.jhipster:jhipster-framework", {"jhipster": "tool"}),
    # wger-project/wger@d4cc7d7769e6 pyproject.toml lines 31 and 48.
    ("pypi", "celery", {"celery": "framework"}),
    ("pypi", "djangorestframework", {"django-rest-framework": "framework"}),
    # Daodan's pyproject.toml declares both the parser API and the language pack.
    ("pypi", "tree-sitter", {"tree-sitter": "library"}),
    ("pypi", "tree_sitter_language_pack", {"tree-sitter-language-pack": "library"}),
    # TheAxelander/OpenBudgeteer@48eba0855d63 OpenBudgeteer.Blazor/OpenBudgeteer.Blazor.csproj line 20.
    ("nuget", "MudBlazor", {"blazor": "framework", "mudblazor": "framework"}),
    # ardalis/CleanArchitecture@ecf2f4df8919 src/Clean.Architecture.Web/Clean.Architecture.Web.csproj line 16.
    ("nuget", "FastEndpoints.Swagger", {"fastendpoints": "framework"}),
    # jasontaylordev/CleanArchitecture@57c9d5d4a61a src/AppHost/AppHost.csproj line 12.
    ("nuget", "Aspire.Hosting.JavaScript", {"dotnet-aspire": "framework"}),
    ("nuget", "xunit.v3.mtp-v2", {"xunit": "tool"}),
    ("nuget", "Mono.Cecil", {"mono-cecil": "library"}),  # daodan/core/dynamic/dotnet_record/rewrite/Daodan.Rewrite.csproj
]
NOT_DECLARED = [
    ("maven", "com.example:spring-boot-starter-web", {"spring-boot"}),
    ("maven", "com.example:org.springframework.boot", {"spring-boot"}),
    ("maven", "com.example:org.springframework.boot.gradle.plugin", {"spring-boot"}),
    ("maven", "com.example:com.android.application", {"android"}),
    ("maven", "org.springframework:spring-context", {"spring-boot"}),
    ("maven", "org.springframework.boot:unrelated", {"spring-boot"}),
    ("pypi", "spring-boot-starter-web", {"spring-boot"}),
    ("maven", "org.springframework.boot:spring-boot-starter-test:2.1.18.RELEASE", {"junit-jupiter"}),
    ("maven", "org.springframework.boot:spring-boot-starter-jdbc", {"hibernate"}),
    ("maven", "org.example:quarkus-rest-qute", {"quarkus", "quarkus-rest", "qute"}),
    ("pypi", "djangorestframework-simplejwt", {"django-rest-framework"}),
    ("pypi", "tree-sitter-language-pack", {"tree-sitter"}),
    ("nuget", "FastEndpoints.SwaggerHelper", {"fastendpoints"}),
    ("nuget", "Microsoft.WindowsAppSDK", {"winui"}),
]


@pytest.fixture(scope="module")
def shown(real_stack, tmp_path_factory):
    return declared(tmp_path_factory.mktemp("backend"), [row[:2] for row in (*DECLARED, *NOT_DECLARED)])


@pytest.mark.parametrize(("ecosystem", "package", "expected"), DECLARED)
def test_declared_backend_package_carries_its_project_category_and_source(shown, entries, ecosystem, package, expected):
    categories = {e["id"]: service_registry.entry_category(e) for e in entries if e["kind"] == "project"}
    name = ":".join(package.split(":")[:2])  # a sign gives the package without the version that a Maven row can end with
    for ident, category in expected.items():
        assert (ident, name) in shown[ecosystem, package]  # in its manifest, at its line (`declared`)
        assert categories[ident] == category


@pytest.mark.parametrize(("ecosystem", "package", "not_declared"), NOT_DECLARED)
def test_similar_names_and_optional_transitives_do_not_declare_a_backend(shown, ecosystem, package, not_declared):
    assert not_declared.isdisjoint(ident for ident, _ in shown[ecosystem, package])


def test_the_spring_boot_release_above_a_module_says_whether_its_test_starter_brings_jupiter(real_stack, tmp_path):
    """The module `orders` names the starter without a version, as the modules of a build do. Its release is the one of the
    parent or of the BOM of the pom above, or of the plugin of the root script. Where no file says it, neither does Daodan."""
    boot = "org.springframework.boot"

    def pom(artifact, body):
        return ('<project xmlns="http://maven.apache.org/POM/4.0.0">\n  <modelVersion>4.0.0</modelVersion>\n'
                f"  <groupId>com.shop</groupId><artifactId>{artifact}</artifactId><version>1</version>\n{body}</project>\n")

    def parent(group, artifact, version):
        return (f"  <parent><groupId>{group}</groupId><artifactId>{artifact}</artifactId>"
                f"<version>{version}</version></parent>\n")

    def reactor(above):
        return {"pom.xml": pom("shop", above + "  <packaging>pom</packaging><modules><module>orders</module></modules>\n"),
                "orders/pom.xml": pom("orders", parent("com.shop", "shop", "1") + (
                    f"  <dependencies><dependency>\n    <groupId>{boot}</groupId>\n"
                    "    <artifactId>spring-boot-starter-test</artifactId><scope>test</scope>\n"
                    "  </dependency></dependencies>\n"))}

    def under_parent(version):
        return reactor(parent(boot, "spring-boot-starter-parent", version))

    def under_bom(version):
        return reactor(f"  <dependencyManagement><dependencies><dependency>\n    <groupId>{boot}</groupId>"
                       f"<artifactId>spring-boot-dependencies</artifactId><version>{version}</version>"
                       "<type>pom</type><scope>import</scope>\n  </dependency></dependencies></dependencyManagement>\n")

    def under_plugin(version):
        return {"settings.gradle": "include 'orders'\n",
                "build.gradle": f"plugins {{\n    id '{boot}' version '{version}' apply false\n}}\n",
                "orders/build.gradle": f"plugins {{\n    id '{boot}'\n}}\n"
                                       f"dependencies {{\n    testImplementation '{boot}:spring-boot-starter-test'\n}}\n"}

    builds = {"parent-1.5": under_parent("1.5.22.RELEASE"), "parent-2.1": under_parent("2.1.18.RELEASE"),
              "parent-2.2": under_parent("2.2.0.RELEASE"), "bom-2.1": under_bom("2.1.18.RELEASE"),
              "bom-3.5": under_bom("3.5.9"), "plugin-2.1": under_plugin("2.1.18.RELEASE"), "plugin-3.5": under_plugin("3.5.9"),
              "unknown": reactor("")}
    signs = package_signs(recognized(tmp_path, {f"{name}/{path}": text for name, files in builds.items()
                                                for path, text in files.items()}))
    assert {(path.partition("/")[0], value) for ident, value, path, _ in signs if ident == "junit-jupiter"} == {
        (name, f"{boot}:spring-boot-starter-test") for name in ("parent-2.2", "bom-3.5", "plugin-3.5")}


def test_a_fast_scan_given_the_models_units_identifies_spring_boot_in_its_declaring_modules(real_stack, tmp_path):
    root = tmp_path / "project"
    for module, group, artifact in (
        ("api", "org.springframework.boot", "spring-boot-starter-web"),
        ("other", "org.example", "spring-boot-starter-web"),
        ("collision", "org.example", "org.springframework.boot"),
    ):
        folder = root / module
        folder.mkdir(parents=True)
        (folder / "pom.xml").write_text(
            '<project xmlns="http://maven.apache.org/POM/4.0.0">\n'
            '  <modelVersion>4.0.0</modelVersion>\n'
            f'  <groupId>example</groupId><artifactId>{module}</artifactId><version>1</version>\n'
            '  <properties><dep.version>3.4.0</dep.version></properties>\n'
            '  <dependencies><dependency>\n'
            f'    <groupId>{group}</groupId>\n'
            f'    <artifactId>{artifact}</artifactId>\n'
            '    <version>${dep.version}</version>\n'
            '  </dependency></dependencies>\n'
            '</project>\n',
            encoding="utf-8",
        )
    worker = root / "worker"
    worker.mkdir()
    (worker / "settings.gradle.kts").write_text('rootProject.name = "worker"\n', encoding="utf-8")
    (worker / "build.gradle.kts").write_text(
        'plugins {\n    id("org.springframework.boot") version "3.4.0"\n}\n', encoding="utf-8")

    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    context = Context(manifest, events.Bus(), fast_scan=True)
    # Maven and Gradle name the modules, in the container: the test answers their units.
    maven_units = [{"name": f"example:{module}", "display_name": module, "kind": "maven-module", "root": module,
                    "manifest": f"{module}/pom.xml"} for module in ("api", "other", "collision")]
    gradle_units = [{"name": ":", "display_name": "worker", "kind": "gradle-project", "root": "worker",
                     "manifest": "worker/build.gradle.kts"}]
    with answered(premap.maven, maven_units), answered(premap.gradle, gradle_units):
        RecognizeStack.run(context)  # the stack first: its build tools choose the pre-map's sources
        facts = json.loads(Path(FindModules.run(context)["premap"]).read_text(encoding="utf-8"))
    record = json.loads(technologies.path(manifest).read_text(encoding="utf-8"))

    packages = {(p["name"], p.get("version"), p["declared_in"]) for p in facts["packages"] if p["ecosystem"] == "maven"}
    assert {
        ("org.springframework.boot:spring-boot-starter-web", "3.4.0", "api/pom.xml#L7"),
        ("org.example:spring-boot-starter-web", "3.4.0", "other/pom.xml#L7"),
        ("org.example:org.springframework.boot", "3.4.0", "collision/pom.xml#L7"),
        ("org.springframework.boot:org.springframework.boot.gradle.plugin", "3.4.0", "worker/build.gradle.kts#L2"),
    } <= packages
    owners = {tuple(unit["paths"]): unit["technology_evidence"]["spring-boot"]
              for unit in record["units"] if "spring-boot" in unit["frameworks"]}
    assert owners == {
        ("api",): {"path": "api/pom.xml", "line": 7},
        ("worker",): {"path": "worker/build.gradle.kts", "line": 2},
    }
