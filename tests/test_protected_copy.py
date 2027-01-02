"""A copy that a password protects, in the App: «Salva una copia» writes it, «Apri un file» waits for the password, and
nothing of the project it holds is written in the clear on the computer that opens it."""
import os
from contextlib import closing

import pytest

from daodan.core import app, egress, project_file, project_rows, sealing

PASSWORD = "correct horse"


@pytest.fixture
def work(tmp_path, monkeypatch):
    monkeypatch.setattr(sealing, "COST", {"n": 2**4, "r": 8, "p": 1})  # the cost of a real one is not what is tried here
    return tmp_path / "work"


@pytest.fixture
def shop(tmp_path):
    path = tmp_path / "shop.daodan"
    project_file.create(path, name="Shop", author="tester", source={"git_commit": "a" * 40},
                        analysis={"daodan_version": "0"}, rows=project_rows.assign([
        {"key": "module:api", "kind": "node", "provenance": "analysis", "evidence": [],
         "fields": {"parent_id": None, "name": "api", "species": "modulo", "position": "interno", "status": "confermato",
                    "abstraction": "concreto", "catalog_id": None,
                    "attributes": {"identity": {"producer": "test", "key": "module:api"}}}}], {}))
    return path


@pytest.fixture
def sent(work, shop, tmp_path):
    """The copy of the shop that someone sends."""
    path = tmp_path / "sent" / "shop.daodan"
    with closing(app.App(work.with_name("theirs"), {})) as theirs:
        theirs.project_open({"path": str(shop)})
        theirs.project_save({"path": str(path), "protect": True, "password": PASSWORD})
    return path


def _files(work) -> list:
    return [item for item in work.rglob("*") if item.is_file()]


def test_a_protected_file_waits_for_its_password_and_leaves_what_is_shown_as_it_is(work, shop, sent):
    with closing(app.App(work, {})) as one:
        before_state = one.project_open({"path": str(shop)})["state"]
        before = before_state["context"]
        assert before["protected"] is False
        state = one.project_upload(sent.read_bytes(), {"name": "sent.daodan"})["state"]
        assert state["locked_file"] == "sent.daodan" and state["context"] == before
        assert before_state["locked_file_edited"] is False and state["locked_file_edited"] is False  # as it came
        with pytest.raises(ValueError, match="non apre"):
            one.project_unlock({"password": "another password"})
        state = one.project_unlock({"forget": True})
        assert state["locked_file"] is None and state["context"] == before
        assert [str(item) for item in _files(work / "opened")] == [before["project"]]
        with pytest.raises(ValueError, match="Nessun file"):
            one.project_unlock({"password": PASSWORD})
        one.project_open({"path": str(sent)})
        state = one.project_unlock({"password": PASSWORD})
        assert state["locked_file"] is None and state["context"]["opened_file"] == "shop.daodan"
        assert state["context"]["protected"] is True and PASSWORD not in str(state)
        assert one.project_object({"ref": "module:api"})["head"] == 1 and "a" * 40 in str(one.graph({}))


def test_a_protected_file_is_changed_and_saved_again_without_a_copy_in_the_clear(work, sent, tmp_path):
    with closing(app.App(work, {})) as one:
        one.project_open({"path": str(sent)})
        one.project_unlock({"password": PASSWORD})
        one.project_edit({"ref": "module:api", "field": "name", "value": "Cassa nuova"})
        assert len(_files(work / "opened")) == 1
        # each word has a character the sealed text (base64url) never holds: five letters turn up in it by chance
        assert not {(item.name, word) for item in _files(work) for word in (b"module:api", b"Cassa nuova") if word in item.read_bytes()}
        again, other, clear = (tmp_path / f"{name}.daodan" for name in ("again", "other", "clear"))
        one.project_save({"path": str(again)})  # as it came: the same password
        one.project_save({"path": str(other), "protect": True, "password": "battery staple"})
        one.project_save({"path": str(other), "protect": True, "password": "battery staple"})  # over one of ours
        one.project_save({"path": str(clear), "protect": False})
    for path, key in ((again, project_file.unlock(again, PASSWORD)), (other, project_file.unlock(other, "battery staple")), (clear, None)):
        assert project_file.protected(path) is (key is not None)
        with closing(project_file.open_project(path, key=key)) as db:
            assert project_file.read(db, project_file.find(db, "module:api"))["name"] == "Cassa nuova"


def test_an_edit_of_a_protected_file_waits_for_the_reading_that_holds_it_open(work, sent, monkeypatch):
    with closing(app.App(work, {})) as one:
        one.project_open({"path": str(sent)})
        one.project_unlock({"password": PASSWORD})
        refused, replace = [], os.replace

        def moved(source, target):  # Windows, while a view of the page reads the file: refused twice, then done
            if len(refused) < 2:
                refused.append(target)
                raise PermissionError(13, "The process cannot access the file because it is being used by another process")
            replace(source, target)
        monkeypatch.setattr(os, "replace", moved)
        monkeypatch.setattr(egress, "REPLACE_WAIT", 0, raising=False)
        one.project_edit({"ref": "module:api", "field": "name", "value": "Cassa"})
        assert len(refused) == 2 and one.project_history({})["head"] == 2


def test_a_password_is_asked_for_a_copy_to_protect(work, shop, tmp_path):
    with closing(app.App(work, {})) as one:
        one.project_open({"path": str(shop)})
        for asked in ({"protect": True}, {"protect": True, "password": "short"}, {"protect": "yes"}):
            with pytest.raises(ValueError):
                one.project_save({"path": str(tmp_path / "copy.daodan"), **asked})
        assert not (tmp_path / "copy.daodan").exists()


def test_a_new_server_of_the_same_window_asks_the_password_again_and_finds_the_changes(work, sent):
    with closing(app.App(work, {}, desktop_session="one")) as first:
        first.project_open({"path": str(sent)})
        context = first.project_unlock({"password": PASSWORD})["context"]
        first.project_edit({"ref": "module:api", "field": "name", "value": "Cassa"})
    with closing(app.App(work, {}, desktop_session="one")) as second:
        state = second.state({})
        assert state["context"] is None and state["locked_file"] == "shop.daodan"
        assert state["locked_file_edited"] is True  # the copy that waits is the one the person changed
        assert second.project_unlock({"password": PASSWORD})["context"] == context
        assert second.project_history({})["head"] == 2
    with closing(app.App(work, {}, desktop_session="one")) as third:
        third.project_unlock({"forget": True})
    assert not _files(work / "opened")
    with closing(app.App(work, {}, desktop_session="one")) as fourth:
        assert fourth.state({})["locked_file"] is None


def test_a_damaged_file_is_refused_and_a_repository_selected_leaves_the_one_that_waits(work, sent, monkeypatch):
    whole = sent.read_text(encoding="utf-8")
    with closing(app.App(work, {})) as one:
        sent.write_text(whole[:-40], encoding="utf-8")
        with pytest.raises(ValueError, match="rovinato"):
            one.project_open({"path": str(sent)})
        assert one.state({})["locked_file"] is None
        sent.write_text(whole, encoding="utf-8")
        one.project_open({"path": str(sent)})
        monkeypatch.setattr(one, "_prepare", lambda *_: None)
        one.select({"url": "https://github.com/demo/shop", "branch": "main"})
        assert one._held()["locked_file"] is None and not _files(work / "opened")
        with pytest.raises(ValueError, match="Nessun file"):
            one.project_unlock({"password": PASSWORD})


def test_leaving_a_protected_file_twice_is_no_error(work, sent):
    with closing(app.App(work, {})) as one:
        one.project_open({"path": str(sent)})
        assert [one.project_unlock({"forget": True})["locked_file"] for _ in range(2)] == [None, None]
        assert not _files(work / "opened")
