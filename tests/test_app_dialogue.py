"""The whole way of the conversation: the exploration asks through the channel and waits in its own thread, the App's
routes show the request and take the person's answer, and the exploration goes on with it."""
import json
import os
import subprocess
import sys
import threading
import time

import pytest

from daodan.core import app, commands, egress, engine_pass, engine_tools, sealing, vault
from daodan.core.dynamic import ui_dialogue

# invented passwords, built by a call so that no scanner reads one as a real secret
LONG, WRONG = " ".join(("long", "enough")), " ".join(("not", "this", "one"))


@pytest.fixture
def served(tmp_path, monkeypatch):
    monkeypatch.setattr(egress, "shared_cache_dir", lambda: tmp_path)
    monkeypatch.setattr(ui_dialogue, "shared_cache_dir", lambda: tmp_path, raising=False)
    monkeypatch.setenv("DAODAN_ANSWERS", "app")
    one = app.App.__new__(app.App)
    monkeypatch.setattr(one, "_project", lambda context=None: "demo", raising=False)
    monkeypatch.setattr(one, "_new_password", None, raising=False)
    monkeypatch.setattr(one, "state", lambda query: {"dialogue": ui_dialogue.summary("demo")}, raising=False)
    return one


def _waiting(served):
    for _ in range(100):
        page = served.dialogue({"after": "0"})
        asks = [item for item in page["asks"] if item["state"] == "waiting"]
        if asks:
            return page, asks[0]["id"]
        time.sleep(0.05)
    raise AssertionError("the request never reached the route")


def test_no_attribute_of_the_app_hides_a_method_of_the_same_name(tmp_path):
    one = app.App(tmp_path / "work", {})
    assert [name for name in vars(one) if callable(getattr(app.App, name, None))] == []


def test_a_request_of_the_exploration_is_answered_through_the_routes(served):
    got = {}
    with ui_dialogue.conversation("demo") as talk:
        talk.say("Ho aperto la pagina di accesso.")
        asking = threading.Thread(target=lambda: got.update(talk.ask({"kind": "choice", "question": "Quale ruolo?", "options": ["Admin", "Ospite"]}, seconds=10)))
        asking.start()
        page, ask = _waiting(served)
        assert [item["text"] for item in page["messages"]][0] == "Ho aperto la pagina di accesso."
        state = served.dialogue_reply({"ask": ask, "value": "Admin"})
        asking.join(10)
        assert got == {"state": "answered", "value": "Admin"} and state["dialogue"]["waiting"] == []
        served.dialogue_reply({"say": "Guarda anche Report"})
        assert [item["text"] for item in talk.told()] == ["Guarda anche Report"]


def test_a_secret_answered_through_the_routes_reaches_the_exploration_and_is_never_shown(served):
    got = {}
    with ui_dialogue.conversation("demo") as talk:
        asking = threading.Thread(target=lambda: got.update(talk.ask({"kind": "secret", "question": "Password di prova"}, seconds=10)))
        asking.start()
        _, ask = _waiting(served)
        served.dialogue_reply({"ask": ask, "value": "s3greta"})
        asking.join(10)
        assert got == {"state": "answered", "value": "s3greta"}
        assert "s3greta" not in str(served.dialogue({"after": "0"}))


def test_while_a_secret_is_asked_a_free_message_is_refused_and_never_kept(served, tmp_path):
    typed, got = "-".join(("typed", "in", "the", "wrong", "field")), {}
    with ui_dialogue.conversation("demo") as talk:
        asking = threading.Thread(target=lambda: got.update(talk.ask({"kind": "secret", "question": "Valore di SHOP_JWT_SECRET per api"}, seconds=10)))
        asking.start()
        _, ask = _waiting(served)
        with pytest.raises(ValueError, match="Scrivi il valore nel campo che lo nasconde: qui resterebbe leggibile."):
            served.dialogue_reply({"say": typed})
        assert typed not in (tmp_path / ui_dialogue.FILE).read_text(encoding="utf-8") and talk.told() == []
        served.dialogue_reply({"ask": ask, "value": typed})
        asking.join(10)
        served.dialogue_reply({"say": "Guarda anche Report"})  # nothing secret is asked any more
        assert got["value"] == typed and [item["text"] for item in talk.told()] == ["Guarda anche Report"]
        assert typed not in (tmp_path / ui_dialogue.FILE).read_text(encoding="utf-8")


def test_a_question_written_while_the_app_reads_the_conversation_is_asked_all_the_same(served, monkeypatch):
    refused, replace = [], os.replace

    def moved(source, target):  # Windows, while the App has the conversation open to read it: refused once for each write
        if os.path.basename(target) == ui_dialogue.FILE and refused.count(source) < 1:
            refused.append(source)
            raise PermissionError(13, "The process cannot access the file because it is being used by another process")
        replace(source, target)
    monkeypatch.setattr(os, "replace", moved)
    monkeypatch.setattr(egress, "REPLACE_WAIT", 0, raising=False)
    got = {}
    with ui_dialogue.conversation("demo") as talk:
        asking = threading.Thread(target=lambda: got.update(talk.ask({"kind": "input", "question": "Quale indirizzo?"}, seconds=10)))
        asking.start()
        _, ask = _waiting(served)
        served.dialogue_reply({"ask": ask, "value": "via Roma 1"})
        asking.join(10)
    assert got == {"state": "answered", "value": "via Roma 1"} and refused


@pytest.fixture
def closed(served, tmp_path, monkeypatch):
    """The App with a vault, closed, whose password is `long enough`."""
    monkeypatch.setattr(commands, "shared_cache_dir", lambda: tmp_path)
    monkeypatch.setattr(sealing, "COST", {"n": 2**4, "r": 8, "p": 1})
    monkeypatch.setattr(served, "service", None, raising=False)
    monkeypatch.setattr(served, "context", None, raising=False)
    monkeypatch.setattr(served, "_commands_rev", 0, raising=False)
    monkeypatch.setattr(served, "_lock", threading.RLock(), raising=False)
    monkeypatch.setattr(served, "_notify", lambda: None, raising=False)
    monkeypatch.setattr(served, "state", lambda query: {"vault": served._vault_state()}, raising=False)
    vault.close()
    assert served.open_vault({"password": LONG})["vault"]["state"] == "open"
    vault.close()
    return served


def test_the_password_opens_the_vault_of_the_app_and_a_wrong_one_does_not(closed):
    with pytest.raises(ValueError, match="non apre"):
        closed.open_vault({"password": WRONG})
    assert closed._vault_state()["state"] == "locked"
    state = closed.open_vault({"password": LONG})["vault"]
    assert state["state"] == "open" and state["path"].endswith(vault.FILE) and state["plain"] is False
    assert "long enough" not in str(state)


def test_a_vault_whose_password_is_lost_is_set_aside_only_when_asked(closed):
    assert closed.open_vault({"restart": True})["vault"]["state"] == "none"
    with pytest.raises(ValueError):
        closed.open_vault({"password": "short"})


def _passwords(closed, *asked):
    """An analysis asks each password and the App's route answers it: the state of the App's vault after each."""
    states = []
    with ui_dialogue.conversation("demo") as talk:
        for part, answer in asked:
            got = {}
            asking = threading.Thread(target=lambda: got.update(talk.ask(
                {"kind": "secret", "question": "Password?", "password": part}, seconds=10)))
            asking.start()
            _, ask = _waiting(closed)
            states.append(closed.dialogue_reply({"ask": ask, "value": answer})["vault"]["state"])
            asking.join(10)
            assert got["value"] == answer
    return states


def test_the_password_an_analysis_asked_opens_the_app_too(closed):
    assert _passwords(closed, ("open", "not this one"), ("open", "long enough")) == ["locked", "open"]


def test_the_password_chosen_in_an_analysis_makes_the_vault_open_in_the_app_too(closed):
    closed.open_vault({"restart": True})
    assert _passwords(closed, ("new", "long enough"), ("again", "a slip of the hand"), ("again", "long enough"),
                      ("new", "chosen now"), ("again", "chosen now")) == ["none", "none", "none", "none", "open"]
    vault.close()
    assert closed.open_vault({"password": "chosen now"})["vault"]["state"] == "open"


def test_the_password_given_in_the_window_answers_the_analysis_that_asks_for_it(closed):
    got, other = {}, {}
    with ui_dialogue.conversation("demo") as talk:
        asking = threading.Thread(target=lambda: got.update(talk.ask(
            {"kind": "secret", "question": "Password della cassaforte di Daodan", "password": "open"}, seconds=10)))
        asking.start()
        _waiting(closed)
        with pytest.raises(ValueError, match="non apre"):
            closed.open_vault({"password": WRONG})
        assert ui_dialogue.summary("demo")["waiting"]  # a wrong one answers nothing
        assert closed.open_vault({"password": LONG})["vault"]["state"] == "open"
        asking.join(10)
        assert got == {"state": "answered", "value": "long enough"}
        asking = threading.Thread(target=lambda: other.update(talk.ask({"kind": "secret", "question": "Valore di SHOP_JWT_SECRET per api"}, seconds=10)))
        asking.start()
        _, ask = _waiting(closed)
        closed.open_vault({"password": LONG})
        assert ui_dialogue.summary("demo")["waiting"] == [ask]  # another secret is not the vault's password
        closed.dialogue_reply({"ask": ask, "value": None})
        asking.join(10)
    assert other == {"state": "declined"}


@pytest.fixture
def selected(tmp_path, monkeypatch):
    """The App with a checkout selected, and what the pass of its run recorded: the files `engine_pass.pass_state`
    reads, none yet. The engine's state says nothing of a pass that runs, as in the instant in which one starts."""
    for module in (egress, ui_dialogue, commands, engine_tools):
        monkeypatch.setattr(module, "shared_cache_dir", lambda: tmp_path / "shared", raising=False)
    monkeypatch.setenv("DAODAN_ANSWERS", "app")
    manifest = tmp_path / "home" / "runs" / "r1" / "snapshot" / "manifest.sqlite"
    manifest.parent.mkdir(parents=True)
    (tmp_path / "home" / "source").mkdir()
    monkeypatch.setattr(app, "resolve_run_snapshot", lambda run, state: run / state["snapshot"]["path"])
    one = app.App(tmp_path / "work", {})
    one.context = {"path": str(tmp_path / "home" / "source"), "run_id": "r1", "project": str(tmp_path / "home" / "project.daodan")}
    one.service = type("Service", (), {"root": tmp_path / "home", "status": lambda self, run, delivery=True: {
        "state": {"snapshot": {"path": "snapshot/manifest.sqlite"}}, "engine": {"state": "missing"}}})()
    yield one, manifest
    one.close()


def _asked(one):
    """A secret asked by an analysis of the selected checkout, once the App's state shows it: what the analysis gets,
    its thread and the request's id."""
    got = {}
    asking = threading.Thread(target=lambda: got.update(ui_dialogue.ask(
        one._project(), {"kind": "secret", "question": "Valore di SHOP_JWT_SECRET per api"}, seconds=10)))
    asking.start()
    for _ in range(100):
        if waiting := one.state({})["dialogue"]["waiting"]:
            return got, asking, waiting[0]
        time.sleep(0.05)
    raise AssertionError("the request never reached the state")


def _gone() -> int:
    """The number of a process that is no more."""
    ended = subprocess.Popen([sys.executable, "-c", "pass"])
    ended.wait()
    return ended.pid


@pytest.mark.parametrize("end", ["killed", "stopped", "finished"])
def test_a_request_of_an_analysis_that_is_over_no_longer_waits(selected, end):
    one, manifest = selected
    engine_pass.running_record(manifest).parent.mkdir(parents=True)
    engine_pass.running_record(manifest).write_text(json.dumps({"pid": os.getpid()}))
    got, asking, ask = _asked(one)
    assert one.state({})["dialogue"]["waiting"] == [ask]  # its process lives
    if end == "killed":  # from outside, or with the computer: nothing closed its requests
        engine_pass.running_record(manifest).write_text(json.dumps({"pid": _gone()}))
    else:
        engine_pass.running_record(manifest).unlink()
        manifest.with_name(engine_pass.REPORT_NAME).write_text(json.dumps(
            {"pass": True, "available": False, "stopped": True, "reason": "stopped: asked"} if end == "stopped"
            else {"pass": True, "pipeline_complete": True, "languages": {}}))
    assert one.state({})["dialogue"]["waiting"] == []
    with pytest.raises(ValueError, match="no longer waits"):
        one.dialogue_reply({"ask": ask, "value": "-".join(("given", "too", "late"))})
    asking.join(10)
    assert got == {"state": "expired"}


def test_a_request_asked_in_the_first_instants_of_a_pass_is_not_ended(selected):
    one, manifest = selected
    got, asking, ask = _asked(one)  # the pass has started and nothing records it yet
    assert one.state({})["dialogue"]["waiting"] == [ask]
    engine_pass.running_record(manifest).parent.mkdir(parents=True)
    engine_pass.running_record(manifest).write_text(json.dumps({"pid": os.getpid()}))
    assert one.state({})["dialogue"]["waiting"] == [ask]
    answer = "-".join(("given", "in", "time"))
    assert one.dialogue_reply({"ask": ask, "value": answer})["dialogue"]["waiting"] == []
    asking.join(10)
    assert got == {"state": "answered", "value": answer}
