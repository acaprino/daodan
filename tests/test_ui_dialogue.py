"""The conversation of a UI exploration with the person (`dynamic.ui_dialogue`): what is kept, what waits, what an
answer may be, and that a secret's value is never in the conversation."""
import json
import threading

import pytest

from daodan.core import egress
from daodan.core.dynamic import ui_dialogue

PNG = ui_dialogue.PNG + b"pixels"
P = "/work/project"


@pytest.fixture(autouse=True)
def shared(tmp_path, monkeypatch):
    monkeypatch.setattr(egress, "shared_cache_dir", lambda: tmp_path)
    monkeypatch.setattr(ui_dialogue, "shared_cache_dir", lambda: tmp_path)
    monkeypatch.setenv(egress.ANSWERS, "app")
    monkeypatch.setattr(ui_dialogue, "POLL", 0.01)
    return tmp_path


def _asking(need, **options):
    """`ask` in a thread, and the id of its request once it waits."""
    found = {}
    thread = threading.Thread(target=lambda: found.update(ui_dialogue.ask(P, need, **options)))
    thread.start()
    for _ in range(500):
        waiting = ui_dialogue.summary(P)["waiting"]
        if waiting or not thread.is_alive():
            break
        threading.Event().wait(0.01)
    return thread, found, (waiting[0] if waiting else None)


def test_updates_pictures_and_what_the_person_writes_are_read_in_order():
    ui_dialogue.begin(P)
    ui_dialogue.say(P, "Apro la pagina di accesso.")
    ui_dialogue.show(P, PNG, "La pagina di accesso")
    ui_dialogue.tell(P, "Prova prima il menu Report.")
    read = ui_dialogue.messages(P)
    assert [(m["from"], m["kind"]) for m in read["messages"]] == [
        ("explorer", "update"), ("explorer", "screenshot"), ("person", "said")]
    assert read["messages"][1]["image"] and "picture" not in read["messages"][1]
    assert ui_dialogue.messages(P, after=2)["messages"][0]["text"] == "Prova prima il menu Report."
    assert ui_dialogue.told(P) == [{"n": 3, "text": "Prova prima il menu Report."}]
    assert ui_dialogue.told(P, after=3) == []


def test_a_picture_is_a_small_png():
    with pytest.raises(ValueError):
        ui_dialogue.show(P, b"GIF89a", "x")
    with pytest.raises(ValueError):
        ui_dialogue.show(P, ui_dialogue.PNG + b"0" * ui_dialogue.PICTURE, "x")


def test_an_answer_reaches_the_exploration_once_and_leaves_the_file(shared):
    ui_dialogue.begin(P)
    thread, found, ask_id = _asking({"kind": "choice", "question": "Quale ruolo?", "options": ["Admin", "Ospite"]})
    with pytest.raises(ValueError):
        ui_dialogue.reply(P, ask_id, "Altro")
    ui_dialogue.reply(P, ask_id, "Admin")
    thread.join(5)
    assert found == {"state": "answered", "value": "Admin"}
    assert json.loads((shared / ui_dialogue.FILE).read_text())[P]["answers"] == {}
    assert ui_dialogue.messages(P)["asks"] == [{"id": ask_id, "state": "answered", "answer": "Admin"}]
    with pytest.raises(ValueError):  # answered already
        ui_dialogue.reply(P, ask_id, "Ospite")


def test_a_secret_is_never_in_the_conversation(shared):
    ui_dialogue.begin(P)
    thread, found, ask_id = _asking({"kind": "secret", "question": "Password dell’utente di prova?"})
    ui_dialogue.reply(P, ask_id, "hunter2-value")
    thread.join(5)
    assert found == {"state": "answered", "value": "hunter2-value"}
    assert "hunter2-value" not in (shared / ui_dialogue.FILE).read_text()
    assert ui_dialogue.messages(P)["asks"][0]["answer"] == ui_dialogue.SECRET


def test_an_answer_that_waits_is_read_only_by_the_process_that_asked(shared, monkeypatch):
    ui_dialogue.begin(P)
    monkeypatch.setattr(ui_dialogue, "POLL", 0.5)
    thread, found, ask_id = _asking({"kind": "secret", "question": "Password?", "password": "open"})
    assert ui_dialogue.password_of(P, ask_id) == "open" and ui_dialogue.password_of(P, "another") is None
    ui_dialogue.reply(P, ask_id, "hunter2-value")
    waiting = json.loads((shared / ui_dialogue.FILE).read_text())[P]["answers"]
    assert list(waiting) == [ask_id] and "hunter2" not in json.dumps(waiting)
    thread.join(5)
    assert found == {"state": "answered", "value": "hunter2-value"}
    assert "key" not in ui_dialogue.messages(P)["messages"][0]


def test_declined_expired_stopped_and_unanswerable(monkeypatch):
    ui_dialogue.begin(P)
    thread, found, ask_id = _asking({"kind": "input", "question": "Codice?"})
    ui_dialogue.reply(P, ask_id, None)
    thread.join(5)
    assert found == {"state": "declined"}

    assert ui_dialogue.ask(P, {"kind": "input", "question": "Codice?"}, seconds=0.03) == {"state": "expired"}
    assert ui_dialogue.summary(P)["waiting"] == []

    stop = threading.Event()
    stop.set()
    assert ui_dialogue.ask(P, {"kind": "input", "question": "Codice?"}, stop=stop) == {"state": "stopped"}

    monkeypatch.delenv(egress.ANSWERS)
    before = ui_dialogue.summary(P)["next"]
    assert ui_dialogue.ask(P, {"kind": "input", "question": "Codice?"}) == {"state": "unanswerable"}
    assert ui_dialogue.summary(P)["next"] == before


def test_an_answer_to_a_request_of_an_earlier_exploration_is_refused():
    ui_dialogue.begin(P)
    thread, found, old = _asking({"kind": "input", "question": "Email?"})
    ui_dialogue.end(P)
    thread.join(5)
    assert found == {"state": "expired"}
    ui_dialogue.begin(P)
    thread, found, new = _asking({"kind": "input", "question": "Email?"})
    assert new != old
    with pytest.raises(ValueError):
        ui_dialogue.reply(P, old, "a@example.test")
    ui_dialogue.reply(P, new, "a@example.test")
    thread.join(5)
    assert found["value"] == "a@example.test"


def test_a_request_is_checked_before_it_is_asked():
    for need in ({"kind": "upload", "question": "?"}, {"kind": "input", "question": " "},
                 {"kind": "choice", "question": "?", "options": ["solo"]},
                 {"kind": "choice", "question": "?", "options": ["a", "a"]}):
        with pytest.raises(ValueError):
            ui_dialogue.ask(P, need)



def test_a_request_is_never_written_without_its_id(monkeypatch):
    written, write = [], egress._write  # the page reads the file without the lock: each write is one it can meet

    def kept(name, value):
        written.append([item.get("id") for item in value[P]["messages"] if item["kind"] == "ask"])
        write(name, value)
    monkeypatch.setattr(egress, "_write", kept)
    assert ui_dialogue.ask(P, {"kind": "secret", "question": "Password di prova"}, seconds=0) == {"state": "expired"}
    assert [ids for ids in written if ids] and None not in sum(written, [])
