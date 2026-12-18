"""Source: MSBuild's own evaluation of each .NET project, `dotnet msbuild -getProperty -getItem`.

`commands` describes, for the execution of Daodan's container, one evaluation per project file
(`.csproj`, `.fsproj`, `.vbproj`) with the .NET SDK Daodan carries: MSBuild imports `Directory.Build.props`,
`Directory.Build.targets`, `Directory.Packages.props` and the SDK, expands every property, and prints as JSON the
properties and items asked, without a restore or a build. Evaluating runs the project's MSBuild logic (property
functions, imports). `read` turns each project into a `dotnet-project` unit named by its `AssemblyName`, rooted at
its folder, with the project file as manifest, the projects its `ProjectReference` items reach as edges (also
through a property only the evaluation expands), its `Compile` items' folders as source roots, its
`OutputType` and target frameworks in `config`, and as registries the origins of the package sources NuGet restores
it from: those of the nuget.config of each folder from the root down to the project's, read from the file, a
`<clear />` dropping the ones above, a disabled source left out, one whose value names an environment variable a
`manifest_partial` gap (NuGet expands it at the restore). With central package management
(`ManagePackageVersionsCentrally`), a `PackageReference` without a version of its own takes the `PackageVersion` of the
same name the evaluation holds: one `packages` fact per package and file that defines it (each item's
`DefiningProjectFullPath`), with its `Version` and, in `used_in`, the project files whose references take it. An
evaluation that failed is a `model_failed` gap. A project whose evaluated `OutputType` is `Exe` is a start,
`dotnet run --project <file>` in its folder, declared by its project file; no port, no surface, no build first
(`dotnet run` builds). The Web SDK needs no property of its own: it sets `OutputType` to `Exe` where the project writes
none, and the evaluation gives that value (`UsingMicrosoftNETSdkWeb` would add no project that runs: one of the Web SDK
that writes `Library` does not run). A test project (a `PackageReference` to `TEST_SDK`, the package `dotnet test`
needs; its `IsTestProject` comes from the package's props, which an evaluation without a restore lacks) is a `tests` entry,
`dotnet test` in the nearest folder at or above it that holds one solution file (`SOLUTIONS`), declared by it: the
SDK's command there runs that solution's test projects, which reference the projects they test; with none, in the
project's folder, declared by its project file.
"""
from __future__ import annotations

import json
import posixpath
from pathlib import Path, PurePosixPath
import xml.etree.ElementTree as ET

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand

from daodan.core.premap.origins import disk_text, origin
from daodan.core.test_runners import DOTNET_RUNNER

NAME, VERSION, RANK = "dotnet", "10.0.404", "model"  # the .NET SDK Daodan carries
CACHE_KEYS = ("dotnet-solutions-v4",)
DOWNLOAD = (("https://builds.dotnet.microsoft.com/dotnet/Sdk/10.0.404/dotnet-sdk-10.0.404-linux-x64.tar.gz",
             "577d0eb17fec33d029104c5c63a1ab0accc3e28776274abef2218dbac5af18d2109b5406d26b31d76f5c245215e3ba0926a94c20"
             "246c672c41847c9e1eb1dc50"),)  # sha512, as Microsoft publishes it
PROJECTS = (".csproj", ".fsproj", ".vbproj")
PROPERTIES = ("AssemblyName", "OutputType", "TargetFramework", "TargetFrameworks", "ManagePackageVersionsCentrally")
SOLUTIONS = (".sln", ".slnx")  # what `dotnet sln list` reads, and `dotnet test` runs where a folder holds one
TEST_SDK = "microsoft.net.test.sdk"  # the package that makes a project one `dotnet test` runs (VSTest), case folded
ITEMS = ("ProjectReference", "Compile", "PackageReference", "PackageVersion")
ENV = {"DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1", "DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "1",
       "DOTNET_SYSTEM_GLOBALIZATION_INVARIANT": "1", "DOTNET_CLI_HOME": "/tmp/daodan-dotnet",
       "MSBUILDDISABLENODEREUSE": "1"}


def _folder(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def commands(context: FactContext) -> list[NativeCommand] | None:
    projects = sorted((rel for rel in context.inventory.files if PurePosixPath(rel).suffix.lower() in PROJECTS),
                      key=lambda r: (r.count("/"), r))
    queries = [{"tool": "dotnet", "argv": ["dotnet", "msbuild", PurePosixPath(rel).name, "-nologo",
                                        *(f"-getProperty:{p}" for p in PROPERTIES), *(f"-getItem:{i}" for i in ITEMS)],
             "cwd": _folder(rel), "env": ENV, "phase": "execute"} for rel in projects]
    queries.extend({"tool": NAME, "argv": ["dotnet", "sln", PurePosixPath(path).name, "list"],
                    "cwd": _folder(path), "env": ENV, "phase": "execute"}
                   for path in sorted(context.inventory.files) if PurePosixPath(path).suffix.lower() in SOLUTIONS)
    return queries or None


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    root = next((r["root"] for r in results if r.get("root")), "/")
    evaluated, gaps, workspaces = {}, [], []

    def rel(path: str) -> str | None:
        value = posixpath.relpath(posixpath.normpath(path.replace("\\", "/")), root)
        return None if value.startswith("..") else value

    for command, result in zip(commands, results):
        manifest = posixpath.join(command["cwd"], command["argv"][2]).removeprefix("./")
        text = (result["stdout"] or "").strip()
        if command["argv"][1] == "sln":
            # The SDK prints a localized heading, a dashed rule and one solution-relative path per row.
            lines = text.splitlines()
            start = next((i + 1 for i, line in enumerate(lines) if line and set(line.strip()) == {"-"}), None)
            if result["returncode"] or start is None:
                gaps.append({"kind": "model_failed", "path": manifest,
                             "detail": f"dotnet sln list: {(result['stderr'] or text or 'no project list')[-300:]}",
                             "remedy": "Check the solution with dotnet sln list in the container."})
                continue
            projects = [posixpath.normpath(posixpath.join(command["cwd"], line.strip().replace("\\", "/")))
                        for line in lines[start:] if PurePosixPath(line.strip()).suffix.lower() in PROJECTS]
            workspaces.append({"tool": NAME, "root": command["cwd"], "manifest": manifest,
                               "projects": projects, "members": sorted({_folder(p) for p in projects})})
            continue
        if result["returncode"] != 0 or not text.startswith("{"):
            gaps.append({"kind": "model_failed", "path": manifest,
                         "detail": f"dotnet msbuild: {(text or result['stderr'] or '').strip()[-300:]}",
                         "remedy": "Check the .NET SDK, project imports and MSBuild diagnostics."})
            continue
        try:
            evaluated[manifest] = json.loads(text)
        except ValueError as error:
            gaps.append({"kind": "model_failed", "path": manifest, "detail": f"MSBuild JSON: {error}",
                         "remedy": "Check the MSBuild output for this project."})
    names = {m: (e["Properties"].get("AssemblyName") or PurePosixPath(m).stem) for m, e in evaluated.items()}
    solutions: dict[str, list[str]] = {}
    for file in sorted(context.inventory.files):
        if PurePosixPath(file).suffix.lower() in SOLUTIONS:
            solutions.setdefault(_folder(file), []).append(file)
    units, central, starts, tests = [], {}, [], {}
    for manifest, data in evaluated.items():
        properties, items = data["Properties"], data.get("Items", {})
        if any(item["Identity"].casefold() == TEST_SDK for item in items.get("PackageReference", [])):
            folder = _folder(manifest)
            above = [folder, *(parent.as_posix() for parent in PurePosixPath(folder).parents)]
            held = next((solutions[one] for one in above if len(solutions.get(one, ())) == 1), [manifest])
            tests.setdefault(_folder(held[0]), {"root": _folder(held[0]), "runner": DOTNET_RUNNER,
                                                "declared_in": held[0]})
        if (properties.get("OutputType") or "").casefold() == "exe":
            starts.append({"root": _folder(manifest), "mode": "run", "runner": "dotnet",
                           "argv": ["dotnet", "run", "--project", PurePosixPath(manifest).name], "declared_in": manifest,
                           "port": None, "needs_build": False})
        sources = {p for item in items.get("Compile", []) for p in [rel(item["FullPath"])] if p}
        edges = set()
        for item in items.get("ProjectReference", []):
            path = rel(item["FullPath"])
            if path in names:
                edges.add(names[path])
            else:
                gaps.append({"kind": "dependency_unresolved", "path": manifest,
                             "detail": f"MSBuild reference to {path or item.get('Identity', 'an external project')}",
                             "cause": "referenced project was outside the snapshot or could not be evaluated",
                             "remedy": "Include the referenced project and resolve its MSBuild diagnostics."})
        frameworks = [f for f in (properties.get("TargetFrameworks") or properties.get("TargetFramework") or
                                  "").split(";") if f]
        config = {key: value for key, value in (("type", properties.get("OutputType")),
                                                ("target_frameworks", frameworks)) if value}
        feeds = _feeds(context, _folder(manifest), gaps)
        units.append({"name": names[manifest], "kind": "dotnet-project", "root": _folder(manifest),
                      "manifest": manifest, "source_roots": sorted({_folder(s) for s in sources}),
                      "depends_on": sorted(edges), "config": config, **({"registries": feeds} if feeds else {})})
        if (properties.get("ManagePackageVersionsCentrally") or "").lower() != "true":
            continue
        versions = {item["Identity"].casefold(): item for item in items.get("PackageVersion", [])}
        for item in items.get("PackageReference", []):
            written = versions.get(item["Identity"].casefold())
            if written is None or item.get("Version") or item.get("VersionOverride"):
                continue  # a version of its own: the project file declares the package
            where, user = rel(written["DefiningProjectFullPath"]), rel(item["DefiningProjectFullPath"])
            if where and user:
                fact = central.setdefault((written["Identity"].casefold(), where), {
                    "ecosystem": "nuget", "name": written["Identity"], "declared_in": where,
                    **({"version": written["Version"]} if written.get("Version") else {}), "used_in": []})
                if user not in fact["used_in"]:
                    fact["used_in"].append(user)
    packages = [{**fact, "used_in": sorted(fact["used_in"])} for fact in central.values()]
    facts = {**({"workspace": workspaces} if workspaces else {}), **({"units": units} if units else {}), **({"packages": packages} if packages else {}),
             **({"starts": starts} if starts else {}), **({"tests": sorted(tests.values(), key=lambda t: t["root"])}
                                                         if tests else {})}
    return {"facts": facts, "gaps": gaps}


CONFIGS = ("nuget.config", "NuGet.config", "NuGet.Config")  # the names NuGet looks for on Linux


def _feeds(context, folder: str, gaps: list[dict]) -> list[str]:
    """The package sources of the nuget.config files from the root down to `folder`. A file Daodan cannot read or whose
    XML does not parse is a gap, and so is a source whose value names an environment variable (`%NAME%`), which only
    NuGet expands, at the restore: its host is not known."""
    # `dotnet nuget list source` (evaluated) would merge them in the container, but with the container's own user
    # NuGet.Config (nuget.org) merged in, and one more container command per folder: NuGet's documented merge is here.
    sources, disabled = {}, set()
    parts = [] if folder == "." else folder.split("/")
    for depth in range(len(parts) + 1):
        here = "/".join(parts[:depth]) or "."
        # the first of the names that exists, as NuGet takes it (one file, where the file system ignores case)
        path = next((rel for name in CONFIGS for rel in [name if here == "." else f"{here}/{name}"]
                     if (Path(context.root) / rel).is_file()), None)
        text = disk_text(context, path, gaps) if path else None
        try:
            tree = ET.fromstring(text) if text else None
        except ET.ParseError as error:
            gap = {"kind": "manifest_unreadable", "path": path, "detail": f"nuget.config: {error}",
                   "remedy": "Fix the XML of the NuGet configuration: its package sources are not known."}
            if gap not in gaps:
                gaps.append(gap)
            tree = None
        if tree is None:
            continue
        for node in tree.find("packageSources") if tree.find("packageSources") is not None else ():
            if node.tag == "clear":
                sources.clear()
            elif node.tag == "add" and node.get("key"):
                sources[node.get("key")] = (node.get("value") or "", path)
        disabled |= {node.get("key") for node in tree.iterfind("disabledPackageSources/add")
                     if (node.get("value") or "").lower() == "true"}
    feeds = set()
    for key, (value, where) in sources.items():
        if key in disabled:
            continue
        if found := origin(value):
            feeds.add(found)
        elif "%" in value:  # a folder source has no host and is no gap; the value is never written
            gap = {"kind": "manifest_partial", "path": where, "cause": "package source not read",
                   "detail": f"The package source {key} names an environment variable, which only NuGet expands, at "
                             "the restore: its host is not known.",
                   "remedy": "Write the source's URL in the nuget.config: the container has no variable of yours."}
            if gap not in gaps:
                gaps.append(gap)
    return sorted(feeds)
