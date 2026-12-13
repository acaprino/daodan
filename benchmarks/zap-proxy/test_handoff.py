"""Z1. Exercise only the fixed transfer checks here. The live proof needs a Modal VM."""
import io
import json
import tarfile

import pytest

from daodan.core import container, kiri_linux

import handoff
import scanner


def recordings(names=handoff.FILES, kind=tarfile.REGTYPE, content=b"{}"):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w") as archive:
        parent = tarfile.TarInfo("z1-recordings")
        parent.type = tarfile.DIRTYPE
        archive.addfile(parent)
        for index, name in enumerate(names):
            entry = tarfile.TarInfo(parent.name + "/" + name)
            if not index:
                entry.type = kind
            if entry.type in (tarfile.LNKTYPE, tarfile.SYMTYPE):
                entry.linkname = "z1-recordings/2.har"
            entry.size = len(content) if entry.type == tarfile.REGTYPE else 0
            archive.addfile(entry, io.BytesIO(content))
    return data


def test_private_transfer_and_cleanup(tmp_path):
    with handoff.private_run(tmp_path) as folder:
        handoff.receive(recordings(), folder)
        assert sorted(p.name for p in folder.iterdir()) == list(handoff.FILES)
        assert not handoff.clean_outputs(folder)
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("kind", [tarfile.SYMTYPE, tarfile.LNKTYPE, tarfile.FIFOTYPE,
                                  tarfile.CHRTYPE, tarfile.DIRTYPE, tarfile.CONTTYPE])
def test_regular_files_only(tmp_path, kind):
    with pytest.raises(ValueError, match="unexpected"):
        handoff.receive(recordings(kind=kind), tmp_path)
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("first", ["../other.har", "/1.har", "./1.har", "1.har/extra", "one.txt", "4.har"])
def test_unexpected_path(tmp_path, first):
    with pytest.raises(ValueError, match="unexpected"):
        handoff.receive(recordings([first, *handoff.FILES]), tmp_path)
    assert not list(tmp_path.iterdir())


def test_partial_transfers_never_survive(tmp_path):
    for data, error in [(recordings(["1.har", "1.har"]), ValueError),
                        (recordings(["1.har"]), RuntimeError),
                        (recordings(content=b""), ValueError),
                        (io.BytesIO(recordings().getvalue()[:2049]), tarfile.ReadError),
                        (io.BytesIO(recordings().getvalue()[:3584]), tarfile.ReadError),
                        (io.BytesIO(recordings().getvalue() * 2), tarfile.ReadError),
                        (recordings(), InterruptedError)]:
        with pytest.raises(error), handoff.private_run(tmp_path) as folder:
            handoff.receive(data, folder, cancel=error is InterruptedError)
        assert not list(tmp_path.iterdir())


def test_bound_includes_tar_padding(tmp_path):
    data = recordings()
    data.write(b"\0" * (handoff.CAP - data.tell()))
    with pytest.raises(ValueError, match="archive size"):
        handoff.receive(data, tmp_path)
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("change", ["origin", "marker", "service", "duplicate", "none"])
def test_five_fixture_responses(tmp_path, change):
    def entry(path):
        response = [{"name": "X-Test", "value": handoff.MARKER.decode()}, {"name": "X-Denied", "value": "2"}]
        return {"request": {"url": "http://localhost:3000/" + path}, "response": {"headers": response}}

    last = entry("two")
    if change == "origin":
        last["request"]["url"] = "http://127.0.0.1:3000/two"
    if change == "marker":
        last["response"]["headers"].pop(0)
    if change == "service":
        last["response"]["headers"][1]["value"] = "1"
    if change == "duplicate":
        last = entry("one")
    for name, entries in zip(handoff.FILES, [[entry("")], [entry(""), entry("one")], [entry(""), last]]):
        (tmp_path / name).write_text(json.dumps({"log": {"entries": entries}}))
    if change == "none":
        assert handoff.check_recordings(tmp_path) == {"responses": 5, "service_denials": 4}
    else:
        with pytest.raises(RuntimeError):
            handoff.check_recordings(tmp_path)


def test_recovery_preserves_live_run_and_unrelated_paths(tmp_path):
    other = tmp_path / "other"
    other.mkdir()
    (other / "1.har").write_bytes(handoff.MARKER)
    (tmp_path / "run-link").symlink_to(other)
    stale = tmp_path / "run-abandoned"
    stale.mkdir()
    (stale / "1.har").symlink_to(other / "1.har")
    with handoff.private_run(tmp_path) as active:
        handoff.recover(tmp_path)
        assert active.exists() and not stale.exists()
    assert (other / "1.har").read_bytes() == handoff.MARKER
    assert (tmp_path / "run-link").is_symlink()
    assert not handoff.clean_outputs(other)
    (other / "1.har").rename(other / "session.log")
    assert not handoff.clean_outputs(other)


@pytest.mark.parametrize("runtime", [None, "linux", "wsl2", ""])
def test_no_qualified_vm_cannot_start(runtime, monkeypatch):
    monkeypatch.setenv("Z1_RUNTIME", runtime or "")
    monkeypatch.setattr(scanner, "trial", lambda *_: pytest.fail("tried to start the scanner"))
    with pytest.raises(RuntimeError, match="no VM"):
        scanner.preflight()


def test_windows_engine_never_carries_a_raw_archive(monkeypatch, tmp_path):
    monkeypatch.setenv("Z1_RUNTIME", "vm")
    monkeypatch.setattr(container, "wsl_program", lambda: r"C:\Windows\System32\wsl.exe")
    argv = (*container.distro_argv(), "/usr/bin/docker", "-H", container.SOCKET)
    engine = container.Engine("daodan-kiri", argv, check=lambda: pytest.fail("entered Windows engine"))
    monkeypatch.setattr(handoff.subprocess, "run", lambda *_a, **_kw: pytest.fail("launched a copy"))
    with pytest.raises(RuntimeError, match="VM-local"):
        handoff.guest_engine(engine)
    with pytest.raises(RuntimeError, match="VM-local"):
        handoff.transfer(engine, "box", tmp_path, False)
    assert not list(tmp_path.iterdir())


def test_local_engine_requires_exact_entry_and_live_identity(monkeypatch):
    checked = []
    monkeypatch.setattr(kiri_linux, "host_tool", lambda _: "/usr/bin/nsenter")
    argv = kiri_linux.entry_argv("/usr/bin/nsenter", 123)
    engine = container.Engine("daodan-kiri", argv, check=lambda: checked.append(True))
    monkeypatch.delenv("Z1_RUNTIME", raising=False)
    with pytest.raises(RuntimeError, match="VM-local"):
        handoff.guest_engine(engine)
    monkeypatch.setenv("Z1_RUNTIME", "vm")
    for changed in [(), ("other", *argv[1:]), (*argv[:-1], "another socket")]:
        with pytest.raises(RuntimeError, match="VM-local"):
            handoff.guest_engine(engine._replace(argv=changed))
    assert not checked
    handoff.guest_engine(engine)
    assert checked == [True]
