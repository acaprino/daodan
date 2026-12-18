"""The session that explores a UI, with a conversation: what it says, and the request a model may make (`ui_need`).
No model, browser or project runs here: the driver and the conversation are scripted."""
import asyncio
import sys
from pathlib import Path
from unittest.mock import AsyncMock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/ui-vision"))
import ui_agent  # noqa: E402

HOME = {"snapshot_id": "s1", "heading": "Home", "buttons": ["Open", "Close"]}
NEXT = {"snapshot_id": "s2", "heading": "Opened", "buttons": []}


class Talk:
    """A conversation in memory: what the session said, and the answers it gets in order."""

    def __init__(self, *answers):
        self.said, self.asked, self.answers, self.written = [], [], list(answers), []

    def say(self, text):
        self.said.append(text)

    def show(self, png, caption):
        self.said.append(("picture", caption))

    def told(self, after=0):
        return [item for item in self.written if item["n"] > after]

    def ask(self, need, *, stop=None):
        self.asked.append(need)
        return self.answers.pop(0)


def test_a_session_without_a_conversation_offers_no_request():
    session = ui_agent.Session(AsyncMock(side_effect=[HOME]))
    view, _ = asyncio.run(session.call("ui_snapshot"))
    assert "ui_need" not in session.commands and "ui_need" not in view["actions"]


def test_the_session_says_its_gestures_and_asks_without_consuming_the_view():
    talk = Talk({"state": "answered", "value": "Admin"})
    session = ui_agent.Session(AsyncMock(side_effect=[HOME, {"status": "executed", "hit": "Open", "view": NEXT}]), dialogue=talk)

    async def run():
        view, _ = await session.call("ui_snapshot")
        assert "ui_need" in view["actions"]
        asked, _ = await session.call("ui_need", snapshot_id="s1", kind="choice", question="Quale ruolo?", options=["Admin", "Ospite"])
        ref = next(ref for ref, name in asked["buttons"].items() if name == "Open" or (isinstance(name, dict) and name.get("name") == "Open"))
        return asked, await session.call("ui_click", snapshot_id=asked["snapshot_id"], ref=ref)

    asked, (after, _) = asyncio.run(run())
    assert asked["need"] == {"status": "answered", "answer": "Admin"} and asked["snapshot_id"] == "s1"
    assert talk.asked == [{"kind": "choice", "question": "Quale ruolo?", "options": ["Admin", "Ospite"]}]
    assert after["heading"] == "Opened"
    assert talk.said[0] == "Ho premuto «Open» su indicazione del modello." and talk.said[-1].startswith("Esplorazione terminata")


def test_a_declined_or_unanswerable_request_gives_the_model_only_its_state_and_requests_are_counted():
    talk = Talk({"state": "declined"}, {"state": "unanswerable"}, {"state": "expired"})
    session = ui_agent.Session(AsyncMock(side_effect=[HOME]), dialogue=talk, turns=8)

    async def run():
        await session.call("ui_snapshot")
        return [(await session.call("ui_need", snapshot_id="s1", kind="input", question="Nome?"))[0] for _ in range(4)]

    first, second, third, fourth = asyncio.run(run())
    assert [first["need"], second["need"], third["need"]] == [{"status": "declined"}, {"status": "not_passable"}, {"status": "not_passable"}]
    assert "ui_need" not in third["actions"] and fourth["status"] == "denied"  # no fourth request reaches the person
    assert len(talk.asked) == ui_agent.NEEDS


def test_a_secret_is_not_a_request_the_model_can_make():
    session = ui_agent.Session(AsyncMock(side_effect=[HOME]), dialogue=Talk())

    async def run():
        await session.call("ui_snapshot")
        return await session.call("ui_need", snapshot_id="s1", kind="secret", question="Password?")

    assert asyncio.run(run())[0]["status"] == "denied"


def test_what_the_person_wrote_reaches_the_model_once_as_a_hint():
    talk = Talk()
    talk.written.append({"n": 4, "text": "Guarda anche Report"})
    session = ui_agent.Session(AsyncMock(side_effect=[HOME, {"status": "executed", "hit": "Open", "view": HOME}]), dialogue=talk)
    view, _ = asyncio.run(session.call("ui_snapshot"))
    assert view["person"] == ["Guarda anche Report"]
    ref = next(ref for ref, label in view["buttons"].items() if label == "Open")
    again, _ = asyncio.run(session.call("ui_click", snapshot_id=view["snapshot_id"], ref=ref))
    assert "person" not in again
