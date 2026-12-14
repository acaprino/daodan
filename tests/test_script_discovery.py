"""Declared and delegated Python desktop starts through the command planner."""
import json

from daodan.core import delegated_tasks, dynamic, premap, script_discovery, snapshot, stack_recognition
from daodan.core.delegated_tasks import commands
from test_boxes import Said, answer, command
from test_codebase_map_premap import build


def test_commands_reviews_native_gui_starts_before_offering_corrections_and_additions(tmp_path, monkeypatch):
    project = tmp_path / "project"
    project.mkdir()
    (project / "pyproject.toml").write_text(
        '[project.gui-scripts]\nviewer = "gui:view"\neditor = "gui:edit"\n', encoding="utf-8")
    (project / "README.md").write_text("For editing, run editor --edit\nFor inspection, run viewer --inspect\n",
                                      encoding="utf-8")
    manifest = tmp_path / "scan" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    native = premap.write(manifest, sources=(premap.python_build,))
    confirmed = command(status="confirmed", argv=["viewer"], surface="desktop", port=None,
                        declared_in="pyproject.toml:2", has='viewer = "gui:view"')
    corrected = command(status="corrected", argv=["editor", "--edit"], surface="desktop", port=None,
                        declared_in="README.md:1", has="editor --edit")
    added = command(status="added", argv=["viewer", "--inspect"], surface="desktop", port=None,
                    declared_in="README.md:2", has="viewer --inspect")
    engine = Said(json.dumps(answer(confirmed, corrected, added)))
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: text)
    reviewed = commands.ensure(manifest, engine=engine, environment={})

    found = [json.loads(line.removeprefix("FOUND starts: ")) for task in engine.tasks
             for line in task["prompt"].splitlines() if line.startswith("FOUND starts: ")]
    assert {tuple(row["argv"]) for row in found} == {("editor",), ("viewer",)}
    assert [(row["status"], row["argv"]) for row in reviewed["output"]["commands"]] == [
        ("confirmed", ["viewer"]), ("corrected", ["editor", "--edit"]), ("added", ["viewer", "--inspect"])]
    starts = script_discovery.proposed(manifest, native)["starts"]
    assert starts[:2] == native["starts"]
    assert [row["argv"] for row in starts[2:]] == [["editor", "--edit"], ["viewer", "--inspect"]]
    assert all(row["proposed_by"] == commands.PROPOSED_BY and row["grade"] == "proposto" for row in starts[2:])


def test_gui_imports_are_only_evidence_and_declared_gui_scripts_work_without_a_delegate(tmp_path):
    marker = tmp_path / "ran"
    files = {
        "main.py": (f"from pathlib import Path\nPath({str(marker)!r}).touch()\nimport tkinter as tk\n"
                    "tk.Tk().mainloop()\n"),
        "web/main.py": "from streamlit import title\ntitle('Shop')\n",
        "declared/pyproject.toml": '[project.gui-scripts]\nwindow = "viewer:run"\n',
    }
    sources = (premap.python_build,)
    _, manifest, record = build(tmp_path, "python_nested", sources=sources, extra=files)
    sign = {"sign": "source", "source": "stack-analyser", "path": "main.py", "value": "tkinter", "line": 3}
    stack = {"schema": stack_recognition.SCHEMA, "inventory_digest": record["binding"]["inventory_digest"],
             "found": [{"id": "tkinter", "signs": [sign]},
                       {"id": "streamlit", "signs": [{**sign, "path": "web/main.py", "value": "streamlit"}]}]}
    stack_recognition._publish(manifest, stack)
    task = commands.given(manifest, premap_record=record)
    assert task["gui_imports"] == {"main.py": [{"tech": "tkinter", "import": "tkinter", "line": 3}]}
    assert [s["argv"] for s in task["found"]["starts"]] == [["window"]]
    assert commands.ensure(manifest, premap_record=record, environment={})["state"] == "stub"
    offered = dynamic.offered(None, script_discovery.proposed(manifest, record))
    assert [(s["argv"], s["surface"]) for s in offered] == [(["window"], "desktop")]
    assert dynamic.preselected(offered) == offered and not marker.exists()

    sign["line"] = 4
    stack_recognition._publish(manifest, stack)
    assert commands.state(manifest, premap_record=record, environment={}) == "stale"
    stack_recognition._publish(manifest, {**stack, "inventory_digest": "another snapshot"})
    assert "gui_imports" not in commands.given(manifest, premap_record=record)
    assert premap.state(manifest, sources=sources)["state"] == "fresh"


def test_delegated_tool_reads_a_gui_source_and_supplies_an_alternative_launch(tmp_path, monkeypatch):
    script = "from tkinter import Tk\ndef run():\n    Tk().mainloop()\n"
    _, manifest, record = build(tmp_path, "python_nested", sources=(premap.python_build,), extra={
        "viewer.py": script, "launcher.py": "from viewer import run\nrun()\n",
        "README.md": "Run the desktop viewer with python launcher.py\n",
    })
    stack_recognition._publish(manifest, {
        "schema": stack_recognition.SCHEMA, "inventory_digest": record["binding"]["inventory_digest"],
        "found": [{"id": "tkinter", "signs": [{"sign": "source", "source": "stack-analyser",
                                               "path": "viewer.py", "value": "tkinter", "line": 1}]}],
    })
    assert not script_discovery.proposed(manifest, record).get("starts")
    launch = command(argv=["python", "launcher.py"], declared_in="README.md:1", has="python launcher.py",
                     runner="python", surface="desktop", port=None)
    engine = Said(json.dumps(answer(launch)))
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: text)
    monkeypatch.setattr(delegated_tasks, "engine_of", lambda _setting, _env: engine)
    monkeypatch.setenv("DAODAN_TASK_COMMANDS", '{"engine":"test"}')
    assert script_discovery.assist(manifest)["state"] == "ran"
    assert any(all(fragment in call["prompt"] for fragment in (
        'GUI_IMPORT: {"path":"viewer.py","tech":"tkinter","import":"tkinter","line":1}',
        "=== viewer.py ===", "=== launcher.py ===", "=== README.md ===")) for call in engine.tasks)
    [start] = dynamic.offered(None, script_discovery.proposed(manifest, record))
    assert (start["argv"], start["surface"], start["grade"]) == (["python", "launcher.py"], "desktop", "proposto")
    assert not dynamic.preselected([start])

    # The same source evidence can support a delegate returning no start.
    engine.text = json.dumps(answer(gaps=[{"kind": "starts", "why": "No supported launcher."}]))
    result = commands.ensure(manifest, premap_record=record, engine=engine)
    assert result["state"] == "ran" and not result["output"]["commands"]
    assert not script_discovery.proposed(manifest, record).get("starts")


PORCU = {"pyproject.toml": '[project]\nname = "porcu"\nversion = "1"\n[project.scripts]\nporcu = "porcu.main:run"\n'
                           'tool = "tools.cli:run"\n[tool.poetry.scripts]\nother = { reference = "x", type = "file" }\n',
         "porcu/__init__.py": "from porcu import _state\n", "porcu/_state.py": "from porcu import _ui\n",
         "porcu/_ui.py": "import tkinter\n", "porcu/main.py": "def run():\n    pass\n",
         "tools/__init__.py": "", "tools/cli.py": "import json\ndef run():\n    import tkinter\n"}


def _porcu(tmp_path, read=True):
    from daodan.core import file_inventory
    project = tmp_path / "project"
    for rel, text in PORCU.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    manifest = tmp_path / "scan" / "manifest.sqlite"
    (snapshot.read_project if read else file_inventory.write)(project, manifest)
    record = premap.write(manifest, sources=(premap.python_build,))
    signs = [{"sign": "source", "source": "stack-analyser", "path": path, "value": "tkinter", "line": line}
             for path, line in (("porcu/_ui.py", 1), ("tools/cli.py", 3))]
    stack_recognition._publish(manifest, {"schema": stack_recognition.SCHEMA, "found": [{"id": "tkinter", "signs": signs}],
                                          "inventory_digest": record["binding"]["inventory_digest"]})
    return manifest, record


def test_a_start_whose_program_reaches_a_desktop_toolkit_is_on_the_desktop_with_its_chain(tmp_path):
    """Through the snapshot's imports at module scope, from the package the import runs first; a start whose toolkit
    is imported inside a function, or one Poetry names by a table, stays as the pre-map wrote it, and so does every
    start before the files are read."""
    from daodan.core.script_discovery import launchers
    manifest, record = _porcu(tmp_path)
    starts = {start["runner"]: start for start in launchers.desktop(manifest, record)["starts"]}
    assert starts["porcu"]["surface"] == "desktop"
    assert starts["porcu"]["reaches"] == {"chain": ["porcu/__init__.py", "porcu/_state.py", "porcu/_ui.py"],
                                          "tech": "tkinter", "import": "tkinter", "line": 1}
    assert "surface" not in starts["tool"] and "surface" not in starts["other"]
    assert "reaches" not in json.dumps(record)  # the pre-map states only what its files declare
    unread, inventory = _porcu(tmp_path / "inventory", read=False)
    assert launchers.desktop(unread, inventory) == inventory


def test_a_surface_a_start_reaches_yields_to_the_ui_detector_s_no_ui_and_a_stated_one_does_not(tmp_path):
    from daodan.core.dynamic import app
    from daodan.core.script_discovery import launchers
    manifest, record = _porcu(tmp_path)
    found = launchers.desktop(manifest, record)
    no_ui = {"state": "ran", "targets": [{"root": "elsewhere", "surface": "web"}]}
    [porcu] = [start for start in found["starts"] if start["runner"] == "porcu"]
    [offer] = [one for one in dynamic.offered(None, found) if one["argv"] == ["porcu"]]
    assert app.plan(found, picked=[offer], ui_record=no_ui)["no_ui"] == ["."]
    stated = {key: value for key, value in porcu.items() if key != "reaches"}  # a file or a person states it
    [app_] = app.plan({**found, "starts": [stated]}, picked=[offer], ui_record=no_ui)["apps"]
    assert app_["surface"] == "desktop" and app_.get("ui_status") != "no_ui"
