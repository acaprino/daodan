# Cross-cutting · Desktop windows

[← Services](../README.md#services) · [L3 · Run an analysis](../../README.md#shared-services) · [Run and observe →](../steps/07-run-and-observe.md)

> **Measured in:** [`benchmarks/gui-python`](../../../benchmarks/gui-python/README.md) (the decision rules and the
> runs) · [`benchmarks/gui-atspi`](../../../benchmarks/gui-atspi/README.md) (the accessibility bus, toolkit by toolkit) ·
> **Related:** [Link calls](../steps/05-link-calls.md) · [Run and observe](../steps/07-run-and-observe.md) ·
> [Container and egress](container-and-egress.md) · [Gap kinds](../../reference/gap-kinds.md)

## Responsibility

A desktop app answers on no port, so Daodan cannot visit it as it visits a page. This page follows one such app,
a Python program with a window, from its manifest to the calls a click on one of its buttons runs, in the order
things happen.

```text
5 link_calls          the graph of what a start runs    scip-python
6 find_entry_points   possible interface handlers       entry_points/desktop.py, entries._passed
7 run_and_observe     which start opens a window        launchers.surfaces, on that graph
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
   importing its module runs, then what its function calls. No model takes part in the walk.
2. **What the start needs.** The display specialist (`preparation/display.py`) gives it a screen and a session bus
   of its own (`PRIVATE_SCREEN`: `dbus-run-session` around `xvfb-run`) and the packages of the probe and the
   readers (`WINDOW`). The Python specialist adds the extra that installs the toolkit, the APT packages of the CI
   jobs that install the project, and for PyGObject the packages of its source build and the typelibs the code asks
   (`preparation/python.py`, `SOURCE_BUILDS`, `typelibs`).
3. **The start.** The driver (`dynamic/app.cjs`) runs the declared command unchanged. The app is ready when a
   window is viewable on its screen (`window_probe.py`, python-xlib): any window, a splash screen too.
4. **The calls of the start.** A Python start runs under the call recorder (`python_record.py`, `sys.monitoring`,
   Python 3.12 or later), loaded by a `sitecustomize.py` beside the project, which changes none of its files. The
   driver signals it (`SIGUSR2`, a *mark*) and the recorder writes the calls made since the last mark. The first
   mark holds the calls made until the window showed: observed edges of the run `app` (`edge_store.RUNS`).
5. **The controls.** A reader says what the window shows: each control with its role, its name and how it is
   pressed. Which reader answers depends on the toolkit ([Readers](#readers)).
6. **The presses.** Where the exploration is asked (`app.plan`'s `explore`), the driver presses each control a
   press is the use of, one at a time: a mark, the press, a pause (`WINDOW_LIMITS.settle`), a second mark. The calls
   between the two marks are what that press ran (`pressWindow`).
7. **What is kept.** The presses are written as one page of an exploration, `window:/`, in the file a browser's
   visit writes (`explore-<n>.json`). The host places it as it places a page's (`app.record`,
   `_join_control_calls`): a pressed control whose interval holds calls of the project becomes an observed entry
   of the kind «controllo dell'interfaccia», with its call tree (`observed_entries.candidates`).

## Readers

The [UI reader registry](ui-agent/lettori.md) lists native and visual coverage separately.
The table below describes the native readers in ordinary step 7. A window with no accessible
controls can still be a candidate for the [opt-in visual experiment](../../../benchmarks/ui-vision/window-vision.md).

A reader runs under the system interpreter in isolated mode (`/usr/bin/python3 -I`), outside the project's
environment, and puts no code in the app. All print the same object (`apps`, `nodes`, `controls`), which the host
checks before use (`app.WINDOW_READING`); the reader that read a window is the one that presses it.

| Reader | Asks through | Toolkits | A control is | A press is |
|---|---|---|---|---|
| `window_tk.py` | Tk's own `send` command, from the system's `tkinter` | Tk and ttk; of customtkinter the menus, which are Tk's | a widget with `invoke`, a menu's entry; none that Tk says is disabled | `invoke`, run from the app's own loop and waited for until the loop is free again |
| `window_reader.py` | the accessibility bus (AT-SPI, libatspi through PyGObject) | Qt 6 (PyQt6, PySide6), GTK 3, GTK 4 | an accessible that offers an action | its first action (`do_action(0)`), the one the toolkit calls the default |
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
- **A control that changed.** Before a press the reader finds the control again at its path, with its role and
  name; one that is no longer there is not pressed (`not_found_again`).
- **A window that holds the pointer.** In Tk a modal dialog or a posted menu holds the application's grab, and a
  person cannot reach the other windows: the Tk reader presses nothing outside it (`grabbed by`, a failed press).

## Limits and gaps

| What happens | What the result says |
|---|---|
| No reader has the window's controls | `window_not_explored`, with the cause: no Tk application answered (or why Tk's reader gave no reading, `tk_failed`) and the bus holds no tree |
| A press opens a modal dialog in a Tk app | the presses after it fail, each with the window that holds the grab |
| The start is not a Python app under the recorder | `window_not_explored`: the controls are read and counted, none is pressed |
| A press ends the app (a «Quit», a «Close») | `window_not_explored`, naming the control: the ones after it are not pressed |
| More than 40 presses, or 240 s of them | `explore_cap` |
| The recorder does not answer a mark | `call_tree_not_recorded`, with how many presses |

Known and not handled: what a press reveals (a dialog, a second window, another page of a tab) is not read again;
a press that opens a modal dialog leaves it open for the presses after it; one start and one reading per app. Each
is written when a measure on two cases asks for it ([the rules](../../../benchmarks/gui-python/README.md#decision-rule)).

## The dependency check

The readers add nothing to the dependency check of step 9
([the rule](../../../AGENTS.md#evoluzione-coordinata-del-controllo-delle-dipendenze-la-regola-del-proprietario-2026-12-13)).
They report classes, roles and texts of a window: no dependency of the analysed project becomes identifiable and no
field enters the inventory. Their packages (`preparation.display.WINDOW`: `xauth`, `python3-tk`, `python3-gi`,
`gir1.2-atspi-2.0`, `at-spi2-core`, `dbus-daemon`, `python3-xlib`) are Daodan's own tools in the container, in no
fact of the project, so they are not components of its inventory. The registry of ecosystems, `versions.py`, the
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
