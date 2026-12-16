# Reading and pressing a Python desktop window through AT-SPI

## Status

Spike measured on 15 December 2026 (Result), on toy apps and outside Daodan's container. AT-SPI reads and presses
Qt 6, GTK 3 and GTK 4 windows; the PyQt5 wheel and tkinter give no tree. It is the spike of F4 of the plan in the
project thread «Completare avvio e click delle GUI Python». The reading and the press are now in the product
(`daodan/core/dynamic/window_reader.py`, measured in `benchmarks/gui-python`). A Tk window, which gives no tree
here, is read and pressed through Tk's own `send` instead (`daodan/core/dynamic/window_tk.py`; the rule «F4, a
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

`run.py` starts each toy app of `apps/` (a window with the button «Save», whose handler writes a file) under one
interpreter, in the two orders, and prints a row for each:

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

## Limits

- Toy apps, one button: no menu, dialog, list, custom-drawn widget or second window was measured.
- The spike itself was not run in Daodan's container, nor on a case of the corpus. The reading on the corpus is
  measured in `benchmarks/gui-python` («F4, reading the window»): the packages are in the desktop preparation
  (`preparation.display.WINDOW`) and a desktop start has its session bus (`PRIVATE_SCREEN`).
- wxPython (GTK 3 underneath), Kivy, Dear PyGui, Flet and CustomTkinter were not measured; the last four draw their
  own controls and are expected to give no tree.
- PySide2 and the PyQt5 wheel are Qt 5 from PyPI: only the second was measured, with no tree.
- The press was not run under the call recorder: that the handler's call is among the recorded ones is F4's first
  test.
