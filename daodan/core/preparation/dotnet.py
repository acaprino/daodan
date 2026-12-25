""".NET SDK in a container run: its pin, telemetry-free environment, and solution/project `dotnet restore`."""
from __future__ import annotations

import posixpath

from .base import IN, T, TAR, nearest_toolchains, runs

# Guidance for the experimental planner, keyed by Stack Analyzer technology ID.
PLANNING = {
    # https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-run
    "dotnet": "Start: dotnet run takes --project where the folder holds several projects or only a solution. "
              "Properties/launchSettings.json gives the launch profile and its URLs.",
    # https://learn.microsoft.com/en-us/aspnet/core/fundamentals/servers/kestrel/endpoints
    "aspnetcore": "Start: with no endpoint configuration Kestrel listens on http://localhost:5000. "
                  "ASPNETCORE_URLS, --urls or the launch profile change it. An HTTPS endpoint needs a certificate.",
}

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
    "line": "{ s=$(ls *.slnx *.sln 2>/dev/null | head -n 1); dotnet restore ${s:+\"$s\"} || { [ -n \"$s\" ] &&"
            " dotnet sln \"$s\" list | tail -n +3 | tr '\\\\' / | while read -r p; do dotnet restore"
            " \"$p\"; done; false; }; }",
}
ENV = None
# Environment.ProcessorCount drives MSBuild and the test host. The GC reads the cgroup
# memory limit. A killed test reaches dynamic.dotnet as tests_killed.
WORKERS = ("DOTNET_PROCESSOR_COUNT",)


def used(one: dict) -> bool:
    return runs(one, "dotnet")


def toolchains(record: dict, one: dict) -> list[dict]:
    if not used(one):
        return []
    return nearest_toolchains(record.get("toolchains") or (), posixpath.normpath(one.get("root") or "."), {"dotnet"})
