"""Puts the measure of `layout.cjs` into a copy of the product's explorer, for the trial of `layout.md` only.

    python -B benchmarks/ui-flows-auth/layout_driver.py <folder>

writes the copy, `layout.cjs` and the drivers the explorer needs into <folder>. The product's files stay as they are. A
place that is no longer in the explorer stops the trial: it never runs without the measure.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DYNAMIC = HERE.parents[1] / "daodan/core/dynamic"
BESIDE = ("app.cjs", "login_wall.cjs", "webkit.cjs")
CHECKED = "check: process.env.DAODAN_LAYOUT_CHECK !== '0'"

# (what the explorer says, what is written in its place), each found exactly once.
PLACES = (
    ("const app = require('./app.cjs');\n",
     "const app = require('./app.cjs');\nconst layout = require('./layout.cjs');\n"),
    # what moves by itself on this page, read before its first press
    ("      main.count(record);\n      await main.close();\n      // A worklist:",
     "      const watching = Date.now();\n"
     "      const moving = main.page.getByRef ? await layout.restless(main.page, controls).catch(() => new Set()) : new Set();\n"
     "      record.layout_ms = Date.now() - watching;\n"
     "      main.count(record);\n      await main.close();\n      // A worklist:"),
    # the whole of a press, with the page loaded again for it: `press_ms`, and `gesture_ms` for the gesture alone
    ("          await tab.load(url);\n          const { page, cdp, state } = tab;\n",
     "          const pressing = Date.now(), cost = {};\n"
     "          await tab.load(url);\n          const { page, cdp, state } = tab;\n"),
    ("          const { landed, there } = await measure(entry, url, async () => {\n",
     "          const gesture = Date.now();\n"
     f"          const placed = await layout.hold(page, before, now, {{ controlsOf, moving, cost, {CHECKED} }})\n"
     "            .catch(error => { entry.layout = { failed: hide(error.message).slice(0, 200) }; return null; });\n"
     "          const { landed, there } = await measure(entry, url, async () => {\n"),
    ("          if (form.passwordSubmit) {\n",
     "          if (placed) {\n"
     "            try { const found = await placed(); if (found) entry.layout = found; }\n"
     "            catch (error) { entry.layout = { failed: hide(error.message).slice(0, 200) }; }\n"
     "          }\n"
     "          const own = (cost.ms || 0) + (cost.check || 0);\n"
     "          Object.assign(entry, { layout_ms: cost.ms || 0, press_ms: Date.now() - pressing - own, gesture_ms: Date.now() - gesture - own });\n"
     "          if (form.passwordSubmit) {\n"),
)


def instrumented(explorer: str) -> str:
    for old, new in PLACES:
        if explorer.count(old) != 1:
            raise SystemExit(f"the explorer has changed, {explorer.count(old)} places for: {old.strip()[:80]}")
        explorer = explorer.replace(old, new)
    return explorer


def write(folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    for name in BESIDE:
        shutil.copyfile(DYNAMIC / name, folder / name)
    shutil.copyfile(HERE / "layout.cjs", folder / "layout.cjs")
    copy = folder / "explore.cjs"
    copy.write_text(instrumented((DYNAMIC / "explore.cjs").read_text(encoding="utf-8")), encoding="utf-8")
    return copy


def use(folder: Path) -> None:
    """Makes step 7 of this process explore with the copy: the harness of the projects, in its sandbox only."""
    from daodan.core.dynamic import app
    copy = write(folder)
    app.DRIVERS = (*(copy if path == app.EXPLORER else path for path in app.DRIVERS), folder / "layout.cjs")
    app.EXPLORER = copy


if __name__ == "__main__":
    print(write(Path(sys.argv[1])))
