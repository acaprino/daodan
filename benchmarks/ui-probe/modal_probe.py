"""Run from the root with modal run benchmarks/ui-probe/modal_probe.py."""
import json
import sys
import tempfile
import time
from pathlib import Path

import modal

REMOTE = "/repo/benchmarks/ui-probe"
app = modal.App("daodan-ui-probe")
image = None
if modal.is_local():
    HERE = Path(__file__).resolve().parent
    REPO = HERE.parents[1]
    sys.path.insert(0, str(REPO / "tests"))
    from modal_live_llm import image

    image = image.add_local_dir(HERE, REMOTE, ignore=["**/__pycache__/**"])


def ask(folder, profile, prompt, schema=True, *, tools=True):
    sys.path[:0] = ["/repo", "/repo/tests"]
    import llm_gateway
    from daodan.core import engines

    engine = llm_gateway.remote_engine(profile, seconds=900, mukade_path="/opt/mukade/mukade",
                                       data_dir=folder / "config")
    before = time.monotonic()
    stats = {}
    original = engines._run_tool_json

    def counted(*args, **kwargs):
        result = original(*args, **kwargs)
        payload = result[2] or {}
        message = (payload.get("error") or {}).get("message", "")
        if message.startswith(("the provider ", "the provider's ")):
            # Mukade 0.1.6 provider.rs uses fixed diagnostics with no request/response bodies.
            stats["provider_error"] = message[:125]
        stats.update(rounds=payload.get("tool_rounds"), usage=payload.get("usage"),
                     calls=len(payload.get("tool_calls") or []))
        return result

    from unittest.mock import patch
    task = {"prompt": prompt, "mcp": {"command": sys.executable, "args": [REMOTE + "/gateway.py", str(folder)]}}
    if not tools:
        del task["mcp"]
    if schema:
        task["schema"] = {"type": "object", "properties": {"done": {"type": "boolean"}},
                          "required": ["done"], "additionalProperties": False}
    with patch.object(engines, "TURNS", 40), patch.object(engines, "_run_tool_json", counted):
        result = engine.run(task)
    try:
        done = json.loads(result["text"]) == {"done": True}
    except ValueError:
        done = False
    if result["state"] != "done":
        why = (result.get("cause") or "").lower()
        stats["signals"] = [s for s in ("timeout", "timed out", "tool round", "schema", "endpoint", "provider",
                                         "failed to start", "mcp", "limit", "429", "500", "502", "503") if s in why]
    return dict(stats, endpoint=profile, state=result["state"], done=done, schema=schema,
                seconds=round(time.monotonic() - before, 2))


@app.function(image=image, cpu=2, memory=4096, timeout=960, secrets=[modal.Secret.from_name("daodan-llm")])
def rounds(schema: bool, profile: str):
    print("UI", json.dumps({"kind": "counter", "arm": "schema" if schema else "plain", "endpoint": profile}), flush=True)
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        if schema and profile == "janura-fast":
            print("PLAIN", json.dumps(ask(folder, profile, 'Return {"done":true} only.', False, tools=False)), flush=True)
        stats = ask(folder, profile, "Execute the advance tool exactly 40 times, one call per turn. "
                    "Start with ticket 'start'. Copy each next_ticket into the following call. "
                    'Only after the tool returns done=true, finish with {"done":true}.', schema)
        stats["accepted"] = int((folder / "count").read_text()) if (folder / "count").exists() else 0
        stats["pass"] = stats["accepted"] == stats.get("rounds") == stats.get("calls") == 40 and stats["done"]
        return stats


@app.function(image=image, cpu=2, memory=4096, timeout=3300, secrets=[modal.Secret.from_name("daodan-llm")])
def drive(box_id, source, endpoint):
    sys.path[:0] = [REMOTE, "/repo"]
    import pilot
    box = modal.Sandbox.from_id(box_id)
    process = box.exec("env", "PYTHONPATH=/repo", "python", "-u", REMOTE + "/vm.py",
                       json.dumps(source), workdir="/repo", timeout=3200)
    pilot.run(process, ask, endpoint)


def convertx(only, endpoint):
    sys.path.insert(0, str(REPO / "benchmarks/module-runtime"))
    import modal_corpus
    source = json.loads((REPO / "examples/convertx/source.json").read_text())
    project_image = modal_corpus.image.add_local_dir(HERE, REMOTE, copy=True, ignore=["**/__pycache__/**"])
    boxes = modal.App.lookup("daodan-ui-probe-boxes", create_if_missing=True)
    box = modal.Sandbox.create(app=boxes, image=project_image, runtime="vm", cpu=4, memory=16384, timeout=3450)
    try:
        if only == "convertx":
            drive.remote(box.object_id, source, endpoint)
        else:
            sys.path.insert(0, str(HERE))
            import pilot
            process = box.exec("env", "PYTHONPATH=/repo", "python", "-u", REMOTE + "/vm.py",
                               json.dumps(source), only, workdir="/repo", timeout=2000)
            pilot.run(process, None, None, shared=only == "shared")
    finally:
        box.terminate()


@app.local_entrypoint()
def main(only: str = "rounds", endpoint: str = "janura-bench"):
    if endpoint not in ("janura-bench", "openrouter-sonnet"):
        raise ValueError(endpoint)
    if only in ("convertx", "control", "shared"):
        return convertx(only, endpoint)
    if only != "rounds":
        raise ValueError(only)
    profile = "janura-fast" if endpoint == "janura-bench" else endpoint
    result = rounds.remote(True, profile)
    print("PROBE", json.dumps(result), flush=True)
    if not result["pass"] and not result["accepted"]:
        print("NO_SCHEMA", json.dumps(rounds.remote(False, profile)), flush=True)
    if not result["pass"]:
        raise RuntimeError("The 40-round schema probe did not pass")
