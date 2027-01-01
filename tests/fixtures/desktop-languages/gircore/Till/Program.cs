var till = Gtk.Application.New("com.example.Till", Gio.ApplicationFlags.FlagsNone);
till.OnActivate += (sender, _) =>
{
    var window = Gtk.ApplicationWindow.New((Gtk.Application) sender);
    window.Title = "Till";
    window.SetDefaultSize(300, 200);
    window.SetChild(Gtk.Button.NewWithLabel("Pay"));
    window.Show();
};
return till.RunWithSynchronizationContext(null);
