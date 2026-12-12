"""Report the first viewable top-level window on the app's private Xvfb display, inside its container.

The X client is python-xlib, the ready-made part: the probe only asks it for the root's children and their map
state. `xwininfo -root -tree` (x11-utils) prints the same children as text for a person, without the map state,
which takes one more call per window; `xdotool search --sync --onlyvisible` was not measured.

Known limit, not measured on a real project: any viewable window counts, a splash screen or an error dialog too,
and nothing confirms that the app is still up after it (the web wait does, `HTTP_CONFIRM_MS` in `app.cjs`).
"""
import json
import sys
import time


def main(seconds):
    from Xlib import X, display, error

    connection = display.Display()
    root = connection.screen().root
    deadline = time.monotonic() + seconds
    try:
        while time.monotonic() < deadline:
            for window in root.query_tree().children:
                try:
                    attrs = window.get_attributes()
                    if attrs.map_state != X.IsViewable or attrs.win_class != X.InputOutput:
                        continue
                    title = window.get_wm_name()
                except error.BadWindow:
                    continue  # the client destroyed the window between the two X11 requests
                print(json.dumps({"id": hex(window.id), **({"title": title[:256]} if isinstance(title, str) else {})}))
                return 0
            time.sleep(0.1)
        return 2
    finally:
        connection.close()


if __name__ == "__main__":
    sys.exit(main(float(sys.argv[1])))
