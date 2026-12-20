"""The UI exploration arms on pinned ConvertX in Kiri, on a Modal VM: one image, nothing run on this machine.

    modal run benchmarks/ui-vision/modal_kiri.py --arms script,frontier,hybrid
    modal run benchmarks/ui-vision/modal_kiri.py --arms frontier --server
    modal run benchmarks/ui-vision/modal_kiri.py --arms native,fallback,hybrid --live janura-fast

Without `--live` an arm uses no model (`script`, `frontier`) or the pinned Mukade against the scripted endpoint
(`--offline`), all inside the VM. With `--live` the session and Mukade run in a second sandbox that holds the
`daodan-llm` secret, and this client carries the driver's JSON lines between the two (`convertx_probe.run(relay=True)`
and `brain`): the VM that runs ConvertX never receives the key, as in `tests/modal_live_llm.py`. Each arm gets a
fresh VM. Every result, passed or not, is appended to `convertx-hybrid-kiri.jsonl` with the date and the arm.
"""
from __future__ import annotations

import json
import shlex
import sys
import threading
from datetime import date
from pathlib import Path

import modal

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
REMOTE = "/repo"
PROBE = f"{REMOTE}/benchmarks/ui-vision/convertx_probe.py"
ARCHIVE = "/tmp/convertx.tgz"
RESULTS = HERE / "convertx-hybrid-kiri.jsonl"
ARMS = ("script", "frontier", "native", "fallback", "hybrid")
MODEL_ARMS = ("native", "fallback", "hybrid")

image = None
if modal.is_local():
    sys.path[:0] = [str(HERE), str(REPO / "tests")]
    from modal_engine_pytest import base
    from modal_live_llm import MUKADE_BUILD, MUKADE_PACKAGES

    # Mukade before any file of the checkout: a change to the code never rebuilds it.
    image = (base.apt_install(*MUKADE_PACKAGES).run_commands(*MUKADE_BUILD)
             .pip_install_from_requirements(str(REPO / "daodan/core/requirements.txt"))
             .pip_install_from_requirements(str(HERE / "requirements.txt"))
             .pip_install("mcp>=2.0.0,<3"))
    skipped = ["**/__pycache__/**", "**/node_modules/**", "**/.pytest_cache/**"]
    for folder in ("daodan", "tests", "benchmarks/ui-vision"):
        image = image.add_local_dir(REPO / folder, f"{REMOTE}/{folder}", copy=True, ignore=skipped)
    for file in (".mukade/endpoints.json", "examples/convertx/source.json"):
        image = image.add_local_file(REPO / file, f"{REMOTE}/{file}", copy=True)
app = modal.App("daodan-ui-kiri")
ENV = ("env", "-u", "DAODAN_SHARED_DIR", "-u", "XDG_CACHE_HOME", "HOME=/root", f"PYTHONPATH={REMOTE}",
       "DAODAN_MUKADE=/opt/mukade/mukade")


def lines(stream):
    """Whole lines from a sandbox stream, which yields chunks."""
    pending = ""
    for chunk in stream:
        *done, pending = (pending + chunk).split("\n")
        yield from done
    if pending:
        yield pending


def arm(boxes, mode: str, live: str, server: bool) -> dict:
    commit = json.loads((REPO / "examples/convertx/source.json").read_text(encoding="utf-8"))["commit"]
    options = (["--server"] if server else []) + (["--relay"] if live else ["--offline"] if mode in MODEL_ARMS else [])
    fetch = f"curl -fLsS https://codeload.github.com/C4illin/ConvertX/tar.gz/{commit} -o {ARCHIVE}"
    command = f"{fetch} && python -B {PROBE} {mode} {ARCHIVE} {shlex.join(options)}"
    vm = modal.Sandbox.create(image=image, app=boxes, cpu=4, memory=16384, timeout=3600, runtime="vm")
    brain = None
    result: dict = {}
    try:
        project = vm.exec(*ENV, "sh", "-c", command, workdir=REMOTE, timeout=3300)
        session = None

        def close_stdin(stream):
            try:
                stream.write_eof()
                stream.drain()
            except Exception:  # noqa: BLE001 - peer may have already exited
                pass

        def answers():
            try:
                for line in lines(session.stdout):
                    if line.startswith("UI< "):
                        project.stdin.write(line + "\n")
                        project.stdin.drain()
                    elif line.startswith("RESULT> "):
                        result.update(json.loads(line.removeprefix("RESULT> ")))
                    else:
                        print("[brain]", line, flush=True)
            finally:
                close_stdin(project.stdin)

        carrier = None
        session_eof = False
        for line in lines(project.stdout):
            if line.startswith("UI> ") and live:
                if brain is None:  # Only once the app answers: preparation takes minutes, a model none.
                    brain = modal.Sandbox.create(
                        image=image, app=boxes, cpu=2, memory=4096, timeout=1800,
                        secrets=[modal.Secret.from_name("daodan-llm")],
                    )
                    setting = json.dumps({"engine": "remote", "endpoint": live})
                    session = brain.exec(*ENV, "DAODAN_LIVE_LLM=1", f"DAODAN_UI_ENGINE={setting}",
                                         "python", "-B", PROBE, mode, "--brain", workdir=REMOTE, timeout=1700)
                    carrier = threading.Thread(target=answers, daemon=True)
                    carrier.start()
                session.stdin.write(line + "\n")
                session.stdin.drain()
            elif line.startswith("MEASURES> ") and session is not None:
                session.stdin.write(line + "\n")
                session.stdin.drain()
                close_stdin(session.stdin)
                session_eof = True
            elif line.startswith("RESULT> ") and not live:
                result.update(json.loads(line.removeprefix("RESULT> ")))
            else:
                print(f"[{mode}]", line, flush=True)
        if session is not None and not session_eof:
            close_stdin(session.stdin)
        code = project.wait()
        print(f"[{mode}] exit {code}", process_tail(project), flush=True)
        if session is not None:
            session.wait()
            carrier.join(timeout=60)
            print("[brain]", process_tail(session), flush=True)
    finally:
        vm.terminate()
        if brain is not None:
            brain.terminate()
    return result or {"mode": mode, "status": "no_result", "passed": False}


def process_tail(process) -> str:
    return process.stderr.read()[-3000:]


@app.local_entrypoint()
def main(arms: str = "script,frontier,hybrid", live: str = "", server: bool = False):
    chosen = [name for name in arms.split(",") if name]
    if not chosen or not set(chosen) <= set(ARMS) or (live and not set(chosen) <= set(MODEL_ARMS)):
        raise SystemExit(f"Choose arms among {', '.join(ARMS)}; --live only with {', '.join(MODEL_ARMS)}")
    if live not in ("", "janura-fast", "openrouter-sonnet"):
        raise SystemExit("--live takes a profile agent_probe.settings accepts")
    boxes = modal.App.lookup("daodan-ui-kiri-boxes", create_if_missing=True)
    for mode in chosen:
        result = arm(boxes, mode, live, server)
        row = {"date": date.today().isoformat(), "arm": mode, "live": live or None, **result}
        print(json.dumps(row), flush=True)
        with RESULTS.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(row) + "\n")
