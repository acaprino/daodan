"""Modal VM Sandbox runner for `T3.B.18` (OpenTelemetry auto-instrumentation vs static links and recorders).

Runs real Docker 29.10.0 in a Modal VM Sandbox and executes `driver.py` through Daodan's container code. Stopped
until it moves onto Daodan's Kiri (`STOPPED`): that Docker is not Daodan's engine, and the results it holds were
measured on it.

    PYTHONUTF8=1 PYTHONIOENCODING=utf-8 modal run benchmarks/frontiers/modal_frontiers.py
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DOCKER = "https://download.docker.com/linux/static/stable/x86_64/docker-29.10.0.tgz"
PM_FIXTURES = REPO / "tests" / "fixtures" / "benchmarks" / "project-model" / "fixtures"
# Daodan's engine is only its own Kiri, which runs on Linux as root (`daodan/core/kiri_linux.py`). This launcher still
# starts Docker (docs/backlog.md, «Kiri di Daodan su ogni sistema operativo», B3), so no sandbox starts until it
# moves onto Kiri.
STOPPED = "This launcher still starts Docker, which Daodan never uses, and is not on Kiri yet: no sandbox is started"

image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("ca-certificates", "curl", "iptables", "xz-utils", "procps", "git")
    .pip_install(
        "tree-sitter==0.26.0",
        "tree-sitter-language-pack==1.13.5",
        "sqlglot>=30",
        "PyYAML>=6",
        "protobuf==7.36.2",
        "pip-requirements-parser==32.0.1",
        "jsonpointer==3.0.0",
    )
    .run_commands(
        f"curl -fsSL {DOCKER} -o /tmp/d.tgz && mkdir -p /opt/docker && "
        "tar -xzf /tmp/d.tgz -C /opt/docker --strip-components=1"
    )
    .add_local_file(REPO / "daodan/__init__.py", "/daodan/daodan/__init__.py", copy=True)
    .add_local_dir(REPO / "daodan/core", "/daodan/daodan/core", copy=True, ignore=["**/__pycache__/**"])
    .add_local_dir(REPO / "daodan/data", "/daodan/daodan/data", copy=True, ignore=["marks/**"])
    .add_local_file(HERE / "driver.py", "/daodan/driver.py", copy=True)
    .add_local_file(HERE / "otel_node.cjs", "/daodan/otel_node.cjs", copy=True)
    .add_local_file(HERE / "otel_file_exporter.py", "/daodan/otel_file_exporter.py", copy=True)
    .add_local_dir(PM_FIXTURES / "js-vue-pnpm", "/work/fixtures/js-vue-pnpm", copy=True,
                   ignore=["**/node_modules/**", "expected.json"])
    .add_local_dir(PM_FIXTURES / "py-fastapi-compose", "/work/fixtures/py-fastapi-compose", copy=True,
                   ignore=["**/__pycache__/**", "expected.json"])
    .add_local_dir(HERE / "fixtures" / "node-pg-pnpm", "/work/fixtures/node-pg-pnpm", copy=True,
                   ignore=["**/node_modules/**"])
    .add_local_dir(HERE / "fixtures" / "py-fastapi-active", "/work/fixtures/py-fastapi-active", copy=True,
                   ignore=["**/__pycache__/**"])
)
app = modal.App("daodan-frontiers-bench", image=image)


@app.local_entrypoint()
def main(out: str = "benchmarks/frontiers/results/frontiers.json", cases: str = ""):
    raise SystemExit(STOPPED)
    boxes = modal.App.lookup("daodan-frontiers-bench-boxes", create_if_missing=True)
    box = modal.Sandbox.create(image=image, app=boxes, cpu=4, memory=16384, timeout=3600,
                               experimental_options={"vm_runtime": True})
    result = None
    try:
        box.exec("sh", "-c", "PATH=/opt/docker:$PATH nohup dockerd > /tmp/dockerd.log 2>&1 &")
        for _ in range(90):
            if box.exec("/opt/docker/docker", "info", timeout=30).wait() == 0:
                break
            time.sleep(1)
        args = [c.strip() for c in cases.split(",") if c.strip()] if cases else []
        process = box.exec("python", "/daodan/driver.py", *args, timeout=3300)
        buf = ""
        for chunk in process.stdout:
            buf += chunk
            while "\n" in buf:
                line, buf = buf.split("\n", 1)
                if line.startswith("RESULT "):
                    result = json.loads(line[len("RESULT "):])
                else:
                    print(line[:400], flush=True)
        if buf.strip():
            if buf.startswith("RESULT "):
                result = json.loads(buf[len("RESULT "):])
            else:
                print(buf[:400], flush=True)
        code = process.wait()
        stderr = process.stderr.read()
        if stderr:
            print("STDERR:", stderr[-2000:], flush=True)
        print("driver exit", code, flush=True)
    finally:
        box.terminate()
    if out and result:
        dest = (REPO / out).resolve()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print("WROTE", dest, flush=True)
    if not result:
        raise SystemExit(1)
