# Meet a project's minimum with the latest release and the tool's own switch

- **Status:** Accepted
- **Date:** 2026-12-27

## Context

A project says which version of a tool it was written for in three ways: it asks for one version (`.tool-versions`,
`global.json`), it states the oldest one it takes (`cmake_minimum_required`), or it names the version its program is
made for (`net10.0`). Only the first one is a request.

Daodan chooses the latest stable release where the project asks for none
([decision](2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)). In the first real run of
programs with a window (27 December 2026), three of eight did not start because of the version:

- CMake 3.10, the minimum of a project, was installed as if the project had asked for it. It has no `cmake -S . -B`.
- The latest .NET SDK, 11, brings its own runtime alone. A program for .NET 10 found none.
- The latest JDK, 27, is newer than what the project's Kotlin plugin can write for. Java compiled for 27, Kotlin for 24,
  and the plugin stopped the build.

## Decision

1. A CMake minimum (the File API's `minimumCMakeVersion`) is not a version to install. Where Daodan installs CMake, it
   takes the latest stable release, unless another declaration of the project, also in a folder above, asks for a
   version (`preparation.requests`, `preparation.cmake.oldest`). The index keeps its own CMake when that one meets the
   minimum (`indexers.clang.wanted`).
2. Where a new release refuses an older project, Daodan uses the switch that release documents for whoever runs the
   project. It never changes the project's files.

| Tool | What the new release refuses | Its own switch | Where Daodan sets it |
|---|---|---|---|
| CMake 4 | a project whose minimum is below 3.5 | [`CMAKE_POLICY_VERSION_MINIMUM=3.5`](https://cmake.org/cmake/help/latest/envvar/CMAKE_POLICY_VERSION_MINIMUM.html) | `preparation.cmake.POLICY`, in every run |
| .NET | a program for a major version whose runtime is not installed | [`DOTNET_ROLL_FORWARD=Major`](https://learn.microsoft.com/dotnet/core/versions/selection) | `preparation.dotnet.FORWARD`, in every run |
| Kotlin's Gradle plugin | Java and Kotlin compiled for two versions of the JVM | [`kotlin.jvm.target.validation.mode=warning`](https://kotl.in/gradle/jvm/target-validation) | `preparation.jvm.HEAD`, in the `gradle.properties` of the run's own Gradle home |

None of the three changes a project that already works: CMake reads the switch only for a minimum below it, .NET takes
the next major version only when the runtime is missing, and Kotlin's check only decides between a warning and an error.

**Example.** The shop's till is a C++ program whose `CMakeLists.txt` begins with `cmake_minimum_required(VERSION 3.10)`.
Daodan installs the latest CMake, which builds it by the rules of version 3.10. The preparation log names the release.
If the shop also has a `.tool-versions` with `cmake 3.31.6`, Daodan installs 3.31.6.

## Alternatives considered

- Install the minimum: many projects write one that is years old and build with a newer CMake every day.
- Install the runtime of each .NET target beside the SDK: exact, but it takes another download for each version, and a
  program for a version that is no longer published still would not start.
- Choose an older JDK when the project applies Kotlin: Daodan would need a table of which plugin writes for which JVM,
  and it would grow old with each release of either.
- Edit the project's build files: the person would see results of a project that is not theirs.

## Consequences

- A program for .NET 10 can run on .NET 11. Its behavior can differ where .NET 11 changed. A project that needs one
  version says so in `global.json`, and Daodan installs that SDK.
- Classes made by Java and Kotlin for two versions of the JVM run here on the JDK that compiled them. They would not run
  on an older one, which is what the plugin's check is for: Daodan delivers no package.
- A new major release can still refuse a project for another reason. Its message stays in the gap.

## Evidence

- [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py)
  (`test_the_oldest_cmake_a_project_takes_is_met_by_the_newest`,
  `test_every_run_carries_what_an_older_project_needs_from_a_newer_tool`),
  [`tests/test_codebase_map_indexers_clang.py`](../../tests/test_codebase_map_indexers_clang.py),
  [`tests/test_codebase_map_indexers_jvm.py`](../../tests/test_codebase_map_indexers_jvm.py)
- [CMake 4.4.5 on 24 programs of Ubuntu](../../benchmarks/configure-packages/README.md)
- [`tests/test_desktop_languages.py`](../../tests/test_desktop_languages.py): the three programs, whose windows opened
  after this change ([run 52098371828](https://github.com/acaprino/daodan/actions/runs/52098371828))

## Related

- [Resolve project toolchains and use the latest stable by default](2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)
- [Read the window of a start from its build tool and its desktop entry](2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)
