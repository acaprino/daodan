"""Two sides of the comparison, using a local snapshot with stand-in SCIP rows. The app must never run."""
from pathlib import Path

from daodan.core import edge_store, snapshot, stack_recognition
from daodan.core.snapshot_store import inventory_digest, open_snapshot

import window_handlers


def linked(tmp_path: Path) -> Path:
    project = tmp_path / "app"
    project.mkdir()
    (project / "ui.py").write_text(f"""open({str(tmp_path / 'ran')!r}, "w")
def save(): pass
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
            from daodan.core.semantic_store import _unpack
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
    assert {row["symbol"] for row in found["sites"]} == {"ui.py::save", "ui.py::Form.update"}
    assert len(found["sites"]) == 3
    assert found["doubt"] == {"lambda": 1, "partial": 1, "decorator": 1, "string": 1}
    assert not (tmp_path / "ran").exists()
