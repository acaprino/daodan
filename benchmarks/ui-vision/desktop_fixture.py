"""Fixed windows for the Midscene baseline and the direct agent. Only run on a private X server."""
import json
import sys


def send(data):
    print(json.dumps(data), flush=True)


def tk_window(mode):
    import tkinter as tk

    window = tk.Tk()
    window.overrideredirect(True)
    window.geometry("640x420+0+0")
    selected = tk.StringVar(value="Choose appearance")
    events, points = [], []
    mixed = mode in ("tk-mixed", "tk-partial")

    def completed() -> bool:
        if not mixed:
            return selected.get() in ("Light mode enabled", "Dark mode enabled")
        return (len(events) == 3 and events[0]["label"] in ("News", "Reports", "Offers")
                and events[1]["label"] in ("Daily", "Monthly", "Weekly")
                and events[2]["label"] == "Save" and selected.get().endswith(" saved"))

    def paint(canvas, name, x, y, w, h):
        canvas.create_rectangle(x, y, x + w, y + h, fill="#204980", tags=name)
        canvas.create_text(x + w // 2, y + h // 2, text=name, font=("sans", 22), fill="white", tags=name)
        canvas.tag_bind(name, "<ButtonRelease-1>", lambda _, text=name: choose(text))

    def choose(label):
        events.append({"label": label})
        if not mixed:
            selected.set(label + " mode enabled")
            return
        for child in window.winfo_children():
            child.destroy()
        if len(events) == 1 and mode == "tk-mixed":
            canvas = tk.Canvas(window, width=640, height=420, highlightthickness=0, bg="white")
            canvas.pack()
            canvas.create_text(320, 38, font=("sans", 22), text=label + " frequency")
            for name, rect in zip(("Daily", "Monthly", "Weekly"), rects):
                paint(canvas, name, *rect)
        elif len(events) == 1:
            buttons(label + " frequency", ("Daily", "Monthly", "Weekly"))
        elif len(events) == 2:
            title = label + " " + events[0]["label"]
            if mode == "tk-partial":
                buttons(title, ("Cancel",))
                canvas = tk.Canvas(window, width=240, height=100, highlightthickness=0, bg="white")
                canvas.pack(side="right", padx=35)
                paint(canvas, "Save", 0, 0, 240, 100)
            else:
                buttons(title, ("Cancel", "Save"))
        else:
            buttons(selected.get() + (" saved" if label == "Save" else " cancelled"), ())

    def buttons(title, labels):
        selected.set(title)
        tk.Label(window, textvariable=selected, font=("sans", 22)).pack(pady=60)
        for label in labels:
            button = tk.Button(window, text=label, font=("sans", 22), command=lambda name=label: choose(name))
            button.pack(side="left", expand=True, ipadx=18 if mixed else 40, ipady=20)

    def geometry(widget):
        return [widget.winfo_rootx(), widget.winfo_rooty(), widget.winfo_width(), widget.winfo_height()]

    if mixed:
        rects = [[130, 80 + 105 * i, 380, 80] for i in range(3)]
        buttons("Subscription settings", ("News", "Reports", "Offers"))
    else:
        buttons(selected.get(), ("Light", "Dark"))
    window.bind_all("<ButtonPress-1>", lambda e: points.append([e.x_root, e.y_root]))
    window.update()
    window.focus_force()
    if not mixed:
        rects = [geometry(b) for b in window.winfo_children() if isinstance(b, tk.Button)]
    send(rects)

    def observe(*_):
        request = sys.stdin.readline().strip()
        if request == "read" or not request:
            window.quit()
            return
        window.update_idletasks()
        visible = [b for b in window.winfo_children() if b.winfo_viewable()]
        title = next((selected.get() for b in visible if isinstance(b, tk.Label)), None)
        canvas = next((b for b in visible if isinstance(b, tk.Canvas)), None)
        target = window if mode == "tk-visual" and not events else canvas
        if request == "repaint":
            target.configure(background="red")
        if request == "replace":
            next(b for b in visible if isinstance(b, tk.Button)).configure(text="Other")
        if request == "focus":
            popup = tk.Toplevel(window)
            popup.update_idletasks()
            popup.focus_force()
        if request.startswith("["):
            x, y = json.loads(request)
            widget = window.winfo_containing(x, y)
            # Only the painted choices or the two buttons of the reader-less fixture are eligible.
            if isinstance(target, tk.Canvas):
                x -= target.winfo_rootx()
                y -= target.winfo_rooty()
                items = target.find_overlapping(x, y, x, y)
                send(widget is target and any(target.gettags(item) for item in items))
            else:
                send(target is window and isinstance(widget, tk.Button) and widget in visible)
            return
        focused = window.focus_get()
        send({"title": title, "count": len(events), "last": events[-1]["label"] if events else None,
              "window": window.winfo_id(),
              "focused": focused is not None and focused.winfo_toplevel() is window and window.grab_current() is None,
              "region": [target.winfo_id(), *geometry(target)] if target else None, "points": points})

    window.tk.createfilehandler(sys.stdin, tk.READABLE, observe)
    window.after(240_000, window.quit)
    window.mainloop()
    window.destroy()
    send({"events": events, "confirmed": completed()})


def gtk_window():
    import gi

    gi.require_version("Gtk", "3.0")
    from gi.repository import GLib, Gtk

    events = []
    window = Gtk.Window(title="Appearance")
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    window.add(box)
    label = Gtk.Label(label="Choose appearance")
    box.add(label)

    def choose(button):
        name = button.get_label()
        events.append({"label": name})
        label.set_text(name + " mode enabled")

    for name in ("Light", "Dark"):
        button = Gtk.Button(label=name)
        button.connect("clicked", choose)
        box.add(button)

    def observe(*_):
        if sys.stdin.readline().strip() != "observe":
            Gtk.main_quit()
            return False
        title = label.get_text() if label.get_mapped() else None
        send({"title": title, "count": len(events), "last": events[-1]["label"] if events else None,
              "window": window.get_window().get_xid(),
              "focused": window.is_active(), "region": None, "points": []})
        return True

    window.show_all()
    window.present()
    GLib.io_add_watch(sys.stdin, GLib.IO_IN | GLib.IO_HUP, observe)
    GLib.timeout_add_seconds(240, Gtk.main_quit)
    send([])
    Gtk.main()
    confirmed = label.get_mapped() and label.get_text() in ("Light mode enabled", "Dark mode enabled")
    window.destroy()
    send({"events": events, "confirmed": confirmed})


if __name__ == "__main__":
    if sys.argv[1:] == ["--gtk-theme"]:
        gtk_window()
    elif sys.argv[1:] in (["--tk-window"], ["--tk-mixed"], ["--tk-partial"], ["--tk-visual"]):
        tk_window(sys.argv[1][2:])
    else:
        raise SystemExit("Select a synthetic window")
