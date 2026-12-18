"""Offline Chat Completions test double. Exercises generic exploration without goal-specific labels."""
import json

from starlette.responses import JSONResponse

ABORT = {"Cancel", "Remove account", "Logout", "Log out"}


def choose(messages: list[dict]) -> tuple[str, dict]:
    results = [m["content"] for m in messages if m["role"] == "tool"]
    if not results:
        return "ui_snapshot", {}
    view = json.loads(results[-1].removesuffix("\n[MCP image 1]"))
    if not view["actions"]:
        return ("DONE" if view.get("history") else "STOP"), {}
    if len(results) >= 2 and view.get("previous", {}).get("changed"):
        previous = json.loads(results[-2].removesuffix("\n[MCP image 1]"))
        # The offline task exercises one feature branch. Stop after a
        # visible confirmation when the same choices remain on screen.
        if (view["buttons"] and view["buttons"] == previous["buttons"]
                and view.get("location") == previous.get("location")
                and view["heading"] != previous["heading"]):
            return "DONE", {}
    current = {"snapshot_id": view["snapshot_id"]}
    for ref, control in view["buttons"].items():
        label = control["name"] if isinstance(control, dict) else control
        if label not in ABORT:
            return "ui_click", {**current, "ref": ref}
    if "ui_screenshot" in view["actions"]:
        return "ui_screenshot", current
    images = [
        p
        for m in messages
        if isinstance(m.get("content"), list)
        for p in m["content"]
        if p["type"] == "image_url" and p["image_url"]["url"].startswith("data:image/png;base64,")
    ]
    if "ui_click_point" in view["actions"] and images:
        x, y = 320, 50 if view["buttons"] else 260
        if view["height"] <= 50:  # A strip of links, no fixture canvas: its first one.
            x, y = 4, view["height"] // 2
        elif view["height"] == 420:
            x, y = (480, 290) if view["heading"] == "Choose appearance" else (320, 330)
        elif view["width"] == 240:
            x, y = 120, 50
        return "ui_click_point", {**current, "image_id": view["image_id"], "x": x, "y": y}
    return ("DONE" if view.get("history") else "STOP"), {}


async def respond(request):
    body = await request.json()
    messages = body["messages"]
    action, args = choose(messages)
    message: dict[str, object] = {"role": "assistant", "content": action}
    if action.startswith("ui_"):
        (name,) = (t["function"]["name"] for t in body["tools"] if t["function"]["name"].endswith(action))
        message = {
            "role": "assistant",
            "tool_calls": [
                {
                    "id": f"call_{len(messages)}",
                    "type": "function",
                    "function": {"name": name, "arguments": json.dumps(args)},
                }
            ],
        }
    return JSONResponse(
        {
            "model": "scripted",
            "choices": [
                {
                    "index": 0,
                    "message": message,
                    "finish_reason": "tool_calls" if "tool_calls" in message else "stop",
                }
            ],
        }
    )
