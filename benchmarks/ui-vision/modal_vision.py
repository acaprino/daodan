"""DAODAN_LIVE_LLM=1 modal run benchmarks/ui-vision/modal_vision.py"""
import json
import os
import subprocess
import sys
from pathlib import Path

import modal

REMOTE = "/repo/benchmarks/ui-vision"
browser = reader = None
if modal.is_local():
    here = Path(__file__).resolve().parent
    sys.path[:0] = [str(here), str(here.parents[1] / "tests")]
    from modal_pytest import image as browser
    from modal_live_llm import image

    reader = image.add_local_file(here / "ui_vision.py", REMOTE + "/ui_vision.py")

app = modal.App("daodan-ui-vision")


@app.function(image=browser, cpu=2, memory=2048, timeout=90, block_network=True)
def capture() -> tuple[str, bytes]:
    # The test image already carries Daodan's Playwright, Chromium and benchmarks. No model secret.
    result = subprocess.run(["node", REMOTE + "/canvas.cjs"], check=True, stdout=subprocess.PIPE, timeout=60,
                            env={"PATH": os.environ["PATH"], "HOME": os.environ["HOME"],
                                 "DAODAN_PLAYWRIGHT": "/opt/playwright/node_modules/playwright-core"})
    return result.stdout[:6].decode("ascii"), result.stdout[6:]


@app.function(image=reader, cpu=2, memory=2048, timeout=180, secrets=[modal.Secret.from_name("daodan-llm")])
def recognize(png: bytes, profile: str) -> tuple[str, str]:
    sys.path[:0] = [REMOTE, "/repo/tests", "/repo"]
    from ui_vision import read

    return read(png, profile)


@app.local_entrypoint()
def main(allow_openrouter: bool = False):
    from ui_vision import measure

    if os.environ.get("DAODAN_LIVE_LLM") != "1":
        raise SystemExit("Set DAODAN_LIVE_LLM=1 for the live vision probe")
    # Keep these milestones visible through the checks API even when CI logs cannot be downloaded.
    prefix = "::notice::" if os.environ.get("GITHUB_ACTIONS") == "true" else ""
    print(prefix + "Modal ready, starting Chromium", flush=True)
    expected, png = capture.remote()
    print(prefix + "Canvas captured, starting Mukade", flush=True)
    results = measure(expected, png, recognize.remote, allow_openrouter=allow_openrouter)
    for result in results:
        print(prefix + json.dumps(result), flush=True)
    if results[-1]["status"] != "pass":
        raise SystemExit(1)
