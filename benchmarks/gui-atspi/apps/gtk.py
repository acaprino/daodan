"""A GTK window with the button «Save»: gtk.py VERSION EFFECT_FILE (3.0, 4.0)."""
import sys

import gi

gi.require_version("Gtk", sys.argv[1])
from gi.repository import Gtk  # noqa: E402


def button():
    made = Gtk.Button(label="Save")
    made.connect("clicked", lambda _button: open(sys.argv[2], "w").write("clicked"))
    return made


if sys.argv[1] == "3.0":
    window = Gtk.Window(title="Spike GTK")
    window.add(button())
    window.show_all()
    Gtk.main()
else:
    def activate(app):
        window = Gtk.ApplicationWindow(application=app, title="Spike GTK")
        window.set_child(button())
        window.present()

    app = Gtk.Application(application_id="dev.daodan.spike")
    app.connect("activate", activate)
    app.run(None)
