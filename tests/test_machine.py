"""Daodan's Linux machine as its page sees it (`daodan/core/machine.py`), and how far an analyzer's container is.

    python -B -m pytest -q -p no:cacheprovider tests/test_machine.py

No WSL and no container: `wsl.exe` is a function of the test that answers as the real one was seen to (25 December
2026, Kiri 0.3.2), but for the engine's lock, which is the real one on Windows."""
import contextlib
import json
import os
import subprocess
import sys
import threading
import types
from pathlib import Path

import pytest

from daodan.core import app, container, engine_pass, machine, mcp_service
from daodan.core.dynamic import clang, dotnet, go, javascript, python, rust
from daodan.core.indexers import jvm
from daodan.core.pipeline import events

BOX, PROXY = "daodan-0123456789ab", "daodan-proxy-0123456789ab"
MEMORY = "MemTotal:        2000000 kB\nMemAvailable:    1500000 kB\n"
LISTED = [{"Names": BOX, "State": "running", "Image": "python:3.13@sha256:aa", "CreatedAt": "2026-12-25 14:29:08 +0000 UTC"},
          {"Names": PROXY, "State": "exited", "Image": "python:3.13-alpine", "CreatedAt": "soon"}]
USED = [{"Name": BOX, "CPUPerc": "99.99%", "MemPerc": "0.19%", "MemUsage": "504KiB / 256MiB", "NetIO": "1.2GB / 3MB",
         "BlockIO": "2.5MB / 0B"}]


class Wsl:
    """`wsl.exe`: which distributions run, what a reading of Daodan's answers, and every command it was given."""

    def __init__(self):
        self.running, self.given = [container.DISTRO], []
        self.answer = self.reading(LISTED, USED)

    @staticmethod
    def reading(listed, used):
        rows = lambda some: some if isinstance(some, str) else "".join(json.dumps(row) + "\n" for row in some)
        return f"{MEMORY}{machine.MARK}\n{rows(listed)}{machine.MARK}\n{rows(used)}"

    def __call__(self, *args, timeout=120):
        self.given.append(args)
        if args[0] == "--list":
            return subprocess.CompletedProcess(args, 0, "\n".join(self.running).encode(), b"")
        if args[0] == "--terminate":
            self.running = [name for name in self.running if name != args[1]]
            return subprocess.CompletedProcess(args, 0, b"", b"")
        if isinstance(self.answer, Exception):
            raise self.answer
        return subprocess.CompletedProcess(args, 0, self.answer.encode(), b"")

    def entered(self) -> int:
        """How many commands were run in the distribution: each would turn it on."""
        return sum(args[0] == "-d" for args in self.given)


@pytest.fixture
def wsl(tmp_path, monkeypatch):
    one, home = Wsl(), tmp_path / "kiri"
    home.mkdir()
    monkeypatch.setattr(machine, "os", types.SimpleNamespace(name="nt"))
    monkeypatch.setattr(machine, "FRESH", -1)  # each reading of a test is a new one
    monkeypatch.setattr(container, "unavailable", lambda: None)
    monkeypatch.setattr(container, "engine_home", lambda: home)
    monkeypatch.setattr(container, "volume_registry", lambda: tmp_path / "registry")
    monkeypatch.setattr(container, "wsl_program", lambda: "wsl.exe")
    monkeypatch.setattr(container, "wsl", one)
    monkeypatch.setattr(container, "registered_distros", lambda: ("Ubuntu", {container.DISTRO: str(tmp_path)}))
    return one


def held(phase="prepare", private=False, pid=None) -> None:
    """What a run in course says of its container."""
    container.record_volumes(container.volume_registry() / "0123456789ab.json", "fake", pid or os.getpid(), [],
                             containers=[BOX, PROXY], phases={BOX: {"phase": phase, "private": private}})


def test_a_reading_says_what_each_container_is_for_and_uses(wsl):
    held()
    found = machine.Machine().read()
    assert (found["state"], found["busy"]) == ("on", False)
    assert found["memory"] == {"total": 2000000 * 1024, "used": 500000 * 1024}
    box, proxy = found["containers"]
    assert box == {"name": BOX, "role": "phase", "phase": "prepare", "state": "running", "image": "python:3.13",
                   "since": "2026-12-25T14:29:08+00:00", "readable": True, "cpu": 99.99, "memory": 0.19,
                   "memory_used": "504KiB / 256MiB", "network": "1.2GB / 3MB", "disk": "2.5MB / 0B"}
    assert (proxy["role"], proxy["readable"], proxy["since"], "cpu" in proxy) == ("proxy", False, None, False)


def test_a_reading_says_for_how_long_nothing_moved_in_the_containers_that_run(wsl, monkeypatch):
    """Whatever tool works in them: only the CPU, the network and the disk of the container are read."""
    clock = [1000.0]
    monkeypatch.setattr(machine.time, "monotonic", lambda: clock[0])
    held()

    def used(cpu="0.00%", network="1.2GB / 3MB", disk="2.5MB / 0B"):
        wsl.answer = wsl.reading(LISTED, [{**USED[0], "CPUPerc": cpu, "NetIO": network, "BlockIO": disk}])

    def after(seconds):
        clock[0] += seconds
        return one.read()["quiet"]
    one = machine.Machine()
    assert one.read()["quiet"] == 0  # its first reading finds it at work
    used()
    assert (after(10), after(30)) == (0, 30)  # still since the first reading that found it so
    used(network="1.3GB / 3MB")
    assert after(5) == 0  # it downloads
    assert after(40) == 40
    used(disk="2.5MB / 4kB")
    assert after(5) == 0  # it writes
    used(cpu="1.50%", disk="2.5MB / 4kB")
    assert after(50) == 0  # it computes
    used(disk="2.5MB / 4kB")
    assert after(20) == 0
    # Nobody read it meanwhile: what happened is not known, nor whether it works, until a minute passes with no movement.
    assert (after(machine.APART + 1), after(40), after(20), after(5)) == (None, None, 60, 65)
    for figures in ([], [{"Name": BOX, "CPUPerc": "--", "MemPerc": "--", "MemUsage": "-- / --", "NetIO": "--", "BlockIO": "--"}]):
        wsl.answer = wsl.reading(LISTED, figures)  # no figures of it, or `docker stats`'s dashes: never said to be still
        assert (after(10), after(10)) == (None, None)
        shown = next(box for box in one.read()["containers"] if box["name"] == BOX)
        assert not any(shown.get(key) for key in ("cpu", "memory_used", "network", "disk"))
    wsl.answer = wsl.reading([LISTED[1]], [])  # none runs
    assert (after(10), after(10)) == (None, None)


def test_the_bytes_that_keep_a_connection_alive_do_not_hide_a_container_that_stands_still(monkeypatch):
    """A network is never silent. A container that only slept received 70 bytes now and then (Daodan's own Kiri on Modal,
    25 December 2026), and a hung `npm install` sends a probe a second on each of its connections."""
    clock = [1000.0]
    monkeypatch.setattr(machine.time, "monotonic", lambda: clock[0])

    def figure(count):  # as `docker stats` writes it: three digits
        power = next(power for power in range(4) if count < 1000 ** (power + 1))
        return f"{count / 1000 ** power:.3g}{['', 'k', 'M', 'G'][power]}B"

    def quiet(received, seconds=600, every=3):
        """What each reading says while the container has received `received(seconds passed)` bytes."""
        found, one, start = [], machine.Machine(), clock[0]
        while (passed := clock[0] - start) <= seconds:
            found.append(one._quiet([{"name": BOX, "state": "running", "cpu": 0.0, "disk": "69.6kB / 0B",
                                      "network": f"{figure(received(passed))} / 0B"}]))
            clock[0] += every
        clock[0] += machine.APART + 1
        return found
    asleep = [(0, 266), (2, 516), (5, 586), (12, 656), (28, 726)]
    for before in (0, 137_490, 5_234_950):  # the last ones: 70 bytes more change the last digit
        slept = quiet(lambda passed: before + max(count for at, count in asleep if at <= passed))
        assert slept == [None] * 20 + list(range(60, 601, 3))  # not said to work in the first minute either
    for connections in (1, 5, 15):  # a hung npm: a probe of 66 bytes and its answer, a second
        assert quiet(lambda passed: 30_000 + 132 * connections * passed)[-1] == 600
        assert quiet(lambda passed: 30_000 + 132 * connections * passed, every=50)[-1] == 600
    slow = quiet(lambda passed: 10_000 * passed)
    assert slow[0] is None and max(filter(None, slow)) < 60  # a slow download is not said to be still
    assert None not in slow[10:]  # and works from the first 300 kB on
    assert quiet(lambda passed: 5_200 + 400_000 * (passed >= 540))[180:182] == [0, 3]  # nor one that starts again


def test_reading_a_machine_that_is_off_starts_nothing(wsl):
    wsl.running = ["kiri", "Ubuntu"]  # the user's own, `kiri` among them
    assert machine.Machine().read()["state"] == "off"
    assert wsl.given == [("--list", "--running", "--quiet")]


def test_a_distribution_that_runs_with_no_engine_is_off_and_is_left_to_go_off_by_itself(wsl):
    """A run turned it off between the two commands of a reading, whose second one turned it on again: entering it at
    each reading would keep it on for as long as the page is open."""
    wsl.answer = Wsl.reading(machine.NO_ENGINE + "\n", "")
    one = machine.Machine()
    assert [one.read()["state"] for _ in range(3)] == ["off"] * 3 and wsl.entered() == 1
    wsl.running = []
    assert one.read()["state"] == "off"
    wsl.running, wsl.answer = [container.DISTRO], Wsl.reading(LISTED, USED)  # an analysis turned it on since
    assert one.read()["state"] == "on"


def test_a_machine_that_does_not_answer_or_goes_off_meanwhile_is_a_state(wsl):
    one = machine.Machine()
    wsl.answer = subprocess.TimeoutExpired("wsl.exe", 20)
    seen = one.read()
    assert seen == {"state": "no_answer", "busy": False, "disk": seen["disk"], "containers": []}
    wsl.answer = MEMORY
    assert one.read()["state"] == "no_answer"

    def off(*args, timeout=120):
        answer = Wsl.__call__(wsl, *args, timeout=timeout)
        if args[0] == "-d":
            wsl.running = []
        return answer
    container.wsl = off  # put back by the fixture's monkeypatch
    assert one.read()["state"] == "off"


def test_whoever_asks_soon_after_shares_one_reading(wsl, monkeypatch):
    monkeypatch.setattr(machine, "FRESH", 60)
    one = machine.Machine()
    assert one.read() is one.read() and wsl.entered() == 1


@pytest.mark.skipif(os.name != "nt", reason="the engine's lock is Windows's")
def test_the_lock_is_read_and_never_taken(tmp_path):
    assert machine._busy(tmp_path) is False
    taken = container.engine_lock(tmp_path)
    try:
        assert machine._busy(tmp_path) is True and container.engine_lock(tmp_path) is None
    finally:
        taken.close()
    assert machine._busy(tmp_path) is False


@pytest.fixture
def docker(monkeypatch):
    """`docker logs`, run in the distribution: what it prints, and whether it was asked."""
    said = types.SimpleNamespace(text=b"", code=0, asked=0)

    def run(argv, **options):
        said.asked += 1
        assert argv[-4:] == ["logs", "--tail", str(container.LOG_READ), BOX]
        return subprocess.CompletedProcess(argv, said.code, said.text)
    monkeypatch.setattr(machine.subprocess, "run", run)
    return said


def test_the_lines_of_a_container_pass_the_check_of_the_secrets(wsl, docker):
    held()
    key = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"  # invented
    docker.text = f"\x1b[32mResolved 12 packages\x1b[0m\n{key}\n".encode()
    found = machine.Machine().log(BOX)
    assert found["state"] == "shown" and found["text"].startswith("Resolved 12 packages\n") and key not in found["text"]


def test_the_lines_that_say_how_far_a_tool_is_leave_room_for_what_it_prints(wsl, docker):
    """The page says the count in its own words. Where nothing else is left the lines stay: the container did print."""
    held()
    count = b"DAODAN-PROGRESS 0 tasks 1 9\n"
    docker.text = b"> Task :compileJava\n" + count + b"warning: [deprecation]\n" + count
    assert machine.Machine().log(BOX) == {"state": "shown", "text": "> Task :compileJava\nwarning: [deprecation]"}
    docker.text = count * 2
    assert machine.Machine().log(BOX) == {"state": "shown", "text": (count * 2).decode()}


def test_lines_that_cannot_be_checked_or_belong_to_no_run_are_never_read(wsl, docker, monkeypatch):
    one = machine.Machine()
    assert one.log(BOX) == {"state": "private"}  # no run says anything of it: a run that ended, or an older Daodan's
    held(private=True)
    assert one.log(BOX) == {"state": "private"} and machine.Machine().read()["containers"][0]["readable"] is False
    held()
    assert one.log(PROXY) == {"state": "private"} and one.log("projectdb") == {"state": "gone"}
    wsl.running = []
    assert one.log(BOX) == {"state": "gone"}  # off: asking would turn it on
    assert docker.asked == 0 and wsl.entered() == 1
    wsl.running, docker.code = [container.DISTRO], 1
    assert one.log(BOX) == {"state": "gone"}
    docker.code = 0
    monkeypatch.setattr(container, "_checked_output", lambda items, hide, gaps: None)
    assert one.log(BOX) == {"state": "withheld"}


def test_a_run_whose_process_ended_says_nothing_of_its_container(wsl):
    held(pid=2**22 + 1)
    assert machine._phases() == {}


@pytest.mark.skipif(os.name != "nt", reason="the engine's lock is Windows's")
def test_an_operation_of_another_version_of_kiri_is_seen_too(tmp_path):
    old, new = tmp_path / "0.3.2", tmp_path / "0.4.0"
    old.mkdir()
    taken = container.engine_lock(old)
    try:
        assert machine._busy(new) is True and container.engine_lock(new) is None
    finally:
        taken.close()
    assert machine._busy(new) is False


@pytest.mark.skipif(os.name == "nt", reason="Windows's own lock is in the test above")
def test_the_lock_of_windows_is_that_of_every_version_or_none(tmp_path, monkeypatch):
    import fcntl
    monkeypatch.setitem(sys.modules, "msvcrt", types.SimpleNamespace(
        LK_NBLCK=2, locking=lambda fd, mode, size: fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)))
    old, new = tmp_path / "0.3.2", tmp_path / "0.4.0"
    old.mkdir()
    container.engine_lock(old).close()
    new.mkdir()
    for first, second in ((old, new), (new, old)):
        taken = container.engine_lock(first)
        assert taken is not None and container.engine_lock(second) is None
        taken.close()


def test_a_machine_on_since_before_an_update_goes_off(wsl, lock):
    """The new version's home comes with its first analysis: the distribution is the same one."""
    container.engine_home().rmdir()
    machine.Machine().stop()
    assert wsl.running == [] and wsl.given == [("--terminate", container.DISTRO)]


@pytest.fixture
def lock(monkeypatch):
    """The engine's lock: `held` while an operation has it."""
    one = types.SimpleNamespace(held=False, closed=0)
    one.close = lambda: setattr(one, "closed", one.closed + 1)
    monkeypatch.setattr(container, "engine_lock", lambda home: None if one.held else one)
    monkeypatch.setattr(machine, "_busy", lambda home: one.held)
    return one


def test_the_person_turns_it_on_and_off_and_closing_the_app_turns_off_only_that(wsl, lock, monkeypatch):
    wsl.running, kept = [], []

    def own_engine(kept_=False, **options):
        kept.append(options)
        wsl.running = [container.DISTRO]
    monkeypatch.setattr(container, "own_engine", own_engine)
    one = machine.Machine()
    one.close()
    assert wsl.given == []  # nothing was turned on from here
    one.start()
    assert kept == [{"kept": True}] and one.read()["state"] == "on"
    lock.held = True  # an analysis took it over
    one.close()
    assert wsl.running == [container.DISTRO] and one.read()["state"] == "on"  # it stays the analysis's
    lock.held = False
    one.stop()
    assert one.read()["state"] == "off" and lock.closed == 1
    one.start()
    one.close()
    assert wsl.running == [] and lock.closed == 2


def test_the_person_turns_it_off_with_whatever_works_in_it(wsl, lock, monkeypatch):
    """Another operation of Daodan holds it: it goes off all the same, and the distribution stays registered, since
    removing it is for who holds the lock."""
    monkeypatch.setattr(container, "registered_distros", lambda: (container.DISTRO, {}))
    lock.held = True
    machine.Machine().stop()
    assert wsl.running == [] and wsl.given == [("--terminate", container.DISTRO)] and lock.closed == 0


def test_turning_it_off_never_waits_for_a_reading_and_the_reading_is_not_kept(wsl, lock, monkeypatch):
    """A machine that does not answer holds each reading for `ANSWER` seconds, and the page asks again and again."""
    monkeypatch.setattr(machine, "FRESH", 60)
    begun, go, read = threading.Event(), threading.Event(), []

    def slow(*args, timeout=120):
        if args[0] == "-d":
            begun.set()
            assert go.wait(10)
        return wsl(*args, timeout=timeout)
    monkeypatch.setattr(container, "wsl", slow)
    one = machine.Machine()
    reading = threading.Thread(target=lambda: read.append(one.read()["state"]))
    reading.start()
    assert begun.wait(10)
    stopping = threading.Thread(target=one.stop)
    stopping.start()
    stopping.join(5)
    waited, off = stopping.is_alive(), wsl.running == []
    go.set()
    reading.join(10)
    stopping.join(10)
    assert (waited, off, read) == (False, True, ["on"])  # what the reading saw before, told to who asked then
    assert one.read()["state"] == "off"  # and never again


def test_a_machine_wsl_leaves_on_is_said(wsl, lock, monkeypatch):
    def refused(*args, timeout=120):
        return subprocess.CompletedProcess(args, 1, b"", b"access denied") if args[0] == "--terminate" else wsl(*args)
    monkeypatch.setattr(container, "wsl", refused)
    with pytest.raises(container.Gap, match="access denied"):
        machine.Machine().stop()
    assert lock.closed == 1


def test_a_wsl_that_never_answers_is_a_cause_and_not_an_internal_error(wsl, lock, monkeypatch):
    def late(*args, **options):
        raise subprocess.TimeoutExpired("wsl.exe", 120)
    monkeypatch.setattr(container, "wsl", late)
    monkeypatch.setattr(container, "own_engine", late)
    one = machine.Machine()
    for turn in (one.stop, one.start):
        with pytest.raises(container.Gap, match="did not answer within 120 seconds"):
            turn()
    assert lock.closed == 1


def test_while_it_is_turned_on_whoever_reads_is_told_so_at_once(wsl, lock, monkeypatch):
    held()
    begun, go = threading.Event(), threading.Event()
    monkeypatch.setattr(container, "own_engine", lambda kept: (begun.set(), go.wait(10)))
    one = machine.Machine()
    turning = threading.Thread(target=one.start)
    turning.start()
    assert begun.wait(10)
    assert (one.read()["state"], one.log(BOX)["state"], wsl.given) == ("starting", "gone", [])
    go.set()
    turning.join(10)
    assert one.read()["state"] == "on"


def test_an_engine_that_cannot_start_says_why_and_leaves_the_machine_readable(wsl, monkeypatch):
    def refused(kept):
        raise container.Gap("100 MB free", "free space")
    monkeypatch.setattr(container, "own_engine", refused)
    one = machine.Machine()
    with pytest.raises(container.Gap, match="100 MB free"):
        one.start()
    assert one.read()["state"] == "on"


def test_elsewhere_than_windows_the_page_says_why_there_is_no_machine(monkeypatch):
    monkeypatch.setattr(machine, "os", types.SimpleNamespace(name="posix"))
    monkeypatch.setattr(container, "unavailable", lambda: None)
    assert machine.Machine().read() == {"state": "unavailable", "cause": machine.NOT_HERE[0], "remedy": machine.NOT_HERE[1]}
    with pytest.raises(container.Gap):
        machine.Machine().start()


# -- the engine and the registry ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("kept", [True, False])
def test_an_engine_turned_on_by_hand_leaves_its_lock_free_and_stop_ends_nothing(tmp_path, monkeypatch, kept):
    given, lock = [], types.SimpleNamespace(closed=False)
    lock.close = lambda: setattr(lock, "closed", True)
    daemon = types.SimpleNamespace(poll=lambda: None, wait=lambda timeout=None: 0, terminate=lambda: None, kill=lambda: None)
    home = tmp_path / "home"
    monkeypatch.setattr(container, "os", types.SimpleNamespace(**{**vars(os), "name": "nt"}))
    monkeypatch.setattr(container, "engine_home", lambda: home)
    monkeypatch.setattr(container, "wsl_program", lambda: "wsl.exe")
    monkeypatch.setattr(container, "wsl_executable", lambda: "wsl.exe")
    monkeypatch.setattr(container, "wsl", lambda *args, timeout=120: given.append(args)
                        or subprocess.CompletedProcess(args, 0, b"", b""))
    monkeypatch.setattr(container, "engine_lock", lambda folder: lock)
    monkeypatch.setattr(container, "ensure_distro", lambda folder: (False, "1"))
    monkeypatch.setattr(container, "cli", lambda *args, **options: subprocess.CompletedProcess(args, 0, b"linux\n", b""))
    monkeypatch.setattr(container.shutil, "disk_usage", lambda folder: types.SimpleNamespace(free=2**40))
    monkeypatch.setattr(container.subprocess, "Popen", lambda *args, **options: daemon)
    engine = container.own_engine(kept=kept)
    before = len(given)
    assert lock.closed is kept
    engine.stop()
    assert (("--terminate", container.DISTRO) in given[before:]) is not kept and lock.closed


def test_the_run_says_the_phase_of_its_container_until_it_is_removed(tmp_path):
    entry = tmp_path / "one.json"
    mark = container.HELD.set((entry, {"engine": "fake", "pid": os.getpid(), "names": [], "images": [], "containers": [],
                                       "networks": []}))
    try:
        container.hold_phase(BOX, "prepare", False)
        written = json.loads(entry.read_text(encoding="utf-8"))
        assert (written["containers"], written["phases"]) == ([BOX], {BOX: {"phase": "prepare", "private": False}})
        container.forget_container(BOX)
        container.hold("containers", PROXY)
        assert "phases" not in json.loads(entry.read_text(encoding="utf-8"))
    finally:
        container.HELD.reset(mark)


# -- the app's routes ---------------------------------------------------------------------------------------------------

def test_turning_the_machine_off_ends_the_analysis_that_works_in_it(tmp_path, monkeypatch, wsl, lock):
    one = app.App(tmp_path / "work", {})
    monkeypatch.setattr(one, "_notify", lambda: None)
    run = tmp_path / "runs" / "r1"
    run.mkdir(parents=True)
    (run / "state.json").write_text("{}", encoding="utf-8")
    one.service, one.context = types.SimpleNamespace(root=tmp_path), {"run_id": "r1", "path": str(tmp_path)}
    monkeypatch.setattr(app, "resolve_run_snapshot", lambda folder, state: folder / "snapshot.sqlite")
    state, stopped = {"state": "running"}, []

    def stop_pass(manifest, reason):
        stopped.append((manifest.name, reason))
        state["state"] = "stopped"
        return {"stopped": True, "state": "stopped", "pid": 1}
    monkeypatch.setattr(engine_pass, "pass_state", lambda manifest: state)
    monkeypatch.setattr(engine_pass, "stop_pass", stop_pass)
    assert one.machine_state({})["analysis"] is True
    answer = one.machine_stop({})
    assert stopped == [("snapshot.sqlite", app.STOPPED)] and (answer["state"], answer["analysis"]) == ("off", False)
    words = Path(__file__).parents[1] / "viewer" / "app" / "plan.ts"
    assert f"'the analysis was stopped: {app.STOPPED}'" in words.read_text(encoding="utf-8")  # the cause `stop_pass` writes


def test_an_analysis_that_does_not_end_keeps_the_machine_on_no_longer(tmp_path, monkeypatch, wsl, lock):
    one = app.App(tmp_path / "work", {})
    one.service = one.context = types.SimpleNamespace()
    monkeypatch.setattr(one, "_notify", lambda: None)
    monkeypatch.setattr(one, "_analysing", lambda: True)
    monkeypatch.setattr(one, "_manifest", lambda service, context: tmp_path)
    monkeypatch.setattr(engine_pass, "stop_pass", lambda manifest, reason: {
        "stopped": False, "state": "running", "reason": "could not stop pid 1"})
    with pytest.raises(ValueError, match="could not stop pid 1"):
        one.machine_stop({})
    assert wsl.running == []


def test_a_start_that_is_refused_says_its_cause_and_its_remedy(tmp_path, monkeypatch, wsl):
    def refused(kept):
        raise container.Gap("the engine is busy", "wait until it ends")
    monkeypatch.setattr(container, "own_engine", refused)
    with pytest.raises(ValueError, match="the engine is busy: wait until it ends"):
        app.App(tmp_path / "work", {}).machine_start({})


# -- how far an analyzer's container is ---------------------------------------------------------------------------------

def test_the_phases_of_an_analyzer_reach_the_state_without_moving_its_count(tmp_path):
    """The stage writes the journal the pass writes too: the bar of the step keeps its count, and what the analyzer
    does now is beside it; what the container prints never is."""
    manifest, spec = tmp_path / "snapshot.sqlite", types.SimpleNamespace(name="scip-python")
    bus = events.Bus(manifest.with_name(events.JOURNAL))
    bus.progress(engine_pass.STEP, 0, 2, analyzer="scip-python")
    with engine_pass._phases_said(spec, manifest):
        said = container.phase_listener()
        said("prepare", None)
        said("prepare", b"password=invented\nDownloading torch (846 MiB)\n")
        said("execute", None)
    assert container.phase_listener() is None
    recorded, _ = events.read(manifest.with_name(events.JOURNAL))
    assert "invented" not in json.dumps(recorded)
    assert [event["data"].get("within") for event in recorded] == [
        None, {"phase": "prepare"}, {"phase": "execute"}]
    told = mcp_service.MapService._progress(recorded)
    assert (told["done"], told["total"], told["analyzer"]) == (0, 2, "scip-python")
    assert told["within"] == {"at": recorded[-1]["at"], "phase": "execute"}
    bus.progress(engine_pass.STEP, 1, 2, analyzer="scip-go")  # the next analyzer: what the last one did is over
    assert "within" not in mcp_service.MapService._progress(events.read(manifest.with_name(events.JOURNAL))[0])


TESTED = {
    clang: {"runner": "meson", "argv": ["meson", "test"], "build": "meson"},
    dotnet: {"runner": "dotnet test", "argv": ["dotnet", "test"], "project": "shop.csproj"},
    go: {"runner": go.RUNNER, "argv": go.ARGV},
    javascript: {"runner": "vitest", "argv": ["npm", "run", "test"], "script": False, "declared_in": "package.json"},
    python: {"runner": "pytest", "argv": ["-m", "pytest"], "env": None, "manager": None, "install": False},
    rust: {"runner": "cargo", "argv": ["cargo", "test"]},
}


@pytest.mark.parametrize("tool", [*TESTED, jvm], ids=lambda module: module.__name__.rpartition(".")[2])
def test_a_build_and_the_tests_keep_the_listener_of_who_asked_for_them(tmp_path, monkeypatch, tool):
    """Each reads the status of its commands in a scope of its own, which once hid the page's listener: the phases and
    how far the tool is would reach nobody. Java's tests run through the build of its index (`jvm.run`)."""
    heard = []

    def run_in_container(*args, **options):
        heard.append(container.phase_listener())
        raise container.Gap("stop here", "")
    monkeypatch.setattr(container, "run_in_container", run_in_container)
    project, work = tmp_path / "project", tmp_path / "work"
    project.mkdir()
    listener = lambda phase, chunk: None
    with container.phase_reporting(listener), contextlib.suppress(container.Gap):
        if tool is jvm:
            jvm.run(project, work, "true", "true", memory=2**30)
        else:
            tool.observe(project, {"runs": [{"root": ".", **TESTED[tool]}], "gaps": []}, work)
    assert heard == [listener]


# -- the figures of a real container (docs/development.md, «Real proofs») ----------------------------------------------

FETCH = '''import json, os, tempfile, time, urllib.request
for name in ("scipy", "pandas", "numpy", "pyarrow"):
    with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/json", timeout=60) as listed:
        files = json.load(listed)["urls"]
    url = next(one["url"] for one in files if "manylinux" in one["filename"] and "x86_64" in one["filename"])
    with urllib.request.urlopen(url, timeout=300) as source, tempfile.NamedTemporaryFile() as kept:
        while chunk := source.read(2**20):
            kept.write(chunk)
            time.sleep(0.2)  # about 25 seconds in all: several readings on any network
        kept.flush()
        os.fsync(kept.fileno())
    print("fetched", name, flush=True)
'''


@pytest.mark.skipif(os.environ.get("DAODAN_CONTAINER_SMOKE") != "1", reason="set DAODAN_CONTAINER_SMOKE=1 to run a real container")
def test_the_figures_of_a_real_container_move_while_it_downloads_and_stop_while_it_sleeps(tmp_path):
    """What the page reads of the engine, on Daodan's own Kiri: the received bytes of the container that downloads grow
    behind Daodan's proxy, and while it only sleeps nothing is seen to move. The readings are printed for the record."""
    import time
    from daodan.core import preparation
    project = tmp_path / "project"
    project.mkdir()
    (project / "fetch.py").write_text(FETCH, encoding="utf-8")
    one, readings, over = machine.Machine(), [], threading.Event()
    form = ("--format", "{{json .}}")

    def read(engine):
        while not over.wait(2):
            with contextlib.suppress(OSError, subprocess.TimeoutExpired):
                listed = container.cli(engine, "ps", "-a", "--no-trunc", *form, timeout=30).stdout.decode("utf-8", "replace")
                used = container.cli(engine, "stats", "--no-stream", *form, timeout=30).stdout.decode("utf-8", "replace")
                boxes = [box for box in machine._containers(listed, used) if box["state"] == "running"]
                figures = [(box["name"], box["role"], *map(box.get, ("cpu", "network", "disk", "memory_used"))) for box in boxes]
                readings.append((one._quiet(boxes), figures))
                print("READING", time.strftime("%H:%M:%S"), *readings[-1], flush=True)

    with container.lease() as engine:
        reader = threading.Thread(target=read, args=(engine,))
        reader.start()
        try:
            seen = container.run_in_container(project, ["sleep", "40"], prepare=["/usr/bin/python3", "fetch.py"],
                                              engine=engine, keep_engine=True, image=preparation.IMAGE,
                                              out_dir=tmp_path / "out", registries=("pypi.org", "files.pythonhosted.org"),
                                              timeout=120, prepare_timeout=600)
        finally:
            over.set()
            reader.join(60)
    assert seen.get("exit_code") == 0, seen
    received: dict[str, set] = {}
    for name, _role, _cpu, network, *_ in (row for _, boxes in readings for row in boxes if row[1] == "phase"):
        received.setdefault(name, set()).add((network or "").split(" / ")[0])
    assert max(map(len, received.values()), default=0) > 3, readings  # the figure of the one that downloads moved
    assert max(quiet or 0 for quiet, _ in readings) >= 30, readings  # and the sleep of 40 seconds was seen as one


@pytest.mark.skipif(os.environ.get("DAODAN_CONTAINER_SMOKE") != "1" or os.name != "nt",
                    reason="set DAODAN_CONTAINER_SMOKE=1 on a Windows with WSL 2")
def test_the_real_machine_is_turned_on_and_off_by_hand_and_an_analysis_takes_it_over(monkeypatch):
    """The page's two buttons on Daodan's own distribution. WSL turns off by itself one in which nothing works: what a
    person turned on is still on after a minute and a half. The user's own distributions are never started: each
    command that Daodan gives WSL names its own. What else runs proves nothing: a hosted Windows starts the user's by
    itself (benchmarks/wsl-neighbour)."""
    import time
    one, given = machine.Machine(), []

    class Told(subprocess.Popen):
        def __init__(self, args, *rest, **options):
            given.append([str(word) for word in args])
            super().__init__(args, *rest, **options)
    monkeypatch.setattr(subprocess, "Popen", Told)

    def state():
        time.sleep(machine.FRESH + 1)
        found = one.read()
        running = container.wsl("--list", "--running", "--quiet").stdout.decode("utf-8", "replace").split()
        print("MACHINE", time.strftime("%H:%M:%S"), found, running, flush=True)
        asked = [words[1:3] for words in given if words[0] == container.wsl_program()]
        assert asked and all(words[0] == "--list" or words[1] == container.DISTRO for words in asked), asked
        return found["state"], found["busy"], container.DISTRO in running
    on, off = ("on", False, True), ("off", False, False)
    try:
        one.start()
        assert state() == on
        time.sleep(90)
        assert state() == on
        one.stop()
        assert state() == off
        one.start()
        with container.lease() as engine:  # the next analysis
            one.close()  # the App ends: the machine is the analysis's
            assert state() == ("on", True, True)
            assert container.cli(engine, "version", timeout=30).returncode == 0
        assert state() == off
        one.start()
        one.close()
        assert state() == off
    finally:
        container.wsl("--terminate", container.DISTRO)
