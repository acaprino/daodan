"""Virtual X11 displays for native apps and webview pilots. Xvfb uses one fixed-size framebuffer and shares
the container's CPU affinity and memory limit. The runner reports cgroup OOM kills through module_runtime.

Two screens, an open choice: a pilot's app uses the one shared `Xvfb` of `execute_lines`, a desktop start and its
module's tests a fresh one each (`command_prefix`), so every window on it is theirs. One mechanism for both waits for a
measure of Electron and Tauri on the private one.
"""
from __future__ import annotations

from collections.abc import Sequence
import json
from pathlib import Path
import shlex

from . import dotnet, go, libraries, native_libraries, rust
from .base import PreparationPlan, HOME, IN, OUT, folder
from .python import VENVS
from .system_packages import ARCHIVES

# Guidance for the experimental planner, keyed by Stack Analyzer technology ID.
# https://doc.qt.io/qt-6/linux-requirements.html, https://doc.qt.io/qt-6/qguiapplication.html and
# https://doc.qt.io/qt-6/qtest-overview.html
QT = ("Start: on Linux Qt uses its xcb plugin, which runs against X11 (DISPLAY) and needs libxcb libraries such "
      "as libxcb-cursor0. QT_QPA_PLATFORM=offscreen runs widgets and windows without showing anything on the "
      "screen, fully supported only on X11: there is no window to observe.")
PLANNING = {
    "pyside": QT,
    "pyqt": QT,
    # https://docs.python.org/3/library/tkinter.html and https://docs.python.org/3/using/configure.html
    "tkinter": "Start: tkinter needs an interpreter built with Tcl/Tk and, on Linux, an X server. python -m "
               "tkinter opens a test window when tkinter is properly installed. mainloop() processes events "
               "until all windows are destroyed.",
}

NEED = None
ENV = None
GEOMETRY = "-screen 0 1280x800x24 -nolisten tcp"
# What a desktop app is told beside its screen. Qt 6 puts its windows on the accessibility bus only with this
# variable when no screen reader was up at its start (Qt's own switch; measured on PySide6, `benchmarks/gui-atspi`).
ACCESSIBLE = "QT_LINUX_ACCESSIBILITY_ALWAYS_ON=1"
# A session bus of its own around the screen (`dbus-run-session`, D-Bus's command for one): the accessibility bus the
# window reader asks for (`dynamic/window_reader.py`) then holds this start's apps alone.
PRIVATE_SCREEN = f"env {ACCESSIBLE} dbus-run-session -- xvfb-run -a -s '{GEOMETRY}'"
# What a desktop start asks of the system beside its screen: `xauth` is `xvfb-run`'s, `python3-xlib` the window
# probe's (`dynamic/window_probe.py`, run by the system interpreter); `dbus-daemon` has `dbus-run-session`, and
# `at-spi2-core`, `python3-gi` and `gir1.2-atspi-2.0` are the window reader's (`benchmarks/gui-atspi`); `python3-tk`
# is the Tk reader's (`dynamic/window_tk.py`), which asks a Tk application of any language with the system's Tk.
WINDOW = ("xauth", "python3-xlib", "dbus-daemon", "at-spi2-core", "python3-gi", "gir1.2-atspi-2.0", "python3-tk")
# The system packages of a family's desktop toolkits that no shared object of the environment names, so that the scan
# of `libraries` cannot find them. Python: Tk, a module of the system interpreter, and that interpreter's `python` name
# (a script with no environment of its own runs with it). The libraries of a toolkit's wheels, Qt's among them, come
# from the scan (`benchmarks/module-runtime/README.md`, «Decision rule», system libraries).
# JavaFX and Compose unpack their libraries from a jar when the program starts, where the scan does not look: what those
# of openjfx 21.0.5 and skiko 0.9.22 need (`readelf -d`, `libraries.TABLE`), with the X11 libraries of the JDK's windows
# (Ubuntu's openjdk-17-jre depends on them).
JVM = ("libgtk-3-0t64", "libgl1", "libxxf86vm1", "libxtst6", "libxi6", "libxrender1", "libxext6", "libfontconfig1",
       "libasound2t64")
DESKTOP = {
    "python": ("python3-tk", "python-is-python3"),
    # Native window runtimes load X11, keyboard and software rendering libraries dynamically.
    "cargo": ("libx11-xcb1", "libxcursor1", "libxi6", "libxkbcommon-x11-0", "libegl1", "libgl1", "libgl1-mesa-dri"),
    # Fyne (https://docs.fyne.io/started/quick/) and Gio (https://gioui.org/doc/install/linux) compile C against these.
    "go": ("gcc", "pkg-config", "libgl1-mesa-dev", "xorg-dev", "libwayland-dev", "libxkbcommon-dev", "libx11-dev",
           "libx11-xcb-dev", "libxkbcommon-x11-dev", "libgles2-mesa-dev", "libegl1-mesa-dev", "libffi-dev",
           "libxcursor-dev", "libvulkan-dev"),
    # Avalonia's own list (https://docs.avaloniaui.net/docs/deployment/linux), then the X11 libraries its assembly and
    # Uno's name for the runtime to load (`DllImport`, read in Avalonia.X11 11.2.3 and Uno.WinUI.Runtime.Skia.X11 5.6.30),
    # then EGL's, which Avalonia's `X11RenderingMode.Egl` loads (`EglInterface`, read in Avalonia 12.2.1): GLX refuses
    # Mesa's software renderer, the only one here, and a program that leaves out `Software` has no other way to draw.
    "dotnet": ("libx11-6", "libice6", "libsm6", "libfontconfig1", "libxcursor1", "libxext6", "libxi6", "libxrandr2",
               "libgl1", "libegl1"),
    **dict.fromkeys(("gradle", "maven"), JVM),
}
# Where a desktop start's shared objects are: the project, the Python environments its restores made (uv's and pip's in
# `VENVS`, Poetry's under `HOME`), and the interpreters uv downloads (under `HOME`).
SCANNED = ("/work", VENVS, HOME)
SCREEN = {
    "packages": {
        "electron": ("libgtk-3-0t64", "libnss3", "libgbm1", "libasound2t64"),
        "tauri": (
            "libwebkit2gtk-4.1-dev", "build-essential", "curl", "wget", "file", "libxdo-dev",
            "libssl-dev", "libayatana-appindicator3-dev", "librsvg2-dev",
        ),
    },
    "display": ":99",
}


def desktop(one: dict) -> bool:
    """Whether `one` opens a native window: it starts on a screen of its own."""
    return one.get("surface") == "desktop"


def command_prefix(one: dict) -> str:
    """The words before a command of `one` that give it a fresh X server, for a desktop app; nothing for the others."""
    return f"{PRIVATE_SCREEN} " if desktop(one) else ""


def installed(one: dict, install: Sequence[str]) -> list[str] | None:
    """The command of a desktop start after `install`, its build tool's own installation: a program looks for its
    settings and its data where that puts them, and GLib ends one whose GSettings schema is not installed
    (`g_settings_new`, https://docs.gtk.org/gio/ctor.Settings.new.html). It runs with the start and not with the build,
    which a run with private settings has in another container. An installation that fails says its last lines in the
    app's log, and the program starts as it is. It copies files in one process, so it takes no shape of the container.
    None for a start with no window, whose container is not root's."""
    if not desktop(one):
        return None
    return ["sh", "-c", f"said=$({shlex.join(install)} 2>&1) || printf '%s\\n' \"$said\" | tail -n 20 >&2; exec \"$@\"",
            "sh", *one["argv"]]


def used(one: dict) -> bool:
    return desktop(one) or one.get("pilot") in SCREEN["packages"]


def unprepared(entry: dict, _toolchains: list[dict]) -> str | None:
    return "the sibling image has no shared X11 display" if desktop(entry) and entry.get("image") else None


def plan(project: Path, planned: dict, **_kwargs) -> PreparationPlan:
    """Open Ubuntu package archives, retain root for `apt-get` in preparation, and give a desktop start the tables of
    `libraries` and the program that reads what it is compiled with."""
    piloted = [one for one in planned.get("apps") or () if used(one)]
    if not piloted:
        return {}
    table = {libraries.TABLE.name: libraries.TABLE} if any(desktop(one) for one in piloted) else {}
    if any(desktop(one) and one.get("family") == "python" for one in piloted):
        table[libraries.WHEELS.name] = libraries.WHEELS
    if compiled(piloted):
        table |= {file.name: file for file in (libraries.PKGCONFIG, Path(native_libraries.__file__))}
    return {"hosts": ARCHIVES, "keep_root": True, **({"inputs": table} if table else {})}


def compiled(apps: Sequence[dict]) -> list[tuple[str, list[str]]]:
    """The commands, each with its folder, that say the system libraries the programs with a window are compiled with
    (`native_libraries.py`)."""
    return [*go.native_libraries(apps), *rust.native_libraries(apps)]


def after_prepare(apps: Sequence[dict], own: dict | None = None) -> list[str]:
    """Install `xvfb`, toolkit system packages, and Electron's binary after package restores finish; then, for a desktop
    start, the libraries it is compiled with (`native_libraries.py`) and those its shared objects need (`libraries.lines`)."""
    piloted = [one for one in apps if used(one)]
    if not piloted:
        return []
    python = (own or {}).get("interpreters", {})
    # Resolve selected environments only. A shell expression (e.g. a Poetry lookup) is never an input path.
    interpreters = sorted({python[one["root"]] for one in piloted if desktop(one) and one.get("family") == "python"
                           and python.get(one["root"], "").startswith(VENVS + "/")})
    from . import system_packages

    apt = "apt-get -o Acquire::Languages=none"
    pkg_list = list(dict.fromkeys([
        "xvfb",
        *(["python3-xlib"] if any(one.get("pilot") in SCREEN["packages"] for one in piloted) else ()),
        *(["python3-apt"] if interpreters else []),
        *(WINDOW if any(desktop(one) for one in piloted) else ()),
        *(name for one in piloted if desktop(one) for name in DESKTOP.get(one.get("family"), ())),
        *(name for one in piloted for name in SCREEN["packages"].get(one.get("pilot"), ())),
    ]))
    lines = [
        f"{{ export DEBIAN_FRONTEND=noninteractive && {system_packages.UPDATE}"
        f" && {system_packages.checked_install(pkg_list, recommends=False)} ; }} >&2"
        " || echo 'DAODAN-MISSING xvfb@ubuntu the X server or its libraries did not install (prepare.log)' >&2"
    ]
    find = "node -p \"require.resolve('electron/install.js', { paths: [process.cwd()] })\""
    return lines + [
        f"( cd {folder(one['root'])} && node \"$({find})\" ) >&2"
        " || echo 'DAODAN-MISSING electron@project its binary did not install (prepare.log)' >&2"
        for one in piloted if one.get("pilot") == "electron"
    ] + [
        f"/usr/bin/python3 -Iu {IN}/{Path(native_libraries.__file__).name} /work {IN} {shlex.quote(json.dumps(asked))} >&2"
        " || echo 'DAODAN-LIBRARIES the libraries the programs are compiled with were not all read' >&2"
        for asked in [compiled(piloted)] if asked
    ] + (libraries.lines(SCANNED, f"DEBIAN_FRONTEND=noninteractive {apt} -q install -y --no-install-recommends",
                         f"{IN}/{libraries.TABLE.name}", interpreters, dotnet.typelibs(piloted))
         if any(desktop(one) for one in piloted) else [])


def module_lines(one: dict) -> list[str]:
    """Disable Electron's Chromium sandbox inside Kiri's root execution container.

    Electron reads `ELECTRON_DISABLE_SANDBOX` before its `getuid() == 0` fatal check
    (`shell/app/electron_main_delegate.cc`) and appends Chromium's `--no-sandbox` switch, matching `explore.cjs`.
    """
    return ["export ELECTRON_DISABLE_SANDBOX=1"] if one.get("pilot") == "electron" else []


def execute_lines(apps: Sequence[dict]) -> list[str]:
    """Launch `Xvfb` on `:99` and wait for its X11 socket before starting piloted GUI apps."""
    if not any(one.get("pilot") in SCREEN["packages"] for one in apps):
        return []
    display = SCREEN["display"]
    sock = f"/tmp/.X11-unix/X{display[1:]}"
    return [
        f"Xvfb {display} {GEOMETRY} > {OUT}/xvfb.log 2>&1 &",
        "DAODAN_XVFB_PID=$!",
        'trap \'kill "$DAODAN_XVFB_PID" 2>/dev/null || true\' EXIT INT TERM',
        f"export DISPLAY={display}",
        f"for i in $(seq 50); do [ -e {sock} ] && break; sleep 0.1; done",
        f"[ -e {sock} ] || echo 'DAODAN-MISSING xvfb@display Xvfb socket {sock} did not appear' >&2",
    ]
