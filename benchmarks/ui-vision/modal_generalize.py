"""One index per case, fresh Kiri state per arm. --automatic uses scripted Mukade unless --live is set."""
import json
from pathlib import Path
import sys

import modal

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from modal_kiri import ENV, REMOTE, REPO, image, lines  # noqa: E402

app = modal.App("daodan-ui-generalize")
PROBE = f"{REMOTE}/benchmarks/ui-vision/generalize.py"
CASES = ("ctk-theme-builder", "tap-adql-sandbox", "healthchecks")


def measure(vm, boxes, case, stage, live, *, vision=False, sequence=False, automatic=False):
    """The driver VM never gets the credential. Only the lease sees a masked tool result."""
    visual = (vision or sequence or automatic) and stage == "hybrid" and live == "openrouter-sonnet"
    flags = ["--sequence" if sequence else "--vision"] if visual else []
    if automatic and stage == "hybrid":
        flags = ["--automatic"] if live else ["--automatic", "--offline"]
    proc = vm.exec(*ENV, "UI_BENCHMARK=modal", "DAODAN_LIVE_LLM=0", "python", "-u", "-B", PROBE, case, stage,
                   *flags, workdir=REMOTE, timeout=1800)
    brain = None
    model = None
    responses = iter(())
    result = None
    try:
        for line in lines(proc.stdout):
            if line.startswith("RESULT> "):
                result = json.loads(line[8:])
                continue
            if (line == "LEASE>" or (visual and line == "LEASE> visual")) and stage == "hybrid" and live:
                if brain is None:
                    brain = modal.Sandbox.create(image=image, app=boxes, cpu=2, memory=4096, timeout=1800,
                                                secrets=[modal.Secret.from_name("daodan-llm")])
                setting = json.dumps({"engine": "remote", "endpoint": live})
                model = brain.exec(*ENV, "DAODAN_LIVE_LLM=1", f"DAODAN_UI_ENGINE={setting}",
                                   "python", "-u", "-B", PROBE, "--brain",
                                   *(["--vision"] if line == "LEASE> visual" else []), workdir=REMOTE, timeout=150)
                responses = lines(model.stdout)
            elif line.startswith("VIEW> ") and model is not None:
                model.stdin.write((line[6:] + "\n").encode())
                model.stdin.drain()
            else:
                continue
            answer = next(responses, '{"reply":{}}')
            # Consume the end of the one-shot process before releasing its Modal stream.
            if "reply" in json.loads(answer):
                if next(responses, None) is not None or model.wait():
                    answer = '{"reply":{}}'
                model = None
            proc.stdin.write((answer + "\n").encode())
            proc.stdin.drain()
        if proc.wait() or not result:
            raise RuntimeError(f"No verified benchmark result for {case} {stage}")
        return result
    finally:
        if brain:
            brain.terminate()


@app.local_entrypoint()
def main(live: str = "", vision: bool = False, sequence: bool = False, automatic: bool = False):
    if live not in ("", "openrouter-sonnet"):
        raise SystemExit("Use --live openrouter-sonnet or omit it for the two deterministic arms")
    if sum((vision, sequence, automatic)) > 1:
        raise SystemExit("Select just one of --vision, --sequence or --automatic")
    desktop = vision or sequence or automatic
    if desktop and not live and not automatic:
        raise SystemExit("Visual guidance requires --live openrouter-sonnet")
    report = "window-sequence.jsonl" if sequence else "window-vision.jsonl" if vision else "generalization.jsonl"
    if automatic:
        report = "automatic-vision.jsonl"
    boxes = modal.App.lookup("daodan-ui-kiri-boxes", create_if_missing=True)
    project = image
    for folder in ("examples/ctk-theme-builder", "examples/healthchecks", "benchmarks/gui-python/cases/tap-adql-sandbox"):
        file = f"{folder}/source.json"
        project = project.add_local_file(REPO / file, f"{REMOTE}/{file}", copy=True)
    for case in CASES:
        if desktop and case == "healthchecks":
            continue
        vm = modal.Sandbox.create(image=project, app=boxes, cpu=4, memory=16384, timeout=3600, runtime="vm")
        try:
            stages = ["prepare", "frontier"] if desktop else ["prepare", "script", "frontier"]
            for stage in stages + (["hybrid"] if live or automatic else []):
                row = measure(vm, boxes, case, stage, live, vision=vision, sequence=sequence, automatic=automatic)
                print(json.dumps(row), flush=True)
                with (HERE / report).open("a", encoding="utf-8") as file:
                    file.write(json.dumps(row) + "\n")
        finally:
            vm.terminate()
