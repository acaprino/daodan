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
  configure passes without them, and Daodan installed what a configure *fails* for lack of: neither program was built. Daodan
  now also looks for [the toolkit of a program that the project's menu opens](../configure-packages/README.md#programs-that-a-configure-leaves-out),
  and finds both.

Lapce needed one more thing. With no word on its command line it starts itself again with `--wait` and ends
(`lapce-app/src/app.rs:3833`), and Daodan took the end of the command for the end of the program. A start with a window now
ends with [the last of its processes](../../docs/architecture/services/desktop-windows.md#the-path-of-one-app).
Czkawka's program in GTK 4 does not compile without `libgtk-4-dev`, which Daodan's image does not have. Daodan now installs
[what its crates declare](../../docs/reference/build-tools/cargo.md#programs-with-a-window).

**The windows.** 27 December 2026, one run for each project, on `windows-2025` with Kiri 0.3.2. The runs are on Daodan
`4dd0959a`. A project that stopped for a defect ran again on the revision that corrects it: Fyne and Supersonic on `5b721ccd`, NotepadNext and
Subtitle Edit on `88051cdd` and then on `2585b279`. Transmission, whose programs step 4 did not know at first, ran on `3c164ba5`.
Supersonic, Halloy and Lapce ran on `b4255c1f`, which [installs their libraries](#the-libraries-a-program-is-compiled-with), and
Lapce again on `da6823fc`. Of the nineteen projects, Dialect and PDFsam have no start to try.

**Thirteen projects of seventeen opened a window of their own.** The others stop for a limit, below.

| Project | Toolkit | Window | Run |
|---|---|---|---|
| NotepadNext | Qt 6 | opened in 4 seconds, 300 controls, on the third run | [52113112582](https://github.com/acaprino/daodan/actions/runs/52113112582), [52116545187](https://github.com/acaprino/daodan/actions/runs/52116545187), [52118650934](https://github.com/acaprino/daodan/actions/runs/52118650934) |
| Subtitle Edit | Avalonia | opened in 12 seconds, 53 controls, on the third run | [52113126117](https://github.com/acaprino/daodan/actions/runs/52113126117), [52116543025](https://github.com/acaprino/daodan/actions/runs/52116543025), [52118648996](https://github.com/acaprino/daodan/actions/runs/52118648996) |
| ShareX's image editor | Avalonia | opened in 47 seconds, 39 controls | [52113121842](https://github.com/acaprino/daodan/actions/runs/52113121842) |
| KotlinConf | Compose | opened in 37 seconds | [52113103809](https://github.com/acaprino/daodan/actions/runs/52113103809) |
| PeopleInSpace | Compose | opened in 33 seconds | [52113117138](https://github.com/acaprino/daodan/actions/runs/52113117138) |
| YoutubeDownloader | Avalonia | opened in 16 seconds, 5 controls | [52113135206](https://github.com/acaprino/daodan/actions/runs/52113135206) |
| Fyne | Fyne | opened in 12 seconds, on the second run | [52113084595](https://github.com/acaprino/daodan/actions/runs/52113084595), [52114083599](https://github.com/acaprino/daodan/actions/runs/52114083599) |
| Alacritty | winit | opened in 11 seconds | [52113068528](https://github.com/acaprino/daodan/actions/runs/52113068528) |
| iced | iced | opened in 11 seconds | [52113094353](https://github.com/acaprino/daodan/actions/runs/52113094353) |
| Czkawka, `czkawka_gui` | GTK 4 | opened in 5 seconds, 60 controls | [52113074148](https://github.com/acaprino/daodan/actions/runs/52113074148) |
| Czkawka, `krokiet` | Slint | not compiled in 15 minutes | the same |
| Transmission, both programs | GTK 4, Qt 6 | opened in 2 seconds each, 59 and 70 controls | [52127103252](https://github.com/acaprino/daodan/actions/runs/52127103252) |
| Supersonic | Fyne | opened in 13 seconds, on the third run | [52113130864](https://github.com/acaprino/daodan/actions/runs/52113130864), [52114304012](https://github.com/acaprino/daodan/actions/runs/52114304012), [52128863694](https://github.com/acaprino/daodan/actions/runs/52128863694) |
| Lapce | floem | opened in 84 seconds, on the second run | [52128873886](https://github.com/acaprino/daodan/actions/runs/52128873886), [52133439144](https://github.com/acaprino/daodan/actions/runs/52133439144) |
| Neovide | winit | another window: its error, Neovim is missing | [52113108306](https://github.com/acaprino/daodan/actions/runs/52113108306) |
| DevToys | GTK 4 | did not build | [52113079335](https://github.com/acaprino/daodan/actions/runs/52113079335) |
| Halloy | iced | not compiled in 15 minutes, on the second run | [52113089654](https://github.com/acaprino/daodan/actions/runs/52113089654), [52128852597](https://github.com/acaprino/daodan/actions/runs/52128852597) |
| ILSpy | Avalonia | did not build | [52113099109](https://github.com/acaprino/daodan/actions/runs/52113099109) |

The time goes from the start command to the end of the reading of the controls. Where AT-SPI gives none, the table has none, and about ten
of the seconds are the reader's wait. On those revisions the .NET programs but Subtitle Edit, and those in Compose, compiled inside that
time. The others were built before it.

Defects of Daodan, corrected (point 1 of the rule):

- **Fyne** and **Supersonic**: their CI asks `actions/setup-go` for `stable`, a name mise does not have. Daodan now gives mise
  [its own name](../../docs/upstream-gaps.md#version-support).
- **NotepadNext**: its configure runs `qmake`, which Ubuntu keeps outside `PATH` for Qt 6, and then needs Qt's private headers,
  which Ubuntu ships apart. Daodan now [has both](../../docs/reference/build-tools/cmake.md). The second run knew its window under the
  wrong file: `qt_add_executable` is a function of Qt's, which calls `add_executable` in a file of its own. Daodan now names the
  first line of the project on the way to it.
- **Subtitle Edit**: `dotnet run` compiled it inside the 90 seconds of the wait. Daodan now
  [builds a .NET program first](../../docs/reference/build-tools/dotnet.md#programs-with-a-window). In the second run it ended at once with
  code 1 and no message. It lets Avalonia draw with OpenGL alone, and Avalonia refuses the software renderer through GLX. The
  container now has EGL, which it accepts.
- **Halloy** needs `libasound2-dev`, and **Supersonic** `libmpv-dev`. The first reading of these runs called both a limit, because
  no manifest declares the package. It was wrong: their own tools say it before the build
  ([below](#the-libraries-a-program-is-compiled-with)).
- **Lapce** was built and started in its first run, and the result was lost. A request of the program was still waiting when the run
  ended, and Daodan ran it again: the second run found less memory free than its limit, and that gap took the place of the first
  result. Daodan now [keeps the first](../../docs/architecture/services/container-and-egress.md). The second run opened the window with
  little to spare: `lapce-core/build.rs` watches `../.git/HEAD`, which Daodan's copy does not have, so `cargo run` compiled three crates
  again for 68 of the 90 seconds of the wait ([backlog](../../docs/backlog.md)).

Limits (point 2):

- **Krokiet**, Czkawka's program in Slint, and **Halloy** were still compiling when the 15 minutes of a build ended, on the three
  and four CPUs that the runs had. Halloy had compiled 570 crates of about a thousand: its development profile is optimized.
- **Neovide** draws the window of Neovim, a program apart that no file of the project declares for its start.
- **DevToys** needs another project built first, an order that only its solution states, and **ILSpy**'s build runs PowerShell
  ([.NET](../../docs/reference/build-tools/dotnet.md#programs-with-a-window)).

## The libraries a program is compiled with

**Question.** Halloy and Supersonic stopped in their build for a library of the system. Do Go and Cargo name such libraries before
the build, and only those the program needs
([decision](../../docs/adr/2026-12-27-ask-go-and-cargo-which-system-libraries-a-program-with-a-window-is-compiled-with.md))?

**Go.** [go_libraries.py](go_libraries.py) runs Daodan's own program for ten real ones, nine in Fyne or Gio and portal_patterns in FLTK,
each at one commit, in Daodan's image with the packages of the toolkit. It needs Docker, installs the packages and compiles nothing. The programs were chosen by name, before any
answer. Beside each is what its CI installs for the compilation, over the toolkit's packages. 27 December 2026, Go 1.27.3, one minute for the ten:

| Program | Lacks | Package | Its CI adds |
|---|---|---|---|
| Supersonic | `libmpv.so` | `libmpv-dev` | the same |
| FyneDesk | `libpam.so` | `libpam0g-dev` | `libpam-dev`, a name of the same package |
| portal_patterns | GLU, Pango, HarfBuzz, D-Bus, libdecor | `libglu1-mesa-dev`, `libpango1.0-dev`, `libharfbuzz-dev`, `libdbus-1-dev`, `libdecor-0-dev` | `libglu1-mesa-dev`, `libpango1.0-dev`, which bring some of the others |
| chapar | `libwgpu_native.so` | none: the library is inside the module, and only the log says it | nothing more |
| cryptopower, evebuddy, rymdport, slydes, terminal | nothing | | nothing more |
| gotraceui | nothing | | it has no CI |

Go names every library that those CIs add for the compilation and the image lacks (it has `libffi-dev` and `libpng-dev`, which two
of them also install). Of the packages it gives, `libharfbuzz-dev`, `libdbus-1-dev` and `libdecor-0-dev` are in no list of the CIs:
`libpango1.0-dev` brings the first, and the FLTK library of portal_patterns gives the other two to the linker.

**Cargo.** Its build scripts are code of the project, so they run in Kiri alone. The rule for those runs, written before them:

1. Halloy and Supersonic open their window, or stop for something else than a library of a table.
2. Alacritty, which opened before, still opens.
3. The question adds at most three minutes to the preparation of a program.

A run that fails point 1 or 2 is a defect to correct, and point 3 decides whether the question stays as it is.

27 December 2026, on `b4255c1f`, and Lapce again on `da6823fc`. Points 1 and 2 hold:

| Program | Installed over the toolkit's packages | The program |
|---|---|---|
| Supersonic | `libmpv-dev` | its window opened ([52128863694](https://github.com/acaprino/daodan/actions/runs/52128863694)) |
| Halloy | `libasound2-dev`, and 12 packages of X11 | compiled past the 15 minutes of a build, with no library missing ([52128852597](https://github.com/acaprino/daodan/actions/runs/52128852597)) |
| Alacritty | nothing | its window opened as before, and the question took 10 seconds ([52128885515](https://github.com/acaprino/daodan/actions/runs/52128885515)) |
| Lapce | nothing | its window opened, and the question took 3 minutes and 38 seconds on two CPUs ([52133439144](https://github.com/acaprino/daodan/actions/runs/52133439144)) |

**Point 3 does not hold for Lapce**, by 38 seconds. The free memory of that machine gave the container two CPUs of its four, and the
question compiled build scripts and macros that the build then compiled again in its nine minutes. So the question does not stay as
it is: the next step is to let the build reuse what the question compiled ([backlog](../../docs/backlog.md)). Halloy's log does not
say how long its question took.

A script that passes can still have asked pkg-config in vain, and Daodan reads those names where another script failed. This is where
Halloy's packages of X11 come from: `x11-dl` works without them, and they do no harm.

Lapce's first run showed one more defect. Its question failed at `fnv`, whose `lib.rs` is `rw-r-----` in its package: Cargo
unpacks it so, and the user of the build scripts could not read it. Daodan now lets that user read the sources of the crates.

## Limits

- The packages are installed before the measure. On that revision step 4 had none of them, and a project that requires Qt
  or GTK stopped at its configure. Step 4 now [installs what a configure lacks](../configure-packages/README.md).
- The first two tables built and started no program. `tests/test_desktop_languages.py` does that, in Kiri, on small invented programs: all
  ten windows of its first eight projects opened ([result](../../docs/adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md#decision)).
- SDL 3 and GLFW are only in the unit tests, by the name of their library.
- KeePassXC and Chocolate Doom are not in the table: they need vcpkg, whose address the machine of the measure refused.
  Nor is OpenTTD: it was left out after four minutes, before its configure, while step 3 was reading its code.
