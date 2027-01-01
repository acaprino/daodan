""".NET SDK in a container run: its pin, telemetry-free environment, and solution/project `dotnet restore`."""
from __future__ import annotations

import posixpath
import shlex
from collections.abc import Sequence
from pathlib import Path

from daodan.core import tool_progress
from daodan.core.test_runners import DOTNET_RUNNER

from .base import IN, STATE, T, TAR, folder, nearest_toolchains, runs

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
PROJECT_FILES = {"dotnet": tuple(f"*{suffix}" for suffix in RESTORE["suffixes"])}
ENV = None
# A program runs on the runtime of its target framework, and the SDK brings its own alone. Where that runtime is missing,
# the program takes the next major one (https://learn.microsoft.com/dotnet/core/versions/selection#framework-dependent-apps-roll-forward).
# It changes nothing where the runtime is there (`preparation.ENV`).
FORWARD = {"DOTNET_ROLL_FORWARD": "Major"}
# Environment.ProcessorCount drives MSBuild and the test host. The GC reads the cgroup
# memory limit. A killed test reaches dynamic.dotnet as tests_killed.
WORKERS = ("DOTNET_PROCESSOR_COUNT",)

# How many tests of VSTest `dotnet test` has run, and of how many (`tool_progress`): the logger of `dotnet_progress/`,
# which `daodan_logger <folder>` builds with the SDK that answers in the folder, once, in about two seconds and without
# a package. `WATCHED` adds it to the loggers of the project and of the command. MSBuild compiles again what is older
# than a file it imports, so the file of targets has an old date. A project that gives the property a value of its own,
# or whose SDK did not build the logger, is tested as without it and counts nothing. Tried with the SDKs 6.0.428,
# 8.0.100, 8.0.428, 9.0.321 and 10.0.404.
# CPU and memory: it counts none and sizes nothing. It opens a file as each test ends, in the process of VSTest, and
# its build is MSBuild's, with the processors above.
PROGRESS = f"{STATE}/dotnet-progress"
READERS = Path(__file__).with_name("dotnet_progress")
READER = f"mkdir -p {PROGRESS}\n" + "".join(
    f"cat > {PROGRESS}/{name} <<'DOTNET'\n" + (READERS / name).read_text(encoding="utf-8") + "DOTNET\n"
    for name in ("Progress.cs", "Daodan.Progress.csproj", "Daodan.Progress.targets")
) + f"""touch -d 2000-01-01 {PROGRESS}/Daodan.Progress.targets
daodan_logger() {{
  ( {RESTORE["before"]}; cd "$1" && {{ [ -d {PROGRESS}/"$(dotnet --version)" ] || dotnet build {PROGRESS} -nologo; }} )
}}"""
WATCHED = f"CustomAfterMicrosoftCommonTargets={PROGRESS}/Daodan.Progress.targets"
NO_BUILD = "--no-build"
# The options `dotnet test` has with Microsoft.Testing.Platform alone, which has no logger of VSTest's
# (learn.microsoft.com/dotnet/core/tools/dotnet-test-mtp).
PLATFORM = frozenset({"--project", "--solution", "--test-modules"})
# Reads `dotnet list package --format json` (https://learn.microsoft.com/dotnet/core/tools/dotnet-package-list).
GIRCORE = """import json, sys
for project in json.load(sys.stdin)["projects"]:
    for framework in project.get("frameworks", ()):
        for package in (*framework.get("topLevelPackages", ()), *framework.get("transitivePackages", ())):
            owner, _, name = package["id"].partition(".")
            if owner.casefold() == "gircore" and name.rpartition("-")[2].replace(".", "").isdigit():
                print(name + ".typelib")"""  # `GirCore.Gtk-4.0.Integration` and the like bind no library
LIST = 60  # the seconds the list may take: about one for a project


def used(one: dict) -> bool:
    return runs(one, "dotnet")


def toolchains(record: dict, one: dict) -> list[dict]:
    if not used(one):
        return []
    return nearest_toolchains(record.get("toolchains") or (), posixpath.normpath(one.get("root") or "."), {"dotnet"})


def option(argv: Sequence[str], word: str) -> list[str]:
    """`argv` with `word` among `dotnet test`'s own options: before a `--`, whose words are the test runner's."""
    at = argv.index("--") if "--" in argv else len(argv)
    return [*argv[:at], word, *argv[at:]]


def counted(argv: Sequence[str], hook: str = "") -> str:
    """What a script puts before the command `argv`, in the subshell it runs in and while it is watched
    (`tool_progress.watch`), for a `dotnet test` of VSTest to say how far it is; empty for any other. `WATCHED`, and the
    list of the tests, for how many there are, started with the variables of `hook`: only for a command that builds
    nothing, which a list stopped at `LIST` seconds would leave half done, and that has no filter, since NUnit lists
    also the tests a filter leaves out. A list that does not end well gives no total."""
    if list(argv[:2]) != ["dotnet", "test"] or PLATFORM.intersection(argv):
        return ""
    if NO_BUILD not in argv or any(word.startswith("--filter") for word in argv):
        return f"export {WATCHED} && "
    listed = f"{hook}timeout -k 30 {LIST} {shlex.join(option(argv, '--list-tests'))} > /dev/null 2>&1"
    return f"export {WATCHED} && {{ {listed} || ( : > {tool_progress.FILE} ) 2>/dev/null || true; }} && "


def typelibs(apps: Sequence[dict]) -> list[str]:
    """A command for each program with a window that prints the typelibs of the GirCore packages it is restored with, one
    a line (`GirCore.Gtk-4.0`: `Gtk-4.0.typelib`). GirCore names a package after the namespace it binds and brings no
    library (https://gircore.github.io/docs/get-started.html#required-binaries). It loads it as the program runs, so
    nothing links it, and the package of the namespace's typelib brings it (`libraries.TYPELIBS`). The command evaluates
    the project once more, as the restore did and with its limits. An SDK before 7.0.200 has no `--format`: a line of the
    log says that the names were not read."""
    projects = dict.fromkeys(
        (one["root"], next((argv[at + 1] for at, word in enumerate(argv[:-1]) if word == "--project"), ""))
        for one in apps if used(one) and one.get("surface") == "desktop" for argv in [one.get("argv") or []])
    return [f"( {RESTORE['before']}; cd {folder(root)} && dotnet list {shlex.quote(project) if project else ''} package"
            f" --include-transitive --format json | /usr/bin/python3 -I -c {shlex.quote(GIRCORE)} )"
            for root, project in projects]


def after_prepare(apps: Sequence[dict], own: dict | None = None) -> list[str]:
    """The logger, where a check before a start is a `dotnet test` (`module_runtime.test_lines`)."""
    roots = dict.fromkeys(test.get("root") or one["root"] for one in apps for test in one.get("verify") or ()
                          if test.get("runner") == DOTNET_RUNNER)
    return [READER, *(f"daodan_logger {folder(root)} >&2" for root in roots)] if roots else []
