"""A Qt window with a text field and the button «Save»: qt.py BINDING EFFECT_FILE (PyQt5, PyQt6, PySide6)."""
import importlib
import sys

widgets = importlib.import_module(f"{sys.argv[1]}.QtWidgets")
app = widgets.QApplication([])
window = widgets.QWidget()
window.setWindowTitle("Spike Qt")
button = widgets.QPushButton("Save")
button.clicked.connect(lambda: open(sys.argv[2], "w").write("clicked"))
layout = widgets.QVBoxLayout(window)
layout.addWidget(widgets.QLineEdit())
layout.addWidget(button)
window.show()
(app.exec if hasattr(app, "exec") else app.exec_)()
