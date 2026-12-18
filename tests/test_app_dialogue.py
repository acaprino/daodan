"""The whole way of the conversation: the exploration asks through the channel and waits in its own thread, the App's
routes show the request and take the person's answer, and the exploration goes on with it."""
import threading
import time

import pytest

from daodan.core import app, egress
from daodan.core.dynamic import ui_dialogue


@pytest.fixture
def served(tmp_path, monkeypatch):
    monkeypatch.setattr(egress, "shared_cache_dir", lambda: tmp_path)
    monkeypatch.setattr(ui_dialogue, "shared_cache_dir", lambda: tmp_path, raising=False)
    monkeypatch.setenv("DAODAN_ANSWERS", "app")
    one = app.App.__new__(app.App)
    monkeypatch.setattr(one, "_project", lambda context=None: "demo", raising=False)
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
