""".NET SDK in a container run: its pin, telemetry-free environment, and solution/project `dotnet restore`."""
from __future__ import annotations

from pathlib import Path
import posixpath

from daodan.core import preparation

from .base import IN, T, TAR, failure_marker, restore_manager_folders, runs

VERSION = "10.0.404"
ARCHIVE = (
    f"https://builds.dotnet.microsoft.com/dotnet/Sdk/{VERSION}/dotnet-sdk-{VERSION}-linux-x64.tar.gz",
    "c0610757a818fde4b960d27a0ac421f273068a05dc5ec7abafc01dbf84e9cb4d",
    "dotnet.tar.gz",
)
NEED = {
    "files": [ARCHIVE],
    "setup": [f"mkdir -p {T}/dotnet && tar -xzf {IN}/dotnet.tar.gz -C {T}/dotnet"
              f" && ln -sf {T}/dotnet/dotnet {T}/bin/dotnet"],
    "version": VERSION,
    "caps": TAR,
}
RESTORE = {
    "marks": (),
    "suffixes": (".sln", ".slnx", ".csproj", ".fsproj", ".vbproj"),
    "needs": ["dotnet"],
    "before": "export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1 DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1",
    "error": "error",
    "hosts": (),
    "line": "{ s=$(ls *.slnx *.sln 2>/dev/null | head -n 1); dotnet restore $s || { [ -n \"$s\" ] &&"
            " dotnet sln \"$s\" list | tail -n +3 | tr '\\\\' / | while read -r p; do dotnet restore"
            " \"$p\"; done; false; }; }",
}
ENV = None


def used(one: dict) -> bool:
    return runs(one, "dotnet")


def toolchains(record: dict, one: dict) -> list[dict]:
    if one.get("family") != "dotnet":
        return []
    return [item for item in record.get("toolchains") or () if item.get("tool") == "dotnet"]


def plan(project: Path, planned: dict) -> dict:
    entries = [(posixpath.normpath(one.get("root") or "."), "verify" in one)
               for one in planned.get("apps") or () if used(one)]
    if not entries:
        return {}
    mised = "dotnet" in preparation.mised_tools(planned.get("toolchains") or ())
    return {
        "needs": [] if mised else ["dotnet"],
        "lines": restore_manager_folders(preparation.restore, "dotnet", entries),
        "hosts": RESTORE["hosts"],
    }


def checks(one: dict) -> list[str]:
    root = posixpath.normpath(one.get("root") or ".")
    return [f"test ! -f {failure_marker('dotnet', root)}"] if used(one) else []
