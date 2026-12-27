# The system packages a configure lacks

## Question

CMake and Meson stop at the first dependency they do not find. Daodan's image has no Qt and no GTK, so a desktop program
in C or C++ usually stops there: no targets, no window, nothing to build or start. Can Daodan learn from the tool itself
which Ubuntu packages are missing, install them and configure again?

## Component

`daodan/core/preparation/configure_packages.py`, with the tables `daodan/data/system-cmake.tsv` and
`system-pkgconfig.tsv`. `container_runner.py` runs it when a configure of step 4 fails, and when one passes without a
program that the project's menu opens
([decision](../../docs/adr/2026-12-27-install-the-ubuntu-packages-the-configure-of-a-c-or-cpp-project-lacks.md)).

## Method

Each program's Ubuntu source runs in a container of its own, on Daodan's image, with the configure of step 4: once as it
is, then with the rounds. Both run as the user 65532, the rounds with no way to gain rights, as in Daodan. The sample is
drawn before the measure and nobody replaces a program in it. It needs Docker and takes about ten minutes for 24
programs on four CPUs.

```sh
python benchmarks/configure-packages/sample.py | cut -d' ' -f1 | xargs python benchmarks/configure-packages/measure.py
python benchmarks/configure-packages/measure.py --variant without-module <source package> ...
python benchmarks/configure-packages/sample.py --seed 20261228 --without <the first 24 programs>
python benchmarks/configure-packages/measure.py --menu <source package> ...
```

## Decision rule

Written on 27 December 2026, before the first measure. The program was tried on eleven other projects while it was being
written, and none of them is in the sample.

The sample is 24 programs drawn at random, seed 20261227, from the Ubuntu 24.04 sources of `main` and `universe`: twelve
that build with CMake and twelve with Meson, whose build dependencies name Qt 5, Qt 6, GTK 3, GTK 4, SDL 2 or wxWidgets
([sample.py](sample.py)). Ubuntu builds each of them from its own packages, so each one can be configured.

1. The rounds enter if at least 12 of the 24 configure with them and at least 8 of those do not without them.
2. Each kind of evidence is measured by itself, taken away from the whole: CMake's lookups of a package, pkg-config's
   modules, libraries, programs, the dependencies Meson lists before a configure. One that brings fewer than two projects
   more is left out.
3. A name more than one package ships is never chosen. A project that needs one stays a gap that names the packages.
4. The rounds end within six. A project that needs more counts as not configured.

### The second sample

The first measure and a review changed the program, so its sample became development data:

- the rounds went from 6 to 20, because the GTK programs of GNOME ask for one package at a time;
- every run has CMake's own remedy for projects older than 3.5 (`preparation.cmake.POLICY`);
- a name in several packages goes to the one the other packages of the archive are built with, if there is one, and to
  the package with the program's own name, if that depends on the one that ships it;
- the libraries that `find_library` did not find and the dependencies that Meson lists left, by point 2;
- the names that Meson gives together (`Program sassc sass found: NO`) are alternatives, and CMake's own File API says
  where its log is.

Written after those changes and before the second measure: 24 more programs, drawn with seed 20261228 from the same pool
without the first 24, are measured once with the final program. Points 1 and 3 hold as they are, with the choice above
and 20 rounds. If the program fails point 1, the rounds go away.

Point 2 is measured again for the libraries, with `--variant with-library` on the same 24 programs. The first measure left
them out by one program, and gnome-calculator, which is in neither sample, stopped at a library while the scripts were
being tried. If they bring two programs of the second sample, they come back as the variant has them. Nothing else in the
program changes after this measure.

### Programs that a configure leaves out

A configure can pass and leave out a program whose toolkit it did not find. Transmission builds its GTK and Qt programs only
where the toolkit is there, so on Daodan's image it configures and has no window. The rule below was written on 27 December
2026 before its measure, and Transmission was tried first and does not count.

The rounds go on after a configure that passes, but only for a program that an entry of the project's menu opens and that no
configure builds. They install only the window toolkits that the configure looked for in vain, then what a failing configure
lacks. The configure that stays is the first that builds the most of these programs.

The programs are those of the two samples that configure with the rounds, 36, and 24 more that nobody had seen, drawn with
seed 20261229 from the same pool without the first 48.

1. The rounds for such programs enter if Transmission and at least one program of the samples get a program with a window
   that they did not have.
2. No program loses a target it has, and none ends with a configure that fails.
3. A program that gains no window keeps the packages it has.
4. A project with no such program does not run again. The others take at most as long again as the slowest of today, 158
   seconds.

A first variant went on for every toolkit looked for in vain, on the first 36 alone. It changed one program, v4l-utils, so the
final one asks the menu.

**Two additions**, with a rule written before trying them on the samples. NotepadNext, a real project that had stopped, was
tried first and does not count.

- Ubuntu keeps the commands of Qt 6, such as `qmake` and `moc`, in `/usr/lib/qt6/bin`: the folder goes at the end of `PATH`.
- Ubuntu ships Qt's private headers in packages apart (`qt6-base-private-dev`). A configure that still fails and asks for
  nothing more gets them once.

They enter if NotepadNext configures and builds its program. A project of the samples that configures today may lose no target
and no package. How many more of the others configure is reported, whatever the number.

## Result

27 December 2026, on Daodan `fcd1248d` with the change that added this page. CMake 4.4.5, Meson 1.12.1, Ubuntu 24.04.

**The rounds enter.** Of the 24 programs nobody had seen before, 18 configure with them and none without.

| Sample | Configured without the rounds | With them | Packages of a program, median and most | Seconds, median and most |
|---|---|---|---|---|
| [Second](results/second-sample.jsonl), never seen before | 0 of 24 | 18 of 24 | 6 and 26 | 58 and 114 |
| [First](results/first-sample.jsonl), which the changes were made on | 1 of 24 | 18 of 24 | 8 and 25 | 81 and 158 |

Packages and seconds are those of the programs that configure only with the rounds: 18 in the second sample, 17 in the
first.

What stopped the six programs of the second sample:

| Program | Tool | Cause |
|---|---|---|
| gtkcrypto | CMake | a library that `find_library` looks for: libgcrypt |
| openscad | CMake | the same: OpenGL's |
| spring | CMake | the same: Java's AWT |
| gnome-builder | Meson | LLVM, which Meson looks for through `llvm-config` and not with a `Program` line |
| pulseaudio | Meson | `doxygen`, the command of a `run_target`: Meson names it only in its error |
| wofi | Meson | it asks Mercurial for the revision of its folder, and Ubuntu's source is no repository |

**What each kind of evidence brings.** For the three kinds that stay, how many of the 17 programs of the first sample no
longer configure without it. For the two left out, how many more configure with it. A program can need several kinds.

| Evidence | First sample | Second sample | |
|---|---|---|---|
| pkg-config's modules | 13 | not measured | stays |
| CMake's packages | 7 | not measured | stays |
| Programs | 10 | not measured | stays |
| Libraries | 1 (kgamma5) | 1 (gtkcrypto) | left out: it had to bring two |
| The dependencies that Meson lists before a configure | 0 | 0 | left out |

The libraries also have a price. In the second sample khangman configures without them. With them it gets 50 packages
more, because CMake's `FindX11` looks for every library of X11.

### The programs of the menu

27 December 2026, on Daodan `a6690150`, with the same versions. **The rounds for the programs of the menu enter, and so do the
two additions.**

| Programs | Configured with the rounds | Ran again for a program of the menu | Got a window they did not have |
|---|---|---|---|
| [First two samples](results/first-two-samples-with-menu.jsonl), 48 | 36, as before | 3 | v4l-utils: `qv4l2` and `qvidcap` |
| [Third sample](results/third-sample.jsonl), 24, never seen before | 19 | 0 | none |

1. Transmission gets `transmission-gtk` and `transmission-qt`, with 12 packages in 108 seconds. v4l-utils gets its two programs
   in Qt, with 4 packages in 61 seconds.
2. No program lost a target, and none ends with a configure that fails.
3. The other two that ran again, gargoyle-free and gnome-sound-recorder, kept their packages. Every program that configured before has
   the packages it had.
4. Those two paid 11 and 14 seconds. No other program ran again.

NotepadNext configures and builds its program, with 8 packages in 43 seconds. The two additions made none of the other 17 programs
configure. Four of them got private headers of Qt 5 for nothing: kgamma5, musescore3, nitrokey-app and kde-spectacle.

What stopped the five programs of the third sample:

| Program | Tool | Cause |
|---|---|---|
| colorcode | CMake | its folder has no `CMakeLists.txt` |
| kde-spectacle | CMake | `qtwaylandscanner`, which KDE's `extra-cmake-modules` looks for in the folder of Qt 5's programs |
| nitrokey-app | CMake | it asks for the old behaviour of a policy that CMake 4 no longer has |
| phosh-mobile-settings | Meson | a library that `find_library` looks for: `sensors` |
| vtk9 | CMake | «The VTK::doubleconversion is being built, but a matching target was not created» |

A review after a first measure, on `88051cdd`, changed two things: a library made with a toolkit counts as a toolkit's
(`qt6-svg-dev`), and the rounds never trade the menu's programs that a configure already builds for fewer. This measure is
on the corrected program, and every project has the packages it had in the first.

So the gain on Ubuntu's programs is small, one in 72. Most of them ask for their toolkit with `REQUIRED`, and those that do not
are rarely in the menu. Transmission, one of the nineteen [real projects](../window-starts/README.md#real-projects-from-the-source-to-the-window),
is the case it was made for.

## Limits

- The programs are Ubuntu's own, so each has its dependencies in the archive, in the right version. A project that is not
  there can ask for a newer library, or for one Ubuntu does not ship.
- Only the configure was measured. No program was built or started. `tests/test_desktop_languages.py` does that, in Kiri,
  with one program in Qt and one in GTK.
- A program that a script of the installation puts in place is in no answer of Meson (`meson.add_install_script`). Its configure
  runs once more for nothing, as gnome-sound-recorder's does.
- Ubuntu ships a program called `bison` in `bison` and in `bison++`, so neither is installed. openscad stops there when
  it has the libraries.
- spring looks for `javah`, a tool that only JDK 8 has, and gets that JDK. It did not help.
- A review after the measure changed what the program says, not what it installs: the names in several packages are those
  the last configure still lacks, and a package that APT did not install is named. In the results spring still has the
  names of its first round.
