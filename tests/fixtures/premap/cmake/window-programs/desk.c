#include <gtk/gtk.h>

void open_desk(GtkApplication *app, gpointer data) {
    gtk_window_present(GTK_WINDOW(gtk_application_window_new(app)));
}
