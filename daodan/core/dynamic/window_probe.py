"""Report the first viewable top-level window on the app's private Xvfb display, inside its container.

With --current, check immediately whether the display still has a single visible target.

The X client is python-xlib, the ready-made part: the probe only asks it for the root's children and their map
state. `xwininfo -root -tree` (x11-utils) prints the same children as text for a person, without the map state,
which takes one more call per window; `xdotool search --sync --onlyvisible` was not measured.

Known limit, not measured on a real project: any viewable window counts, a splash screen or an error dialog too,
and nothing confirms that the app is still up after it (the web wait does, `HTTP_CONFIRM_MS` in `app.cjs`).
"""
import json
import sys
import time


def _visible(root, *, read_title=False):
    from Xlib import X, error

    for window in root.query_tree().children:
        try:
            attrs = window.get_attributes()
            if attrs.map_state != X.IsViewable or attrs.win_class != X.InputOutput:
                continue
            title = window.get_wm_name() if read_title else None
        except error.BadWindow:
            continue  # the client destroyed the window between the two X11 requests
        yield {"id": hex(window.id), **({"title": title[:256]} if isinstance(title, str) else {})}


def main(seconds):
    from Xlib import display

    connection = display.Display()
    try:
        root = connection.screen().root
        if seconds is None:
            windows = _visible(root)
            first = next(windows, {})
            print(json.dumps({"multiple": True} if next(windows, None) else first))
            return 0
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            if found := next(_visible(root, read_title=True), None):
                print(json.dumps(found))
                return 0
            time.sleep(0.1)
        return 2
    finally:
        connection.close()


if __name__ == "__main__":
    sys.exit(main(None if sys.argv[1] == "--current" else float(sys.argv[1])))
