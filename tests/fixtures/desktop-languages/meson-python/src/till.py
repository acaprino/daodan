import gi

gi.require_version("Gtk", "4.0")

from gi.repository import Gio, Gtk


def opened(app):
    window = Gtk.ApplicationWindow(application=app, title=Gio.Settings.new("com.example.till").get_string("title"))
    label = Gio.resources_lookup_data("/com/example/till/label.txt", Gio.ResourceLookupFlags.NONE).get_data()
    window.set_child(Gtk.Button(label=label.decode().strip()))
    window.present()


def main():
    app = Gtk.Application(application_id="com.example.till", flags=Gio.ApplicationFlags.NON_UNIQUE)
    app.connect("activate", opened)
    return app.run()
