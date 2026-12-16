"""Two sides of the comparison, using a local snapshot with stand-in SCIP rows. The app must never run."""
import json
from pathlib import Path

import pytest

from daodan.core import edge_store, entries, flows, observed_entries, pipeline, snapshot, stack_recognition
from daodan.core.semantic_store import _unpack
from daodan.core.snapshot_store import inventory_digest, open_snapshot

import window_handlers


def linked(tmp_path: Path) -> Path:
    project = tmp_path / "app"
    project.mkdir()
    (project / "ui.py").write_text(f"""open({str(tmp_path / 'ran')!r}, "w")
def save(): close()
def close(): pass
class Form:
    def update(self): pass
    def setup(self):
        ui.Button(
            command=self.update)
        widget.bind("event", save)
        widget.connect(self.update)
        ui.Button(command=lambda: save())
        ui.Button(command=partial(save))
        ui.Button(command=save())
        other.Button(command=close)
        ui.Button(command=close)
        ui.Button(command=Form)
@ui.slot()
def decorated(): pass
""", encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    with open_snapshot(manifest) as store:
        stack_recognition._publish(manifest, {"schema": stack_recognition.SCHEMA, "inventory_digest": inventory_digest(store),
            "found": [{"id": "tkinter", "signs": [{"sign": "source", "source": "stack-analyser",
                                                   "path": "ui.py", "value": "tkinter", "line": 1}]}]})
        engine = "scip-python@0.6.8"
        binding = edge_store.store_binding(store, manifest, store.metadata["parser_fingerprint"],
                                           {"python": {"engine": engine}}, {})
        ids = dict(store.connection.execute("SELECT name,id FROM sem_declarations WHERE kind IN ('function','class')"))
        edges = []
        for ref, caller, kind, line, col, blob in store.connection.execute(
                "SELECT id,caller,kind,l0,c0,payload FROM sem_references"):
            name = _unpack(blob)["parts"][-1]
            target = ids.get(name)
            if name == "close" and line == 15:
                continue  # lexical only
            module = "functools" if name == "partial" else "other" if line == 14 else "tkinter"
            edges.append({"reference_id": ref, "caller": caller, "kind": kind, "file": "ui.py", "l0": line, "c0": col,
                          "language": "python", "resolver": engine, "confidence": "confirmed", "payload": {},
                          "verdict": "project-callable" if target else "external", "target_id": target,
                          "symbol": f"scip-python python python-stdlib 3.12 {module}/{name}()."})
    edge_store.write_edge_store(edge_store.default_edge_store(manifest), edges, binding)
    return manifest


def test_direct_arguments_and_uncertain_shapes(tmp_path):
    found = window_handlers.measure(linked(tmp_path))
    assert {row["symbol"] for row in found["sites"]} == {"ui.py::save", "ui.py::Form.update", "ui.py::function@11:26"}
    assert len(found["sites"]) == 4  # the lambda is a site by its own declaration, and still a counted form
    assert found["doubt"] == {"lambda": 1, "partial": 1, "decorator": 1, "string": 1}
    assert not (tmp_path / "ran").exists()


def test_review_reads_the_exact_call_without_running_the_project(tmp_path):
    manifest = linked(tmp_path)
    sites = window_handlers.measure(manifest)["sites"]
    reviewed = window_handlers.review_sites(manifest, sites)
    assert dict(zip((site["site"] for site in sites), reviewed, strict=True)) == {
        "ui.py:7": ["ui.Button", "self.update", None],
        "ui.py:9": ["widget.bind", "save", "event"],
        "ui.py:10": ["widget.connect", "self.update", None],
        "ui.py:11": ["ui.Button", "lambda: save()", None],
    }
    with pytest.raises(ValueError, match="argument"):
        window_handlers.review_sites(manifest, [{**sites[0], "argument": "other"}])
    assert not (tmp_path / "ran").exists()


def test_review_disambiguates_nested_calls_with_the_recorded_symbol(tmp_path):
    root = tmp_path / "source"
    root.mkdir()
    (root / "form.py").write_text("form.widget(index).clicked.connect(save)\n", encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(root, manifest)
    site = {"site": "form.py:1", "column": 0, "argument": 0,
            "callee": "scip-python python PyQt6 6.12.1 `PyQt6.QtCore`/pyqtBoundSignal#connect()."}
    assert window_handlers.review_sites(manifest, [site]) == [["form.widget(index).clicked.connect", "save", None]]


def test_step_six_uses_the_measured_rule_without_assigning_a_control_name(tmp_path):
    manifest = linked(tmp_path)
    graph = window_handlers.measure(manifest)
    context = pipeline.Context(manifest, pipeline.events.Bus(), fast_scan=True)
    pipeline.FindEntryPoints.run(context)
    saved = manifest.with_name("entry-candidates.json")
    rows = json.loads(saved.read_text(encoding="utf-8"))["candidates"]
    desktop = [row for row in rows if row["shape"].startswith("desktop:")]
    expected = {(site["site"], site["symbol"]) for site in graph["sites"]}
    assert {(row["site"], row["symbol"]) for row in desktop} == expected
    assert all(row["kind"] == observed_entries.KIND and "label" not in row for row in desktop)
    assert pipeline.FindEntryPoints.fresh(context) is not None
    assert not entries.shape_questions(desktop)
    links = flows.link_facts(manifest, [])
    linked_rows = links["entries"]
    written = "ui.py::function@11:26"  # the lambda: started where it is written, and what it calls is its own
    assert {(edge["from"], edge["type"], edge["to"]) for edge in links["edges"] if written in (edge["from"], edge["to"])} == {
        ("ui.py::Form.setup", "attiva", written), (written, "chiama", "ui.py::save")}
    assert {(row["site"], row["symbol"]) for row in linked_rows} == expected
    assert all(row["source"] == "registro" and row["handler_confidence"] == "inferred"
               and "label" not in row for row in linked_rows)
    control = {"state": "pressed", "name": "Save", "role": "button",
               "joined": [{"caller": "ui.py::save", "callee": "ui.py::close"}]}
    [pressed] = observed_entries.candidates([{"pages": [{"url": "window:/", "controls": [control]}]}], rows, {"ui.py"})
    assert pressed["label"] == "Save" and "handler" not in pressed
    saved.unlink()
    assert pipeline.FindEntryPoints.fresh(context) is None
    pipeline.FindEntryPoints.run(context)
    assert saved.is_file()
    stack_recognition.path(manifest).write_text("{}", encoding="utf-8")
    assert not any(row["shape"].startswith("desktop:") for row in entries.cached_syntax(manifest))
    assert not (tmp_path / "ran").exists()


def test_routes_still_run_without_the_optional_graph(tmp_path):
    manifest = linked(tmp_path)
    edge_store.default_edge_store(manifest).unlink()
    context = pipeline.Context(manifest, pipeline.events.Bus(), fast_scan=True)
    result = pipeline.FindEntryPoints.run(context)
    assert Path(result["entry_points"]).is_file()
    assert pipeline.FindEntryPoints.fresh(context) == result
    assert not any(row["shape"].startswith("desktop:") for row in entries.cached_syntax(manifest))
    assert not (tmp_path / "ran").exists()


def test_press_matches_the_caller_by_id_and_rejects_an_injected_join(tmp_path):
    manifest = linked(tmp_path)
    graph = window_handlers.measure(manifest)
    save = next(row["id"] for row in graph["sites"] if row["symbol"] == "ui.py::save")
    site = {"file": "ui.py", "line": 1, "column": 12, "role": "call", "name": "close", "callees": [
        {"kind": "project", "type": "function", "file": "ui.py", "line": 2, "column": 0, "name": "close"}]}
    control = {"role": "button", "name": "OK", "state": "pressed", "server_sites": [site]}
    for number, item in enumerate([control, {**control, "joined": [{"caller": save}]}]):
        data = {"pages": [{"url": "window:/", "controls": [item]}]}
        (tmp_path / f"explore-{number}.json").write_text(json.dumps(data), encoding="utf-8")
    [pressed] = window_handlers.presses(tmp_path, manifest)
    assert pressed["recorded"] and save in pressed["joined"]
    assert not (tmp_path / "ran").exists()
