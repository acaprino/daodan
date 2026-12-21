"""Owner-authorized D03.2b measurement. One Kiri VM per pin, at most one hour per VM."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import subprocess
import sys

import modal

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "module-discovery")]
import modal_discovery  # noqa: E402
from module_owners import project_pins  # noqa: E402

REMOTE = "/repo/benchmarks/stack-coverage"
image = modal_discovery.image
for filename in ("module_owners.py", "module_scan.py", "module-after.json", "module-cases.json"):
    image = image.add_local_file(HERE / filename, f"{REMOTE}/{filename}", copy=True)
app = modal.App("daodan-module-owners", image=image)


@app.local_entrypoint()
def main(out: str):
    git = ["git", "-C", str(HERE.parents[1])]
    if subprocess.check_output([*git, "status", "--porcelain", "--", "daodan", "benchmarks", "tests/real_build_tools.py"]):
        raise SystemExit("commit the benchmark and product before measuring")
    revision = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
    pins = project_pins()
    folder = Path(out) / revision
    folder.mkdir(parents=True, exist_ok=False)
    boxes = modal.App.lookup("daodan-module-owners-vms", create_if_missing=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = {pool.submit(modal_discovery._run, boxes, pin, vm_image=image,
                            driver=f"{REMOTE}/module_owners.py", limit=3480): name for name, pin in pins.items()}
        for done in as_completed(jobs):
            name, result = jobs[done], done.result()
            row = {"case": name, "daodan": revision, **pins[name], **result}
            (folder / f"{name}.json").write_text(json.dumps(row, indent=2) + "\n", encoding="utf-8")
            print(name, row["state"], row["vm_seconds"], flush=True)
