"""What Gradle cannot resolve in the restore's `gradle dependencies`, and why, on a real container (README).

    modal run benchmarks/gradle-restore/modal_restore.py --fixture real-stack-spring-petclinic

A Modal VM Sandbox with Docker's daemon, as `benchmarks/project-model/modal_engine.py`; `driver.py` clones the project at its
`source.json`'s commit and runs in it. Writes `results/<fixture>-<mode>.json`: `--mode report` (the
cold `dependencies`, with `--info`) `why` (Gradle's reason for each dependency a cold resolution left out, `why.gradle`) or `both`, in one
invocation; `--pids N` changes the proxy's `--pids-limit` alone. `--mode load --pids 64,256,512` is how many connections
the proxy holds (`load.py`).
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
FIXTURES = REPO / "benchmarks/project-model/fixtures"
DOCKER = "https://download.docker.com/linux/static/stable/x86_64/docker-29.10.0.tgz"

image = (modal.Image.debian_slim(python_version="3.13")
         .apt_install("ca-certificates", "curl", "iptables", "xz-utils", "procps", "git")
         .pip_install("tree-sitter==0.26.0", "tree-sitter-language-pack==1.13.5", "sqlglot>=30", "PyYAML>=6",
                      "jsonpointer==3.0.0", "pip-requirements-parser==32.0.1")
         .run_commands(f"curl -fsSL {DOCKER} -o /tmp/d.tgz && mkdir -p /opt/docker && "
                       "tar -xzf /tmp/d.tgz -C /opt/docker --strip-components=1")
         .add_local_dir(REPO / "daodan/core", "/daodan/map/core", copy=True, ignore=["**/__pycache__/**"])
         .add_local_dir(REPO / "daodan/data", "/daodan/map/data", copy=True)
         .add_local_file(HERE / "why.gradle", "/daodan/why.gradle", copy=True)
         .add_local_file(HERE / "load.py", "/daodan/load.py", copy=True)
         .add_local_file(HERE / "driver.py", "/daodan/driver.py", copy=True))
app = modal.App("daodan-gradle-restore", image=image)


@app.local_entrypoint()
def main(fixture: str = "real-stack-spring-petclinic", mode: str = "report", pids: str = ""):
    folder = FIXTURES / fixture
    if not (folder / "source.json").is_file():
        raise SystemExit(f"{folder}: no source.json to clone")
    project = image.add_local_dir(folder, "/work/real", copy=True, ignore=["expected.json"])
    boxes = modal.App.lookup("daodan-gradle-restore-boxes", create_if_missing=True)
    box = modal.Sandbox.create(image=project, app=boxes, cpu=4, memory=16384, timeout=3600,
                               experimental_options={"vm_runtime": True})
    result = None
    try:
        box.exec("sh", "-c", "PATH=/opt/docker:$PATH nohup dockerd > /tmp/dockerd.log 2>&1 &")
        for _ in range(90):
            if box.exec("/opt/docker/docker", "info", timeout=30).wait() == 0:
                break
            time.sleep(1)
        words = ["/daodan/load.py", *pids.split(",")] if mode == "load" else ["/daodan/driver.py", mode, *([pids] if pids else [])]
        process = box.exec("python", *words, timeout=3300)
        for line in "".join(process.stdout).splitlines():  # the stream comes in chunks, not lines
            if line.startswith("RESULT "):
                result = json.loads(line[len("RESULT "):])
            else:
                print(line.rstrip()[:400], flush=True)
        print("driver exit", process.wait(), process.stderr.read()[-2000:], flush=True)
    finally:
        box.terminate()
    if result:
        (HERE / "results").mkdir(exist_ok=True)
        name = "load" if mode == "load" else f"{fixture}-{mode}" + (f"-{pids}" if pids else "")
        (HERE / "results" / f"{name}.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
        print("FAILED", json.dumps(result["failed"]), "code", result["code"], flush=True)
