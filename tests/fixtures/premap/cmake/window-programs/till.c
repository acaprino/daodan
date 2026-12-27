#include <gtk/gtk.h>

void open_desk(GtkApplication *app, gpointer data);

int main(int argc, char **argv) {
    GtkApplication *app = gtk_application_new("org.example.till", G_APPLICATION_DEFAULT_FLAGS);
    g_signal_connect(app, "activate", G_CALLBACK(open_desk), NULL);
    return g_application_run(G_APPLICATION(app), argc, argv);
}
