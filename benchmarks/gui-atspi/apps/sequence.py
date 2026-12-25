"""An app with two distinct top-level windows. Run only on a private display in Kiri."""
import json
import os
from pathlib import Path
import sys

events = []
mode = sys.argv[2]
remaining = mode in {"remaining", "pair", "same"}


def publish(title):
    path = Path("state.json")
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({"pid": os.getpid(), "heading": title, "events": events}))
    tmp.replace(path)


def opened(*_):
    events.append("Open")
    if mode == "same":
        publish("Home")
        return
    show_details()
    publish("Details")


def saved(*_):
    events.append("Save")
    rename("Saved")
    publish("Saved")


def discard(*_):
    events.append("Discard")
    publish("Unexpected")


if sys.argv[1] == "tk":
    import tkinter as tk

    home = tk.Tk()
    home.title("Home")
    tk.Button(home, text="Open", command=opened).pack()
    if remaining:
        tk.Button(home, text="Discard", command=discard).pack()

    def show_details():
        global details, rename
        if mode != "pair":
            home.withdraw()
        details = tk.Toplevel(home)
        rename = details.title
        rename("Details")
        tk.Button(details, text="Save", command=saved).pack()

    run = home.mainloop
elif sys.argv[1] == "qt":
    from PyQt6.QtWidgets import QApplication, QPushButton, QVBoxLayout, QWidget

    application = QApplication([])
    home = QPushButton("Open")
    home.clicked.connect(opened)
    if remaining:
        button, home = home, QWidget()
        layout = QVBoxLayout(home)
        layout.addWidget(button)
        other = QPushButton("Discard")
        other.clicked.connect(discard)
        layout.addWidget(other)
    home.setWindowTitle("Home")
    home.show()

    def show_details():
        global details, rename
        details = QPushButton("Save")
        details.clicked.connect(saved)
        rename = details.setWindowTitle
        rename("Details")
        details.show()
        if mode != "pair":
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
        if remaining and action is opened:
            box = Gtk.Box()
            box.append(button)
            other = Gtk.Button(label="Discard")
            other.connect("clicked", discard)
            box.append(other)
            frame.set_child(box)
        else:
            frame.set_child(button)
        frame.present()
        return frame

    home = window("Home", "Open", opened)

    def show_details():
        global details, rename
        details = window("Details", "Save", saved)
        rename = details.set_title
        if mode != "pair":
            home.hide()

    run = GLib.MainLoop().run

publish("Home")
run()
