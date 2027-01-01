"""One project of the frozen cohort `evidence30` through steps 2 to 5 alone: what its indexers did and for how long.

    gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/scip-indexing/replay.py::test_replay[3]'

It reads no label and scores no address: those stay in `../service-hosts/evidence30.py`, whose cases it takes unchanged.
What it prints comes while the analysis runs, so a run its time limit ends has already said where the time went.

`test_corpus[kuvasz]` does the same on a project of `examples/`, for the indexers the cohort has no project of: Kotlin in
`kuvasz`, Java in `bank-of-anthos`, and Go, C#, C++ and Java in `microservices-demo`.

`test_where[3]` runs the same case, asks an indexer on Node that is still working after `LONG` seconds what it is
evaluating (`where.mjs`), and then ends that process: the rest of the step goes on as after any tool that was killed.
It also says, every `EVERY` seconds, what Daodan's own process of an analyzer is running (`STACK`), and which files of
the project have the most references on one line (`DENSE`).
"""
from __future__ import annotations

from collections import Counter
import contextlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import threading
import time

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "service-hosts"))

from indexed import static_analysis  # noqa: E402
from repositories import git  # noqa: E402
from validation30 import checkout  # noqa: E402

from daodan.core import container, machine, pipeline, snapshot  # noqa: E402
from daodan.core.pipeline import events  # noqa: E402
from daodan.core.snapshot_store import open_snapshot  # noqa: E402

CASES = json.loads((HERE.parent / "service-hosts" / "evidence30.json").read_bytes())
CORPUS = ("bank-of-anthos", "kuvasz", "microservices-demo")
LIMIT = 8000  # seconds: under the job's own 150 minutes, so that the measure is the product's own time
EVERY = 30  # seconds between two looks at the containers
# The processes of every container, as the engine's own system sees them: pid, age, CPU seconds, MiB and words. Then
# what the indexer has written so far, its bytes and lines. Nothing runs in a container.
LOOK = r"""up=$(cut -d. -f1 /proc/uptime)
for p in /proc/[0-9]*; do
  c=$(tr '\0' ' ' < $p/cmdline 2>/dev/null | tr '\n' ' ' | cut -c1-220); [ -n "$c" ] || continue
  s=$(cat $p/stat 2>/dev/null) || continue; s=${s##*) }; set -- $s
  echo "P ${p#/proc/} $(( up - ${20} / 100 )) $(( (${12} + ${13}) / 100 )) $(( ${22} * 4 / 1024 )) $c"
done
for p in /proc/[0-9]*; do
  if [ -d "$p/root/daodan/out" ]; then
    for f in "$p"/root/daodan/out/*; do [ -f "$f" ] && echo "F ${f##*/} $(wc -c < "$f") $(wc -l < "$f")"; done; break
  fi
done"""
LONG = 150  # seconds: in `test_where` an indexer older than this is asked what it is doing, `LOOKS` times, then killed
LOOKS = 2
NODE = "/daodan/state/tools/node/bin/node"  # Daodan's own, in the container of the indexer
# Python reads this module when it starts: every analyzer, a process of its own, writes down where it is (files, lines
# and function names, never a value). A thread does it, because `faulthandler.dump_traceback_later` reads the threads
# that are ending too, and that ended a process of Daodan's in a run.
STACKS = f"""import os
if os.environ.get("DAODAN_STACKS"):
    import sys, threading, time
    def watch(main=threading.main_thread().ident):
        with open(os.environ["DAODAN_STACKS"], "a", encoding="utf-8") as out:
            while True:
                time.sleep({EVERY})
                frame, calls = sys._current_frames().get(main), []
                while frame and len(calls) < 7:
                    code = frame.f_code
                    calls.append(f"{{os.path.basename(code.co_filename)}}:{{frame.f_lineno}} {{code.co_name}}")
                    frame = frame.f_back
                print(" < ".join(calls), file=out, flush=True)
    threading.Thread(target=watch, daemon=True).start()
"""
DENSE = ("SELECT file, l0, count(*) AS n, max(c1) FROM sem_references WHERE kind IN ('call','read') "
         "GROUP BY file, l0 ORDER BY n DESC LIMIT 5")
ENGINE_OWN = {"kiri", "kiri-init", "init", "pasta", "pasta.avx2", "docker", "nsenter", "cat", "tr", "cut"}


class Watch:
    """A thread that prints what the analysis is doing. A look that fails is said and the next one is made."""

    def __init__(self, number: int | str, manifest: Path, temporary: Path, kept: Path, where: bool = False):
        self.number, self.temporary, self.kept, self.where = number, temporary, kept, where
        self.asked = Counter()
        self.journal, self.machine = manifest.with_name(events.JOURNAL), machine.Machine()
        self.cursor = events.read(self.journal)[1]
        self.records, self.cpu, self.last = Counter(), {}, {}
        self.started, self.over = time.monotonic(), threading.Event()
        self.stacks, self.told = kept.with_name("stacks.txt"), 0
        self.thread = threading.Thread(target=self._run, daemon=True)

    def __enter__(self):
        self.kept.mkdir()
        self.thread.start()
        return self

    def __exit__(self, *_):
        self.over.set()
        self.thread.join(120)
        self._recorded()

    def say(self, kind: str, *words) -> None:
        print(kind, self.number, f"{time.monotonic() - self.started:.0f}s", *words, flush=True)

    def _run(self) -> None:
        while not self.over.wait(EVERY):
            for look in (self._recorded, self._containers, self._processes, self._stacks):
                try:
                    look()
                except Exception as error:  # noqa: BLE001 - a look never ends the run it watches
                    self.say("LOOK", look.__name__, type(error).__name__)

    def _recorded(self) -> None:
        """The phases the stages opened and ended, with a copy of their logs before the stage's folder goes."""
        told, self.cursor = events.read(self.journal, self.cursor)
        for event in told:
            within = event["data"].get("within")
            if within or event["kind"] in ("analyzer.started", "analyzer.finished", "analyzer.unavailable"):
                self.say("EVENT", event["at"][11:19], event["kind"], event["analyzer"], json.dumps(within or {}))
        for record in self.temporary.rglob(container.RECORD_NAME):
            lines = record.read_text(encoding="utf-8", errors="replace").splitlines()
            for line in lines[self.records[record]:]:
                with contextlib.suppress(ValueError):
                    row = json.loads(line)
                    self.say("PHASE", record.parent.name, json.dumps({key: row[key] for key in (
                        "phase", "state", "outcome", "exit_code", "duration_seconds", "cause") if key in row}))
            self.records[record] = len(lines)
            for log in record.parent.glob("*.log"):  # these passed the secret check; a run's own folder has the others
                with contextlib.suppress(OSError):
                    shutil.copyfile(log, self.kept / f"{record.parent.parent.name}-{record.parent.name}-{log.name}")

    def _containers(self) -> None:
        read = self.machine.read()
        for box in read["containers"]:
            if box["role"] == "proxy":  # the run's only way out: when it ends, every download fails in its tool's words
                self.say("PROXY", box["state"], "memory", box.get("memory_used"), "network", box.get("network"))
            if box["state"] == "running" and box["role"] == "phase":
                self.say("BOX", box["phase"], "cpu", box.get("cpu"), "memory", box.get("memory_used"),
                         "network", box.get("network"), "disk", box.get("disk"), "quiet", read.get("quiet"))
                printed = self.machine.log(box["name"]).get("text", "").strip()
                if printed and printed != self.last.get(box["name"]):
                    self.last[box["name"]] = printed
                    self.say("SAID", printed.splitlines()[-1][-300:])

    def _processes(self) -> None:
        answer = container.wsl(*container.distro_argv()[1:], "/bin/sh", "-c", LOOK, timeout=machine.ANSWER)
        rows = []
        for line in answer.stdout.decode("utf-8", "replace").splitlines():
            if line.startswith("F "):
                self.say("OUT", line[2:])
            elif line.startswith("P "):
                pid, age, cpu, memory, words = line[2:].split(" ", 4)
                if words.split(" ", 1)[0].rpartition("/")[2] not in ENGINE_OWN:
                    rows.append((int(cpu) - self.cpu.get((pid, words), 0), int(age), int(cpu), int(memory), words))
                    self.cpu[pid, words] = int(cpu)
        busy = sorted((row for row in rows if row[0]), reverse=True)[:5] or sorted(rows, key=lambda row: -row[1])[:4]
        for row, words in zip(busy, container._checked_output([row[4] for row in busy], None, []) or ()):
            self.say("WORK", "+{}s age {}s cpu {}s {}MiB".format(*row), words)
        for line in answer.stdout.decode("utf-8", "replace").splitlines() if self.where else ():
            pid, age, _cpu, _memory, words = line[2:].split(" ", 4) if line.startswith("P ") else ("", 0, 0, 0, "")
            program, _, rest = words.partition(" ")
            if program.rpartition("/")[2] == "node" and "/scip-" in rest and " index" in rest and int(age) >= LONG:
                self._ask(pid)

    def _stacks(self) -> None:
        """The innermost calls an analyzer's process wrote since the last look."""
        text = self.stacks.read_text(encoding="utf-8", errors="replace") if self.stacks.is_file() else ""
        new, self.told = text[self.told:], len(text)
        for calls in new.splitlines():
            self.say("STACK", calls)

    def _ask(self, pid: str) -> None:
        """What the indexer `pid` evaluates, from Node's own inspector: SIGUSR1 opens it on the container's loopback,
        and Daodan's Node in that container reads it. After `LOOKS` answers the process is killed."""
        self.asked[pid] += 1
        script = (f"kill -USR1 {pid}; sleep 2\nnsenter -t {pid} -m -n -p -- {NODE} --input-type=module - 2>&1"
                  + (f"\nkill -9 {pid}" if self.asked[pid] >= LOOKS else ""))
        answer = subprocess.run([container.wsl_program(), *container.distro_argv()[1:], "/bin/sh", "-c", script],
                                input=(HERE / "where.mjs").read_bytes(), capture_output=True, timeout=180)
        for text in container._checked_output([answer.stdout.decode("utf-8", "replace")], None, []) or ():
            for line in text.splitlines():
                self.say("WHERE", line)


@pytest.mark.timeout(LIMIT)
@pytest.mark.parametrize("number", range(1, len(CASES) + 1))
def test_replay(tmp_path, monkeypatch, number):
    """The step ends by itself, leaves the checkout as it was, and each language has an index or why it has none."""
    replay(tmp_path, monkeypatch, number)


@pytest.mark.timeout(LIMIT)
@pytest.mark.parametrize("name", CORPUS)
def test_corpus(tmp_path, monkeypatch, name):
    """The same on a project of `examples/`, by its name."""
    replay(tmp_path, monkeypatch, name)


@pytest.mark.timeout(LIMIT)
@pytest.mark.parametrize("number", range(1, len(CASES) + 1))
def test_where(tmp_path, monkeypatch, number):
    """The same, with an indexer that does not end asked what it is evaluating, and then killed."""
    replay(tmp_path, monkeypatch, number, where=True)


def replay(tmp_path, monkeypatch, number, where=False):
    if os.environ.get("DAODAN_ADDRESS_INDEX_SMOKE") != "1":
        pytest.skip("use the Windows Kiri workflow")
    case = None if number in CORPUS else CASES[number - 1]
    assert case is None or case["number"] == number

    def listener(event: dict) -> None:
        for answer in event["data"].get("answers", ()):
            print("KIRI", number, answer["host"], answer["answer"], flush=True)

    # Outside pytest's folder, which the workflow uploads: a run that is ended leaves its unchecked logs here.
    with TemporaryDirectory(prefix=f"scip-{number}-", ignore_cleanup_errors=True) as work, static_analysis(monkeypatch):
        project, manifest, temporary = Path(work) / "input", Path(work) / "out/manifest.sqlite", Path(work) / "temp"
        temporary.mkdir()
        if case:
            checkout(project, case, monkeypatch)
        else:
            monkeypatch.syspath_prepend(str(HERE.parents[1] / "tests"))
            from real_build_tools import checkout_source
            checkout_source(project, json.loads((HERE.parents[1] / "examples" / number / "source.json").read_bytes()))
        began = time.monotonic()
        snapshot.read_project(project, manifest)
        found = pipeline.run(manifest, [listener], stop="find_modules", run_commands="none", allow_all_hosts=True)
        print("BEFORE", number, f"{time.monotonic() - began:.0f}s", "failed" in found["find_modules"], flush=True)
        for name in ("TMPDIR", "TEMP", "TMP"):  # the stages' folders, where their phases are written down
            monkeypatch.setenv(name, str(temporary))
        if where:
            (Path(work) / "stacks").mkdir()
            (Path(work) / "stacks/sitecustomize.py").write_text(STACKS, encoding="utf-8")
            monkeypatch.setenv("PYTHONPATH", str(Path(work) / "stacks"), prepend=os.pathsep)
            monkeypatch.setenv("DAODAN_STACKS", str(tmp_path / "stacks.txt"))
            with open_snapshot(manifest) as store:
                for file, line, count, column in store.connection.execute(DENSE):
                    print("DENSE", number, *container._checked_output([f"{file}:{line}"], None, []) or ("",),
                          f"{count} references in {column} bytes", flush=True)
        began = time.monotonic()
        with Watch(number, manifest, temporary, tmp_path / "kept", where):
            result = pipeline.run(manifest, [listener], start="link_calls", stop="link_calls", run_commands="none",
                                  allow_all_hosts=True)["link_calls"]
        took = time.monotonic() - began
        changed = git(project, "status", "--porcelain", "--untracked-files=all")
    for name, engine in result.get("engines", {}).items():
        print("ENGINE", number, name, json.dumps({key: engine[key] for key in (
            "available", "reason", "seconds", "phases", "memory_exhausted", "coverage") if key in engine}), flush=True)
        for gap in container._checked_output(engine.get("gaps", []), None, []) or ():
            print("GAP", number, name, json.dumps({key: str(gap[key])[:600] for key in (
                "kind", "path", "language", "detail") if key in gap}), flush=True)
    languages = result.get("languages", {})
    print("INDEX", number, f"{took:.0f}s", {language: row["state"] for language, row in languages.items()}, flush=True)
    assert not changed, "checkout changed during analysis"
    assert languages, result
    assert all(row["state"] == "fresh" or row.get("reason") for row in languages.values()), languages
