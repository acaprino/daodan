"""The webview drivers on a real container (plan step T3.B.15): Electron, Tauri 2 and Wails, each in Daodan's image.

Each arm has a Modal VM Sandbox of its own with Docker's daemon, as `benchmarks/project-model/modal_engine.py`. In
Daodan's image (`indexers.typescript.IMAGE`, Ubuntu noble: apt from the image's own HTTP sources, as
`javascript.ARCHIVES`) `arm.sh <arm> prepare` installs the packages, the toolchain and builds the project with the
network; the container is committed, and each variant of `arm.sh <arm> drive` runs in a fresh container of that image
with no network and Daodan's memory limit (`dynamic.app.MEMORY`), so its cgroup peak is the drive's own. `drive.cjs`
prints the drive's result. Writes `results/<arm>.json`.

    modal run benchmarks/webview/modal_webview.py
    modal run benchmarks/webview/modal_webview.py --arms tauri
"""
from __future__ import annotations

import json
import struct
import time
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DOCKER = "https://download.docker.com/linux/static/stable/x86_64/docker-29.10.0.tgz"  # modal_engine.DOCKER
IMAGE = "buildpack-deps:noble@sha256:890e8b5c0040e1deff5cc7dc7b4414e67069f79e3301afc4ec5bd49d64ef13e5"  # Daodan's
MEMORY = "4g"  # dynamic.app.MEMORY
VARIANTS = {"electron": ["plain"], "tauri": ["plain", "env"],
            "tauri-react": ["build-nodebug", "http", "dev"],
            "tauri-pilot": ["build-plain", "build-nodebug", "who", "xdg", "xdg-inspector", "http", "wrap"],
            "wails": ["plain", "noname", "env", "dev-plain", "dev-env"]}

image = (modal.Image.debian_slim(python_version="3.13")
         .apt_install("ca-certificates", "curl", "iptables", "xz-utils", "procps")
         .run_commands(f"curl -fsSL {DOCKER} -o /tmp/d.tgz && mkdir -p /opt/docker && "
                       "tar -xzf /tmp/d.tgz -C /opt/docker --strip-components=1")
         .add_local_dir(HERE, "/bench", copy=True, ignore=["results/**", "README.md", "**/__pycache__/**"])
         .add_local_dir(REPO / "benchmarks/project-model/fixtures/sys-rust-tauri", "/bench/fixtures/sys-rust-tauri",
                        copy=True, ignore=["expected.json"])
         .add_local_dir(REPO / "benchmarks/project-model/fixtures/mix-poly-firebase", "/bench/fixtures/mix-poly-firebase",
                        copy=True, ignore=["expected.json"])
         .add_local_file(REPO / "daodan/core/dynamic/app.cjs", "/bench/daodan/app.cjs", copy=True)
         .add_local_file(REPO / "daodan/core/dynamic/explore.cjs", "/bench/daodan/explore.cjs", copy=True))
app = modal.App("daodan-webview", image=image)


def icon(size: int = 32) -> bytes:
    """An RGBA PNG for a Tauri fixture without `icons/icon.png` (tauri-codegen reads it on Linux)."""
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = b"".join(b"\x00" + b"\x30\x60\x90\xff" * size for _ in range(size))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def run(box: modal.Sandbox, arm: str, *argv: str, timeout: int) -> tuple[int, list[str]]:
    process = box.exec(*argv, timeout=timeout)
    lines = "".join(process.stdout).splitlines()  # the stream comes in chunks, not lines
    code = process.wait()
    for line in lines:
        print(f"[{arm}] {line.rstrip()[:400]}", flush=True)
    if code:
        print(f"[{arm}] exit {code} {process.stderr.read()[-800:]}", flush=True)
    return code, lines


def measure(arm: str) -> dict:
    boxes = modal.App.lookup("daodan-webview-boxes", create_if_missing=True)
    box = modal.Sandbox.create(image=image, app=boxes, cpu=8, memory=16384, timeout=3600,
                               experimental_options={"vm_runtime": True})
    record: dict = {"arm": arm, "sandbox": box.object_id, "measures": {}, "drives": {}, "logs": []}

    def keep(lines: list[str]) -> None:
        for line in lines:
            if line.startswith("MEASURE "):
                _, _, key, *value = line.split(" ", 3)
                record["measures"][key] = (value or [""])[0]
            elif line.startswith("LOG "):
                record["logs"].append(line[4:][:300])
    try:
        box.exec("sh", "-c", "PATH=/opt/docker:$PATH nohup dockerd > /tmp/dockerd.log 2>&1 &")
        for _ in range(90):
            if box.exec("/opt/docker/docker", "info", timeout=30).wait() == 0:
                break
            time.sleep(1)
        box.exec("python", "-c", f"import os; os.makedirs('/bench/gen', exist_ok=True); "
                                 f"open('/bench/gen/icon.png', 'wb').write({icon()!r})").wait()
        docker = "/opt/docker/docker"
        started = time.time()
        run(box, arm, docker, "pull", "-q", IMAGE, timeout=600)
        record["measures"]["pull.seconds"] = round(time.time() - started)
        _, lines = run(box, arm, docker, "image", "inspect", "--format", "{{.Size}}", IMAGE, timeout=60)
        record["measures"]["size.base_image"] = lines[-1] if lines else ""
        started = time.time()
        _, lines = run(box, arm, docker, "run", "--name", "prep", "-v", "/bench:/bench:ro", IMAGE,
                       "bash", "/bench/arm.sh", arm, "prepare", timeout=3000)
        record["measures"]["prepare.seconds"] = round(time.time() - started)
        keep(lines)
        run(box, arm, docker, "commit", "prep", "prepared", timeout=600)
        _, lines = run(box, arm, docker, "image", "inspect", "--format", "{{.Size}}", "prepared", timeout=60)
        record["measures"]["size.prepared_image"] = lines[-1] if lines else ""
        for variant in VARIANTS[arm]:
            started = time.time()
            name = f"drive-{variant}"
            _, lines = run(box, arm, docker, "run", "--name", name, "--network", "none", "--memory", MEMORY,
                           "-v", "/bench:/bench:ro", "prepared", "bash", "/bench/arm.sh", arm, "drive", variant,
                           timeout=1200)
            keep(lines)
            if variant.startswith("build-"):  # a build that ended well is what the next variants drive
                if any(line.startswith(f"MEASURE {arm} {variant}.exit 0") for line in lines):
                    run(box, arm, docker, "commit", name, "prepared", timeout=600)
                run(box, arm, docker, "rm", name, timeout=60)
                continue
            run(box, arm, docker, "rm", name, timeout=60)
            result = next((json.loads(line[len("RESULT "):]) for line in lines if line.startswith("RESULT ")), None)
            record["drives"][variant] = {**(result or {"error": "no RESULT line"}),
                                         "container_seconds": round(time.time() - started)}
    finally:
        box.terminate()
    return record


@app.local_entrypoint()
def main(arms: str = "electron,tauri,wails", out: str = str(HERE / "results")):
    chosen = [arm for arm in arms.split(",") if arm]
    if unknown := set(chosen) - set(VARIANTS):
        raise SystemExit(f"unknown arms: {sorted(unknown)}")
    with ThreadPoolExecutor(len(chosen)) as pool:
        for record in pool.map(measure, chosen):
            Path(out).mkdir(parents=True, exist_ok=True)
            (Path(out) / f"{record['arm']}.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
            print("WROTE", record["arm"], json.dumps(record["drives"])[:600], flush=True)
