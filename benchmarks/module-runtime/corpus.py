"""Historical corpus settings and shard scheduling, exercised with a mock worker.

The original CLI is archived at c3f116eca. New runs need a GitHub Actions worker.
"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent


def environment(discovery: bool, planner: bool, given=os.environ) -> dict[str, str]:
    """The run's settings over the launcher's own environment. The planner turns the discovery on and, everything
    being on by default, a whole batch of correction rounds (`KIRI_SKILLS` is `both` by itself); without the planner
    no round is asked, whatever the environment says."""
    return {**given, "KIRI_CORPUS_LLM": "1" if discovery or planner else "0", "KIRI_PLANNER": "1" if planner else "0",
            "KIRI_CORRECT": (given.get("KIRI_CORRECT") or "3") if planner else "0"}


def launch(out: Path, only: str, shards: int, workers: int, limit: int, env: dict[str, str]) -> int:
    """`shards` runs of `modal_corpus.py`, `limit` at once, `workers` project VMs in each, then the report."""
    out.mkdir(parents=True, exist_ok=True)

    def shard(index: int) -> int:
        with (out / f"launch-{index}.log").open("wb") as log:
            return subprocess.run(
                [sys.executable, "-m", "modal", "run", str(HERE / "modal_corpus.py"), "--only", only,
                 "--shard", str(index), "--shards", str(shards), "--parallel", str(workers),
                 "--out", str(out / f"kiri-corpus-{index}.json")],
                env=env, stdout=log, stderr=subprocess.STDOUT, check=False).returncode

    with ThreadPoolExecutor(max_workers=min(limit, shards)) as pool:
        codes = list(pool.map(shard, range(shards)))
    # the report is written for an incomplete run too: what ran stays readable
    with (out / "report.log").open("wb") as log:
        subprocess.run([sys.executable, str(HERE / "summarize.py"), "--inputs", str(out), "--out", str(out),
                        "--only", only], env=env, stdout=log, stderr=subprocess.STDOUT, check=False)
    return 1 if any(codes) else 0
