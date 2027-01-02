"""One side of a pair: fetch a revision of Daodan, run its steps 1 to 4 on a project, read back what they leave.

Nothing here imports Daodan or a test framework when the file loads: `analyse`, `describe` and `measure` run in a fresh
interpreter, where the measured revision is the only Daodan. `capture.py` holds the historical pair to its pins and
assertions. `candidate.py` starts this file for a side that may fail, and reads in `outcome.json` how it ended.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import time
from contextlib import suppress
from datetime import datetime, timezone
from pathlib import Path

STEP9 = Path(__file__).resolve().with_name("step9.py")


def checkout(folder, commit, origin="https://github.com/acaprino/daodan.git"):
    """Fetch only the measured application, bundled readers, corpus records and their benchmark helpers."""
    folder.mkdir()

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=folder, timeout=240, text=True).strip()

    git("init", "-q")
    git("remote", "add", "origin", origin)
    git("config", "remote.origin.promisor", "true")
    git("config", "remote.origin.partialclonefilter", "blob:none")
    git("fetch", "-q", "--depth=1", "--filter=blob:none", "origin", commit)
    git(
        "sparse-checkout",
        "set",
        "--no-cone",
        "/daodan/",
        "/benchmarks/module-discovery/*.py",
        "/benchmarks/step4-baseline/*.py",
        "/tests/references/*.py",
        "/tests/real_build_tools.py",
        "/examples/*/source.json",
        "/pyproject.toml",
    )
    git("-c", "core.hooksPath=/dev/null", "checkout", "-q", "--detach", "FETCH_HEAD")
    assert git("rev-parse", "HEAD") == commit


def read(path):
    return json.loads(path.read_bytes())


def analyse(src, project, out):
    """Steps 1 to 4 with just this revision's Daodan modules and packaged data: the driver's result and the seconds."""
    sys.path[:0] = [str(src), str(src / "benchmarks/step4-baseline"), str(src / "benchmarks/module-discovery")]
    import baseline as base
    import discovery

    # Loaded before the clock starts, as the historical driver did: their import is no part of the analysis.
    from daodan.core import container, snapshot_store, stack_analyser  # noqa: F401

    out.mkdir()
    snap = out / "snapshot"
    (out / "state.json").write_text(
        json.dumps(
            {
                "run_id": "no-ai",
                "snapshot": {"format": "sqlite", "path": "snapshot/manifest.sqlite", "storage_version": 1},
            }
        )
    )
    with base.no_model():
        base.require_kiri()
        start = time.monotonic()
        result = discovery.measure(project, snap, fast_scan=False)
        seconds = round(time.monotonic() - start, 3)
        base.verify_stubs(snap)
    return result, seconds


def steps(snap):
    """When the first step began, and the seconds of each step the journal says ended."""
    starts, ended = {}, {}
    for line in (snap / "pipeline-events.jsonl").read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        step = event.get("step")
        if event["kind"] == "step.started":
            starts[step] = datetime.fromisoformat(event["at"])
        elif event["kind"] == "step.finished" and step in starts:
            ended[step] = round((datetime.fromisoformat(event["at"]) - starts[step]).total_seconds(), 3)
    return min(starts.values()).isoformat(), ended


def describe(src, case, snap, result, seconds):
    """What a finished side says of itself and the files it read, for the process that compares the two."""
    from daodan.core import container, stack_analyser
    from daodan.core.snapshot_store import inventory_digest, open_snapshot

    started, ended = steps(snap)
    with open_snapshot(snap / "manifest.sqlite") as store:
        digest = inventory_digest(store)
        inventory = {
            "header": [store.get(k) for k in ("schema", "root", "target", "scope")],
            "files": {path: [v.get("raw_hash"), v.get("language")] for path, v in store.iter_listed()},
        }
    meta = {
        "seconds": seconds,
        "steps": ended,
        "started": started,
        "network": result["network"],
        "sources": {k.partition("@")[0]: v for k, v in result["premap"]["sources"].items()},
        "commit": read(src / "examples" / case / "source.json")["commit"],
        "kiri": container.KIRI_VERSION,
        "analyzer": stack_analyser.VERSION,
    }
    return meta, inventory, digest


def read_arm(directory):
    record = read(directory / "measurement.json")
    snapshot = directory / "snapshot"
    stack, graph = read(snapshot / "stack.json"), read(snapshot / "modules.json")
    record["stack"] = {
        "found": [i["id"] for i in stack["found"]],
        "digest": stack["inventory_digest"],
        "gaps": stack["gaps"],
    }
    record["modules"] = {
        "modules": [m for m in graph["modules"] if m.get("provenance") in ("build", "virtual")],
        "edges": graph.get("edges") or [],
    }
    record["premap"] = read(snapshot / "premap.json")
    record["technologies"] = read(snapshot / "technologies.json")
    return record


def fault(text):
    """A cause as data: the type of the error and the raw text, which only `candidate.said` may publish. Daodan writes
    an error that it did not foresee as `Type: text`, and the type is a class this process has loaded."""
    known, left = set(), [BaseException]
    while left:
        known.add((one := left.pop()).__name__)
        left += one.__subclasses__()
    kind = text.partition(": ")[0]
    return {"type": kind if kind in known else None, "text": text}


def measure(src, case, project, out):
    """A side that may fail: `outcome.json` says how it ended and its first cause (`fault`), and is there before step 9
    is asked."""
    snap = out / "snapshot"
    outcome = {"state": "failed", "began": datetime.now(timezone.utc).isoformat(), "monotonic": [time.monotonic()]}
    try:
        result, outcome["seconds"] = analyse(src, project, out)
        outcome.update(state=result["state"], network=result["network"])
        if result["state"] == "ran":
            meta, inventory, digest = describe(src, case, snap, result, outcome["seconds"])
            (out / "measurement.json").write_text(json.dumps({"meta": meta, "inventory": inventory}), encoding="utf-8")
            outcome.update(inventory_digest=digest, perimeter=perimeter(snap))
        else:
            step, said = next(iter(result["failed"].items()), ("modules.json", {"failed": "not written"}))
            outcome["cause"] = {"step": step, **fault(said["failed"])}
    except Exception as error:  # a side without a result is a result: the pair keeps it with its cause
        state = "blocked" if type(error).__name__ == "Blocked" else "failed"
        outcome.update(state=state, cause=fault(f"{type(error).__name__}: {error}"))
    outcome["monotonic"].append(time.monotonic())
    with suppress(OSError, ValueError):  # a side that failed early has no journal, or no step in it
        outcome["steps"] = steps(snap)[1]
    (out / "outcome.json").write_text(json.dumps(outcome), encoding="utf-8")
    if outcome["state"] == "ran":
        (out / "step9.json").write_text(json.dumps(step9(snap / "manifest.sqlite")), encoding="utf-8")


def perimeter(snap):
    """What the snapshot read and what it leaves out, as its header says."""
    from daodan.core.snapshot_store import open_snapshot

    with open_snapshot(snap / "manifest.sqlite") as store:
        left_out = store.get("excluded") or []
        return {
            "target": store.get("target"),
            "scope": store.get("scope"),
            "files": store.file_count,
            "excluded": [[row["path"], row["why"]] for row in left_out],
            "excluded_unknown": store.get("excluded_unknown"),
        }


def step9(manifest):
    """What `daodan/security/scan.py` would read of this side, from `step9.py` beside this file: the driver's, whatever
    revision is measured. Outside the clock, and never the reason a measured side is lost."""
    began = time.monotonic()
    try:
        spec = importlib.util.spec_from_file_location("mercury_kiri_step9", STEP9)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        answer = {"state": "ran", "inputs": module.inputs(manifest)}
        json.dumps(answer)
    except Exception as error:
        missing = isinstance(error, FileNotFoundError) and not STEP9.is_file()
        answer = {"state": "missing" if missing else "failed", "cause": fault(f"{type(error).__name__}: {error}")}
    return {**answer, "seconds": round(time.monotonic() - began, 3)}


def containers(snap):
    """For each tool that ran in Kiri: the releases its setup installed or missed, and how each phase ended.

    A phase keeps its limits and its outcome, never its command. The setup's log is text with no grammar: Daodan's own
    marks and mise's progress lines both put `tool@version` in the second word. The record of a side that was ended can
    stop in the middle of a line."""
    found = {}
    for folder in sorted((snap / "premap-runs").glob("*")):
        said = {"DAODAN-RESOLVED": set(), "DAODAN-MISSING": set(), "mise": set()}
        for log in folder.glob("results/*/stderr"):
            for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
                mark, tool = (line.split(maxsplit=2) + ["", ""])[:2]
                if mark in said and "@" in tool:
                    said[mark].add(tool)
        runs = []
        with suppress(OSError, ValueError):
            for line in (folder / "container-runs.jsonl").read_text(encoding="utf-8").splitlines():
                runs.append(json.loads(line))
        found[folder.name] = {
            "installed": sorted((said["mise"] | said["DAODAN-RESOLVED"]) - said["DAODAN-MISSING"]),
            "missing": sorted(said["DAODAN-MISSING"]),
            "phases": [
                {
                    **{k: row.get(k) for k in ("phase", "started_at", "outcome", "exit_code", "duration_seconds")},
                    **{k: (row.get("limits") or {}).get(k) for k in ("cpus", "memory", "seconds")},
                }
                for row in runs
            ],
        }
    return found


def reset(src):
    """End what a killed side left running: an engine nobody stopped goes when a new one starts."""
    sys.path.insert(0, str(src))
    from daodan.core import container

    with container.lease() as engine:
        container.sweep(engine)


if __name__ == "__main__":
    if sys.argv[1] == "reset":
        reset(Path(sys.argv[2]))
    else:
        measure(Path(sys.argv[1]), sys.argv[2], *map(Path, sys.argv[3:]))
