"""One project of the frozen cohort `evidence30` through steps 2 to 5 alone: what its indexers did and for how long.

    gh workflow run windows-containers.yml --ref develop -f 'tests=benchmarks/scip-indexing/replay.py::test_replay[3]'

It reads no label and scores no address: those stay in `../service-hosts/evidence30.py`, whose cases it takes unchanged.
What it prints comes while the analysis runs, so a run its time limit ends has already said where the time went.
"""
from __future__ import annotations

from collections import Counter
import contextlib
import json
import os
from pathlib import Path
import shutil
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

CASES = json.loads((HERE.parent / "service-hosts" / "evidence30.json").read_bytes())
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
ENGINE_OWN = {"kiri", "kiri-init", "init", "pasta", "pasta.avx2", "docker", "nsenter", "cat", "tr", "cut"}


class Watch:
    """A thread that prints what the analysis is doing. A look that fails is said and the next one is made."""

    def __init__(self, number: int, manifest: Path, temporary: Path, kept: Path):
        self.number, self.temporary, self.kept = number, temporary, kept
        self.journal, self.machine = manifest.with_name(events.JOURNAL), machine.Machine()
        self.cursor = events.read(self.journal)[1]
        self.records, self.cpu, self.last = Counter(), {}, {}
        self.started, self.over = time.monotonic(), threading.Event()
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
            for look in (self._recorded, self._containers, self._processes):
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


@pytest.mark.timeout(LIMIT)
@pytest.mark.parametrize("number", range(1, len(CASES) + 1))
def test_replay(tmp_path, monkeypatch, number):
    """The step ends by itself, leaves the checkout as it was, and each language has an index or why it has none."""
    if os.environ.get("DAODAN_ADDRESS_INDEX_SMOKE") != "1":
        pytest.skip("use the Windows Kiri workflow")
    case = CASES[number - 1]
    assert case["number"] == number

    def listener(event: dict) -> None:
        for answer in event["data"].get("answers", ()):
            print("KIRI", number, answer["host"], answer["answer"], flush=True)

    # Outside pytest's folder, which the workflow uploads: a run that is ended leaves its unchecked logs here.
    with TemporaryDirectory(prefix=f"scip-{number}-", ignore_cleanup_errors=True) as work, static_analysis(monkeypatch):
        project, manifest, temporary = Path(work) / "input", Path(work) / "out/manifest.sqlite", Path(work) / "temp"
        temporary.mkdir()
        checkout(project, case, monkeypatch)
        began = time.monotonic()
        snapshot.read_project(project, manifest)
        found = pipeline.run(manifest, [listener], stop="find_modules", run_commands="none", allow_all_hosts=True)
        print("BEFORE", number, f"{time.monotonic() - began:.0f}s", "failed" in found["find_modules"], flush=True)
        for name in ("TMPDIR", "TEMP", "TMP"):  # the stages' folders, where their phases are written down
            monkeypatch.setenv(name, str(temporary))
        began = time.monotonic()
        with Watch(number, manifest, temporary, tmp_path / "kept"):
            result = pipeline.run(manifest, [listener], start="link_calls", stop="link_calls", run_commands="none",
                                  allow_all_hosts=True)["link_calls"]
        took = time.monotonic() - began
        changed = git(project, "status", "--porcelain", "--untracked-files=all")
    for name, engine in result.get("engines", {}).items():
        print("ENGINE", number, name, json.dumps({key: engine[key] for key in (
            "available", "reason", "seconds", "memory_exhausted", "coverage") if key in engine}), flush=True)
        for gap in container._checked_output(engine.get("gaps", []), None, []) or ():
            print("GAP", number, name, json.dumps({key: str(gap[key])[:600] for key in (
                "kind", "path", "language", "detail") if key in gap}), flush=True)
    languages = result.get("languages", {})
    print("INDEX", number, f"{took:.0f}s", {language: row["state"] for language, row in languages.items()}, flush=True)
    assert not changed, "checkout changed during analysis"
    assert languages, result
    assert all(row["state"] == "fresh" or row.get("reason") for row in languages.values()), languages
