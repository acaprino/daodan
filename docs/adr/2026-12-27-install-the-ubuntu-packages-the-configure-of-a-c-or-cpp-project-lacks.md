# Install the Ubuntu packages the configure of a C or C++ project lacks

- **Status:** Accepted
- **Date:** 2026-12-27

## Context

CMake and Meson stop at the first dependency they do not find. Without a complete configure CMake names no target, and
Meson only those of its source tree, with no build. Daodan then has no program to start, no test and no compile
database. Its image has compilers and a few libraries, but no Qt and no GTK: of 48 programs with a window drawn at random
from Ubuntu's archive, one configures on it ([measure](../../benchmarks/configure-packages/README.md)).

A project says which packages it needs in its CI, a Dockerfile or a README. Those lists are for another image, for
several jobs, or for a person. The build tool knows what is missing in this container: it has just looked for it.

## Decision

When a configure of CMake or Meson fails in step 4, the container installs what the tool itself did not find and
configures again (`container_runner`, `TOOLS[<tool>]["configures"]`; `preparation/configure_packages.py`).

1. **The evidence is the tool's own.** CMake's configure log
   ([`cmake-configure-log(7)`](https://cmake.org/cmake/help/latest/manual/cmake-configure-log.7.html)), at the place its
   File API gives, has each `find_package` and each program it looked for in vain. CMake writes these searches from
   version 4.1. Meson writes one line for each program. A wrapper of pkg-config records the modules that either of them
   asks for and it does not find.
2. **The package comes from Ubuntu's indexes.** Two tables, built every week from the archive, give the package of a
   pkg-config module and of a CMake configuration file (`preparation/libraries.py`). Ubuntu's `command-not-found` gives
   the package of a program.
3. **One name, one package.** Where several packages have the same file, the archive's own dependencies choose, if all
   the other projects are built with the same one. A package with a program's own name, which depends on the one that
   ships it, is the whole program. In every other case Daodan installs nothing and a `system_package_unavailable` gap
   names the packages.
4. **The program that installs is Daodan's, and the configure it repeats has no rights.** The program runs as root, for
   APT. Each configure inside it runs as the user 65532, with no capability and no way to gain one. A restore of vcpkg or
   Conan that the project declares runs again beside it as the root of that preparation, as it already does in step 5.
   Where that restore failed, there is no second run, and where it fails only in the second run, the first answer stays:
   Ubuntu's packages do not take the place of the declared ones. The packages Daodan needs for itself go away before the
   first round, so the project never finds one by chance. The container ends with the step. No host is added: Ubuntu's
   archives are already open to every run.
5. **The packages become facts of the project**, with the build file they are for. The index of step 5 installs them,
   and step 7 does so for each start and each test in the folders of that build, without asking. It goes by folder, like
   every installation in Daodan: a test of another tool there can use the build too, such as one of a Python extension.
   They are what the build itself looked for, so they are not an offer to choose, unlike the packages of
   [a Dockerfile](2026-12-22-offer-dockerfile-packages-only-by-explicit-selection.md) or of
   [another CI job](2026-12-26-install-a-ci-jobs-apt-names-on-daodans-image-and-check-each-one.md).
6. **It ends.** Each round installs at least one new package, for 20 rounds at most. A configure that still fails is the
   tool's own gap, with its message and the packages installed until then (`installed`): `model_failed` for CMake,
   `model_partial` for Meson. Where the second container itself fails, the first answer stays and a
   `system_packages_failed` gap says why. The same gap names a package that APT did not install while the configure still
   asks for it. The next analysis tries again.

**Example.** The shop's till is written in C++ with Qt 6, and its `CMakeLists.txt` asks for `Qt6` with `Widgets`. The
first configure stops: CMake's log says that it looked for `Qt6Config.cmake`. The table says that `qt6-base-dev` ships
it. Daodan installs it, configures again and finds `shop-till`, a program with a window. In step 7 the preparation
installs `qt6-base-dev` before it builds the till.

## Alternatives considered

- Install the packages of the project's CI or Dockerfile before the configure: they are for another image and other
  jobs, and most small projects have neither.
- Read CMake's error text: it has no fixed form. The log has one, with a version for each kind of event.
- `apt-file`: it answers the same question, but each container would download about 240 MB of indexes first.
- `apt-get build-dep`: it knows only the projects Ubuntu packages, and the packages of its own version of them.
- vcpkg or Conan in place of Ubuntu's packages: Daodan uses them where the project declares them. Building Qt from
  source takes hours.
- Look up the libraries that `find_library` did not find, and install first the dependencies that
  `meson introspect --scan-dependencies` lists: each was in the first version of the program. By the rule of the measure
  each had to bring two programs of 24. The libraries brought one in each of the two samples, with 50 packages more for a
  program that did not need them. Meson's list brought none.
- Ask the model for the names: the tool already states them. Daodan works without a model by default.
- An image with every toolkit inside: gigabytes for each run, and still without the next library.

## Consequences

- A second run of step 4 for a project whose configure fails, with a few minutes more, and with its vcpkg or Conan
  restore once more. A project that configures at once pays nothing.
- The versions are Ubuntu 24.04's. A project that needs a newer library still fails, and the gap has the tool's message.
- An optional dependency that the tool did not find before it stopped can be installed too. The build then has a part it
  would not have had.
- The folders of a project are configured one after the other in the same container: a folder also finds, and gets as
  its own, the packages installed for the ones before it. One that its own rounds left without something gets those of
  all the folders, because its last configure runs with them.
- A name in two packages waits for a person: the gap says which ones.
- A project that asks for a CMake older than 4.1 gets only what pkg-config did not find.
- A library that `find_library` looks for, or that a CMake module of the project looks for by compiling a test program, is
  not installed. The log has the failed compilation, but no event that names the library. The configure then stops with
  the project's own message.
- A nested project that looks for a library the same repository builds can get Ubuntu's copy of it.
- The packages join the inventory as `apt` components, like those of a CI job. No new ecosystem and no new source of
  advisories.

## Evidence

- [24 programs of Ubuntu, and 24 more never seen before](../../benchmarks/configure-packages/README.md)
- [`tests/test_preparation_configure_packages.py`](../../tests/test_preparation_configure_packages.py), on the logs of
  CMake 4.4.5, [`tests/test_preparation_libraries.py`](../../tests/test_preparation_libraries.py)
- The second run and its facts: `tests/test_codebase_map_container_runner.py`, `tests/test_codebase_map_premap_cmake.py`,
  `tests/test_codebase_map_premap_meson.py`, `tests/test_ci_prerequisites.py`, `tests/test_codebase_map_indexers_clang.py`
- [`tests/test_desktop_languages.py`](../../tests/test_desktop_languages.py) (`qt`, `gtk`): Daodan installed Qt 6 and GTK 4 in
  a real container and both windows opened ([run 52098754985](https://github.com/acaprino/daodan/actions/runs/52098754985))

## Related

- [Read the window of a start from its build tool and its desktop entry](2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)
- [Configure Meson without downloading wraps](2026-12-11-configure-meson-without-downloading-wraps.md)
- [Resolve desktop wheel libraries from Ubuntu dependencies](2026-12-22-resolve-desktop-wheel-libraries-from-ubuntu-dependencies.md)
