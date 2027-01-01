#include <gtk/gtk.h>

static void open(GtkApplication *app) {
    GtkWidget *window = gtk_application_window_new(app);
    char *title = g_settings_get_string(g_settings_new("com.example.till"), "title");
    gtk_window_set_title(GTK_WINDOW(window), title);
    g_free(title);
    gtk_window_set_child(GTK_WINDOW(window), gtk_button_new_with_label("Print receipt"));
    gtk_window_present(GTK_WINDOW(window));
}

int main(int argc, char **argv) {
    GtkApplication *app = gtk_application_new("com.example.till", G_APPLICATION_NON_UNIQUE);
    g_signal_connect(app, "activate", G_CALLBACK(open), NULL);
    return g_application_run(G_APPLICATION(app), argc, argv);
}
