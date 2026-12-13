"""Z1. Launch only the fixed synthetic measurement. Keep Kiri, the HARs and ZAP inside the VM."""
import json
import sys
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tests"))
sys.path.insert(0, str(HERE))
import modal_probe as probe  # noqa: E402
from modal_engine_pytest import image  # noqa: E402

app = modal.App("daodan-zap-handoff")
CORE_HASH = "BC4s8y6SEVA6Q1rSxZTto8hI1KUI3xXlHGZgvGqP4IqPdI/a6FX9H29IDNz7vKo9l21b6LfYosScPL6M3xxyDQ=="


def guest_image(kiri=False):
    guest = image.apt_install("unzip", "curl", "openssl")
    if not kiri:
        guest = guest.apt_install("openjdk-17-jre-headless").run_commands(
                 f"curl -fsSL --retry 3 -o /tmp/zap.zip {probe.RELEASE}/{probe.PACKAGES['crossplatform']}",
                 f"echo '{probe.SHA256['crossplatform']}  /tmp/zap.zip' | sha256sum -c -",
                 "unzip -q /tmp/zap.zip -d /opt && rm /tmp/zap.zip")
    return guest.run_commands(
        "curl -fsSL --retry 3 -o /opt/core.tgz https://registry.npmjs.org/playwright-core/-/"
        f"playwright-core-{probe.PLAYWRIGHT}.tgz",
        f'test "$(openssl dgst -sha512 -binary /opt/core.tgz | openssl base64 -A)" = "{CORE_HASH}"')


@app.local_entrypoint()
def main(alpine: bool = False, kiri: bool = False, exercise: str = ""):
    if exercise and exercise not in probe.KIRI_CASES:
        raise SystemExit("use a fixed benchmark selection")
    if exercise:
        kiri = True
    if alpine and kiri:
        raise SystemExit("choose one scanner placement")
    guest = guest_image(kiri)
    entry = "kiri_compare.py" if kiri else "handoff.py"
    files = (("kiri_compare.py", "isolate.py", "read_kiri.py", "compare.cjs", "results/har-crossplatform.json")
             if kiri else ("visit.cjs", "alpine.py"))
    if exercise:
        entry = "exercise.py"
        files += ("exercise.py", "exercise.cjs", "observe.py", "resilience.py")
    for name in ("handoff.py", "scanner.py", "modal_probe.py", *files):
        guest = guest.add_local_file(HERE / name, "/opt/probe/" + name, copy=True)
    box = modal.Sandbox.create(app=app, image=guest, runtime="vm", cpu=2, memory=4096, timeout=1200)
    try:
        if box.tunnels():
            raise SystemExit("unexpected Modal tunnel")
        run = box.exec("env", "-u", "DAODAN_SHARED_DIR", "-u", "XDG_CACHE_HOME", "HOME=/root",
                       "PYTHONPATH=/repo", "Z1_RUNTIME=vm", f"Z1_ALPINE={int(alpine)}", f"Z1_CASE={exercise}",
                       "sh", "-ec", f"exec python -B /opt/probe/{entry} 2>/dev/null",
                       workdir="/repo", timeout=1080)
        # A constant marker requests a check from outside while Chromium is active.
        # Only the guest controller can see the ack. The project has no guest mount.
        if exercise in ("mixed-root", "mixed-scope"):
            chunks = iter(run.stdout)
            first = next(chunks, "")
            if first == "PILOT_ACTIVE\n":
                if box.tunnels() or box.exec("touch", "/opt/probe/tunnels-checked", timeout=5).wait():
                    raise SystemExit("external port check failed")
                first = ""
            summary = first + "".join(chunks)
        else:
            summary = run.stdout.read()
        code = run.wait()
        tunnels = len(box.tunnels())
    finally:
        box.terminate()
    if not summary:
        raise SystemExit(f"Z1 controller exited {code} without a summary")
    if tunnels or len(summary.splitlines()) != 1 or len(summary) > (24576 if exercise else 4096):
        raise SystemExit("unexpected transfer")
    result = json.loads(summary)
    result["modal_tunnels"] = tunnels
    print(json.dumps(result, indent=1))
    if exercise:
        if result.get("case") != exercise:
            raise SystemExit("unexpected case")
        output = HERE / "results" / f"exercise-{exercise}.json"
        output.parent.mkdir(exist_ok=True)
        output.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        if code or not result.get("passed"):
            raise SystemExit(1)
        return
    if code or not result.get("passed") or alpine != ("alpine" in result):
        raise SystemExit(1)
    output = HERE / "results" / ("kiri-comparison.json" if kiri else "z1-alpine.json" if alpine else "z1-modal.json")
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
