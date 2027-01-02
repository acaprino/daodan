"""The reference of the historical comparison (`.35`) against one reviewed candidate, one named pair at a time.

On the Windows containers workflow, one or more test IDs separated by a space:

    benchmarks/mercury-kiri/candidate.py::test_pair[ab-commerce]

In Ubuntu under WSL 2, as root (`wsl.sh` prepares the environment and keeps a list going):

    python -B benchmarks/mercury-kiri/candidate.py --work DIR --out DIR ab-commerce ba-axum @more-pairs.txt

The candidate is the committed `candidate.json`: no input of a run selects a revision. Each pair leaves `<case>.log`,
JSON, from its first second to its last: a side that fails, runs out of time or never starts stays in the record with
its first cause. `collect.py` reads the records.
"""

from __future__ import annotations

import argparse
import collections
import importlib.metadata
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
from revisions import CANDIDATE, SCHEMA, Refused, git, pins, verify  # noqa: E402
from side import checkout, containers, read, read_arm  # noqa: E402

CASES = sorted(path.parent.name for path in (REPO / "examples").glob("*/source.json"))
WARM_UP = "python-semver"  # the case the historical comparison warmed both revisions on
# A project that asks for what `python-semver` does not: each of these files makes Daodan fetch a program of its own
# into the folder both sides share (Go and the modules of its Dockerfile reader, Compose for Linux and for this
# computer, Kustomize with Helm and Skaffold), which the first side of the first pair paid for the other.
MADE = "warm-up"
MADE_FILES = {
    "package.json": json.dumps(
        {"name": "warm-up", "version": "1.0.0", "private": True, "dependencies": {"is-number": "7.0.0"}}
    ),
    "index.js": "require('is-number')\n",
    "Dockerfile": 'FROM node:22-alpine\nCOPY . .\nCMD ["node", "index.js"]\n',
    "compose.yaml": "services:\n  web:\n    build: .\n    env_file: .env.example\n",
    ".env.example": "PORT=3000\n",
    "deploy/kustomization.yaml": "resources:\n  - settings.yaml\n",
    "deploy/settings.yaml": "apiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: web\ndata:\n  PORT: '3000'\n",
}
SIDE, SESSION = 65 * 60, 135 * 60  # seconds: a side's limit, and what a 150-minute job leaves to its pairs
LIMITS = {  # the cases whose sides have a limit of their own
    MADE: 15 * 60,  # the driver's own project never takes the time of the pairs
    # On both sides its first restore (`tsc`) reaches Daodan's own 1800 s. In run 53308560047 the second took 111 s on
    # `a`, which ended after 3210 s. On `b` it was still at work after 24 minutes, when the 65 were over.
    "polar": 120 * 60,
}
RESET = 5 * 60  # seconds to start and stop the engine of a side that was ended
OUTLINES = {"a": "before", "b": "after"}  # the names the historical records gave to the two sides
BESIDE = [f"{kind}-{arm}" for kind in ("rows", "step9") for arm in "ab"]  # the files a pair leaves beside its record
SILENT = ("source_failed", "source_unavailable", "model_not_run")  # the gaps that say why a source has no result


def said(fault, sentences=()):
    """A cause fit for a public log: the type of an error, the digest of its text and the words of it that are Daodan's
    own (`evidence.told`). `fault` is an exception, the text of one, or what `side.fault` wrote of one.

    What this driver refuses it says in full: commits, versions and digests."""
    if isinstance(fault, Refused):
        return f"Refused: {fault}"
    if not isinstance(fault, dict):
        fault = {"type": type(fault).__name__ if isinstance(fault, BaseException) else None, "text": str(fault)}
    own = evidence.told(fault["text"], sentences)
    step = f"{fault['step']}: " if fault.get("step") else ""
    return f"{step}{fault['type'] or 'error'} hash:{evidence.digest(fault['text'])}" + (f": {own}" if own else "")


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
        # Both sides read the project with these: their requirements leave some versions open.
        "packages": {one.name: one.version for one in importlib.metadata.distributions()},
    }


class Session:
    """Both verified revisions on one runner, warmed up, with the caches their pairs share.

    What keeps every pair from being measured is a `problem` and not an exception: each pair asked for records it."""

    def __init__(self, root, runner, seconds=None):
        self.root, self.runner, self.problem, self.spoken = root, runner, None, {}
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
        """Two pairs that are not measured, so that neither side pays for the first downloads of the other.

        Nothing is measured after a `WARM_UP` that did not complete. `MADE` only saves a first pair some downloads:
        without it the pairs still run, and the `engines_before` of their sides say who paid."""
        self.base["warm_up"] = []
        for case, tries in ((WARM_UP, 2), (MADE, 1)):  # a first download can fail once
            for _ in range(tries):
                record = self.pair(case, "ab")
                done = evidence.measured(record) and record["class"] != "source_missing"
                if done or self.problem:
                    break
            self.base["warm_up"].append(
                {
                    **{k: record[k] for k in ("case", "state", "class", "cause", "reasons")},
                    "seconds": {key: arm.get("seconds") for key, arm in record["arms"].items()},
                }
            )
            if not done and case == WARM_UP:
                why = record["cause"] or "; ".join(record["reasons"])
                self.problem = self.problem or f"the warm-up did not complete: {why}"
            if self.problem:
                break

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

        for name in BESIDE if folder else ():  # what an earlier attempt left would pass for this one's
            (folder / f"{case}.{name}.log").unlink(missing_ok=True)
        save()
        work = self.root / case
        try:
            if self.problem is None and self._left(case) > 0:  # no project is fetched for sides that will not start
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
                        record[OUTLINES[arm]] = self._diagnosis(arm, record["arms"][arm], work / arm)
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

    def _left(self, case):
        """The seconds a side has: its own limit, or what the runner has left."""
        limit = LIMITS.get(case, SIDE)
        return limit if self.deadline is None else min(limit, self.deadline - time.monotonic())

    def _sentences(self, arm):
        """What the revision of a side can say of itself: read once, and only when there is something to say."""
        if arm not in self.spoken:
            self.spoken[arm] = evidence.sentences(self.root / arm)
        return self.spoken[arm]

    def _make(self, work):
        """The project of `MADE`, committed here. Each revision reads the commit of a case in its source record."""
        for name, text in MADE_FILES.items():
            (work / "project" / name).parent.mkdir(parents=True, exist_ok=True)
            (work / "project" / name).write_text(text, encoding="utf-8", newline="\n")
        whose = ("-c", "user.name=warm-up", "-c", "user.email=warm-up@localhost", "-c", "commit.gpgsign=false")
        commit = ("-c", "core.hooksPath=/dev/null", *whose, "commit", "-q", "-m", MADE)
        for words in (("init", "-q"), ("add", "-A"), commit):
            git(work / "project", *words)
        source = {"repo": "written by the driver", "commit": git(work / "project", "rev-parse", "HEAD")}
        for key in self.base["pins"]:
            (self.root / key / "examples" / MADE).mkdir(parents=True, exist_ok=True)
            (self.root / key / "examples" / MADE / "source.json").write_text(json.dumps(source), encoding="utf-8")
        return source

    def _fetch(self, case, work):
        _remove(work)
        work.mkdir()
        if case == MADE:
            return self._make(work)
        sources = [read(self.root / key / "examples" / case / "source.json") for key in self.base["pins"]]
        if sources[0] != sources[1]:
            raise Refused("the two revisions name another source for this case")
        checkout_source(work / "project", sources[0])
        commit = git(work / "project", "rev-parse", "HEAD")
        if commit != sources[0]["commit"]:
            raise Refused(f"the project is at {commit}")
        return {"repo": sources[0]["repo"], "commit": commit}

    def _side(self, case, arm, work):
        """One side in a fresh interpreter. It writes its outcome: a process that leaves none timed out or crashed."""
        out, src = work / arm, self.root / arm
        left = self._left(case)
        engines = sorted(f"{one.parent.name}/{one.name}" for one in (self.root / "shared/engines").glob("*/*"))
        late = "the runner's time ended before this side"
        outcome = {"state": "not_run", "cause": self.problem or late, "engines_before": engines}
        if self.problem or left <= 0:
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
            whole = left == LIMITS.get(case, SIDE)
            limit = f"{left:.0f} s" if whole else f"the {left:.0f} s the runner had left"
            ended = {"state": "timeout", "cause": f"not ended within {limit}"}
            _end(process)
        except BaseException:  # the driver itself is being stopped: nothing it started stays behind
            _end(process)
            raise
        if (out / "outcome.json").is_file():
            ended = {"cause": None, **read(out / "outcome.json")}
            if ended["cause"]:
                ended["cause"] = said(ended["cause"], self._sentences(arm))
        elif (out / "snapshot").is_dir():
            # A killed side can leave its engine at work beside the next one.
            reset = subprocess.Popen([*command, "reset", str(src)], cwd=self.root, env=env, start_new_session=True)
            try:
                ended["engine_reset"] = reset.wait(RESET) == 0
            except subprocess.TimeoutExpired:
                ended["engine_reset"] = False
                _end(reset)
            if not ended["engine_reset"]:  # every later measure would share the computer with that engine
                self.problem = f"the engine at work when side {arm} of {case} ended could not be stopped"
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
        about = {**{k: record.get(k) for k in ("case", "order", "project")}, "arm": arm, "pin": record["pins"][arm]}
        ran = record["arms"][arm]["state"] == "ran"
        nine = read(out / "step9.json") if (out / "step9.json").is_file() else {"state": "not_run"}
        if nine.get("cause"):
            nine["cause"] = said(nine["cause"], self._sentences(arm))
        elif ran and nine["state"] == "not_run":
            nine["cause"] = "the side's process ended before its answer"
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

    def _diagnosis(self, key, arm, out):
        """What a finished side says of its sources, also when the other side never finishes."""
        one = self._read(out)
        arm["recogniser"] = read(out / "snapshot/stack.json")["checkers"]
        arm["sources"] = {name: [source["state"], source["seconds"]] for name, source in one["meta"]["sources"].items()}
        arm["causes"] = self._causes(key, arm["sources"], one["premap"].get("gaps", ()))
        # The sources that had commands for the engine, with the release that answered and their tools. The others read
        # files.
        arm["programs"] = {
            name: [evidence.clean(release), row["tools"]]
            for row in one["premap"]["sources"]
            if row.get("tools")
            for name, _, release in [row["source"].partition("@")]
        }
        arm.update({name: one["meta"][name] for name in ("kiri", "analyzer")})
        return evidence.outline(one)

    def _causes(self, key, sources, gaps):
        """Why a source has no result, as the third item of that source, and what Daodan says of each major error, by
        kind and source, with how many say the same."""
        causes = collections.Counter()
        for gap in gaps:
            kind, source = gap.get("kind"), str(gap.get("source") or "").partition("@")[0]
            text = str(gap.get("detail") or gap.get("cause") or "")
            if kind in SILENT and len(sources.get(source, ())) == 2:
                # Daodan writes `Type: text` of a source that raised, and its own words of one it did not run.
                raised = text.partition(": ")[0] if kind == "source_failed" else ""
                fault = {"type": raised if raised.isidentifier() else kind, "text": text}
                sources[source].append(said(fault, self._sentences(key)))
            elif kind in evidence.MAJOR:
                own = evidence.told(text, self._sentences(key))
                causes[f"{kind} {source}" + (f": {own}" if own else "")] += 1
        return dict(causes)

    def _compare(self, record, work):
        """The evidence of two finished sides, and the class their times belong to."""
        from daodan.core.service_registry import package_key

        a, b = (self._read(work / key) for key in "ab")
        found = evidence.comparison(record["case"], a, b)
        kind, reasons = evidence.outcome(found["before"], found["after"])
        broken = self._broken(record, a, b)
        if broken:
            kind, reasons = broken[0][0], [text for _, text in broken] + reasons
        traced = records.traced(*(self._rows(work / key) for key in "ab"))
        records.place(traced.get("premap.packages", {}).get("lost", ()), b["premap"], package_key)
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
    """A list of pairs in sequence. Started again with the same list it measures only what has no complete record. Two
    lists in one folder would share the clock, and the second would remove what the first is measuring."""
    from daodan.core.run_store import _try_lock

    parser = argparse.ArgumentParser(description=main.__doc__, fromfile_prefix_chars="@")
    parser.convert_arg_line_to_args = str.split
    parser.add_argument("--work", type=Path, required=True, help="the revisions, their caches, one project at a time")
    parser.add_argument("--out", type=Path, required=True, help="the records, a folder for each candidate")
    parser.add_argument("--runner", default="linux", help="the runner's name in the records")
    parser.add_argument("pairs", nargs="+", metavar="ab-CASE|ba-CASE")
    given = parser.parse_args(argv)
    asked = [name.partition("-")[::2] for name in given.pairs]
    if unknown := [
        name
        for name, (order, case) in zip(given.pairs, asked, strict=True)
        if order not in ("ab", "ba") or case not in CASES
    ]:
        parser.error(f"no such pair: {' '.join(unknown)}")
    if len({case for _, case in asked}) != len(asked):
        parser.error("a case is named twice")
    given.work.mkdir(parents=True, exist_ok=True)
    with (given.work / "lock").open("a+b") as lock:  # the system frees it when this process ends, however it ends
        if not _try_lock(lock.fileno()):
            print(f"another list is at work in {given.work}", file=sys.stderr)
            return 3
        return _measure(asked, given)


def _measure(asked, given):
    out = given.out / pins()["b"]["commit"][:12]  # a pair of another candidate is not a pair already measured
    out.mkdir(parents=True, exist_ok=True)
    before = {case: read(log) for _, case in asked if (log := out / f"{case}.log").is_file()}
    left = [(order, case) for order, case in asked if case not in before or not evidence.measured(before[case])]
    print(f"{len(asked) - len(left)} of {len(asked)} pairs already have a complete record", flush=True)
    if not left:
        return 0
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # so that a stopped list ends the side at work
    session = Session(given.work, machine(given.runner, os.environ.get("MERCURY_KIRI_SLOT"))).open()
    lost = 0
    for order, case in left:
        last = before.get(case)
        earlier = [*last.pop("earlier"), last] if last else []  # what an attempt that did not end well said stays
        record = session.pair(case, order, out, earlier)
        lost += not evidence.measured(record)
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
        assert evidence.measured(record), record["cause"] or record["reasons"]  # after the record is written
