# Ask Go and Cargo which system libraries a program with a window is compiled with

- **Status:** Accepted
- **Date:** 2026-12-27

## Context

A program with a window is often compiled with C libraries of the system that its toolkit does not need: ALSA for a sound,
mpv for a video. Daodan installed the packages of the toolkit and, for Rust, of the libraries that the crates declare for
system-deps. Halloy and Supersonic, two of the fifteen [real projects](../../benchmarks/window-starts/README.md#real-projects-from-the-source-to-the-window)
tried, stopped in their build for one library more. Building again after the error had
[not passed its rule](../../benchmarks/module-runtime/README.md): with at most two runs more, 3 or 4 of 12 projects got
past pkg-config, against the 8 it asks.

The build tool knows the libraries before it compiles anything of the project.

## Decision

1. For a start with a window that Go or Cargo builds, the preparation asks the tool which system libraries it is compiled
   with (`preparation/native_libraries.py`), after the restores and the toolkit's packages and before the build.
   - **Go:** `go list -e -deps` with the fields `CgoPkgConfig` and `CgoLDFLAGS` of every package, and the tags of the
     program's build. It compiles nothing.
   - **Cargo:** `cargo check` with the options of the program's build. Cargo runs the build scripts and says what they
     link (`build-script-executed`). Daodan's wrapper of pkg-config records the modules they ask for in vain, read only
     when the check fails: a crate whose script passed has another way to its library. The compiler answers at once,
     without work, for a crate that no script or procedural macro needs, as rust-analyzer does for the same reason.
2. The image's compiler and pkg-config say which of those are missing. Ubuntu's indexes, `system-libraries.tsv` and
   `system-pkgconfig.tsv`, give the package of each. Daodan installs a name that one package alone has. Any other name is
   a line of the preparation's log.
3. A build script stops at the first module it lacks. Daodan asks again what failed after each installation, until
   nothing more goes in. All the questions of a preparation share the time of one build, 15 minutes, and the folder of what
   they compile.
4. The build scripts are the project's code. They run in the container only, as the user `65532` of a restore, while the
   preparation of a program with a window is root's for APT. The copy of the project is that user's during the question,
   and it may read the sources of the crates, which stay root's.

**Example.** The shop's till, in Go, plays a video at the end of a sale: its package `player` has
`#cgo LDFLAGS: -lmpv`. Daodan installs `libmpv-dev`, then compiles the till, and its window opens. The shop's API, in the same
module and without a window, starts as before.

- A library that a crate names only in its source (`#[link(name = "xdo")]`) is not read. The build's own error then names
  what it lacks.
- A package that APT refuses is a gap and keeps none of the others out. None takes away a package that is there
  (`--no-remove`).
- The dependency check of step 9 is untouched. These are packages of Ubuntu's archive for this run, and the project
  declares no version of them. No ecosystem, version scheme or advisory source is added.

## Alternatives considered

- Build again after the error: it failed its rule, and the build spends its minutes before it says what it lacks.
- Read the compiler's error in the log: it has a header's path (`mpv/client.h`) and no fixed form.
- `links` of a crate: a word of its author's, `dbus` for `libdbus-1`.
- Install the packages of the CI job that builds the project: Daodan would choose a job that also packages or tests, and
  Halloy's job reads its list from a file with a shell command.
- Every `cargo check` in full: it compiles the program's crates, minutes of work that the build repeats.
- rust-analyzer's own wrapper of the compiler, which step 5 runs, in place of four lines of shell with its rule: a binary of
  44 MB that a start would have to download.
- The record of step 5's own `cargo check`: step 5 runs in another container and does not always run. It can come back if
  the time of this check weighs.
- Every program and not only those with a window: a server or a test suite of the corpus rarely lacks one, and each check
  has a cost.

## Consequences

- The build scripts and procedural macros of a Rust program with a window compile twice, once for the question and once
  for the build. The question took 10 seconds for Alacritty and 3 minutes and 38 seconds for Lapce on two CPUs, over the three
  minutes of the rule written before the runs. Letting the build reuse that work is the next step ([backlog](../backlog.md)).
- A Tauri program does not ask yet ([backlog](../backlog.md)).

## Evidence

- [`benchmarks/window-starts/README.md`](../../benchmarks/window-starts/README.md#the-libraries-a-program-is-compiled-with):
  ten real programs in Go, and the real runs.
- [`tests/test_preparation_native_libraries.py`](../../tests/test_preparation_native_libraries.py)

## Related

- [Read the window of a start from its build tool and its desktop entry](2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)
- [Install the Ubuntu packages the configure of a C or C++ project lacks](2026-12-27-install-the-ubuntu-packages-the-configure-of-a-c-or-cpp-project-lacks.md)
- [Resolve desktop wheel libraries from Ubuntu dependencies](2026-12-22-resolve-desktop-wheel-libraries-from-ubuntu-dependencies.md)
