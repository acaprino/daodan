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
(whether the walk stopped at `NODES`), `unread` (the branches it did not read: a node that left the bus, one below
`DEPTH`), `complete` (false with `cut`, an unread branch or a control past `CONTROLS`: what is not among the controls
was then not read, which is not absent), `roles` (how many of each role) and `controls`, the accessibles that offer an
action, each with its `role`, `name`, `actions`, `states` (`enabled` and `showing`: `yes`, `no`, or `unknown` where
its states were not read) and `path` (the child indexes from the desktop, which finds it again while the tree is the
same). A control that is disabled or not shown is still a control: the states are told, not used (measure M2 of
`docs/plans/esplorazione-ui-guidata-dall-ai/osserva-agisci-verifica.md`). No tree in `SECONDS` is `apps` 0 or `nodes`
equal to `apps`: Tk, Kivy and Dear PyGui put none on the bus (Tk answers `window_tk.py` instead).

`press` runs the first action of one control of that reading, given back as JSON (`path`, `role`, `name`). The
first is the control's own in both toolkits measured: ATK, «If there are more than one, the first one is considered
the "default" action of the object» (`atk_action_get_n_actions`, https://docs.gtk.org/atk/iface.Action.html); Qt,
«the action that the user most likely wants to trigger should be returned first» (`actionNames`,
https://doc.qt.io/qt-6/qaccessibleactioninterface.html). libatspi's own page says nothing of the order. It is asked
through the bus, as a screen reader asks it, so the app runs the handler it connected. A control that is no longer
at its path with its role and name is not pressed (`not_found_again`): the tree changed under it. It prints
`{"pressed": true, "action"}` or `{"pressed": false, "reason"}`, each with its `delivery`: `delivered`,
`not_delivered` (nothing was asked of the app, or it said no) or `uncertain` (the bus failed while the action was
asked: the app may have run it, so it is not asked again).

A press that was delivered waits for the app instead of a fixed pause (`hearing`, `settled`). It hears the app's
events on the bus, listened to from before the action, until none came for `QUIET` seconds; it then asks the app a
question only its loop answers, as `window_tk.py` does. GTK and Qt answer the action before its handler ran (measured
in `benchmarks/gui-atspi`, «The turn of a press»), so a handler that takes its time holds the question, and the
wait goes on after it. The answer says how it ended: `events` (how many it heard), `waited`
(seconds) and `ended`, `silent` (no event), `quiet` (some came, then none) or `limit` (`LIMIT` seconds passed with the
app still busy or speaking). An effect that begins after `QUIET` seconds with the app free and silent is outside the
wait, as it was outside the pause. An accepted action does not prove the app's handler ran: the calls of the interval
say that.

It starts no workers and keeps one node at a time beside the rows it prints, at most `NODES` of them and `CONTROLS`
controls, and of a press one time per event heard in at most `LIMIT` seconds, so it takes no shape of the container;
killed for memory, the driver has no reading, or no answer to a press (`uncertain`), and says so.
"""
from __future__ import annotations

from collections.abc import Callable, Iterator
import json
import math
import sys
import time
from typing import Any

NODES = 3000  # accessibles read before the walk stops: each costs a few calls on the bus
CONTROLS = 300  # controls printed
LETTERS = 120  # of a role, name or action kept (`NAME` would make this file an observer of `dynamic._modules`)
DEPTH = 40  # of the walk
QUIET = 0.4  # seconds without an event that end the wait after a press: the pause `app.cjs` held after every press
# Seconds after which a press no longer waits for the app to fall quiet, and the longest a question to the app waits:
# a question asked just before it makes a press wait twice this, and 40 such presses are within `WINDOW_LIMITS`.
LIMIT = 2.0
# Every event of a toolkit's widgets and of its windows: two of the classes of `atspi_event_listener_register`.
HEARD = ("object:", "window:")
UNKNOWN = {"enabled": "unknown", "showing": "unknown"}


def walk(node: Any, path: tuple[int, ...], unread: list[tuple[int, ...]]) -> Iterator[tuple[Any, tuple[int, ...]]]:
    """Depth-first walk (pre-order) of an accessible and its children, each with the child indexes that lead to it.

    A node whose children were not read is added to `unread`: they are below `DEPTH`, or it left the bus.
    """
    from gi.repository import GLib

    stack = [(node, tuple(path))]
    while stack:
        one, where = stack.pop()
        if one is None:
            continue
        yield one, where
        try:
            count = one.get_child_count()
            if count and len(where) >= DEPTH:
                unread.append(where)
                continue
            children = [(one.get_child_at_index(index), (*where, index)) for index in range(count)]
        except GLib.Error:  # an app that left the bus while it was read
            unread.append(where)
            continue
        stack.extend(reversed(children))


def described(node: Any) -> tuple[str, str, list[str]] | None:
    """`(role, name, actions)` of an accessible, or None for one that left the bus."""
    from gi.repository import GLib

    try:
        actions = []
        for index in range(node.get_n_actions() if node.get_action_iface() else 0):
            try:
                actions.append(node.get_action_name(index))
            except GLib.Error:  # GTK 4 counts the actions of a disabled widget's label and names none (measured)
                pass
        return (
            (node.get_role_name() or "")[:LETTERS],
            (node.get_name() or "")[:LETTERS],
            [one[:LETTERS] for one in actions if one],
        )
    except GLib.Error:
        return None


def states(node: Any) -> dict[str, str]:
    """Whether a control is `enabled` and `showing`: `yes`, `no`, or `unknown` for one whose states were not read."""
    from gi.repository import Atspi

    kind = Atspi.StateType
    held = node.get_state_set()
    if held is None or held.contains(kind.DEFUNCT):  # libatspi answers a node that left the bus with DEFUNCT alone
        return dict(UNKNOWN)
    # Disabled is neither state: GTK 4 never sets ENABLED (the note of agent-desktop's `states.rs` at `5cea3a7`, read
    # and not copied; `docs/research/prompt-ui-tools.md`).
    enabled = held.contains(kind.ENABLED) or held.contains(kind.SENSITIVE)
    return {"enabled": "yes" if enabled else "no", "showing": "yes" if held.contains(kind.SHOWING) else "no"}


def read(desktop: Any) -> dict[str, Any]:
    """What the bus holds now: `{apps, nodes, cut, unread, complete, roles, controls}`."""
    desktop.clear_cache()  # libatspi keeps the children it read first: an app that registers later is not among them
    apps = desktop.get_child_count()
    nodes, cut, dropped, roles, controls = 0, False, False, {}, []
    unread: list[tuple[int, ...]] = []
    for index in range(apps):
        if cut:
            break
        for node, path in walk(desktop.get_child_at_index(index), (index,), unread):
            if nodes >= NODES:
                cut = True
                break
            said = described(node)
            if said is None:
                unread.append(path)
                continue
            nodes += 1
            role, name, actions = said
            roles[role] = roles.get(role, 0) + 1
            if actions and len(controls) < CONTROLS:
                controls.append({"role": role, "name": name, "actions": actions, "states": states(node),
                                 "path": list(path)})
            elif actions:
                dropped = True
    return {"apps": apps, "nodes": nodes, "cut": cut, "unread": len(unread),
            "complete": not (cut or unread or dropped), "roles": dict(sorted(roles.items())), "controls": controls}


def settled(heard: list[float], pump: Callable[[float], None], free: Callable[[], bool],
            clock: Callable[[], float] = time.monotonic) -> dict[str, Any]:
    """Wait for the app to fall quiet after a press: `{events, waited, ended}`.

    `heard` holds the time of each event, added while `pump(seconds)` runs. `free()` asks the app a question only its
    loop answers and says whether it did. The wait ends when `QUIET` seconds passed without an event and the app then
    answered at once, or at `LIMIT`; an app that took its time to answer was busy, and what it did may still show.
    With no event and a free app the wait is the fixed pause it replaces, so a press never waits less than it did.
    """
    started = last = clock()
    while True:
        now = clock()
        last = max([last, *heard[-1:]])
        if now - started >= LIMIT:
            ended = "limit"
            break
        if now - last < QUIET:
            pump(min(QUIET - (now - last), LIMIT - (now - started)))
            continue
        count = len(heard)
        answered = free()
        pump(0)  # what the app said while it was asked
        if answered and (clock() - now >= QUIET or len(heard) > count):
            last = clock()  # it was busy, or spoke: what it did may still show
            continue
        # no answer is an app the press ended, or one busy past the question's own limit
        ended = "limit" if not answered and clock() - started >= LIMIT else "quiet" if heard else "silent"
        break
    return {"events": len(heard), "waited": round(clock() - started, 3), "ended": ended}


def hearing() -> Callable[[Any], dict[str, Any]]:
    """Hear the app's events on the bus from now; the wait it returns, for the node pressed, ends when the app's
    loop is free and it fell quiet (`settled`).

    The session bus is this start's own (`PRIVATE_SCREEN`), so every event is the start's. The registry forgets a
    listener whose connection closed, and this process ends after its answer.
    """
    from gi.repository import Atspi, GLib

    heard: list[float] = []
    listener = Atspi.EventListener.new(lambda *_event: heard.append(time.monotonic()))
    for kind in HEARD:
        listener.register(kind)

    def pump(seconds: float) -> None:
        loop = GLib.MainLoop()
        GLib.timeout_add(max(1, math.ceil(seconds * 1000)), loop.quit)  # `quit` returns None: the timer runs once
        loop.run()

    def wait(node: Any) -> dict[str, Any]:
        def free() -> bool:
            try:
                node.get_n_actions()  # asked of the app each time, never kept by libatspi
                return True
            except GLib.Error:
                return False

        # libatspi lets an app it met a moment ago answer late (4.7 s measured): a question waits `LIMIT` instead
        Atspi.set_timeout(int(LIMIT * 1000), -1)
        # shortcut: an app that changes by itself (a clock) is heard as the press's effect or ends at `LIMIT`,
        # subtract the events of a pause before the press when measure M1 meets one.
        return settled(heard, pump, free)

    return wait


def press(desktop: Any, control: dict[str, Any],
          wait: Callable[[Any], dict[str, Any]] | None = None) -> dict[str, Any]:
    """Run the first action of the accessible at `control["path"]`, if it is still the control that was read."""
    from gi.repository import GLib

    try:
        node = desktop
        for index in control["path"]:
            # the count first: GTK 4 answers an index past its children with a child all the same (measured)
            node = node.get_child_at_index(index) if 0 <= index < node.get_child_count() else None
            if node is None:
                return {"pressed": False, "reason": "not_found_again", "delivery": "not_delivered"}
        said = described(node)
        if said is None or said[:2] != (control["role"], control["name"]) or not said[2]:
            return {"pressed": False, "reason": "not_found_again", "delivery": "not_delivered"}
        st = states(node)
        if st.get("enabled") == "no" or st.get("showing") == "no":
            return {"pressed": False, "reason": "not_operable", "delivery": "not_delivered"}
        action = (node.get_action_name(0) or "")[:LETTERS]
    except GLib.Error as error:
        return {"pressed": False, "reason": str(error)[:LETTERS], "delivery": "not_delivered"}
    try:
        if not node.do_action(0):
            return {"pressed": False, "reason": "refused", "delivery": "not_delivered"}
    except GLib.Error as error:  # the action was asked and its answer did not come
        return {"pressed": False, "reason": str(error)[:LETTERS], "delivery": "uncertain"}
    return {"pressed": True, "action": action, "delivery": "delivered", **(wait(node) if wait else {})}


def pressing(control: str) -> int:
    import gi

    gi.require_version("Atspi", "2.0")
    from gi.repository import Atspi, GLib

    try:
        desktop = Atspi.get_desktop(0)
        try:
            wait = hearing()  # before the action: a wait begun after it can miss what the press already did
        except GLib.Error:
            wait = None  # no listener: the driver holds its fixed pause
        print(json.dumps(press(desktop, json.loads(control), wait)))
    except GLib.Error as error:  # no accessibility bus to ask
        print(json.dumps({"pressed": False, "reason": str(error)[:LETTERS], "delivery": "not_delivered"}))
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
