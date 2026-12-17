"""One private JSON channel per fixture. Only the evaluator checks the discovered flow."""
import asyncio
import os
import signal
import tempfile
from contextlib import asynccontextmanager, suppress
from pathlib import Path

import ui_guided
import ui_vision
from daodan.core.dynamic.ui_session import TURNS

# Only these fixtures can be opened. Check the actual dispatch route independently of the prompt.
WEB = {
    "theme": ["playwright"],
    "reports": ["playwright"] * 3,
    "web-mixed": ["playwright", "visual", "playwright"],
    "web-partial": ["playwright", "playwright", "visual"],
}
DESKTOP = {
    "tk-window": ["tk"],
    "gtk-theme": ["atspi"],
    "tk-mixed": ["tk", "visual", "tk"],
    "tk-partial": ["tk", "tk", "visual"],
    "tk-visual": ["visual"],
}
CASES = {**WEB, **DESKTOP}
THEME = {"theme", "tk-window", "gtk-theme", "tk-visual"}
THEME_CHOICES = {"Light", "Dark"}
TOPICS = {"News", "Reports", "Offers"}
CADENCES = {"Daily", "Monthly", "Weekly"}


@asynccontextmanager
async def window(case: str, *options: str):
    if case not in DESKTOP:
        raise ValueError("Unknown desktop fixture")
    with tempfile.TemporaryDirectory() as home:
        env = {"HOME": home, "TMPDIR": home, "PATH": os.environ["PATH"], "LANG": "C.UTF-8"}
        if "GI_TYPELIB_PATH" in os.environ:
            env["GI_TYPELIB_PATH"] = os.environ["GI_TYPELIB_PATH"]
        if "visual" in DESKTOP[case]:
            env["NODE_PATH"] = os.environ.get("MIDSCENE_NODE_MODULES", "")
        driver = Path(__file__).with_name("agent_desktop.cjs").resolve()
        proc = await asyncio.create_subprocess_exec(
            "xvfb-run", "-a", "-s", "-screen 0 640x420x24 -nolisten tcp", "dbus-run-session", "--",
            "node", str(driver), case, *options,
            cwd=home,
            env=env,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            limit=2 * ui_vision.LIMIT,
            stderr=asyncio.subprocess.DEVNULL,
            start_new_session=True,
        )
        try:
            yield ui_guided.channel(proc, registry=True)
        finally:
            proc.stdin.close()
            try:
                await asyncio.wait_for(proc.wait(), 15)
            except (TimeoutError, asyncio.CancelledError):
                with suppress(ProcessLookupError):
                    os.killpg(proc.pid, signal.SIGKILL)
                await proc.wait()
                raise
        if proc.returncode:
            raise RuntimeError("Window driver failed")


def visit(case: str):
    return ui_guided.visit(case, "agent.cjs") if case in WEB else window(case)


def _valid_flow(case: str, labels: list[str]) -> bool:
    if len(set(labels)) != len(labels):
        return False
    if case in THEME:
        return len(labels) == 1 and labels[0] in THEME_CHOICES
    return len(labels) == 3 and labels[0] in TOPICS and labels[1] in CADENCES and labels[2] == "Save"


def matches(case: str, evidence: dict, labels: list[str]) -> bool:
    if case in WEB:
        return ui_guided.matches(evidence, labels)
    return (
        evidence.get("closed") is True
        and evidence.get("confirmed") is True
        and evidence.get("readers") == DESKTOP[case]
        and evidence.get("events") == [{"label": label} for label in labels]
    )


def evaluate(case: str, evidence: dict, steps: list[dict]) -> tuple[bool, dict]:
    labels = [str(step["button"]) for step in steps]
    if case in WEB:
        submissions = evidence.get("submissions")
        details = {"submissions": submissions if type(submissions) is int else None}
    else:
        readers = evidence.get("readers")
        valid = (
            isinstance(readers, list)
            and len(readers) <= TURNS
            and all(r in ("tk", "atspi", "visual") for r in readers)
        )
        details = {"readers": readers if valid else None}
    route = ["point" if r == "visual" else "ref" for r in CASES[case]]
    matched = _valid_flow(case, labels) and [s["via"] for s in steps] == route and matches(case, evidence, labels)
    return matched, details
