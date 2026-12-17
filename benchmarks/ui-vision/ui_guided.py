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

GOALS = {"theme": "Enable dark mode.", "reports": "Save a weekly subscription to reports."}
ALLOWED = ("Auto", "Cancel", "Daily", "Dark", "Light", "Monthly", "News", "Offers", "Reports",
           "Save", "Unavailable", "Weekly")


@asynccontextmanager
async def visit(case, driver="session.cjs", *options):
    async with ui_click.browser(case, json.dumps(ALLOWED), *options, driver=driver) as proc:
        async def exchange(command):
            if command is not None:
                proc.stdin.write(json.dumps(command).encode() + b"\n")
                await proc.stdin.drain()
            return json.loads(await asyncio.wait_for(proc.stdout.readline(), 30))

        yield exchange


def matches(evidence, labels):
    expected = [{"label": label, "trusted": True} for label in labels]
    return (evidence.get("submissions") == evidence.get("scripted") == 1
            and evidence.get("visits") == {"opened": 2, "closed": 2}
            and evidence.get("events") == expected and evidence.get("confirmed") is True)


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
