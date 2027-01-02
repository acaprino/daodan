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
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))

from side import analyse, checkout, describe, read, read_arm  # noqa: E402

PINS = {"a": "22ec9e842f4d2cc70a8eaa97b824e7ce779dd5fb", "b": "c13de38e55565b183f27598d615e9c4711e316aa"}


def measure(root, case, arm):
    """In a fresh interpreter, one side of the historical pair."""
    src, out = root / arm, root / case / arm
    result, seconds = analyse(src, root / case / "project", out)
    assert result["state"] == "ran"
    meta, inventory, digest = describe(src, case, out / "snapshot", result, seconds)
    assert ("renovate" in meta["sources"]) == (arm == "a")
    stack = read(out / "snapshot/stack.json")
    assert "stack-analyser" in stack["ran"]
    assert stack["inventory_digest"] == digest
    meta = {"mode": "github", "slot": os.environ["GITHUB_RUN_ID"], **meta}
    (out / "measurement.json").write_text(json.dumps({"meta": meta, "inventory": inventory}), encoding="utf-8")


def pair(root, case, order):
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
        subprocess.run(
            [sys.executable, "-I", "-B", str(Path(__file__).resolve()), str(root), case, arm],
            cwd=root,
            env={**os.environ, "DAODAN_SHARED_DIR": str(root / "shared")},
            check=True,
            timeout=65 * 60,
        )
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
        result = pair(runner, case, order)
        assert "renovate" in result["before"]["ran"], result["before"]["errors"]
        (tmp_path / f"{case}.log").write_text(json.dumps(result, separators=(",", ":")), encoding="utf-8")
        print("Measured", case, result["before"]["s"], result["after"]["s"], flush=True)
        shutil.rmtree(runner / case, onexc=_unlock)
