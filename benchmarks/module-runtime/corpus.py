"""Launch a Kiri corpus run on Modal from this machine, a cloud session or the owner's computer.

`plan.py` sizes the run: its shards, each one `modal run` of `modal_corpus.py` with its own VMs, and how many go at
once. The shards (`kiri-corpus-<shard>.json`), each launch's output (`launch-<shard>.log`) and the report of
`summarize.py` land in `--out`. No hosted runner waits for Modal: a machine that only waits is paid by the minute
there, and costs nothing here (AGENTS.md). The other settings are the `KIRI_*` variables `modal_corpus.py` reads, taken
from the environment of whoever launches (README, «Parameters»).

    uv run --with 'modal[api-proxy-support]' python benchmarks/module-runtime/corpus.py --out <folder> --only <cases>
"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plan  # noqa: E402  (the sibling script, as `modal_corpus.py` takes it)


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


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True, help="the folder of the shards, the logs and the report")
    parser.add_argument("--only", default="", help="comma-separated cases; default: the whole catalogue")
    parser.add_argument("--discovery", action="store_true", help="the model reads each project's commands")
    parser.add_argument("--planner", action="store_true", help="discovery with the per-module planner")
    parser.add_argument("--wide", action="store_true", help="more shards at once (plan.py)")
    args = parser.parse_args()
    catalogue = set(plan.catalogue(HERE.parents[1]))
    selected = set(filter(None, args.only.split(","))) or catalogue
    if unknown := selected - catalogue:  # a wrong name stops the launch before anything is paid
        raise SystemExit(f"unknown cases: {', '.join(sorted(unknown))}")
    shards, workers, limit = plan.plan(len(selected), discovery=args.discovery or args.planner, wide=args.wide,
                                       bounded_reader=True)
    code = launch(args.out, args.only, shards, workers, limit, environment(args.discovery, args.planner))
    print(f"complete, see {args.out}" if code == 0 else f"incomplete, see {args.out}/launch-*.log", flush=True)
    raise SystemExit(code)


if __name__ == "__main__":
    main()
