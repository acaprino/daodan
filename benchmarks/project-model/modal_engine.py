"""Real-container exploration and end-to-end pipeline benchmark on a real Docker daemon inside a Modal VM Sandbox.

Supports two modes:
1. `--case <name>` (e.g. `--case sveltekit-realworld`): clones `examples/<name>/source.json` at its pinned commit,
   runs the full Daodan pipeline (`snapshot.read_project` + steps 3–8 via `pipeline.run(..., run_commands="preselected")`)
   against the real Docker daemon (`container.find_engine()`), builds and validates the visual envelope and app graph,
   and reports the full chain from declared start command (`starts`) to explored pages, observed requests, observed
   route edges in `assemble_graph`/`visual.build_envelope`, and external-API gaps (`T3.B.21`).
2. `--fixture <folder>` (default `tests/fixtures/benchmarks/project-model/explore-fixtures/vite-react`): runs pre-map
   and `dynamic.app.observe` directly on a repository fixture (compatibility mode for fixture checks).

    modal run benchmarks/project-model/modal_engine.py --case sveltekit-realworld \\
        --out benchmarks/project-model/results/explore/sveltekit-realworld.json
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DOCKER = "https://download.docker.com/linux/static/stable/x86_64/docker-29.10.0.tgz"
FIXTURE = REPO / "tests/fixtures/benchmarks/project-model/explore-fixtures/vite-react"

image = (modal.Image.debian_slim(python_version="3.13")
         .apt_install("ca-certificates", "curl", "iptables", "xz-utils", "procps", "git")
         .pip_install("tree-sitter==0.26.0", "tree-sitter-language-pack==1.13.5", "sqlglot>=30", "PyYAML>=6",
                      "protobuf==7.36.2", "jsonpointer==3.0.0", "pip-requirements-parser==32.0.1")
         .run_commands(f"curl -fsSL {DOCKER} -o /tmp/d.tgz && mkdir -p /opt/docker && "
                       "tar -xzf /tmp/d.tgz -C /opt/docker --strip-components=1")
         .add_local_file(REPO / "daodan/__init__.py", "/daodan/daodan/__init__.py", copy=True)
         .add_local_dir(REPO / "daodan/core", "/daodan/daodan/core", copy=True, ignore=["**/__pycache__/**"])
         .add_local_dir(REPO / "daodan/data", "/daodan/daodan/data", copy=True)
         .add_local_file(HERE / "engine_explore_driver.py", "/daodan/driver.py", copy=True))
app = modal.App("daodan-engine-explore", image=image)


@app.local_entrypoint()
def main(out: str = "", case: str = "", commit: str = "", fixture: str = "", runner: str = "", port: int = 0,
         command: str = "", pilot: str = ""):
    if case:
        folder = (REPO / "examples" / case).resolve()
        if not (folder / "source.json").is_file():
            raise SystemExit(f"{folder}: no examples/<case>/source.json")
        mode = "case"
    else:
        folder = (REPO / fixture).resolve() if fixture else FIXTURE
        if not folder.is_dir() or not folder.is_relative_to(REPO):
            raise SystemExit(f"{folder}: no project folder of the repository")
        mode = "fixture"
    rel_folder = folder.relative_to(REPO).as_posix()
    print(mode.upper(), rel_folder, flush=True)
    real = (folder / "source.json").is_file()
    project = image.add_local_dir(folder, "/work/real" if real else "/work/project", copy=True,
                                  ignore=["**/node_modules/**", "expected.json"])
    boxes = modal.App.lookup("daodan-engine-explore-boxes", create_if_missing=True)
    box = modal.Sandbox.create(image=project, app=boxes, cpu=4, memory=16384, timeout=3600,
                               experimental_options={"vm_runtime": True})
    result = None
    try:
        box.exec("sh", "-c", "PATH=/opt/docker:$PATH nohup dockerd > /tmp/dockerd.log 2>&1 &")
        for _ in range(90):
            if box.exec("/opt/docker/docker", "info", timeout=30).wait() == 0:
                break
            time.sleep(1)
        payload = {"mode": mode, "case": case, "commit": commit, "runner": runner, "port": port,
                   "command": command, "pilot": pilot}
        process = box.exec("python", "/daodan/driver.py", json.dumps(payload), timeout=3300)
        lines = "".join(process.stdout).splitlines()
        for line in lines:
            print(line.rstrip()[:500], flush=True)
            if line.startswith("RESULT "):
                result = json.loads(line[len("RESULT "):])
        code = process.wait()
        stderr_tail = process.stderr.read()[-2000:]
        if stderr_tail:
            print("driver stderr:", stderr_tail, flush=True)
        print("driver exit", code, flush=True)
    finally:
        box.terminate()
    if out and result:
        header = {"case": case, "source": rel_folder} if case else {"fixture": rel_folder}
        result = {**header, **result}
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("WROTE", out, flush=True)
    if result is None:
        raise SystemExit(1)
