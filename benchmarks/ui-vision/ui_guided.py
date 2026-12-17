"""One scripted submission, then a variable number of verified decisions in the same live tab."""
import asyncio
import json
import os
import sys
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path
from time import monotonic

import ui_click
import ui_vision

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from daodan.core.dynamic import ui_session  # noqa: E402
from daodan.core.json_snapshot import DECODER  # noqa: E402

GOALS = {"theme": "Enable dark mode.", "reports": "Save a weekly subscription to reports."}
ALLOWED = ("Auto", "Cancel", "Daily", "Dark", "Light", "Monthly", "News", "Offers", "Reports",
           "Save", "Unavailable", "Weekly")


@asynccontextmanager
async def visit(case, driver="session.cjs", *options):
    settings = ALLOWED if driver == "session.cjs" else None
    async with ui_click.browser(case, json.dumps(settings), *options, driver=driver) as proc:
        yield channel(proc)


def channel(proc, *, registry=False):
    """Single outstanding request on a private UI worker's JSON lines pipe."""
    ready = True

    async def exchange(command):
        nonlocal ready
        # Lines have no request ID. After a lost reply the next line cannot prove closure.
        if not ready:
            if command is False:
                return {}
            raise EOFError("UI channel is no longer synchronized")
        ready = False
        async with asyncio.timeout(30):
            if command is not None:
                proc.stdin.write(json.dumps(command).encode() + b"\n")
                await proc.stdin.drain()
            line = await proc.stdout.readline()
            # The private accessibility registry inherits the worker's stdout.
            if registry and line == b"SpiRegistry daemon is running with well-known name - org.a11y.atspi.Registry\n":
                line = await proc.stdout.readline()
        if not line.endswith(b"\n"):
            raise EOFError("Missing complete UI reply")
        reply = DECODER.decode(line.decode("utf-8"))
        ready = command is not False
        return reply

    return exchange


def matches(evidence, labels):
    if not isinstance(evidence, dict) or evidence.get("confirmed") is not True:
        return False
    visits, events = evidence.get("visits"), evidence.get("events")
    return (all(type(evidence.get(k)) is int and evidence[k] == 1 for k in ("submissions", "scripted"))
            and visits == {"opened": 2, "closed": 2} and all(type(n) is int for n in visits.values())
            and isinstance(events, list) and len(events) == len(labels)
            and all(isinstance(e, dict) and e.get("label") == name and e.get("trusted") is True
                    for e, name in zip(events, labels)))


async def run_case(case, engine):
    start = monotonic()
    async with visit(case) as exchange:
        report = await ui_session.guide(exchange, engine, goal=GOALS.get(case, GOALS["theme"]), allowed=ALLOWED)
        evidence = await exchange(False)
    matched = matches(evidence, [step["button"] for step in report["steps"] if step.get("verified")])
    return {"case": case, **report, "submissions": evidence.get("submissions"), "events": len(evidence.get("events", [])),
            "passed": matched and report["status"] == "confirmed", "seconds": round(monotonic() - start, 2)}


async def measure(engine):
    cases = [await run_case(case, engine) for case in GOALS]
    return {"cases": cases,
            "passed": all(case["passed"] for case in cases) and len({case["events"] for case in cases}) > 1}


async def run(profile):
    if profile == "configured":
        from daodan.core import ui_context

        if os.environ.get("DAODAN_LIVE_LLM") != "1" or not os.environ.get(ui_context.ENV_ENGINE, "").strip():
            raise SystemExit("Set DAODAN_LIVE_LLM=1 and select DAODAN_UI_ENGINE")
        engine = ui_context._runtime_engine()
        return {"profile": profile, "engine": engine.NAME, **await measure(engine)}

    binary, model = ui_vision.local_settings(profile)
    import llm_gateway

    key = llm_gateway.profile_config(profile)["key_env"]
    with tempfile.TemporaryDirectory() as home:
        engine = llm_gateway.remote_engine(profile, environment=ui_vision.model_env(key, home),
                                           data_dir=Path(home) / "config", mukade_path=binary, seconds=45)
        return {"profile": profile, "model": model, **await measure(engine)}


if __name__ == "__main__":
    profiles = {**ui_vision.LOCAL_PROFILES, "--configured": "configured"}
    if len(sys.argv) != 2 or sys.argv[1] not in profiles:
        raise SystemExit("Select --configured, --local-janura or --local-openrouter for the guided session")
    result = asyncio.run(run(profiles[sys.argv[1]]))
    print(json.dumps(result))
    if not result["passed"]:
        raise SystemExit(1)
