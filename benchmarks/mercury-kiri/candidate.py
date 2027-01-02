"""The reference of the historical comparison (`.35`) against one reviewed candidate, one named pair at a time.

On the Windows containers workflow, one or more test IDs separated by a space:

    benchmarks/mercury-kiri/candidate.py::test_pair[ab-commerce]

In Ubuntu under WSL 2, as root (`wsl.sh` prepares the environment and keeps a list going):

    python -B benchmarks/mercury-kiri/candidate.py --work DIR --out DIR ab-commerce ba-axum

The candidate is the committed `candidate.json`: no input of a run selects a revision. Each pair leaves `<case>.log`,
JSON, from its first second to its last: a side that fails, runs out of time or never starts stays in the record with
its first cause. `collect.py` reads the records.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import platform
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE), str(REPO), str(REPO / "tests")]

import kiri_evidence as evidence  # noqa: E402
import records  # noqa: E402
from real_build_tools import checkout_source  # noqa: E402
from side import checkout, containers, read, read_arm  # noqa: E402

SCHEMA = "daodan/mercury-pair/v1"
REFERENCE = {
    "commit": "22ec9e842f4d2cc70a8eaa97b824e7ce779dd5fb",
    "version": "1.27.6-daodan.35",
    "sha256": "740880d1b1d45d85a492b798fa4b7fedfa4689fd6ee612449fc2b738c80e9883",
    "archive": "daodan/data/stack-analyzer.tgz",
}
CANDIDATE, ARCHIVE = HERE / "candidate.json", "daodan/data/mercury.tgz"
CASES = sorted(path.parent.name for path in (REPO / "examples").glob("*/source.json"))
WARM_UP = "python-semver"  # the case the historical comparison warmed both revisions on
SIDE, SESSION = 65 * 60, 135 * 60  # seconds: a side's limit, and what a 150-minute job leaves to its pairs
RESET = 5 * 60  # seconds to start and stop the engine of a side that was ended
OUTLINES = {"a": "before", "b": "after"}  # the names the historical records gave to the two sides


class Refused(RuntimeError):
    """A revision that is not the reviewed one: nothing is measured with it."""


def pins(path=CANDIDATE):
    """The two revisions of every pair. An abbreviated or malformed identifier is refused before anything is fetched."""
    chosen = json.loads(path.read_bytes())
    if not isinstance(chosen, dict) or chosen.keys() != {"commit", "version", "sha256"}:
        raise Refused(f"{path.name} must hold commit, version and sha256")
    for name, size in (("commit", 40), ("sha256", 64)):
        value = chosen[name]
        if not isinstance(value, str) or len(value) != size or not set(value) <= set("0123456789abcdef"):
            raise Refused(f"{path.name}: {name} is not {size} lowercase hexadecimal digits")
    if chosen["commit"] == REFERENCE["commit"]:
        raise Refused(f"{path.name} names the reference itself")
    return {"a": REFERENCE, "b": {**chosen, "archive": ARCHIVE}}


def verify(folder, pin):
    """What the checkout is: its commit, what its recogniser declares (read as syntax) and the archive it carries."""
    tree = ast.parse((folder / "daodan/core/stack_analyser.py").read_bytes())
    declared = {
        node.targets[0].id: ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) in ("VERSION", "SHA256")
    }
    found = {
        "commit": git(folder, "rev-parse", "HEAD"),
        "version": declared.get("VERSION"),
        "sha256": declared.get("SHA256"),
        "archive_sha256": hashlib.sha256((folder / pin["archive"]).read_bytes()).hexdigest(),
    }
    expected = {**{k: pin[k] for k in ("commit", "version", "sha256")}, "archive_sha256": pin["sha256"]}
    if wrong := [f"{k} {found[k]}" for k in expected if found[k] != expected[k]]:
        raise Refused(f"the checkout of {pin['version']} is not the pinned one: {', '.join(wrong)}")
    return found


def git(folder, *words):
    return subprocess.check_output(["git", *words], cwd=folder, text=True, timeout=60).strip()


def said(error):
    """A cause fit for a public log: each word as the evidence publishes it, so a URL or a credential is a hash."""
    text = f"{type(error).__name__}: {error}" if isinstance(error, BaseException) else str(error)
    return " ".join(evidence.clean(word) for word in text.split())[:400]


def now():
    return datetime.now(timezone.utc).isoformat()


def machine(name, slot=None):
    """Where a pair ran. The standard library names the processor on Windows alone, and reads the memory on neither."""
    memory, processor = None, platform.processor()
    if os.name == "nt":
        import ctypes

        size = ctypes.c_ulonglong()
        if ctypes.windll.kernel32.GetPhysicallyInstalledSystemMemory(ctypes.byref(size)):
            memory = size.value * 1024
    else:
        memory = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
        lines = Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines()
        processor = next((line.partition(": ")[2] for line in lines if line.startswith("model name")), processor)
    return {
        "name": name,
        "slot": slot,
        "image": os.environ.get("ImageVersion"),
        "system": platform.platform(),
        "processor": processor,
        "cpus": os.cpu_count(),
        "memory": memory,
        "python": platform.python_version(),
    }


class Session:
    """Both verified revisions on one runner, warmed up, with the caches their pairs share.

    What keeps every pair from being measured is a `problem` and not an exception: each pair asked for records it."""

    def __init__(self, root, runner, seconds=None):
        self.root, self.runner, self.problem = root, runner, None
        self.deadline = None if seconds is None else time.monotonic() + seconds
        self.base = {"schema": SCHEMA, "pins": {}, "verified": {}, "warm_up": None, "runner": runner}

    def open(self, chosen=CANDIDATE):
        try:
            self.base["driver"] = {
                "commit": git(REPO, "rev-parse", "HEAD"),
                "changed": bool(git(REPO, "status", "--porcelain", "--", str(HERE))),
            }
            self.base["pins"] = pins(chosen)
            for key, pin in self.base["pins"].items():
                _remove(self.root / key)
                checkout(self.root / key, pin["commit"])
                self.base["verified"][key] = verify(self.root / key, pin)
            self.warm()
        except Exception as error:
            self.problem = said(error)
        return self

    def warm(self):
        """One pair that is not measured, so that neither side pays for the first downloads of the other."""
        for _ in range(2):  # a first download can fail once
            record = self.pair(WARM_UP, "ab")
            if record["state"] == "complete" and record["class"] != "source_missing":
                break
        else:
            self.problem = f"the warm-up did not complete: {record['cause'] or '; '.join(record['reasons'])}"
        self.base["warm_up"] = {
            **{k: record[k] for k in ("case", "state", "class", "cause")},
            "seconds": {key: arm.get("seconds") for key, arm in record["arms"].items()},
        }

    def pair(self, case, order, folder=None, earlier=()):
        """Measure both sides of one case. `folder` has its record at every step of the way; the warm-up has none."""
        record = {
            **self.base,
            "case": case,
            "order": order,
            "state": "running",
            "phase": "checkout",
            "cause": self.problem,
            "class": "incomplete",
            "reasons": [],
            "started": now(),
            "arms": {},
            "earlier": list(earlier),
        }

        def save(**changes):
            record.update(changes)
            if folder:
                _write(folder / f"{case}.log", record)

        save()
        work = self.root / case
        try:
            if self.problem is None:
                try:
                    record["project"] = self._fetch(case, work)
                except Exception as error:
                    record["cause"] = said(error)
            if record["cause"]:
                save(state="not_started", phase=None, finished=now())
                return record
            for arm in order:
                save(phase=f"side {arm}")
                print("Measuring", case, arm, flush=True)
                try:
                    record["arms"][arm] = self._side(case, arm, work)
                    if record["arms"][arm]["state"] == "ran":
                        record[OUTLINES[arm]] = self._diagnosis(record["arms"][arm], work / arm)
                    if folder:
                        self._publish(record, arm, work / arm, folder)
                except Exception as error:  # the other side is still measured
                    record["arms"][arm] = {**record["arms"].get(arm, {}), "state": "failed", "cause": said(error)}
            causes = [
                f"{arm} {one['state']}: {one['cause']}" for arm, one in record["arms"].items() if one["state"] != "ran"
            ]
            if not causes:
                save(phase="comparison")
                try:
                    record.update(self._compare(record, work))
                except Exception as error:  # the times are in `arms` and the rows beside this record
                    causes = [f"comparison: {said(error)}"]
            save(
                state="incomplete" if causes else "complete",
                phase=None,
                cause=causes[0] if causes else None,
                finished=now(),
            )
            return record
        finally:
            _remove(work)

    def _fetch(self, case, work):
        sources = [read(self.root / key / "examples" / case / "source.json") for key in self.base["pins"]]
        if sources[0] != sources[1]:
            raise Refused("the two revisions name another source for this case")
        _remove(work)
        work.mkdir()
        checkout_source(work / "project", sources[0])
        commit = git(work / "project", "rev-parse", "HEAD")
        if commit != sources[0]["commit"]:
            raise Refused(f"the project is at {commit}")
        return {"repo": sources[0]["repo"], "commit": commit}

    def _side(self, case, arm, work):
        """One side in a fresh interpreter. It writes its outcome: a process that leaves none timed out or crashed."""
        out, src = work / arm, self.root / arm
        left = SIDE if self.deadline is None else min(SIDE, self.deadline - time.monotonic())
        engines = sorted(f"{one.parent.name}/{one.name}" for one in (self.root / "shared/engines").glob("*/*"))
        outcome = {"state": "not_run", "cause": "the runner's time ended before this side", "engines_before": engines}
        if left <= 0:
            return outcome
        # Nothing of this process selects another recogniser, model or folder: only the shared caches are named.
        env = {k: v for k, v in os.environ.items() if not k.startswith("DAODAN_")}
        env["DAODAN_SHARED_DIR"] = str(self.root / "shared")
        command = [sys.executable, "-I", "-B", str(HERE / "side.py")]
        process = subprocess.Popen(
            [*command, str(src), case, str(work / "project"), str(out)], cwd=self.root, env=env, start_new_session=True
        )
        try:
            ended = {"state": "crashed", "cause": f"the process ended with code {process.wait(left)} and no outcome"}
        except subprocess.TimeoutExpired:
            limit = f"{left:.0f} s" if left == SIDE else f"the {left:.0f} s the runner had left"
            ended = {"state": "timeout", "cause": f"not ended within {limit}"}
            _end(process)
        except BaseException:  # the driver itself is being stopped: nothing it started stays behind
            _end(process)
            raise
        if (out / "outcome.json").is_file():
            ended = {"cause": None, **read(out / "outcome.json")}
            if ended["cause"]:
                ended["cause"] = said(ended["cause"])
        elif (out / "snapshot").is_dir():
            # A killed side can leave its engine at work beside the next one.
            reset = subprocess.Popen([*command, "reset", str(src)], cwd=self.root, env=env, start_new_session=True)
            try:
                ended["engine_reset"] = reset.wait(RESET) == 0
            except subprocess.TimeoutExpired:
                ended["engine_reset"] = False
                _end(reset)
        network = ended.pop("network", [])
        return {
            **outcome,
            **ended,
            "decisions": [
                {"host_hash": evidence.digest(e.get("host")), **{k: e.get(k) for k in ("port", "tool", "answer", "by")}}
                for e in network
            ],
            "containers": containers(out / "snapshot"),
        }

    def _publish(self, record, arm, out, folder):
        """What the reduced pair leaves out, one file per side: the input of step 9, and every row with its sources."""
        about = {**{k: record[k] for k in ("case", "order", "project")}, "arm": arm, "pin": record["pins"][arm]}
        ran = record["arms"][arm]["state"] == "ran"
        nine = read(out / "step9.json") if (out / "step9.json").is_file() else {"state": "not_run"}
        if ran and nine["state"] == "not_run":
            nine["cause"] = "the side's process ended before its answer"
        if nine.get("cause"):
            nine["cause"] = said(nine["cause"])
        record["arms"][arm]["step9"] = {k: v for k, v in nine.items() if k != "inputs"}
        _write(folder / f"{record['case']}.step9-{arm}.log", {"schema": "daodan/mercury-step9/v1", **about, **nine})
        if ran:
            listed = {kind: [[*key, by] for key, by in keys.items()] for kind, keys in self._rows(out).items()}
            about["schema"] = "daodan/mercury-rows/v1"
            _write(folder / f"{record['case']}.rows-{arm}.log", {**about, "rows": listed})

    @staticmethod
    def _rows(out):
        from daodan.core.premap import IDENTITY

        names = ("stack", "premap", "modules", "technologies")
        return records.rows(*(read(out / f"snapshot/{name}.json") for name in names), IDENTITY)

    def _read(self, out):
        one = read_arm(out)
        one["meta"].update(mode=self.runner["name"], slot=self.runner["slot"])
        return one

    def _diagnosis(self, arm, out):
        """What a finished side says of its sources, also when the other side never finishes."""
        one = self._read(out)
        arm["recogniser"] = read(out / "snapshot/stack.json")["checkers"]
        arm["sources"] = {name: [source["state"], source["seconds"]] for name, source in one["meta"]["sources"].items()}
        arm.update({name: one["meta"][name] for name in ("kiri", "analyzer")})
        return evidence.outline(one)

    def _compare(self, record, work):
        """The evidence of two finished sides, and the class their times belong to."""
        a, b = (self._read(work / key) for key in "ab")
        found = evidence.comparison(record["case"], a, b)
        kind, reasons = evidence.outcome(found["before"], found["after"])
        broken = self._broken(record, a, b)
        if broken:
            kind, reasons = broken[0][0], [text for _, text in broken] + reasons
        traced = records.traced(*(self._rows(work / key) for key in "ab"))
        return {**found, "class": kind, "reasons": reasons, "traced": traced}

    @staticmethod
    def _broken(record, a, b):
        """What makes the pair no comparison of these two revisions on one input (`invalid`), or leaves a reader out."""
        found = []
        if problem := evidence.changed_input(a, b):
            found.append(("invalid", problem))
        for key, one in (("a", a), ("b", b)):
            arm = record["arms"][key]
            if one["stack"]["digest"] != arm["inventory_digest"]:
                found.append(("invalid", f"{key}: the recogniser read another inventory"))
            if one["meta"]["analyzer"] != record["pins"][key]["version"]:
                found.append(("invalid", f"{key}: {one['meta']['analyzer']} ran"))
            if not any(checker.get("state") == "ran" for checker in arm["recogniser"]):
                found.append(("source_missing", f"{key}: the recogniser did not run"))
        if a["meta"]["kiri"] != b["meta"]["kiri"]:
            found.append(("invalid", f"Kiri {a['meta']['kiri']} / {b['meta']['kiri']}"))
        readers = [name for name in evidence.READERS if name in b["meta"]["sources"]]
        if "renovate" in readers:
            found.append(("invalid", "b: renovate is among the candidate's sources"))
        elif not readers:
            found.append(("source_missing", "b: no dependency reader among the sources"))
        return sorted(found, key=lambda one: one[0] != "invalid")


def _end(process):
    """A side and the programs it started on this computer."""
    from daodan.core.engine_pass import _terminate_tree

    try:
        _terminate_tree(process.pid)
        process.wait(30)
    except (OSError, subprocess.TimeoutExpired):
        process.kill()
        process.wait(30)


def _remove(folder):
    from daodan.core.repository import _unlock

    if folder.exists():
        shutil.rmtree(folder, onexc=_unlock)


def _write(path, data):
    """Whole or not at all: the runner can end in the middle of a write."""
    partial = path.with_suffix(".partial")
    partial.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    os.replace(partial, path)


def main(argv=None):
    """A list of pairs in sequence. Started again with the same list it measures only what has no complete record."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("--work", type=Path, required=True, help="the revisions, their caches, one project at a time")
    parser.add_argument("--out", type=Path, required=True, help="the records, one <case>.log per pair")
    parser.add_argument("--runner", default="linux", help="the runner's name in the records")
    parser.add_argument("pairs", nargs="+", metavar="ab-CASE|ba-CASE")
    given = parser.parse_args(argv)
    asked = [name.partition("-")[::2] for name in given.pairs]
    if unknown := [
        name for name, (order, case) in zip(given.pairs, asked) if order not in ("ab", "ba") or case not in CASES
    ]:
        parser.error(f"no such pair: {' '.join(unknown)}")
    if len({case for _, case in asked}) != len(asked):
        parser.error("a case is named twice")
    given.out.mkdir(parents=True, exist_ok=True)
    given.work.mkdir(parents=True, exist_ok=True)
    before = {case: read(log) for _, case in asked if (log := given.out / f"{case}.log").is_file()}
    left = [(order, case) for order, case in asked if before.get(case, {}).get("state") != "complete"]
    print(f"{len(asked) - len(left)} of {len(asked)} pairs already have a complete record", flush=True)
    if not left:
        return 0
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # so that a stopped list ends the side at work
    session = Session(given.work, machine(given.runner, os.environ.get("MERCURY_KIRI_SLOT"))).open()
    lost = 0
    for order, case in left:
        last = before.get(case)
        earlier = [*last.pop("earlier"), last] if last else []  # what an attempt that did not end well said stays
        record = session.pair(case, order, given.out, earlier)
        lost += record["state"] != "complete"
        print(case, order, record["state"], record["class"], record["cause"] or "", flush=True)
    return int(bool(lost))


if __name__ == "__main__":
    sys.exit(main())
else:
    import pytest

    @pytest.fixture(scope="session")
    def session():
        if "::test_pair[" not in os.environ.get("PYTEST_ADDOPTS", ""):
            pytest.skip("Select pairs explicitly")
        if (
            os.name != "nt"
            or os.getenv("GITHUB_ACTIONS") != "true"
            or os.getenv("GITHUB_EVENT_NAME") != "workflow_dispatch"
        ):
            pytest.skip("Manual Windows containers workflow only")
        with tempfile.TemporaryDirectory(
            prefix="mk-", dir=os.environ["RUNNER_TEMP"], ignore_cleanup_errors=True
        ) as temp:
            yield Session(Path(temp), machine("github-windows", os.environ["GITHUB_RUN_ID"]), SESSION).open()

    # The workflow's own default is for one container test. The session's clock ends a side before this limit, which
    # on Windows would end the whole run with it.
    @pytest.mark.timeout(140 * 60)
    @pytest.mark.parametrize("case", CASES)
    @pytest.mark.parametrize("order", ("ab", "ba"))
    def test_pair(session, tmp_path, case, order):
        """Select one or more complete test IDs; an omitted ID must never launch the corpus."""
        if f"::test_pair[{order}-{case}]" not in os.environ.get("PYTEST_ADDOPTS", ""):
            pytest.skip("select the pair explicitly")
        record = session.pair(case, order, tmp_path)
        assert record["state"] == "complete", record["cause"]  # after the record is written
