# Read the window of a start from its build tool and its desktop entry

- **Status:** Accepted
- **Date:** 2026-12-27

## Context

A start with no surface is taken for a server: Daodan waits 90 seconds for a port. A program with a window opens none,
so its start always fails. Daodan knows the window of a Python program from the calls of its code. The other languages
need an answer of their own.

One package can hold a program with a window and a command line tool. A toolkit among the dependencies of the whole
package says nothing of each program. It can also be there for a test, a build script or another operating system.

The [reference corpus](../reference/reference-corpus.md) gives the measure. Of its 254 projects, 39 have a command that
opens a native window. Six of them start through .NET, two through Gradle and one through Go. Three are C++ programs
with Qt or GTK. Of the 39 projects, 13 also ship a desktop entry, the file that puts a program in the menu of a Linux
desktop. The corpus says that these forms exist. It does not decide which ones enter
([one case is enough for a general principle](../../AGENTS.md#principi-di-lavoro)).

The owner gave priority to finding and starting programs with a window (27 December 2026).

## Decision

The surface of a start comes from what the build tool states of that program, or from the project's desktop entry. No
name, folder or README is read for it.

| Source | The start is on `desktop` when | Declared or inferred |
|---|---|---|
| MSBuild ([.NET](../reference/build-tools/dotnet.md#programs-with-a-window)) | `OutputType` is `WinExe`, or the platform is Uno's `desktop`. Where every program of the project is for Windows the surface is `windows` | declared |
| MSBuild | an `Exe` project references GirCore's package for GTK 4, or one that brings it (libadwaita, GtkSourceView, WebKitGTK) | inferred |
| Gradle ([Gradle](../reference/build-tools/gradle.md#programs-with-a-window)) | the project applies Compose and has its `run` task | declared |
| Gradle | it applies `application` and the plugin of JavaFX or Compose | inferred |
| Maven ([Maven](../reference/build-tools/maven.md#programs-with-a-window)) | the effective POM configures `javafx-maven-plugin` with a `mainClass` | declared |
| Go ([Go](../reference/build-tools/go.md#programs-with-a-window)) | `go list` finds Fyne's or Gio's application package among the program's dependencies | inferred |
| Cargo ([Cargo](../reference/build-tools/cargo.md#programs-with-a-window)) | the binary's entry file names a crate whose own dependencies lead to `winit` or `gtk4-sys` | inferred |
| CMake and Meson ([CMake](../reference/build-tools/cmake.md#programs-with-a-window), [Meson](../reference/build-tools/meson.md#programs-with-a-window)) | the program's link line holds a library of Qt, GTK, wxWidgets, SDL or GLFW that makes windows | inferred |
| Desktop entry, for any language | an entry of the project runs that start's program alone, outside a terminal | declared |

**Example.** The shop's till is written in Go with Fyne, in `cmd/till`. `go list` says that it depends on
`fyne.io/fyne/v2/app`. Daodan compiles it, starts it on a private screen and waits for its window. The shop's server, in
the same module, has no such dependency: Daodan waits for its port, as before.

- A declared surface always holds. An inferred one gives way to `ui.json` (`dynamic.app.stated`), because a program can
  import a toolkit and open no window.
- A desktop entry never adds a command of its own. It says how a start that a build tool states shows itself
  (`premap.desktop_entries`), and which of the scripts that Meson installs is the program with a window
  ([decision](2026-12-27-install-a-program-with-a-window-before-it-starts.md)). An entry with an option or a subcommand after the program says nothing: the program could
  do something else than the start does. An entry with `Terminal=true` says nothing either.
- For Cargo, the graph of `cargo metadata` says which crates lead to a window, and tree-sitter's Rust grammar says which
  ones the entry file names (`premap.cargo._window_crates` and `_display`). A dependency for one platform, a test or a
  build does not count, nor does code under `cfg`. The package's own library counts when the package has such a crate.
  Of `winit` itself only `event_loop` counts, because its other modules open no window. Tauri's programs stay with
  [Tauri's own command](../architecture/steps/07-run-and-observe.md#active-surfaces).
- For CMake and Meson, the link line is the one the project's own configure resolved (`premap.linked_windows`). It also
  holds what the project's static libraries link. QtCore, wx's base and GIO say nothing: programs without a window use
  them too.
- The snapshot records `.desktop` files and their templates (`.desktop.in`), as it records `.service` files.
- The preparation installs the system packages that each toolkit's documentation or its published binaries name
  (`preparation.display.DESKTOP`), only for a start with a window. GirCore names each package after the library it binds,
  so for its programs the list is the one NuGet restored (`preparation.dotnet.typelibs`). A Rust program gets the
  development packages of the libraries that its crates declare for system-deps, whose purpose is that «other tools can
  read them» (`premap.cargo._system_packages`). They are facts of the project, like
  [those a configure lacks](2026-12-27-install-the-ubuntu-packages-the-configure-of-a-c-or-cpp-project-lacks.md). What
  the crates do not declare, [Cargo says before the build](2026-12-27-ask-go-and-cargo-which-system-libraries-a-program-with-a-window-is-compiled-with.md).
- A Go program with a window is compiled before its start (`go build -o /dev/null`, which writes no program). The first
  compilation of Fyne's or Gio's C code can take minutes, and the wait for a window is 90 seconds. Every .NET start that
  runs here is built first too, for the same reason: `dotnet build <file>`, for the framework of the start. `dotnet run` compiles inside the wait,
  and Subtitle Edit's compilation alone passes it.

Decision rule, written before the measure. One small invented program for each row runs in Daodan's container, beside a
program with no window from the same tool. A row stays if its window shows on the private screen and the other program
stays off `desktop`. A row whose window does not show is corrected once from the tool's documentation, then removed.

The measure ran on 27 December 2026 ([run 52081712394](https://github.com/acaprino/daodan/actions/runs/52081712394)):

| Tool | Windows opened | What stopped the others |
|---|---|---|
| Go | 2 of 2 (Fyne, Gio) | |
| Cargo | 1 of 1 (egui) | |
| Maven | 1 of 1 (JavaFX) | |
| Gradle | 1 of 2 (JavaFX) | Compose: Java and Kotlin compiled for two versions of the JVM |
| MSBuild | 0 of 1 (Avalonia) | the SDK had no runtime for the program's version of .NET |
| CMake, with a desktop entry | 0 of 1 (X11) | the CMake that Daodan installed was the project's oldest one |

Each program with no window stayed off `desktop`. The three that did not open had one correction, the same for all: how
Daodan [chooses the version of a tool](2026-12-27-meet-a-projects-minimum-with-the-latest-release-and-the-tools-own-switch.md).
After it all three opened, with their titles ([run 52098371828](https://github.com/acaprino/daodan/actions/runs/52098371828)).
Qt with CMake and GTK with Meson, whose toolkits Daodan installs, joined them ([run 52098754985](https://github.com/acaprino/daodan/actions/runs/52098754985)).
Then Uno's `desktop` platform and two GNOME programs of Meson, in Python and in JavaScript ([run 52106647272](https://github.com/acaprino/daodan/actions/runs/52106647272)).
So all the rows stay: thirteen windows of thirteen, in eleven small projects. GirCore's packages are read from recorded
answers of the SDK, and no window of theirs has been measured yet. The
[register of versions](../upstream-gaps.md#toolchains-and-build-tools) has the versions.

## Alternatives considered

- Leave the surface to the model: Daodan runs without one by default, and `ui.json` still overrides an inferred surface.
- Wait for a window and a port at once, for every start: a server would run on a screen with a window toolkit's packages
  it never uses, and a program that opens neither would still look like a failure of the project.
- Read the toolkit from the source of each language, as for Python: the build tool already answers for the program as
  it is built, with its indirect dependencies. Cargo alone answers for the whole package, so the entry file decides
  which of its programs.
- Prepare a screen for every Rust package that depends on a toolkit: its command line tools would wait for a window.
- A list of Rust toolkits (iced, Slint, egui, floem): each new one would need a row. They all lead to the same few crates.
- Read `find_package` and `dependency()` calls: they say what a project looks for, not which program uses it.
- Take the start itself from the desktop entry: its command is the installed program's. How to build, install and run it
  from the project is the build tool's to say.
- Start WPF and Windows Forms: they need Windows, and Daodan's container is Linux. The owner chose to complete Linux first
  (27 December 2026): no Wine and no Windows Sandbox for now.
- `wails dev` for Wails: it needs its own command, which no source of the project declares as a start.
- Build a Rust program again after installing what pkg-config did not find: tried for every Rust and Go build, and it did not
  [pass its rule](../../benchmarks/module-runtime/README.md). The declared libraries need no second build.
- Wait longer for a Go window instead of compiling first: a window that never comes would take over 16 minutes to say so.

## Consequences

- A start with a window that these sources see runs on a private screen, and Daodan reads its controls. It presses them
  only for a Python program: the calls of the others are not recorded
  ([limits](../architecture/services/desktop-windows.md#limits-and-gaps)).
- A project with several target frameworks, which `dotnet run` refuses without a choice, starts on the first one the
  container can run.
- A program for Windows alone is a start on the `windows` surface, which step 7 does not run. The gap
  `ui_execution_deferred:windows` names its project file and says why. In its folder a start that can run goes first.
- A window that neither a build tool nor an entry states still counts as a web server: a Java program with Swing through
  `application`, a Rust one whose toolkit is declared for one platform only, or a C++ one whose toolkit only a shared
  library of the project links. No project of the corpus starts a Swing window.
- A C or C++ project that requires a toolkit Daodan's image lacks gets
  [its Ubuntu package](2026-12-27-install-the-ubuntu-packages-the-configure-of-a-c-or-cpp-project-lacks.md). Where the
  configure still stops, a gap says why, and a project of CMake has no start.
- A program linked with a toolkit it does not use, or a server that shares a library with a program with a window, can
  wait for a window that never comes. The person or `ui.json` can say otherwise.
- The preparation of a Go window installs development packages, about 200 with their dependencies.

## Evidence

- [`tests/test_codebase_map_premap_dotnet.py`](../../tests/test_codebase_map_premap_dotnet.py), on recorded answers of
  the .NET SDK 10.0.404 (`tests/fixtures/premap/dotnet/desktop-programs`)
- [`tests/test_codebase_map_premap.py`](../../tests/test_codebase_map_premap.py) (Go and Gradle),
  [`tests/test_codebase_map_premap_maven.py`](../../tests/test_codebase_map_premap_maven.py)
- [The windows read on real projects](../../benchmarks/window-starts/README.md) in Rust, C and C++, and the Cargo cases
  of `tests/test_codebase_map_premap.py` (`test_cargo_desktop_reads_the_toolkit_whose_own_dependencies_open_windows`).
  [What two Rust windows needed](../../benchmarks/minimum-product/pilot.md#rust-window-evidence) to open in the container
- [`tests/test_codebase_map_premap_linked_windows.py`](../../tests/test_codebase_map_premap_linked_windows.py), on
  recorded answers of CMake 4.4.5 and Meson 1.13.1
- [`tests/test_codebase_map_premap_desktop_entries.py`](../../tests/test_codebase_map_premap_desktop_entries.py)
- [`tests/test_preparation_libraries.py`](../../tests/test_preparation_libraries.py) and
  [`tests/test_codebase_map_dynamic_app.py`](../../tests/test_codebase_map_dynamic_app.py): the packages and the
  compilation before the start
- [`tests/test_desktop_languages.py`](../../tests/test_desktop_languages.py): the measure of the decision rule
  ([command](../development.md#real-proofs))

## Related

- [Install a program with a window before it starts](2026-12-27-install-a-program-with-a-window-before-it-starts.md)
- [Install the Ubuntu packages the configure of a C or C++ project lacks](2026-12-27-install-the-ubuntu-packages-the-configure-of-a-c-or-cpp-project-lacks.md)
- [Meet a project's minimum with the latest release and the tool's own switch](2026-12-27-meet-a-projects-minimum-with-the-latest-release-and-the-tools-own-switch.md)
- [Take programmatic commands from four sources, and give launch files to the model as command nodes](2026-12-18-take-programmatic-commands-from-four-sources.md)
- [Start a Cargo binary with the subcommand the project's own systemd service gives it](2026-12-24-start-a-cargo-binary-with-the-subcommand-its-systemd-service-gives.md)
