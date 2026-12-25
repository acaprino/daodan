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


def test_gui_imports_are_only_evidence_and_declared_gui_scripts_work_without_a_delegate(tmp_path, monkeypatch):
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

    # a delegate's record follows the imports it read
    setting = {"DAODAN_TASK_COMMANDS": '{"engine": "test"}'}
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: text)
    commands.ensure(manifest, premap_record=record, environment=setting, engine=Said(json.dumps(answer())))
    assert commands.state(manifest, premap_record=record, environment=setting) == "fresh"
    sign["line"] = 4
    stack_recognition._publish(manifest, stack)
    assert commands.state(manifest, premap_record=record, environment=setting) == "stale"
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
    monkeypatch.setenv("DAODAN_TASK_COMMANDS", '{"engine":"test","variant":"commands"}')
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


def test_assist_uses_module_commands_planner_by_default_when_an_engine_is_configured(tmp_path, monkeypatch):
    from daodan.core.delegated_tasks import module_commands, runnable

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

    class PlannerEngine:
        NAME = "planner"

        def __init__(self):
            self.prompts: list[str] = []

        def run(self, task, say=lambda *a, **kw: None, cancelled=lambda: False):
            self.prompts.append(task["prompt"])
            if task["schema"] == runnable.OUTPUT:
                return {"state": "done", "session": None, "cause": None, "text": json.dumps({"modules": []})}
            plan = [{"root": ".", "action": {"type": "start", "argv": ["python", "launcher.py"],
                                             "surface": "desktop", "port": None},
                     "source": {"declared_in": "README.md:1", "has": "python launcher.py"}}]
            return {"state": "done", "session": None, "cause": None,
                    "text": json.dumps({"plan": plan, "set_aside": [], "read": []})}

    engine = PlannerEngine()
    monkeypatch.setattr(delegated_tasks, "_masked", lambda text: text)
    monkeypatch.setattr(delegated_tasks, "engine_of", lambda _setting, _env=None: engine)
    monkeypatch.setenv("DAODAN_ENGINE", "codex")
    ran = script_discovery.assist(manifest)
    assert ran["state"] == "ran" and ran["version"] == module_commands.VERSION
    assert any('"gui_imports"' in prompt and "=== README.md ===" in prompt for prompt in engine.prompts)
    [start] = dynamic.offered(None, script_discovery.proposed(manifest, record))
    assert (start["argv"], start["surface"], start["grade"]) == (["python", "launcher.py"], "desktop", "proposto")
    assert not dynamic.preselected([start])


PORCU = {"pyproject.toml": '[project]\nname = "porcu"\nversion = "1"\n[project.scripts]\nporcu = "porcu.main:run"\n'
                           'tool = "tools.cli:run"\nquiet = "tools.cli:quiet"\nouter = "tools.cli:outer"\n'
                           'build = "tools.cli:build"\nterm = "tools.term:run"\npanel = "tools.cli:Panel"\n'
                           'mixed = "tools.mixed:run"\nlazy = "tools.lazy:run"\nnamed = "tools.named:run"\n'
                           '[project.gui-scripts]\nwin = "tools.mixed:run"\n'
                           '[project.optional-dependencies]\nTUI = ["Textual>=0.40"]\n[tool.poetry.scripts]\nother = { reference = "x", type = "file" }\n',
         "porcu/__init__.py": "from porcu import _state\n", "porcu/_state.py": "from porcu import _ui\n",
         "porcu/_ui.py": "from tkinter import (\n    ttk,\n)\n", "porcu/main.py": "def run():\n    pass\n",
         "tools/__init__.py": "", "tools/cli.py": "import json\ndef run():\n    import tkinter\n    from porcu import _ui\n"
                         "def quiet():\n    pass\ndef outer():\n    run()\n"
                         "class Panel:\n    def __init__(self):\n        import tkinter\n"
                         "def build():\n    Panel()\n",
         "tools/term.py": "import textual\nimport tkinter\ndef run():\n    pass\n",
         "tools/mixed.py": "import textual\ndef run():\n    import tkinter\n",
         "tools/lazy.py": "from tools.cli import build\ndef run():\n    pass\n",
         "tools/named.py": "from tools.term import run as go\ndef run():\n    pass\n"}


# The imports of PORCU as `link_calls`' Python graph holds them (the shape scip-python 0.6.8 gives, `code_graph.build`):
# file, line, the module named, its package (None for the project's), the definition holding it (None: the module).
LINKED = [("porcu/__init__.py", 1, "porcu", None, None), ("porcu/__init__.py", 1, "porcu._state", None, None),
          ("porcu/_state.py", 1, "porcu", None, None), ("porcu/_state.py", 1, "porcu._ui", None, None),
          ("porcu/_ui.py", 1, "tkinter", "python-stdlib", None), ("tools/cli.py", 1, "json", "python-stdlib", None),
          ("tools/cli.py", 3, "tkinter", "python-stdlib", "scip-python python python _ `tools.cli`/run()."),
          ("tools/cli.py", 4, "porcu._ui", None, "scip-python python python _ `tools.cli`/run()."),
          ("tools/cli.py", 11, "tkinter", "python-stdlib", "scip-python python python _ `tools.cli`/Panel#__init__()."),
          ("tools/term.py", 1, "textual", "textual", None), ("tools/term.py", 2, "tkinter", "python-stdlib", None),
          ("tools/mixed.py", 1, "textual", "textual", None),
          ("tools/mixed.py", 3, "tkinter", "python-stdlib", "scip-python python python _ `tools.mixed`/run().")]
CALLED = [("tools/cli.py", 8, "run"), ("tools/cli.py", 13, "Panel")]  # the calls it resolves: file, line, the callee
# the imports of a project name it resolves (no call): file, line, the module and the name defined there
NAMED = [("tools/lazy.py", 1, "tools.cli", "build"), ("tools/named.py", 1, "tools.term", "run")]


def _linked(manifest, imports):
    """The edge store `link_calls` writes beside `manifest`, holding `imports` (as `LINKED`)."""
    from daodan.core import edge_store
    from daodan.core.snapshot_store import open_snapshot
    edges = [{"reference_id": None, "file": file, "language": "python", "kind": "unknown", "caller": None, "l0": line,
              "c0": 0, "verdict": "external" if package else "project-value", "target_id": None,
              "symbol": f"scip-python python {package or 'python'} {'3.12' if package else '_'} `{module}`/__init__:",
              "resolver": "scip", "confidence": "confirmed", "payload": {"from": held or file, "chain": [], "detail": ""},
              **({"external": {"manager": "python", "package": package, "version": "3.12"}} if package else {})}
             for file, line, module, package, held in imports]
    with open_snapshot(manifest) as store:
        for file, line, callee in CALLED:
            [(reference, caller)] = store.connection.execute(
                "SELECT id,caller FROM sem_references WHERE file=? AND l0=? AND kind='call'", (file, line))
            [(target,)] = store.connection.execute("SELECT id FROM sem_declarations WHERE file=? AND name=?", (file, callee))
            edges.append({**edges[0], "reference_id": reference, "file": file, "kind": "call", "caller": caller,
                          "l0": line, "verdict": "project-callable", "target_id": target, "payload": {"chain": []},
                          "symbol": f"scip-python python python _ `tools.cli`/{callee}()."})
        for file, line, module, name in NAMED:
            defined = f"{module.replace('.', '/')}.py"
            [(target,)] = store.connection.execute("SELECT id FROM sem_declarations WHERE file=? AND name=?", (defined, name))
            edges.append({**edges[0], "file": file, "l0": line, "verdict": "project-callable", "target_id": target,
                          "symbol": f"scip-python python python _ `{module}`/{name}().",
                          "payload": {"from": file, "chain": [], "detail": ""}})
        binding = edge_store.store_binding(store, manifest, store.metadata.get("parser_fingerprint"),
                                           {"python": {"engine": "scip"}}, {})
    edge_store.write_edge_store(edge_store.default_edge_store(manifest), edges, binding)


def _porcu(tmp_path, linked=True):
    project = tmp_path / "project"
    for rel, text in PORCU.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    manifest = tmp_path / "scan" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    if linked:
        _linked(manifest, LINKED)
    record = premap.write(manifest, sources=(premap.python_build,))
    def signs(value, *places):
        return [{"sign": "source", "source": "stack-analyser", "path": path, "value": value, "line": line}
                for path, line in places]
    found = [{"id": "textual", "signs": signs("textual", ("tools/term.py", 1), ("tools/mixed.py", 1))},
             {"id": "tkinter", "signs": signs("tkinter", ("porcu/_ui.py", 1), ("tools/cli.py", 3), ("tools/cli.py", 11),
                                               ("tools/term.py", 2), ("tools/mixed.py", 3))}]
    stack_recognition._publish(manifest, {"schema": stack_recognition.SCHEMA, "found": found,
                                          "inventory_digest": record["binding"]["inventory_digest"]})
    return manifest, record


def test_a_start_whose_program_reaches_a_desktop_toolkit_is_on_the_desktop_with_its_chain(tmp_path):
    """Through what `link_calls`' Python graph says the start runs: the imports outside a definition, from the package
    the import runs first, and what its function holds, calls (a class's `__init__` too) and imports. A start whose
    function reaches no toolkit, though another function of its file imports one, or a function its file only
    imports, or one Poetry names by a table, stays as the pre-map wrote it, and so does every start without that graph.
    The surface is the toolkit's: of two at the same distance, the one Daodan runs; the line, the node's own import.
    An extra of the unit that installs the toolkit is named, for a start whose surface a file states too."""
    from daodan.core.script_discovery import launchers
    manifest, record = _porcu(tmp_path)
    starts = {start["runner"]: start for start in launchers.surfaces(manifest, record)["starts"]}
    assert starts["porcu"]["surface"] == "desktop"
    assert starts["porcu"]["reaches"] == {"chain": ["porcu/__init__.py", "porcu/_state.py", "porcu/_ui.py"],
                                          "tech": "tkinter", "import": "tkinter", "line": 1}
    tk = {"tech": "tkinter", "import": "tkinter", "line": 3}
    assert starts["tool"]["reaches"] == {"chain": ["tools/cli.py::run"], **tk}
    assert starts["outer"]["reaches"] == {"chain": ["tools/cli.py::outer", "tools/cli.py::run"], **tk}
    assert starts["build"]["reaches"] == {"chain": ["tools/cli.py::build", "tools/cli.py::Panel.__init__"],
                                          **tk, "line": 11}
    assert starts["panel"]["reaches"] == {"chain": ["tools/cli.py::Panel.__init__"], **tk, "line": 11}
    assert all("surface" not in starts[name] for name in ("quiet", "other", "lazy"))
    assert starts["named"]["reaches"]["chain"] == ["tools/named.py", "tools/term.py"]
    assert (starts["term"]["surface"], starts["term"]["reaches"]["line"]) == ("desktop", 2)
    assert (starts["mixed"]["surface"], starts["mixed"]["reaches"]["line"]) == ("desktop", 3)
    from daodan.core import stack_recognition as stack
    held = stack.recorded(manifest)
    stack._publish(manifest, {**held, "found": [one for one in held["found"] if one["id"] == "textual"]})
    alone = {start["runner"]: start for start in launchers.surfaces(manifest, record)["starts"] if start.get("surface")}
    assert {name: (start["surface"], start["reaches"]["tech"]) for name, start in alone.items() if name != "win"} == {
        name: ("tui", "textual") for name in ("term", "mixed", "named")}
    # the extra that installs the toolkit reached, by its distribution; a stated surface keeps its own, with no reach
    assert {name: start.get("extras") for name, start in alone.items()} == {
        name: ["tui"] for name in ("term", "mixed", "named", "win")}
    assert (alone["win"]["surface"], "reaches" in alone["win"]) == ("desktop", False)
    assert "reaches" not in json.dumps(record)  # the pre-map states only what its files declare
    unlinked, alone = _porcu(tmp_path / "alone", linked=False)
    assert launchers.surfaces(unlinked, alone) == alone


def test_a_surface_a_start_reaches_yields_to_the_ui_detector_s_targets_for_its_folder_and_a_stated_one_does_not(tmp_path):
    """The run and the plan's alternatives share the rule (`app.stated`): no-UI or another surface for the folder
    wins over a reach, a desktop target or no `ui.json` keeps it, a stated surface always holds."""
    from daodan.core.dynamic import app
    from daodan.core.pipeline import plan
    from daodan.core.script_discovery import launchers
    manifest, record = _porcu(tmp_path)
    found = launchers.surfaces(manifest, record)
    no_ui = {"state": "ran", "targets": [{"root": "elsewhere", "surface": "web"}]}
    web, desktop = ({"state": "ran", "targets": [{"root": ".", "surface": on}]} for on in ("web", "desktop"))
    [porcu] = [start for start in found["starts"] if start["runner"] == "porcu"]
    [offer] = [one for one in dynamic.offered(None, found) if one["argv"] == ["porcu"]]
    assert offer["reaches"] == porcu["reaches"]
    units = [{"id": "m", "name": "porcu", "paths": ["."], "technologies": ["tkinter"]}]
    planned = app.plan(found, picked=[offer], ui_record=no_ui, units=units)
    assert planned["no_ui"] == ["."] and "ui_execution_deferred:desktop" in {gap["kind"] for gap in planned["gaps"]}
    for ui, on in ((no_ui, None), (web, "web"), (desktop, "desktop"), (None, "desktop")):
        [shown] = [one for one in plan._alternatives(dynamic.offered(None, found), [], None, ui_record=ui)
                   if one["argv"] == ["porcu"]]
        assert shown["surface"] == on
        if on:
            [app_] = app.plan(found, picked=[offer], ui_record=ui)["apps"]
            assert app_["surface"] == on
    tui = {"state": "ran", "targets": [{"root": ".", "surface": "tui", "technology": "textual"}]}
    [deferred] = [gap for gap in app.plan(found, picked=[offer], ui_record=tui)["gaps"]
                  if gap["kind"] == "ui_execution_deferred:tui"]
    assert porcu["declared_in"] not in deferred["detail"]  # the detector's gap, not one the start states
    box = {"state": "ran", "output": {"commands": [{"kind": "starts", "root": ".", "argv": ["porcu"], "surface": "web",
                                                    "port": 8080}]}}
    [proposed] = [one for one in commands.merged(found, box)["starts"] if one.get("by") == "assistant"]
    assert "reaches" not in proposed and app.stated(proposed, app.ui_targets_by_root(desktop)) == "web"
    box["output"]["commands"][0].pop("surface")  # a port alone: the surface stays one found, which the detector holds over
    [proposed] = [one for one in commands.merged(found, box)["starts"] if one.get("by") == "assistant"]
    assert proposed["reaches"] == porcu["reaches"] and app.stated(proposed, app.ui_targets_by_root(web)) is None
    stated = {key: value for key, value in porcu.items() if key != "reaches"}  # a file or a person states it
    for ui in (no_ui, web):
        [app_] = app.plan({**found, "starts": [stated]}, picked=[offer], ui_record=ui)["apps"]
        assert app_["surface"] == "desktop" and app_.get("ui_status") != "no_ui"


def test_launchers_surfaces_handles_polyglot_starts_uncertain_reads_cross_file_calls_and_prefix_toolkits(tmp_path):
    """Polyglot starts outside python units do not crash; uncertain calls and non-call reads are not followed;
    cross-file calls import the callee's file and match dotted toolkit module prefixes."""
    from daodan.core import edge_store
    from daodan.core.script_discovery import launchers
    from daodan.core.snapshot_store import open_snapshot

    project = tmp_path / "project"
    files = {
        "pyproject.toml": (
            '[project]\nname = "poly"\nversion = "1"\n'
            '[project.scripts]\ngo = "a.main:run"\nunc = "a.main:unc"\ncb = "a.main:cb"\n'
            '[project.optional-dependencies]\nTUI = ["Textual>=0.40"]\n'
        ),
        "a/__init__.py": "",
        "a/main.py": "def run():\n    helper()\ndef unc():\n    helper()\ndef cb():\n    return helper\n",
        "b/__init__.py": "",
        "b/ui.py": "import textual.app\ndef helper():\n    pass\n",
    }
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    manifest = tmp_path / "scan" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        decls = {
            (file, name): ident
            for ident, file, name in store.connection.execute("SELECT id, file, name FROM sem_declarations")
        }
        refs = {
            (file, l0, kind): (ident, caller)
            for ident, file, l0, kind, caller in store.connection.execute(
                "SELECT id, file, l0, kind, caller FROM sem_references"
            )
        }
        ref_call, caller_run = refs[("a/main.py", 2, "call")]
        ref_unc, caller_unc = refs[("a/main.py", 4, "call")]
        ref_read, caller_cb = refs[("a/main.py", 6, "read")]
        edges = [
            {"reference_id": None, "file": "b/ui.py", "language": "python", "kind": "unknown", "caller": None,
             "l0": 1, "c0": 0, "verdict": "external", "target_id": None,
             "symbol": "scip-python python textual 0.50 `textual.app`/__init__:",
             "resolver": "scip", "confidence": "confirmed", "payload": {"from": "b/ui.py", "chain": [], "detail": ""},
             "external": {"manager": "python", "package": "textual", "version": "0.50"}},
            {"reference_id": ref_call, "file": "a/main.py", "language": "python", "kind": "call",
             "caller": caller_run, "l0": 2, "c0": 4, "verdict": "project-callable",
             "target_id": decls[("b/ui.py", "helper")], "symbol": "scip-python python python _ `b.ui`/helper().",
             "resolver": "scip", "confidence": "confirmed", "payload": {"chain": []}},
            {"reference_id": ref_unc, "file": "a/main.py", "language": "python", "kind": "call",
             "caller": caller_unc, "l0": 4, "c0": 4, "verdict": "project-callable",
             "target_id": decls[("b/ui.py", "helper")], "symbol": "scip-python python python _ `b.ui`/helper().",
             "resolver": "scip", "confidence": "uncertain", "payload": {"chain": []}},
            {"reference_id": ref_read, "file": "a/main.py", "language": "python", "kind": "read",
             "caller": caller_cb, "l0": 6, "c0": 11, "verdict": "project-callable",
             "target_id": decls[("b/ui.py", "helper")], "symbol": "scip-python python python _ `b.ui`/helper().",
             "resolver": "scip", "confidence": "confirmed", "payload": {"chain": []}},
        ]
        binding = edge_store.store_binding(store, manifest, store.metadata.get("parser_fingerprint"),
                                           {"python": {"engine": "scip"}}, {})
    edge_store.write_edge_store(edge_store.default_edge_store(manifest), edges, binding)
    record = premap.write(manifest, sources=(premap.python_build,))
    stack_recognition._publish(manifest, {
        "schema": stack_recognition.SCHEMA,
        "found": [{"id": "textual", "signs": [{"sign": "source", "source": "stack-analyser", "path": "b/ui.py",
                                               "value": "textual", "line": 1}]}],
        "inventory_digest": record["binding"]["inventory_digest"],
    })
    node_start = {"root": "web", "mode": "dev", "runner": "npm", "argv": ["npm", "run", "dev"],
                  "declared_in": "web/package.json#scripts.dev", "port": 3000, "needs_build": False}
    record = {**record, "starts": [*record["starts"], node_start]}
    starts = {start["runner"]: start for start in launchers.surfaces(manifest, record)["starts"]}
    assert starts["npm"] == node_start
    assert starts["go"]["surface"] == "tui" and starts["go"]["extras"] == ["tui"]
    assert starts["go"]["reaches"]["chain"] == ["a/main.py::run", "b/ui.py"]
    assert "surface" not in starts["unc"] and "surface" not in starts["cb"]
