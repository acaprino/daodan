"""An MSBuild project SDK is a NuGet package that builds a project, never one that its code uses. Its version and role
stay with it from the declaration to the security check, also when a package reference has its name."""
import pytest

from test_codebase_map_stack_recognition import snapshot_of

from daodan.core import modules, premap, service_registry, stack_analyser, stack_recognition, technologies
from daodan.security import scan

GROUP = "msbuild-sdks"
SOURCES = (premap.project_files, premap.stack_packages)
FILES = {
    "global.json": """{
  "sdk": { "version": "10.0.100" },
  "msbuild-sdks": {
    "Example.Testing": "4.0.2",
    "Example.Unused": "3.0.44"
  }
}
""",
    "tools/global.json": '{ "msbuild-sdks": { "Example.Testing": "5.0.0" } }\n',
    "src/App/App.csproj": """<Project Sdk="Microsoft.NET.Sdk">
  <Sdk Name="Example.Publish" Version="10.0.15-nightly.42.2" />
  <ItemGroup>
    <PackageReference Include="Example.Library" Version="1.2.3" />
  </ItemGroup>
</Project>
""",
    "quality/Unit/Unit.csproj": '<Project Sdk="Example.Testing" />\n',
    "quality/Load/Load.csproj": '<Project Sdk="example.testing" />\n',
    "tools/One/One.csproj": '<Project Sdk="Example.Testing" />\n',
    "tools/Two/Two.csproj": """<Project>
  <Import Project="Sdk.props" Sdk="Example.Signing" Version="$(SigningVersion)" Condition="'$(CI)' == 'true'" />
</Project>
""",
}


def _sdk(name, path, line, **fields):
    return {"type": "nuget", "name": name, "path": path, "line": line, "group": GROUP, "source": "stack-analyser", **fields}


# What Mercury declares for FILES: `test_the_release_declares_what_these_tests_record` compares it with the real one.
DECLARED = [
    _sdk("Example.Testing", "global.json", 4, version="4.0.2"),
    _sdk("Example.Unused", "global.json", 5, version="3.0.44"),
    _sdk("Example.Testing", "tools/global.json", 1, version="5.0.0"),
    {"type": "nuget", "name": "Example.Library", "path": "src/App/App.csproj", "version": "1.2.3", "source": "stack-analyser"},
    _sdk("Example.Publish", "src/App/App.csproj", 2, version="10.0.15-nightly.42.2"),
    _sdk("Example.Testing", "quality/Unit/Unit.csproj", 1, inherited=True),
    _sdk("example.testing", "quality/Load/Load.csproj", 1, inherited=True),
    _sdk("Example.Testing", "tools/One/One.csproj", 1, inherited=True),
    _sdk("Example.Signing", "tools/Two/Two.csproj", 2, version="$(SigningVersion)", target="'$(CI)' == 'true'"),
]


def _facts(tmp_path, monkeypatch, files, declarations):
    manifest = snapshot_of(tmp_path, files)
    answer = {"childs": [], "evidence": [], "mentions": [], "hostGaps": [], "declarations": declarations}
    monkeypatch.setattr(stack_analyser, "run", lambda *args, **kwargs: answer)
    stack_recognition.ensure(manifest)
    return manifest, premap.write(manifest, SOURCES)


@pytest.fixture
def recognised(tmp_path, monkeypatch):
    return _facts(tmp_path, monkeypatch, FILES, DECLARED)


def _unit(path):
    return {"name": path.rsplit("/", 1)[-1].removesuffix(".csproj"), "kind": "dotnet-project", "manifest": path,
            "root": path.rsplit("/", 1)[0], "depends_on": []}


def test_an_sdk_without_a_version_takes_that_of_the_nearest_global_json(recognised):
    _, facts = recognised
    assert {(row["declared_in"], row["name"], row.get("version"), tuple(row.get("used_in", ())))
            for row in facts["packages"] if row.get("group") == GROUP} == {
        ("global.json#L4", "Example.Testing", "4.0.2", ("quality/Load/Load.csproj#L1", "quality/Unit/Unit.csproj#L1")),
        ("global.json#L5", "Example.Unused", "3.0.44", ()),
        ("tools/global.json#L1", "Example.Testing", "5.0.0", ("tools/One/One.csproj#L1",)),
        ("src/App/App.csproj#L2", "Example.Publish", "10.0.15-nightly.42.2", ()),
        ("tools/Two/Two.csproj#L2", "Example.Signing", "$(SigningVersion)", ())}


def test_the_module_of_a_project_has_its_sdk_apart_from_its_packages_and_no_module_has_an_unused_version(recognised):
    manifest, facts = recognised
    facts["units"] = [_unit(path) for path in FILES if path.endswith(".csproj")]
    units = technologies.ensure(manifest, facts=facts)["units"]
    held = {(row["path"], row["name"], row.get("version"), row.get("group"), row.get("version_from"))
            for unit in units for row in unit["libraries"]}
    assert held == {
        ("src/App/App.csproj", "Example.Library", "1.2.3", None, None),
        ("src/App/App.csproj", "Example.Publish", "10.0.15-nightly.42.2", GROUP, None),
        ("quality/Unit/Unit.csproj", "Example.Testing", "4.0.2", GROUP, "global.json#L4"),
        ("quality/Load/Load.csproj", "Example.Testing", "4.0.2", GROUP, "global.json#L4"),
        ("tools/One/One.csproj", "Example.Testing", "5.0.0", GROUP, "tools/global.json#L1"),
        ("tools/Two/Two.csproj", "Example.Signing", "$(SigningVersion)", GROUP, None)}


def test_a_project_beside_global_json_has_its_own_sdk_and_none_that_the_file_only_lists(tmp_path, monkeypatch):
    """The module of this project holds `global.json` too: its rows are versions, never libraries of the module."""
    manifest, facts = _facts(
        tmp_path, monkeypatch, {"global.json": FILES["global.json"], "App.csproj": '<Project Sdk="Example.Testing" />\n'},
        [*DECLARED[:2], _sdk("Example.Testing", "App.csproj", 1, inherited=True)])
    facts["units"] = [{"name": "App", "kind": "dotnet-project", "manifest": "App.csproj", "root": ".", "depends_on": []}]
    assert [(row["path"], row["name"], row["version"], row.get("version_from"))
            for unit in technologies.ensure(manifest, facts=facts)["units"] for row in unit["libraries"]] == [
        ("App.csproj", "Example.Testing", "4.0.2", "global.json#L4")]


def _asked(manifest, facts):
    """What each module of `facts` depends on: `{its project file: its external packages}`."""
    graph = modules.sync_with_premap(manifest, facts)["modules"]
    assert all(module["external"] == module["dependencies"] for module in graph)
    return {path: module["external"] for module in graph for path in module["manifests"]}


def test_a_module_depends_on_its_packages_and_never_on_its_sdk(recognised):
    manifest, facts = recognised
    facts["units"] = [_unit(path) for path in FILES if path.endswith(".csproj")]
    assert _asked(manifest, facts) == {
        "src/App/App.csproj": ["Example.Library"], "quality/Unit/Unit.csproj": [], "quality/Load/Load.csproj": [],
        "tools/One/One.csproj": [], "tools/Two/Two.csproj": []}


def test_an_sdk_still_gives_its_module_the_technology_that_it_names(real_stack, tmp_path):
    files = {"global.json": '{ "msbuild-sdks": { "Uno.Sdk": "6.0.130" } }\n',
             "host/Host.csproj": '<Project Sdk="Aspire.AppHost.Sdk/9.5.0"><ItemGroup>'
                                 '<PackageReference Include="Example.Library" Version="1.2.3" /></ItemGroup></Project>\n',
             "app/App.csproj": '<Project Sdk="Uno.Sdk" />\n'}
    manifest = snapshot_of(tmp_path, files)
    stack_recognition.ensure(manifest)
    facts = premap.write(manifest, SOURCES)
    facts["units"] = [_unit("host/Host.csproj"), _unit("app/App.csproj")]
    assert _asked(manifest, facts) == {"host/Host.csproj": ["Example.Library"], "app/App.csproj": []}
    units = {unit["id"]: unit for unit in technologies.ensure(manifest, facts=facts)["units"]}
    assert "dotnet-aspire" in units["host"]["technologies"] and "uno-platform" in units["app"]["technologies"]
    assert [(row["name"], row["version"]) for row in units["app"]["libraries"]] == [("Uno.Sdk", "6.0.130")]


def test_the_security_check_keeps_an_sdk_as_a_build_dependency_and_reports_no_advisory(recognised):
    manifest, facts = recognised
    facts["units"] = [_unit(path) for path in FILES if path.endswith(".csproj")]
    report = scan.report(None, technologies.ensure(manifest, facts=facts), facts)
    rows = {(row["name"].casefold(), row.get("requirement")): row
            for row in report["components"] if row["ecosystem"] == "nuget"}
    assert {key: row.get("scope") for key, row in rows.items()} == {
        ("example.library", "1.2.3"): None, ("example.publish", "10.0.15-nightly.42.2"): ["build"],
        ("example.testing", "4.0.2"): ["build"], ("example.testing", "5.0.0"): ["build"],
        ("example.unused", "3.0.44"): ["build"], ("example.signing", None): ["build"]}
    # MSBuild alone knows if this one is there and at which version: the request stays, with its condition.
    assert [site["target"] for site in rows["example.signing", None]["evidence"]] == ["'$(CI)' == 'true'"]
    # A request of a source file, in an ecosystem without advisories: nothing says that it is installed or vulnerable.
    assert {row["state"] for row in rows.values()} == {"unsupported_ecosystem"}
    assert {site["kind"] for row in rows.values() for site in row["evidence"]} == {"declared"}
    assert not report["findings"] and not report["unresolved"]


@pytest.mark.parametrize("version", ["1.0.0", None], ids=["own version", "version from elsewhere"])
def test_an_sdk_and_a_package_reference_of_one_name_stay_two_requests(tmp_path, monkeypatch, version):
    """Only the reader of project files sees this reference: it changes one that an imported file could state."""
    written = f' Version="{version}"' if version else ""
    path = "App/App.csproj"
    _, facts = _facts(tmp_path, monkeypatch, {
        "global.json": '{ "msbuild-sdks": { "Example.Tool": "1.0.0" } }\n',
        path: f'<Project Sdk="Example.Tool">\n  <ItemGroup>\n    <PackageReference Update="Example.Tool"{written} />\n'
              "  </ItemGroup>\n</Project>\n",
    }, [_sdk("Example.Tool", "global.json", 1, version="1.0.0"), _sdk("Example.Tool", path, 1, inherited=True)])
    rows = {(row.get("group"), place, line, row.get("version"))
            for _, _, place, line, row in service_registry.package_declarations(facts["packages"])}
    assert rows == {(GROUP, "global.json", 1, "1.0.0"), (GROUP, path, 1, "1.0.0"), (None, path, 3, version)}


def test_a_package_reference_still_joins_its_two_readers_and_its_central_version(tmp_path, monkeypatch):
    path = "App/App.csproj"
    _, facts = _facts(tmp_path, monkeypatch, {
        "Directory.Packages.props": '<Project><ItemGroup><PackageVersion Include="Example.Library" Version="1.2.3" />'
                                    "</ItemGroup></Project>\n",
        path: '<Project Sdk="Microsoft.NET.Sdk"><ItemGroup><PackageReference Include="Example.Library" />'
              "</ItemGroup></Project>\n",
    }, [{"type": "nuget", "name": "Example.Library", "path": path, "source": "stack-analyser"}])
    assert {(row["declared_in"], row["version"], len(row["sources"])) for row in facts["packages"]} == {
        ("Directory.Packages.props#L1", "1.2.3", 1), (f"{path}#L1", "1.2.3", 2)}


def test_the_release_declares_what_these_tests_record(real_stack, tmp_path):
    for path, text in FILES.items():
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text(text, encoding="utf-8")
    found, pending = [], [stack_analyser.run(tmp_path)]
    while pending:
        payload = pending.pop()
        found += payload.get("declarations", ())
        pending += payload.get("childs", ())
    assert sorted(map(sorted, map(dict.items, found))) == sorted(map(sorted, map(dict.items, DECLARED)))
