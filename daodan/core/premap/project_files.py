"""Source: the language version a project file declares as data, read and never run.

`Package.swift`: the `// swift-tools-version:` line, which SwiftPM reads before it compiles the manifest and only as
the file's first line. An MSBuild project (`.csproj`) or `Directory.Build.props`: `TargetFramework`, each of
`TargetFrameworks`, and C#'s `LangVersion`, with `line`. A value naming an MSBuild property is a
`toolchain_undeclared` gap: only MSBuild's evaluation states it.
"""
from __future__ import annotations

from pathlib import PurePosixPath
import xml.etree.ElementTree as ET
from xml.parsers import expat

from daodan.core.analysis_services import FactContext, FactResult

from daodan.core.build_units import msbuild_version
from daodan.core.manifest_syntax import tree, xml

NAME, VERSION, RANK = "project-files", "daodan/premap/v7", "reader"
# The framework a project targets is `dotnet-target`: `dotnet` is the SDK that builds it (`global.json`).
MSBUILD = {"TargetFramework": "dotnet-target", "TargetFrameworks": "dotnet-target", "LangVersion": "c#"}
# The package an SDK brings where the project file writes no reference of that name: this reader runs on the host,
# where nothing is evaluated.
# shortcut: MSBuild's evaluation states it as an implicit item (`IsImplicitlyDefined`; the Web SDK's is a
# `FrameworkReference`); ask `dotnet.ITEMS` for `FrameworkReference`, state it from `dotnet.read` and keep this table as
# the host's fallback, once the .NET cases are recorded again with it (`tests/fixtures/premap/dotnet/record.py`).
SDK_PACKAGES = {
    "microsoft.net.sdk.web": "Microsoft.AspNetCore.App",
    "microsoft.net.sdk.blazorwebassembly": "Microsoft.AspNetCore.Components.WebAssembly",
    "aspire.apphost.sdk": "Aspire.Hosting",
}


def _central(text: str) -> dict[str, str]:
    """A `Directory.Packages.props`' `PackageVersion`s: name (casefolded) -> version."""
    try:
        project = ET.fromstring(text)
    except ET.ParseError:
        return {}
    return {(node.attrib.get("Include") or node.attrib.get("Update") or "").strip().casefold(): version
            for node in project.iter() if node.tag.rsplit("}", 1)[-1] == "PackageVersion"
            for version in [msbuild_version(node)] if version}


def _nearest(rel: str, centrals: dict[str, dict]) -> dict[str, str]:
    """The versions of the `Directory.Packages.props` MSBuild imports for `rel`: the first in its folder or above."""
    folder = PurePosixPath(rel).parent
    while folder.as_posix() not in centrals and folder.as_posix() != ".":
        folder = folder.parent
    return centrals.get(folder.as_posix(), {})


def _msbuild(rel: str, text: str, toolchains: list, packages: list, seen: set, gaps: list,
             central: dict[str, str]) -> None:
    try:
        project, lines = xml(text)
    except (ValueError, expat.ExpatError) as error:
        gaps.append({"kind": "manifest_unreadable", "path": rel, "detail": str(error),
                     "remedy": "Correct the project XML and rescan."})
        return

    def add_pkg(name: str, element, version: str | None = None) -> None:
        if not name or "$(" in name or (name.casefold(), rel) in seen:
            return
        seen.add((name.casefold(), rel))
        line = lines.get(element)
        packages.append({"ecosystem": "nuget", "name": name, "declared_in": f"{rel}#L{line}" if line else rel,
                         **({"version": version} if version else {})})

    sdks = filter(None, (s.strip().split("/", 1)[0] for s in (project.attrib.get("Sdk") or "").split(";")))
    implied = [(SDK_PACKAGES[sdk.lower()], project) for sdk in sdks if sdk.lower() in SDK_PACKAGES]
    for node in project.iter():
        field = node.tag.rsplit("}", 1)[-1]
        if field == "Sdk" and node.attrib.get("Name", "").split("/", 1)[0].lower() in SDK_PACKAGES:
            implied.append((SDK_PACKAGES[node.attrib["Name"].split("/", 1)[0].lower()], node))
        elif field in ("PackageReference", "PackageVersion", "FrameworkReference"):
            pkg = (node.attrib.get("Include") or node.attrib.get("Update") or "").strip()
            # a `PackageReference` without its own version takes the central one (central package management)
            add_pkg(pkg, node, msbuild_version(node) or (central.get(pkg.casefold()) if field == "PackageReference"
                                                        else None))
        elif field == "UseMaui" and (node.text or "").strip().lower() == "true":
            implied.append(("Microsoft.Maui.Controls", node))
        if field not in MSBUILD or not (node.text or "").strip():
            continue
        value = node.text.strip()
        if "$(" in value:
            gaps.append({"kind": "toolchain_undeclared", "path": rel,
                         "detail": f"{field} is {value}: only MSBuild's evaluation states it",
                         "remedy": "Declare the version as a literal in this project file: only MSBuild's evaluation "
                                   "resolves the property."})
            continue
        for version in filter(None, (v.strip() for v in value.split(";"))):
            toolchains.append({"tool": MSBUILD[field], "version": version, "declared_in": f"{rel}#{field}",
                               "line": lines.get(node)})
    for name, element in implied:  # after the items: a reference the file writes keeps its version and its line
        add_pkg(name, element)


def _swift_version(text):
    """SwiftPM's directive is plain text inside the first line comment, outside Swift's expressions."""
    root, said, picked = tree("swift", text)
    first = next((n for n in picked(root, ["comment"]) if n.start_byte == 0), None)
    key, _, version = said(first).removeprefix("//").partition(":")
    if key.strip() == "swift-tools-version":
        version = version.partition(";")[0].strip()
        parts = version.split(".")
        if len(parts) in (2, 3) and all(part.isascii() and part.isdecimal() for part in parts):
            return version
    raise ValueError("Missing or invalid swift-tools-version directive on the first line")


def run(context: FactContext) -> FactResult | None:
    toolchains, packages, gaps, seen = [], [], [], set()
    centrals = {PurePosixPath(rel).parent.as_posix(): _central(context.inventory.text(rel))
                for rel in context.inventory.files if PurePosixPath(rel).name == "Directory.Packages.props"}
    for rel in context.inventory.files:
        name = PurePosixPath(rel).name
        if name == "Package.swift":
            try:
                version = _swift_version(context.inventory.text(rel))
            except ValueError as error:
                gaps.append({"kind": "toolchain_undeclared", "path": rel, "detail": str(error),
                             "remedy": "Check the Swift syntax and the first-line // swift-tools-version: directive."})
            else:
                toolchains.append({"tool": "swift", "version": version, "declared_in": rel, "line": 1})
        elif name.endswith((".csproj", ".fsproj", ".vbproj")) or name in ("Directory.Build.props", "Directory.Packages.props"):
            _msbuild(rel, context.inventory.text(rel), toolchains, packages, seen, gaps, _nearest(rel, centrals))
    if not toolchains and not packages and not gaps:
        return None
    facts = {**({"toolchains": toolchains} if toolchains else {}),
             **({"packages": packages} if packages else {})}
    return {"facts": facts, "gaps": gaps}
