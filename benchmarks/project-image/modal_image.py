"""Benchmark `T3.B.24`: BuildKit rootless building project images beside Daodan's container.

Runs Docker 29.10.0 inside a Modal VM Sandbox (same model as `benchmarks/project-model/modal_engine.py`), starts
`moby/buildkit:<premap.dockerfile.VERSION>-rootless` as a sidecar container on Daodan's `--internal` network behind
Daodan's `PROXY_SCRIPT` (never `--privileged`, never nested Docker), and loads built images into the engine.

    PYTHONUTF8=1 PYTHONIOENCODING=utf-8 modal run benchmarks/project-image/modal_image.py \
        --out benchmarks/project-image/results/buildkit-rootless.json
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]

DOCKER = "https://download.docker.com/linux/static/stable/x86_64/docker-29.10.0.tgz"
# Matches `daodan/core/premap/compose.py:DOWNLOAD` (checked by `driver.py` against `compose.DOWNLOAD`).
COMPOSE_URL = "https://github.com/docker/compose/releases/download/v5.6.1/docker-compose-linux-x86_64"
COMPOSE_SHA = "47737f4236e6d3ccea7291995203f8f018058783b4c3a9469119811a0b5db8c0"
FIXTURES = REPO / "benchmarks/project-model/fixtures"

image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("ca-certificates", "curl", "iptables", "xz-utils", "procps", "git")
    .pip_install("PyYAML>=6", "jsonpointer==3.0.0", "tree-sitter==0.26.0", "tree-sitter-language-pack==1.13.5")
    .run_commands(
        f"curl -fsSL {DOCKER} -o /tmp/d.tgz && mkdir -p /opt/docker && "
        "tar -xzf /tmp/d.tgz -C /opt/docker --strip-components=1 && rm /tmp/d.tgz",
        f"mkdir -p /opt/bin && curl -fsSL {COMPOSE_URL} -o /opt/bin/docker-compose && "
        f"echo '{COMPOSE_SHA}  /opt/bin/docker-compose' | sha256sum -c - && chmod +x /opt/bin/docker-compose",
    )
    .add_local_file(REPO / "daodan/__init__.py", "/daodan/daodan/__init__.py", copy=True)
    .add_local_dir(REPO / "daodan/core", "/daodan/daodan/core", copy=True, ignore=["**/__pycache__/**"])
    .add_local_dir(REPO / "daodan/data", "/daodan/daodan/data", copy=True)
    .add_local_file(HERE / "driver.py", "/daodan/driver.py", copy=True)
    .add_local_dir(FIXTURES / "mix-infra-compose", "/work/fixtures/mix-infra-compose", copy=True,
                   ignore=["**/node_modules/**", "expected.json"])
    .add_local_dir(FIXTURES / "py-fastapi-compose", "/work/fixtures/py-fastapi-compose", copy=True,
                   ignore=["expected.json"])
    .add_local_dir(FIXTURES / "jvm-spring-boot-managed", "/work/fixtures/jvm-spring-boot-managed", copy=True,
                   ignore=["expected.json"])
    .add_local_file(FIXTURES / "real-bank-of-anthos/source.json",
                    "/work/fixtures/real-bank-of-anthos/source.json", copy=True)
    .add_local_file(FIXTURES / "real-svc-voting-app/source.json",
                    "/work/fixtures/real-svc-voting-app/source.json", copy=True)
)
app = modal.App("daodan-project-image", image=image)


@app.local_entrypoint()
def main(out: str = "benchmarks/project-image/results/buildkit-rootless.json"):
    boxes = modal.App.lookup("daodan-project-image-boxes", create_if_missing=True)
    box = modal.Sandbox.create(
        image=image, app=boxes, cpu=4, memory=16384, timeout=3600,
        experimental_options={"vm_runtime": True},
    )
    result = None
    try:
        box.exec("sh", "-c", "PATH=/opt/docker:$PATH nohup dockerd > /tmp/dockerd.log 2>&1 &")
        for _ in range(90):
            if box.exec("/opt/docker/docker", "info", timeout=30).wait() == 0:
                break
            time.sleep(1)
        process = box.exec("python", "/daodan/driver.py", timeout=3300)
        lines = "".join(process.stdout).splitlines()
        for line in lines:
            if line.startswith("RESULT "):
                result = json.loads(line[len("RESULT "):])
            else:
                print(line.rstrip()[:400], flush=True)
        code = process.wait()
        err_tail = process.stderr.read()[-1500:]
        print("driver exit", code, err_tail, flush=True)
    finally:
        box.terminate()
    if out and result:
        target = Path(out) if Path(out).is_absolute() else REPO / out
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        print("WROTE", target, flush=True)
