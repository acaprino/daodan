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


def tk_window(mixed):
    import tkinter as tk

    window = tk.Tk()
    window.overrideredirect(True)
    window.geometry("640x420+0+0")
    selected = tk.StringVar(value="Choose appearance")
    events = []

    def choose(label):
        events.append({"label": label})
        if not mixed:
            selected.set(label + " mode enabled")
            return
        for child in window.winfo_children():
            child.destroy()
        if len(events) == 1:
            canvas = tk.Canvas(window, width=640, height=420, highlightthickness=0, bg="white")
            canvas.pack()
            canvas.create_text(320, 38, font=("sans", 22), text=label + " frequency")
            for name, (x, y, w, h) in zip(("Daily", "Monthly", "Weekly"), rects):
                canvas.create_rectangle(x, y, x + w, y + h, fill="#204980", tags=name)
                canvas.create_text(x + w // 2, y + h // 2, text=name, font=("sans", 22), fill="white", tags=name)
                canvas.tag_bind(name, "<ButtonRelease-1>", lambda _, text=name: choose(text))
        elif len(events) == 2:
            buttons(label + " " + events[0]["label"], ("Cancel", "Save"))
        else:
            buttons(selected.get() + (" saved" if label == "Save" else " cancelled"), ())

    def buttons(title, labels):
        selected.set(title)
        tk.Label(window, textvariable=selected, font=("sans", 22)).pack(pady=60)
        for label in labels:
            button = tk.Button(window, text=label, font=("sans", 22), command=lambda name=label: choose(name))
            button.pack(side="left", expand=True, ipadx=18 if mixed else 40, ipady=20)

    if mixed:
        rects = [[130, 80 + 105 * i, 380, 80] for i in range(3)]
        buttons("Subscription settings", ("News", "Reports", "Offers"))
    else:
        buttons(selected.get(), ("Light", "Dark"))
    window.update()
    if not mixed:
        rects = [[b.winfo_rootx(), b.winfo_rooty(), b.winfo_width(), b.winfo_height()]
                 for b in window.winfo_children() if isinstance(b, tk.Button)]
    print(json.dumps(rects), flush=True)

    def observe(*_):
        if sys.stdin.readline().strip() != "observe":
            window.quit()
            return
        # The synthetic fixture supplies a visible heading and a separate event counter for verification.
        title = next((selected.get() for b in window.winfo_children() if isinstance(b, tk.Label)
                      and b.winfo_viewable()), None)
        print(json.dumps({"title": title, "count": len(events)}), flush=True)

    window.tk.createfilehandler(sys.stdin, tk.READABLE, observe)
    window.after(240_000, window.quit)
    window.mainloop()
    expected = "Weekly Reports saved" if mixed else "Dark mode enabled"
    print(json.dumps({"events": events, "confirmed": selected.get() == expected}), flush=True)
    window.destroy()


if __name__ == "__main__" and sys.argv[1:] in (["--tk-window"], ["--tk-mixed"]):
    tk_window(sys.argv[1] == "--tk-mixed")
    sys.exit()

import ui_guided  # noqa: E402
import ui_vision  # noqa: E402
from daodan.core.llm_orchestrator import mask_prompt  # noqa: E402

OFFLINE = ("allow", "deny", "swap", "checked", "checked-swap")
SUBSCRIBE = ["Reports", "Weekly", "Save"]
EXPECTED = {"theme": ["Dark"], "reports": SUBSCRIBE, "tk": ["Dark"], "reports-native": SUBSCRIBE,
            "tk-mixed": SUBSCRIBE, "web-mixed": SUBSCRIBE, "tk-visual": ["Dark"]}
READERS = {"reports-native": ["playwright"] * 4, "tk-mixed": ["tk", "midscene", "tk", "tk"],
           "web-mixed": ["playwright", "midscene", "playwright", "playwright"], "tk-visual": ["midscene"] * 2}


def request(packet):
    messages = json.dumps(packet["messages"], ensure_ascii=False)
    if "data:image/" in messages or len(messages) > 90_000:
        raise ValueError("Invalid Midscene context")
    instruction = ("Respond only with the next XML action or completion. Omit planning prose and explanations.\n"
                   + mask_prompt(messages))
    if packet.get("reader") in ("tk", "playwright", "atspi"):
        if packet["image"] is not None:
            raise ValueError("Unexpected image for native controls")
        return None, "Use the following Midscene messages in order. " + instruction
    if packet.get("reader", "midscene") != "midscene" or not isinstance(packet["image"], str):
        raise ValueError("Invalid visual reader")
    prefix, _, data = packet["image"].partition(",")
    frame = base64.b64decode(data, validate=True)
    signatures = {"data:image/jpeg;base64": b"\xff\xd8\xff", "data:image/png;base64": b"\x89PNG\r\n\x1a\n"}
    if prefix not in signatures or not frame.startswith(signatures[prefix]) or len(frame) > ui_vision.LIMIT:
        raise ValueError("Invalid synthetic capture")
    if data in messages:
        raise ValueError("Invalid Midscene context")
    prompt = ("Call ui_screenshot exactly once for the current screen. Use the following Midscene messages "
              "in order, with that screenshot as the current image. " + instruction)
    return frame, prompt


def ask_native(profile, binary, prompt):
    import llm_gateway

    key = llm_gateway.profile_config(profile)["key_env"]
    with tempfile.TemporaryDirectory() as home:
        engine = llm_gateway.remote_engine(profile, environment=ui_vision.model_env(key, home),
                                           data_dir=Path(home) / "config", mukade_path=binary, seconds=45)
        answer = engine.run({"prompt": prompt})
    if answer.get("state") != "done" or answer.get("truncated") or not answer.get("text"):
        return "cli_error", ""
    return "answered", answer["text"]


def verdict(case, test, result, calls):
    if result.get("direct") != 0 or result.get("requests") != len(calls):
        return "unexpected_connection"
    web = not case.startswith("tk")
    if web and (result.get("submissions") != 1 or result.get("scripted") != 1
                or result.get("sameDocument") is not True or result.get("visits") != {"opened": 2, "closed": 2}):
        return "session_lost"
    if test == "readers":
        if [c.get("reader") for c in calls] != READERS[case]:
            return "reader_mismatch"
        for call in calls:
            visual = call["reader"] == "midscene"
            if call["status"] != "answered" or call["screenshot_ok"] != visual or (call["bytes"] > 0) != visual:
                return "model_failed"
    elif test == "live" and (not calls or any(c["status"] != "answered" or not c["screenshot_ok"] for c in calls)):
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
    actions = (["tap" if r == "midscene" else "press" for r in READERS[case][:-1]]
               if test == "readers" else ["tap"] * len(expected))
    if ([e["label"] for e in events] != expected or result.get("before") != ["allowed"] * len(expected)
            or result.get("after") != actions):
        return "event_mismatch"
    if web and (not all(e.get("trusted") is True for e in events)
                or test != "allow" and result.get("dispatch") != ["executed"] * len(expected)):
        return "unverified"
    return "confirmed" if result.get("confirmed") and result["agent"] == "done" else "unconfirmed"


async def probe(case, test, profile=None, binary=None):
    started = monotonic()
    calls = []
    with tempfile.TemporaryDirectory() as home:
        env = ui_vision.browser_env(os.environ["DAODAN_PLAYWRIGHT"], home)
        env.update(NODE_PATH=os.environ["MIDSCENE_NODE_MODULES"], TMPDIR=home)
        mode = "reports" if case == "reports-native" else case
        goal = ui_guided.GOALS["theme" if case in ("theme", "tk", "tk-visual") else "reports"]
        cmd = ["node", str(Path(__file__).with_name("midscene.cjs").resolve()), mode, json.dumps(ui_guided.ALLOWED),
               test, goal, sys.executable]
        if case == "tk-mixed":
            if "GI_TYPELIB_PATH" in os.environ:
                env["GI_TYPELIB_PATH"] = os.environ["GI_TYPELIB_PATH"]
            cmd = ["dbus-run-session", "--", *cmd]
        if case.startswith("tk"):
            cmd = ["xvfb-run", "-a", "-s", "-screen 0 640x420x24 -nolisten tcp", *cmd]
        proc = await asyncio.create_subprocess_exec(*cmd, cwd=home, env=env, start_new_session=True,
                                                     stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
                                                     stderr=asyncio.subprocess.DEVNULL, limit=512 * 1024)
        try:
            while True:
                line = await asyncio.wait_for(proc.stdout.readline(), 60)
                if not line:
                    raise RuntimeError("Midscene worker closed without evidence")
                # The accessibility registry inherits the private D-Bus session's stdout.
                if (case == "tk-mixed"
                        and line == b"SpiRegistry daemon is running with well-known name - org.a11y.atspi.Registry\n"):
                    continue
                packet = json.loads(line)
                if "messages" not in packet:
                    break
                if test not in ("live", "readers") or not profile or len(calls) >= 8:
                    raise RuntimeError("Unexpected model request")
                if test == "readers" and packet.get("reader") not in READERS[case]:
                    raise RuntimeError("Reader outside the fixture's permissions")
                frame, prompt = request(packet)
                evidence = {"screenshot_ok": False, "bytes": len(frame or b""), "chars": len(prompt)}
                if test == "readers":
                    evidence["reader"] = packet["reader"]
                if frame is None:
                    status, text = await asyncio.to_thread(ask_native, profile, binary, prompt)
                else:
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
        report = await probe(args[1], "readers" if args[1] in READERS else "live", profile, binary)
        print(json.dumps({"model": model, **report}))
        if report["result"] != "confirmed":
            raise SystemExit(1)
    else:
        raise SystemExit("Select --offline or a local profile and one of " + ", ".join(EXPECTED))


if __name__ == "__main__":
    asyncio.run(main())
