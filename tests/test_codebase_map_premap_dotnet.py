"""The .NET source of the pre-map: MSBuild evaluations, recorded once in a Linux container, read into units.

The answers are in `tests/fixtures/premap/dotnet/<case>.json`, captured with the .NET SDK 10.0.404 on Modal
(`tests/fixtures/premap/dotnet/record.py`) from the project beside them (`tests/fixtures/premap/dotnet/<case>/`).
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import premap  # noqa: E402
from daodan.core.premap import dotnet  # noqa: E402
from daodan.core import snapshot  # noqa: E402
from daodan.core import technologies  # noqa: E402

ANSWERS = Path(__file__).with_name("fixtures") / "premap" / "dotnet"
LABEL = "dotnet@10.0.404"


def replay(name):
    stored = json.loads((ANSWERS / f"{name}.json").read_text(encoding="utf-8"))
    table = {json.dumps(run["command"], sort_keys=True): run["result"] for run in stored["runs"]}
    return lambda commands: [table[json.dumps(command, sort_keys=True)] for command in commands]


def build(tmp_path, name, sources=(dotnet,)):
    project = tmp_path / "proj"
    shutil.copytree(ANSWERS / name, project)
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return premap.write(manifest, sources=sources, runner=replay(name))


def test_a_reference_through_a_property_of_directory_build_props_is_an_edge(tmp_path):
    """`App` references `$(LibDir)Lib.csproj`, `LibDir` set in Directory.Build.props: only MSBuild expands it."""
    record = build(tmp_path, "property-reference")
    units = {u["name"]: u for u in record["units"] if u["kind"] == "dotnet-project"}
    assert {n: (u["root"], u["manifest"]) for n, u in units.items()} == {
        "App": ("src/App", "src/App/App.csproj"), "Lib": ("src/Lib", "src/Lib/Lib.csproj")}
    assert units["App"]["depends_on"] == ["Lib"] and units["Lib"]["depends_on"] == []
    assert units["App"]["source_roots"] == ["src/App"] and units["Lib"]["source_roots"] == ["src/Lib"]
    assert units["App"]["config"] == {"type": "Exe", "target_frameworks": ["net8.0"]}
    assert units["Lib"]["config"] == {"type": "Library", "target_frameworks": ["net8.0"]}
    assert all(u["sources"] == [LABEL] and u["run"]["executes_project_code"] for u in units.values())
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]


def test_a_project_msbuild_evaluates_as_an_executable_is_a_start_and_a_library_is_none(tmp_path):
    """`OutputType` as MSBuild evaluates it: `Exe` is `dotnet run --project <file>` in the project's folder, declared by its
    file; `Lib`, a `Library`, starts nothing."""
    record = build(tmp_path, "property-reference")
    assert [{key: value for key, value in entry.items() if key != "sources"} for entry in record["starts"]] == [
        {"root": "src/App", "mode": "run", "runner": "dotnet", "argv": ["dotnet", "run", "--project", "App.csproj"],
         "declared_in": "src/App/App.csproj", "port": None, "needs_build": False}]
    assert record["starts"][0]["sources"] == [LABEL] and "builds" not in record


def test_only_msbuild_states_the_project_and_its_references(tmp_path):
    readers = tuple(s for s in premap.SOURCES if not hasattr(s, "commands"))
    record = build(tmp_path, "property-reference", sources=(*readers, dotnet))
    [app] = [u for u in record["units"] if u["kind"] == "dotnet-project" and u["root"] == "src/App"]
    assert app["depends_on"] == ["Lib"] and app["sources"] == [LABEL]


def test_commands_evaluate_each_project_file_offline():
    class Inventory:
        files = ["Shop.sln", "src/App/App.csproj", "src/Fs/Fs.fsproj", "Directory.Build.props"]

    class Context:
        inventory = Inventory()

    commands = dotnet.commands(Context())
    assert [(c["cwd"], c["argv"][2]) for c in commands] == [("src/App", "App.csproj"), ("src/Fs", "Fs.fsproj"), (".", "Shop.sln")]
    assert commands[-1]["argv"] == ["dotnet", "sln", "Shop.sln", "list"]
    assert {c["phase"] for c in commands} == {"execute"}


def test_the_feeds_a_nuget_config_declares_are_registries_of_the_projects_below_it(tmp_path):
    """NuGet reads the nuget.config of a project's folder and of each folder above it: their package sources, a
    `<clear />` dropping the ones above, a disabled source left out, a folder source no host."""
    project = tmp_path / "proj"
    shutil.copytree(ANSWERS / "property-reference", project)
    (project / "nuget.config").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<configuration>\n  <packageSources>\n'
        '    <add key="corp" value="https://user:token@nuget.corp.example/v3/index.json" />\n'
        '    <add key="local" value="./packages" />\n    <add key="off" value="https://off.example/v3/index.json" />\n'
        '  </packageSources>\n  <disabledPackageSources>\n    <add key="off" value="true" />\n'
        '  </disabledPackageSources>\n</configuration>\n', encoding="utf-8")
    (project / "src/Lib/NuGet.Config").write_text(
        '<configuration><packageSources><clear /><add key="lib" value="https://lib.example/nuget" />'
        '</packageSources></configuration>\n', encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(dotnet,), runner=replay("property-reference"))
    units = {u["name"]: u for u in record["units"] if u["kind"] == "dotnet-project"}
    assert units["App"]["registries"] == ["https://nuget.corp.example"]
    assert units["Lib"]["registries"] == ["https://lib.example"]


def test_a_nuget_config_xml_cannot_read_is_one_gap_and_its_sources_are_unknown(tmp_path):
    project = tmp_path / "proj"
    shutil.copytree(ANSWERS / "property-reference", project)
    (project / "nuget.config").write_text("<configuration><packageSources>\n", encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(dotnet,), runner=replay("property-reference"))
    [gap] = [g for g in record["gaps"] if g["kind"] == "manifest_unreadable"]
    assert gap["path"] == "nuget.config" and gap["remedy"]
    assert not any(u.get("registries") for u in record["units"] if u["kind"] == "dotnet-project")


def test_a_linked_nuget_config_is_one_gap_and_the_projects_are_still_read(tmp_path):
    """Daodan follows no symbolic link: `src/App/nuget.config` pointing at a shared file is a gap of its own, and the
    projects, the start and the sources of the other files stay."""
    project = tmp_path / "proj"
    shutil.copytree(ANSWERS / "property-reference", project)
    (tmp_path / "shared.config").write_text(
        '<configuration><packageSources><add key="corp" value="https://nuget.corp.example/v3/index.json" />'
        '</packageSources></configuration>\n', encoding="utf-8")
    (project / "src/App/nuget.config").symlink_to(tmp_path / "shared.config")
    (project / "nuget.config").write_text(
        '<configuration><packageSources><add key="all" value="https://all.example/nuget" />'
        '</packageSources></configuration>\n', encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(dotnet,), runner=replay("property-reference"))
    units = {u["name"]: u for u in record["units"] if u["kind"] == "dotnet-project"}
    assert set(units) == {"App", "Lib"} and record["starts"]
    assert units["App"]["registries"] == units["Lib"]["registries"] == ["https://all.example"]
    [gap] = [g for g in record["gaps"] if g["kind"] == "manifest_unreadable"]
    assert (gap["path"], gap["source"]) == ("src/App/nuget.config", LABEL) and "symbolic link" in gap["detail"]
    assert gap["remedy"] and not any(g["kind"] == "source_failed" for g in record["gaps"])


def test_a_package_source_an_environment_variable_names_is_a_gap_that_never_writes_it(tmp_path):
    """NuGet expands `%NAME%` at the restore, from an environment the container does not have: the source is no
    registry, and its gap names the source and the file, never the value."""
    project = tmp_path / "proj"
    shutil.copytree(ANSWERS / "property-reference", project)
    (project / "nuget.config").write_text(
        '<configuration><packageSources><add key="internal" value="%PRIVATE_FEED%" />'
        '<add key="local" value="./packages" /><add key="corp" value="https://nuget.corp.example/v3/index.json" />'
        '</packageSources></configuration>\n', encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(dotnet,), runner=replay("property-reference"))
    assert {tuple(u["registries"]) for u in record["units"] if u["kind"] == "dotnet-project"} == {
        ("https://nuget.corp.example",)}
    [gap] = [g for g in record["gaps"] if g["kind"] == "manifest_partial"]
    assert gap["path"] == "nuget.config" and "internal" in gap["detail"] and gap["remedy"]
    assert "PRIVATE_FEED" not in json.dumps(record["gaps"])


def test_a_package_directory_packages_props_versions_is_one_entry_used_by_each_project(tmp_path):
    """Central package management: MSBuild's evaluation of each project holds the `PackageVersion` its reference takes and
    the file that defines it; Serilog is one package, declared where its version is written and used by both projects.
    Polly's reference in Api writes its own version (`VersionOverride`): the project declares it."""
    readers = tuple(s for s in premap.SOURCES if not hasattr(s, "commands"))
    record = build(tmp_path, "central-packages", sources=(*readers, dotnet))
    serilog = [p for p in record["packages"] if p["name"] == "Serilog"]
    assert [(p["declared_in"], p["version"], p["used_in"]) for p in serilog] == [
        ("Directory.Packages.props#L6", "4.1.0", ["src/Api/Api.csproj#L7", "src/Core/Core.csproj#L6"])]
    assert LABEL in serilog[0]["sources"]
    assert sorted((p["declared_in"], p.get("version"), p.get("used_in")) for p in record["packages"]
                  if p["name"] == "Polly") == [("Directory.Packages.props#L7", "8.5.0", None),
                                               ("src/Api/Api.csproj#L8", "8.4.0", None)]


def test_each_project_that_uses_a_central_package_links_to_it(real_stack, tmp_path):
    """The stack step gives each module the library at the line of its project file that uses it, with the central
    version; the file that writes the version is no module's use."""
    readers = tuple(s for s in premap.SOURCES if not hasattr(s, "commands"))
    record = build(tmp_path, "central-packages", sources=(*readers, dotnet))
    stack = technologies.ensure(tmp_path / "out" / "manifest.sqlite", facts=record)
    links = sorted((lib["path"], lib["line"], lib.get("version")) for unit in stack["units"]
                   for lib in unit["libraries"] if lib["name"] == "Serilog")
    assert links == [("src/Api/Api.csproj", 7, "4.1.0"), ("src/Core/Core.csproj", 6, "4.1.0")]


def test_a_central_package_the_registry_knows_is_used_by_each_project_that_names_it(real_stack, tmp_path):
    """Newtonsoft.Json, a library of the registry whose version Directory.Packages.props writes, is used by each
    project at the line that references it: one entry, two modules, two uses with the entry's id."""
    readers = tuple(s for s in premap.SOURCES if not hasattr(s, "commands"))
    record = build(tmp_path, "central-registry", sources=(*readers, dotnet))
    stack = technologies.ensure(tmp_path / "out" / "manifest.sqlite", facts=record)
    assert "json-net" in {item["id"] for item in stack["technologies"]}
    uses = sorted((lib["path"], lib["line"], lib.get("id")) for unit in stack["modules"]
                  for lib in unit["libraries"] if lib["name"] == "Newtonsoft.Json")
    assert uses == [("src/Api/Api.csproj", 7, "json-net"), ("src/Core/Core.csproj", 6, "json-net")]
    arrows = sorted(unit["technology_evidence"]["json-net"]["path"] for unit in stack["modules"]
                    if "json-net" in unit["technology_evidence"])
    assert arrows == ["src/Api/Api.csproj", "src/Core/Core.csproj"]


def test_a_test_project_is_dotnet_test_where_one_solution_above_it_runs_it(tmp_path):
    """Two layouts. A project that references Microsoft.NET.Test.Sdk (the package `dotnet test` needs) runs with
    `dotnet test` in the nearest folder at or above it that holds one solution file, which declares it: the solution
    holds the project it tests, so the app's folder below is one of those it reaches. With no solution above, in the
    project's own folder. A project with no reference to the package is no test."""
    from types import SimpleNamespace

    def evaluated(*packages):
        return {"returncode": 0, "stderr": "", "root": str(tmp_path), "stdout": json.dumps(
            {"Properties": {"OutputType": "Library"}, "Items": {"PackageReference": [
                {"Identity": name} for name in packages]}})}
    files = ["src/cart/cart.slnx", "src/cart/src/cart.csproj", "src/cart/tests/cart.tests.csproj",
             "tools/check/check.tests.csproj", "two/a.sln", "two/b.sln", "two/t/t.csproj"]
    context = SimpleNamespace(root=tmp_path, inventory=SimpleNamespace(files=files, directories=set()))
    commands = dotnet.commands(context)
    projects = [f"{c['cwd']}/{c['argv'][2]}" for c in commands]
    listing = {"returncode": 0, "stdout": "Project(s)\n----------\nt/t.csproj\n", "stderr": ""}
    cart = {"returncode": 0, "stdout": "Project(s)\n----------\nsrc/cart.csproj\ntests/cart.tests.csproj\n", "stderr": ""}
    answers = {"two/a.sln": listing, "two/b.sln": listing, "src/cart/cart.slnx": cart, "src/cart/src/cart.csproj": evaluated("Grpc.AspNetCore"),
               "src/cart/tests/cart.tests.csproj": evaluated("Microsoft.NET.Test.Sdk", "xunit"),
               "tools/check/check.tests.csproj": evaluated("microsoft.net.test.sdk"),
               "two/t/t.csproj": evaluated("Microsoft.NET.Test.Sdk")}
    facts = dotnet.read(context, commands, [answers[one] for one in projects])["facts"]
    assert facts["tests"] == [
        {"root": "src/cart", "runner": "dotnet test", "declared_in": "src/cart/cart.slnx"},
        {"root": "tools/check", "runner": "dotnet test", "declared_in": "tools/check/check.tests.csproj"},
        # two solutions in a folder: `dotnet test` there asks which, so the project's own folder
        {"root": "two/t", "runner": "dotnet test", "declared_in": "two/t/t.csproj"}]


def test_solution_members_come_from_the_sdk_and_xml_lines_skip_comments(tmp_path):
    project = tmp_path / "project"
    (project / "A").mkdir(parents=True)
    (project / "Shop.sln").write_text("Microsoft Visual Studio Solution File, Format Version 12.00\n")
    (project / "A/App.csproj").write_text(
        '<Project><!-- <PackageReference Include="Lib"/> -->\n<ItemGroup>\n'
        '<PackageReference Include="Lib" Version="1.0" /></ItemGroup></Project>')
    manifest = tmp_path / "map" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    sources = (premap.module_graph, premap.project_files, dotnet)
    pending = premap.write(manifest, sources=sources)
    assert not pending["units"] and any(g["kind"] == "model_unit_missing" for g in pending["gaps"])
    assert pending["packages"][0]["declared_in"] == "A/App.csproj#L3"

    def runner(commands):
        return [{"returncode": 0, "stderr": "", "stdout": (
            "Project(s)\n----------\nA\\App.csproj\n" if c["argv"][1] == "sln" else
            '{"Properties":{"AssemblyName":"Evaluated"}}')} for c in commands]

    record = premap.write(manifest, sources=sources, runner=runner)
    assert record["workspace"][0]["members"] == ["A"] and record["units"][0]["name"] == "Evaluated"
    from types import SimpleNamespace
    context = SimpleNamespace(inventory=SimpleNamespace(files=[]))
    failed = dotnet.read(context, [{"argv": ["dotnet", "sln", "Shop.sln", "list"], "cwd": "."}],
                         [{"returncode": 1, "stderr": "bad solution", "stdout": ""}])
    assert "bad solution" in failed["gaps"][0]["detail"] and failed["gaps"][0]["remedy"]


def test_bad_msbuild_output_keeps_the_other_project_and_explains_the_edge(tmp_path):
    from types import SimpleNamespace
    files = ["A.csproj", "B.csproj"]
    context = SimpleNamespace(root=tmp_path, inventory=SimpleNamespace(files=files, directories=set()))
    data = {"Properties": {}, "Items": {"ProjectReference": [{"FullPath": "/B.csproj"}]}}
    result = dotnet.read(context, dotnet.commands(context),
                         [{"returncode": 0, "stdout": text, "stderr": ""} for text in (json.dumps(data), "{")])
    assert [u["name"] for u in result["facts"]["units"]] == ["A"]
    assert {g["kind"] for g in result["gaps"] if g["remedy"]} == {"dependency_unresolved", "model_failed"}
