"""Midscene compatibility on fixed offline pages and an optional isolated Tk window."""
import asyncio
import base64
import json
import os
import signal
import sys
import tempfile
from pathlib import Path
from time import monotonic


def tk_window():
    import tkinter as tk

    window = tk.Tk()
    window.overrideredirect(True)
    window.geometry("640x420+0+0")
    selected = tk.StringVar(value="Choose appearance")
    events = []

    def choose(label):
        events.append({"label": label})
        selected.set(label + " mode enabled")

    tk.Label(window, textvariable=selected, font=("sans", 22)).pack(pady=60)
    buttons = []
    for label in ("Light", "Dark"):
        button = tk.Button(window, text=label, font=("sans", 22), command=lambda name=label: choose(name))
        button.pack(side="left", expand=True, ipadx=40, ipady=20)
        buttons.append(button)
    window.update()
    print(json.dumps([[b.winfo_rootx(), b.winfo_rooty(), b.winfo_width(), b.winfo_height()] for b in buttons]),
          flush=True)
    window.tk.createfilehandler(sys.stdin, tk.READABLE, lambda *_: window.quit())
    window.after(240_000, window.quit)
    window.mainloop()
    print(json.dumps({"events": events, "confirmed": selected.get() == "Dark mode enabled"}), flush=True)
    window.destroy()


if __name__ == "__main__" and sys.argv[1:] == ["--tk-window"]:
    tk_window()
    sys.exit()

import ui_guided  # noqa: E402
import ui_vision  # noqa: E402
from daodan.core.llm_orchestrator import mask_prompt  # noqa: E402

OFFLINE = ("allow", "deny", "swap", "checked", "checked-swap")
EXPECTED = {"theme": ["Dark"], "reports": ["Reports", "Weekly", "Save"], "tk": ["Dark"]}


def request(packet):
    prefix, _, data = packet["image"].partition(",")
    frame = base64.b64decode(data, validate=True)
    signatures = {"data:image/jpeg;base64": b"\xff\xd8\xff", "data:image/png;base64": b"\x89PNG\r\n\x1a\n"}
    if prefix not in signatures or not frame.startswith(signatures[prefix]) or len(frame) > ui_vision.LIMIT:
        raise ValueError("Invalid synthetic capture")
    messages = json.dumps(packet["messages"], ensure_ascii=False)
    if "data:image/" in messages or data in messages or len(messages) > 90_000:
        raise ValueError("Invalid Midscene context")
    prompt = ("Call ui_screenshot exactly once for the current screen. Use the following Midscene messages "
              "in order, with that screenshot as the current image. Respond only with the next XML action "
              "or completion. Omit planning prose and explanations.\n" + mask_prompt(messages))
    return frame, prompt


def verdict(case, test, result, calls):
    if result.get("direct") != 0 or result.get("requests") != len(calls):
        return "unexpected_connection"
    if case != "tk" and (result.get("submissions") != 1 or result.get("scripted") != 1
                         or result.get("sameDocument") is not True or result.get("visits") != {"opened": 2, "closed": 2}):
        return "session_lost"
    if test == "live" and (not calls or any(c["status"] != "answered" or not c["screenshot_ok"] for c in calls)):
        return "model_failed"
    if not isinstance(result.get("events"), list) or type(result.get("confirmed")) is not bool:
        return "missing_evidence"
    events = result["events"]
    if test == "deny":
        return "blocked" if (result["before"] == ["denied"] and not result["after"] and not events
                             and result["agent"] == "refused" and not result["confirmed"]) else "denial_failed"
    if test.endswith("swap"):
        if events:
            return "wrong_target"
        return "stale_blocked" if (result.get("dispatch") == ["stale"] and result.get("before") == ["allowed"]
                                   and not result.get("after") and not result["confirmed"]) else "unverified"
    expected = EXPECTED[case]
    if ([e["label"] for e in events] != expected or result.get("before") != ["allowed"] * len(expected)
            or result.get("after") != ["tap"] * len(expected)):
        return "event_mismatch"
    if case != "tk" and (not all(e.get("trusted") is True for e in events)
                         or test != "allow" and result.get("dispatch") != ["executed"] * len(expected)):
        return "unverified"
    return "confirmed" if result.get("confirmed") and result["agent"] == "done" else "unconfirmed"


async def probe(case, test, profile=None, binary=None):
    started = monotonic()
    calls = []
    with tempfile.TemporaryDirectory() as home:
        env = ui_vision.browser_env(os.environ["DAODAN_PLAYWRIGHT"], home)
        env.update(NODE_PATH=os.environ["MIDSCENE_NODE_MODULES"], TMPDIR=home)
        cmd = ["node", str(Path(__file__).with_name("midscene.cjs").resolve()), case, json.dumps(ui_guided.ALLOWED),
               test, ui_guided.GOALS.get(case, ui_guided.GOALS["theme"]), sys.executable]
        if case == "tk":
            cmd = ["xvfb-run", "-a", "-s", "-screen 0 640x420x24 -nolisten tcp", *cmd]
        proc = await asyncio.create_subprocess_exec(*cmd, cwd=home, env=env, start_new_session=True,
                                                     stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                                                     stderr=asyncio.subprocess.DEVNULL, limit=512 * 1024)
        try:
            while True:
                line = await asyncio.wait_for(proc.stdout.readline(), 60)
                if not line:
                    raise RuntimeError("Midscene worker closed without evidence")
                packet = json.loads(line)
                if "messages" not in packet:
                    break
                if test != "live" or not profile or len(calls) >= 8:
                    raise RuntimeError("Unexpected model request")
                frame, prompt = request(packet)
                evidence = {"screenshot_ok": False, "bytes": len(frame), "chars": len(prompt)}
                status, text = await asyncio.to_thread(ui_vision.ask, frame, profile, prompt, mukade_path=binary,
                                                       evidence=evidence)
                calls.append({**evidence, "status": status})
                proc.stdin.write(json.dumps(text if status == "answered" else None).encode() + b"\n")
                await proc.stdin.drain()
            proc.stdin.close()
            await asyncio.wait_for(proc.wait(), 15)
        finally:
            if proc.returncode is None:
                os.killpg(proc.pid, signal.SIGKILL)
                await proc.wait()
    return {"case": case, "test": test, "profile": profile, "calls": calls, **packet,
            "result": verdict(case, test, packet, calls), "seconds": round(monotonic() - started, 2)}


async def main():
    args = sys.argv[1:]
    if args == ["--offline"]:
        for test in OFFLINE:
            print(json.dumps(await probe("theme", test)), flush=True)
    elif len(args) == 2 and args[0] in ui_vision.LOCAL_PROFILES and args[1] in EXPECTED:
        profile = ui_vision.LOCAL_PROFILES[args[0]]
        binary, model = ui_vision.local_settings(profile)
        report = await probe(args[1], "live", profile, binary)
        print(json.dumps({"model": model, **report}))
        if report["result"] != "confirmed":
            raise SystemExit(1)
    else:
        raise SystemExit("Select --offline or a local profile and one of theme, reports, tk")


if __name__ == "__main__":
    asyncio.run(main())
