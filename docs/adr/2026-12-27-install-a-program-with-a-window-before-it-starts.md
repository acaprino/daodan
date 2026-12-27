# Install a program with a window before it starts

- **Status:** Accepted
- **Date:** 2026-12-27

## Context

Daodan started a C or C++ program from its build folder. A program with a window often needs more than its own file: its
settings, icons, translations and data are where the build tool's installation puts them. GLib ends a program whose
settings (its GSettings schema) are not installed, with `Settings schema 'com.example.till' is not installed`. Of the
19 programs with Meson that [configure in the sample from Ubuntu](../../benchmarks/configure-packages/README.md#result),
11 ship such a schema, by Ubuntu's own list of each package's files.

Some programs exist only once they are installed. A GNOME program in Python or JavaScript is not a target of its Meson
build: Meson writes a script or a link among the installed programs. Daodan had no start for those.

## Decision

1. A program with a window that Meson or CMake builds starts after the installation its build tool declares:
   `meson install --no-rebuild -C <build>` or `cmake --install <build>`, in the run's container and nowhere else
   (`preparation.display.installed`). Other programs start as before.
2. A program that Meson installs in `/usr/bin` and that is no executable target is a start when a desktop entry of the
   project opens it. Meson says what it installs and where (`meson introspect --installed`). The entry only tells the
   program with a window from the other scripts installed there.
3. Such a script gets what no linker checks for it: Ubuntu's Python, the JavaScript interpreter that `gjs-1.0` names, and
   the package of each library its sources name (`gi.require_version("Gtk", "4.0")`, `gi://Gtk?version=4.0`), read from
   the syntax tree (`preparation.typelibs`). An import with no version (`gi://Adw`) gets the only version Ubuntu has. Where
   Ubuntu has several, it takes the one that the other libraries bring.

**Example.** The shop's till is written in Python with GTK 4. Its `meson.build` installs the script `shop-till` and its
settings, and `com.example.till.desktop` has `Exec=shop-till %U`. Daodan builds the project, installs it, starts
`/usr/bin/shop-till` and sees the window «Till». `shop-export`, a script the same build installs and no entry opens, is
not a start.

- Meson configures with `--prefix=/usr`, where Ubuntu itself installs. With Meson's default, `/usr/local`, Ubuntu's Python
  does not look for modules where Meson puts them
  ([Meson's documentation](https://mesonbuild.com/Builtin-options.html#python-module)). CMake keeps the prefix the
  project's configure chose.
- The installation is part of the start and not of the build. A run with private settings builds in another container, and
  the two share only the project's copy and Daodan's folder.
- An installation that fails leaves its last 20 lines in the app's log, and the program starts anyway: it may need
  nothing of what is missing.
- The programs that `gnome.post_install` runs are installed before the configure. The configure passes without one of
  them, and `meson install` then runs none of the project's scripts, not even the one that compiles the settings.
- `find_installation()` with no name takes the Python that runs Meson, which here is Meson's alone. A Meson
  [machine file](https://mesonbuild.com/Machine-files.html#binaries) names Ubuntu's, only for a project that starts such
  a script.

## Alternatives considered

- Set `GSETTINGS_SCHEMA_DIR`, `XDG_DATA_DIRS` and `PYTHONPATH` to the source and build folders: a list of variables that
  grows with each library. Many programs also have the installed paths written inside.
- `meson devenv`: it sets those variables for a build folder, but a program that is not a target has no file there with
  its installed paths, and the settings are found only where the project declares it.
- Install in another folder (`DESTDIR`): the program looks for its files at the final paths.
- Install every program: a server or a command line tool runs from its build folder today, and its container has no root.
- Take the program from the desktop entry alone: it says a name, not which file, nor how it gets there.
- Start every script that Meson installs: export and maintenance scripts would run, some of which change files.

## Consequences

- The project's installation scripts run in the container, as its build does. They run in the container that starts the
  program, which is removed after the run.
- A compiled program still runs from its build folder, after the installation. One that looks for its data from its own
  place (`applicationDirPath() + "/../share"`) does not find it. The installed copy would, but it no longer has the path
  of the project's own libraries, and nobody has measured it.
- A program with a window that Autotools builds is not installed.
- A Python program that Meson installs is started by its build tool, so it runs without the call recorder: Daodan reads
  its controls and presses none.
- CMake has no list of the scripts a project installs: `install(PROGRAMS)` adds no start.
- A script whose name in `Exec` is a variable (`Exec=@APP_ID@`) has no start.
- A script installed as it is, with `#!/usr/bin/env python3`, takes the Python of the tools where the project states a
  version. That one has no `gi`.
- An older JavaScript program (`imports.gi.versions.Gtk = '3.0'`) gets the library only if its build asks for it.

## Evidence

- [`tests/test_codebase_map_premap_meson.py`](../../tests/test_codebase_map_premap_meson.py), on recorded answers of
  Meson 1.13.1 (`tests/fixtures/premap/meson/installed-programs`)
- [`tests/test_preparation_installed_programs.py`](../../tests/test_preparation_installed_programs.py): the command, the
  order of the preparation, the sources read
- [`tests/test_desktop_languages.py`](../../tests/test_desktop_languages.py) (`meson-python`, `meson-gjs`, `gtk`, `qt`): each
  reads something that only the installation puts in place. The first two ran on 27 December 2026 with Daodan's own
  commands and image, in Docker and not in Kiri: both windows opened in a second, each with its title. The four in Kiri are
  **unverified** ([command](../development.md#real-proofs)).

## Related

- [Read the window of a start from its build tool and its desktop entry](2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)
- [Install the Ubuntu packages the configure of a C or C++ project lacks](2026-12-27-install-the-ubuntu-packages-the-configure-of-a-c-or-cpp-project-lacks.md)
- [Configure Meson projects without downloading wraps](2026-12-11-configure-meson-without-downloading-wraps.md)
