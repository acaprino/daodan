"""Source: the language version and the packages a project file declares as data, read and never run.

`Package.swift`: the `// swift-tools-version:` line, which SwiftPM reads before it compiles the manifest and only as
the file's first line. An MSBuild project (`.csproj`) or `Directory.Build.props`: `TargetFramework`, each of
`TargetFrameworks`, and C#'s `LangVersion`, with `line`. A value naming an MSBuild property is a
`toolchain_undeclared` gap: only MSBuild's evaluation states it. The `PackageReference`, `PackageVersion`,
`GlobalPackageReference` and `FrameworkReference` items the file writes are `packages`, with their line, one for each
condition (`target`): which one holds, and what a project's SDK references for it (the Web SDK's
`Microsoft.AspNetCore.App`), only MSBuild's evaluation states (`dotnet`).
"""
from __future__ import annotations

from pathlib import PurePosixPath
from xml.parsers import expat

from daodan.core.analysis_services import FactContext, FactResult

from daodan.core.manifest_syntax import tree, xml
from daodan.core.premap.dotnet import CENTRAL, GLOBAL, PROJECTS, both, package_items, shared_versions

NAME, VERSION, RANK = "project-files", "daodan/premap/v14", "reader"
# The framework a project targets is `dotnet-target`: `dotnet` is the SDK that builds it (`global.json`).
MSBUILD = {"TargetFramework": "dotnet-target", "TargetFrameworks": "dotnet-target", "LangVersion": "c#"}
SWIFT = "Package.swift"
SHARED = ("Directory.Build.props", CENTRAL)
PROJECT_FILES = {"swiftpm": SWIFT, "dotnet": (*(f"*{suffix}" for suffix in PROJECTS), *SHARED)}


def _central(text: str) -> dict[str, list[dict]]:
    """A `Directory.Packages.props`' `PackageVersion`s: name (casefolded) -> one row for each condition."""
    try:
        return {name: shared for (_, name), rows in package_items(*xml(text), "PackageVersion").items()
                if (shared := shared_versions(rows))}
    except (ValueError, expat.ExpatError):
        return {}


def _supplied(rows: list[dict], central: list[dict]) -> list[dict]:
    """A project's references to a package: one without a version of its own has each that the central file gives it, where
    both conditions hold. Of several such references and several versions most conditions exclude each other, and only
    MSBuild knows which."""
    if len(central) > 1 and sum("version" not in row for row in rows) > 1:
        return rows
    given = []
    for row in rows:
        asked = [] if "version" in row else [(one, both(row.get("target", ""), one.get("target", ""))) for one in central]
        given += [{**row, "version": one.get("version", ""), "target": target} for one, target in asked
                  if target is not None] or [row]
    return given


def _nearest(rel: str, centrals: dict[str, dict]) -> dict[str, list[dict]]:
    """The versions of the `Directory.Packages.props` MSBuild imports for `rel`: the first in its folder or above."""
    folder = PurePosixPath(rel).parent
    while folder.as_posix() not in centrals and folder.as_posix() != ".":
        folder = folder.parent
    return centrals.get(folder.as_posix(), {})


def _msbuild(rel: str, text: str, toolchains: list, packages: list, gaps: list, central: dict[str, list[dict]]) -> None:
    try:
        project, lines = xml(text)
    except (ValueError, expat.ExpatError) as error:
        gaps.append({"kind": "manifest_unreadable", "path": rel, "detail": str(error),
                     "remedy": "Correct the project XML and rescan."})
        return

    seen = set()
    for (kind, name), rows in package_items(project, lines, "PackageReference", "PackageVersion", GLOBAL,
                                            "FrameworkReference").items():
        if name in seen:
            continue
        seen.add(name)
        if kind == "PackageReference" and name in central:  # central package management
            rows = _supplied(rows, central[name])
        # A reference without a version says no more than the conditions that give it one.
        rows = [row for row in rows if row.get("version") or row.get("target")] or rows
        packages += [{"ecosystem": "nuget", "name": row["name"], "declared_in": f"{rel}#L{row['line']}",
                      **({"version": row["version"]} if row.get("version") and "$(" not in row["version"] else {}),
                      **({"target": row["target"]} if row.get("target") else {})} for row in rows]

    for node in project.iter():
        field = node.tag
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
    toolchains, packages, gaps = [], [], []
    centrals = {PurePosixPath(rel).parent.as_posix(): _central(context.inventory.text(rel))
                for rel in context.inventory.files if PurePosixPath(rel).name == CENTRAL}
    for rel in context.inventory.files:
        name = PurePosixPath(rel).name
        if name == SWIFT:
            try:
                version = _swift_version(context.inventory.text(rel))
            except ValueError as error:
                gaps.append({"kind": "toolchain_undeclared", "path": rel, "detail": str(error),
                             "remedy": "Check the Swift syntax and the first-line // swift-tools-version: directive."})
            else:
                toolchains.append({"tool": "swift", "version": version, "declared_in": rel, "line": 1})
        elif name.endswith(PROJECTS) or name in SHARED:
            _msbuild(rel, context.inventory.text(rel), toolchains, packages, gaps, _nearest(rel, centrals))
    if not toolchains and not packages and not gaps:
        return None
    facts = {**({"toolchains": toolchains} if toolchains else {}),
             **({"packages": packages} if packages else {})}
    return {"facts": facts, "gaps": gaps}
