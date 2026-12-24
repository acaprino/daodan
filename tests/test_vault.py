"""The vault (`vault`): one file that a password opens, here and on another computer, and never a value in the clear."""
import base64
import json
import os

import pytest

from daodan.core import commands, container, egress, sealing, vault

PASSWORD, VALUE = "correct horse", "s3cret-value-of-the-shop"


@pytest.fixture(autouse=True)
def shared(tmp_path, monkeypatch):
    folder = tmp_path / "shared"
    monkeypatch.setattr(egress, "shared_cache_dir", lambda: folder)
    monkeypatch.setattr(commands, "shared_cache_dir", lambda: folder)
    monkeypatch.setattr(sealing, "COST", {"n": 2**4, "r": 8, "p": 1})  # the cost of a real one is not what is tried here
    monkeypatch.delenv(vault.KEY_ENV, raising=False)
    vault.close()
    return folder


def _give(project, value=VALUE, name="TOKEN"):
    commands.set_env_values(str(project), [{"kind": "starts", "root": ".", "values": {name: value}}])


def test_the_password_opens_the_file_on_another_computer_and_no_value_is_in_the_clear(shared, tmp_path, monkeypatch):
    assert vault.state() == "none"
    vault.unlock(PASSWORD)
    _give(tmp_path)
    assert VALUE not in vault.path().read_text() and PASSWORD not in vault.path().read_text()
    assert "TOKEN" not in vault.path().read_text()
    assert os.name == "nt" or vault.path().stat().st_mode & 0o777 == 0o600
    copied = tmp_path / "other"
    copied.mkdir()
    (copied / vault.FILE).write_bytes(vault.path().read_bytes())
    vault.close()
    monkeypatch.setattr(egress, "shared_cache_dir", lambda: copied)
    assert vault.state() == "locked" and vault.read() == {} and commands.env_values(str(tmp_path)) == {}
    with pytest.raises(vault.WrongPassword):
        vault.unlock("another password")
    assert vault.state() == "locked"
    vault.unlock(PASSWORD)
    assert commands.env_values(str(tmp_path))[commands.env_slot_key("starts", ".")] == {"TOKEN": VALUE}


def test_an_accent_opens_the_vault_however_the_keyboard_writes_it(shared):
    vault.unlock("perch\u00e9 no?")
    vault.close()
    vault.unlock("perche\u0301 no?")
    assert vault.state() == "open"


def test_a_closed_vault_keeps_nothing_and_a_short_password_makes_none(shared, tmp_path):
    with pytest.raises(vault.Locked):
        _give(tmp_path)
    for password in ("", None, "short"):
        with pytest.raises(ValueError):
            vault.unlock(password)
    assert not vault.path().exists()


@pytest.mark.parametrize("text", ["", "{}", "[]", '{"schema": "daodan.vault/2"}'])
def test_a_file_that_is_not_a_vault_is_an_error_and_stays(shared, tmp_path, text):
    shared.mkdir()
    vault.path().write_text(text)
    for attempt in (vault.state, lambda: vault.unlock(PASSWORD), lambda: _give(tmp_path)):
        with pytest.raises(ValueError):
            attempt()
    assert vault.path().read_text() == text and vault.read() == {}


def test_a_file_cannot_ask_for_more_work_than_the_limit(shared):
    vault.unlock(PASSWORD)
    held = json.loads(vault.path().read_text())
    held["scrypt"]["n"] = 2**30
    vault.path().write_text(json.dumps(held))
    vault.close()
    with pytest.raises(ValueError, match="not a vault"):
        vault.unlock(PASSWORD)


def test_the_analysis_gets_the_key_and_its_children_do_not(shared, tmp_path, monkeypatch):
    vault.unlock(PASSWORD)
    _give(tmp_path)
    given = vault.handed()
    assert PASSWORD not in json.dumps(given) and VALUE not in json.dumps(given)
    vault.close()
    assert vault.handed() == {}
    monkeypatch.setenv(vault.KEY_ENV, given[vault.KEY_ENV])
    vault.take()
    assert vault.KEY_ENV not in os.environ
    assert vault.state() == "open" and commands.env_values(str(tmp_path))


def test_what_the_plain_files_held_moves_into_the_vault_and_they_go(shared, tmp_path):
    slot = commands.env_slot_key("starts", ".")
    key = str(tmp_path.resolve())
    shared.mkdir()
    (shared / commands.PLAIN["values"]).write_text(json.dumps({key: {slot: {"TOKEN": VALUE, "OLD": "kept"}}}))
    assert commands.outside_vault() and commands.env_values(key)[slot]["TOKEN"] == VALUE  # read until the vault opens
    vault.unlock(PASSWORD)
    commands.into_vault()
    assert not commands.outside_vault()
    assert commands.env_values(key) == {slot: {"TOKEN": VALUE, "OLD": "kept"}}
    assert VALUE not in "".join(path.read_text() for path in shared.iterdir() if path.is_file())


def test_a_plain_file_that_cannot_be_read_stays(shared, tmp_path):
    shared.mkdir()
    (shared / commands.PLAIN["values"]).write_text('{"cut short')
    (shared / commands.PLAIN["files"]).write_text(json.dumps({str(tmp_path): {"starts:.:": {"/key.pem": "a2V5"}}}))
    vault.unlock(PASSWORD)
    commands.into_vault()
    assert [path.name for path in shared.glob("*.json")] == [commands.PLAIN["values"]]
    assert commands.start_files(str(tmp_path)) == {"starts:.:": {"/key.pem": b"key"}}


def test_a_lost_password_sets_the_old_file_aside(shared, tmp_path):
    vault.unlock(PASSWORD)
    _give(tmp_path)
    vault.close()
    aside = vault.restart()
    assert aside.is_file() and vault.state() == "none"
    vault.unlock("a new password")
    assert commands.env_values(str(tmp_path)) == {}


def test_only_here_writes_no_file(shared, tmp_path):
    vault.only_here()
    _give(tmp_path)
    assert commands.env_values(str(tmp_path)) and not vault.path().exists() and vault.handed() == {}


def test_a_private_value_goes_to_the_container_in_a_file_and_not_in_its_words():
    held = container.RUN_OUTPUT.set(None)
    try:
        env = {"MODE": "production", "TOKEN": VALUE, "PEM": "a\nb"}
        assert container.environment_args(env) == (["-e", "MODE=production", "-e", f"TOKEN={VALUE}", "-e", "PEM=a\nb"], {})
        container.RUN_OUTPUT.set(_output({"user": {"TOKEN": VALUE, "PEM": "a\nb"}}))
        words, given = container.environment_args(env)
        path, content = given["given"]
        assert words == ["-e", "MODE=production", "-e", "PEM=a\nb", "--env-file", path]
        assert path.startswith("/run/") and content == f"TOKEN={VALUE}\n".encode()
        assert container.environment_args(env)[1]["given"][0] != path  # two starts at once have a file each
        long = "x" * container.ENV_LINE  # more than Docker's reader takes
        container.RUN_OUTPUT.set(_output({"user": {"LONG": long}}))
        assert container.environment_args({"LONG": long}) == (["-e", f"LONG={long}"], {})
    finally:
        container.RUN_OUTPUT.reset(held)


@pytest.mark.skipif(os.name == "nt", reason="the engine's own system is a Linux")
def test_what_the_engine_is_given_is_a_private_file_for_that_command_alone(tmp_path, monkeypatch):
    docker, path = tmp_path / "docker", tmp_path / "given"
    docker.write_text('#!/bin/sh\nls -l "$3" | cut -c1-10\ncat "$3"\nexit 3\n')
    docker.chmod(0o755)
    monkeypatch.setattr(container, "DOCKER", str(docker))
    engine = container.Engine("kiri", (str(docker), "-H"))
    answer = container.cli(engine, "socket", str(path), given=(str(path), f"TOKEN={VALUE}\n".encode()))
    assert (answer.returncode, answer.stdout) == (3, f"-rw-------\nTOKEN={VALUE}\n".encode())
    assert VALUE not in " ".join(answer.args) and not path.exists()
    unwritable = container.cli(engine, "socket", given=(str(tmp_path / "absent" / "given"), b"TOKEN=x\n"))
    assert unwritable.returncode not in (0, 3) and b"absent" in unwritable.stderr  # Docker is not run without it


def _output(values):
    from types import SimpleNamespace
    return SimpleNamespace(values=values)


def test_a_file_that_cannot_be_read_for_an_instant_is_never_written_over(shared, tmp_path, monkeypatch):
    vault.unlock(PASSWORD)
    _give(tmp_path)
    real = vault._sealed
    for refused in range(1, 4):
        readings = iter(range(1, 9))

        def reading():
            if next(readings) == refused:
                raise PermissionError(13, "another program has it")
            return real()
        with monkeypatch.context() as patched:
            patched.setattr(vault, "_sealed", reading)
            try:
                commands.set_env_values(str(tmp_path), [{"kind": "starts", "root": ".", "values": {"NEW": "x"}}])
            except OSError:
                pass
        assert commands.env_values(str(tmp_path))[commands.env_slot_key("starts", ".")]["TOKEN"] == VALUE, refused


def _held_by_another(monkeypatch):
    """`os.replace` as Windows has it while another process holds the target open: refused twice, then done. What was
    called, in order."""
    done, flush, replace = [], os.fsync, os.replace

    def moved(source, target):
        done.append("move")
        if done.count("move") < 3:
            raise PermissionError(13, "The process cannot access the file because it is being used by another process")
        replace(source, target)
    monkeypatch.setattr(os, "fsync", lambda descriptor: done.append("flush") or flush(descriptor))
    monkeypatch.setattr(os, "replace", moved)
    monkeypatch.setattr(egress, "REPLACE_WAIT", 0, raising=False)
    return done


def test_the_vault_is_on_the_disk_before_it_takes_its_place_and_waits_for_who_holds_the_file(shared, monkeypatch):
    done = _held_by_another(monkeypatch)
    vault.unlock(PASSWORD)
    assert done == ["flush", "move", "move", "move"] and vault.state() == "open"
    done.clear()
    assert vault.restart().is_file() and done == ["move", "move", "move"] and vault.state() == "none"


def _checkout(tmp_path, owner, name, commit):
    """The folder of the App's checkout of one commit of `owner/name`."""
    place = tmp_path / "app" / "repositories" / owner / name / (commit * 40) / "source"
    place.mkdir(parents=True)
    return str(place.resolve())


def _in_the_clear(shared, projects):
    """The file of an older Daodan, which kept the values by the folder of each checkout."""
    shared.mkdir(exist_ok=True)
    (shared / commands.PLAIN["values"]).write_text(json.dumps(projects, sort_keys=True))


def test_of_two_commits_the_value_of_the_last_checkout_moves_into_the_vault(shared, tmp_path):
    slot = commands.env_slot_key("starts", ".")
    first, last = _checkout(tmp_path, "acme", "shop", "a"), _checkout(tmp_path, "acme", "shop", "b")
    for old, new in ((first, last), (last, first)):  # whatever the order of their names
        os.utime(old, (1, 1))
        os.utime(new, (2, 2))
        _in_the_clear(shared, {old: {slot: {"REGION": "typed first", "ONLY": "old"}}, new: {slot: {"REGION": "typed last"}}})
        vault.unlock(PASSWORD)
        commands.into_vault()
        assert commands.env_values(new)[slot] == {"REGION": "typed last", "ONLY": "old"} and not commands.outside_vault()
        vault.restart()


@pytest.mark.parametrize("older, moved", [("plain", "in the vault"), ("vault", "typed later")])
def test_the_vault_s_own_value_stays_unless_an_older_daodan_wrote_the_plain_file_after_it(shared, tmp_path, older, moved):
    slot = commands.env_slot_key("starts", ".")
    vault.unlock(PASSWORD)
    _give(tmp_path, "in the vault", "REGION")
    commands.set_start_file(str(tmp_path), ".", "/etc/app.conf", b"in the vault")
    _in_the_clear(shared, {str(tmp_path.resolve()): {slot: {"REGION": "typed later", "OTHER": "kept"}}})
    (shared / commands.PLAIN["files"]).write_text(json.dumps({str(tmp_path.resolve()): {slot: {
        "/etc/app.conf": base64.b64encode(b"typed later").decode()}}}))
    for path in [shared / name for name in commands.PLAIN.values()] if older == "plain" else [vault.path()]:
        os.utime(path, (1, 1))
    commands.into_vault()
    assert commands.env_values(str(tmp_path)) == {slot: {"REGION": moved, "OTHER": "kept"}}
    # the second file is compared with the vault as it was, not as the move of the first has just written it
    assert commands.start_files(str(tmp_path)) == {slot: {"/etc/app.conf": moved.encode()}}


def test_what_is_still_in_the_clear_stays_beside_what_is_kept_for_this_analysis(shared, tmp_path):
    slot = commands.env_slot_key("starts", ".")
    _in_the_clear(shared, {str(tmp_path.resolve()): {slot: {"OLD": "given last month"}, "starts:api:": "not a slot"}})
    vault.only_here()
    _give(tmp_path)
    assert commands.env_values(str(tmp_path)) == {slot: {"OLD": "given last month", "TOKEN": VALUE}}
    assert commands.outside_vault()


def test_a_repository_has_its_values_however_its_address_is_written(shared, tmp_path):
    vault.unlock(PASSWORD)
    _give(_checkout(tmp_path / "office", "Acme", "Shop", "a"))
    assert commands.env_values(_checkout(tmp_path / "home", "acme", "shop", "a")) == {commands.env_slot_key("starts", "."): {"TOKEN": VALUE}}
