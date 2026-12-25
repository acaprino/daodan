"""The counts of `modal_measure.py` on a hand-made `observed-controls.json`, without Modal.

    python -m pytest benchmarks/ui-flows-auth/test_measure.py -q
"""
from __future__ import annotations

import importlib.util
import threading
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("ui_flows_auth_measure", Path(__file__).with_name("modal_measure.py"))
measure = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(measure)

OBSERVED = {"apps": [{"root": ".", "pages": [
    {"url": "http://localhost:5173/", "controls": [
        {"role": "link", "name": "Sign in", "state": "pressed", "navigated": "http://localhost:5173/login"},
        {"role": "button", "name": "Menu", "state": "pressed", "handler_id": "s1", "revealed": [
            {"role": "menuitem", "name": "Settings", "state": "pressed", "navigated": "http://localhost:5173/settings",
             "handler_id": "s2"},
            {"role": "menuitem", "name": "Help", "state": "failed", "reason": "not_found_again"},
        ]},
        {"role": "button", "name": "Theme", "state": "pressed", "handler": {"name": "toggle"}},
        {"role": "textbox", "name": "Search", "state": "skipped", "reason": "needs_value"},
    ]},
    {"url": "http://localhost:5173/login", "login": {"kind": "form", "marked": True}, "controls": [
        {"role": "button", "name": "Log in", "state": "pressed"},
    ]},
    {"url": "http://localhost:5173/admin", "redirected": "http://localhost:5173/login", "controls": []},
]}]}


def test_presses_count_each_pressed_control_once_with_the_revealed():
    assert measure.presses(OBSERVED) == {"pressed": 5, "navigated": 2, "handler_id": 2, "both": 1, "neither": 2}


def test_screens_count_the_pages_reached_as_themselves():
    assert measure.screens(OBSERVED) == {"reached": 2, "with_login": 1}


def test_arrivals_keep_controls_out_of_press_counts_and_new_visits():
    arrival = {"url": "/", "login": False, "controls": [{"role": "link", "name": "History", "occurrence": 0}],
               "omitted": 2}
    action = {"state": "pressed", "arrival": arrival}
    page = {"url": "/", "login": {"kind": "form"}, "controls": [
        {"state": "pressed", "revealed": [action, {**action, "arrival": {**arrival, "login": True}}]}]}
    [row] = measure.per_app({"apps": [{"pages": [page]}]})
    assert row["screens"] == {"reached": 1, "with_login": 1}
    assert row["presses"]["pressed"] == 3
    assert row["arrivals"] == {"observed": 2, "with_login": 1, "controls": 2, "omitted": 4}


def test_the_questions_of_an_analysis_in_another_thread_are_answered_once(tmp_path, monkeypatch):
    from daodan.core import egress
    monkeypatch.setenv("DAODAN_SHARED_DIR", str(tmp_path))
    project, asked, opened, done, seen = "/work/project", [], threading.Event(), threading.Event(), {}
    ask = {"tool": "app", "address": None, "declared_in": []}
    rows = [{**ask, "host": "registry-1.docker.io", "port": 443, "network": False},
            {**ask, "host": "registry-1.docker.io", "port": 80, "network": False},
            {**ask, "host": "printer.home", "port": 443, "network": True}]

    def analysed():
        with egress.analysis(project):
            egress._write(egress.PENDING_FILE, {egress._key(project): rows})
            opened.set()
            done.wait(10)
            seen.update({host: egress.decide(host, project, egress.EMPTY, egress.session(project))
                         for host in ("registry-1.docker.io", "printer.home", "other.example")}, left=egress.pending(project))

    running = threading.Thread(target=analysed)
    running.start()
    assert opened.wait(10)
    measure.answer_waiting(project, asked)
    done.set()
    running.join()
    assert seen == {"registry-1.docker.io": "allow", "printer.home": "deny", "other.example": "ask", "left": []}
    assert [(row["host"], row["port"], row["reply"]) for row in asked] == [
        ("registry-1.docker.io", 443, "once"), ("registry-1.docker.io", 80, "once"), ("printer.home", 443, "no")]


def test_no_exploration_counts_nothing():
    assert measure.presses({"apps": []})["pressed"] == 0
    assert measure.screens({}) == {"reached": 0, "with_login": 0}


def test_a_project_counts_as_its_most_pressed_app():
    side = {"root": "mail", "pages": [{"url": "http://localhost:3000/", "controls": [
        {"role": "link", "name": "Next", "state": "pressed"}]}]}
    rows = measure.per_app({"apps": [side, *OBSERVED["apps"]]})
    assert [row["root"] for row in rows] == [".", "mail"]
    assert rows[0]["presses"] == measure.presses(OBSERVED) and rows[0]["screens"] == measure.screens(OBSERVED)
    assert [row["root"] for row in measure.per_app({"apps": [side, *OBSERVED["apps"]]}, "mail")] == ["mail", "."]
    assert measure.per_app({}) == []


def test_the_evidence_is_the_end_of_each_log_and_the_flags_of_each_phase(tmp_path):
    out = tmp_path / "dynamic" / "out"
    out.mkdir(parents=True)
    (out / "app-0.log").write_text("x" * (measure.EVIDENCE + 5) + "EACCES", encoding="utf-8")
    (tmp_path / "dynamic" / "build-1.log").write_text("built", encoding="utf-8")
    (tmp_path / "dynamic" / "container-runs.jsonl").write_text(
        '{"phase": "execute", "flags": ["--cap-drop", "ALL"], "exit_code": 0}\n', encoding="utf-8")
    found = measure.evidence(tmp_path)
    assert found["phases"] == [{"phase": "execute", "flags": ["--cap-drop", "ALL"], "exit": 0}]
    assert found["logs"]["dynamic/build-1.log"] == "built"
    assert len(found["logs"]["dynamic/out/app-0.log"]) == measure.EVIDENCE
    assert found["logs"]["dynamic/out/app-0.log"].endswith("EACCES")
