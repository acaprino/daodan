"""One owner-authorized W1, W2 or W3 run, one fresh Kiri VM per pinned project. Never called by CI."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys

import modal

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "module-discovery")]

import modal_discovery  # noqa: E402
import native  # noqa: E402

REMOTE = "/repo/benchmarks/minimum-product"
image = modal_discovery.image.add_local_file(HERE.parent / "module-runtime" / "observer_suites.py",
                                             "/repo/benchmarks/module-runtime/observer_suites.py", copy=True)
for name in ("_meter.py", "native.py", "edited_calls.py", "observed_calls.py", "calls.py", "entry_measure.py",
             "cases.tsv", "entries.tsv", "calls.tsv"):
    image = image.add_local_file(HERE / name, f"{REMOTE}/{name}", copy=True)
app = modal.App("daodan-w1", image=image)


@app.local_entrypoint()
def main(out: str, only: str = "", edited: bool = False, observed: bool = False, test_seconds: int = 0):
    if edited and observed:
        raise SystemExit("choose one measurement at a time")
    if test_seconds and (not observed or not 0 < test_seconds < 1800):
        raise SystemExit("use --test-seconds with --observed and less than the shortest suite timeout (1800)")
    mode = "observed" if observed else "edited" if edited else ""
    cases = [item for item in native.plan(only) if not mode or item["calls"]]
    if not cases:
        raise SystemExit("no cases with the requested labels")
    git = ["git", "-C", str(native.REPO)]
    if subprocess.check_output([*git, "status", "--porcelain", "--", "daodan", "benchmarks", "tests/real_build_tools.py"]):
        raise SystemExit("commit the benchmark and product before measuring")
    revision = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
    folder = Path(out) / revision
    if mode:
        folder /= f"{mode}-{test_seconds}s" if test_seconds else mode
        # Start the longest W1 jobs first (max across retries; unknown cases last).
        baseline = (HERE / "results/native.jsonl").read_bytes().splitlines()
        seconds = {}
        for row in map(json.loads, baseline):
            seconds[row["case"]] = max(seconds.get(row["case"], 0), row.get("vm_seconds", 0))
        cases.sort(key=lambda item: -seconds.get(item["case"], 0))
    folder.mkdir(parents=True, exist_ok=True)
    boxes = modal.App.lookup("daodan-w1-vms", create_if_missing=True)
    mounted = image.env({"KIRI_OBSERVED_TEST_SECONDS": str(test_seconds)}) if test_seconds else image

    def run(case):
        target = folder / (case["case"] + ".json")
        if target.exists():
            return
        if mode:
            try:
                target.with_suffix(".started").touch(exist_ok=False)
            except FileExistsError:
                print(case["case"], "already started", flush=True)
                return
        driver = f"{mode}_calls.py" if mode else "native.py"
        result = modal_discovery._run(boxes, case, vm_image=mounted, driver=f"{REMOTE}/{driver}",
                                      limit=3480 if mode else modal_discovery.LIMIT)
        record = {"case": case["case"], "commit": case["commit"], "daodan": revision, **result}
        target.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        print(case["case"], result["state"], result["vm_seconds"], flush=True)

    with ThreadPoolExecutor(max_workers=4 if mode else 1) as pool:
        list(pool.map(run, cases))
