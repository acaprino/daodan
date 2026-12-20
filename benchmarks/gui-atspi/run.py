"""The spike of F4: can a reader outside a Python desktop app read its window and press a button, through AT-SPI?

    python3 benchmarks/gui-atspi/run.py [--wheels PYTHON] [--system PYTHON]

Each case is one toy app of `apps/` (they are Daodan's, no project's code runs) under one interpreter: `--system`
(default `/usr/bin/python3`) has the distribution's bindings (python3-pyqt5, python3-gi, python3-tk), `--wheels` an
environment with the wheels of PyPI (PyQt5, PyQt6, PySide6). Each runs twice on a session bus and a screen of its
own (`dbus-run-session`, `xvfb-run`, as a desktop start has its own screen, `preparation.display.PRIVATE_SCREEN`):
with the app up before the accessibility bus (`app`), and with the bus up before the app (`bus`). The reader
(`read.py`, the system interpreter) then reads the tree and presses «Save»; the app writes a file when its handler
runs. A row: the case, the order, the nodes read, whether the button was among them, pressed, and had its effect.
A case whose interpreter lacks the binding is `skipped`. It prints JSON only.
"""
import argparse
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
GEOMETRY = "-screen 0 1280x800x24 -nolisten tcp"  # `preparation.display.GEOMETRY`
WAIT = 3  # seconds an app has to show its window before the bus or the reader comes; the reader then polls
# case: (interpreter, the module that proves the binding is there, the app's words)
CASES = {
    "pyqt5-distro": ("system", "PyQt5.QtWidgets", ["qt.py", "PyQt5"]),
    "pyqt5-wheel": ("wheels", "PyQt5.QtWidgets", ["qt.py", "PyQt5"]),
    "pyqt6-wheel": ("wheels", "PyQt6.QtWidgets", ["qt.py", "PyQt6"]),
    "pyside6-wheel": ("wheels", "PySide6.QtWidgets", ["qt.py", "PySide6"]),
    "gtk3": ("system", "gi", ["gtk.py", "3.0"]),
    "gtk4": ("system", "gi", ["gtk.py", "4.0"]),
    "tkinter": ("system", "tkinter", ["tk.py"]),
}


def inside(python: str, system: str, words: list[str], first: str) -> dict:
    """One app and the reader on this session's bus and screen (the process `measure` starts)."""
    with tempfile.TemporaryDirectory() as folder:
        effect = Path(folder, "effect")
        if first == "bus":
            subprocess.run([system, str(HERE / "read.py"), "--bus"], check=True)
        app = subprocess.Popen([python, str(HERE / "apps" / words[0]), *words[1:], str(effect)],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            if first == "app":
                time.sleep(WAIT)
            read = subprocess.run([system, "-W", "ignore", str(HERE / "read.py"), "10", "Save"],
                                  capture_output=True, text=True, timeout=60)
            if read.returncode != 0:
                raise RuntimeError(read.stderr.strip()[-300:] or f"read.py exit {read.returncode}")
            said = json.loads(read.stdout)
            time.sleep(1)  # the handler runs in the app's loop, after the press returned
            return {"nodes": len(said["nodes"]), "pressed": said["pressed"], "effect": effect.is_file(),
                    "button": any(row.get("role") == "push button" for row in said["nodes"])}
        finally:
            app.kill()
            app.wait()


def measure(pythons: dict, case: str, first: str) -> dict:
    kind, module, words = CASES[case]
    python = pythons.get(kind)
    if not python or subprocess.run([python, "-c", f"import {module}"], capture_output=True).returncode:
        return {"case": case, "first": first, "skipped": f"no {module} in the {kind} interpreter"}
    ran = subprocess.run(
        ["dbus-run-session", "--", "xvfb-run", "-a", "-s", GEOMETRY, sys.executable, __file__, "--inside",
         json.dumps([python, pythons["system"], words, first])],
        capture_output=True, text=True, timeout=120, env={**__import__("os").environ, "QT_LINUX_ACCESSIBILITY_ALWAYS_ON": "1"})
    lines = ran.stdout.strip().splitlines()
    if ran.returncode == 0 and lines:
        try:
            return {"case": case, "first": first, **json.loads(lines[-1])}
        except json.JSONDecodeError:
            pass
    return {"case": case, "first": first, "failed": (ran.stderr or ran.stdout)[-300:]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--system", default="/usr/bin/python3")
    parser.add_argument("--wheels")
    parser.add_argument("--inside")
    args = parser.parse_args()
    if args.inside:
        print(json.dumps(inside(*json.loads(args.inside))))
    else:
        pythons = {"system": args.system, "wheels": args.wheels}
        print(json.dumps([measure(pythons, case, first) for case in CASES for first in ("app", "bus")], indent=1))
