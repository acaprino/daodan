"""What the recorders of the pre-map's answers share, with each other and with the tests that replay them: the
recorders run the tools, so they run in a container only; outputs/, meson/ and cmake/ run a tool's commands in `WORK`
as Daodan's runner plans them (`container_runner.prepared`) and its container runs them, and outputs/ answers the other
tools of a case as the tests do."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess

from daodan.core import container, container_runner
from daodan.core.premap import mercury_readers, tsc

HERE = Path(__file__).resolve().parent
WORK = Path("/work")


class NotRecorded(Exception):
    """A command of a source the corpus did not record: the source is `model_not_run`, as without a container."""
    cause = "not recorded in the corpus"
    remedy = "record the command in a container (docs/backlog.md, section 8)"


def require_container(what: str) -> None:
    """Stop unless this runs in a container: on Modal, or in tests/modal_pytest.py's image locally."""
    if not (os.environ.get("MODAL_TASK_ID") or Path("/.dockerenv").is_file()):
        raise SystemExit(f"Record {what} in a container only (docs/backlog.md, section 8).")


def answers(name: str, *, checked: bool = True) -> dict:
    """The answers the tests replay for a case of `projects.json`, by the whole command: the outputs saved from a Linux
    container (`outputs/<name>.json`), TypeScript's at `tsc.VERSION` where `checked`. The outputs recorder reads them
    unchecked: it records TypeScript's again after a bump, and the other tools' answers do not depend on it."""
    path = HERE / "outputs" / f"{name}.json"
    stored = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"versions": {}, "runs": []}
    said = stored["versions"].get("tsc")
    assert not (checked and said) or said.startswith(f"Version {tsc.VERSION}:"), \
        f"the recording is not at tsc.VERSION: record it again, tests/fixtures/premap/outputs/record.py tsc {name}"
    table = {json.dumps(run["command"], sort_keys=True): run["result"] for run in stored["runs"]}
    # Keep the original capture and its version. The offline parity test checks both legacy wire formats.
    for run in stored["runs"]:
        command = run["command"]
        argv = command["argv"]
        if command["tool"] != "renovate" or argv[:2] != ["sh", "-c"]:
            continue
        if argv[3:4] == [mercury_readers.YARN_NAME]:
            script = mercury_readers.YARN_LOCKS
        elif argv[2].startswith("cat > /tmp/daodan-reference.mjs "):
            script = mercury_readers.EACH
        else:
            continue
        current = {**command, "tool": "mercury", "argv": ["sh", "-c", script, *argv[3:]],
                   "env": mercury_readers.ENV}
        table.setdefault(json.dumps(current, sort_keys=True), run["result"])
    return table


def unpack(files: list, carried: dict, tools: dict | None) -> str:
    """The files the setup unpacks and those the commands carry in `IN`, the recipes of the needs as root before it
    (`container.tool_script`); what those printed, as the preparation's log holds it."""
    shutil.rmtree(container_runner.STATE, ignore_errors=True)
    Path(container_runner.IN).mkdir(parents=True)
    for url, sha256, name in files:
        shutil.copy(container_runner.fetched(url, sha256, name), Path(container_runner.IN) / name)
    for name, text in carried.items():
        (Path(container_runner.IN) / name).write_text(text, encoding="utf-8")
    if not (tools and tools["lines"]):
        return ""
    done = run({"argv": ["sh", "-c", container.tool_script(tools)], "cwd": ".", "env": container_runner.ENV})
    if done["returncode"]:
        raise SystemExit(f"the needs' recipes failed: {done['stderr'][-4000:]}")
    return done["stdout"] + done["stderr"]


def run(command: dict) -> dict:
    """`command` in its folder in `WORK`, with the container's environment under its own."""
    done = subprocess.run(command["argv"], cwd=WORK / command["cwd"], env={**os.environ, **command["env"]},
                          capture_output=True, text=True)
    return {"returncode": done.returncode, "stdout": done.stdout, "stderr": done.stderr, "root": str(WORK)}


def answered(ran: list[dict], generate: str = "") -> tuple[list[dict], str]:
    """The answers to the commands after the setup (`ran[1:]`), run in the order of `container.run_commands`: those of
    the preparation (`prepare`) first, then the packages' lifecycle scripts (`generate`, as `container.run_in_container`
    runs them), then the others; and what the scripts printed."""
    results, said = [None] * (len(ran) - 1), ""
    for phase in ("prepare", "execute"):
        for number, command in enumerate(ran[1:]):
            if command.get("phase", "execute") == phase:
                results[number] = run(command)
        if phase == "prepare" and generate:
            done = run({"argv": ["sh", "-c", generate], "cwd": ".", "env": container_runner.ENV})
            said += done["stdout"] + done["stderr"]
    return results, said
