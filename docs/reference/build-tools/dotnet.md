# .NET (MSBuild and NuGet)

The .NET SDK brings the `dotnet` command, the MSBuild build engine and the NuGet package manager for C#, F# and Visual
Basic projects (`.sln`, `.slnx`, `.csproj`). It belongs to no family page: this card is complete by itself
([index of the cards](README.md)).

The problems met with it, the rule that holds today and the tests to run when it changes are in the
[tool playbook](../tool-playbook.md#rust-go-net-and-zig).

## At a glance

| Field | Value |
| --- | --- |
| Support level | 5/5 for C# ([scale](README.md#support-scale)) |
| Capabilities | Read on host: yes. Model: yes. Command nodes: partial (no `command_files`; the model states `starts` and `tests`). Restore: yes. Index: yes (C#). Run and test: yes (C#) |
| Official site | [dotnet.microsoft.com](https://dotnet.microsoft.com/) |
| Bundled tools | .NET SDK `10.0.404` (`VERSION` in `daodan/core/preparation/dotnet.py`; the same in `daodan/core/premap/dotnet.py`), scip-dotnet `0.2.16` built from the owner's fork at `COMMIT` (`daodan/core/indexers/csharp.py`), Mono.Cecil `0.11.6` (`CECIL` in `daodan/core/dynamic/dotnet.py`) |
| Trigger files | `.csproj`, `.fsproj`, `.vbproj` (model, restore), `.sln`, `.slnx` (restore, index, tests), `nuget.config` (registries, through `dotnet nuget list source`), `global.json` (the SDK and the test runner) |
| Gate | None: `daodan/data/build-tools.json` does not name the `dotnet` source, so it runs on every project and emits a command only where a project or solution file exists |

## In the pipeline

Every `dotnet` command runs in Daodan's container: evaluating a project runs its MSBuild logic
([Run project code only in Daodan's container](../../adr/2026-12-11-run-project-code-only-in-daodans-container.md)).

| Step | Where it runs | What Daodan uses it for | What it produces |
| --- | --- | --- | --- |
| [3 `recognize_stack`](../../architecture/steps/03-recognize-stack.md) | Host | Reads the releases of `packages.lock.json`, `packages.config` and `paket.lock`. They come out without the framework or the group that needs them. Stack Analyzer also declares the [project SDKs](#project-sdks) that NuGet downloads and the `GlobalPackageReference` items of `Directory.Packages.props` | [`lockfiles`](../../architecture/steps/03-recognize-stack.md#lockfiles) |
| [4 `find_modules`](../../architecture/steps/04-find-modules.md) | Host (XML declarations), then container (`dotnet msbuild`, `dotnet sln <solution> list`, `dotnet nuget list source`) | One evaluation per project file, with no restore and no build: the imports and the SDK expanded, `ProjectReference`, `Compile`, `PackageReference`, central package versions and `FrameworkReference`, with each inner build's `FrameworkReference`, `OutputType` and `TargetPlatformIdentifier` for a project that sets `TargetFrameworks`; the enabled package sources NuGet lists in each project folder | `units` (`dotnet-project`), `packages` (ecosystem `nuget`, for centrally managed versions, for the version MSBuild gives to a reference that writes an expression or takes it from another file, and for the shared frameworks a project references, itself or through its SDK, each used in the projects whose evaluation holds it where a file they import, a `Directory.Build.props`, references it), a `starts` entry (`dotnet run --project <file>`) for each project whose `OutputType` is `Exe` or `WinExe` ([programs with a window](#programs-with-a-window)), a `tests` entry (`dotnet test`) for the test projects (those that reference `Microsoft.NET.Test.Sdk`), in the nearest folder at or above each that holds one solution file, else in the project's folder |
| [5 `link_calls`](../../architecture/steps/05-link-calls.md) | Container (analyzer `scip-dotnet`, `NEEDS_CONTAINER = True`) | scip-dotnet is built in the preparation from the fork's source, the project is restored, then one run indexes each solution file and each `.csproj` or `.vbproj` no solution lists | One SCIP index per run |
| [7 `run_and_observe`](../../architecture/steps/07-run-and-observe.md) | Container (observer `dynamic-record-dotnet`; `dynamic/runner.py` for starts) | The preparation builds Daodan's recorder and each C# test project; the execution rewrites the built assemblies with Mono.Cecil and runs `dotnet test --no-build` with the recorder as a startup hook; `dotnet run` for a start | One record file per process, read as observed call sites; the start of an executable project |

The fast scan keeps XML package declarations and their element locations: what a project's SDK references for it (the
Web SDK's `Microsoft.AspNetCore.App`) waits for MSBuild, and Stack Analyzer recognizes ASP.NET Core from the SDK name
meanwhile. Solution membership for `.sln` and `.slnx` waits for the SDK listing. Project names and references wait for
MSBuild. A missing listing leaves a gap.

The restore is `dotnet restore`, in the preparation
([Restore dependencies in the preparation](../../adr/2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md)).
The SDK follows `global.json`. Without a project constraint mise installs the latest stable SDK
([Resolve project toolchains in Kiri and use the latest stable release by default](../../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)).
An SDK brings the runtime of its own version alone. A program for an older .NET runs on that one, because every run has
`DOTNET_ROLL_FORWARD=Major` ([decision](../../adr/2026-12-27-meet-a-projects-minimum-with-the-latest-release-and-the-tools-own-switch.md)).

**Example.** The shop's `Till` targets `net10.0` and has no `global.json`. Daodan installs the SDK 11, and `Till` runs on
.NET 11. With a `global.json` that asks for the SDK 10, it runs on .NET 10.

The reasons for the fork and for the recorder are in
[Build scip-dotnet from the owner's fork at a pinned commit](../../adr/2026-12-10-build-scip-dotnet-from-the-owners-fork-at-a-pinned-commit.md)
and
[Record .NET calls with Daodan's own IL rewriter and startup hook](../../adr/2026-12-11-record-dotnet-calls-with-daodans-own-il-rewriter-and-startup-hook.md).

## Programs with a window

`OutputType` says what MSBuild makes: `Exe` is a console program or a server, `WinExe` a program with a window and no
console. Avalonia's template writes `WinExe` for Linux too, so its start is on the `desktop` surface
([decision](../../adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)). So is a program
for `net10.0-desktop`, the platform that [Uno's SDK adds](https://platform.uno/docs/articles/features/using-skia-desktop.html)
for Windows, macOS and Linux. The preparation installs the X11, font, OpenGL and EGL libraries that Avalonia and Uno load.

[GirCore](https://gircore.github.io/docs/get-started.html) binds GTK 4 and the other GNOME libraries, and its programs are
`Exe`. A project that references `GirCore.Gtk-4.0`, or its package for libadwaita, GtkSourceView or WebKitGTK, is on the `desktop` surface too. Its packages bring no
library, so after the restore Daodan asks `dotnet list package --include-transitive` for them. Each has the name of the
library it binds: for `GirCore.WebKit-6.0` Daodan installs Ubuntu's `gir1.2-webkit-6.0`, which brings WebKitGTK 6.

- `GtkSharp`, the older binding of GTK 3, is not read: a program that uses it and is a `WinExe`, as its template writes, starts
  without GTK 3 and stops. A window that only a referenced project's packages open is not read either, nor one whose package is conditioned on one of
  several target frameworks.
- A `WinExe` whose target framework is for Windows alone (`TargetPlatformIdentifier`: WPF, Windows Forms, .NET
  Framework) is on the `windows` surface. Daodan's container is Linux, so step 7 does not start it and names it in the gap
  `ui_execution_deferred:windows`. Step 7 starts one program for each folder, so in a folder with another one the gap may
  not be there.
- A program is built before it starts (`dotnet build <file>`, for the framework of the start). `dotnet run` would compile it
  too, but in the 90 seconds in which Daodan waits for its window or its port, and a large program needs more.
- The build of one project does not see an order that only the solution states (`ProjectDependencies` in the `.sln`, with no
  `ProjectReference`): where that order makes another project first, the build fails.
- A build can run a program that the container does not have, such as PowerShell (`pwsh`). It then fails, and the message of the
  gap `build_failed` names the command, with its code 127.
- `dotnet run` refuses a project with several target frameworks unless one is named. Daodan names the first one the
  container can run (`--framework`), or the first one for Windows where all its programs are for Windows.
- For .NET Core 3.1 and earlier, out of support, MSBuild answers `Windows` for every project. A `WinExe` there has no
  start, and nothing says that it is for Windows.

**Example.** The shop's `Till` targets `net10.0` with `OutputType` `WinExe`, and `TillAdmin` targets `net10.0-windows`
with WPF. Daodan builds `Till`, starts it on a private screen and waits for its window. It does not start `TillAdmin`: a gap names
`TillAdmin.csproj` and says that it is for Windows alone. `Kiosk`, an Uno project, targets `net10.0-windows10.0.26100` and
`net10.0-desktop`: Daodan starts the second. `Stock` is an `Exe` that references `GirCore.Gtk-4.0`: Daodan installs GTK 4 and
waits for its window.

## Project SDKs

**Example.** `Till.csproj` starts with `<Project Sdk="Shop.Testing">`, and `global.json` has `"Shop.Testing": "4.0.2"` under
`msbuild-sdks`. Daodan lists `Shop.Testing` 4.0.2 among the packages of `Till`, needed for the build alone, and not among the
dependencies of its module. `Api.csproj` starts with `<Project Sdk="Microsoft.NET.Sdk.Web">`: the .NET SDK carries that one,
so it is no package.

MSBuild names an SDK in three forms: `<Project Sdk="Name/Version">` (several split by `;`), `<Sdk Name Version>` and
`<Import Sdk Version>`. An SDK is a NuGet package only with a version: NuGet's resolver takes the one written, else that of
the nearest `global.json` (`msbuild-sdks`), and resolves none without it
([`NuGetSdkResolver`](https://github.com/NuGet/NuGet.Client/blob/dev/src/NuGet.Core/Microsoft.Build.NuGetSdkResolver/NuGetSdkResolver.cs)).
A minimum version (`min=`, `MinimumVersion`) is none: that resolver ignores it.

Neither the name nor nuget.org's package type tells them apart: `PublishWithSatoriGC` has the type `MSBuildSdk`,
`Aspire.AppHost.Sdk` has `DotnetPlatform` and `MSTest.Sdk` 4.0.2 has none.

| In the project | What Daodan records |
| --- | --- |
| An SDK with a version | A `nuget` package of the group `msbuild-sdks` at that line, scope `build` in step 9 |
| An SDK whose version is in the nearest `global.json` | One package at the line of `global.json`, with the projects in `used_in` |
| An entry of `msbuild-sdks` that no project names | The package with its version, a library of no module |
| An SDK without a version anywhere | A technology sign alone: the .NET SDK or a workload carries it |
| `<Import Sdk>` with a `Condition` that only MSBuild can evaluate | The package, with the condition in `target` |
| `<Sdk>` with a `Condition` | The package: MSBuild gives no condition to the imports that the element stands for |
| A `PackageReference` with the name of the SDK | Two requests, each with its version |

## Versions with a condition

**Example.** The shop's `Directory.Packages.props` gives `Shop.Printer` 8.0.1 where `TargetFramework` is `net8.0`, and 9.0.0
where it is `net9.0`. `Till.csproj` asks for `Shop.Printer` without a version. Daodan lists both versions for `Till`, each
with its condition, and chooses neither.

A package has one row for each condition that a file writes for it, with the condition in `target`. The reader of step 4 and
Mercury write it in the same words, because the join compares the text. Elements count in the order of the file.

| In the file | What Daodan records |
| --- | --- |
| No condition, or `Condition="true"` | The version, without a condition |
| `Condition="false"` | Nothing |
| A condition on the group and one on the item | `(group) and (item)` |
| A condition on a `<Version>` inside an item | One more row. The version of the other cases stays, the item's own or the central file's |
| `<When>` in a `<Choose>` | The condition that the branch writes |
| `<Otherwise>` | The negation of the conditions of the other branches |
| `Update` | Its version goes to the items before it, never to one below. With a condition it is one more row. A package that the file only updates has the row of the `Update` |
| `Remove` | The items before it go away. With a condition they stay |
| Two `Include` of one package under the same condition | The first, as NuGet keeps it |
| A `Version` attribute and a `<Version>` in one item, both without a condition | The last one, as MSBuild reads them |

**Example.** `Till.csproj` asks for `Shop.Printer` with `<Version>2.1.0</Version>` and, for `net9.0` alone, a second
`<Version>` at 3.0.0. Daodan lists 2.1.0 without a condition and 3.0.0 with that of `net9.0`.

**Example.** `Directory.Packages.props` gives `Shop.Printer` 1.0.0, and `Till.csproj` asks for it with a `VersionOverride` of
9.0.0 for `net9.0` alone. Daodan lists for `Till` 9.0.0 with that condition and 1.0.0 without one.

Where MSBuild answers, its version replaces the expression of the row that gave it. MSBuild evaluates a project with several
target frameworks outside them, where a version can be one that NuGet restores for none: Daodan keeps what the files write.

## Commands Daodan runs

Step 4, in the execution, in the folder of each project file, with `DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1 DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 DOTNET_CLI_HOME=/tmp/daodan-dotnet
MSBUILDDISABLENODEREUSE=1`:

```sh
dotnet msbuild <project file> -nologo \
  -getProperty:AssemblyName -getProperty:OutputType -getProperty:TargetFramework \
  -getProperty:TargetFrameworks -getProperty:ManagePackageVersionsCentrally -getProperty:IsCrossTargetingBuild \
  -getProperty:TargetPlatformIdentifier \
  -getItem:ProjectReference -getItem:Compile -getItem:PackageReference -getItem:PackageVersion \
  -getItem:FrameworkReference
# in the same command, where IsCrossTargetingBuild is true (MSBuild's outer build), for each of TargetFrameworks:
dotnet msbuild <project file> -nologo -property:TargetFramework=<framework> \
  -getProperty:OutputType -getProperty:TargetPlatformIdentifier -getItem:FrameworkReference
dotnet sln <solution> list                    # in the folder of each solution
dotnet nuget list source --format short       # once per project folder
```

Where a `Directory.Packages.props` writes a `GlobalPackageReference`, the evaluation also has
`-getItem:GlobalPackageReference`: NuGet's targets make a reference and a version of each in every project, and only the item
says which file defines it.

Restore, in the preparation, in each folder that holds a solution or a project file: the first solution of the
folder, and where that fails each project the solution lists:

```sh
dotnet restore <solution>
dotnet sln <solution> list      # then `dotnet restore <project>` for each
```

After it, for a start with a window, the packages it was restored with (`--format` is in the SDK from 7.0.200):

```sh
dotnet list <project> package --include-transitive --format json
```

Step 5, with `DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 DOTNET_SYSTEM_GLOBALIZATION_PREDEFINED_CULTURES_ONLY=false
EnableWindowsTargeting=true`:

```sh
dotnet publish ScipDotnet/ScipDotnet.csproj -c Release -f <runtime> -o <tools> -p:UseAppHost=false -nologo  # preparation
dotnet "$DLL" index <solution or project> --working-directory "$WORK" --output "$OUT/index-<n>.scip" --skip-dotnet-restore
```

Where the fork has no build for the SDK's runtime, the newest (`net10.0`) runs with `DOTNET_ROLL_FORWARD=Major`.

Step 7, with the environment of step 5; each project's tests stop after 1800 seconds:

```sh
dotnet build record -c Release -o out/record -nologo                    # preparation: the recorder
dotnet build rewrite -c Release -o out/rewrite -nologo -p:DaodanRuntime=<SDK major.minor>
dotnet build <test project> -nologo                                     # preparation: each test project
dotnet build /daodan/state/dotnet-progress -nologo                      # preparation: the logger that counts the tests
dotnet Daodan.Rewrite.dll "$WORK" /daodan/out/table.tsv "$WORK"         # execution
DOTNET_STARTUP_HOOKS=<Daodan.Record.dll> dotnet test <test project> --no-build --list-tests    # how many there are
DOTNET_STARTUP_HOOKS=<Daodan.Record.dll> dotnet test [--project] <test project> --no-build
dotnet build <project file> [--framework <framework>]                   # before the start
dotnet run --project <project file> [--framework <framework>]           # the start
```

`--project` is added where `global.json` states Microsoft.Testing.Platform as the test runner. There the logger is not
built and the tests are not listed first. A `tests` entry of the pre-map that declares its own `dotnet test` command runs
in place of the convention: the preparation builds it with `--list-tests` and the execution runs it with `--no-build`.

## CPU and memory in the container

- **What .NET counts.** Daodan passes MSBuild no `-maxcpucount` and `dotnet test` no worker count. The step-4 run,
  the analyzer and the observer start their container with a memory limit and no CPU limit, so MSBuild and the test
  host size themselves by the CPUs the container shows; the analyzer raises the process limit to 4096 (`PIDS`)
  because MSBuild starts a node per CPU for the restore. The starts of `dynamic/runner.py` run on the CPUs of the
  run's shape: the script is pinned to them with `taskset` and receives their number as `DAODAN_CPUS`.
- **Which parameter receives `container.shape`.** None of .NET's own. `container.shape` gives a memory to each run
  over the least its module states: 2 GB at step 4, 4 GB for the analyzer and for the observer (`MIN_FREE` in
  `indexers/csharp.py`)
  ([Size project containers like a CI runner](../../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)).
  .NET has no entry in `VERSION_RULES`
  ([Version rules: how they are maintained](../../upstream-gaps.md#version-rules-how-they-are-maintained)).
- **How a process killed for memory reaches the person.**
  - Step 4: the killed evaluation is a `model_failed` gap on its project file, with the end of its output, and a
    second one on its folder whose cause names the memory limit of its run in GB.
  - Step 5: the analyzer does not start with less than 4 GB free, and says the free and the needed memory. Each
    phase's script prints the container's peak memory when it ends (`DAODAN_PEAK`), and a run with no index is a
    failed run with its step's exit code. An analyzer that runs out of memory stops the heavier ones after it
    ([Run analyzers lightest first](../../adr/2026-12-11-run-analyzers-lightest-first-and-stop-heavier-ones-after-an-out-of-memory.md)).
  - Step 7, tests: an exit code 137 is the `tests_killed` gap, which states the container's memory limit in GB and
    the time limit.
  - Step 7, starts: the gap is `memory_limit_reached`, with the limit and the remedy.

## Progress

[`total`](../../architecture/analysis-playbook.md#report-the-progress-of-a-tool) for the tests, returned in step 7 with
VSTest.

**Example.** The shop's `Shop.Tests` has 18 tests. At half of them the page says «9 di 18 test, 50%», and it goes to 18
although some fail or are skipped, because they have ended too. Its CI runs `dotnet test --filter Category=Fast`: the page
says «4 test finora», with no percentage.

- **Tests with VSTest.** A [logger](https://github.com/microsoft/vstest/blob/main/docs/report.md#create-a-test-logger)
  of Daodan's hears each test end, and the list of
  [`--list-tests`](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-test-vstest) says how many there are. The
  unit is `tests`, summed over the projects of a solution and their target frameworks. The preparation builds the logger
  with the SDK that answers in the project's folder, and `dotnet test` takes it beside those of the project and of the
  command: MSBuild imports the file that adds it from the property
  [`CustomAfterMicrosoftCommonTargets`](https://learn.microsoft.com/en-us/visualstudio/msbuild/common-msbuild-project-properties).
- **No total** for a command that builds, since the list has 60 seconds and would leave a build half done, nor for one with
  `--filter`, since NUnit lists the tests it leaves out too. NUnit does the same with a filter in the run settings
  (`Where`), which Daodan does not see: there the count ends below its total.
- **No count** where the project gives `CustomAfterMicrosoftCommonTargets` a value of its own, or its SDK does not build
  the logger. The tests run as without it.
- **Tests with Microsoft.Testing.Platform.** Not returned yet. Its
  [protocol](https://github.com/microsoft/testfx/blob/main/docs/mstest-runner-protocol/001-protocol-intro.md) lists the
  tests on request, then gives each one as it ends: Daodan would start the test program itself in place of `dotnet test`.
- **Build.** An MSBuild [logger](https://learn.microsoft.com/en-us/visualstudio/msbuild/build-loggers) hears each project
  and target start and end, with no total.
- **Restore.** Nothing: NuGet waits for a progress interface in MSBuild
  ([NuGet/Home#4346](https://github.com/NuGet/Home/issues/4346)).

## Code

- [`daodan/core/premap/project_files.py`](../../../daodan/core/premap/project_files.py): the static reader.
- [`daodan/core/premap/dotnet.py`](../../../daodan/core/premap/dotnet.py): the model source.
- [`daodan/core/preparation/dotnet.py`](../../../daodan/core/preparation/dotnet.py): the pin with its SHA-256 and the
  restore line; [`daodan/core/container_runner.py`](../../../daodan/core/container_runner.py) (`TOOLS["dotnet"]`).
- [`daodan/core/indexers/csharp.py`](../../../daodan/core/indexers/csharp.py): the analyzer.
- [`daodan/core/preparation/dotnet_progress/`](../../../daodan/core/preparation/dotnet_progress/): the logger that counts
  the tests of VSTest.
- [`daodan/core/dynamic/dotnet.py`](../../../daodan/core/dynamic/dotnet.py) and
  [`dotnet_record/`](../../../daodan/core/dynamic/dotnet_record/): the observer and its recorder;
  [`dynamic/runner.py`](../../../daodan/core/dynamic/runner.py): starts (family `dotnet`).

## Limits and known gaps

- C# only in steps 5 and 7: the analyzer and the observer list C# as their one language, and the observer reads
  `.csproj` test projects. An F# project is modelled at step 4 only.
- An evaluation that fails is a `model_failed` gap. A project in the format of Visual Studio .NET 2002 or 2003 is not
  indexed (`unavailable`); a project the workspace cannot load is a `workspace_failure` gap.
- A project that sets `TargetFrameworks` (one value included) is evaluated outside them, as MSBuild's outer build. Its
  unit, references and packages are that evaluation's, which holds no `Compile` item (the outer build globs none): the
  unit has no source roots. Its shared frameworks come from each inner build, evaluated with that `TargetFramework`. An
  inner build that fails is a `model_failed` gap naming its target framework, and the ones after it are not evaluated.
- Step 9: a shared framework (`FrameworkReference`) is a `nuget` component without a version, proven by MSBuild's
  evaluation. Its version is the runtime's, which `TargetFramework` selects, never a NuGet resolution. The identity is
  the `nuget` ecosystem of `daodan/core/ecosystems.py`, and with no version `daodan/core/versions.py` has nothing to
  compare. No advisory source covers NuGet, so every NuGet component stays visible as `unsupported_ecosystem`. Stack
  Analyzer names `Microsoft.AspNetCore.App` ASP.NET Core; `Microsoft.NETCore.App` is a library of each module with no
  technology.
- MSBuild's items do not name the SDKs a project imports. Step 4 has them from the files, so an SDK that an imported
  `.props` or `.targets` names (`<Sdk>` in a `Directory.Build.targets`) is not listed, nor is one of a `.wixproj`,
  `.sqlproj`, `.esproj` or `.proj` file.
- An SDK can add packages to its project by itself: `MSTest.Sdk` references `MSTest.TestFramework`, and `Aspire.AppHost.Sdk`
  references `Aspire.Hosting.AppHost`. The evaluation holds them, defined in a file outside the project. Step 4 lists one
  only where the project's `Directory.Packages.props` gives its version.
- An SDK that the .NET SDK carries is listed as a package where the project writes a version for it
  (`Microsoft.NET.Sdk/9.0.100`). MSBuild never asks NuGet for it: the resolver of the .NET SDK comes first (priority 5000
  against 6000) and ignores the version. **Example.** `Till.csproj` starts with `<Project Sdk="Microsoft.NET.Sdk/9.0.100">`.
  Daodan lists `Microsoft.NET.Sdk` 9.0.100, which MSBuild never asks NuGet for.
- With `Microsoft.Build.CentralPackageVersions`, the versions of `Packages.props` come from the evaluation. A
  `GlobalPackageReference` is read in `Directory.Packages.props` alone, not in `Packages.props` nor in a file that
  either imports.
- In a project with several target frameworks, a version written as an expression stays missing. Step 4 asks the inner builds
  for their shared frameworks, not for their packages. **Example.** `Till` targets `net8.0` and `net9.0` and asks for
  `Shop.Printer` at `$(PrinterVersion)`: Daodan lists it without a version.
- Where two conditions can hold together both rows seem to apply. MSBuild takes the first `<When>`, and the last `<Version>` of
  an item. Daodan gives each its own condition alone.
- In a group with a condition, an item whose versions all have one of their own has a further row without a version.
  **Example.** `Till.csproj` asks for `Shop.Printer` in a group for `'$(CI)' == ''`, with 8.0.1 for `net8.0` and 9.0.0 for
  `net9.0`. Daodan lists the two versions and, for the group's condition, the package without one.
- Where the central file gives one version under two conditions, MSBuild's answer for the project can stand beside the
  condition of the other. **Example.** `Shop.Printer` is 8.0.1 for `net8.0` and for `netstandard2.0`, and `Till` targets
  `netstandard2.0`. Daodan shows 8.0.1 with the condition of `net8.0`.
- Where `Directory.Packages.props` turns central package management off, a reference without a version still takes the one
  that the file gives: a project can turn it on again in a place that the reader does not follow. **Example.** The file sets
  `ManagePackageVersionsCentrally` to `false` and gives `Shop.Printer` 2.0.0, and `Till.csproj` asks for `Shop.Printer`
  without a version. Daodan lists 2.0.0 for `Till`, which NuGet does not take from there.
- A condition longer than 512 characters leaves its package without the condition and the version, and so do the conditions
  of the `<Version>` elements of one item when they are longer together. 512 is the longest version that Daodan reads
  (`MAX_LENGTH` in `daodan/core/versions.py`). An `<Otherwise>` after many branches can have such a condition.
- Each project repeats the versions that the central file gives to its packages. Where their conditions are together longer
  than 512 characters, or where more than one reference of the project waits for a version and the central file gives more
  than one, the project has the package without a version. The versions stay with `Directory.Packages.props`.
- A condition or a version that holds an address (`://`) is left out with the version: an address can hold a credential.
- NuGet stops reading `global.json` after `msbuild-sdks`. Daodan reads it whole, and takes no version where there is a syntax
  error anywhere in the file.
- A version written as `$(Name)` in a `Directory.Build.props` is missing. What MSBuild gives reaches the references of the
  project file alone.

  **Example.** `Directory.Packages.props` imports `Shared.props`, which adds `Shop.Analyzer` as a `GlobalPackageReference`.
  Every project gets the package, and Daodan does not list it. In the same way `Shop.Paper`, at `$(PaperVersion)` in
  `Directory.Build.props`, is listed without its version.
- NuGet reads the `global.json` above the solution when a solution is built, and the one above the project otherwise. Daodan
  takes the second.
- An SDK that NuGet cannot download stops the evaluation of its project (`model_failed`, MSB4236). The declaration stays.
- A test project that is an Aspire app host, or tests one with `Aspire.Hosting.Testing`, does not run:
  `tests_need_container_engine`. The execution gives the tests no container engine.
- A test framework that only a `Directory.Build.props` adds is not seen by the observer's plan.
- Observer gaps: `no_tests`, `tests_not_started`, `tests_failed`, `tests_timeout`, `tests_killed`, `recorder_failed`,
  `not_observed` (tests ran and no process recorded a call), `assemblies_unrecorded`, `sites_ambiguous`.
- scip-dotnet's released version writes no occurrence for a name with type arguments or a method group, and gives a
  reduced or generic call the first overload; the fork corrects the three. The register is in [upstream gaps](../../upstream-gaps.md#scip-dotnet-names-with-type-arguments-and-method-groups).
- NuGet packages are read from `api.nuget.org`; another feed opens only after the person approves it
  ([Open only package registries and toolchain hosts without asking](../../adr/2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)).
- A failed restore is `restore_failed`; an SDK that mise cannot install is `toolchain_unavailable`.
- The registries of a project are the hosts of the enabled sources NuGet lists in its folder, as the restore merges
  them: its `nuget.config` files, with `<clear />` and the disabled sources applied, and the container's user
  configuration, which brings `api.nuget.org` unless a `<clear />` drops it. Daodan reads no `nuget.config` itself.
- A listing NuGet refuses (a `nuget.config` that is no XML) is a `model_failed` gap of the folder: its package sources
  are not known, and the projects are read all the same.
- A source whose host names an environment variable (`%NAME%`) the container does not set is no registry. It is a
  `manifest_partial` gap of the folder, which never writes the source.

## Tests

- [`tests/test_codebase_map_premap_dotnet.py`](../../../tests/test_codebase_map_premap_dotnet.py)
- [`tests/test_nuget_project_sdks.py`](../../../tests/test_nuget_project_sdks.py): an SDK from its declaration to step 9.
- [`tests/test_codebase_map_premap_packages.py`](../../../tests/test_codebase_map_premap_packages.py): conditions, `Update` and
  `Remove`, and the join of the sources.
- [`mercury/src/rules/spec/nuget/component.test.ts`](../../../mercury/src/rules/spec/nuget/component.test.ts): the same in Mercury.
- [`benchmarks/mercury-kiri/native/test_05_nuget.py`](../../../benchmarks/mercury-kiri/native/test_05_nuget.py), with the real
  tools: which SDKs MSBuild imports, and what a restore selects.
- [`tests/test_codebase_map_indexers_csharp.py`](../../../tests/test_codebase_map_indexers_csharp.py)
- [`tests/test_codebase_map_dynamic_dotnet.py`](../../../tests/test_codebase_map_dynamic_dotnet.py)
- [`tests/test_tool_progress.py`](../../../tests/test_tool_progress.py) (`dotnet`), with the SDK of the machine.
- [`tests/test_real_jvm_build_tools.py`](../../../tests/test_real_jvm_build_tools.py), with the real tools.

Measures on real projects: [`benchmarks/tool-coverage/`](../../../benchmarks/tool-coverage/jvm-and-dotnet.md).
