"""Only the offline report reader and transport checks. No external package, provider or display."""
import base64
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks/ui-vision"))
import midscene_probe as probe  # noqa: E402

THEME = {"scripted": 1, "submissions": 1, "sameDocument": True, "visits": {"opened": 2, "closed": 2},
         "direct": 0, "requests": 2, "agent": "done", "dispatch": ["executed"], "confirmed": True,
         "events": [{"label": "Dark", "trusted": True}], "before": ["allowed"], "after": ["tap"]}
CALLS = [{"status": "answered", "screenshot_ok": True}] * 2


@pytest.mark.parametrize("change,status", [
    ({}, "confirmed"),
    ({"direct": 1}, "unexpected_connection"),
    ({"requests": 3}, "unexpected_connection"),
    ({"sameDocument": False}, "session_lost"),
    ({"submissions": 2}, "session_lost"),
    ({"visits": {"opened": 2, "closed": 1}}, "session_lost"),
    ({"confirmed": False}, "unconfirmed"),
    ({"events": None}, "missing_evidence"),
    ({"events": [{"label": "Other", "trusted": True}]}, "event_mismatch"),
    ({"events": [{"label": "Dark", "trusted": False}]}, "unverified"),
    ({"dispatch": []}, "unverified"),
    ({"events": THEME["events"] * 2}, "event_mismatch"),
])
def test_one_confirmed_click_needs_independent_evidence(change, status):
    assert probe.verdict("theme", "live", {**THEME, **change}, CALLS) == status


def test_a_denied_or_stale_target_must_receive_no_event():
    denied = {**THEME, "requests": 0, "agent": "refused", "before": ["denied"], "after": [],
              "events": [], "confirmed": False, "dispatch": []}
    assert probe.verdict("theme", "deny", denied, []) == "blocked"
    assert probe.verdict("theme", "deny", {**denied, "events": THEME["events"]}, []) == "denial_failed"
    swapped = {**denied, "before": ["allowed"], "dispatch": ["stale"]}
    assert probe.verdict("theme", "checked-swap", swapped, []) == "stale_blocked"
    assert probe.verdict("theme", "swap", {**swapped, "events": [{"label": "Other"}]}, []) == "wrong_target"


def test_recheck_each_model_request_and_native_callback():
    result = {"events": [{"label": "Dark"}], "agent": "done", "confirmed": True, "direct": 0,
              "before": ["allowed"], "after": ["tap"], "requests": 2}
    assert probe.verdict("tk", "live", result, CALLS) == "confirmed"
    assert probe.verdict("tk", "live", {**result, "events": []}, CALLS) == "event_mismatch"
    bad = [CALLS[0], {"status": "answered", "screenshot_ok": False}]
    assert probe.verdict("tk", "live", result, bad) == "model_failed"


@pytest.mark.parametrize("mime,header", [("jpeg", b"\xff\xd8\xff"), ("png", b"\x89PNG\r\n\x1a\n")])
def test_only_the_synthetic_frame_crosses_as_an_image(mime, header, monkeypatch):
    pixels = header + b"fixture"
    encoded = base64.b64encode(pixels).decode()
    packet = {"image": f"data:image/{mime};base64,{encoded}", "messages": [{"role": "user", "content": "goal"}]}
    monkeypatch.setattr(probe, "mask_prompt", lambda text: text.replace("goal", "masked"))
    frame, prompt = probe.request(packet)
    assert frame == pixels and "masked" in prompt and encoded not in prompt
    with pytest.raises(ValueError):
        probe.request({**packet, "messages": [encoded]})
    with pytest.raises(ValueError):
        probe.request({**packet, "image": "data:image/gif;base64," + encoded})
    with pytest.raises(ValueError):
        probe.request({**packet, "image": packet["image"] + "!"})
    assert "goal" in json.dumps(packet)
