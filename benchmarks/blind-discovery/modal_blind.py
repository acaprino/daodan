"""Blind system-map discovery benchmark on Modal using `@google/gemini-cli` and Daodan's real containers.

Stopped until it moves onto Daodan's Kiri (`STOPPED`): the results it holds were measured on Docker 29.10.0 in a VM
Sandbox, which is not Daodan's engine.

Copies ONLY `examples/<case>/source.json` into the Modal VM Sandbox (never `system.json`, `graph.json`,
`commands.json`, or `<case>.daodan`), runs Daodan's pipeline + headless `@google/gemini-cli` sessions via
Daodan's MCP server, downloads the recorded map, and scores it locally against `examples/<case>/system.json`.

    modal run benchmarks/blind-discovery/modal_blind.py --case bank-of-anthos --models gemini-4-hydrogen \\
        --out benchmarks/blind-discovery/results/bank-of-anthos-hydrogen.json
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
# Daodan's engine is only its own Kiri, which runs on Linux as root (`daodan/core/kiri_linux.py`). This launcher still
# starts Docker (docs/backlog.md, «Kiri di Daodan su ogni sistema operativo», B3), so no sandbox starts until it
# moves onto Kiri.
STOPPED = "This launcher still starts Docker, which Daodan never uses, and is not on Kiri yet: no sandbox is started"
DOCKER = "https://download.docker.com/linux/static/stable/x86_64/docker-29.10.0.tgz"

image = (
    modal.Image.debian_slim(python_version="3.13")
    .apt_install("ca-certificates", "curl", "iptables", "xz-utils", "procps", "git")
    .pip_install(
        "mcp>=2.0.0,<3",
        "tree-sitter==0.26.0",
        "tree-sitter-language-pack==1.13.5",
        "sqlglot>=30",
        "keyring>=25",
        "PyYAML>=6",
        "protobuf==7.36.2",
        "pip-requirements-parser==32.0.1",
        "jsonpointer==3.0.0",
    )
    .run_commands(
        f"curl -fsSL {DOCKER} -o /tmp/d.tgz && mkdir -p /opt/docker && "
        "tar -xzf /tmp/d.tgz -C /opt/docker --strip-components=1 && rm -f /tmp/d.tgz",
        "curl -fsSL https://deb.nodesource.com/setup_22.x | bash -",
        "apt-get install -y nodejs",
        "npm install -g @google/gemini-cli",
        "useradd -m runner",
        r"""printf '%s\n' '#!/bin/sh' 'PYTHONPATH=/daodan exec python3 -m daodan "$@"' > /usr/local/bin/daodan && chmod +x /usr/local/bin/daodan""",
    )
    .add_local_file(REPO / "daodan/__init__.py", "/daodan/daodan/__init__.py", copy=True)
    .add_local_file(REPO / "daodan/__main__.py", "/daodan/daodan/__main__.py", copy=True)
    .add_local_dir(REPO / "daodan/core", "/daodan/daodan/core", copy=True, ignore=["**/__pycache__/**"])
    .add_local_dir(REPO / "daodan/formats", "/daodan/daodan/formats", copy=True, ignore=["**/__pycache__/**"])
    .add_local_dir(REPO / "daodan/data", "/daodan/daodan/data", copy=True)
    .add_local_dir(REPO / "daodan/references", "/daodan/daodan/references", copy=True)
    .add_local_file(
        REPO / "plugins/codebase-map/roles/system-mapper.md",
        "/daodan/plugins/codebase-map/roles/system-mapper.md",
        copy=True,
    )
    .add_local_file(
        REPO / ".mukade/endpoints.json",
        "/daodan/.mukade/endpoints.json",
        copy=True,
    )
    .add_local_file(HERE / "blind_driver.py", "/daodan/blind_driver.py", copy=True)
)

app = modal.App("daodan-blind-discovery", image=image)


def _score_locally(case_dir: Path, raw_result: dict) -> dict:
    sys.path.insert(0, str(HERE))
    import score_blind

    expected_file = case_dir / "system.json"
    if not expected_file.is_file():
        return {"error": f"{expected_file} not found"}
    expected = json.loads(expected_file.read_text(encoding="utf-8"))
    files = raw_result.get("files") or []
    scored = {}
    for run in raw_result.get("models") or []:
        model = run["model"]
        proposed = run.get("map") or {"nodes": [], "flows": []}
        scored[model] = score_blind.score_system(proposed, expected, files)
    return scored


@app.local_entrypoint()
def main(
    case: str = "bank-of-anthos",
    engine: str = "remote",
    endpoint: str = "janura-bench",
    models: str = "",
    commit: str = "",
    run_commands: str = "preselected",
    session_timeout: int = 1200,
    out: str = "",
) -> None:
    raise SystemExit(STOPPED)
    case_dir = (REPO / "examples" / case).resolve()
    source_file = case_dir / "source.json"
    if not source_file.is_file():
        raise SystemExit(f"Missing {source_file}")

    model_list = [m.strip() for m in models.split(",") if m.strip()]
    if not model_list:
        model_list = [""] if engine == "remote" else ["gemini-4-hydrogen"]

    # Strictly blind: ONLY source.json enters the sandbox; never system.json, graph.json, or .daodan.
    sandbox_image = image.add_local_file(source_file, "/work/real/source.json", copy=True)
    boxes = modal.App.lookup("daodan-blind-discovery-boxes", create_if_missing=True)
    secret_name = "daodan-llm" if engine == "remote" else "gemini-cli"
    box = modal.Sandbox.create(
        image=sandbox_image,
        app=boxes,
        cpu=4,
        memory=16384,
        timeout=3600,
        secrets=[modal.Secret.from_name(secret_name)],
        experimental_options={"vm_runtime": True},
    )

    raw_output: dict | None = None
    try:
        box.exec("sh", "-c", "PATH=/opt/docker:$PATH nohup dockerd > /tmp/dockerd.log 2>&1 &")
        for _ in range(90):
            if box.exec("/opt/docker/docker", "info", timeout=30).wait() == 0:
                break
            time.sleep(1)

        payload = {
            "engine": engine,
            "endpoint": endpoint,
            "models": model_list,
            "commit": commit,
            "run_commands": run_commands,
            "session_timeout": session_timeout,
        }
        proc = box.exec("python3", "/daodan/blind_driver.py", json.dumps(payload), timeout=3400)
        for line in proc.stdout:
            print(line.rstrip()[:500], flush=True)
        code = proc.wait()
        stderr_tail = proc.stderr.read()[-2000:]
        if stderr_tail:
            print("driver stderr:", stderr_tail, flush=True)
        print(f"driver exit={code}", flush=True)

        reader = box.exec("cat", "/work/blind-output.json", timeout=60)
        raw_text = reader.stdout.read()
        if reader.wait() == 0 and raw_text.strip():
            raw_output = json.loads(raw_text)
    finally:
        box.terminate()

    if raw_output is None:
        raise SystemExit(1)

    scores = _score_locally(case_dir, raw_output)
    report = {
        "case": case,
        "models_requested": model_list,
        "source": raw_output["source"],
        "run_commands": raw_output["run_commands"],
        "prep": raw_output["prep"],
        "scores": scores,
        "models": raw_output["models"],
        "files_count": len(raw_output.get("files") or []),
        "total_seconds": raw_output["total_seconds"],
    }

    if out:
        out_path = Path(out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"WROTE {out_path}", flush=True)

    for model, sc in scores.items():
        if isinstance(sc, dict) and "nodes" in sc:
            print(
                f"SCORE model={model} "
                f"nodes={sc['nodes']['found']}/{sc['nodes']['of']} "
                f"precision={sc['precision']['found']}/{sc['precision']['of']} ({sc['precision']['share']}) "
                f"flows={sc['flows']['found']}/{sc['flows']['of']} "
                f"flows_by_nodes={sc['flows_by_nodes']['found']}/{sc['flows_by_nodes']['of']} "
                f"flows_depth_1={sc['flows_depth_1']['share']} "
                f"arrows={sc['arrows']}",
                flush=True,
            )
