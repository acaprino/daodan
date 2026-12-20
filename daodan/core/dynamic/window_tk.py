"""Read and press the controls of the Tk applications on the app's display, inside its container.

    python3 -I window_tk.py read
    python3 -I window_tk.py press CONTROL

Tk puts no tree on the accessibility bus (`window_reader.py` reads none of a Tk, ttk or customtkinter window), and it
has a command of its own to ask an application from outside: `send`, «This command arranges for cmd (and args) to be
executed in the application named by app» (https://www.tcl-lang.org/man/tcl8.6/TkCmd/send.htm), and `winfo interps`
names the applications of a display. This asks through them, with the system interpreter's `tkinter` (`python3-tk`),
as `window_probe.py` and `window_reader.py` are run: no code enters the app, and every question is a Tk command of
its manual. The reader's Tk (the system's 8.6) and the app's (the one of the project's interpreter) need not be the
same: the Tk cases of `benchmarks/gui-python` are read across the two. The display is this
start's alone and `xvfb-run` gives it an xauth cookie, which `send` asks of a display («unless they use some other
form of authorization such as that provide by xauth», the same page). Evaluated and not used: a driver inside the
app's process (it enters the project's interpreter and must run on the loop's thread), `xdotool` and PyAutoGUI
(they press a point of the screen and know no control).

A control is one of two things Tk itself says:

- a widget of a class with the `invoke` command (`INVOKED`: button, checkbutton and radiobutton of Tk and of ttk),
  pressed with it: «Invoke the Tcl command associated with the button» (TkCmd/button.htm);
- an entry of a menu (`ENTRIES`: command, checkbutton, radiobutton), pressed with the menu's `invoke index`: «Invoke
  the action of the menu entry» (TkCmd/menu.htm). A menu that is a clone (`-type` menubar or tearoff: «For every menu
  set as a menubar, a clone menu is made») is not read, nor are its cascades, which Tk clones under it: the original
  has the same entries.

A widget the app itself bound to the pointer (`bind`), the way a toolkit drawn on Tk makes a button (customtkinter
binds its labels), is not a control here: pressed with the events of a click (`event generate`), it gave no press
with calls in its one case of the corpus and was removed under the rule of the measure (`benchmarks/gui-python`,
«F4, a toolkit's own reader»). Such a button is read by no reader.

Only a widget the window shows is a control (`winfo viewable`); a menu is none until posted, and its entries are
read all the same. One Tk says is disabled is none (`-state` of a widget or an entry, `instate disabled` of a ttk
widget): «This command is ignored if the button's state is disabled» (TkCmd/button.htm). The roles are libatspi's
names for the same controls, so the driver presses the same ones (`WINDOW_ROLES`, `app.cjs`).

`read` prints the object `window_reader.py` prints, with `by: "tk"`: `apps` (the Tk applications on the display),
`nodes` (the widgets read), `cut`, `unread` (the widgets it did not read, or not below: one destroyed while it was
read, one below `DEPTH`, one at a path past `PATH`), `complete` (false with `cut`, an unread widget or a control past
`CONTROLS`), `roles` (how many of each Tk class) and `controls`, each with its `role`, `name`, `actions` and `path`
(the application, the widget's path name and, for a menu's entry, its index). A control here is enabled and, but for
a menu's entry, shown, so it carries no `states`. No Tk application is `apps` 0. `press` presses one control of that
reading, given back as JSON (`path`, `role`, `name`), if it is still
there with that role and name (`not_found_again` otherwise) and no other window holds the application's grab
(`grab current`: a modal dialog or a posted menu takes the pointer's events of the other windows, so an `invoke`
there would run what a person cannot reach; `grabbed by` the window that holds it).
The press is sent `-async` («the send command will complete immediately without waiting for cmd to complete») and as
a script for the app's own loop (`after 0`), so the handler never runs inside the `send`: one that opens a modal
dialog there returns only when it closes. Two questions follow it: the first carries the press to the app, the
second is answered when the app's loop is free again, that is when the handler returned or waits in a loop of its
own (a modal dialog). It prints `{"pressed": true, "action"}` then; a handler longer than the driver's limit for a
press is a failed press. Each answer has its `delivery`, as `window_reader.py`'s: `delivered`, `not_delivered`
(nothing was sent) or `uncertain` (the send failed: the app may hold the press, so it is not sent again). The Tk
script of `test_python_gui_from_import_to_selected_command_and_visible_window` (Modal) proves the press on a real Tk.

It starts no workers and keeps one widget at a time beside the rows it prints, at most `NODES` of them and `CONTROLS`
controls, so it takes no shape of the container. Killed for memory, or with no answer for any other cause, the
driver asks the accessibility bus and keeps why Tk's reader gave nothing (`tk_failed`), which the gap of the window
says. It names no dependency of the project (Tk classes and texts only): nothing enters the inventory of step 9, and
`python3-tk` is a package of Daodan's own tools in the container, as `python3-gi` is.
"""
from __future__ import annotations

from collections.abc import Iterator
import json
import sys
from typing import Any

NODES = 3000  # widgets read before the walk stops: each costs a few questions to the app
CONTROLS = 300  # controls printed
LETTERS = 120  # of a class or name kept
PATH = 1000  # letters of a widget's path name: a longer one is not a control (`app.WINDOW_READING` checks the file)
DEPTH = 40  # of the walk
INVOKED = {"Button": "push button", "TButton": "push button", "Checkbutton": "check box", "TCheckbutton": "check box",
           "Radiobutton": "radio button", "TRadiobutton": "radio button"}
ENTRIES = {"command": "menu item", "checkbutton": "check menu item", "radiobutton": "radio menu item"}


class Asker:
    """Questions to the Tk applications of the display, from an application of this process that shows no window."""

    def __init__(self) -> None:
        import tkinter

        self.error = tkinter.TclError
        self.root = tkinter.Tk()
        self.root.withdraw()
        self.tk = self.root.tk

    def apps(self) -> list[str]:
        own = str(self.tk.call("tk", "appname"))
        return [name for name in map(str, self.tk.splitlist(self.tk.call("winfo", "interps"))) if name != own]

    def ask(self, app: str, *words: Any) -> Any:
        """The answer of `app` to one command. The words go as one Tcl list, so none of them is read as a script."""
        return self.tk.call("send", app, words)

    def tell(self, app: str, *words: Any) -> None:
        """One command for `app` to run from its own loop, not waited for."""
        self.tk.call("send", "-async", app, ("after", 0, words))

    def words(self, value: Any) -> list[str]:
        return [str(one) for one in self.tk.splitlist(value)]


def walk(asker: Asker, app: str, unread: list[str]) -> Iterator[tuple[str, int]]:
    """Depth-first walk (pre-order) of an application's widgets from its main window, each with its depth. A widget
    sent back (`send`) as not to be entered has its children left out; one whose children were not read (they are
    below `DEPTH`, or it was destroyed) is added to `unread`."""
    stack = [(".", 0)]
    while stack:
        widget, depth = stack.pop()
        enter = yield widget, depth
        if enter is False:
            continue
        try:
            children = asker.words(asker.ask(app, "winfo", "children", widget))
        except asker.error:  # a widget destroyed while it was read
            unread.append(widget)
            continue
        if children and depth >= DEPTH:
            unread.append(widget)
            continue
        stack.extend((child, depth + 1) for child in reversed(children))


def seen(asker: Asker, app: str, widget: str) -> tuple[str, bool, list[dict[str, Any]]]:
    """`(class, entered, controls)` of one widget: its Tk class, whether its children are read, the controls it is
    or holds."""
    cls = str(asker.ask(app, "winfo", "class", widget))[:LETTERS]
    if len(widget) > PATH:
        return cls, True, []
    if cls == "Menu":
        if str(asker.ask(app, widget, "cget", "-type")) != "normal":
            return cls, False, []
        try:
            last = int(str(asker.ask(app, widget, "index", "end")))
        except ValueError:  # an empty menu: «none» in Tk 8, an empty string in Tk 9
            return cls, True, []
        controls = []
        for index in range(last + 1):
            role = ENTRIES.get(str(asker.ask(app, widget, "type", index)))
            if role and str(asker.ask(app, widget, "entrycget", index, "-state")) != "disabled":
                name = str(asker.ask(app, widget, "entrycget", index, "-label"))[:LETTERS]
                controls.append({"role": role, "name": name, "actions": ["invoke"], "path": [app, widget, index]})
        return cls, True, controls
    if cls not in INVOKED or str(asker.ask(app, "winfo", "viewable", widget)) != "1":
        return cls, True, []
    # a ttk widget keeps its states apart from its options (`instate`, ttk_widget.htm)
    if (str(asker.ask(app, widget, "instate", "disabled")) == "1" if cls.startswith("T") else
            str(asker.ask(app, widget, "cget", "-state")) == "disabled"):
        return cls, True, []
    name = str(asker.ask(app, widget, "cget", "-text"))[:LETTERS]
    return cls, True, [{"role": INVOKED[cls], "name": name, "actions": ["invoke"], "path": [app, widget]}]


def read(asker: Asker) -> dict[str, Any]:
    """What the display's Tk applications show now: `{by, apps, nodes, cut, unread, complete, roles, controls}`."""
    apps = asker.apps()
    nodes, cut, dropped, roles, controls = 0, False, False, {}, []
    unread: list[str] = []
    for app in apps:
        if cut:
            break
        walking = walk(asker, app, unread)
        enter = None
        while True:
            try:
                widget, _depth = walking.send(enter)
            except StopIteration:
                break
            if nodes >= NODES:
                cut = True
                break
            try:
                cls, enter, found = seen(asker, app, widget)
            except asker.error:  # an application that left the display, a widget destroyed while it was read
                enter = False
                unread.append(widget)
                continue
            nodes += 1
            roles[cls] = roles.get(cls, 0) + 1
            if len(widget) > PATH:
                unread.append(widget)
            dropped = dropped or len(found) > CONTROLS - len(controls)
            controls.extend(found[:CONTROLS - len(controls)])
    return {"by": "tk", "apps": len(apps), "nodes": nodes, "cut": cut, "unread": len(unread),
            "complete": not (cut or unread or dropped), "roles": dict(sorted(roles.items())), "controls": controls}


def press(asker: Asker, control: dict[str, Any]) -> dict[str, Any]:
    """Press the control at `control["path"]`, if it is still the one that was read."""
    path = control["path"]
    gone = {"pressed": False, "reason": "not_found_again", "delivery": "not_delivered"}
    if not isinstance(path, list) or len(path) not in (2, 3) or path[0] not in asker.apps():
        return gone
    app, widget = path[0], path[1]
    try:
        if str(asker.ask(app, "winfo", "exists", widget)) != "1":
            return gone
        found = next((one for one in seen(asker, app, widget)[2] if one["path"] == path), None)
        if found is None or (found["role"], found["name"]) != (control["role"], control["name"]):
            return gone
        grab = str(asker.ask(app, "grab", "current", widget))
        if grab and widget != grab and not widget.startswith(grab.rstrip(".") + "."):
            return {"pressed": False, "reason": f"grabbed by {grab}"[:LETTERS], "delivery": "not_delivered"}
    except asker.error as error:
        return {"pressed": False, "reason": str(error)[:LETTERS], "delivery": "not_delivered"}
    try:
        asker.tell(app, widget, "invoke", *path[2:])
    except asker.error as error:  # the send was asked and failed
        return {"pressed": False, "reason": str(error)[:LETTERS], "delivery": "uncertain"}
    try:
        # The first question carries the press to the app (an asynchronous send alone stays in this process's
        # buffer when it ends); the second is answered once the app's loop is free of what the press ran.
        asker.ask(app, "winfo", "exists", ".")
        asker.ask(app, "winfo", "exists", ".")
    except asker.error:
        pass  # the press ended the application: it was pressed all the same
    return {"pressed": True, "action": "invoke", "delivery": "delivered"}


def main(arguments: list[str]) -> int:
    if arguments[:1] not in (["read"], ["press"]) or len(arguments) != (1 if arguments[0] == "read" else 2):
        sys.stderr.write("usage: window_tk.py read | press CONTROL\n")
        return 2
    try:
        asker = Asker()
        said = read(asker) if arguments[0] == "read" else press(asker, json.loads(arguments[1]))
    except Exception as error:  # no tkinter in the system interpreter, no display: there is no reading, with why
        said = ({"failed": str(error)[:400]} if arguments[0] == "read" else
                {"pressed": False, "reason": str(error)[:LETTERS]})
    print(json.dumps(said))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
