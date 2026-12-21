"""Generic exploration on two synthetic surfaces. Only the host validates and joins recorded calls."""
import asyncio
import json
import os
from contextlib import suppress
from pathlib import Path
import shlex
import shutil
import signal
import sys
import tempfile

import agent_probe
import ui_guided
import ui_vision
from daodan.core import observed_entries, snapshot
from daodan.core.dynamic import app, runner
from daodan.core.preparation import display
from ui_agent import Observation, Session

HERE = Path(__file__).resolve().parent
TOPICS = {"News", "Reports", "Offers"}
CADENCES = {"Daily", "Monthly", "Weekly"}
FUNCTIONS = ("initial", "choose_topic", "choose_cadence", "save_subscription")


def _expected_calls(events: object) -> dict[str, str]:
    if not isinstance(events, list) or len(events) != 4 or len(set(events)) != 4:
        return {}
    start, topic, cadence, save = events
    if start != "Start" or topic not in TOPICS or cadence not in CADENCES or save != "Save":
        return {}
    return dict(zip(events, FUNCTIONS))


def evaluate(mode: str, evidence: dict, work: Path) -> dict[str, str]:
    """Check reference IDs after the host joins and persists the exploration."""
    out = work / "out"
    report = app._exploration(out, 0)
    if not report or any(gap["kind"] == "call_tree_not_recorded" for gap in report.get("gaps", [])):
        return {}
    project = work / "source"
    project.mkdir()
    shutil.copyfile(HERE / "step7_fixture.py", project / "fixture.py")
    manifest = work / "run" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    plan = {"apps": [{"root": ".", "declared_in": "fixture.py", "family": "python"}]}
    if app.record(manifest, plan, work, "fixture") != 1:
        return {}
    [stored] = observed_entries.apps(manifest, "fixture")
    pages = stored["pages"]
    controls = [c for page in pages for c in observed_entries._walk(page["controls"]) if c.get("state") == "pressed"]
    expected = _expected_calls(evidence.get("events"))
    if not expected:
        return {}
    _, topic, cadence, _ = expected
    if evidence.get("title") != f"{cadence} {topic} saved":
        return {}
    names = list(expected)
    if mode == "web":
        if report["visits"] != {"opened": 2, "closed": 2}:
            return {}
        for c in controls:
            if [(r["method"], r["path"]) for r in c["requests"]] != [("POST", "/" + c["name"])]:
                return {}
    else:
        names = names[1:]
        window = runner.checked_json(out / "window-0.json", app.WINDOW_READING)
        startup = json.loads((out / "startup-0.json").read_text(encoding="utf-8"))
        if (
            not window
            or window.get("by") != "tk"
            or not startup["answered"]
            or startup["unanswered"]
            or {s["name"] for s in startup["sites"]} & set(FUNCTIONS) != {"initial"}
        ):
            return {}
    if [c["name"] for c in controls] != names or report["totals"]["pressed"] != len(names):
        return {}
    found = {}
    for c in controls:
        targets = [
            row["callee_name"].removeprefix("fixture.py::")
            for row in c.get("joined", [])
            if row.get("caller_name") == "fixture.py::change" and row.get("callee_name") and row["reference_id"]
        ]
        if targets != [expected[c["name"]]]:
            return {}
        found[c["name"]] = targets[0]
    return found


async def visit(proc, profile: str | None, binary: Path | None):
    exchange = ui_guided.channel(proc, registry=True)
    first = Observation.model_validate(await exchange(None))

    async def adapter(command):
        return first if command is None else await exchange(command)

    session = Session(adapter)
    reply = await agent_probe.run_loop(session, profile, binary)
    return session, reply, await exchange(False) == {"closed": True}


async def local(args: list[str], home: Path, interact):
    env = ui_vision.browser_env(os.environ.get("DAODAN_PLAYWRIGHT", "playwright-core"), str(home))
    proc = await asyncio.create_subprocess_exec(
        *args,
        env={**env, "TMPDIR": str(home)},
        cwd=home,
        stdin=-1,
        stdout=-1,
        limit=1024 * 1024,
        **({"start_new_session": True} if os.name == "posix" else {}),
    )
    try:
        if interact:
            await interact(proc)
        proc.stdin.close()
        if await asyncio.wait_for(proc.wait(), 15):
            raise RuntimeError("Driver failed")
    finally:
        if proc.returncode is None:
            if hasattr(os, "killpg") and isinstance(getattr(proc, "pid", None), int):
                with suppress(ProcessLookupError):
                    os.killpg(proc.pid, signal.SIGKILL)
            else:
                proc.kill()
            await proc.wait()


def isolated(mode: str, args: list[str], home: Path, interact) -> str:
    """Only these fixtures and the drivers cross into Kiri. Mukade and the MCP server stay outside."""
    import tarfile
    from daodan.core import container, preparation
    from daodan.core.dynamic import passive_run
    from daodan.core.preparation import system_packages

    source = home / "driver"
    source.mkdir()
    dynamic = app.DRIVER.parent
    files = [HERE / name for name in ("step7.cjs", "step7_fixture.py", "agent_driver.cjs")]
    files += [
        dynamic / name
        for name in (
            "app.cjs", "explore.cjs", "login_wall.cjs", "python_record.py",
            "ui_buttons.cjs", "ui_window.cjs", "window_probe.py", "window_tk.py", "window_reader.py",
        )
    ]
    for path in files:
        dest = source / path.relative_to(HERE.parents[1])
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)
    env = {"HOME": "/tmp", "TMPDIR": "/tmp"}
    options: dict[str, object] = {}
    if mode == "web":
        image = passive_run.BROWSER_IMAGE
        with tarfile.open(preparation.fetched(*passive_run.CORE)) as core:
            core.extractall(source, filter="data")
        env.update(DAODAN_PLAYWRIGHT="/work/package", PLAYWRIGHT_BROWSERS_PATH="/ms-playwright")
    else:
        image = preparation.IMAGE
        env["PATH"] = preparation.PATH
        install = system_packages.install(["xvfb", *display.WINDOW])
        setup = [
            "set -e",
            "export DEBIAN_FRONTEND=noninteractive",
            system_packages.UPDATE,
            install,
            f"mkdir -p {preparation.T}",
            preparation.node.UNPACK,
        ]
        options.update(
            prepare=["sh", "-c", "\n".join(setup)],
            keep_root=True,
            registries=system_packages.ARCHIVES,
            inputs={f"{preparation.IN}/node.tar.gz": preparation.fetched(*preparation.NODE)},
        )
    outputs = ["explore-0.json", "state.json"]
    if mode == "tk":
        outputs.extend(["startup-0.json", "window-0.json"])
    with container.lease() as engine:
        result = container.run_in_container(
            source,
            args,
            engine=engine,
            keep_engine=True,
            image=image,
            env=env,
            out_dir=home / "execution",
            outputs={"/tmp/out": outputs},
            timeout=200,
            exchange=interact,
            **options,
        )
        if result.get("state") != "done" or result.get("exit_code") != 0:
            raise RuntimeError(result.get("cause") or f"Kiri driver {result.get('state')} (exit {result.get('exit_code')})")
        return engine.name


def run(mode: str, profile: str | None, binary: Path | None, *, kiri: bool) -> dict:
    if mode not in ("web", "tk"):
        raise ValueError("Choose web or tk")
    driver = Path("/work/benchmarks/ui-vision") if kiri else HERE
    args = ["node", str(driver / "step7.cjs"), mode]
    if binary:
        args.append("--guided")
    if mode == "tk":
        args[:0] = shlex.split(display.PRIVATE_SCREEN)

    async def interact(proc):
        nonlocal outcome
        outcome = await visit(proc, profile, binary)

    outcome = None
    with tempfile.TemporaryDirectory() as folder:
        home = Path(folder)
        if kiri:
            engine = isolated(mode, args, home, interact if binary else None)
        else:
            engine = "local"
            asyncio.run(local(args, home, interact if binary else None))
        work = home / "execution" if kiri else home
        state = json.loads((work / "out" / "state.json").read_text(encoding="utf-8"))
        if not binary:
            report = app._exploration(work / "out", 0)
            expected = ["Start"] if mode == "web" else ["Start", "News"]
            return {
                "surface": mode,
                "profile": "baseline",
                "engine": engine,
                "events": len(state["events"]),
                "saved": str(state["title"]).endswith(" saved"),
                "passed": bool(report and report["totals"]["pressed"] == 1 and state["events"] == expected),
            }
        session, reply, closed = outcome
        links = evaluate(mode, state, work) if closed else {}
    valid = agent_probe.protocol_error(reply, session, profile) is None
    matched = bool(links) and [step["button"] for step in session.steps] == state["events"][1:]
    status = agent_probe.verdict(session, reply, valid, matched, False)
    return {
        "surface": mode,
        "profile": profile or "scripted",
        "engine": engine,
        "status": status,
        "tools": session.calls,
        "bytes": session.image_bytes,
        "joined": links,
        "passed": status == "confirmed",
    }


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("--local", "--kiri"):
        raise SystemExit("Select --local or --kiri, --baseline, --offline or --configured and web or tk")
    chosen = (None, None) if sys.argv[2] == "--baseline" else agent_probe.settings(sys.argv[2])
    result = run(sys.argv[3], *chosen, kiri=sys.argv[1] == "--kiri")
    print(json.dumps(result))
    if not result["passed"]:
        raise SystemExit(1)
