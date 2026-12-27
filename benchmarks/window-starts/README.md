# The window of a program built with Cargo, CMake or Meson

## Question

Does Daodan know, before it starts a program, that the program opens a window? A program with a window that counts as a
web server is waited for on a port, and its start always fails.

## Component

`premap.cargo._window_crates` and `_display`, `premap/linked_windows.py` with `premap/cmake.py` and `premap/meson.py`
([decision](../../docs/adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)).

## Method

[measure.py](measure.py) runs the build tool's commands of step 4 for a real project and prints its starts with the
window each one has. It reads no desktop entry, so only the build tool speaks. It builds and starts nothing.

- **Rust:** nine projects of the [corpus](../../docs/reference/reference-corpus.md), at the commit of their
  `source.json`.
- **C and C++:** eight programs of Ubuntu 24.04, from their source packages with their build dependencies. The corpus has
  three C++ projects with a window, and their submodules make a configure long. The packages cover every toolkit of the
  rule but GLFW, and both tools.

It runs in a container of Ubuntu 24.04, for example:

```sh
docker run --rm -v "$PWD":/repo:ro <image> sh -c \
  'mkdir /src && cd /src && apt-get -qq build-dep -y zathura && apt-get -qq source zathura \
   && python3 /repo/benchmarks/window-starts/measure.py /src/*/'
```

`<image>` is `ubuntu:24.04` with the `deb-src` archives, `build-essential`, `pkgconf`, `git`, `curl`, `dpkg-dev` and
Python 3.13 with Daodan's packages. A Rust project needs only its folder in the place of the two `apt-get`.

## Decision rule

The truth is the project's own: its desktop entries and its documentation say which programs have a window. A test
program counts as one without. A rule stays if every program with a window is on `desktop` and no other one is. A missed
window is a limit to write. A program without a window put on `desktop` stops the rule until it is corrected.

## Result

27 December 2026, on Daodan `7131fb48` with the change that added this page. Cargo 1.99.1, CMake 4.4.5, Meson 1.12.1.

**Rust.** 61 of the 62 programs with a window are on `desktop`, and none of the 15 others is.

| Project | With a window | On `desktop` | Without | On `desktop` | Toolkit |
|---|---|---|---|---|---|
| alacritty | 1 | 1 | 0 | 0 | winit |
| neovide | 1 | 1 | 0 | 0 | winit |
| halloy | 1 | 1 | 0 | 0 | iced |
| iced (its examples) | 55 | 55 | 0 | 0 | iced |
| lapce | 1 | 1 | 1 | 0 | floem |
| czkawka | 3 | 2 | 6 | 0 | GTK 4, Slint |
| spotify-player | 0 | 0 | 1 | 0 | none: it draws in the terminal |
| clash-verge-rev, yaak | 0 | 0 | 7 | 0 | Tauri, which its own command starts |

The missed one is `cedinia` of czkawka. Its manifest declares Slint twice, for Android and for every other platform, and a
dependency for one platform says nothing ([limits](../../docs/reference/build-tools/cargo.md#programs-with-a-window)).

**C and C++.** The six projects that configure have seven programs with a window, all on `desktop`, and none of the
others is.

| Project | Tool | Programs on `desktop`, by library | Others |
|---|---|---|---|
| Transmission 4.0.5 | CMake | `transmission-gtk` (`gtk-4`), `transmission-qt` (`Qt5Widgets`) | 34 |
| qpwgraph 0.6.1 | CMake | `qpwgraph` (`Qt6Widgets`) | 0 |
| wxMaxima 24.02.1 | CMake | `wxmaxima` (`wx_gtk3u_core-3.2`) | 0 |
| CorsixTH 0.67 | CMake | `corsix-th` (`SDL2`) | 0 |
| Celluloid 0.26 | Meson | `celluloid` (`gtk-4`) | 0 |
| zathura 0.5.4 | Meson | `zathura` (`gtk-3`) | 0 |
| qBittorrent 4.6.3 | CMake | none: its configure asks for Qt 5, and the package installs Qt 6 | not known |
| FeatherPad 1.4.1 | CMake | none: it declares a CMake older than 3.5, which CMake 4 refuses | not known |

## Real projects, from the source to the window

**Question.** On a real project, does Daodan find by itself the program with a window, build it, start it and see the
window that the project's own code opens? The table above stops before the build, and
[`tests/test_desktop_languages.py`](../../tests/test_desktop_languages.py) opens small invented programs.

**Method.** [real.json](real.json) has nineteen projects of `examples/` with a program that opens a native window on Linux. For
each program it holds the file that declares it and the title of its first window, as a regular expression where part of it
changes. `source` says where the project's code gives that title. They were read before any run.
[`tests/test_real_windows.py`](../../tests/test_real_windows.py) takes the project at the commit of its `source.json`, with its
submodules. It reads it, prepares it, builds it and starts the program the case names, as the App does, and answers «allow once» to every
host. Where a folder has more than one start, the run also says which one the App would choose by itself. One project is one run on GitHub Actions ([command](../../docs/development.md#real-proofs)), so a lost one is run again alone.

**Rule.** A project passes when the first window opens with its title. A window with another title does not pass: it can be an
error. The measure says what to do next, and in this order:

1. A cause that the project's tool, or its documentation, answers for every project is a defect of Daodan. It is corrected, and only
   the projects it stopped run again.
2. A cause that needs something the container does not have (a graphics card, another program, an account) is a limit, written
   where the tool is documented.
3. No rule is written for one project.

**Left out**, and why:

- Python projects ([gui-python](../gui-python/README.md)), and web pages in a window of Electron or Tauri, which another part of
  Daodan drives.
- Flameshot: with no word on its command line it stays in the system tray and opens no window.
- Workbench: outside Flatpak it writes «Flatpak required» and ends.
- LocalSend: Daodan does not know the start of a Flutter program yet.
- ShareX's own program, for Windows alone. Its image editor is in.

**Result.** Step 4 was tried first, without a build, with Docker in the place of Kiri (27 December 2026, on `82a46845`).

| Step 4 | Projects |
|---|---|
| Finds the start and its window | alacritty, czkawka (both programs), fyne, halloy, ILSpy, lapce, neovide, ShareX's editor, Subtitle Edit, supersonic, YoutubeDownloader |
| Missed it, since corrected | DevToys, PeopleInSpace |
| Misses it | Dialect, PDFsam, Transmission |
| Not known: the machine of the trial was refused a download | iced, KotlinConf, NotepadNext |

What the misses say:

- **DevToys** makes its window with GTK 4 through the NuGet package `GirCore.Gtk-4.0`, which Daodan did not read. It does now
  ([.NET](../../docs/reference/build-tools/dotnet.md#programs-with-a-window)), and finds the window of DevToys.
- **PeopleInSpace** applies Compose's plugin beside `application`, and `run` is then `application`'s. Daodan knew that pair for
  JavaFX alone. It knows both now ([Gradle](../../docs/reference/build-tools/gradle.md#programs-with-a-window)): tried on a small
  project with the same two plugins, because Maven Central then refused the machine of the trial.
- **Dialect** asks for GTK 4.17.5, and Ubuntu 24.04, the system of Daodan's image, has 4.14.5: a limit of the image. The gap
  `model_partial` says it with Meson's own words.
- **PDFsam** has no Maven plugin that starts it. Its own script, `pdfsam.sh`, starts the packaged program, and a command that only a
  script writes is the [model's](../../docs/adr/2026-12-18-take-programmatic-commands-from-four-sources.md) to choose.
- **Transmission** builds its GTK and Qt programs only where the toolkit is there (`ENABLE_GTK`, `ENABLE_QT`, both `AUTO`). Its
  configure passes without them, and Daodan installs what a configure *fails* for lack of: neither program is built.

Lapce needed one more thing. With no word on its command line it starts itself again with `--wait` and ends
(`lapce-app/src/app.rs:3833`), and Daodan took the end of the command for the end of the program. A start with a window now
ends with [the last of its processes](../../docs/architecture/services/desktop-windows.md#the-path-of-one-app).
Czkawka's program in GTK 4 does not compile without `libgtk-4-dev`, which Daodan's image does not have. Daodan now installs
[what its crates declare](../../docs/reference/build-tools/cargo.md#programs-with-a-window).

No window has been opened yet.

## Limits

- The packages are installed before the measure. On that revision step 4 had none of them, and a project that requires Qt
  or GTK stopped at its configure. Step 4 now [installs what a configure lacks](../configure-packages/README.md).
- The first two tables built and started no program. `tests/test_desktop_languages.py` does that, in Kiri, on small invented programs: all
  ten windows of its first eight projects opened ([result](../../docs/adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md#decision)).
- SDL 3 and GLFW are only in the unit tests, by the name of their library.
- KeePassXC and Chocolate Doom are not in the table: they need vcpkg, whose address the machine of the measure refused.
  Nor is OpenTTD: it was left out after four minutes, before its configure, while step 3 was reading its code.
