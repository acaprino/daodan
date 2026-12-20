"""Run Step 4 on the cases of `cases.json` (or `--only`) on this machine, `--repeat` times each, and keep one result
per run in `--out` for `compare.py`. Only the fast scan runs here (`--mode fast`, the readers): a model source needs
Daodan's container, and Kiri needs cgroup v2, which a cloud session lacks; the full scan is `modal_discovery.py`.
Nothing of a project runs on this machine either way.

    uv run python benchmarks/module-discovery/run.py --out <folder> [--only a,b] [--repeat 3]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))
import discovery  # noqa: E402  (the sibling driver)


def selected(only: str) -> list[dict]:
    """The cases to run, each with its `source.json`; a name outside the corpus stops the run before it starts."""
    listed = [one["case"] for one in json.loads((HERE / "cases.json").read_text(encoding="utf-8"))["cases"]]
    names = [name for name in only.split(",") if name] or listed
    unknown = [name for name in names if not (REPO / "examples" / name / "source.json").is_file()]
    if unknown:
        raise SystemExit(f"unknown cases: {', '.join(unknown)}")
    return [{"case": name, **json.loads((REPO / "examples" / name / "source.json").read_text(encoding="utf-8"))}
            for name in names]


def daodan_revision() -> str:
    """The commit of Daodan that ran, marked `+dirty` when its files differ from it."""
    head = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True,
                          check=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "--", "daodan"], capture_output=True,
                           text=True, check=True).stdout.strip()
    return head + ("+dirty" if dirty else "")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True, help="results, one JSON per case and run")
    parser.add_argument("--only", default="", help="comma-separated cases; default: cases.json")
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--work", type=Path, help="checkouts and snapshots; default: <out>/work")
    args = parser.parse_args()
    work = (args.work or args.out / "work").resolve()
    revision = daodan_revision()
    for source in selected(args.only):
        case, commit = source["case"], source["commit"]
        project = work / "checkouts" / f"{case}-{commit[:8]}"
        if not project.is_dir():
            project.parent.mkdir(parents=True, exist_ok=True)
            discovery.checkout(project, source)
        for run in range(1, args.repeat + 1):
            out = work / "snapshots" / case / f"run-{run}"
            shutil.rmtree(out, ignore_errors=True)  # each run starts from no record: nothing is reused
            try:
                result = discovery.measure(project, out, fast_scan=True)
            except Exception as error:  # recorded with its cause, the other cases go on
                result = {"state": "blocked", "cause": f"{type(error).__name__}: {error}"[:2000]}
            row = {"case": case, "commit": commit, "mode": "fast", "run": run, "daodan": revision, **result}
            target = args.out / "fast" / f"{case}-{run}.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(row, ensure_ascii=False), encoding="utf-8")
            print(f"{case} run {run}: {row['state']} {row.get('seconds', '')}", flush=True)


if __name__ == "__main__":
    main()
