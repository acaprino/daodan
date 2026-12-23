"""Puts the measure of `layout.cjs` into a copy of the product's explorer, for the trial of `layout.md` only.

    python -B benchmarks/ui-flows-auth/layout_driver.py <folder> [<one of BROKEN>]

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
    # the explorer hides the query of an address: pages that differ by it are told apart by a digest, never by its text
    ("    const record = { url: reported(url), controls: [], errors: [] };\n",
     "    const record = { url: reported(url), controls: [], errors: [] };\n"
     "    record.layout_page = require('node:crypto').createHash('sha256').update(new URL(url).pathname + new URL(url).search)"
     ".digest('hex').slice(0, 12);\n"),
    # what moves by itself on this page, read before its first press
    ("      main.count(record);\n      await main.close();\n      // A worklist:",
     "      const watching = Date.now();\n"
     "      const moving = main.page.getByRef ? await layout.restless(main.page, controls).catch(() => new Set()) : new Set();\n"
     "      record.layout_ms = Date.now() - watching;\n"
     "      main.count(record);\n      await main.close();\n      // A worklist:"),
    # the whole of a press, with the page loaded again for it: `press_ms`, and `gesture_ms` for the gesture alone
    ("        let loaded = false;\n        try {\n          loaded = true;\n          await tab.load(url);\n",
     "        let loaded = false, placed = null, gesture = 0;\n        const pressing = Date.now(), cost = {}, own = () => (cost.ms || 0) + (cost.check || 0);\n"
     "        try {\n          loaded = true;\n          await tab.load(url);\n"),
    ("          const { landed, there } = await measure(entry, url, async () => {\n",
     "          const { landed, there } = await measure(entry, url, async () => {\n"
     "            gesture = Date.now();\n"
     f"            placed = await layout.hold(page, before, now, {{ controlsOf, moving, cost, {CHECKED} }})\n"
     "              .catch(error => { entry.layout = { failed: hide(error.message).slice(0, 200) }; return null; });\n"),
    ("          if (form.passwordSubmit) {\n",
     "          if (placed) {\n"
     "            try { const found = await placed(); if (found) entry.layout = found; }\n"
     "            catch (error) { entry.layout = { failed: hide(error.message).slice(0, 200) }; }\n"
     "          }\n"
     "          entry.gesture_ms = Date.now() - gesture - own();\n"
     "          if (form.passwordSubmit) {\n"),
    # a press that failed after the measure has spent its time too
    ("        } finally { if (loaded) tab.count(entry); }\n",
     "        } finally {\n"
     "          if (gesture) Object.assign(entry, { layout_ms: cost.ms || 0, press_ms: Date.now() - pressing - own() });\n"
     "          if (loaded) tab.count(entry);\n"
     "          if (placed) await placed.refusals().catch(() => {});\n"
     "        }\n"),
)

# The measure broken on purpose, one line for each thing it takes care of: `layout_cases.cjs` must say WRONG on every one.
BROKEN = {
    "front": ("return { ...found, front: false, under: describe(top) };", "return { ...found, front: true };"),
    "label": (" || line.some(node => node.localName === 'label' && node.control === element)", ""),
    "shadow": ("for (let inner; top?.shadowRoot", "for (let inner; false && top?.shadowRoot"),
    "frames": ("page.frames().length === 1 || await handle.ownerFrame() === page.mainFrame() ? handle : null", "handle"),
    "document": ("if (await bornOf(page) !== born) return null;", ""),
    "identity": ("if (free) left.set(alike(control), free - 1);\n    return free > 0;", "return false;"),
    "held": ("!!element && !held.includes(element)", "!!element"),
    "scroll": ("Math.abs(value + scrolled[axis]) < 1", "Math.abs(value) < 1"),
    "restless": ("|| moving.has(keyOf(control))", ""),
    "waited": ("moving.has(keyOf(control)) ? [i] : []", "[]"),
    "settle": ("if (said(now) === said(next) && !running()) return", "return"),
    "running": (" && !running()", ""),
}


def swapped(text: str, old: str, new: str, where: str) -> str:
    if text.count(old) != 1:
        raise SystemExit(f"{where} has changed, {text.count(old)} places for: {old.strip()[:80]}")
    return text.replace(old, new)


def instrumented(explorer: str) -> str:
    for old, new in PLACES:
        explorer = swapped(explorer, old, new, "the explorer")
    return explorer


def write(folder: Path, broken: str = "") -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    for name in BESIDE:
        shutil.copyfile(DYNAMIC / name, folder / name)
    measure = (HERE / "layout.cjs").read_text(encoding="utf-8")
    (folder / "layout.cjs").write_text(swapped(measure, *BROKEN[broken], "the measure") if broken else measure, encoding="utf-8")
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
    print(write(Path(sys.argv[1]), *sys.argv[2:3]))
