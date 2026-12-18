"""The reader of the spike: the accessibility tree of the apps on this session's AT-SPI bus, and one press.

    python3 read.py SECONDS [BUTTON]     the tree as JSON, after pressing the push button named BUTTON
    python3 read.py --bus                only bring the accessibility bus up (`org.a11y.Bus`), before an app starts

It runs with the system interpreter, which has PyGObject and the `Atspi` typelib (`python3-gi`,
`gir1.2-atspi-2.0`), as the window probe does with python-xlib. libatspi is the ready-made part: this only walks
what it gives. dogtail and pyatspi wrap the same library and add a search by name the spike does not need.
"""
import json
import sys
import time

import gi

gi.require_version("Atspi", "2.0")
from gi.repository import Atspi, Gio, GLib  # noqa: E402

DEPTH = 12  # of the walk: the spike's windows have three levels


def nodes(node, depth=0):
    """Depth-first walk (pre-order) of an accessible and its children: each with its role, name and actions."""
    if node is None or depth > DEPTH:
        return
    try:
        actions = [node.get_action_name(index) for index in range(node.get_n_actions())] if node.get_action_iface() else []
        yield node, {"depth": depth, "role": node.get_role_name(), "name": node.get_name(), "actions": actions}
        for index in range(node.get_child_count()):
            yield from nodes(node.get_child_at_index(index), depth + 1)
    except GLib.Error as error:  # an app that left the bus while it was read
        yield None, {"depth": depth, "error": error.message}


def main(seconds: float, press: str | None) -> None:
    desktop, deadline, found = Atspi.get_desktop(0), time.monotonic() + seconds, []
    while time.monotonic() < deadline:
        desktop.clear_cache()  # libatspi keeps the children it read first: an app that registers later is not among them
        found = [pair for index in range(desktop.get_child_count()) for pair in nodes(desktop.get_child_at_index(index))]
        if any(row.get("role") == "push button" for _node, row in found):
            break
        time.sleep(0.3)
    pressed = None
    for node, row in found:
        if press and row.get("role") == "push button" and row.get("name") == press and row["actions"]:
            pressed = node.do_action(0)
            break
    print(json.dumps({"nodes": [row for _node, row in found], "pressed": pressed}))


if __name__ == "__main__":
    if sys.argv[1] == "--bus":
        Gio.bus_get_sync(Gio.BusType.SESSION).call_sync(
            "org.a11y.Bus", "/org/a11y/bus", "org.a11y.Bus", "GetAddress", None, None, 0, -1, None)
    else:
        main(float(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None)
