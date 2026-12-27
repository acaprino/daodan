#include <X11/Xlib.h>

int main(void) {
    Display *display = XOpenDisplay(NULL);
    if (!display) return 1;
    Window window = XCreateSimpleWindow(display, DefaultRootWindow(display), 0, 0, 300, 200, 0, 0, 0);
    XStoreName(display, window, "Till");
    XMapWindow(display, window);
    for (XEvent event;;) XNextEvent(display, &event);
}
