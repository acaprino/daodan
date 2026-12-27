# Read the window of a start from its build tool and its desktop entry

- **Status:** Accepted
- **Date:** 2026-12-27

## Context

A start with no surface is taken for a server: Daodan waits 90 seconds for a port. A program with a window opens none,
so its start always fails. Until now Daodan knew the window of a Python program, from the calls of its code, and of a
Rust one that uses `winit`.

The [reference corpus](../reference/reference-corpus.md) gives the measure. Of its 254 projects, 39 have a command that
opens a native window. Six of them start through .NET, two through Gradle and one through Go. Three are C++ programs
with Qt or GTK. Of the 39 projects, 13 also ship a desktop entry, the file that puts a program in the menu of a Linux
desktop. The corpus says that these forms exist. It does not decide which ones enter
([one case is enough for a general principle](../../AGENTS.md#principi-di-lavoro)).

The owner gave priority to finding and starting programs with a window (27 December 2026).

## Decision

The surface of a start comes from what the build tool states, or from the project's desktop entry. No name, folder or
README is read for it.

| Source | The start is on `desktop` when | Declared or inferred |
|---|---|---|
| MSBuild ([.NET](../reference/build-tools/dotnet.md#programs-with-a-window)) | `OutputType` is `WinExe` and the target framework is not for Windows alone | declared |
| Gradle ([Gradle](../reference/build-tools/gradle.md#programs-with-a-window)) | the project applies Compose and has its `run` task | declared |
| Gradle | it applies `application` and the JavaFX plugin | inferred |
| Maven ([Maven](../reference/build-tools/maven.md#programs-with-a-window)) | the effective POM configures `javafx-maven-plugin` with a `mainClass` | declared |
| Go ([Go](../reference/build-tools/go.md#programs-with-a-window)) | `go list` finds Fyne's or Gio's application package among the program's dependencies | inferred |
| Desktop entry, for any language | an entry of the project runs that start's program alone, outside a terminal | declared |

**Example.** The shop's till is written in Go with Fyne, in `cmd/till`. `go list` says that it depends on
`fyne.io/fyne/v2/app`. Daodan compiles it, starts it on a private screen and waits for its window. The shop's server, in
the same module, has no such dependency: Daodan waits for its port, as before.

- A declared surface always holds. An inferred one gives way to `ui.json` (`dynamic.app.stated`), because a program can
  import a toolkit and open no window.
- A desktop entry never adds a start. It says how one that a build tool states shows itself
  (`premap.desktop_entries`). An entry with an option or a subcommand after the program says nothing: the program could
  do something else than the start does. An entry with `Terminal=true` says nothing either.
- The snapshot records `.desktop` files and their templates (`.desktop.in`), as it records `.service` files.
- The preparation installs the system packages that each toolkit's documentation or its published binaries name
  (`preparation.display.DESKTOP`), only for a start with a window.
- A Go program with a window is compiled before its start (`go build -o /dev/null`, which writes no program). The first
  compilation of Fyne's or Gio's C code can take minutes, and the wait for a window is 90 seconds.

Decision rule, written before the measure. One small invented program for each row runs in Daodan's container, beside a
program with no window from the same tool. A row stays if its window shows on the private screen and the other program
stays off `desktop`. A row whose window does not show is corrected once from the tool's documentation, then removed.
The measure has not run yet: every row is «unverified» in the
[register of versions](../upstream-gaps.md#toolchains-and-build-tools) until it has.

## Alternatives considered

- Leave the surface to the model: Daodan runs without one by default, and `ui.json` still overrides an inferred surface.
- Wait for a window and a port at once, for every start: a server would run on a screen with a window toolkit's packages
  it never uses, and a program that opens neither would still look like a failure of the project.
- Read the toolkit from the source of each language, as for Python: the build tool already answers for the program as
  it is built, with its indirect dependencies.
- Take the start itself from the desktop entry: its command is the installed program's. How to build and run it from the
  project is the build tool's to say.
- Start WPF and Windows Forms: they need Windows, and Daodan's container is Linux.
- `wails dev` for Wails: it needs its own command, which no source of the project declares as a start.
- Wait longer for a Go window instead of compiling first: a window that never comes would take over 16 minutes to say so.

## Consequences

- A start with a window that these sources see runs on a private screen, and Daodan reads its controls. It presses them
  only for a Python program: the calls of the others are not recorded
  ([limits](../architecture/services/desktop-windows.md#limits-and-gaps)).
- A project with several target frameworks, which `dotnet run` refuses without a choice, starts on the first one the
  container can run.
- A program for Windows alone has no start. Its technology is still recognized.
- A window that neither a build tool nor an entry states still counts as a web server: a Java program with Swing through
  `application`, or a C++ program with Qt and no desktop entry.
- The preparation of a Go window installs development packages, about 200 with their dependencies.

## Evidence

- [`tests/test_codebase_map_premap_dotnet.py`](../../tests/test_codebase_map_premap_dotnet.py), on recorded answers of
  the .NET SDK 10.0.404 (`tests/fixtures/premap/dotnet/desktop-programs`)
- [`tests/test_codebase_map_premap.py`](../../tests/test_codebase_map_premap.py) (Go and Gradle),
  [`tests/test_codebase_map_premap_maven.py`](../../tests/test_codebase_map_premap_maven.py)
- [`tests/test_codebase_map_premap_desktop_entries.py`](../../tests/test_codebase_map_premap_desktop_entries.py)
- [`tests/test_preparation_libraries.py`](../../tests/test_preparation_libraries.py) and
  [`tests/test_codebase_map_dynamic_app.py`](../../tests/test_codebase_map_dynamic_app.py): the packages and the
  compilation before the start
- [`tests/test_desktop_languages.py`](../../tests/test_desktop_languages.py): the measure of the decision rule, still to
  run ([command](../development.md#real-proofs))

## Related

- [Take programmatic commands from four sources, and give launch files to the model as command nodes](2026-12-18-take-programmatic-commands-from-four-sources.md)
- [Start a Cargo binary with the subcommand the project's own systemd service gives it](2026-12-24-start-a-cargo-binary-with-the-subcommand-its-systemd-service-gives.md)
