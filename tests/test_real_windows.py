"""The window of a real project's program, opened by Daodan in its own Kiri with the start it finds by itself.

    DAODAN_REAL_WINDOWS_SMOKE=1 python -B -m pytest -q -s -p no:cacheprovider tests/test_real_windows.py -k alacritty

`benchmarks/window-starts/real.json` holds the cases, each a project of `examples/` at the commit of its `source.json`: the file that
declares each program with a window, and its first window's title, read in the project's source before the run. The README there
has the rule. A case that fails is a result of the measure: the run prints `EVIDENCE` and one JSON line before it is judged, with
the project's starts, the window and the gaps that say why none opened. A folder can have more than one start, and the test runs
the one the case names: `starts` says whether the App would choose it by itself.

**Example.** `alacritty` declares its program in `alacritty/src/main.rs`. Daodan runs `cargo run --bin alacritty` and sees «Alacritty».
"""
import json
import os
from pathlib import Path
import re
import subprocess
import time

import pytest

from daodan.core import container_runner, egress, node_preparation, premap, snapshot
from daodan.core.dynamic import app
from real_build_tools import checkout_source

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "benchmarks/window-starts/real.json").read_text(encoding="utf-8"))


@pytest.mark.skipif(os.environ.get("DAODAN_REAL_WINDOWS_SMOKE") != "1",
                    reason="set DAODAN_REAL_WINDOWS_SMOKE=1 to run a real container")
@pytest.mark.timeout(8400)  # the workflow's own is for smaller projects: these compile a whole application
@pytest.mark.parametrize("name", CASES)
def test_the_window_of_a_real_program_opens(tmp_path, monkeypatch, name):
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")  # some of these projects have paths longer than Windows takes by itself
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "core.longpaths")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "true")
    project, target = tmp_path / "project", tmp_path / "out" / "manifest.sqlite"
    checkout_source(project, json.loads((ROOT / "examples" / name / "source.json").read_text(encoding="utf-8")))
    if (project / ".gitmodules").is_file():  # as a person clones it, by the project's own instructions
        subprocess.run(["git", "-c", "core.hooksPath=/dev/null", "submodule", "update", "-q", "--init", "--recursive", "--depth=1"],
                       cwd=project, check=True, timeout=900, env={**os.environ, "GIT_LFS_SKIP_SMUDGE": "1", "GIT_TERMINAL_PROMPT": "0"})
    began = time.monotonic()
    snapshot.read_project(project, target)
    # one engine for the analysis, as in the App: a second run counts the memory that its machine holds and does not use
    with egress.analysis(asked := egress.name(project), allow_all_hosts=True), node_preparation.analysis():
        record = premap.write(target, runner=container_runner.runner(target))
        read = time.monotonic()
        starts = {one["declared_in"]: one for one in record.get("starts", ())}
        chosen = {one["declared_in"] for one in app.chosen(record).values()}
        # The file that declares a program, with the name of the program after `#` where the file declares more than one.
        titles = {key: case["title"] for key in starts for file, case in CASES[name].items()
                  if key == file or key.startswith(file + "#")}
        windows = [starts[key] for key in titles if starts[key].get("surface") == "desktop"]
        seen = app.observe(project, app.plan({**record, "starts": windows}, project=project), tmp_path / "runs")
        hosts = sorted({row["host"] for row in egress.answered(asked) if row["answer"] == "once"})
    keys = ("root", "declared_in", "state", "seconds", "exit", "window", "read", "controls", "versions")
    print("EVIDENCE", json.dumps({
        "case": name, "run": os.environ.get("GITHUB_RUN_ID"), "commit": os.environ.get("GITHUB_SHA"),
        "starts": {key: [one["argv"], one.get("surface"), key in chosen] for key, one in starts.items()},
        "run_state": [seen.get(key) for key in ("state", "cause", "remedy")],
        "apps": [{key: one[key] for key in keys if key in one} for one in seen["apps"]],
        "gaps": [{key: gap[key] for key in ("kind", "path", "detail") if key in gap} for gap in [*record["gaps"], *seen["gaps"]]],
        "logs": {log.name: log.read_text(encoding="utf-8", errors="replace")[-600:]
                 for log in sorted((tmp_path / "runs").rglob("app-*.log"))},
        "minutes": [round((read - began) / 60), round((time.monotonic() - read) / 60)],
        "hosts_once": hosts}, ensure_ascii=False, default=str), flush=True)
    assert len(windows) == len(CASES[name]), "Daodan knows no start with a window for a program of the case"
    seen_titles = {one["declared_in"]: (one["state"], (one.get("window") or {}).get("title") or "") for one in seen["apps"]}
    assert {key: (state, bool(re.fullmatch(titles[key], title))) for key, (state, title) in seen_titles.items()} == {
        key: ("ready", True) for key in titles}, seen_titles
