"""Source: MSBuild's own evaluation of each .NET project, `dotnet msbuild -getProperty -getItem`.

`commands` describes, for the execution of Daodan's container, one evaluation per project file
(`.csproj`, `.fsproj`, `.vbproj`) with the .NET SDK Daodan carries: MSBuild imports `Directory.Build.props`,
`Directory.Build.targets`, `Directory.Packages.props` and the SDK, expands every property, and prints as JSON the
properties and items asked, without a restore or a build. Evaluating runs the project's MSBuild logic (property
functions, imports). In each project folder NuGet lists the package sources it restores from there
(`dotnet nuget list source`), merging its configurations as the restore does. `read` turns each project into a
`dotnet-project` unit named by its `AssemblyName`, rooted at its folder, with the project file as manifest, the
projects its `ProjectReference` items reach as edges (also through a property only the evaluation expands), its
`Compile` items' folders as source roots, its `OutputType` and target frameworks in `config`, and as registries the
origins of the enabled sources NuGet lists for its folder (the nuget.config of that folder and of each above it,
`<clear />` and disabled sources applied, and the container's user configuration, nuget.org's). A source whose host
names an environment variable NuGet did not expand is a `manifest_partial` gap, a listing that failed a
`model_failed` gap of the folder. With central package management
(`ManagePackageVersionsCentrally`), a `PackageReference` without a version of its own takes the `PackageVersion` of the
same name the evaluation holds: one `packages` fact per package and file that defines it (each item's
`DefiningProjectFullPath`), with its `Version` and, in `used_in`, the project files whose references take it. So has
each `GlobalPackageReference`, of which NuGet's targets make a reference and its version in every project: where a
Directory.Packages.props writes one, the evaluation is asked for these items too, as they alone say which file defines
them. A version that the project file writes is for its reader to declare (`project_files`, by the same
`package_items`). Where the file writes an expression or one version for each condition, or another file gives the
version to its reference (`PackageReference Update`), the fact has the one MSBuild evaluates, with the condition
(`target`) that gives it. NuGet restores a project with several target frameworks from its inner builds (below), which
are not asked for their packages: its facts have the versions that the files write, one for each condition. Each
`FrameworkReference` the evaluation holds, the shared framework a project references itself or through its SDK (the
base SDK's `Microsoft.NETCore.App`, the Web SDK's `Microsoft.AspNetCore.App`), is a `packages` fact of the file that
defines it, the project file where that is the SDK's own; where that is a file the project imports (a
`Directory.Build.props`), `used_in` names each project file whose evaluation holds it. A project that sets
`TargetFrameworks` (one value included)
is evaluated outside them, MSBuild's outer build (`IsCrossTargetingBuild`), where its SDK references none and globs
no `Compile` item: the same command evaluates the `FrameworkReference` items of each inner build, with that
`TargetFramework`, as MSBuild dispatches them (`EVALUATE`). An evaluation that failed is a `model_failed` gap, the
inner build's naming its target framework. A project whose evaluated `OutputType` is `Exe` is a start,
`dotnet run --project <file>` in its folder, declared by its project file; no port, its `program` the
`AssemblyName` the SDK names the executable by. One this container runs has a build of its own first, a `builds` entry
of the same project and framework (`dotnet build <file>`): `dotnet run` then finds it built, and the seconds that step 7
waits for its window or its port are not the compiler's. One whose `OutputType` is `WinExe`, the type
of a program with windows and no console, is a start on the `desktop` surface (Avalonia's template writes it for Linux
too), and so is one for the platform `Desktop` of Uno's SDK (`RUNS`). So is an `Exe` whose project file references a
package of `WINDOWS`: a program can reference it and open no window, so `reaches` says the surface is inferred
(`dynamic.app.stated`). It is on the `windows` surface where its target
framework is for Windows alone (`TargetPlatformIdentifier`: WPF, Windows Forms, the .NET Framework): the container
cannot run that one, and step 7 names it with the reason. For .NET Core 3.1 and earlier, out of support, MSBuild
answers Windows whatever the program opens its windows with: a `WinExe` there is no start. A project with several
target frameworks starts on the first its inner builds make a program of that the container runs, else on the first for
Windows where all its programs are, `--framework <name>`, which `dotnet run` requires there. The Web SDK needs no
property of its own: it sets `OutputType` to `Exe` where the project writes none, and the evaluation gives that value
(`UsingMicrosoftNETSdkWeb` would add no project that runs: one of the Web SDK that writes `Library` does not run). A
test project (a `PackageReference` to `TEST_SDK`, the package `dotnet test`
needs; its `IsTestProject` comes from the package's props, which an evaluation without a restore lacks) is a `tests` entry,
`dotnet test` in the nearest folder at or above it that holds one solution file (`SOLUTIONS`), declared by it: the
SDK's command there runs that solution's test projects, which reference the projects they test; with none, in the
project's folder, declared by its project file.
"""
from __future__ import annotations

from functools import cache
import json
import posixpath
from pathlib import PurePosixPath
import re
from xml.parsers import expat

from daodan.core.analysis_services import CommandResult, FactContext, FactResult, NativeCommand, quoted

from daodan.core.manifest_syntax import xml
from daodan.core.premap.origins import origin
from daodan.core.test_runners import DOTNET_RUNNER
from daodan.core.versions import MAX_LENGTH

NAME, VERSION, RANK = "dotnet", "10.0.404", "model"  # the .NET SDK Daodan carries
CACHE_KEYS = ("dotnet-solutions-v7", "windows-programs-v2", "package-versions-v6")
DOWNLOAD = (("https://builds.dotnet.microsoft.com/dotnet/Sdk/10.0.404/dotnet-sdk-10.0.404-linux-x64.tar.gz",
             "577d0eb17fec33d029104c5c63a1ab0accc3e28776274abef2218dbac5af18d2109b5406d26b31d76f5c245215e3ba0926a94c20"
             "246c672c41847c9e1eb1dc50"),)  # sha512, as Microsoft publishes it
PROJECTS = (".csproj", ".fsproj", ".vbproj")
PROPERTIES = ("AssemblyName", "OutputType", "TargetFramework", "TargetFrameworks", "ManagePackageVersionsCentrally",
              "IsCrossTargetingBuild", "TargetPlatformIdentifier")
# The platforms of a build that runs on Linux: none, and Uno's, for Windows, macOS and Linux (`TargetPlatformIdentifier` in
# targets/Uno.Common.Desktop.targets, Uno.Sdk 7.0.22; https://platform.uno/docs/articles/features/using-skia-desktop.html).
RUNS = ("", "desktop")
# GirCore's packages a program makes its windows with, case folded: GTK 4's and those that bring it to the program that
# references them. Its programs are `Exe` (https://github.com/gircore/gir.core/tree/main/src, `Libs` and `Samples`).
WINDOWS = ("gircore.gtk-4.0", "gircore.adw-1", "gircore.gtksource-5", "gircore.webkit-6.0")
SOLUTIONS = (".sln", ".slnx")  # what `dotnet sln list` reads, and `dotnet test` runs where a folder holds one
# With the files MSBuild imports, where a package can be declared. `nuget.config` is left out: it can hold a password.
PROJECT_FILES = {"dotnet": (*(f"*{suffix}" for suffix in (*PROJECTS, *SOLUTIONS)), "*.props", "*.targets",
                            "global.json")}
TEST_SDK = "microsoft.net.test.sdk"  # the package that makes a project one `dotnet test` runs (VSTest), case folded
ITEMS = ("ProjectReference", "Compile", "PackageReference", "PackageVersion", "FrameworkReference")
CENTRAL, GLOBAL = "Directory.Packages.props", "GlobalPackageReference"  # GLOBAL is asked only where CENTRAL writes one
PACKAGE_ID = re.compile(r"\w+([.-]\w+)*")  # an identifier, by the rule NuGet itself has for it (`PackageIdValidator`)
INNER = "\x1d"  # starts the answer of each inner build in `EVALUATE`'s output
EVALUATE = ('o=$(dotnet msbuild "$0" -nologo "$@"); s=$?; printf "%s\\n" "$o"; [ "$s" = 0 ] || exit "$s"; for f in'
            ' $(printf "%s" "$o" | python3 -c \'import json, sys; p = json.load(sys.stdin)["Properties"];'
            ' p["IsCrossTargetingBuild"] == "true" and print(*p["TargetFrameworks"].split(";"))\');'
            ' do printf "\\035%s\\n" "$f"; dotnet msbuild "$0" -nologo -property:TargetFramework="$f"'
            ' -getProperty:OutputType -getProperty:TargetPlatformIdentifier -getItem:FrameworkReference || exit; done')
# $0: the project file, then the properties and items asked. Its evaluation; where that is MSBuild's outer build, for
# each of its `TargetFrameworks` an `INNER` line naming it, then the `FrameworkReference` items of that inner build and
# the two properties that say whether it makes a program this container runs. The first evaluation that fails ends the
# command with its status (a memory kill's 137 is the one `premap._killed` reads).
ENV = {"DOTNET_CLI_TELEMETRY_OPTOUT": "1", "DOTNET_NOLOGO": "1", "DOTNET_SKIP_FIRST_TIME_EXPERIENCE": "1",
       "DOTNET_SYSTEM_GLOBALIZATION_INVARIANT": "1", "DOTNET_CLI_HOME": "/tmp/daodan-dotnet",
       "MSBUILDDISABLENODEREUSE": "1"}


def _folder(rel: str) -> str:
    return PurePosixPath(rel).parent.as_posix() if "/" in rel else "."


def _condition(node) -> str | None:
    """What a `Condition` says: None for never, "" for always, or the text that only MSBuild evaluates."""
    said = (node.get("Condition") or "").strip()
    return {"true": "", "'true'": "", "false": None, "'false'": None}.get(said.casefold(), said)


def both(outer: str | None, inner: str) -> str | None:
    """One condition for two, "" where there is none, or None for one longer than any version that Daodan reads
    (`MAX_LENGTH`): a group's goes with each package in it, and the facts would grow with the square of the file."""
    if outer is None:
        return None
    whole = f"({outer}) and ({inner})" if outer and inner else outer or inner
    return whole if len(whole) <= MAX_LENGTH else None


def shared_versions(rows: list[dict]) -> list[dict]:
    """The rows of a central file for one package, which each project that references it repeats: none where their conditions
    are together longer than one can be (`both`), or the facts would grow with the projects times the versions."""
    return rows if sum(len(row.get("target", "")) for row in rows) <= MAX_LENGTH else []


def _item_groups(project):
    """Each `ItemGroup` that an evaluation reads, in the order of the file, with the condition of the group and of the
    branches that hold it (`both`). A target makes its items when it runs."""
    pending = [(node, "") for node in reversed(project)]
    while pending:
        node, around = pending.pop()
        if node.tag == "ItemGroup" and (own := _condition(node)) is not None:
            yield node, both(around, own)
        elif node.tag == "Choose":
            # MSBuild takes the first branch whose condition holds. Each has the condition that it writes here, and the
            # last one, which writes none, the negation of the others.
            held, others = [], []
            for branch in node:
                own = {"When": _condition(branch), "Otherwise": ""}.get(branch.tag)
                if own is None:
                    continue
                inside = both(around, own or " and ".join(others))
                held += [(child, inside) for child in branch]
                if not own:
                    break
                others.append(f"!({own})")
            pending += reversed(held)


def _versions(node) -> dict[str, str | None]:
    """The versions that an item states, as the file writes them, by the condition of their own element: "" for one without, or
    None there where the item has none, as the package is asked for all the same. One naming an MSBuild property (`$(`) has
    the value that only MSBuild's evaluation states. MSBuild reads the attribute, then the child elements, and the last one
    whose condition holds wins. NuGet takes a `VersionOverride` before a `Version`."""
    found = {"": None}
    for field in ("Version", "VersionOverride"):
        elements = ((_condition(child), child.text) for child in node if child.tag == field)
        for condition, text in (("", node.get(field)), *elements):
            if condition is None or not (text or "").strip():
                continue
            if not condition:
                found.clear()
            found[condition] = text.strip()
    return found


def _unmanaged(project) -> bool:
    """Whether the file always turns central package management off: NuGet then takes no `GlobalPackageReference`."""
    setting = "ManagePackageVersionsCentrally"
    return {(node.text or "").strip().casefold() for node in project.iter(setting)} == {"false"} and any(
        _condition(group) == _condition(node) == ""
        for group in project.iterfind("PropertyGroup") for node in group.iterfind(setting))


def package_items(project, lines: dict, *kinds: str) -> dict[tuple[str, str], list[dict]]:
    """The items of `kinds` that a file of MSBuild states, read from its tree (`manifest_syntax.xml`): by kind and name
    (casefolded), one row for each condition, with the `version` and the condition (`target`) as the file writes them, and
    the `line`. In the order of the file, as MSBuild evaluates it, an `Update` changes the items before it, and a `Remove`
    takes them away, unless a condition leaves it to MSBuild. An `Update` has rows of its own only for a package that the
    file never includes: another file's. Of two items with one name NuGet keeps the first
    (`CheckForDuplicateNuGetItemsTask`)."""
    kinds = tuple(kind for kind in kinds if kind != GLOBAL or not _unmanaged(project))
    held: dict[tuple[str, str], dict[str, dict]] = {}  # each item's rows, by their condition
    others: set[tuple[str, str]] = set()  # the packages that only an `Update` names so far: the items of another file
    updated: dict[tuple[str, str], dict] = {}  # the last `Update` of each without one, for every row before it
    for at, (node, around) in enumerate((node, around) for group, around in _item_groups(project) for node in group):
        if node.tag not in kinds or (own := _condition(node)) is None:
            continue
        whole, update = both(around, own), not node.get("Include")
        if whole == "":
            for name in (node.get("Remove") or "").split(";"):
                held.pop((node.tag, name.strip().casefold()), None)
        stated = [(both(whole, inner), version) for inner, version in _versions(node).items()]
        conditions = [target for target, _ in stated]
        # Each package of the item repeats them: together they are no longer than one can be. An address can hold a credential,
        # as `stack_recognition` says of a declaration's. A version left without its condition would seem to hold everywhere,
        # so the package has none: "", where None asks for no version.
        if None in conditions or len("".join(conditions)) > MAX_LENGTH or "://" in str(stated):
            stated = [("", "")]
        for name in map(str.strip, (node.get("Include") or node.get("Update") or "").split(";")):
            if not PACKAGE_ID.fullmatch(name):
                continue
            key = (node.tag, name.casefold())
            rows = held.setdefault(key, {})
            if update and not rows:
                others.add(key)
            elif not update and key in others:
                others.remove(key)
                rows.clear()
            for target, version in stated:
                if version is None and (rows if update else "" in rows):
                    continue  # it asks for no more than what is there
                said = {"at": at, "version": version, "line": lines[node]}
                if update and rows and not target:
                    updated[key] = said
                elif target not in rows:
                    rows[target] = {"name": name, **said}
                elif update:
                    rows[target].update(said)
    return {key: [{"name": row["name"], "line": said["line"], **({"version": said["version"]} if said["version"] else {}),
                   **({"target": target} if target else {})}
                  for target, row in rows.items() for said in [max(row, updated.get(key, row), key=lambda one: one["at"])]]
            for key, rows in held.items()}


def _taken(rows: list[dict], version: str | None) -> dict:
    """The `version` that MSBuild evaluates, with the condition (`target`) of the row that gives it, where only one can: the
    row that writes that version, else the one whose version the file does not say, an expression or none."""
    given = [row for row in rows if row.get("version") == version] or [
        row for row in rows if "$(" in row.get("version", "$(")]
    target = given[0].get("target") if len(given) == 1 else None
    return {**({"version": version} if version else {}), **({"target": target} if target else {})}


def commands(context: FactContext) -> list[NativeCommand] | None:
    projects = sorted((rel for rel in context.inventory.files if PurePosixPath(rel).suffix.lower() in PROJECTS),
                      key=lambda r: (r.count("/"), r))
    items = (*ITEMS, *([GLOBAL] if any(GLOBAL in context.inventory.text(rel) for rel in context.inventory.files
                                       if PurePosixPath(rel).name == CENTRAL) else ()))
    queries = [{"tool": "dotnet", "argv": ["sh", "-c", EVALUATE, PurePosixPath(rel).name,
                                        *(f"-getProperty:{p}" for p in PROPERTIES), *(f"-getItem:{i}" for i in items)],
             "cwd": _folder(rel), "env": ENV, "phase": "execute"} for rel in projects]
    queries.extend({"tool": NAME, "argv": ["dotnet", "sln", PurePosixPath(path).name, "list"],
                    "cwd": _folder(path), "env": ENV, "phase": "execute"}
                   for path in sorted(context.inventory.files) if PurePosixPath(path).suffix.lower() in SOLUTIONS)
    queries.extend({"tool": NAME, "argv": ["dotnet", "nuget", "list", "source", "--format", "short"], "cwd": folder,
                    "env": ENV, "phase": "execute"} for folder in dict.fromkeys(_folder(rel) for rel in projects))
    return queries or None


def read(context: FactContext, commands: list[NativeCommand], results: list[CommandResult]) -> FactResult | None:
    root = next((r["root"] for r in results if r.get("root")), "/")
    evaluated, gaps, workspaces, registries = {}, [], [], {}

    def rel(path: str) -> str | None:
        value = posixpath.relpath(posixpath.normpath(path.replace("\\", "/")), root)
        return None if value == ".." or value.startswith("../") else value

    @cache
    def written(path: str) -> dict[tuple[str, str], list[dict]]:
        """What the file at `path` states of its packages, as `project_files` reads it: nothing where it is no XML."""
        if path not in context.inventory.headers:
            return {}
        text = context.inventory.text(path)
        try:
            return package_items(*xml(text), "PackageReference", "PackageVersion", GLOBAL)
        except (ValueError, expat.ExpatError):
            return {}

    for command, result in zip(commands, results):
        if command["argv"][1] == "nuget":
            registries[command["cwd"]] = _feeds(command["cwd"], result, gaps)
            continue
        file = command["argv"][2] if command["argv"][1] == "sln" else command["argv"][3]  # `EVALUATE`'s $0
        manifest = posixpath.join(command["cwd"], file).removeprefix("./")
        if command["argv"][1] == "sln":
            text = (result["stdout"] or "").strip()
            # The SDK prints a localized heading, a dashed rule and one solution-relative path per row.
            lines = text.splitlines()
            start = next((i + 1 for i, line in enumerate(lines) if line and set(line.strip()) == {"-"}), None)
            if result["returncode"] or start is None:
                gaps.append({"kind": "model_failed", "path": manifest,
                             "detail": f"dotnet sln list: {quoted(result['stderr'] or text or 'no project list')[-300:]}",
                             "remedy": "Check the solution with dotnet sln list in the container."})
                continue
            projects = []
            for line in lines[start:]:
                raw = line.strip().replace("\\", "/")
                if PurePosixPath(raw).suffix.lower() not in PROJECTS or posixpath.isabs(raw):
                    continue
                norm = posixpath.normpath(posixpath.join(command["cwd"], raw))
                if not norm.startswith("/") and norm != ".." and not norm.startswith("../"):
                    projects.append(norm)
            workspaces.append({"tool": NAME, "root": command["cwd"], "manifest": manifest,
                               "projects": projects, "members": sorted({_folder(p) for p in projects})})
            continue
        outer, *inner = (result["stdout"] or "").split(INNER)
        text = outer.strip()
        if (result["returncode"] and not inner) or not text.startswith("{"):
            gaps.append({"kind": "model_failed", "path": manifest,
                         "detail": f"dotnet msbuild: {quoted(text or result['stderr'])[-300:]}",
                         "remedy": "Check the .NET SDK, project imports and MSBuild diagnostics."})
            continue
        try:
            evaluated[manifest] = json.loads(text)
        except ValueError as error:
            gaps.append({"kind": "model_failed", "path": manifest, "detail": f"MSBuild JSON: {error}",
                         "remedy": "Check the MSBuild output for this project."})
            continue
        for answer in inner:
            framework, _, said = answer.partition("\n")
            try:
                built = json.loads(said)
                found = built["Items"]["FrameworkReference"]
            except ValueError:  # MSBuild wrote its error to stderr, and the command ended there
                gaps.append({"kind": "model_failed", "path": manifest,
                             "detail": f"dotnet msbuild -property:TargetFramework={framework}: "
                                       f"{quoted(said.strip() or result['stderr'])[-300:]}",
                             "remedy": "Check the .NET SDK, project imports and MSBuild diagnostics."})
                continue
            evaluated[manifest].setdefault("Items", {}).setdefault("FrameworkReference", []).extend(found)
            evaluated[manifest].setdefault("inner", []).append({**built["Properties"], "TargetFramework": framework})
    names = {m: (e["Properties"].get("AssemblyName") or PurePosixPath(m).stem) for m, e in evaluated.items()}
    solutions: dict[str, list[str]] = {}
    for file in sorted(context.inventory.files):
        if PurePosixPath(file).suffix.lower() in SOLUTIONS:
            solutions.setdefault(_folder(file), []).append(file)
    units, central, shared, own, starts, builds, tests = [], {}, {}, {}, [], [], {}
    for manifest, data in evaluated.items():
        properties, items = data["Properties"], data.get("Items", {})
        if any(item["Identity"].casefold() == TEST_SDK for item in items.get("PackageReference", [])):
            folder = _folder(manifest)
            above = [folder, *(parent.as_posix() for parent in PurePosixPath(folder).parents)]
            held = next((solutions[one] for one in above if len(solutions.get(one, ())) == 1), [manifest])
            tests.setdefault(held[0], {"root": _folder(held[0]), "runner": DOTNET_RUNNER,
                                       "declared_in": held[0]})
        if (start := _start(manifest, names[manifest], properties, data.get("inner", ()),
                            [item["Identity"] for item in items.get("PackageReference", [])])) is not None:
            starts.append(start)
            if start["needs_build"]:
                builds.append({"root": start["root"], "runner": "dotnet",
                               "argv": ["dotnet", "build", *start["argv"][3:]], "declared_in": manifest})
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
        feeds = registries.get(_folder(manifest))
        units.append({"name": names[manifest], "kind": "dotnet-project", "root": _folder(manifest),
                      "manifest": manifest, "source_roots": sorted({_folder(s) for s in sources}),
                      "depends_on": sorted(edges), "config": config, **({"registries": feeds} if feeds else {})})
        for item in items.get("FrameworkReference", []):
            where = rel(item["DefiningProjectFullPath"]) or manifest  # the SDK's file is outside the project
            fact = shared.setdefault((item["Identity"].casefold(), where),
                                     {"ecosystem": "nuget", "name": item["Identity"], "declared_in": where})
            if where != manifest:
                fact["used_in"] = sorted({*fact.get("used_in", ()), manifest})
        # A version that the outer build evaluates, without a target framework, can be one that no restored build has.
        outer_build = properties.get("IsCrossTargetingBuild") == "true"
        versions = {}
        if (properties.get("ManagePackageVersionsCentrally") or "").lower() == "true":
            versions = {item["Identity"].casefold(): (kind, item) for kind in ("PackageVersion", GLOBAL)
                        for item in reversed(items.get(kind, []))}  # NuGet keeps the first of two
        for item in items.get("PackageReference", []):
            name = item["Identity"].casefold()
            if version := item.get("VersionOverride") or item.get("Version"):
                rows = written(manifest).get(("PackageReference", name), ())
                if not outer_build and rel(item["DefiningProjectFullPath"]) == manifest and (
                        [version] != [row.get("version") for row in rows]):
                    own.setdefault((name, manifest), {"ecosystem": "nuget", "name": item["Identity"],
                                                      "declared_in": manifest, **_taken(rows, version)})
            elif name in versions and (where := rel(versions[name][1]["DefiningProjectFullPath"])):
                kind, held = versions[name]
                rows = written(where).get((kind, name), ())
                user = rel(item["DefiningProjectFullPath"]) or manifest  # an SDK's file made it for the project
                for row in shared_versions(rows or [{}]) if outer_build else [_taken(rows, held.get("Version"))]:
                    said = {key: row[key] for key in ("version", "target") if key in row}
                    fact = central.setdefault((name, where, *said.items()), {
                        "ecosystem": "nuget", "name": held["Identity"], "declared_in": where, **said, "used_in": []})
                    if user not in fact["used_in"]:
                        fact["used_in"].append(user)
    packages = [*shared.values(), *own.values(),
                *({**fact, "used_in": sorted(fact["used_in"])} for fact in central.values())]
    facts = {**({"workspace": workspaces} if workspaces else {}), **({"units": units} if units else {}), **({"packages": packages} if packages else {}),
             **({"starts": starts} if starts else {}), **({"builds": builds} if builds else {}),
             **({"tests": sorted(tests.values(), key=lambda t: (t["root"], t["declared_in"]))} if tests else {})}
    return {"facts": facts, "gaps": gaps}


def _start(manifest: str, program: str, properties: dict, inner: list[dict], packages: list[str]) -> dict | None:
    """The start of a project MSBuild makes an executable of, None for any other. One with windows is on the `desktop`
    surface, or on `windows` where every program it makes is for Windows. `inner` holds its inner builds, in
    `TargetFrameworks`' order, and `packages` the names of the packages its evaluation references."""
    def said(one: dict) -> tuple[dict, str, str | None]:
        kind, platform = (one.get("OutputType") or "").casefold(), (one.get("TargetPlatformIdentifier") or "").casefold()
        if (one.get("TargetFramework") or "").startswith("netcoreapp"):  # before .NET 5: MSBuild's default, no statement
            platform = "" if kind == "exe" else None
        return one, kind, platform

    programs = [build for build in map(said, inner or (properties,)) if build[1] in ("exe", "winexe")]
    windows = bool(programs) and all(build[1:] == ("winexe", "windows") for build in programs)
    chosen = next((build for build in programs if build[2] in RUNS), programs[0] if windows else None)
    if chosen is None and not inner and programs and programs[0][1] == "exe":
        chosen = programs[0]
    if chosen is None:
        return None
    one, kind, platform = chosen
    surface = "windows" if windows else "desktop" if kind == "winexe" or platform == "desktop" else None
    shown = {"surface": surface} if surface else next(
        ({"surface": "desktop", "reaches": {"chain": [manifest], "tech": "gtk", "import": name}}
         for name in packages if name.casefold() in WINDOWS), {})
    return {"root": _folder(manifest), "mode": "run", "runner": "dotnet",
            "argv": ["dotnet", "run", "--project", PurePosixPath(manifest).name,
                     *(("--framework", one["TargetFramework"]) if inner else ())],
            "declared_in": manifest, "program": program, "port": None,
            "needs_build": not windows, **shown}


def _feeds(folder: str, result: CommandResult, gaps: list[dict]) -> list[str]:
    """The origins of the enabled sources `dotnet nuget list source --format short` lists for `folder`: one line per
    source, a legend (`E` enabled or `D` disabled, then `M` machine-wide, `O` official), a space and the source."""
    if result["returncode"]:
        said = quoted(result["stderr"] or result["stdout"])[-300:]
        gaps.append({"kind": "model_failed", "path": folder, "detail": f"dotnet nuget list source: {said}",
                     "remedy": "Fix the NuGet configuration NuGet names: the folder's package sources are not known."})
        return []
    feeds, unexpanded = set(), False
    for line in (result["stdout"] or "").splitlines():
        legend, _, source = line.strip().partition(" ")
        if legend[:1] != "E" or not set(legend) <= set("EMO"):
            continue
        if (found := origin(source)) and "%" not in found:
            feeds.add(found)
        elif any(source.split("%")[1:-1]):  # `%NAME%`, which NuGet expands from the environment where it is set
            unexpanded = True
    if unexpanded:  # the source is not written: a URL may carry a credential
        gaps.append({"kind": "manifest_partial", "path": folder, "cause": "package source not read",
                     "detail": "A package source NuGet lists here names an environment variable the container does not "
                               "set: its host is not known.",
                     "remedy": "Write the source's URL in the nuget.config: the container has no variable of yours."})
    return sorted(feeds)
