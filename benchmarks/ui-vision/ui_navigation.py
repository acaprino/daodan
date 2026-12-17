"""One goal, three actions and a fresh visual confirmation in the same offline browser."""
import asyncio
import json
import sys
from time import monotonic

import ui_click
import ui_vision

PROMPT = ("Call ui_screenshot exactly once. Your goal is to have invoices sent to your email address "
          "and make that preference permanent. Decide the next action from this screen alone. "
          "If the change is already saved and you see a confirmation number, return only its six digits. "
          "Otherwise return only the center of the next button as a JSON pair [x,y] of integer pixels "
          "from the top left of this {width} by {height} screenshot, x rightward and y downward. "
          "If unsure reply UNKNOWN. Do not guess.")

# Scoring only. Neither the expected route nor the previous events go to the reader.
EXPECTED = (
    ("Invoices", {"category": "Invoices", "delivery": None, "saved": False}),
    ("Email", {"category": "Invoices", "delivery": "Email", "saved": False}),
    ("Apply", {"category": "Invoices", "delivery": "Email", "saved": True}),
)


async def navigate(proc, profile, binary, steps):
    frame, png = await ui_click.read_frame(proc)
    seen = set()
    for index in range(len(EXPECTED) + 1):
        if png in seen:
            return "repeated_frame"
        seen.add(png)
        width, height = frame["width"], frame["height"]
        prompt = PROMPT.format(width=width, height=height)
        step, answer = await asyncio.to_thread(ui_click.ask_frame, png, profile, prompt, binary)
        step["bytes"] = len(png)
        steps.append(step)
        if step["status"] != "answered":
            return step["status"]
        if index == len(EXPECTED):
            matched = (len(answer) == 6 and answer.isascii() and answer.isdigit()
                       and answer == frame["receipt"])
            step["status"] = "confirmed" if matched else "wrong_confirmation"
            return "pass" if matched else step["status"]

        point = ui_click.point_of(answer, width, height)
        if point is None:
            step["status"] = "invalid_point"
            return step["status"]
        proc.stdin.write(json.dumps(point).encode() + b"\n")
        await proc.stdin.drain()
        frame, png = await ui_click.read_frame(proc)
        target, expected = EXPECTED[index]
        status = ui_click.check_press(point, frame["presses"], target)
        if status == "pressed" and frame["state"] != expected:
            status = "wrong_state"
        step.update(point=point, presses=frame["presses"], state=frame["state"], status=status)
        if status != "pressed":
            return status


async def run(profile: str):
    binary, model = ui_vision.local_settings(profile)
    start = monotonic()
    steps = []
    async with ui_click.browser("--navigate") as proc:
        status = await navigate(proc, profile, binary, steps)
    return {"profile": profile, "model": model, "steps": steps, "status": status,
            "seconds": round(monotonic() - start, 2)}


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ui_vision.LOCAL_PROFILES:
        raise SystemExit("Select --local-janura or --local-openrouter for the navigation test")
    result = asyncio.run(run(ui_vision.LOCAL_PROFILES[sys.argv[1]]))
    print(json.dumps(result))
    if result["status"] != "pass":
        raise SystemExit(1)
