"""One owner-authorized W1 run, one fresh Kiri VM per pinned project. Never called by CI."""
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
for name in ("native.py", "calls.py", "entry_measure.py", "cases.tsv", "entries.tsv", "calls.tsv"):
    image = image.add_local_file(HERE / name, f"{REMOTE}/{name}", copy=True)
app = modal.App("daodan-w1", image=image)


@app.local_entrypoint()
def main(out: str, only: str = ""):
    cases = list(native.plan(only))
    git = ["git", "-C", str(native.REPO)]
    if subprocess.check_output([*git, "status", "--porcelain", "--", "daodan", "benchmarks", "tests/real_build_tools.py"]):
        raise SystemExit("commit the benchmark and product before measuring")
    revision = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
    folder = Path(out) / revision
    folder.mkdir(parents=True, exist_ok=True)
    boxes = modal.App.lookup("daodan-w1-vms", create_if_missing=True)
    for case in cases:
        target = folder / (case["case"] + ".json")
        if target.exists():
            continue
        result = modal_discovery._run(boxes, case, vm_image=image, driver=f"{REMOTE}/native.py")
        record = {"case": case["case"], "commit": case["commit"], "daodan": revision, **result}
        target.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        print(case["case"], result["state"], result["vm_seconds"], flush=True)
