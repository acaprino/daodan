"""One explicitly selected pytest item per real comparison on the Windows containers workflow.

The host runs Daodan's own measurement driver. Projects, installs and build tools stay in Kiri.
Only the reduced pair goes to pytest's temporary tree for the workflow's logs artifact.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PINS = {"a": "22ec9e842f4d2cc70a8eaa97b824e7ce779dd5fb", "b": "318b333762e0e28c4c4106e0869eccb12ab57611"}


def checkout(folder, commit):
    """Fetch only the measured application, bundled readers, corpus records and their benchmark helpers."""
    folder.mkdir()

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=folder, timeout=240, text=True).strip()

    git("init", "-q")
    git("remote", "add", "origin", "https://github.com/acaprino/daodan.git")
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


def measure(root, case, arm):
    """In a fresh interpreter, use just this revision's Daodan modules and packaged data."""
    src = root / arm
    sys.path[:0] = [str(src), str(src / "benchmarks/step4-baseline"), str(src / "benchmarks/module-discovery")]
    import baseline as base
    import discovery

    from daodan.core import container, stack_analyser
    from daodan.core.snapshot_store import inventory_digest, open_snapshot

    project = root / case / "project"
    out = root / case / arm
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
    assert result["state"] == "ran"
    starts, steps = {}, {}
    for line in (snap / "pipeline-events.jsonl").read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        step = event.get("step")
        if event["kind"] == "step.started":
            starts[step] = datetime.fromisoformat(event["at"])
        elif event["kind"] == "step.finished" and step in starts:
            steps[step] = round((datetime.fromisoformat(event["at"]) - starts[step]).total_seconds(), 3)
    sources = {k.partition("@")[0]: v for k, v in result["premap"]["sources"].items()}
    assert ("renovate" in sources) == (arm == "a")
    stack = base.read(snap / "stack.json")
    assert "stack-analyser" in stack["ran"]
    with open_snapshot(snap / "manifest.sqlite") as store:
        assert stack["inventory_digest"] == inventory_digest(store)
        inventory = {
            "header": [store.get(k) for k in ("schema", "root", "target", "scope")],
            "files": {path: [v.get("raw_hash"), v.get("language")] for path, v in store.iter_listed()},
        }
    meta = {
        "mode": "github",
        "slot": os.environ["GITHUB_RUN_ID"],
        "seconds": seconds,
        "steps": steps,
        "started": min(starts.values()).isoformat(),
        "network": result["network"],
        "sources": sources,
        "commit": base.read(src / "examples" / case / "source.json")["commit"],
        "kiri": container.KIRI_VERSION,
        "analyzer": stack_analyser.VERSION,
    }
    (out / "measurement.json").write_text(json.dumps({"meta": meta, "inventory": inventory}), encoding="utf-8")


def read_arm(directory):
    def read(path):
        return json.loads(path.read_bytes())

    record = read(directory / "measurement.json")
    snapshot = directory / "snapshot"
    stack = read(snapshot / "stack.json")
    graph = read(snapshot / "modules.json")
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


def pair(root, case, order, logs=None):
    sys.path.insert(0, str(HERE))
    import kiri_evidence as evidence

    sys.path.insert(0, str(root / "b/tests"))
    from real_build_tools import checkout_source

    work = root / case
    work.mkdir()
    project = work / "project"
    left, right = [json.loads((root / key / "examples" / case / "source.json").read_bytes()) for key in PINS]
    assert left == right
    checkout_source(project, left)
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=project, text=True).strip() == left["commit"]
    for arm in order:
        print("Measuring", case, arm, flush=True)
        try:
            subprocess.run(
                [sys.executable, "-I", "-B", "-X", "faulthandler", str(Path(__file__).resolve()), str(root), case, arm],
                cwd=root,
                env={**os.environ, "DAODAN_SHARED_DIR": str(root / "shared")},
                check=True,
                timeout=65 * 60,
            )
        except subprocess.CalledProcessError as error:
            # The revision that finished first is still a whole run: its record says which one broke.
            done = {key: read_arm(work / key) for key in order[: order.index(arm)]}
            if logs and done:
                half = {"case": case, "order": order, "broke": [arm, error.returncode]}
                half.update({{"a": "before", "b": "after"}[key]: evidence.outline(said) for key, said in done.items()})
                half["npm"] = {key: evidence.npm(said) for key, said in done.items()}
                (logs / f"{case}.log").write_text(json.dumps(half, separators=(",", ":")), encoding="utf-8")
            raise
    a, b = [read_arm(work / key) for key in PINS]
    data = evidence.compare(case, a, b)
    data["order"] = order
    data["pins"] = PINS
    data["decisions"] = {
        k: [
            {"host_hash": evidence.digest(e.get("host")), "port": e.get("port"), "answer": e.get("answer")}
            for e in item["meta"]["network"]
        ]
        for k, item in [("a", a), ("b", b)]
    }
    return data


if __name__ == "__main__":
    measure(Path(sys.argv[1]), *sys.argv[2:])
else:
    import shutil

    import pytest

    from daodan.core.repository import _unlock

    @pytest.fixture(scope="session")
    def runner():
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
            root = Path(temp)
            for key, commit in PINS.items():
                checkout(root / key, commit)
            warm = pair(root, "python-semver", "ab")
            assert "renovate" in warm["before"]["ran"]
            shutil.rmtree(root / "python-semver", onexc=_unlock)
            yield root

    # The workflow default is for a single container test. A pair includes two complete
    # discoveries and, on the first item, a cold Kiri installation and both warm-ups.
    @pytest.mark.timeout(140 * 60)
    @pytest.mark.parametrize("case", sorted(path.parent.name for path in (REPO / "examples").glob("*/source.json")))
    @pytest.mark.parametrize("order", ("ab", "ba"))
    def test_pair(runner, tmp_path, case, order):
        """Select one or more complete test IDs; an omitted ID must never launch the corpus."""
        node = f"test_pair[{order}-{case}]"
        if f"::{node}" not in os.environ.get("PYTEST_ADDOPTS", ""):
            pytest.skip("select the pair explicitly")
        result = pair(runner, case, order, tmp_path)
        assert "renovate" in result["before"]["ran"], result["before"]["errors"]
        (tmp_path / f"{case}.log").write_text(json.dumps(result, separators=(",", ":")), encoding="utf-8")
        print("Measured", case, result["before"]["s"], result["after"]["s"], flush=True)
        shutil.rmtree(runner / case, onexc=_unlock)
