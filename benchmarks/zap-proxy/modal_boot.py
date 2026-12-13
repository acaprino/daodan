"""Kiri across two Linux boots. Only the optional fixed toy visit produces traffic; the scanner reads a synthetic HAR."""
import json
from pathlib import Path
import secrets
import sys

import modal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tests"))
from modal_engine_pytest import image  # noqa: E402

app = modal.App("daodan-kiri-boot")


@app.local_entrypoint()
def main(visit: bool = False, scanner: bool = False):
    if visit and scanner:
        raise SystemExit("choose one control")
    guest = image
    # the scanner's marker stays in this process: the restored disk is searched for it
    marker = "Z1-BOOT-" + secrets.token_hex(16) if scanner else ""
    if visit or scanner:
        sys.path.insert(0, str(HERE))
        from modal_handoff import guest_image
        guest = guest_image(kiri=visit)
        for name in ("handoff.py", "scanner.py", "modal_probe.py", "boot_visit.py" if visit else "boot_scan.py"):
            guest = guest.add_local_file(HERE / name, "/opt/probe/" + name, copy=True)
    guest = guest.add_local_file(HERE / "boot.py", "/opt/probe/boot.py", copy=True)
    report = {"passed": False}
    for step in ("before", "after"):
        live = (visit or scanner) and step == "before"
        box = modal.Sandbox.create(app=app, image=guest, runtime="vm", cpu=2, memory=4096, timeout=720)
        try:
            if box.tunnels():
                raise SystemExit("unexpected Modal tunnel")
            run = box.exec("env", "-u", "DAODAN_SHARED_DIR", "-u", "XDG_CACHE_HOME", "HOME=/root",
                           "PYTHONPATH=/repo", "KIRI_BOOT_TRIAL=1", f"KIRI_VISIT={int(visit)}",
                           f"KIRI_SCAN={int(scanner)}", "Z1_RUNTIME=vm", f"Z1_BOOT_MARKER={marker}",
                           "python", "-B", "/opt/probe/boot.py", step, workdir="/repo", timeout=600)
            raw = next(iter(run.stdout), "") if live else run.stdout.read()
            if not raw or len(raw) > 1024 or box.tunnels() or (not live and run.wait()):
                report[step] = {"completed": False}
                break
            row = report[step] = json.loads(raw)
            if not row or not all(type(v) is bool for v in row.values()):
                raise SystemExit("unexpected control result")
            if live and visit:
                report["registry"] = {host: "once" if row.pop(host + "_once") else "already allowed"
                                      for host in ("mcr.microsoft.com", "docker.io")}
            if step == "before" and all(row.values()):
                guest = box.snapshot_filesystem(timeout=120, ttl=600)
                if live:
                    row["still_running"] = run.poll() is None and not box.tunnels()
                if live and scanner:  # ZAP outlived the snapshot, so it ran during it
                    row["scanner_alive"] = box.exec("pgrep", "-f", "zap-" + "[0-9]", timeout=10).wait() == 0
        finally:
            box.terminate()
        if not row or not all(row.values()):
            break
    report["passed"] = all(report.get(step) and all(report[step].values()) for step in ("before", "after"))
    print(json.dumps(report))
    (HERE / "results" / ("boot-visit.json" if visit else "boot-scanner.json" if scanner else "boot.json")).write_text(
        json.dumps(report, indent=1) + "\n", encoding="utf-8")
    if not report["passed"]:
        raise SystemExit(1)
