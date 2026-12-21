"""One owner-authorized W1 or W2 run, one fresh Kiri VM per pinned project. Never called by CI."""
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
image = modal_discovery.image
for name in ("native.py", "edited_calls.py", "calls.py", "entry_measure.py", "cases.tsv", "entries.tsv", "calls.tsv"):
    image = image.add_local_file(HERE / name, f"{REMOTE}/{name}", copy=True)
app = modal.App("daodan-w1", image=image)


@app.local_entrypoint()
def main(out: str, only: str = "", edited: bool = False):
    cases = [item for item in native.plan(only) if not edited or item["calls"]]
    if not cases:
        raise SystemExit("no cases with the requested labels")
    git = ["git", "-C", str(native.REPO)]
    if subprocess.check_output([*git, "status", "--porcelain", "--", "daodan", "benchmarks", "tests/real_build_tools.py"]):
        raise SystemExit("commit the benchmark and product before measuring")
    revision = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
    folder = Path(out) / revision
    if edited:
        folder /= "edited"
        # Start the longest W1 jobs first. Keep each project's one hour inclusive of VM shutdown.
        baseline = (HERE / "results/native.jsonl").read_bytes().splitlines()
        seconds = {row["case"]: row["vm_seconds"] for row in map(json.loads, baseline)}
        cases.sort(key=lambda item: -seconds[item["case"]])
    folder.mkdir(parents=True, exist_ok=True)
    boxes = modal.App.lookup("daodan-w1-vms", create_if_missing=True)

    def run(case):
        target = folder / (case["case"] + ".json")
        if target.exists():
            return
        if edited:
            try:
                target.with_suffix(".started").touch(exist_ok=False)
            except FileExistsError:
                print(case["case"], "already started", flush=True)
                return
        driver = "edited_calls.py" if edited else "native.py"
        result = modal_discovery._run(boxes, case, vm_image=image, driver=f"{REMOTE}/{driver}",
                                      limit=3480 if edited else modal_discovery.LIMIT)
        record = {"case": case["case"], "commit": case["commit"], "daodan": revision, **result}
        target.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        print(case["case"], result["state"], result["vm_seconds"], flush=True)

    with ThreadPoolExecutor(max_workers=4 if edited else 1) as pool:
        list(pool.map(run, cases))
