"""Exercise the navigation loop with a private browser pipe and no provider."""
import asyncio
import base64
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/ui-vision"))
import ui_navigation as navigation  # noqa: E402

POINTS = [[500, 160], [100, 320], [300, 160]]
RECEIPT = "138795"


@pytest.mark.parametrize("case,status,asks,clicks", [
    ("complete", "pass", 4, 3),
    ("same_image", "repeated_frame", 1, 1),
    ("replay", "repeated_frame", 2, 2),
    ("wrong_button", "wrong_button", 1, 1),
    ("unchanged", "wrong_state", 2, 2),
    ("early_confirmation", "invalid_point", 1, 0),
    ("outside", "invalid_point", 2, 1),
    ("timeout", "timeout", 3, 2),
    ("wrong_confirmation", "wrong_confirmation", 4, 3),
    ("fourth_click", "wrong_confirmation", 4, 3),
])
def test_one_fresh_observation_per_action(monkeypatch, case, status, asks, clicks):
    answers = [json.dumps(p) for p in POINTS] + [RECEIPT]
    images = [b"\x89PNG\r\n\x1a\n" + bytes([i]) for i in range(4)]
    if case == "same_image":
        images[1] = images[0]
    elif case == "replay":
        images[2] = images[0]
    elif case == "early_confirmation":
        answers[0] = RECEIPT
    elif case == "outside":
        answers[1] = "[600,0]"
    elif case == "wrong_confirmation":
        answers[3] = "123456"
    elif case == "fourth_click":
        answers[3] = "[20,20]"

    writer = SimpleNamespace(write=Mock(), drain=AsyncMock())
    observed = []

    def ask(png, profile, prompt, *, mukade_path, vision, evidence):
        index = len(observed)
        assert writer.write.call_count == index
        assert profile == navigation.ui_vision.ALTERNATE and vision
        assert prompt == navigation.PROMPT.format(width=600, height=400)
        assert RECEIPT not in prompt and "Apply" not in prompt
        observed.append(png)
        if case == "timeout" and index == 2:
            return "timeout", ""
        evidence["screenshot_ok"] = True
        return "answered", answers[index]

    async def simulate():
        stream = asyncio.StreamReader()
        for i, image in enumerate(images):
            frame = {"width": 600, "height": 400, "png": base64.b64encode(image).decode()}
            if i:
                hit, state = navigation.EXPECTED[i - 1]
                if case == "wrong_button" and i == 1:
                    hit = "Reports"
                if case == "unchanged" and i == 2:
                    state = navigation.EXPECTED[0][1]
                frame.update(presses=[{"trusted": True, "at": POINTS[i - 1], "hit": hit}],
                             state=state, receipt=RECEIPT if i == 3 else None)
            stream.feed_data(json.dumps(frame).encode() + b"\n")
        stream.feed_eof()
        proc = SimpleNamespace(stdout=stream, stdin=writer)
        return await navigation.navigate(proc, navigation.ui_vision.ALTERNATE, "mukade", steps)

    monkeypatch.setattr(navigation.ui_vision, "ask", ask)
    steps = []
    assert asyncio.run(simulate()) == status
    assert observed == images[:asks] and len(steps) == asks
    assert [json.loads(c.args[0]) for c in writer.write.call_args_list] == POINTS[:clicks]
    assert writer.drain.await_count == clicks
    output = json.dumps(steps)
    assert RECEIPT not in output and "123456" not in output and "png" not in output
