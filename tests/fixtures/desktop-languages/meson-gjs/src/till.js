import Gio from 'gi://Gio';
import Gtk from 'gi://Gtk?version=4.0';

export function main() {
    const app = new Gtk.Application({ application_id: 'com.example.till', flags: Gio.ApplicationFlags.NON_UNIQUE });
    app.connect('activate', () => {
        const label = Gio.resources_lookup_data('/com/example/till/label.txt', Gio.ResourceLookupFlags.NONE).get_data();
        const window = new Gtk.ApplicationWindow({
            application: app, title: new Gio.Settings({ schema_id: 'com.example.till' }).get_string('title'),
        });
        window.set_child(new Gtk.Button({ label: new TextDecoder().decode(label).trim() }));
        window.present();
    });
    return app.runAsync([]);
}
