"""Native and delegated discovery of Python desktop starts through the command planner."""
import json

from daodan.core import delegated_tasks, dynamic, premap, script_discovery, stack_recognition
from daodan.core.delegated_tasks import commands
from test_boxes import Said, answer, command
from test_codebase_map_premap import build


def test_python_gui_scripts_from_static_stack_evidence_are_offered_without_a_model(tmp_path):

    marker = tmp_path / "ran"
    files = {
        "main.py": (f"from pathlib import Path\nPath({str(marker)!r}).touch()\nimport tkinter as tk\n"
                    "def show():\n    tk.Tk().mainloop()\nif __name__ == '__main__':\n    show()\n"),
        "qt/viewer.py": "from PyQt6.QtWidgets import QApplication as App\napp = App([])\napp.exec()\n",
        "subclass/main.py": "from tkinter import Tk\nclass Window(Tk):\n    pass\nWindow().mainloop()\n",
        "pkg/panel.py": "from .theme import theme\nfrom tkinter import Tk\nTk().mainloop()\n",
        "cli/main.py": "import tkinter as tk\ndef unused():\n    tk.Tk()\nprint('CLI')\n",
        "web/main.py": "from streamlit import title\ntitle('Shop')\n",
        "declared/main.py": "import tkinter as tk\ntk.Tk().mainloop()\n",
        "declared/pyproject.toml": '[project.gui-scripts]\nwindow = "viewer:run"\n',
    }
    sources = (premap.python_build,)
    _, manifest, before = build(tmp_path, "python_nested", sources=sources, extra=files)
    entries = [("tkinter", "tkinter", ["main.py", "cli/main.py", "declared/main.py", "subclass/main.py", "pkg/panel.py"]),
               ("pyqt", "PyQt6", ["qt/viewer.py"]), ("streamlit", "streamlit", ["web/main.py"])]
    found = [{"id": ident, "signs": [{"sign": "source", "source": "stack-analyser", "path": path, "value": name}
                                      for path in paths]} for ident, name, paths in entries]
    stack_recognition.path(manifest).write_text(json.dumps({
        "schema": stack_recognition.SCHEMA, "inventory_digest": before["binding"]["inventory_digest"], "found": found,
    }), encoding="utf-8")
    assert premap.state(manifest, sources=sources)["state"] == "fresh"
    assert [s["argv"] for s in before["starts"]] == [["window"]]
    result = commands.ensure(manifest, premap_record=before, environment={})
    assert result["state"] == "stub"
    record = script_discovery.proposed(manifest, before)
    offered = dynamic.offered(None, record)
    assert [(s["root"], s["argv"], s["surface"], s["declared_in"]) for s in offered if s.get("grade") == "proposto"] == [
        (".", ["python", "main.py"], "desktop", "main.py#L5"),
        ("qt", ["python", "viewer.py"], "desktop", "qt/viewer.py#L2"),
        ("subclass", ["python", "main.py"], "desktop", "subclass/main.py#L4"),
    ]
    assert [s["argv"] for s in dynamic.preselected(offered)] == [["window"]]
    assert premap.state(manifest, sources=sources)["state"] == "fresh"
    assert all(s["proposed_by"] == "script_discovery" for s in offered if s.get("grade") == "proposto")
    assert not marker.exists()

    stack_recognition.path(manifest).write_text(json.dumps({
        "schema": stack_recognition.SCHEMA, "inventory_digest": "another snapshot", "found": found,
    }), encoding="utf-8")
    assert commands.state(manifest, premap_record=before, environment={}) == "stale"
    assert script_discovery.proposed(manifest, before)["starts"] == before["starts"]


def test_delegated_tool_reads_a_gui_source_and_supplies_an_alternative_launch(tmp_path, monkeypatch):
    script = "from tkinter import Tk\ndef run():\n    Tk().mainloop()\n"
    _, manifest, record = build(tmp_path, "python_nested", sources=(premap.python_build,), extra={
        "viewer.py": script, "launcher.py": "from viewer import run\nrun()\n",
        "README.md": "Run the desktop viewer with python launcher.py\n",
    })
    stack_recognition.path(manifest).write_text(json.dumps({
        "schema": stack_recognition.SCHEMA, "inventory_digest": record["binding"]["inventory_digest"],
        "found": [{"id": "tkinter", "signs": [{"sign": "source", "source": "stack-analyser",
                                               "path": "viewer.py", "value": "tkinter"}]}],
    }), encoding="utf-8")
    assert not script_discovery.proposed(manifest, record).get("starts")
    launch = command(argv=["python", "launcher.py"], declared_in="README.md:1", has="python launcher.py",
                     runner="python", surface="desktop", port=None)
    engine = Said(json.dumps(answer(launch)))
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: text)
    monkeypatch.setattr(delegated_tasks, "engine_of", lambda _setting, _env: engine)
    monkeypatch.setenv("DAODAN_TASK_COMMANDS", '{"engine":"test"}')
    assert script_discovery.assist(manifest)["state"] == "ran"
    assert any("=== viewer.py ===" in call["prompt"] for call in engine.tasks)
    [start] = dynamic.offered(None, script_discovery.proposed(manifest, record))
    assert (start["argv"], start["surface"], start["grade"]) == (["python", "launcher.py"], "desktop", "proposto")
    assert not dynamic.preselected([start])
