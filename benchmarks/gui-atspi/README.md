# Reading and pressing a Python desktop window through AT-SPI

## Status

The first prototype was measured on 15 December 2026 on toy apps outside Daodan's container. AT-SPI reads and presses
Qt 6, GTK 3 and GTK 4 windows; the PyQt5 wheel and tkinter give no tree. It is the spike of F4 of the plan in the
project thread «Completare avvio e click delle GUI Python». The reading and the press are now in the product
(`daodan/core/dynamic/window_reader.py`, measured in [GUI Python](../gui-python/README.md)). A Tk window, which gives no tree
here, is read and pressed through Tk's own `send` instead (`daodan/core/dynamic/window_tk.py`, the rule «F4, a
toolkit's own reader» of `benchmarks/gui-python`).

## Question

A desktop start is ready when its window shows, and the window is then the gap `window_not_explored`
(`daodan/core/dynamic/app.py`). Can a reader outside the app read the controls of that window and press one, with
no code of its own in the app, so that the press runs the app's handler under the call recorder?

| Name | Question |
| --- | --- |
| Tree | Does the app put its window's controls on the accessibility bus, with a role, a name and its actions? |
| Press | Does the action of a button, asked from outside, run the handler the app connected? |
| Order | Does it hold whichever is up first, the app or the accessibility bus? |

## Component

- AT-SPI 2 (`at-spi2-core`): the accessibility bus of the freedesktop desktop, which Qt, GTK 3 (ATK) and GTK 4
  speak by themselves. The official material of the toolkits: no code is added to the app.
- The reader, `read.py`: libatspi through PyGObject (`python3-gi`, `gir1.2-atspi-2.0`), run by the system
  interpreter as `daodan/core/dynamic/window_probe.py` is. Evaluated and not used: dogtail and pyatspi, which wrap
  the same library; `xdotool`, which presses a point of the screen and knows no control.
- The screen and the bus: `xvfb-run` as a desktop start has today (`preparation.display.PRIVATE_SCREEN`), inside a
  session bus of its own (`dbus-run-session`); the accessibility bus is started by D-Bus activation.

## Method

`run.py` starts each toy app of `apps/` (a window with the button «Save», whose handler writes a file, and the
buttons of [the turn of a press](#the-turn-of-a-press)) under one interpreter, in the two orders, and prints a row for each:

```sh
uv venv --python 3.12 /tmp/wheels && uv pip install --python /tmp/wheels/bin/python PyQt5 PyQt6 PySide6-Essentials
python3 benchmarks/gui-atspi/run.py --system /usr/bin/python3 --wheels /tmp/wheels/bin/python
```

It needs `dbus`, `xvfb`, `xauth`, `at-spi2-core`, `python3-gi`, `gir1.2-atspi-2.0`, `gir1.2-gtk-3.0`,
`gir1.2-gtk-4.0`, `python3-pyqt5`, `python3-tk` and, for Qt 6's wheels, `libxcb-cursor0`. Every Qt case runs with
`QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1`: without it Qt 6 gave no tree in either order (measured on PySide6).

## Decision rule

Written with the first measure, on 15 December 2026, not before it.

- F4 is written on AT-SPI if at least Qt and GTK, the toolkits of 6 of the 12 window cases of
  `benchmarks/gui-python`, give Tree and Press in one same order of start.
- A toolkit with no tree is a gap with its cause (`window_not_explored`, the toolkit named), never a press on a
  point of the screen.
- Where the order matters, Daodan uses the one that holds for every toolkit measured.

## Result

Ubuntu 24.04, at-spi2-core 2.52.0, Qt 5.15.13 and PyQt5 5.15.10 of the distribution, GTK 3.24.41, GTK 4.14.5;
wheels PyQt5 5.15.11 (PyQt5-Qt5 5.15.19), PyQt6 6.8.0 (Qt 6.8.2), PySide6 6.8.1. Tree, Press and the handler's
effect agree in every row, so one column:

| Case | App first | Bus first | Why |
| --- | --- | --- | --- |
| PyQt6, wheel | read and pressed | read and pressed | |
| PySide6, wheel | read and pressed | read and pressed | |
| GTK 3 | read and pressed | read and pressed | |
| GTK 4 | read and pressed | read and pressed | |
| PyQt5, the distribution's | read and pressed | no tree | Qt 5.15 asks the registry before its connection to the accessibility bus is up (`Error in contacting registry: Not connected to D-Bus server`), and does not ask again |
| PyQt5, wheel | no tree | no tree | the wheel's Qt is built without the AT-SPI bridge: `libQt5XcbQpa.so.5` holds no `org.a11y.Bus` |
| tkinter | no tree | no tree | Tk has no accessibility on X11 |

- **The rule holds**: Qt 6 and GTK give Tree and Press, in both orders.
- **The order is app first.** It is the only one that reads the distribution's Qt 5, and it is the order Daodan
  already has: the window probe waits for the window, then the reader comes and brings the bus up.
- **What a control gives**: role (`push button`, `text`, `frame`), name (the button's label, the window's title) and
  action names (`Press` in Qt, `click` in GTK). An entry of the links needs the handler: that is the call the
  recorder sees after the press, not something the tree says.

## The turn of a press

Measured on 20 December 2026, in a cloud session and outside Daodan's container, on the toy apps. It is step 1 of
[the turn of the exploration](../../docs/plans/esplorazione-ui-guidata-dall-ai/osserva-agisci-verifica.md): what
happens between a press and the mark that closes its interval.

**Question.** After a press the driver held a fixed pause of 0.4 s (`WINDOW_LIMITS.settle`), then closed the
recorder's interval. Is the app done by then? Does the reader's own wait (`window_reader.hearing`) hold until it is?

**Method.** The toy apps now have four buttons: «Save» writes a file at once, «Slow» after a second and a half of
work in its handler, «Later» a second after its handler returned, and «Off» is disabled. `turn.py` reads each
window with the product's reader and presses the first three in two arms, `pause` (the press, then 0.4 s) and `wait`
(the press with the reader's wait). The effect counts if the file is there when the turn ends.

```sh
python3 benchmarks/gui-atspi/turn.py --system /usr/bin/python3 --wheels /tmp/wheels/bin/python
```

**Parameters.** `QUIET` 0.4 s (the wait without an event, the old pause), `LIMIT` 2 s (the wait at most, and the
longest a question to the app waits), the events heard (`object:` and `window:`, every event of the two classes).

**Rule.** Written with the first measure, not before it. The wait replaces the pause in the driver if, on at least
Qt and GTK, it loses no effect the pause had, has «Slow»'s where the pause has not, and takes no longer than the
pause where the app is free. The rule for the corpus is M1 of the design, and waits for the
[conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal) of the corpus's launcher.

**Result.** Ubuntu 24.04, at-spi2-core 2.52.0, GTK 3.24.41, GTK 4.14.5, PyQt5 5.15.10 of the distribution, wheels
PyQt6 6.12.1 and PySide6 6.12.1. Effect at the end of the turn, with the seconds of the turn and how the wait ended:

| Case | «Save» pause | «Save» wait | «Slow» pause | «Slow» wait | «Later», both | «Off» in the reading |
| --- | --- | --- | --- | --- | --- | --- |
| GTK 3 | yes, 0.40 | yes, 0.41, `silent` | **no**, 0.40 | yes, 1.91, `quiet`, 8 events | no, 0.4 | `enabled: no` |
| GTK 4 | yes, 0.40 | yes, 0.41, `silent` | **no**, 0.40 | yes, 2.01, `limit`, 12 events | no, 0.4 | `enabled: no` |
| PyQt6, wheel | yes, 0.40 | yes, 0.41, `silent` | **no**, 0.40 | yes, 2.01, `limit`, 1 event | no, 0.4 | no control |
| PySide6, wheel | yes, 0.40 | yes, 0.41, `silent` | **no**, 0.40 | yes, 2.01, `limit`, 1 event | no, 0.4 | no control |
| PyQt5, the distribution's | yes, 0.40 | yes, 0.41, `silent` | **no**, 0.40 | yes, 2.01, `limit`, 1 event | no, 0.4 | no control |

The PyQt5 wheel and tkinter gave no tree, as in the first result.

- **The rule holds** on the five cases with a tree. The pause closed the interval while «Slow»'s handler was still
  at work; the wait closed it after.
- **Why the pause loses it.** In every case the action was answered at once and the handler ran after it: the
  `pause` turn of «Slow» lasts 0.40 s while its handler works for a second and a half. So only a question asked
  later is held by the handler.
- **Events alone are not enough.** A first form of the wait heard events only: on GTK 4 «Slow» gave none in its
  first 0.4 s and that wait ended `silent`, before the effect. Seen once while the wait was written, not kept as an
  arm. The question to the app is what holds the wait.
- **«Later» is outside both.** A timer that fires after 0.4 s with the app free and silent is not waited for, as
  before.
- **A disabled control.** GTK gives a disabled button its action and says `enabled: no`; Qt gives it no action. On
  GTK 4 the label of a disabled button counts its actions and names none: the reader skipped the node in silence
  before, and now reads it with no action.
- **`limit` on «Slow».** One and a half seconds of work plus 0.4 s of quiet reach 2 s: the toy sits on the limit, so
  the label can be `quiet` or `limit` from one run to the next. The effect is inside the turn in both.

Three facts the reader's comments state were checked on the same bus with a handler of five seconds: without a
limit of its own a question to the busy app was answered after 4.7 s; the product's wait ended at 2.4 s, `limit`;
the registry held no listener after the reader's process ended, and a node whose app left has the state `defunct`
alone. These checks were scripts of the session, not kept.

Not measured: the corpus, Daodan's container, the driver's own loop (`app.cjs`) on a real window, an app that changes
by itself (a clock), and whether leaving disabled controls out removes presses with calls (M2).

## Limits

- Toy apps of four buttons: no menu, dialog, list, custom-drawn widget or second window was measured.
- The spike itself was not run in Daodan's container, nor on a case of the corpus. The reading on the corpus is
  measured in `benchmarks/gui-python` («F4, reading the window»): the packages are in the desktop preparation
  (`preparation.display.WINDOW`) and a desktop start has its session bus (`PRIVATE_SCREEN`).
- wxPython (GTK 3 underneath), Kivy, Dear PyGui, Flet and CustomTkinter were not measured; the last four draw their
  own controls and are expected to give no tree.
- PySide2 and the PyQt5 wheel are Qt 5 from PyPI: only the second was measured, with no tree.
- The press was not run under the call recorder: that the handler's call is among the recorded ones is F4's first
  test.

## W3 native window sequence

For D12.1 use a single Tk, Qt 6 or GTK app on its own Xvfb screen in Kiri.
Ask each toolkit to open a second top-level window, hide the first, then expose a
different action. Identify the new window by its X11 ID and title. Require the app
to report the same process at each state and require the recorder to confirm the
Python calls. A reader alone cannot establish that an action ran. Keep the three
outcomes separate even when one fails.

For D12.2 compare the ordinary batch with a guided native visit. Try the old
reference after a change. It must cause no action. Use a fresh view to address
the new action only when the reader sees one app and one matching target.
A disappeared window, a disabled control or an ambiguous view must give a
reason. Keep a window without a successful action out of the explored count.
Use no images, LLM or network beyond package preparation.

## Results of the native sequence

The [six visits](https://modal.com/apps/alfio-caprino/main/ap-YKuE8p63j4GznmuPSEfRm7)
on 21 December 2026 used three independent app implementations. Each ran twice,
once in the ordinary batch and once with a deterministic client of the guided
reader. Both modes use the step 7 launcher, native readers and call recorder.
The [repeat with reader and press checks](https://modal.com/apps/alfio-caprino/main/ap-oGlOkxAML0q5kGaESvin4g)
gave the same outcomes. No additional network decision was requested.

| Toolkit and reader | Home | Details after Open | Reused Home reference | Fresh reference |
| --- | --- | --- | --- | --- |
| Tk via Tk send | Open | Save | Stale | Save delivered |
| Qt 6 via AT-SPI | Open | Open, Save | Stale | Save delivered |
| GTK 4 via AT-SPI | Open | Save | Stale | Save delivered |

On all three the ordinary batch called `show_details` and stopped after Open.
It had one action in the initial tree. The guided reader obtained a fresh tree.
The fixture recorded one process across both windows, with distinct X11 IDs.
Save called `rename` and the title became Saved on the second ID. The recorder
also placed `publish` in both intervals. These are calls during the interval.
Attribution to the connected handler is a separate measurement. The visible
title and fixture event were checked independently of the call list.

Qt continued to list Open after hiding Home. The stale reference was refused
even though the name was still present. Whether a *new* reference could point
to that hidden control belongs to the actionability measurement in D12.4.
A fixture can report its own process and events. This does not establish
ownership for an arbitrary application's windows.

The [Kiri test](test_window_sequence.py) used `DAODAN_SEQUENCE_SMOKE=1`. The [app](apps/sequence.py)
writes only the state needed to check the [native visit](sequence.cjs). Revision `c3f116eca`
preserves the retired launcher. New [real proofs](../../docs/development.md#real-proofs) run on
GitHub Actions on request.

### Remaining actions from a previous window

For D12.2 add a third visit per toolkit. Put a second enabled action on Home
after Open. When Home disappears, Discard must never reach the app. Expect the
batch to retain the first press and stop the old sequence with a reason before
dispatching Discard. Keep both earlier visits, including the guided Save.
Require at least two toolkits with the same missing check before changing the
shared driver. Filtering by widget state and matching duplicates remain in D12.4.

Check two more visits before choosing the guard. If Home stays visible alongside
Details, an ambiguous window must stop the batch. If Open leaves Home as the
only window, both actions must still run. Measure the application's own events
independently of what the reader reports.

| What Open leaves visible | Earlier batch | Batch with the X11 check |
| --- | --- | --- |
| Details alone | Qt 6 invoked the hidden Discard. Tk and GTK 4 tried and failed to locate it. | All three skipped Discard with `window_changed`. |
| Both windows | All three invoked Discard. | All three skipped with `multiple_windows`. |
| Home alone | Both actions on all three. | Both actions on all three. |

Each stopped batch kept Open with its recorded calls and reported
`window_not_explored` for the remaining control. No unexpected action reached the
app in the six changed or ambiguous cases. The three guided visits still
rejected the stale reference and reached Save. The [Kiri test](test_window_sequence.py)
covers all 15 visits. [The Node test](../../tests/ui_gestures.test.cjs) checks that a
failed probe leaves two targets untouched without opening a new interval.
[The host test](../../tests/test_codebase_map_dynamic_app.py) covers the Tk
dialog and the PyQt5 window with no usable controls. The latter remains
`window_not_explored`.
