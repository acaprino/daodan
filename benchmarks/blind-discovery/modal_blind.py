"""Blind system-map discovery on Modal: Daodan's pipeline on its Kiri in a VM, then Daodan's App asks the model.

Copies ONLY `examples/<case>/source.json` into the Modal VM Sandbox (never `system.json`, `graph.json`,
`commands.json`, or `<case>.daodan`). In the VM, as root, `blind_driver.py prepare` runs the pipeline in Daodan's
container on its Kiri (`container.find_engine()` -> `kiri_linux.start()`; no Docker or Podman is installed), then
`blind_driver.py sessions` lets the App find the links and map the system through each endpoint profile. Only that
second process gets the `daodan-llm` secret (`Sandbox.exec(..., secrets=...)`), once the project's commands have
ended: the key is never in the environment of the analysis that runs the project's code. The recorded map comes back
and is scored here against `examples/<case>/system.json`.

    uv run --with 'modal[api-proxy-support]' modal run benchmarks/blind-discovery/modal_blind.py \\
        --case bank-of-anthos --endpoints openrouter-qwen4-35b \\
        --out benchmarks/blind-discovery/results/bank-of-anthos-qwen4.json

A run costs one VM (4 CPU, 16 GiB) for the pipeline and the sessions; Kiri needs cgroup v2, which a cloud session lacks.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
REMOTE = "/repo"
DRIVER = f"{REMOTE}/benchmarks/blind-discovery/blind_driver.py"
ENV = ("env", "-u", "DAODAN_SHARED_DIR", "-u", "XDG_CACHE_HOME", "HOME=/root", f"PYTHONPATH={REMOTE}",
       "DAODAN_MUKADE=/opt/mukade/mukade")
PREPARE_SECONDS = 3600  # the checkout, the pipeline and the project's commands, Kiri's first start included

image = None
if modal.is_local():
    sys.path[:0] = [str(REPO / "tests")]
    from modal_engine_pytest import base
    from modal_live_llm import MUKADE_BUILD, MUKADE_PACKAGES

    # Mukade before any file of the checkout: a change to the code never rebuilds it.
    image = (base.apt_install(*MUKADE_PACKAGES).run_commands(*MUKADE_BUILD)
             .pip_install_from_pyproject(str(REPO / "pyproject.toml"))  # the App's MCP server and key deposit too
             .add_local_dir(REPO / "daodan", f"{REMOTE}/daodan", copy=True,
                            ignore=["**/__pycache__/**", "**/node_modules/**", "**/.pytest_cache/**"]))
    for file in (".mukade/endpoints.json", "tests/real_build_tools.py", "benchmarks/blind-discovery/blind_driver.py"):
        image = image.add_local_file(REPO / file, f"{REMOTE}/{file}", copy=True)
app = modal.App("daodan-blind-discovery")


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


def _driven(box, step: str, payload: dict, seconds: int, secrets=()) -> int:
    """One step of the driver in the VM, its output streamed here; its exit code."""
    process = box.exec(*ENV, "python", "-B", DRIVER, step, json.dumps(payload), workdir=REMOTE, timeout=seconds,
                       secrets=list(secrets))
    for chunk in process.stdout:
        print(chunk, end="", flush=True)
    code = process.wait()
    said = process.stderr.read()[-3000:]
    if said:
        print(f"[{step} stderr]", said, flush=True)
    print(f"[{step}] exit {code}", flush=True)
    return code


@app.local_entrypoint()
def main(
    case: str = "bank-of-anthos",
    endpoints: str = "openrouter-qwen4-35b",
    commit: str = "",
    run_commands: str = "preselected",
    session_timeout: int = 3600,
    out: str = "",
) -> None:
    case_dir = (REPO / "examples" / case).resolve()
    source_file = case_dir / "source.json"
    if not source_file.is_file():
        raise SystemExit(f"Missing {source_file}")
    chosen = [name for name in (one.strip() for one in endpoints.split(",")) if name]
    profiles = json.loads((REPO / ".mukade/endpoints.json").read_text(encoding="utf-8"))["endpoints"]
    if not chosen or set(chosen) - set(profiles):
        raise SystemExit(f"--endpoints names profiles of .mukade/endpoints.json: {', '.join(profiles)}")
    if not 60 <= session_timeout <= 6 * 3600:
        raise SystemExit("--session-timeout is the seconds of the links, and again of the map, from 60 to 21600")

    secret = modal.Secret.from_name("daodan-llm")
    sessions_seconds = 2 * len(chosen) * (session_timeout + 300)  # the links and the map, each closed in time
    total = min(PREPARE_SECONDS + sessions_seconds + 600, 24 * 3600)
    # Strictly blind: ONLY source.json enters the sandbox; never system.json, graph.json, or .daodan.
    sandbox_image = image.add_local_file(source_file, "/work/real/source.json", copy=True)
    boxes = modal.App.lookup("daodan-blind-discovery-boxes", create_if_missing=True)
    box = modal.Sandbox.create(image=sandbox_image, app=boxes, cpu=4, memory=16384, timeout=total, runtime="vm")
    raw_output = None
    try:
        keys = [profiles[name]["key_env"] for name in chosen]
        check = box.exec("sh", "-c", " && ".join(f'test -n "${key}"' for key in dict.fromkeys(keys)),
                         secrets=[secret], timeout=60)
        if check.wait() != 0:  # before the pipeline is paid for
            raise SystemExit(f"the daodan-llm secret lacks one of {', '.join(dict.fromkeys(keys))}")
        if _driven(box, "prepare", {"run_commands": run_commands, "commit": commit}, PREPARE_SECONDS):
            raise SystemExit("the preparation failed: its output is above")
        _driven(box, "sessions", {"endpoints": chosen, "session_timeout": session_timeout}, sessions_seconds,
                secrets=[secret])
        reader = box.exec("cat", "/work/blind-output.json", timeout=60)
        raw_text = reader.stdout.read()
        if reader.wait() == 0 and raw_text.strip():
            raw_output = json.loads(raw_text)
    finally:
        box.terminate()

    if raw_output is None:
        raise SystemExit(1)

    daodan = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout
    scores = _score_locally(case_dir, raw_output)
    report = {
        "case": case,
        "daodan": daodan.strip(),
        "sandbox": box.object_id,
        "endpoints": {name: profiles[name]["model"] for name in chosen},
        "source": raw_output["source"],
        "run_commands": raw_output["run_commands"],
        "prep": raw_output["prep"],
        "scores": scores,
        "models": raw_output["models"],
        "files_count": len(raw_output.get("files") or []),
        "sessions_seconds": raw_output["sessions_seconds"],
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
