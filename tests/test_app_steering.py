"""Unit tests for pipeline steering notes in `daodan.core.app.App`."""
from __future__ import annotations

from pathlib import Path
import pytest

from daodan.core.app import App


class _FakeService:
    def __init__(self, running_step: str | None) -> None:
        self.running_step = running_step

    def status(self, _run_id: str, *, delivery=True) -> dict:
        steps = [
            {"id": "list_files", "state": "done"},
            {"id": "link_calls", "state": "running" if self.running_step == "link_calls" else "pending"},
            {"id": "assemble_graph", "state": "running" if self.running_step == "assemble_graph" else "pending"},
        ]
        return {"plan": {"steps": steps}, "progress": None, "engine": {"state": "running" if self.running_step else "fresh"}}


def test_steering_queue_remove_interrupt_and_advance(tmp_path: Path) -> None:
    app = App(tmp_path)
    service = _FakeService("link_calls")
    app.service = service
    app.context = {"run_id": "r1"}

    # First read registers current running step (`link_calls`).
    initial = app.state({})
    assert initial["steering"] == {"queue": [], "applied": {}}

    # Queue two notes, then remove the first one.
    s1 = app.steering({"action": "queue", "text": "  salta test lenti  "})
    s2 = app.steering({"action": "queue", "text": "controlla auth"})
    assert [n["text"] for n in s2["steering"]["queue"]] == ["salta test lenti", "controlla auth"]
    first_id = s1["steering"]["queue"][0]["id"]
    s3 = app.steering({"action": "remove", "id": first_id})
    assert [n["text"] for n in s3["steering"]["queue"]] == ["controlla auth"]

    # Interrupt applies a note directly to the running step.
    s4 = app.steering({"action": "interrupt", "text": "ignora vendor"})
    assert [n["text"] for n in s4["steering"]["applied"]["link_calls"]] == ["ignora vendor"]

    # When the pipeline advances to the next step, queued notes transfer to it.
    service.running_step = "assemble_graph"
    s5 = app.state({})
    assert s5["steering"]["queue"] == []
    assert [n["text"] for n in s5["steering"]["applied"]["assemble_graph"]] == ["controlla auth"]


def test_steering_validation_errors(tmp_path: Path) -> None:
    app = App(tmp_path)
    with pytest.raises(ValueError):
        app.steering({"action": "unknown"})
    with pytest.raises(ValueError):
        app.steering({"action": "queue", "text": "   "})
    with pytest.raises(ValueError):
        app.steering({"action": "queue", "text": "x" * 2001})
    with pytest.raises(ValueError):
        app.steering({"action": "remove", "id": ""})
