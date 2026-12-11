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
    path = stack_recognition.path(manifest)
    path.write_text(json.dumps(stack), encoding="utf-8")
    task = commands.given(manifest, premap_record=record)
    assert task["gui_imports"] == {"main.py": [{"tech": "tkinter", "import": "tkinter", "line": 3}]}
    assert [s["argv"] for s in task["found"]["starts"]] == [["window"]]
    assert commands.ensure(manifest, premap_record=record, environment={})["state"] == "stub"
    offered = dynamic.offered(None, script_discovery.proposed(manifest, record))
    assert [(s["argv"], s["surface"]) for s in offered] == [(["window"], "desktop")]
    assert dynamic.preselected(offered) == offered and not marker.exists()

    sign["line"] = 4
    path.write_text(json.dumps(stack), encoding="utf-8")
    assert commands.state(manifest, premap_record=record, environment={}) == "stale"
    path.write_text(json.dumps({**stack, "inventory_digest": "another snapshot"}), encoding="utf-8")
    assert "gui_imports" not in commands.given(manifest, premap_record=record)
    assert premap.state(manifest, sources=sources)["state"] == "fresh"


def test_delegated_tool_reads_a_gui_source_and_supplies_an_alternative_launch(tmp_path, monkeypatch):
    script = "from tkinter import Tk\ndef run():\n    Tk().mainloop()\n"
    _, manifest, record = build(tmp_path, "python_nested", sources=(premap.python_build,), extra={
        "viewer.py": script, "launcher.py": "from viewer import run\nrun()\n",
        "README.md": "Run the desktop viewer with python launcher.py\n",
    })
    stack_recognition.path(manifest).write_text(json.dumps({
        "schema": stack_recognition.SCHEMA, "inventory_digest": record["binding"]["inventory_digest"],
        "found": [{"id": "tkinter", "signs": [{"sign": "source", "source": "stack-analyser",
                                               "path": "viewer.py", "value": "tkinter", "line": 1}]}],
    }), encoding="utf-8")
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
