"""Read the controls of the windows on the app's session bus through AT-SPI, inside its container.

    python3 -I window_reader.py SECONDS
    python3 -I window_reader.py press CONTROL

The accessibility bus (`at-spi2-core`) is the one Qt, GTK 3 and GTK 4 speak by themselves, so no code enters the app.
The client is libatspi through PyGObject (`python3-gi`, `gir1.2-atspi-2.0`), the ready-made part, run by the system
interpreter as `window_probe.py` is: this only walks what it gives. Evaluated in `benchmarks/gui-atspi` and not used:
dogtail and pyatspi, which wrap the same library; `xdotool`, which presses a point of the screen and knows no control.

The app is up before the reader, the order that reads every toolkit measured there (Qt 5 of the distribution asks the
registry once, at its start). A session bus of its own (`dbus-run-session`, `preparation.display.PRIVATE_SCREEN`)
holds this start's apps alone, so every application on it is the start's.

It prints one JSON object: `apps` (the applications on the bus), `nodes` (how many accessibles were read), `cut`
(whether the walk stopped at `NODES`), `roles` (how many of each role) and `controls`, the accessibles that offer an
action, each with its `role`, `name`, `actions` and `path` (the child indexes from the desktop, which finds it again
while the tree is the same). No tree in `SECONDS` is `apps` 0 or `nodes` equal to `apps`: Tk, Kivy and Dear PyGui
put none on the bus (Tk answers `window_tk.py` instead).

`press` runs the first action of one control of that reading, given back as JSON (`path`, `role`, `name`). The
first is the control's own in both toolkits measured: ATK, «If there are more than one, the first one is considered
the "default" action of the object» (`atk_action_get_n_actions`, https://docs.gtk.org/atk/iface.Action.html); Qt,
«the action that the user most likely wants to trigger should be returned first» (`actionNames`,
https://doc.qt.io/qt-6/qaccessibleactioninterface.html). libatspi's own page says nothing of the order. It is asked
through the bus, as a screen reader asks it, so the app runs the handler it connected. A control that is no longer
at its path with its role and name is not pressed (`not_found_again`): the tree changed under it. It prints
`{"pressed": true, "action"}` or `{"pressed": false, "reason"}`.

It starts no workers and keeps one node at a time beside the rows it prints, at most `NODES` of them and `CONTROLS`
controls, so it takes no shape of the container; killed for memory, the driver has no reading and says so.
"""
from __future__ import annotations

from collections.abc import Iterator
import json
import sys
import time
from typing import Any

NODES = 3000  # accessibles read before the walk stops: each costs a few calls on the bus
CONTROLS = 300  # controls printed
LETTERS = 120  # of a role, name or action kept (`NAME` would make this file an observer of `dynamic._modules`)
DEPTH = 40  # of the walk


def walk(node: Any, path: tuple[int, ...] = ()) -> Iterator[tuple[Any, tuple[int, ...]]]:
    """Depth-first walk (pre-order) of an accessible and its children, each with the child indexes that lead to it."""
    from gi.repository import GLib

    stack = [(node, tuple(path))]
    while stack:
        one, where = stack.pop()
        if one is None:
            continue
        yield one, where
        if len(where) >= DEPTH:
            continue
        try:
            count = one.get_child_count()
            children = [(one.get_child_at_index(index), (*where, index)) for index in range(count)]
        except GLib.Error:  # an app that left the bus while it was read
            continue
        stack.extend(reversed(children))


def described(node: Any) -> tuple[str, str, list[str]] | None:
    """`(role, name, actions)` of an accessible, or None for one that left the bus."""
    from gi.repository import GLib

    try:
        actions = [node.get_action_name(index) for index in range(node.get_n_actions())] if node.get_action_iface() else []
        return (
            (node.get_role_name() or "")[:LETTERS],
            (node.get_name() or "")[:LETTERS],
            [one[:LETTERS] for one in actions if one],
        )
    except GLib.Error:
        return None


def read(desktop: Any) -> dict[str, Any]:
    """What the bus holds now: `{apps, nodes, cut, roles, controls}`."""
    desktop.clear_cache()  # libatspi keeps the children it read first: an app that registers later is not among them
    apps = desktop.get_child_count()
    nodes, cut, roles, controls = 0, False, {}, []
    for index in range(apps):
        if cut:
            break
        for node, path in walk(desktop.get_child_at_index(index), (index,)):
            if nodes >= NODES:
                cut = True
                break
            said = described(node)
            if said is None:
                continue
            nodes += 1
            role, name, actions = said
            roles[role] = roles.get(role, 0) + 1
            if actions and len(controls) < CONTROLS:
                controls.append({"role": role, "name": name, "actions": actions, "path": list(path)})
    return {"apps": apps, "nodes": nodes, "cut": cut, "roles": dict(sorted(roles.items())), "controls": controls}


def press(desktop: Any, control: dict[str, Any]) -> dict[str, Any]:
    """Run the first action of the accessible at `control["path"]`, if it is still the control that was read."""
    from gi.repository import GLib

    try:
        node = desktop
        for index in control["path"]:
            # the count first: GTK 4 answers an index past its children with a child all the same (measured)
            node = node.get_child_at_index(index) if 0 <= index < node.get_child_count() else None
            if node is None:
                return {"pressed": False, "reason": "not_found_again"}
        said = described(node)
        if said is None or said[:2] != (control["role"], control["name"]) or not said[2]:
            return {"pressed": False, "reason": "not_found_again"}
        action = (node.get_action_name(0) or "")[:LETTERS]
        return {"pressed": True, "action": action} if node.do_action(0) else {"pressed": False, "reason": "refused"}
    except GLib.Error as error:
        return {"pressed": False, "reason": str(error)[:LETTERS]}


def pressing(control: str) -> int:
    import gi

    gi.require_version("Atspi", "2.0")
    from gi.repository import Atspi, GLib

    try:
        print(json.dumps(press(Atspi.get_desktop(0), json.loads(control))))
    except GLib.Error as error:  # no accessibility bus to ask
        print(json.dumps({"pressed": False, "reason": str(error)[:LETTERS]}))
    return 0


def main(seconds: float) -> int:
    import gi

    gi.require_version("Atspi", "2.0")
    from gi.repository import Atspi, GLib

    deadline = time.monotonic() + seconds
    desktop, found, last_error = None, None, None
    while True:
        try:
            if desktop is None:
                desktop = Atspi.get_desktop(0)
            found = read(desktop)
            last_error = None
            # an application alone is not its window yet: the toolkit adds its tree after it met the registry
            if found["nodes"] > found["apps"] or time.monotonic() >= deadline:
                break
        except GLib.Error as error:  # transient AT-SPI bus error while the session initializes
            desktop = None
            last_error = error
            if time.monotonic() >= deadline:
                print(json.dumps({"failed": str(error)[:400]}))
                return 0
        time.sleep(0.3)
    if found is None:
        print(json.dumps({"failed": str(last_error or "no accessibility bus reading")[:400]}))
        return 0
    print(json.dumps(found))
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "press":
        sys.exit(pressing(sys.argv[2]))
    if len(sys.argv) != 2:
        sys.stderr.write("usage: window_reader.py SECONDS | press CONTROL\n")
        sys.exit(2)
    try:
        limit = float(sys.argv[1])
    except ValueError:
        sys.stderr.write(f"invalid seconds: {sys.argv[1]!r}\n")
        sys.exit(2)
    sys.exit(main(limit))
