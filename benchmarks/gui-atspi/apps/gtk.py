"""A GTK window with four buttons: gtk.py VERSION EFFECT_FILE (3.0, 4.0).

«Save» writes the file at once. «Slow» takes a second and a half in its handler, then writes it and changes its
label. «Later» returns at once, and a second later writes it and changes its label. «Off» is disabled.
"""
import sys
import time

import gi

gi.require_version("Gtk", sys.argv[1])
from gi.repository import GLib, Gtk  # noqa: E402


def write(text):
    open(sys.argv[2], "w").write(text)


def slow(button):
    time.sleep(1.5)
    write("slow")
    button.set_label("Slow done")


def later(button):
    GLib.timeout_add(1000, lambda: (write("later"), button.set_label("Later done")) and False)


def buttons():
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
    for label, handler in (("Save", lambda _button: write("clicked")), ("Slow", slow), ("Later", later), ("Off", None)):
        made = Gtk.Button(label=label)
        if handler:
            made.connect("clicked", handler)
        made.set_sensitive(bool(handler))
        (box.add if sys.argv[1] == "3.0" else box.append)(made)
    return box


if sys.argv[1] == "3.0":
    window = Gtk.Window(title="Spike GTK")
    window.add(buttons())
    window.show_all()
    Gtk.main()
else:
    def activate(app):
        window = Gtk.ApplicationWindow(application=app, title="Spike GTK")
        window.set_child(buttons())
        window.present()

    app = Gtk.Application(application_id="dev.daodan.spike")
    app.connect("activate", activate)
    app.run(None)
