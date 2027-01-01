#include <gio/gio.h>

int main(void) {
    g_autoptr(GFile) stock = g_file_new_for_path("stock.csv");
    return g_file_query_exists(stock, NULL) ? 0 : 1;
}
