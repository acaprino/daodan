"""The window of a program in every language whose build tool or desktop entry states one, opened by Daodan in its own Kiri.

    DAODAN_WINDOWS_SMOKE=1 python -B -m pytest -q -s -p no:cacheprovider tests/test_desktop_languages.py -k real_window

`tests/fixtures/desktop-languages` holds one small invented shop per tool: its programs with a window, and one with none. The rule,
written before the run (docs/adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md): each window
shows on the private screen, with its title, and the other program stays off the `desktop` surface. Every run prints `EVIDENCE` and
one JSON line, with what the window's reader read.

`qt`, `gtk`, `meson-python` and `meson-gjs` read what only their build tool's installation puts in place (a title, a GSettings
schema), so a window there also says that Daodan installed the program before it started it.

**Example.** `go/till` opens a Fyne window «Till» and `go/api` is a server. Daodan compiles and starts the first and sees «Till».
"""
import json
import os
from pathlib import Path
import shutil

import pytest

from daodan.core import container_runner, egress, premap, snapshot
from daodan.core.dynamic import app

SHOPS = Path(__file__).parent / "fixtures/desktop-languages"
WINDOWS = {  # the title of each program with a window, by the file that declares its start, then those with none
    "go": ({"till/go.mod#example.com/till": "Till", "counter/go.mod#example.com/counter": "Counter"},
           {"api/go.mod#example.com/api"}),
    "dotnet": ({"Till/Till.csproj": "Till"}, {"Api/Api.csproj"}),
    # one project with a head for Windows and one for Uno's own platform, `desktop`: the second opens on Linux
    "uno": ({"Till/Till.csproj": "Till"}, set()),
    # GTK 4 through GirCore, an `Exe` whose packages bring no library: Daodan installs the ones NuGet's list names
    "gircore": ({"Till/Till.csproj": "Till"}, set()),
    # egui, which names winit nowhere in the program: only Cargo's resolved graph does
    "cargo": ({"src/bin/till.rs": "Till"}, {"src/bin/stock-sync.rs"}),
    "gradle": ({"till/build.gradle.kts#plugins.org.jetbrains.compose": "Till",
                "counter/build.gradle.kts#plugins.application": "Counter"}, {"api/build.gradle.kts#plugins.application"}),
    "maven": ({"till/pom.xml#build.plugins.javafx-maven-plugin": "Till"}, {"api/pom.xml#build.plugins.exec-maven-plugin"}),
    "entry": ({"CMakeLists.txt#shop-till": "Till"}, {"CMakeLists.txt#stock-top"}),
    # their toolkits are not in Daodan's image: the configure asks for them, and Daodan installs Ubuntu's packages
    "qt": ({"CMakeLists.txt#shop-till": "Till"}, {"CMakeLists.txt#stock-top"}),
    "gtk": ({"meson.build#shop-till": "Till"}, {"meson.build#stock-top"}),
    # GNOME programs that are no target of their build: Meson installs the script, and a desktop entry opens it. `stock-top`,
    # which none opens, is installed beside it and is no start
    "meson-python": ({"meson.build#shop-till": "Till"}, set()),
    "meson-gjs": ({"meson.build#shop-till": "Till"}, set()),
}


@pytest.mark.skipif(os.environ.get("DAODAN_WINDOWS_SMOKE") != "1", reason="set DAODAN_WINDOWS_SMOKE=1 to run a real container")
@pytest.mark.parametrize("name", WINDOWS)
def test_a_real_window_opens_for_the_programs_whose_tool_states_one(tmp_path, name):
    titles, others = WINDOWS[name]
    project, target = shutil.copytree(SHOPS / name, tmp_path / "shop"), tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, target)
    with egress.analysis(asked := egress.name(project), allow_all_hosts=True):
        record = premap.write(target, runner=container_runner.runner(target))
        starts = {one["declared_in"]: one for one in record.get("starts", ())}
        windows = [one for one in starts.values() if one.get("surface") == "desktop"]
        seen = app.observe(project, app.plan({**record, "starts": windows}, project=project), tmp_path / "runs")
        hosts = sorted({row["host"] for row in egress.answered(asked) if row["answer"] == "once"})
    keys = ("root", "declared_in", "state", "seconds", "window", "read", "controls")
    rows = {one["declared_in"]: {key: one[key] for key in keys if key in one} for one in seen["apps"]}
    print("EVIDENCE", json.dumps({
        "case": name, "run": os.environ.get("GITHUB_RUN_ID"), "commit": os.environ.get("GITHUB_SHA"),
        "starts": {key: [one["argv"], one.get("surface"), one.get("surface_declared_in")] for key, one in starts.items()},
        "apps": list(rows.values()), "gaps": [{key: gap[key] for key in ("kind", "path", "detail") if key in gap}
                                             for gap in [*record["gaps"], *seen["gaps"]]],
        "toolchains": seen.get("toolchains"), "hosts_once": hosts}, ensure_ascii=False, default=str), flush=True)
    assert {one["declared_in"] for one in windows} == set(titles) and others <= set(starts)
    assert {key: (row["state"], (row.get("window") or {}).get("title")) for key, row in rows.items()} == {
        key: ("ready", title) for key, title in titles.items()}
