"""What the recorders of the pre-map's answers share with the tests that replay them: the recorders run the tools, so
they run in a container only, and they answer the other tools of a case as the tests do."""
from __future__ import annotations

import json
import os
from pathlib import Path

from daodan.core.premap import tsc

HERE = Path(__file__).resolve().parent


class NotRecorded(Exception):
    """A command of a source the corpus did not record: the source is `model_not_run`, as without a container."""
    cause = "not recorded in the corpus"
    remedy = "record the command on Modal"


def require_container(what: str) -> None:
    """Stop unless this runs in a container: on Modal, or in tests/modal_pytest.py's image locally."""
    if not (os.environ.get("MODAL_TASK_ID") or Path("/.dockerenv").is_file()):
        raise SystemExit(f"Record {what} in a container only (Modal, or tests/modal_pytest.py's image).")


def answers(name: str) -> dict:
    """The answers the tests replay for a case of `projects.json`, by the whole command: the outputs saved from a Linux
    container (`outputs/<name>.json`), with TypeScript's where `tsc/record.py` recorded the case at `tsc.VERSION`
    (`tsc/<name>.json`)."""
    runs = []
    for path in (HERE / "outputs" / f"{name}.json", HERE / "tsc" / f"{name}.json"):
        if path.is_file():
            stored = json.loads(path.read_text(encoding="utf-8"))
            assert stored["versions"].get("typescript", tsc.VERSION) == tsc.VERSION, \
                f"the recording is not at tsc.VERSION: record it again, tests/fixtures/premap/tsc/record.py {name}"
            runs += stored["runs"]
    return {json.dumps(run["command"], sort_keys=True): run["result"] for run in runs}
