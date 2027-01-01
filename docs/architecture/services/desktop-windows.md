# Cross-cutting · Desktop windows

[← Services](../README.md#services) · [L3 · Run an analysis](../../README.md#shared-services) · [Run and observe →](../steps/07-run-and-observe.md)

> **Measured in:** [`benchmarks/gui-python`](../../../benchmarks/gui-python/README.md) (the decision rules and the
> runs) · [`benchmarks/gui-atspi`](../../../benchmarks/gui-atspi/README.md) (the accessibility bus, toolkit by toolkit) ·
> **Related:** [Link calls](../steps/05-link-calls.md) · [Run and observe](../steps/07-run-and-observe.md) ·
> [Container and egress](container-and-egress.md) · [Gap kinds](../../reference/gap-kinds.md) · **Problems met:**
> [Tool playbook](../../reference/tool-playbook.md#desktop-windows-electron-and-tauri)

## Responsibility

A desktop app answers on no port, so Daodan cannot visit it as it visits a page. This page follows one such app,
a Python program with a window, from its manifest to the calls a click on one of its buttons runs, in the order
things happen. A program in another language follows the same path up to its controls, which are read and not pressed
([limits](#limits-and-gaps)).

```text
4 find_modules        the starts a build tool or a      premap/{cargo,cmake,meson,dotnet,go,gradle,
                      desktop entry gives a window      maven,desktop_entries}.py
5 link_calls          the graph of what a start runs    scip-python
6 find_entry_points   possible interface handlers       entry_points/desktop.py, entries._passed
7 run_and_observe     which other start opens one       launchers.surfaces, on that graph
                      the system packages it needs      preparation.display, preparation.python
                      the start, on a private screen    app.cjs, window_probe.py
                      the calls of the start            python_record.py
                      the controls the window shows     a reader per toolkit family
                      one press per control             pressWindow, between two marks of the recorder
8 assemble_graph      observed edges, observed entries  edge store (run "app"), observed-controls.json
```

The app, the probe, the window readers and the recorder all run in Daodan's container.
Before launch, [Step 6](../steps/06-find-entry-points.md) reads the saved graph and syntax trees.
A function passed to a toolkit can also be a timer or a logging hook. Only the dynamic record names the
pressed control. Sharing its recording interval does not establish which function handled the press.

## The path of one app

1. **Which start opens a window.** A start a file states as a window is on the `desktop` surface
   (`[project.gui-scripts]`, a `ui.json` target). One with no surface of its own (a program of `[project.scripts]`,
   of `setup.cfg` or of `setup()`) is put there when what starting it runs reaches a desktop toolkit. The walk is on
   the graph `link_calls` built with scip-python (`script_discovery/launchers.py`, `surfaces` and `reaches`): what
   importing its module runs, then what its function calls. No model takes part in the walk. In the other languages
   the build tool answers ([Rust](../../reference/build-tools/cargo.md#programs-with-a-window),
   [C and C++](../../reference/build-tools/cmake.md#programs-with-a-window), [.NET](../../reference/build-tools/dotnet.md#programs-with-a-window),
   [Go](../../reference/build-tools/go.md#programs-with-a-window),
   [Gradle](../../reference/build-tools/gradle.md#programs-with-a-window),
   [Maven](../../reference/build-tools/maven.md#programs-with-a-window)). In every language a desktop entry of the
   project (`*.desktop`, `*.desktop.in`) that runs the start's program alone, outside a terminal, says that it opens a
   window ([decision](../../adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)).

   **Example.** The shop's till is a program that Autotools builds. Its `shop-till.desktop` has `Exec=shop-till %U`, so
   Daodan waits for its window. For the shop's `stock-top`, whose entry has `Terminal=true`, nothing changes.

   A GNOME program in Python or JavaScript is only a script that
   [Meson installs](../../reference/build-tools/meson.md#programs-that-are-not-targets): the entry says which one it is. A
   program for Windows alone gets no window here, and
   [the gap](../../reference/build-tools/dotnet.md#programs-with-a-window) `ui_execution_deferred:windows` names it.
2. **What the start needs.** The display specialist (`preparation/display.py`) gives it a screen and a session bus
   of its own (`PRIVATE_SCREEN`: `dbus-run-session` around `xvfb-run`) and the packages of the probe and the
   readers (`WINDOW`). The Python specialist adds the extra that installs the toolkit, the APT packages of the CI
   jobs that install the project, and for PyGObject the packages of its source build and the typelibs the code asks
   (`preparation/python.py`, `SOURCE_BUILDS`; `preparation/typelibs.py`). For Rust, .NET, Go, Gradle and Maven the display specialist
   adds the packages their toolkits name (`DESKTOP`), and for a .NET program the libraries of the GirCore packages it is
   restored with (`preparation.dotnet.typelibs`). A Rust program in GTK builds with the libraries
   [its crates declare](../../reference/build-tools/cargo.md#programs-with-a-window). Then the go command and Cargo say
   what else the program is compiled with, and the preparation installs what the image lacks
   (`preparation/native_libraries.py`,
   [decision](../../adr/2026-12-27-ask-go-and-cargo-which-system-libraries-a-program-with-a-window-is-compiled-with.md)). A C or C++ program needs its
   toolkit's development packages to build, and they bring the rest. A .NET program, and a Go program with a window, are compiled before their start. One that Meson or CMake builds
   is also [installed before its start](../../adr/2026-12-27-install-a-program-with-a-window-before-it-starts.md), where it
   looks for its settings and data.
3. **The start.** The driver (`dynamic/app.cjs`) runs the declared command unchanged. The app is ready when a
   window is viewable on its screen (`window_probe.py`, python-xlib): any window, a splash screen or an error too. The
   observation has its title. Neovide, for one, opens a window that says Neovim is missing. A command that
   ends well before its window can leave it to a process it started: the start ends with the last of its processes.
   A process with a session of its own (`setsid`) is not followed.

   **Example.** The shop's editor starts itself again with `--wait` and ends, to give the terminal back. Daodan keeps
   waiting for the window of the second process, and stops that one at the end. An editor that ends with an error is
   not started at once, whatever it left running.
4. **The calls of the start.** A Python start runs under the call recorder (`python_record.py`, `sys.monitoring`,
   Python 3.12 or later), loaded by a `sitecustomize.py` beside the project, which changes none of its files. The
   driver signals it (`SIGUSR2`, a *mark*) only if the registered process still belongs to
   the session and Linux reports a handler in `SigCgt`. A missing marker reply leaves
   an evidence gap. The recorder writes the calls made since the last mark. The first
   mark holds the calls made until the window showed: observed edges of the run `app` (`edge_store.RUNS`). A Python
   program that Meson installs is started by its build tool and runs without the recorder: its controls are read and
   none is pressed.
5. **The controls.** A reader says what the window shows: each control with its role, its name and how it is
   pressed. Which reader answers depends on the toolkit ([Readers](#readers)).
6. **The presses.** Where the exploration is asked (`app.plan`'s `explore`), the driver presses each control a
   press is the use of, one at a time: a mark, the press, the wait for the app ([After a press](#after-a-press)), a
   second mark. The calls between the two marks are what that press ran (`pressWindow`).
7. **What is kept.** The presses are written as one page of an exploration, `window:/`, in the file a browser's
   visit writes (`explore-<n>.json`). The host places it as it places a page's (`app.record`,
   `_join_control_calls`): a pressed control whose interval holds calls of the project becomes an observed entry
   of the kind «controllo dell'interfaccia», with its call tree (`observed_entries.candidates`).

## Readers

The [UI reader registry](ui-agent/lettori.md) lists native and visual coverage separately.
The table below describes the native readers in ordinary step 7. A window with no accessible
controls can still be a candidate for the [opt-in visual experiment](../../../benchmarks/ui-vision/window-vision.md).

A reader runs under the system interpreter in isolated mode (`/usr/bin/python3 -I`), outside the project's
environment, and puts no code in the app. All print the same object (`apps`, `nodes`, `controls`, and whether the
reading is `complete`), which the host checks before use (`app.WINDOW_READING`); the reader that read a window is
the one that presses it.

| Reader | Asks through | Toolkits | A control is | A press is |
|---|---|---|---|---|
| `window_tk.py` | Tk's own `send` command, from the system's `tkinter` | Tk and ttk; of customtkinter the menus, which are Tk's | a widget with `invoke`, a menu's entry; none that Tk says is disabled | `invoke`, run from the app's own loop and waited for until the loop is free again |
| `window_reader.py` | the accessibility bus (AT-SPI, libatspi through PyGObject) | Qt 6 (PyQt6, PySide6), GTK 3, GTK 4 | an accessible that offers an action, with whether it is enabled and shown | its first action (`do_action(0)`), the one the toolkit calls the default, then waited for until the app is free and quiet |
| none | | Dear PyGui, Kivy; PyQt5 from its wheel; the buttons customtkinter draws on Tk | | the gap `window_not_explored`, or for customtkinter no control read |

- **The order.** The driver asks Tk first (`readWindow`): a Tk application answers at once on its display, while
  the bus has to be waited for (`WINDOW_READ`, 10 s) before it is known to hold no tree. Tk's reading is the
  window's where it has controls. Where no Tk application answers, or the one that answers shows no control (a Qt
  app that keeps a hidden Tk root), the bus is asked, and its controls are the window's. One reader per start: a
  start with Tk controls and Qt or GTK ones gets Tk's alone.
- **Why the bus needs help for Qt.** Qt 6 puts its windows on the bus only if a screen reader was up at its start,
  or with `QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1`, which the start is given (`display.ACCESSIBLE`).
- **Which controls are pressed.** Those whose press is their use: buttons, check boxes, radio buttons, menu items,
  tabs, links (`WINDOW_ROLES`, in the bus's role names; the Tk reader gives its controls the same names). A field
  that asks a value and a list's row are read and not pressed. Daodan accepts both `push button` and
  `button` and preserves the exact role for the second check. The [GTK 3 benchmark](../../../benchmarks/ui-vision/agent.md)
  observed `button` with libatspi 2.56.2.
- **A window that changed.** After the first attempt the ordinary batch [checks the window](../../adr/2026-12-21-stop-native-actions-when-the-window-changes.md)
  before every further attempt. The original X11 ID must be the only visible top-level input/output window.
  The guided visit can renew the reading and verify its next target.
- **A control that changed.** Before a press the reader finds the control again at its path, with its role and
  name; one that is no longer there is not pressed (`not_found_again`).
- **What a reading left unread.** `complete` is false where the reader stopped at a limit (`cut`, a control past
  the 300th) or did not read a branch (`unread`: a node that left the bus or the display, one below the walk's
  depth). What is not among the controls of such a reading was not read, which is not absent.
- **Enabled and shown.** The bus's reader says of each control whether it is `enabled` and `showing`: `yes`, `no`,
  or `unknown` where its states were not read. They are told and not used yet: a disabled control is still read and
  pressed, until a measure on two projects says what leaving it out removes
  ([M2](../../plans/esplorazione-ui-guidata-dall-ai/osserva-agisci-verifica.md#piano-di-verifica)). GTK gives a
  disabled button its action and the state `no`; Qt gives it no action, so it is no control. Tk's reader reads only
  what Tk says is enabled, so its controls carry no states.

### After a press

A press answers with its `delivery`, apart from what it did in the app. The driver writes it on the control's entry
(`app.EXPLORATION`), with the `effect` where the reader waited for the app.

| `delivery` | When | After it |
|---|---|---|
| `not_delivered` | the control was not found again, another window held the grab, or the app refused the action: nothing was sent | the press may be tried again |
| `delivered` | the reader asked the action and the app accepted it | the calls of the interval say what ran |
| `uncertain` | the bus or the send failed while the action was asked, the reader gave no answer, or a guided press did not show what it expected | the press is not sent again |

The bus's reader then waits for the app in place of a fixed pause. It hears the app's events on the bus, listened to
from before the action, until none came for 0.4 s (`QUIET`); it then asks the app a question only its loop answers.
An app that takes its time to answer was busy with what the press ran, and the wait goes on after it, up to 2 s
(`LIMIT`; a question asked just before the limit can take as long again). GTK and Qt run the action after they accepted it, so a handler longer than the pause used to end outside
its interval ([measured](../../../benchmarks/gui-atspi/README.md#the-turn-of-a-press)).

| `ended` | `effect` | What the wait saw |
|---|---|---|
| `silent` | `not_observed` | no event; the app was free. This does not say that nothing ran: the calls say that |
| `quiet` | `observed` | events, then none |
| `limit` | `indeterminate` | the app was still busy or still speaking at the limit |

Tk's reader asks Tk's loop instead and hears no event: its presses carry no `effect`, and the driver holds its pause
(`WINDOW_LIMITS.settle`, 400 ms) after them. An effect that begins after 0.4 s with the app free and silent (a timer)
is outside the wait, as it was outside the pause.
- **A window that holds the pointer.** In Tk a modal dialog or a posted menu holds the application's grab, and a
  person cannot reach the other windows: the Tk reader presses nothing outside it (`grabbed by`, a failed press).

## Limits and gaps

**Example.** Cedar opens its checkout window. The driver presses three of four controls and a
confirmation dialog appears. The report keeps the three presses and says why the fourth was skipped.
If the readers found no actions in the first place, the report shows their counts.

| What happens | What the result says |
|---|---|
| The reading contains no control with an action | `window_not_explored` with the reader and element count. For an empty AT-SPI reading, include the Tk failure if known. An empty reading cannot identify a toolkit. |
| The original window disappears, changes or has company | `window_not_explored` reports successful presses, eligible controls and the number skipped for that reason. Those controls carry `window_unavailable`, `window_changed` or `multiple_windows` and `not_delivered`. |
| The start is not a Python app under the recorder | `window_not_explored`: the controls are read and counted, none is pressed |
| A C or C++ project requires a toolkit that Daodan's image lacks | Daodan [installs its Ubuntu package](../../reference/build-tools/cmake.md#system-packages-the-configure-lacks) and configures again. Where that is not enough, `model_failed` at step 4 and no start for CMake, `model_partial` for Meson |
| A C or C++ project builds a program of its menu only where it finds a toolkit | The same packages, installed only [for that program](../../reference/build-tools/cmake.md#system-packages-the-configure-lacks). Where it does not come, the start is missing |
| A press ends the app (a «Quit», a «Close») | `window_not_explored`, naming the control: the ones after it are not pressed |
| More than 40 presses, or 240 s of them | `explore_cap` |
| The recorder does not answer a mark | `call_tree_not_recorded`, with how many presses |

The ordinary batch uses one reading per start. It leaves controls revealed by a press for a later visit.
The [native sequence](../../../benchmarks/gui-atspi/README.md#remaining-actions-from-a-previous-window) checks
this against the events recorded by each application.

## The dependency check

The readers add nothing to the dependency check of step 9
([the rule](../../../AGENTS.md#evoluzione-coordinata-del-controllo-delle-dipendenze-la-regola-del-proprietario-2026-12-13)).
They report classes, roles and texts of a window: no dependency of the analysed project becomes identifiable and no
field enters the inventory. Their packages (`preparation.display.WINDOW`: `xauth`, `python3-tk`, `python3-gi`,
`gir1.2-atspi-2.0`, `at-spi2-core`, `dbus-daemon`, `python3-xlib`) are Daodan's own tools in the container, in no
fact of the project, so they are not components of its inventory. Nor are the system packages Daodan chooses for a
toolkit (`DESKTOP`), those of an installation (`preparation.meson.POST_INSTALL`, `gjs`) and of the libraries that a
Python or JavaScript program names (`preparation.typelibs`) or a GirCore one is restored with, nor of
those a Go or Rust program is compiled with (`preparation.native_libraries`): they come from Ubuntu's archive for this run, and the project
declares no version of them. The toolkit itself is a package of NuGet, Go or Maven, already in the inventory. The registry of ecosystems, `versions.py`, the
advisory sources and the catalogue are untouched.

## A reader for another toolkit

A toolkit gets a reader only where it has an official way to be asked from outside the app (the
[golden rule](../../../AGENTS.md#regola-doro)); a click on a point of the screen (`xdotool`, PyAutoGUI) knows no
control and is not one. To add it:

1. Try the toolkit's way in a spike under `benchmarks/`, on a toy app and on a real one, and write the decision
   rule in `benchmarks/gui-python/README.md` before the corpus run: at least two cases.
2. Write `dynamic/window_<toolkit>.py` with the two commands of the others (a reading, `press CONTROL`), printing
   the object `app.WINDOW_READING` checks, with its name in `by`; state in the file what it costs in CPU and memory.
3. Name it in `WINDOW_READERS` and in `readWindow`'s order (`app.cjs`), carry it into the container
   (`runner.py`, beside `WINDOW_READER`) and into the cache key of the exploration (`app.explore`), and give its
   packages to `preparation.display.WINDOW`.
4. Measure on the corpus (`explore=true`) and write the Result.

---

[Reading guide](../../README.md#shared-services) · [What did a run observe? →](../steps/07-run-and-observe.md)
