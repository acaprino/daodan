"""The .NET source of the pre-map: MSBuild evaluations, recorded once in a Linux container, read into units.

The answers are in `tests/fixtures/premap/dotnet/<case>.json`, captured with the .NET SDK 10.0.404 in
tests/modal_pytest.py's image (`tests/fixtures/premap/dotnet/record.py`) from the project beside them
(`tests/fixtures/premap/dotnet/<case>/`).
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil

import pytest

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
         "declared_in": "src/App/App.csproj", "program": "App", "port": None, "needs_build": True}]
    assert record["starts"][0]["sources"] == [LABEL]
    # Step 7 waits 90 seconds for a port or a window: the compiler's time comes before it.
    assert [(b["root"], b["runner"], b["argv"], b["declared_in"]) for b in record["builds"]] == [
        ("src/App", "dotnet", ["dotnet", "build", "App.csproj"], "src/App/App.csproj")]


def test_a_program_with_windows_is_on_the_desktop_or_on_windows_where_its_framework_is_for_windows_alone(tmp_path):
    """`WinExe` as MSBuild evaluates it. `Desk` (net8.0) opens its window on Linux; `Wpf` (net8.0-windows) and `Forms`
    (net48) run on Windows alone, which their surface says. `Multi` and `Tool` target several frameworks: `dotnet run`
    refuses them without `--framework`, so each names the first its inner builds make a program of for no platform
    (`Multi`'s netstandard2.0 is a library). `Tool`, a console program, states no surface."""
    record = build(tmp_path, "desktop-programs")
    assert [(s["root"], s["argv"][2:], s["program"], s.get("surface")) for s in record["starts"]] == [
        ("src/Desk", ["--project", "Desk.csproj"], "shop-desk", "desktop"),
        ("src/Forms", ["--project", "Forms.csproj"], "Forms", "windows"),
        ("src/Multi", ["--project", "Multi.csproj", "--framework", "net8.0"], "Multi", "desktop"),
        ("src/Tool", ["--project", "Tool.csproj", "--framework", "net8.0"], "Tool", None),
        ("src/Wpf", ["--project", "Wpf.csproj"], "Wpf", "windows")]
    # Each that runs here is built for its framework first; one for Windows alone is not.
    assert [b["argv"][2:] for b in record["builds"]] == [
        ["Desk.csproj"], ["Multi.csproj", "--framework", "net8.0"], ["Tool.csproj", "--framework", "net8.0"]]
    assert [s["root"] for s in record["starts"] if not s["needs_build"]] == ["src/Forms", "src/Wpf"]
    assert not any("reaches" in start for start in record["starts"])  # the project file states it
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]


def test_the_desktop_platform_of_uno_is_a_program_that_opens_here_and_an_old_framework_s_default_says_nothing(tmp_path):
    """**Example.** `Shop` is an Uno project with a head for Windows and one for `net10.0-desktop`, which Uno runs on Linux
    too: Daodan starts the second. `Kiosk` has that one alone. Their `OutputType` is `Exe`: the platform says they have a
    window. `Old` is an Avalonia program on .NET Core 3.1, where MSBuild answers `Windows` for every project: it is no
    start, and nothing says that it is for Windows alone."""
    record = build(tmp_path, "program-heads")
    assert [(s["root"], s["argv"][2:], s.get("surface")) for s in record["starts"]] == [
        ("Kiosk", ["--project", "Kiosk.csproj"], "desktop"),
        ("Shop", ["--project", "Shop.csproj", "--framework", "net10.0-desktop"], "desktop")]
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]


@pytest.mark.parametrize("inner, said", [
    ([("Library", ""), ("WinExe", "Windows"), ("WinExe", "Windows")], ("windows", "net-1")),  # Windows alone, twice
    ([("WinExe", "Windows"), ("WinExe", "")], ("desktop", "net-1")),
    ([("Exe", "Windows"), ("Exe", "")], (None, "net-1")),
    ([("Exe", "Android"), ("WinExe", "Windows")], None),  # .NET MAUI: not for Windows alone, and none runs here
    ([("WinExe", "macos")], None),
    ([("Library", "")], None),  # no inner build is a program
])
def test_a_program_of_several_frameworks_names_one_that_runs_here_else_says_it_is_for_windows(inner, said):
    """`dotnet run` needs `--framework` there. `windows` is said only where every program of the project is for Windows."""
    builds = [{"TargetFramework": f"net-{n}", "OutputType": kind, "TargetPlatformIdentifier": platform}
              for n, (kind, platform) in enumerate(inner)]
    start = dotnet._start("src/Till/Till.csproj", "Till", {"OutputType": "WinExe"}, builds, [])
    assert (start and (start.get("surface"), start["argv"][-1])) == said


def test_a_program_that_references_gircore_s_gtk_has_a_window_and_says_what_it_was_read_from(tmp_path):
    """GirCore's programs are `Exe`, as a console one is. `Till` references GTK 4's package and `Admin` libadwaita's, whose
    name NuGet reads in any case. `Sync` references the package of files and networks alone: it states no surface."""
    record = build(tmp_path, "window-packages")
    assert [(s["root"], s.get("surface"), s.get("reaches")) for s in record["starts"]] == [
        ("Admin", "desktop", {"chain": ["Admin/Admin.csproj"], "tech": "gtk", "import": "gircore.adw-1"}),
        ("Sync", None, None),
        ("Till", "desktop", {"chain": ["Till/Till.csproj"], "tech": "gtk", "import": "GirCore.Gtk-4.0"})]


def test_a_program_with_windows_for_a_platform_daodan_does_not_run_is_no_start():
    """`net10.0-macos`: the closed list of surfaces has no name for it."""
    assert dotnet._start("Till.csproj", "Till", {"OutputType": "WinExe", "TargetPlatformIdentifier": "macos"}, [], []) is None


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
    assert [(c["cwd"], c["argv"][1:4]) for c in commands] == [
        ("src/App", ["-c", dotnet.EVALUATE, "App.csproj"]), ("src/Fs", ["-c", dotnet.EVALUATE, "Fs.fsproj"]),
        (".", ["sln", "Shop.sln", "list"]), ("src/App", ["nuget", "list", "source"]),
        ("src/Fs", ["nuget", "list", "source"])]
    assert commands[2]["argv"] == ["dotnet", "sln", "Shop.sln", "list"]
    assert commands[-1]["argv"] == ["dotnet", "nuget", "list", "source", "--format", "short"]
    assert {c["phase"] for c in commands} == {"execute"}


def test_the_sources_nuget_lists_for_a_folder_are_the_registries_of_its_projects(tmp_path):
    """NuGet merges the nuget.config of a project's folder and of each folder above it with the container's own
    (nuget.org): `<clear />` in `src/Lib` drops the others, a disabled source and a folder source are no registry,
    and a variable in a URL's path leaves its host known."""
    record = build(tmp_path, "nuget-sources")
    units = {u["name"]: u for u in record["units"] if u["kind"] == "dotnet-project"}
    assert units["App"]["registries"] == ["https://api.nuget.org", "https://nuget.corp.example", "https://pkgs.example.dev"]
    assert units["Lib"]["registries"] == ["https://lib.example"]


def test_a_nuget_configuration_nuget_refuses_is_a_gap_of_its_folder(tmp_path):
    """`src/Broken/nuget.config` is no XML: NuGet lists nothing there, so the folder's sources are unknown, and the
    project is read all the same."""
    record = build(tmp_path, "nuget-sources")
    units = {u["name"]: u for u in record["units"] if u["kind"] == "dotnet-project"}
    assert "Broken" in units and "registries" not in units["Broken"]
    [gap] = [g for g in record["gaps"] if g["kind"] == "model_failed"]
    assert gap["path"] == "src/Broken" and "NuGet.Config is not valid XML" in gap["detail"] and gap["remedy"]


def test_a_linked_nuget_config_is_never_read_on_the_host(tmp_path):
    """Daodan follows no symbolic link and reads no nuget.config: NuGet reads them in the container's copy. A link in
    `src/Lib` leaves every project, start and registry as NuGet answered, and no gap of its own."""
    project = tmp_path / "proj"
    shutil.copytree(ANSWERS / "nuget-sources", project)
    (project / "src/Lib/NuGet.Config").replace(tmp_path / "shared.config")
    (project / "src/Lib/NuGet.Config").symlink_to(tmp_path / "shared.config")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    record = premap.write(manifest, sources=(dotnet,), runner=replay("nuget-sources"))
    units = {u["name"]: u for u in record["units"] if u["kind"] == "dotnet-project"}
    assert set(units) == {"App", "Broken", "Lib"} and record["starts"]
    assert units["Lib"]["registries"] == ["https://lib.example"]
    assert not [g for g in record["gaps"] if g["kind"] in ("source_failed", "manifest_unreadable")]


def test_a_source_whose_host_names_an_environment_variable_is_a_gap_that_never_writes_it(tmp_path):
    """`%PRIVATE_FEED%` and `https://%FEED_HOST%/...`: the container sets neither variable, so NuGet lists them
    unexpanded. Neither is a registry, and one gap names the folder, never a source."""
    record = build(tmp_path, "nuget-sources")
    assert not any("%" in r for u in record["units"] for r in u.get("registries", ()))
    [gap] = [g for g in record["gaps"] if g["kind"] == "manifest_partial"]
    assert (gap["path"], gap["cause"]) == ("src/App", "package source not read") and gap["remedy"]
    assert not any(name in json.dumps(record["gaps"]) for name in ("PRIVATE_FEED", "FEED_HOST", "TEAM_ORG"))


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


def evaluated(**items):
    """An evaluation with central package management, written by hand in the form of the recorded ones."""
    return {"returncode": 0, "stderr": "", "root": "/work", "stdout": json.dumps({
        "Properties": {"OutputType": "Library", "TargetFramework": "net10.0", "ManagePackageVersionsCentrally": "true"},
        "Items": {kind: [{"Identity": name, "DefiningProjectFullPath": where, **fields} for name, where, fields in rows]
                  for kind, rows in items.items()}})}


NUGET = "/usr/share/dotnet/sdk/10.0.404/NuGet.targets"
CENTRAL = "/work/Directory.Packages.props"


def evaluate(tmp_path, files, answers):
    """The pre-map of `files`, and the items asked for each project, whose evaluations are `answers`."""
    for path, text in files.items():
        (tmp_path / "proj" / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / "proj" / path).write_text(text, encoding="utf-8")
    manifest, asked = tmp_path / "out" / "manifest.sqlite", {}
    snapshot.read_project(tmp_path / "proj", manifest)

    def runner(commands):
        listing = {"returncode": 0, "stdout": "", "stderr": ""}
        for one in commands:
            if one["argv"][0] == "sh":
                asked[one["argv"][3]] = [arg.partition(":")[2] for arg in one["argv"] if arg.startswith("-getItem:")]
        return [answers[one["argv"][3]] if one["argv"][0] == "sh" else listing for one in commands]
    return premap.write(manifest, sources=(premap.project_files, dotnet), runner=runner), asked


def test_a_global_package_reference_is_a_package_of_each_project_that_msbuild_gives_it(tmp_path):
    """NuGet.targets, a file of the .NET SDK, makes a reference and a version of each `GlobalPackageReference` where
    `RestoreEnableGlobalPackageReference` is not false. The file that writes the item declares the package, at the
    version that only the evaluation states; the projects that got the reference use it."""
    item = ("Example.Analyzer", CENTRAL, {"Version": "2.26.1"})
    given = evaluated(GlobalPackageReference=[item], PackageVersion=[("Example.Analyzer", NUGET, {"Version": "2.26.1"})],
                      PackageReference=[("Example.Analyzer", NUGET, {"Version": "", "PrivateAssets": "All"})])
    record, asked = evaluate(tmp_path, {
        "Directory.Packages.props": "<Project>\n<PropertyGroup><ToolVersion>2.26.1</ToolVersion></PropertyGroup>\n"
                                    '<ItemGroup><GlobalPackageReference Include="Example.Analyzer" '
                                    'Version="$(ToolVersion)" /></ItemGroup></Project>\n',
        **{f"src/{name}/{name}.csproj": '<Project Sdk="Microsoft.NET.Sdk" />\n' for name in ("App", "Lib", "Off")},
    }, {"App.csproj": given, "Lib.csproj": given, "Off.csproj": evaluated(GlobalPackageReference=[item])})
    assert [(p["name"], p["declared_in"], p["version"], p["used_in"]) for p in record["packages"]] == [
        ("Example.Analyzer", "Directory.Packages.props#L3", "2.26.1", ["src/App/App.csproj", "src/Lib/Lib.csproj"])]
    assert all("GlobalPackageReference" in items for items in asked.values())


def test_a_reference_has_the_version_that_msbuild_evaluates_from_the_expression_its_project_writes(tmp_path):
    """`Example.Library` has the value of a property that another file sets. What the .NET SDK adds for itself is no
    request of the project, and central package management keeps its own file. No file writes a
    `GlobalPackageReference`: MSBuild is asked for none."""
    path, project = "src/App/App.csproj", "/work/src/App/App.csproj"
    record, asked = evaluate(tmp_path, {
        "Directory.Packages.props": '<Project><ItemGroup><PackageVersion Include="Example.Central" Version="4.0.0" />'
                                    "</ItemGroup></Project>\n",
        path: '<Project Sdk="Microsoft.NET.Sdk">\n<ItemGroup>\n'
              '<PackageReference Include="Example.Library" VersionOverride="$(LibraryVersion)" />\n'
              '<PackageReference Include="Example.Central" />\n</ItemGroup></Project>\n',
    }, {"App.csproj": evaluated(
        PackageVersion=[("Example.Central", CENTRAL, {"Version": "4.0.0"})],
        PackageReference=[("Example.Library", project, {"VersionOverride": "1.2.3-rc.1"}), ("Example.Central", project, {}),
                          ("Microsoft.NET.ILLink.Tasks", "/usr/share/dotnet/sdk/10.0.404/Sdk.targets", {"Version": "10.0.4"})])})
    assert sorted((p["name"], p["declared_in"], p["version"], p.get("used_in")) for p in record["packages"]) == [
        ("Example.Central", "Directory.Packages.props#L1", "4.0.0", [f"{path}#L4"]),
        ("Example.Library", f"{path}#L3", "1.2.3-rc.1", None)]
    assert asked == {"App.csproj": list(dotnet.ITEMS)}


def test_a_reference_has_the_version_that_another_file_gives_it(tmp_path):
    """Without NuGet's own central management a file that every project imports can state the versions, as `Packages.props`
    does for the SDK Microsoft.Build.CentralPackageVersions. Only the evaluation joins them: the project declares a package
    with no version. One that the project writes stays with the reader of the file."""
    path, project = "src/App/App.csproj", "/work/src/App/App.csproj"
    given = evaluated(PackageReference=[("Example.Library", project, {"Version": "1.2.3"}), ("Example.Own", project, {"Version": "4.0.0"})])
    given["stdout"] = given["stdout"].replace('"ManagePackageVersionsCentrally": "true"', '"ManagePackageVersionsCentrally": ""')
    record, _ = evaluate(tmp_path, {
        "Packages.props": '<Project><ItemGroup><PackageReference Update="Example.Library" Version="1.2.3" /></ItemGroup></Project>\n',
        path: '<Project Sdk="Microsoft.NET.Sdk">\n<Sdk Name="Example.Versions" Version="2.1.3" />\n<ItemGroup>\n'
              '<PackageReference Include="Example.Library" />\n<PackageReference Include="Example.Own" Version="4.0.0" />\n'
              "</ItemGroup></Project>\n"}, {"App.csproj": given})
    assert sorted((p["name"], p["declared_in"], p.get("version"), len(p["sources"])) for p in record["packages"]) == [
        ("Example.Library", f"{path}#L4", "1.2.3", 2), ("Example.Own", f"{path}#L5", "4.0.0", 1)]


@pytest.mark.parametrize("version,shared,project", [
    ("2.0.0", "2.0.0", '<Project>\n<ItemGroup><PackageReference Include="Example.Library" />'
                       '<PackageReference Include="Example.Other" Version="12.0.0" /></ItemGroup></Project>\n'),
    ("1.0", "1.0", '<?xml version="1.0"?>\n<Project><ItemGroup><PackageReference Include="Example.Library" /></ItemGroup></Project>\n'),
    ("3.1.0", "3.1.0", "<Project><PropertyGroup><Version>3.1.0</Version></PropertyGroup>\n"
                       '<ItemGroup><PackageReference Include="Example.Library" /></ItemGroup></Project>\n'),
    # What the project writes last is no version of another file: its reader has it.
    ("1.5.0", None, '<Project><ItemGroup><PackageReference Include="Example.Library" Version="1.0.0" />\n'
                    '<PackageReference Update="Example.Library" Version="1.5.0" /></ItemGroup></Project>\n'),
    # MSBuild has the last word where the file of the project says another version.
    ("2.0.0", "2.0.0", '<Project>\n<ItemGroup><PackageReference Include="Example.Library" Version="1.0.0" /></ItemGroup></Project>\n'),
], ids=["part of another version", "the xml declaration", "the version of the project", "updated in the project", "updated elsewhere"])
def test_the_version_of_a_reference_is_compared_with_its_item_and_not_with_the_text(tmp_path, version, shared, project):
    path = "src/App/App.csproj"
    given = evaluated(PackageReference=[("Example.Library", f"/work/{path}", {"Version": version})])
    given["stdout"] = given["stdout"].replace('"ManagePackageVersionsCentrally": "true"', '"ManagePackageVersionsCentrally": ""')
    files = {path: project, **({"Packages.props": '<Project><ItemGroup><PackageReference Update="Example.Library" '
                                                  f'Version="{shared}" /></ItemGroup></Project>\n'} if shared else {})}
    record, _ = evaluate(tmp_path, files, {"App.csproj": given})
    [row] = [p for p in record["packages"] if p["name"] == "Example.Library"]
    assert (row["declared_in"], row["version"]) == (f"{path}#L2", version)


NET8, NET9 = "'$(TargetFramework)' == 'net8.0'", "'$(TargetFramework)' == 'net9.0'"


@pytest.mark.parametrize("central", [True, False], ids=["central", "own"])
@pytest.mark.parametrize("written,version,said", [
    ([("8.0.1", NET8), ("9.0.0", NET9)], "9.0.0", [("9.0.0", NET9), ("8.0.1", NET8)]),
    ([("$(KitVersion)", NET8), ("9.0.0", NET9)], "8.0.7", [("8.0.7", NET8), ("9.0.0", NET9)]),
    # MSBuild says the version and not which of the two gave it.
    ([("$(Kit8)", NET8), ("$(Kit9)", NET9)], "8.0.7", [("8.0.7", None), (None, NET8), (None, NET9)]),
], ids=["the one it writes", "the only expression", "one of two expressions"])
def test_an_evaluated_version_has_the_condition_that_gave_it_where_one_alone_can(tmp_path, central, written, version, said):
    path, project = "src/App/App.csproj", "/work/src/App/App.csproj"
    kind, file = ("PackageVersion", "Directory.Packages.props") if central else ("PackageReference", path)
    rows = "".join(f'<{kind} Include="Example.Kit" Version="{one}" Condition="{condition}" />\n' for one, condition in written)
    given = (evaluated(PackageVersion=[("Example.Kit", CENTRAL, {"Version": version})], PackageReference=[("Example.Kit", project, {})])
             if central else evaluated(PackageReference=[("Example.Kit", project, {"VersionOverride": version})]))
    record, _ = evaluate(tmp_path, {path: '<Project><ItemGroup><PackageReference Include="Example.Kit" /></ItemGroup></Project>\n',
                                    file: f"<Project><ItemGroup>\n{rows}</ItemGroup></Project>\n"}, {"App.csproj": given})
    held = [p for p in record["packages"] if p["declared_in"].split("#")[0] == file]
    if central:
        said = [row for row in said if row[0]]  # the join folds the rows without a version into the one that is used
    assert [(p.get("version"), p.get("target")) for p in held] == said and not [p for p in held if p.get("conflicts")]
    assert ["used_in" in p for p in held] == [central, *[False] * (len(said) - 1)]


def outer(answer):
    """The same evaluation as the outer build of two target frameworks, in the form of the recorded ones: the inner
    builds say nothing of their packages."""
    data = json.loads(answer["stdout"])
    data["Properties"] |= {"TargetFramework": "", "TargetFrameworks": "net8.0;net9.0", "IsCrossTargetingBuild": "true"}
    inner = json.dumps({"Properties": {"OutputType": "Library", "TargetPlatformIdentifier": ""}, "Items": {"FrameworkReference": []}})
    return {**answer, "stdout": json.dumps(data) + "".join(f"\n{dotnet.INNER}{one}\n{inner}" for one in ("net8.0", "net9.0"))}


@pytest.mark.parametrize("build,own,central", [
    (lambda answer: answer, [("1.0.0", None)], [("1.0.0", None, True)]),
    (outer, [(None, None)], [("$(KitVersion)", None, True)])], ids=["one framework", "two frameworks"])
def test_a_version_that_only_the_outer_build_evaluates_is_none_of_the_project(tmp_path, build, own, central):
    """`KitVersion` is 1.0.0 without a target framework and another one in each inner build, which NuGet restores.
    Example.Own has it from the project and Example.Kit from the central file."""
    path, project = "src/App/App.csproj", "/work/src/App/App.csproj"
    record, _ = evaluate(tmp_path, {
        "Directory.Packages.props": '<Project><ItemGroup><PackageVersion Include="Example.Kit" Version="$(KitVersion)" />'
                                    "</ItemGroup></Project>\n",
        path: '<Project><ItemGroup><PackageReference Include="Example.Own" VersionOverride="$(KitVersion)" />'
              '<PackageReference Include="Example.Kit" /></ItemGroup></Project>\n',
    }, {"App.csproj": build(evaluated(
        PackageVersion=[("Example.Kit", CENTRAL, {"Version": "1.0.0"})],
        PackageReference=[("Example.Own", project, {"VersionOverride": "1.0.0"}), ("Example.Kit", project, {})]))})
    rows = {name: [(p.get("version"), p.get("target"), *([f"{path}#L1" in p["used_in"]] if "used_in" in p else []))
                   for p in record["packages"] if p["name"] == name] for name in ("Example.Own", "Example.Kit")}
    assert rows == {"Example.Own": own, "Example.Kit": central}


def test_a_project_with_two_frameworks_uses_the_central_version_of_each(tmp_path):
    """The outer build holds the version of neither: no condition of the file is true without a target framework."""
    path, project = "src/App/App.csproj", "/work/src/App/App.csproj"
    record, _ = evaluate(tmp_path, {
        "Directory.Packages.props": "<Project><ItemGroup>\n"
                                    f'<PackageVersion Include="Example.Kit" Version="8.0.1" Condition="{NET8}" />\n'
                                    f'<PackageVersion Include="Example.Kit" Version="9.0.0" Condition="{NET9}" />\n'
                                    '<PackageVersion Include="Example.Kit" Version="1.0.0" Condition="\'$(TargetFramework)\' == \'\'" />\n'
                                    "</ItemGroup></Project>\n",
        path: '<Project><ItemGroup><PackageReference Include="Example.Kit" /></ItemGroup></Project>\n',
    }, {"App.csproj": outer(evaluated(
        PackageVersion=[("Example.Kit", CENTRAL, {"Version": "1.0.0"})], PackageReference=[("Example.Kit", project, {})]))})
    held = {(p["version"], p["target"]) for p in record["packages"] if p.get("used_in")}
    assert held == {("8.0.1", NET8), ("9.0.0", NET9), ("1.0.0", "'$(TargetFramework)' == ''")}
    assert not [p for p in record["packages"] if p.get("conflicts")]


def test_central_versions_too_many_for_each_project_to_repeat_stay_with_their_file(tmp_path):
    """The project asks for the package, and none of its versions is given to it by chance."""
    path, project = "src/App/App.csproj", "/work/src/App/App.csproj"
    conditions = [f"'$(Kit)' == '{i}'" for i in range(40)]
    record, _ = evaluate(tmp_path, {
        "Directory.Packages.props": "<Project><ItemGroup>" + "".join(
            f'<PackageVersion Include="Example.Kit" Version="1.0.{i}" Condition="{condition}" />'
            for i, condition in enumerate(conditions)) + "</ItemGroup></Project>\n",
        path: '<Project><ItemGroup><PackageReference Include="Example.Kit" /></ItemGroup></Project>\n',
    }, {"App.csproj": outer(evaluated(
        PackageVersion=[("Example.Kit", CENTRAL, {"Version": "1.0.0"})], PackageReference=[("Example.Kit", project, {})]))})
    rows = [(p["declared_in"], p.get("version"), p.get("target"), p.get("used_in")) for p in record["packages"]]
    assert sorted(rows, key=str) == sorted([(f"{path}#L1", None, None, None), *(
        ("Directory.Packages.props#L1", f"1.0.{i}", condition, None) for i, condition in enumerate(conditions))], key=str)


def test_the_shared_frameworks_msbuild_evaluates_are_packages_of_the_file_that_defines_them(tmp_path):
    """MSBuild's evaluation holds each project's `FrameworkReference` items: the base SDK's `Microsoft.NETCore.App`
    and the Web SDK's `Microsoft.AspNetCore.App`, which no project file writes, belong to the project file; the one
    `Lib` writes keeps its line. `Api`, of the Web SDK with one value in `TargetFrameworks`, is evaluated as MSBuild's
    outer build, which holds none: its inner build's are its own. The Blazor WebAssembly SDK references nothing of its
    own: `Client`'s packages are those its file writes, with their versions and lines. The one
    `src/Services/Directory.Build.props` writes is its fact, used in the two projects whose evaluation holds it."""
    record = build(tmp_path, "sdk-frameworks")
    assert sorted((p["name"], p["declared_in"], p.get("used_in")) for p in record["packages"]) == [
        ("Microsoft.AspNetCore.App", "src/Api/Api.csproj", None),
        ("Microsoft.AspNetCore.App", "src/Lib/Lib.csproj", None),
        ("Microsoft.AspNetCore.App", "src/Services/Directory.Build.props",
         ["src/Services/Billing/Billing.csproj", "src/Services/Orders/Orders.csproj"]),
        ("Microsoft.AspNetCore.App", "src/Web/Web.csproj", None),
        ("Microsoft.NETCore.App", "src/Api/Api.csproj", None),
        ("Microsoft.NETCore.App", "src/Client/Client.csproj", None),
        ("Microsoft.NETCore.App", "src/Lib/Lib.csproj", None),
        ("Microsoft.NETCore.App", "src/Services/Billing/Billing.csproj", None),
        ("Microsoft.NETCore.App", "src/Services/Orders/Orders.csproj", None),
        ("Microsoft.NETCore.App", "src/Web/Web.csproj", None)]
    [api] = [u for u in record["units"] if u["name"] == "Api"]
    assert api["config"] == {"type": "Exe", "target_frameworks": ["net8.0"]}
    assert not [g for g in record["gaps"] if g["kind"].startswith("model_")]
    assert all(p["sources"] == [LABEL] and "version" not in p for p in record["packages"])
    readers = tuple(s for s in premap.SOURCES if not hasattr(s, "commands"))
    joined = build(tmp_path / "joined", "sdk-frameworks", sources=(*readers, dotnet))
    found = {(p["name"], p["declared_in"]): p.get("version") for p in joined["packages"] if "Client" in p["declared_in"]
             or p["name"] == "Microsoft.AspNetCore.App"}
    assert found == {("Microsoft.AspNetCore.App", "src/Api/Api.csproj"): None,
                     ("Microsoft.AspNetCore.App", "src/Lib/Lib.csproj#L6"): None,
                     ("Microsoft.AspNetCore.App", "src/Web/Web.csproj"): None,
                     ("Microsoft.NETCore.App", "src/Client/Client.csproj"): None,
                     ("Microsoft.AspNetCore.Components.WebAssembly", "src/Client/Client.csproj#L7"): "8.0.11",
                     ("Microsoft.AspNetCore.Components.WebAssembly.DevServer", "src/Client/Client.csproj#L8"): "8.0.11",
                     ("Microsoft.AspNetCore.App", "src/Services/Directory.Build.props#L4"): None}


def test_each_project_a_shared_directory_build_props_reaches_depends_on_its_shared_framework(tmp_path):
    """`src/Services/Directory.Build.props` references Microsoft.AspNetCore.App for each project under it: the modules
    of Billing and Orders, whose evaluations hold it, depend on the package as Api, Lib and Web do; Client does not."""
    from daodan.core import modules

    readers = tuple(s for s in premap.SOURCES if not hasattr(s, "commands"))
    record = build(tmp_path, "sdk-frameworks", sources=(*readers, dotnet))
    graph = modules.sync_with_premap(tmp_path / "out" / "manifest.sqlite", record)
    assert sorted(m["id"] for m in graph["modules"] if "Microsoft.AspNetCore.App" in m["external"]) == [
        "api", "billing", "lib", "orders", "web"]


def test_an_inner_build_msbuild_cannot_evaluate_is_a_gap_and_the_project_keeps_the_others():
    """The command ends at the first inner build that fails, with its status, MSBuild's error in stderr: the project is
    the outer build's, the shared frameworks of the inner builds before it are kept, and the failed one is a gap that
    names its target framework."""
    from types import SimpleNamespace

    stored = json.loads((ANSWERS / "sdk-frameworks.json").read_text(encoding="utf-8"))
    [api] = [run for run in stored["runs"] if run["command"]["argv"][3:4] == ["Api.csproj"]]
    error = ('/work/src/Api/Api.csproj(5,3): error MSB4019: The imported project "/work/src/Api/net9.props" was not'
             ' found.')
    failed = {**api["result"], "returncode": 1, "stdout": api["result"]["stdout"] + f"{dotnet.INNER}net9.0\n",
              "stderr": error}
    context = SimpleNamespace(inventory=SimpleNamespace(files=["src/Api/Api.csproj"]))
    result = dotnet.read(context, [api["command"]], [failed])
    assert [u["name"] for u in result["facts"]["units"]] == ["Api"]
    assert sorted(p["name"] for p in result["facts"]["packages"]) == [
        "Microsoft.AspNetCore.App", "Microsoft.NETCore.App"]
    [gap] = result["gaps"]
    assert (gap["kind"], gap["path"]) == ("model_failed", "src/Api/Api.csproj") and gap["remedy"]
    assert gap["detail"].startswith("dotnet msbuild -property:TargetFramework=net9.0: ") and "MSB4019" in gap["detail"]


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
    commands = [c for c in dotnet.commands(context) if c["argv"][1] != "nuget"]  # no package source matters here
    projects = [f"{c['cwd']}/{c['argv'][2 if c['argv'][1] == 'sln' else 3]}" for c in commands]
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
