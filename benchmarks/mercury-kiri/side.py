"""One side of a pair: fetch a revision of Daodan, run its steps 1 to 4 on a project, read back what they leave.

Nothing here imports Daodan or a test framework when the file loads: `analyse` and `describe` run in a fresh interpreter,
where the measured revision is the only Daodan. `capture.py` holds the historical pair to its pins and assertions.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from datetime import datetime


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
    stack = read(snapshot / "stack.json")
    record["stack"] = {"found": [i["id"] for i in stack["found"]], "digest": stack["inventory_digest"]}
    record["modules"] = {
        "modules": [
            m for m in read(snapshot / "modules.json")["modules"] if m.get("provenance") in ("build", "virtual")
        ]
    }
    record["premap"] = read(snapshot / "premap.json")
    record["technologies"] = read(snapshot / "technologies.json")
    return record
