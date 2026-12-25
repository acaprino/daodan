"""Report the first viewable top-level window on the app's private Xvfb display, inside its container.

With --current, check immediately whether the display still has a single visible target.

The X client is python-xlib, the ready-made part: the probe only asks it for the root's children and their map
state. `xwininfo -root -tree` (x11-utils) prints the same children as text for a person, without the map state,
which takes one more call per window; `xdotool search --sync --onlyvisible` was not measured.

Any viewable window counts for readiness. A transient or EWMH dialog gives only partial observation evidence.
Some clients omit these hints. The probe never guesses the window's role from its title.
"""
import json
import sys
import time


def _visible(root, *, connection=None):
    from Xlib import X, Xatom, error

    for window in root.query_tree().children:
        try:
            attrs = window.get_attributes()
            if attrs.map_state != X.IsViewable or attrs.win_class != X.InputOutput or getattr(attrs, "override_redirect", False):
                continue
            geom = window.get_geometry()
            if geom.width < 16 or geom.height < 16:
                continue
            row = {"id": hex(window.id)}
            if connection is not None:
                title = window.get_wm_name()
                if isinstance(title, bytes):
                    title = title.decode("utf-8", "replace")
                if not title:
                    net_name = window.get_property(
                        connection.intern_atom("_NET_WM_NAME"), connection.intern_atom("UTF8_STRING"), 0, 128,
                    )
                    if net_name and net_name.value:
                        raw = net_name.value
                        title = raw.decode("utf-8", "replace") if isinstance(raw, bytes) else str(raw)
                if isinstance(title, str) and title:
                    row["title"] = title[:256]
                types = window.get_property(connection.intern_atom("_NET_WM_WINDOW_TYPE"), Xatom.ATOM, 0, 8)
                if window.get_wm_transient_for() or (types and connection.intern_atom("_NET_WM_WINDOW_TYPE_DIALOG")
                                                     in types.value):
                    row["dialog"] = True
        except error.BadWindow:
            continue  # the client destroyed the window between the two X11 requests
        yield row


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
            if found := next(_visible(root, connection=connection), None):
                print(json.dumps(found))
                return 0
            time.sleep(0.1)
        return 2
    finally:
        connection.close()


if __name__ == "__main__":
    sys.exit(main(None if sys.argv[1] == "--current" else float(sys.argv[1])))
