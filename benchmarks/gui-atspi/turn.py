"""The turn of a press on the toy apps: is the app done when the reader's wait ends, where a fixed pause ends before?

    python3 benchmarks/gui-atspi/turn.py [--wheels PYTHON] [--system PYTHON]

The cases, the interpreters, the screen and the session bus are `run.py`'s. Each case starts its toy app twice, once
per arm, app first. The product's reader (`daodan/core/dynamic/window_reader.py`, loaded by the system interpreter,
which has PyGObject) reads the window and presses «Save», «Slow» and «Later», whose handlers write a file at once,
after a second and a half of work, and a second after they returned (`apps/`):

- `pause`: the press alone, then the 0.4 s the driver held after every press (`WINDOW_LIMITS.settle`, `app.cjs`);
- `wait`: the press with the reader's own wait (`hearing`), which the driver now takes in place of the pause.

The first row of a case and arm is its reading: `complete`, `unread`, and the states of the disabled «Off» (`no
control` where the toolkit gives it no action). A row of a press: the button, how the wait ended, the events heard,
the seconds from the press to the end of the turn, and `effect`: whether the handler's file was there at that end,
the moment the driver closes the recorder's interval. It prints JSON only.
"""
import argparse
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import run

READER = run.HERE.parents[1] / "daodan" / "core" / "dynamic" / "window_reader.py"
BUTTONS = ("Save", "Slow", "Later")
PAUSE = 0.4  # `WINDOW_LIMITS.settle` of `app.cjs`, in seconds
REST = 3  # seconds between two presses: the app is done with the one before
READ = 10  # seconds the reading waits for a button, `WINDOW_READ` of `app.cjs`


def inside(python: str, words: list[str], arm: str) -> list[dict]:
    """One app and the product's reader on this session's bus and screen (the process `measure` starts)."""
    import gi

    gi.require_version("Atspi", "2.0")
    from gi.repository import Atspi

    spec = importlib.util.spec_from_file_location("window_reader", READER)
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    with tempfile.TemporaryDirectory() as folder:
        effect = Path(folder, "effect")
        app = subprocess.Popen([python, str(run.HERE / "apps" / words[0]), *words[1:], str(effect)],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            time.sleep(run.WAIT)
            desktop, deadline = Atspi.get_desktop(0), time.monotonic() + READ
            while True:  # the toolkit puts its tree on the bus after the reader brought it up, as `reader.main` waits
                reading = reader.read(desktop)
                buttons = {one["name"]: one for one in reading["controls"] if "button" in one["role"]}
                if buttons or time.monotonic() >= deadline:
                    break
                time.sleep(0.3)
            rows = [{"complete": reading["complete"], "unread": reading["unread"],
                     "off": buttons["Off"]["states"] if "Off" in buttons else "no control"}]
            for name in BUTTONS:
                if name not in buttons:
                    rows.append({"button": name, "skipped": "not read"})
                    continue
                effect.unlink(missing_ok=True)
                started = time.monotonic()
                said = reader.press(desktop, buttons[name], reader.hearing() if arm == "wait" else None)
                if arm == "pause":
                    time.sleep(PAUSE)
                rows.append({"button": name, "pressed": said["pressed"], "ended": said.get("ended"),
                             "events": said.get("events"), "seconds": round(time.monotonic() - started, 2),
                             "effect": effect.is_file()})
                time.sleep(REST)
            return rows
        finally:
            app.kill()
            app.wait()


def measure(pythons: dict, case: str, arm: str) -> dict:
    kind, module, words = run.CASES[case]
    python = pythons.get(kind)
    if not python or subprocess.run([python, "-c", f"import {module}"], capture_output=True).returncode:
        return {"case": case, "arm": arm, "skipped": f"no {module} in the {kind} interpreter"}
    ran = subprocess.run(
        ["dbus-run-session", "--", "xvfb-run", "-a", "-s", run.GEOMETRY, pythons["system"], "-W", "ignore", __file__,
         "--inside", json.dumps([python, words, arm])],
        capture_output=True, text=True, timeout=180, env={**os.environ, "QT_LINUX_ACCESSIBILITY_ALWAYS_ON": "1"})
    lines = ran.stdout.strip().splitlines()
    if ran.returncode == 0 and lines:
        try:
            return {"case": case, "arm": arm, "rows": json.loads(lines[-1])}
        except json.JSONDecodeError:
            pass
    return {"case": case, "arm": arm, "failed": (ran.stderr or ran.stdout)[-300:]}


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
        print(json.dumps([measure(pythons, case, arm) for case in run.CASES for arm in ("pause", "wait")]))
    sys.exit(0)
