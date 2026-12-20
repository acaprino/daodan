"""A Qt window with a text field and four buttons: qt.py BINDING EFFECT_FILE (PyQt5, PyQt6, PySide6).

«Save» writes the file at once. «Slow» takes a second and a half in its handler, then writes it and changes its
label. «Later» returns at once, and a second later writes it and changes its label. «Off» is disabled.
"""
import importlib
import sys
import time

widgets = importlib.import_module(f"{sys.argv[1]}.QtWidgets")
core = importlib.import_module(f"{sys.argv[1]}.QtCore")
app = widgets.QApplication([])
window = widgets.QWidget()
window.setWindowTitle("Spike Qt")
layout = widgets.QVBoxLayout(window)
layout.addWidget(widgets.QLineEdit())


def write(text):
    open(sys.argv[2], "w").write(text)


def button(label, handler):
    made = widgets.QPushButton(label)
    if handler:
        made.clicked.connect(lambda: handler(made))
    made.setEnabled(bool(handler))
    layout.addWidget(made)


def slow(made):
    time.sleep(1.5)
    write("slow")
    made.setText("Slow done")


def later(made):
    core.QTimer.singleShot(1000, lambda: (write("later"), made.setText("Later done")))


for label, handler in (("Save", lambda _made: write("clicked")), ("Slow", slow), ("Later", later), ("Off", None)):
    button(label, handler)
window.show()
(app.exec if hasattr(app, "exec") else app.exec_)()
