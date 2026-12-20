"""Local paired test. Only the evaluator can ask Playwright to click on the synthetic canvas."""
import asyncio
import base64
import json
import os
import signal
import sys
import tempfile
from contextlib import asynccontextmanager, suppress
from pathlib import Path
from time import monotonic

import ui_vision

PROMPT = ("Call ui_screenshot exactly once. Find the center of the button labelled Save. "
          "The screenshot is {width} pixels wide and {height} pixels high. "
          "Return only a JSON array [x,y] of integer pixel coordinates measured from the top left, "
          "x rightward and y downward. If you cannot see the button, reply UNKNOWN. Do not guess.")


def point_of(text: str, width: int, height: int) -> list[int] | None:
    try:
        point = json.loads(text)
    except (ValueError, RecursionError):
        return None
    if (isinstance(point, list) and len(point) == 2 and all(type(n) is int for n in point)
            and 0 <= point[0] < width and 0 <= point[1] < height):
        return point
    return None


def ask_frame(png, profile, prompt, binary, vision=True):
    start = monotonic()
    result = {"vision": vision}
    status, answer = ui_vision.ask(png, profile, prompt, mukade_path=binary, vision=vision, evidence=result)
    result.update(status=status, seconds=round(monotonic() - start, 2))
    return result, answer


def locate(png: bytes, width: int, height: int, profile: str, binary) -> tuple[list[dict], list[int] | None]:
    prompt = PROMPT.format(width=width, height=height)
    attempts = []
    for vision in (False, True):
        result, answer = ask_frame(png, profile, prompt, binary, vision)
        attempts.append(result)
        if result["status"] != "answered":
            return attempts, None
        if not vision:
            result["status"] = "no_point" if answer == "UNKNOWN" else "unexpected_control_answer"
            if answer != "UNKNOWN":
                return attempts, None
    point = point_of(answer, width, height)
    result["status"] = "point" if point else "invalid_point"
    return attempts, point


def check_press(point, presses: list, target: str) -> str:
    if len(presses) != 1 or presses[0]["trusted"] is not True:
        return "event_error"
    if presses[0]["at"] != point:
        return "shifted_click"
    if presses[0]["hit"] != target:
        return "wrong_button" if presses[0]["hit"] else "miss"
    return "pressed"


def verdict(point, outcome: dict) -> str:
    presses = outcome["presses"]
    if point is None:
        return "no_click" if not presses and not outcome["saved"] else "unexpected_click"
    status = check_press(point, presses, "Save")
    if status != "pressed":
        return status
    return "pass" if outcome["saved"] is True else "no_state_change"


async def read_frame(proc):
    frame = json.loads(await asyncio.wait_for(proc.stdout.readline(), 60))
    png = base64.b64decode(frame.pop("png"), validate=True)
    if not png.startswith(b"\x89PNG\r\n\x1a\n") or len(png) > ui_vision.LIMIT:
        raise ValueError("Invalid canvas capture")
    return frame, png


@asynccontextmanager
async def browser(mode: str, *args, driver="canvas.cjs"):
    with tempfile.TemporaryDirectory() as home:
        proc = await asyncio.create_subprocess_exec(
            "node", str(Path(__file__).with_name(driver)), mode, *args,
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, limit=2 * ui_vision.LIMIT,
            env=ui_vision.browser_env(os.environ["DAODAN_PLAYWRIGHT"], home),
            **({"start_new_session": True} if os.name == "posix" else {}),
        )
        try:
            yield proc
            if proc.returncode is None:
                proc.stdin.close()
                await asyncio.wait_for(proc.wait(), 15)
            if proc.returncode:
                raise RuntimeError("Canvas action failed")
        finally:
            if proc.returncode is None:
                if hasattr(os, "killpg") and isinstance(getattr(proc, "pid", None), int):
                    with suppress(ProcessLookupError):
                        os.killpg(proc.pid, signal.SIGKILL)
                else:
                    proc.kill()
                await proc.wait()


async def run(profile: str):
    binary, model = ui_vision.local_settings(profile)
    async with browser("--buttons") as proc:
        frame, png = await read_frame(proc)
        attempts, point = await asyncio.to_thread(locate, png, frame["width"], frame["height"], profile, binary)
        raw, _ = await asyncio.wait_for(proc.communicate(json.dumps(point).encode()), 15)
        outcome = json.loads(raw)
    return {"profile": profile, "model": model, "bytes": len(png), "attempts": attempts,
            "point": point, **outcome, "status": verdict(point, outcome)}


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ui_vision.LOCAL_PROFILES:
        raise SystemExit("Select --local-janura or --local-openrouter for the paired click test")
    result = asyncio.run(run(ui_vision.LOCAL_PROFILES[sys.argv[1]]))
    print(json.dumps(result))
    if result["status"] != "pass":
        raise SystemExit(1)
