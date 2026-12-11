"""Report the first viewable top-level window on the app's private Xvfb display, inside its container."""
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
