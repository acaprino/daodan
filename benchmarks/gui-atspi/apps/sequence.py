"""An app with two distinct top-level windows. Run only on a private display in Kiri."""
import json
import os
from pathlib import Path
import sys

events = []


def publish(title):
    path = Path("state.json")
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({"pid": os.getpid(), "heading": title, "events": events}))
    tmp.replace(path)


def opened(*_):
    events.append("Open")
    show_details()
    publish("Details")


def saved(*_):
    events.append("Save")
    rename("Saved")
    publish("Saved")


if sys.argv[1] == "tk":
    import tkinter as tk

    home = tk.Tk()
    home.title("Home")
    tk.Button(home, text="Open", command=opened).pack()

    def show_details():
        global details, rename
        home.withdraw()
        details = tk.Toplevel(home)
        rename = details.title
        rename("Details")
        tk.Button(details, text="Save", command=saved).pack()

    run = home.mainloop
elif sys.argv[1] == "qt":
    from PyQt6.QtWidgets import QApplication, QPushButton

    application = QApplication([])
    home = QPushButton("Open")
    home.setWindowTitle("Home")
    home.clicked.connect(opened)
    home.show()

    def show_details():
        global details, rename
        details = QPushButton("Save")
        details.clicked.connect(saved)
        rename = details.setWindowTitle
        rename("Details")
        details.show()
        home.hide()

    run = application.exec
else:
    import gi

    gi.require_version("Gtk", "4.0")
    from gi.repository import GLib, Gtk

    def window(title, label, action):
        frame = Gtk.Window(title=title)
        button = Gtk.Button(label=label)
        button.connect("clicked", action)
        frame.set_child(button)
        frame.present()
        return frame

    home = window("Home", "Open", opened)

    def show_details():
        global details, rename
        details = window("Details", "Save", saved)
        rename = details.set_title
        home.hide()

    run = GLib.MainLoop().run

publish("Home")
run()
