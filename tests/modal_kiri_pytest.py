"""Run the selected module checks in a Modal VM with Daodan's Kiri engine."""
from pathlib import Path

import modal

REPO = Path(__file__).resolve().parents[1]
image = (modal.Image.debian_slim(python_version="3.13")
         .apt_install("ca-certificates", "coreutils", "findutils", "iproute2", "nftables", "procps",
                      "kmod", "util-linux", "xz-utils", "git")
         .pip_install_from_pyproject(str(REPO / "pyproject.toml"))
         .pip_install("pytest")
         .add_local_dir(REPO / "daodan", "/repo/daodan", copy=True, ignore=["**/__pycache__/**"])
         .add_local_dir(REPO / "tests", "/repo/tests", copy=True,
                        ignore=["**/__pycache__/**", "**/node_modules/**", "**/.pytest_cache/**"]))
for example in ("solid-hackernews", "spring-petclinic"):
    source = f"examples/{example}/source.json"
    image = image.add_local_file(REPO / source, f"/repo/{source}", copy=True)
app = modal.App("daodan-kiri-tests", image=image)


@app.local_entrypoint()
def main():
    workspace = modal.App.lookup("daodan-kiri-test-vms", create_if_missing=True)
    box = modal.Sandbox.create(image=image, app=workspace, cpu=4, memory=16384, timeout=3600, runtime="vm")
    try:
        process = box.exec(
            "env", "PYTHONPATH=/repo", "DAODAN_BUILD_TOOLS_SMOKE=1",
            "python", "-B", "-m", "pytest", "-q", "-s", "-p", "no:cacheprovider",
            "tests/test_codebase_map_dynamic_app.py", "-k", "test_real_kiri_",
            workdir="/repo", timeout=3300, stderr=modal.StreamType.STDOUT,
        )
        for line in process.stdout:
            print(line, end="", flush=True)
        if code := process.wait():
            raise SystemExit(code)
    finally:
        box.terminate()
