"""Empty Kiri volumes across two Linux boots. No project, scanner data or host mount."""
import json
from pathlib import Path
import sys

import modal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tests"))
from modal_engine_pytest import image  # noqa: E402

app = modal.App("daodan-kiri-boot")


@app.local_entrypoint()
def main():
    guest = image.add_local_file(HERE / "boot.py", "/opt/probe/boot.py", copy=True)
    report = {"passed": False}
    for step in ("before", "after"):
        box = modal.Sandbox.create(app=app, image=guest, runtime="vm", cpu=2, memory=4096, timeout=360)
        try:
            if box.tunnels():
                raise SystemExit("unexpected Modal tunnel")
            run = box.exec("env", "-u", "DAODAN_SHARED_DIR", "-u", "XDG_CACHE_HOME", "HOME=/root",
                           "PYTHONPATH=/repo", "KIRI_BOOT_TRIAL=1", "python", "-B", "/opt/probe/boot.py", step,
                           workdir="/repo", timeout=250)
            raw = run.stdout.read()
            if run.wait() or not raw or len(raw) > 1024 or box.tunnels():
                raise SystemExit("incomplete boot control")
            row = report[step] = json.loads(raw)
            if not all(type(v) is bool for v in row.values()):
                raise SystemExit("unexpected control result")
            if step == "before" and all(row.values()):
                guest = box.snapshot_filesystem(timeout=120, ttl=600)
        finally:
            box.terminate()
        if not row or not all(row.values()):
            break
    report["passed"] = "after" in report and bool(row) and all(row.values())
    print(json.dumps(report))
    (HERE / "results" / "boot.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    if not report["passed"]:
        raise SystemExit(1)
