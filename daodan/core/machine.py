"""Daodan's Linux machine as a person sees it: on or off, what its containers use, what they print, turned on and off by
hand. On Windows it is the WSL 2 distribution of Daodan's Kiri (`container.DISTRO`), never another one of the user's.

Reading starts nothing: a distribution that is off is only listed, since any command in it would turn it on, and the
engine's own lock is read, never taken (`_busy`). One command gives a whole reading (`READ`): Kiri's `docker ps` and `docker stats` and the
kernel's `/proc/meminfo`. Several `wsl.exe` at once were seen to answer late or not at all (25 December 2026), so the
callers share one reading (`Machine.read`) and one that does not answer is a state, never an error of the page.

What a container prints is read only where the run that made it says it holds no private value
(`container.hold_phase`), and passes the same check as every output (`container._checked_output`).
"""
from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path

from daodan.core import container, engine_pass, tool_progress
from daodan.core.engine_tools import _meminfo

ANSWER = 20  # seconds a reading waits
FRESH = 3  # seconds a reading is good for whoever asks next
IDLE_CPU = 1  # percent of a core: under it a container is taken as doing nothing with the CPU
# Bytes received and sent in a minute: under them nothing is downloaded. A hung download still keeps its connections
# alive: npm sends a probe a second on each (15 at most), 120 kB a minute, up to twice that in Daodan's proxy.
IDLE_BYTES = 300_000
APART = 60  # seconds between two readings: past them what happened in between is not known
MARK = "@@daodan-part"  # between the parts of a reading
CLI = f"{container.DOCKER} -H {container.SOCKET}"
NO_ENGINE = "@@daodan-no-engine"  # in the place of the containers: the distribution runs, Kiri's daemon does not
READ = (f"cat /proc/meminfo; echo {MARK}; {CLI} ps -a --no-trunc --format '{{{{json .}}}}' || echo {NO_ENGINE}; "
        f"echo {MARK}; {CLI} stats --no-stream --format '{{{{json .}}}}'")
NOT_HERE = ("Daodan's Linux machine is a WSL 2 distribution of Windows: on this system the engine runs only while an "
            "analysis does", "open the page while an analysis runs commands to follow its steps")


def _on() -> bool:
    """Whether the distribution runs. `--list --running` starts nothing."""
    listed = container.wsl("--list", "--running", "--quiet", timeout=ANSWER).stdout.decode("utf-8", "replace")
    return container.DISTRO in listed.split()


def _busy(home: Path) -> bool:
    """Whether an operation holds the engine now. Windows refuses to read a byte another one locked, in an empty file
    too: so the page never takes the lock, which would turn away an analysis that asks for it in that instant."""
    for path in container.engine_locks(home):
        try:
            with path.open("rb") as lock:
                lock.read(1)
        except FileNotFoundError:
            continue
        except OSError:
            return True
    return False


def _rows(text: str) -> list[dict]:
    """The JSON lines of a `docker` listing; a line of its own words is no row."""
    rows = []
    for line in text.splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            rows.append(row)
    return rows


def _percent(text) -> float | None:
    try:
        return float(str(text).rstrip("%"))
    except ValueError:
        return None


def _figure(text) -> str | None:
    """A figure of `docker stats`; it writes `--` for one it has not, as for a container that is starting or ending."""
    return None if not text or str(text).startswith("--") else str(text)


def _bytes(text) -> float:
    """The bytes of a figure of `docker stats` (`1.2GB / 3MB`), both sides together. It has no form with plain numbers."""
    return sum(float(number) * 1000 ** " kMGT".index(unit or " ")
               for number, unit in re.findall(r"([\d.]+)([kMGT]?)B", text or ""))


def _instant(text) -> str | None:
    """`docker ps`'s `CreatedAt` (`2026-12-25 14:10:08 +0000 UTC`) as an ISO instant."""
    try:
        return datetime.strptime(" ".join(str(text).split()[:3]), "%Y-%m-%d %H:%M:%S %z").isoformat()
    except ValueError:
        return None


def _phases() -> dict[str, dict]:
    """What the runs in course say of their containers (`container.hold_phase`), by name."""
    found: dict[str, dict] = {}
    folder = container.volume_registry()
    for entry in folder.glob("*.json") if folder.is_dir() else []:
        try:
            held = json.loads(entry.read_text(encoding="utf-8"))
            alive = engine_pass._pass_alive({"pid": held["pid"], "process_started": held.get("process_started")})
            phases = held.get("phases") or {}
            if alive:
                found.update({box: said for box, said in phases.items() if isinstance(said, dict)})
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            continue  # an entry being written, or an older one: its containers stay without words
    return found


def _role(name: str) -> str:
    """The part a container has in a run, by the name the run gave it (`container.RUN_NAME`); `phase` runs a step."""
    found = container.RUN_NAME.fullmatch(name)
    return "other" if found is None else found["kind"] or "phase"


def _containers(listed: str, used: str) -> list[dict]:
    use = {row.get("Name"): row for row in _rows(used)}
    phases, rows = _phases(), []
    for row in _rows(listed):
        name = str(row.get("Names") or "")
        now, said = use.get(name) or {}, phases.get(name) or {}
        rows.append({"name": name, "role": _role(name), "phase": said.get("phase"), "state": row.get("State"),
                     "image": str(row.get("Image") or "").partition("@")[0], "since": _instant(row.get("CreatedAt")),
                     "readable": said.get("private") is False,
                     **({"cpu": _percent(now.get("CPUPerc")), "memory": _percent(now.get("MemPerc")),
                         "memory_used": _figure(now.get("MemUsage")), "network": _figure(now.get("NetIO")),
                         "disk": _figure(now.get("BlockIO"))}
                        if now else {})})
    return rows


def _disk(home: Path) -> dict | None:
    """The bytes the distribution's disk takes on the PC and those left there: that file grows with what is downloaded."""
    try:
        folder = container.registered_distros()[1].get(container.DISTRO)
        used = sum(file.stat().st_size for file in Path(folder).glob("*.vhdx")) if folder else 0
        return {"used": used, "free": shutil.disk_usage(home).free, "drive": home.drive or str(home)}
    except OSError:
        return None


class Machine:
    """The machine for one App: its last reading, shared by whoever asks, and whether this App turned it on."""

    def __init__(self):
        self._lock = threading.Lock()  # one reading at a time
        self._turn = threading.Lock()  # one start or stop at a time; neither waits for a reading that gets no answer
        self._last: tuple[float, dict] | None = None
        self._turns = 0  # how many starts and stops ended: a reading begun before one is not kept
        self._turning: str | None = None  # `starting` or `stopping`, while a person's request is carried out
        self._by_hand = False
        # While no container moves (`_quiet`): what each wrote, its network's bytes and when they were taken (`at`), since
        # when none moves and when that was last read.
        self._still: dict | None = None
        self._moved = float("-inf")  # when a reading last saw one of them move
        self._empty = False  # the distribution runs with no engine: it goes off by itself if nothing is run in it

    def read(self) -> dict:
        """`state` (`on`, `off`, `starting`, `stopping`, `no_answer`, or `unavailable` with its cause and remedy), `busy`
        (an operation holds it), its memory, its disk, its containers with what each uses now, and for how long none of
        them moved (`_quiet`)."""
        if turning := self._turning:
            return {"state": turning, "containers": []}
        with self._lock:
            last, turns = self._last, self._turns
            if last is None or time.monotonic() - last[0] > FRESH:
                last = (time.monotonic(), self._read())
                if turning := self._turning:  # asked while it was read
                    return {"state": turning, "containers": []}
                if turns == self._turns:
                    self._last = last
            return last[1]

    def _read(self) -> dict:
        if gap := container.unavailable():
            return {"state": "unavailable", "cause": gap.cause, "remedy": gap.remedy}
        if os.name != "nt":
            return {"state": "unavailable", "cause": NOT_HERE[0], "remedy": NOT_HERE[1]}
        found: dict = {"containers": []}
        try:
            home = container.engine_home()
            found = {"busy": _busy(home), "disk": _disk(home) if home.is_dir() else None, "containers": []}
            running = _on()
            self._empty = self._empty and running and not found["busy"]
            if not running or self._empty:
                return {"state": "off", **found}
            answer = container.wsl(*container.distro_argv()[1:], "/bin/sh", "-c", READ, timeout=ANSWER)
            parts = answer.stdout.decode("utf-8", "replace").split(MARK)
            if len(parts) != 3:  # turned off while it was read, or no answer
                return {"state": "no_answer" if _on() else "off", **found}
        except container.Gap as gap:
            return {"state": "unavailable", "cause": gap.cause, "remedy": gap.remedy}
        except (OSError, subprocess.TimeoutExpired):
            return {"state": "no_answer", **found}
        if NO_ENGINE in parts[1] and not found["busy"]:
            # A run turned it off between the two commands, and the second one turned it on again: nothing more is run
            # in it, so WSL turns it off, and until then it is what the person sees it as.
            self._empty = True
            return {"state": "off", **found}
        try:
            memory = _meminfo(parts[0])
            found["memory"] = {"total": memory["MemTotal"], "used": memory["MemTotal"] - memory["MemAvailable"]}
        except (KeyError, ValueError, IndexError):
            pass  # the containers are read all the same
        boxes = _containers(parts[1], parts[2])
        return {"state": "on", **found, "containers": boxes, "quiet": self._quiet(boxes)}

    def _quiet(self, boxes: list[dict]) -> int | None:
        """The seconds in which no running container was seen using the CPU, the network or the disk, counted from
        the first reading that found them so: what tells a long step from a stuck one, whatever tool works in it. None
        while neither is known: none runs, `docker stats` gave no figures for one, or the first readings found them
        still and a minute has not passed.
        shortcut: its figures have three digits, so under 1 MB past the first 100 MB look still, and under 10 MB past
        the first GB. Read the kernel's counters if a slow download is ever said to be still."""
        now, working = time.monotonic(), [box for box in boxes if box["state"] == "running"]
        if not working or any(box.get("cpu") is None for box in working):
            self._still = None
            return None
        if any(box["cpu"] >= IDLE_CPU for box in working):
            self._still, self._moved = None, now
            return 0
        disk = {box["name"]: box.get("disk") for box in working}
        network = {box["name"]: _bytes(box.get("network")) for box in working}
        last = self._still if self._still and now - self._still["read"] <= APART else None
        moved = last is not None and (disk != last["disk"] or any(
            abs(network[name] - last["network"][name]) >= IDLE_BYTES for name in network))
        if moved:
            self._moved = now
        if moved or last is None:
            last = {"disk": disk, "network": network, "at": now, "since": now}
        elif now - last["at"] >= 60:
            last = {**last, "network": network, "at": now}  # the next minute is counted from here
        self._still = {**last, "read": now}
        quiet = round(now - last["since"])
        return quiet if quiet >= 60 or now - self._moved <= APART else None

    def log(self, name: str) -> dict:
        """The last lines `name` printed: `shown` with its `text`, or why not: `private` (its run holds values that only
        the run itself can hide, until the phase ends), `withheld` (the secret check did not pass it) or `gone`."""
        said = _phases().get(name)
        if said is None or _role(name) != "phase":
            return {"state": "private" if container.run_name(name, container.CONTAINERS) else "gone"}
        if said.get("private") is not False:
            return {"state": "private"}
        if self._turning:
            return {"state": "gone"}
        try:
            with self._lock:
                if not _on():
                    return {"state": "gone"}
                answer = subprocess.run([*container.distro_argv(), container.DOCKER, "-H", container.SOCKET, "logs",
                                         "--tail", str(container.LOG_READ), name], stdin=subprocess.DEVNULL,
                                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=ANSWER)
        except container.Gap:
            return {"state": "gone"}
        except (OSError, subprocess.TimeoutExpired):
            return {"state": "no_answer"}
        if answer.returncode:
            return {"state": "gone"}
        text = container.ANSI.sub("", answer.stdout.decode("utf-8", "replace"))
        text = tool_progress.unmarked(text).strip("\n") or text  # nothing but counts: it did print something
        checked = container._checked_output([text], None, [])
        return {"state": "withheld"} if checked is None else {"state": "shown", "text": checked[0]}

    def start(self) -> None:
        """Turn the machine on and leave it on: until `stop`, or the next analysis, which takes it over. A Gap says why
        it cannot, one that works for an analysis included."""
        if os.name != "nt" and container.unavailable() is None:
            raise container.Gap(*NOT_HERE)
        if gap := container.unavailable():
            raise gap
        with self._turned("starting"):
            container.own_engine(kept=True)
            self._by_hand = True

    @contextlib.contextmanager
    def _turned(self, state: str):
        """One request of a person at a time; whoever reads meanwhile is told `state`. A WSL that never answers is a Gap."""
        with self._turn:
            self._turning = state
            try:
                yield
            except subprocess.TimeoutExpired as late:
                raise container.Gap(f"WSL did not answer within {late.timeout:g} seconds",
                                    "try again; if it goes on, restart Windows") from late
            finally:
                self._turns += 1
                self._turning = self._last = None

    def stop(self, only_free: bool = False) -> None:
        """Turn the machine off with whatever works in it: the person's word (25 December 2026), so an operation that
        holds it loses its containers. `only_free`: nothing is done while one does. A Gap when WSL leaves it on."""
        with self._turned("stopping"):
            home = container.engine_home()
            if os.name != "nt" or not home.parent.is_dir():  # of any version: one on since before an update goes off too
                return
            lock = container.engine_lock(home)
            if lock is None and only_free:
                return
            try:
                self._by_hand = False
                ended = container.wsl("--terminate", container.DISTRO)
                if ended.returncode and _on():
                    said = (ended.stdout + ended.stderr).decode("utf-8", "replace").strip()
                    raise container.Gap(f"WSL did not turn {container.DISTRO} off: {said or ended.returncode}",
                                        f"wsl --terminate {container.DISTRO}")
                # As after an analysis: the user's own `wsl` never opens Daodan's distribution (`ensure_distro`).
                if lock is not None and container.registered_distros()[0] == container.DISTRO:
                    container.remove_distro()
            finally:
                if lock is not None:
                    lock.close()

    def close(self) -> None:
        """The App ends: a machine it turned on by hand goes with it, one an analysis took over stays the analysis's."""
        if self._by_hand:
            try:
                self.stop(only_free=True)
            except (OSError, container.Gap):
                pass
