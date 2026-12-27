"""UI surface planning, `no_ui` Chromium gating, and browser exploration in the container.

Delegates the generic container process lifecycle (`builds`, `starts`, restores, BuildKit images,
`app.cjs`, and outcome parsing) to `daodan.core.dynamic.runner` and adds:
- UI surface resolution and `no_ui` gating from cached `ui.json` (`daodan.core.ui_context`)
- Playwright/Chromium headless exploration (`explore.cjs`, `login_wall.cjs`, `webkit.cjs`)
- server/client interval call joining (`_join_control_calls`) and observed-controls caching (`record`, `explore`).
- the calls a Python desktop app makes until its window shows (`_window_recorded`): `app.cjs` marks them once, in
  `startup-<n>.json`, and `observe` gives them as `sites`, by folder, which the dynamic step joins on the graph as the
  tests' are; each start's replace only those the same start gave, kept per snapshot (`startup`).

CPU and memory: every build and start of a run, a Python window under the recorder too, has the run's limits
(`runner.shape`, the person's `container.shape`, given to the container by `runner.run_processes`); the recorder
(`python_record.py`) sizes no pool and needs no parameter, it keeps only the calls it sees. A start killed for
memory is the gap `memory_limit_reached` (`runner.memory_gap`), with the limit, in place of its own.

When `ui.json` has `state == "ran"` with at least one valid UI target, folders without a UI target (and without an
explicit user-stated surface) are classified `no_ui`: browser exploration skips them and Playwright/Chromium is never
installed or carried in when no planned process needs browser exploration. While `ui.json` is in `state == "stub"`,
missing, or `state == "ran"` with zero valid targets (`DR-D23`), no folder is classified `no_ui` (and an empty `ran`
answer records a `ui_no_targets` gap).
"""
from __future__ import annotations

import hashlib
import json
import posixpath
import shlex
import sqlite3
from pathlib import Path

from daodan.core.analysis_services import AppResult, Observer, control_observers
from daodan.core import dynamic, preparation
from daodan.core.dynamic import javascript
from daodan.core.dynamic import python as python_tests
from daodan.core.dynamic import module_runtime, passive_run, recipe, runner, zap
from daodan.core.preparation import node_runtime
from daodan.core.indexers import typescript
from daodan.core.paths import inside

# The recorder used by the desktop driver for window startup.
STARTUP_OBSERVER: Observer = python_tests

# Re-exported generic container runner constants and helpers (backward-compatible surface).
DRIVER = runner.DRIVER
IN, T = runner.IN, runner.T
OUT = runner.OUT
PY_SITE = runner.PY_SITE
READY = runner.READY
BUILD = runner.BUILD
TOOLCHAINS = runner.TOOLCHAINS
NODE_PROGRAMS = runner.NODE_PROGRAMS
COREPACK = runner.COREPACK
MISE = runner.MISE
JVM = runner.JVM
FAMILIES = runner.FAMILIES
COMPILE = runner.COMPILE

family = runner.family
_unprepared = runner.unprepared
_jvm = runner.jvm_build
_stated = runner.stated_toolchains
_command = runner.command_text
_crates = runner.crates_root
_chains = runner.chains
_folder = runner.folder
_managers = runner.managers
_packaged = runner.packaged
_restored = runner.restored
_major = runner.jdk_major
_jvm_prepared = runner.jvm_prepared
_jvm_started = runner.jvm_started
_text = runner.read_text
_marks = runner.marks
_tail = runner.tail
_image_service = runner.image_service
_merge_services = runner.merge_services

# Browser exploration constants.
EXPLORER = Path(__file__).with_name("explore.cjs").resolve()
LOGIN_WALL = Path(__file__).with_name("login_wall.cjs").resolve()
WEBKIT = Path(__file__).with_name("webkit.cjs").resolve()
DRIVERS = (DRIVER, EXPLORER, LOGIN_WALL, WEBKIT)
PLAYWRIGHT = "1.64.1"
CHROME = "156.0.8078.4"
BROWSER = (
    f"https://cdn.playwright.dev/builds/cft/{CHROME}/linux64/chrome-headless-shell-linux64.zip",
    "c3e50596aef52c58f8fda3c6b3411c33d34c88b177b3ed1c2243359fd3b8ba20",
    "chrome-headless-shell-linux64.zip",
)
BROWSERS = f"{T}/ms-playwright"
SHELL = f"{BROWSERS}/chromium_headless_shell-1248"
EXPLORE = 900
ACTIVE = ("web", "webview", "desktop")
# Run only where a start or the UI detector states it: a toolkit among a module's technologies says that its files use
# it (an import too, `stack_recognition.imports`), not that the module's start opens a window. A start whose program
# reaches the toolkit's import (`script_discovery.launchers`, its `reaches`) states it, below the UI detector's targets
# for its folder (`stated`).
STATED = ("desktop",)
WEB = "web"
DEFERRED = "ui_execution_deferred"
# A native window that opened and of which no control was pressed (its toolkit gave none, or no recorder ran), or
# whose presses stopped when one ended the app (`app.cjs`, `pressWindow`).
WINDOW_GAP = "window_not_explored"
WINDOW_PRESS = 300  # seconds a window's presses may add to its driver: above `WINDOW_LIMITS.seconds` of `app.cjs`
# What a window reader says of a start's windows (`window_reader.py`, or `window_tk.py` with `by`, through `app.cjs`:
# `window-<n>.json`). The project's processes share the output folder, so the file is checked before use
# (`runner.checked_json`). maxLength gives headroom above the readers' `LETTERS` (120) so Kiri's `[redacted]`
# substitutions cannot invalidate the file; a path is the bus's child indexes, or Tk's application, widget and index.
# `complete` false is a reading that left something unread (`cut`, `unread` branches, a control past the readers'
# `CONTROLS`): what is not among its controls is then not known to be absent. `states` are the bus's alone.
WINDOW_READING = {
    "type": "object", "required": ["apps", "nodes", "controls"],
    "properties": {
        "apps": {"type": "integer", "minimum": 0}, "nodes": {"type": "integer", "minimum": 0},
        "cut": {"type": "boolean"}, "by": {"enum": ["tk"]}, "tk_failed": {"type": "string", "maxLength": 2048},
        "unread": {"type": "integer", "minimum": 0}, "complete": {"type": "boolean"},
        "controls": {"type": "array", "maxItems": 300, "items": {
            "type": "object", "required": ["role", "name", "actions"],
            "properties": {"role": {"type": "string", "maxLength": 256}, "name": {"type": "string", "maxLength": 256},
                           "actions": {"type": "array", "items": {"type": "string", "maxLength": 256}},
                           "states": {"type": "object", "properties": {
                               "enabled": {"type": "string", "maxLength": 256},
                               "showing": {"type": "string", "maxLength": 256}}},
                           "path": {"type": "array", "items": {"type": ["integer", "string"], "maxLength": 2048}}}}},
    },
}
WINDOW_FAILED = {
    "type": "object", "required": ["failed"],
    "properties": {"failed": {"type": "string", "maxLength": 4096}},
}
UNRECORDED = "call_tree_not_recorded"  # a recorder that did not answer (`explore.cjs`, `app.cjs`)
FRONTIERS_GAP = "frontiers_not_observed"  # non-HTTP runtime frontiers are not auto-instrumented (`benchmarks/frontiers/README.md`)
UI_NO_TARGETS_GAP = "ui_no_targets"  # `ui.json` ran with zero valid targets: decides nothing (DR-D23)
REMEDY = (
    "where the project also starts the folder on web or webview, set that command for the folder in the app: it "
    "runs instead"
)
STATED_REMEDY = (
    "choose for the folder a start that states the surface (one the project declares for it, or one the assistant "
    "proposes): it runs there"
)


def _not_run(on: str) -> str:
    """Why nothing runs on the surface `on`, one not in `ACTIVE`: what a gap says after its name."""
    return ("which is for Windows alone, and Daodan's container is Linux" if on == "windows" else
            "which the exploration does not run yet")


def _ui_empty(ui_record: dict | None) -> bool:
    """Whether `ui.json` ran without reporting any valid UI target (DR-D23: decides nothing, leaves a gap)."""
    return (
        isinstance(ui_record, dict)
        and ui_record.get("state") == "ran"
        and not any(isinstance(t, dict) and t.get("surface") for t in ui_record.get("targets") or ())
    )


def ui_targets_by_root(ui_record: dict | None) -> dict[str, list[dict]] | None:
    """Group `ui.json` targets by normalized root when `state == 'ran'` with at least one valid target,
    else None (stub, missing, or empty answer per DR-D23)."""
    if not isinstance(ui_record, dict) or ui_record.get("state") != "ran":
        return None
    grouped: dict[str, list[dict]] = {}
    for target in ui_record.get("targets") or ():
        if isinstance(target, dict) and target.get("surface"):
            root = posixpath.normpath(str(target.get("root") or "."))
            grouped.setdefault(root, []).append(target)
    return grouped or None


def ui_roots(ui_record: dict | None) -> set[str] | None:
    """Set of normalized UI folders when `ui.json` has `state == 'ran'` with at least one valid target, else None."""
    grouped = ui_targets_by_root(ui_record)
    return None if grouped is None else set(grouped)


def chosen(record: dict) -> dict[str, dict]:
    """The start that runs in each folder of `record['starts']` where the person chose none, by the rule of the App's
    preselection (`dynamic._defaults`)."""
    from daodan.core.dynamic import _defaults, slot
    return {one["root"]: one for one in _defaults((slot(one)[0], one) for one in record.get("starts") or ()).values()}


def build_of(record: dict, start: dict, root: str) -> dict | None:
    """The build a `start` that needs one (`needs_build`) runs first, unless it is a proposal that names its own
    (`built_by`): among `record['builds']` of the folder `root` the first by `dynamic.rank`, never `proposto`, and where
    two tools build in that folder, that of the start's own. A build that the project declares with a start (.NET's: one
    file has both) is of that start alone, and of a proposal with its words (`commands._proposed`)."""
    from daodan.core.commands import GRADES
    from daodan.core.dynamic import PRECEDENCE, rank
    there = [one for one in record.get("starts") or () if one["root"] == root]
    own = {one.get("declared_in") for one in (start, *there) if one.get("argv") == start.get("argv")}
    others = {one.get("declared_in") for one in there} - own
    return min((entry for entry in record.get("builds") or ()
                if entry["root"] == root and entry.get("grade") != GRADES["assistant"]
                and (rank(entry) < len(PRECEDENCE) or entry.get("declared_in") not in others)),
               key=lambda entry: (rank(entry), entry.get("runner") != start.get("runner"),
                                  entry.get("declared_in") not in own), default=None)


def _picked(record: dict, picked: list[dict]) -> dict[str, dict]:
    """The `starts` entry of each folder whose alternative (`dynamic.offered`) is among `picked`."""
    from daodan.core.dynamic import _same, slot, source
    found: dict[str, dict] = {}
    by_folder: dict[str, list[dict]] = {}
    for one in picked:
        by_folder.setdefault(one["root"], []).append(one)
    for entry in record.get("starts", []):
        named = {
            "kind": "starts",
            "root": slot(entry)[0],
            "source": source(entry),
            "declared_in": entry.get("declared_in"),
            "grade": entry.get("grade"),
            "argv": entry.get("argv"),
            **({"proposed_by": entry["proposed_by"]} if "proposed_by" in entry else {}),
        }
        if any(_same(one, named) for one in by_folder.get(named["root"], ())):
            found.setdefault(entry["root"], entry)
    return found


def _surfaces() -> dict[str, list[str]]:
    from daodan.core import service_registry
    return service_registry.surfaces()


def surfaces(units: list[dict], ui_record: dict | None = None, *, shown: bool = False) -> dict[str, list[str]]:
    """Surfaces per module folder (`unit_root`), active ones first; overlays `ui.json` targets when `state == 'ran'`.
    They decide where a start that states no surface runs (`surface`), so a module's technologies give none of
    `STATED`: only the UI detector's targets do. `shown` keeps them, for who asks what a module shows."""
    known = _surfaces() if units else {}
    held: dict[str, list[str]] = {}
    for unit in units:
        found = {one for ident in unit.get("technologies") or () for one in known.get(ident, ())
                 if shown or one not in STATED}
        held.setdefault(unit_root(unit), sorted(found, key=lambda one: ((*ACTIVE, one).index(one), one)))
    if (by_root := ui_targets_by_root(ui_record)) is not None:
        for root, targets in by_root.items():
            found = {str(t["surface"]) for t in targets if t.get("surface")}
            if found:
                held[root] = sorted(found, key=lambda one: ((*ACTIVE, one).index(one), one))
    return held


def stated(entry: dict, ui_by_root: dict | None) -> str | None:
    """The surface `entry` states: one a file or a person writes; one its program reaches (`reaches`,
    `script_discovery.launchers`) only where `ui.json` did not run or gives that surface to its folder."""
    on = entry.get("surface")
    if on and entry.get("reaches") and ui_by_root is not None:
        targets = ui_by_root.get(posixpath.normpath(entry.get("root") or "."), ())
        return on if any(target.get("surface") == on for target in targets) else None
    return on


def surface(entry: dict, held: dict[str, list[str]]) -> str:
    """The surface a start runs on: its stated surface, else its module's first surface, else `web`."""
    found = held.get(posixpath.normpath(entry.get("root") or "."))
    return entry.get("surface") or (found[0] if found else WEB)


def unit_root(unit: dict) -> str:
    """The normalized folder of a module of the stack record (`technologies.derive`), `.` for project root."""
    return posixpath.normpath((unit.get("paths") or ["."])[0])


def _deferred(units: list[dict], started: set[str], named: set[tuple[str, str]]) -> list[dict]:
    """Deferred-surface gaps for technologies in `units` whose surface is not in `ACTIVE`, or is one of `STATED` that
    no start of the folder states. `named` holds each `(folder, surface)` the gap of a start already names."""
    known = _surfaces() if units else {}
    gaps = []
    for unit in units:
        root = unit_root(unit)
        if root in started:
            continue
        for ident in unit.get("technologies") or ():
            for surf in known.get(ident, ()):
                if surf in ACTIVE and surf not in STATED or (root, surf) in named:
                    continue
                site = (unit.get("technology_evidence") or {}).get(ident) or {}
                where = f"in {site['path']}" if site.get("path") else "in its files"
                declares = f"the module {unit.get('name') or root} declares {ident} {where}"
                gaps.append({
                    "kind": f"{DEFERRED}:{surf}", "root": root, "module": unit.get("id"),
                    "technology": ident, **{key: site[key] for key in ("path", "line") if site.get(key)},
                    "detail": (
                        f"{declares}, and no start of the folder states the {surf} surface: its {surf} interface "
                        "is not started"
                    ) if surf in ACTIVE else (
                        f"{declares}, on the {surf} surface, {_not_run(surf)}: its {surf} interface is not explored"
                    ),
                    "remedy": STATED_REMEDY if surf in ACTIVE else REMEDY,
                })
    return gaps


def _declared_deferred(record: dict, units: list[dict], left_out: set[str]) -> list[dict]:
    """Deferred-surface gaps for declared platform targets (`record['targets']`, e.g. Tauri mobile)."""
    by_root = {unit_root(unit): unit for unit in units}
    gaps = []
    for target in record.get("targets") or ():
        on = target.get("surface")
        root = posixpath.normpath(target.get("root") or ".")
        if not on or on in ACTIVE or root in left_out:
            continue
        unit = by_root.get(root) or {}
        ident = target.get("technology") or "tauri"
        path = target.get("declared_in")
        where = f"in {path}" if path else "in its files"
        gaps.append({
            "kind": f"{DEFERRED}:{on}", "root": root,
            **({"module": unit["id"]} if unit.get("id") else {}),
            "technology": ident, **({"path": path} if path else {}),
            "detail": (
                f"the module {unit.get('name') or root} declares {ident} {where}, on the "
                f"{on} surface, {_not_run(on)}: its {on} interface is not explored"
            ),
            "remedy": REMEDY,
        })
    return gaps


def _ui_deferred(
    ui_by_root: dict[str, list[dict]] | None,
    quiet: set[str],
    existing_gaps: list[dict],
) -> list[dict]:
    """Deferred-surface gaps for non-active UI targets reported by `daodan.ui` (`state == 'ran'`)."""
    if ui_by_root is None:
        return []
    seen = {(g.get("kind"), posixpath.normpath(str(g.get("root") or "."))) for g in existing_gaps}
    gaps = []
    for root, targets in sorted(ui_by_root.items()):
        if root in quiet:
            continue
        for target in targets:
            on = target.get("surface")
            if not on or on in ACTIVE:
                continue
            kind = f"{DEFERRED}:{on}"
            if (kind, root) in seen:
                continue
            seen.add((kind, root))
            ident = target.get("technology") or "ui"
            gaps.append({
                "kind": kind, "root": root, "technology": ident,
                "detail": (
                    f"{root} declares {ident} on the {on} surface, {_not_run(on)}: its {on} interface is not explored"
                ),
                "remedy": REMEDY,
            })
    return gaps


def _pages(rows: list[dict], root: str) -> list[str]:
    """Static page routes declared under `root`, excluding parameterized patterns."""
    return sorted({
        row["path"] for row in rows
        if row.get("page") and isinstance(row.get("schema"), str) and "{}" not in row["schema"]
        and inside(row["site"], root)
    })


def _manifest(entry: dict) -> str:
    return entry["declared_in"].partition("#")[0]


def _attach_docker_stages(planned_entry: dict, record: dict) -> None:
    if planned_entry["family"] != "image":
        return
    from daodan.core.dynamic import compose_build

    image = compose_build(planned_entry["image"], record)
    if image.get("services"):
        image = {**image, "services": [
            {**svc, "build": compose_build(svc["build"], record)} if isinstance(svc.get("build"), dict) else svc
            for svc in image["services"]]}
    planned_entry["image"] = image
    if planned_entry["image"].get("stages"):
        return
    df = planned_entry["image"].get("dockerfile")
    ctx = planned_entry["image"].get("context") or "."
    match = next(
        (b for b in record.get("docker_builds") or ()
         if b.get("dockerfile") == df and (b.get("context") or ".") == ctx),
        None,
    )
    if match and match.get("stages"):
        planned_entry["image"] = {
            **planned_entry["image"],
            "stages": [
                {
                    "name": st.get("name") or "",
                    "commands": [
                        {"line": c.get("line"), "original": c.get("original") or ""}
                        for c in st.get("commands") or () if isinstance(c.get("line"), int)
                    ],
                }
                for st in match["stages"]
            ],
        }


def plan(
    record: dict,
    explore: bool = False,
    seeds: tuple[str, ...] = (),
    pages: list[dict] = (),
    units: list[dict] = (),
    picked: list[dict] | None = None,
    project: Path | str | None = None,
    choices: list[dict] | None = None,
    ui_record: dict | None = None,
    verify: bool = False,
    checks: list[dict] | None = None,
    needs: recipe.Needs | None = None,
) -> dict:
    """Plan container process starts and optional browser exploration from `record`, `units`, and optional `ui_record`.

    When `ui_record` has `state == 'ran'` with at least one valid target, folders without a UI target (and without an
    explicit start surface) are treated as `no_ui`: skipped when `explore=True` (never triggering Chromium/Playwright),
    or planned with `explore=False, surface=None, ui_status='no_ui'` when `explore=False`. An empty `ran` answer
    decides nothing and records a `ui_no_targets` gap (`DR-D23`).
    """
    from daodan.core import premap
    from daodan.core.commands import GRADES
    from daodan.core.dynamic import deployment, given_port, passive_requested

    preselected = chosen(record)
    starts = preselected if picked is None else _picked(record, picked)
    toolchains = [item for item in record.get("toolchains", []) if item.get("tool") in TOOLCHAINS]
    ui_by_root = ui_targets_by_root(ui_record)
    held = surfaces(units, ui_record=ui_record)
    unit_services: dict[str, list[str]] = {}
    for unit in units:
        if svcs := unit.get("services"):
            u_root = unit_root(unit)
            unit_services[u_root] = sorted({*unit_services.get(u_root, ()), *svcs})

    apps: list[dict] = []
    gaps: list[dict] = []
    if _ui_empty(ui_record):
        gaps.append({
            "kind": UI_NO_TARGETS_GAP,
            "detail": (
                "The UI detection model ran and returned no valid UI target; Daodan did not classify any folder "
                "as no_ui and kept the planned starts as declared."
            ),
        })
    no_ui_roots: list[str] = []
    has_passive_request = False
    zap_supported = zap.platform()
    for root, entry in sorted(starts.items()):
        norm_root = posixpath.normpath(root or ".")
        own = stated(entry, ui_by_root)
        is_no_ui = ui_by_root is not None and norm_root not in ui_by_root and not own
        if is_no_ui:
            no_ui_roots.append(norm_root)
            if explore and not verify:
                continue
        on = None if is_no_ui else surface({**entry, "surface": own}, held)
        requested = explore and not is_no_ui and picked is not None and passive_requested(entry, choices)
        # Every web app's visit runs after the execution in a browser phase of its own behind ZAP (`passive_run`), on
        # Daodan's Kiri on Linux (`zap.supported`): an image app is a pod service, a process app is served once more
        # in the pod by the execution's own script (owner's decision 2026-12-13: every app).
        isolated = requested and on == WEB and not entry.get("pilot") and zap_supported
        if requested and not isolated:
            unsupported = on != WEB or bool(entry.get("pilot"))
            gaps.append({"kind": "passive_scan_not_piloted" if unsupported else "passive_scan_not_started",
                         "root": norm_root, "path": entry["declared_in"],
                         "detail": ("ZAP requires a web browser pilot" if unsupported else
                                    "ZAP's isolated path needs Daodan's Kiri on Linux")})
        # a proposal runs only where the person chose it, and then with the build it names (`module_commands.merged`),
        # whatever that build's grade: choosing the start chose the pair
        named = entry.get("built_by") if entry["needs_build"] and entry.get("grade") == GRADES["assistant"] else None
        build = next((one for one in record.get("builds") or () if one.get("declared_in") == named
                      and posixpath.normpath(one.get("root") or ".") == norm_root), None) if named else (
            build_of(record, entry, root) if entry["needs_build"] else None)
        unprepared = [
            (one, why) for one in ({**entry, "surface": on}, build) if one
            for why in [_unprepared(one, node_runtime.toolchains_at(toolchains, norm_root), family(one, record))] if why
        ]
        if not is_no_ui and on not in ACTIVE:
            if own:
                gaps.append({
                    "kind": f"{DEFERRED}:{on}", "root": root, "path": entry["declared_in"],
                    "detail": (
                        f"{entry['declared_in']} starts {root} on the {on} surface, {_not_run(on)}: the app is not "
                        "started"
                    ),
                    "remedy": REMEDY,
                })
        elif unprepared:
            gaps += [{
                "kind": "start_runner_not_supported", "path": one["declared_in"], "runner": one["runner"],
                "detail": f"{one['declared_in']} runs with {one['runner']}: {why}: the app is not started",
            } for one, why in unprepared]
        elif named and build is None:
            gaps.append({"kind": "build_command_missing", "path": entry["declared_in"],
                         "detail": f"{entry['declared_in']} runs after the build {named}, which the record does not "
                                   "hold: the app is not started"})
        elif entry["needs_build"] and build is None:
            gaps.extend(
                {key: value for key, value in gap.items() if key != "source"}
                for gap in record.get("gaps", [])
                if gap.get("kind") == "build_command_missing" and gap.get("path") == _manifest(entry)
            )
        else:
            kind = family(entry, record)
            ui_fields = (
                {"ui_status": "no_ui", "explore": False} if is_no_ui else
                ({"ui_status": "app_ui", "explore": bool(explore)} if ui_by_root is not None else {})
            )
            # the port the person gave wins: the only one an image that declares none can have before it is built
            port = given_port(entry, choices)
            deployed = None if port else deployment.port(record, entry)
            planned_entry = {
                **entry, **({"port": port} if port else {}),
                **({"port": deployed[0], "port_declared_in": deployed[1]} if deployed else {}),
                "surface": on, "family": kind, **({"build": build} if build else {}),
                # A web probe is the default even for an unknown CLI. Only an actual web target requires HTTP.
                **({("requires_http" if own or held.get(norm_root) else "surface_defaulted"): True} if on == WEB else {}),
                "seeds": _pages(pages, root),
                **({"services": unit_services[norm_root]} if norm_root in unit_services else {}),
                **({"jvm": _jvm(record, root, kind)} if kind in JVM.values() else {}),
                **ui_fields,
                **({"passive": True} if isolated else {}),
            }
            _attach_docker_stages(planned_entry, record)
            if verify:
                planned_entry["verify"] = module_runtime.tests(
                    record, planned_entry, project, choices if checks is None else checks)
                planned_entry["technologies"] = sorted({
                    technology for unit in units if unit_root(unit) == norm_root
                    for technology in unit.get("technologies") or ()
                })
            apps.append(planned_entry)
            if requested and on == WEB and not entry.get("pilot"):
                has_passive_request = True
            toolchains += [item for item in _stated(record, apps[-1]) if item not in toolchains]

    if not record.get("starts"):
        gaps.append({
            "kind": "no_start_command",
            "detail": "Daodan found no start command. Module environment preparation has not begun.",
        })
    gaps += [
        {key: value for key, value in gap.items() if key != "source"}
        for gap in record.get("gaps", []) if gap.get("kind") == "no_start_command"
    ]
    if verify:
        active = {posixpath.normpath(one["root"] or ".") for one in apps}
        gaps.extend({key: value for key, value in gap.items() if key != "source"}
                    for gap in record.get("gaps") or () if gap.get("kind") == "test_script_placeholder"
                    and (posixpath.dirname(gap["path"]) or ".") in active)
    left_out = {
        posixpath.normpath(root or ".") for root, entry in preselected.items()
        if root not in starts and surface({**entry, "surface": stated(entry, ui_by_root)}, held) in ACTIVE
    }
    quiet = {
        posixpath.normpath(root or ".") for root, entry in starts.items() if stated(entry, ui_by_root) in ACTIVE
    } | left_out
    named = {(posixpath.normpath(gap["root"] or "."), gap["kind"].partition(":")[2])
             for gap in gaps if gap["kind"].startswith(f"{DEFERRED}:")}
    gaps += _deferred(units, quiet, named) + _declared_deferred(record, units, left_out)
    gaps += _ui_deferred(ui_by_root, quiet, gaps)
    needs = needs or recipe.Needs(record, project, choices)
    if project is not None or choices is not None:
        apps = [needs.deployed(one) for one in apps]
    beside = needs.together(apps)
    node = any(one["family"] == "node" for one in apps)
    return {
        "apps": apps,
        "gaps": [*gaps, *beside.pop("gaps")],
        "roots": sorted(premap.roots(record, typescript.UNIT_KINDS, typescript.WORKSPACES)) if node else [],
        "toolchains": toolchains,
        "node_toolchains": [item for item in record.get("toolchains", ()) if item.get("tool") in TOOLCHAINS],
        "refused": preparation.refusals(record),
        "explore": explore,
        "seeds": list(seeds),
        "beside": beside,
        **({"passive_requested": True} if has_passive_request else {}),
        **({"no_ui": no_ui_roots} if no_ui_roots else {}),
        **({"source_builds": built} if (built := preparation.python.source_builds(record.get("packages"))) else {}),
    }


def _explore_asked(planned: dict, one: dict) -> bool:
    """Whether the exploration of `one` is asked (defaults to `planned['explore']`)."""
    return bool(planned.get("explore")) and bool(one.get("explore", True))


def _app_explore(planned: dict, one: dict) -> bool:
    """Whether `one` runs under Playwright/Chromium exploration: asked, and on a surface a browser reads."""
    return _explore_asked(planned, one) and one.get("surface") != "desktop"


def _window_extra_outcome(one: dict, number: int, _found: dict, back: Path, asked: bool = True,
                          kept: dict[str, list[dict]] | None = None) -> tuple[dict, list[dict]]:
    """A desktop app whose window opened: the calls of its start where the recorder ran (`startup`, the count; in
    `kept` by folder where every recorded process answered; `UNRECORDED` where it gave no call or some did not
    answer, whose earlier calls then stay), the controls its reader gave of it (`controls`, those that
    offer an action; `read`, every element read), and, where the exploration was asked, what its presses gave
    (`explored`, the totals of `explore-<n>.json`, with the driver's gaps) or the gap that says why none was pressed."""
    window_file = back / f"window-{number}.json"
    reading = runner.checked_json(window_file, WINDOW_READING)
    read = {"read": reading["nodes"], "controls": len(reading["controls"])} if reading else {}
    explored = _exploration(back, number) if asked and _window_recorded(one) else None
    totals = explored["totals"] if explored and isinstance(explored.get("totals"), dict) else None
    if totals:
        read["explored"] = totals
    if totals and totals.get("pressed"):
        said = None  # the driver's own gaps say what the presses left out
    elif reading:
        tk = reading.get("by") == "tk"
        source = "Tk" if tk else "AT-SPI"
        elements = "element" if read["read"] == 1 else "elements"
        said = f"{source} returned {read['read']} {elements}, {read['controls']} with an action."
        if not reading["controls"]:
            if not tk:
                failure = reading.get("tk_failed", "").strip()[:300]
                said += f" The Tk reader failed ({failure})." if failure else " No Tk application answered."
        elif totals:
            said += " The driver pressed no control." if totals.get("controls") else " No control qualified for a press."
        elif _window_recorded(one):
            said += " The driver returned no result for the presses."
        else:
            said += " Presses require a Python app under the call recorder."
    else:
        failed = runner.checked_json(window_file, WINDOW_FAILED)
        detail = failed["failed"].strip()[:300] if failed and failed["failed"].strip() else ""
        why_no_reading = f" ({detail})" if detail else ""
        said = f"The window reader returned no result{why_no_reading}."
    gaps = [{
        "kind": WINDOW_GAP,
        "path": one["declared_in"],
        "detail": f"{_command(one)} in {one['root']} opened its window on the desktop surface. {said}",
    }] if asked and said else []
    gaps += [{"path": one["declared_in"], **item} for item in (explored or {}).get("gaps", ())]
    if not _window_recorded(one):
        return read, gaps
    sites = _startup(back, number)
    try:  # what `app.cjs` says of its mark; the folder is the project's too (`dynamic.recorded`)
        said = dynamic.decoded(dynamic.recorded(back / f"startup-{number}.json"))
    except (OSError, ValueError):
        said = {}
    said = said if isinstance(said, dict) else {}
    silent = said["unanswered"] if type(said.get("unanswered")) is int and said["unanswered"] > 0 else 0
    # a recorder that did not answer, even one of several, says nothing of the calls an earlier start made
    if kept is not None and not silent and (said["answered"] if isinstance(said.get("answered"), bool) else bool(sites)):
        kept[posixpath.normpath(one["root"] or ".")] = sites
    if silent:
        gaps.append({"kind": UNRECORDED, "path": one["declared_in"],
                     "detail": f"{_command(one)} in {one['root']} opened its window and {silent} of its recorded "
                               f"processes did not answer in {said.get('waited')} s: their calls are not recorded"})
    elif not sites:
        waited = said.get("waited") if said.get("answered") is False else None
        if type(waited) is int:
            why = (f"its call recorder did not answer in {waited} s: an interpreter without sys.monitoring (before "
                   "3.12), a toolkit loop that runs no Python signal handler while it waits, or a start whose calls "
                   "take longer to write")
        elif said.get("answered") is True:
            why = "its call recorder gave no call of the start: a start that runs no Python code of the project"
        else:
            why = "its call recorder left no readable startup record"
        gaps.append({"kind": UNRECORDED, "path": one["declared_in"],
                     "detail": f"{_command(one)} in {one['root']} opened its window and {why}"})
    return {"startup": len(sites), **read}, gaps


def _window_recorded(one: dict) -> bool:
    """Whether `one` is a Python app ready on its window (`runner.by_window`), whose start runs under the call
    recorder: `app.cjs` asks it for the calls made until the window shows."""
    return runner.by_window(one) and _recorded(one) == "python"


def _window_pressed(planned: dict, one: dict) -> bool:
    """Whether the controls of `one`'s window are pressed: a recorded Python window whose exploration is asked."""
    return _window_recorded(one) and _explore_asked(planned, one)


def _startup(back: Path, number: int) -> list[dict]:
    """The sites of a start's calls until its window showed (`startup-<n>.json`, written by `app.cjs`)."""
    return python_tests.sites(back, pattern=f"startup-{number}.json")


def _needs_browser(planned: dict) -> bool:
    """Whether any planned process requires Playwright/Chromium installation and drivers."""
    return any(_app_explore(planned, one) for one in planned.get("apps") or ())


def _playwright_verify_runs(planned: dict) -> list[dict]:
    """Playwright verification suites across non-image planned starts (`playwright_prepare.cjs` inputs)."""
    runs = []
    for one in planned.get("apps") or ():
        if one.get("image"):
            continue
        for test in one.get("verify") or ():
            if test.get("runner") != "playwright":
                continue
            args = list(test.get("browser_args") or ())
            runs.append({
                "index": len(runs),
                "root": test.get("root") or one["root"],
                "args": args,
                "projects": [value for flag, value in zip(args, args[1:]) if flag == "--project"],
            })
    return runs


def _recorded(one: dict) -> str | None:
    """Which interval call recorder wraps an explored app: `javascript` for non-Bun Node, `python` for Python."""
    if one.get("pilot"):
        return None
    kind = one.get("family", "node")
    if kind == "node" and one.get("runner") != "bun":
        return "javascript"
    return "python" if kind == "python" else None


def _recorder_env(kind: str, number: int) -> dict[str, str]:
    """Environment injected into the started app process by `app.cjs` (`DAODAN_APP_ENV`)."""
    intervals = f"{OUT}/intervals-{number}"
    if kind == "javascript":
        return {
            "NODE_OPTIONS": f"--require {IN}/{javascript.RECORDER.name}",
            "DYN_ROOT": "/work",
            "DYN_BABEL": javascript.CORE,
            "DYN_OUT": f"{OUT}/server-{number}-%p.json",
            "DYN_INTERVAL_DIR": intervals,
        }
    return {
        "PYTHONPATH": PY_SITE,
        "DYN_ROOT": "/work",
        "DYN_OUT": f"{OUT}/server-{number}-%p.json",
        "DYN_INTERVAL_DIR": intervals,
    }


def _browser_prepare(recorders: set[str]) -> list[str]:
    npm_packages = " ".join([
        f"playwright-core@{PLAYWRIGHT}",
        *([f"@babel/core@{javascript.BABEL}"] if "javascript" in recorders else []),
    ])
    return [
        f"{{ npm install -g --prefix {T}/npm --ignore-scripts --no-audit --no-fund --loglevel=error"
        f" {npm_packages} ; }} >&2",
        f"{{ mkdir -p {SHELL} && unzip -q -o {IN}/{BROWSER[2]} -d {SHELL} && rm -f {IN}/{BROWSER[2]}"
        f" && touch {SHELL}/INSTALLATION_COMPLETE"
        f" && node {T}/npm/lib/node_modules/playwright-core/cli.js install-deps chromium ; }} >&2"
        f" || echo 'DAODAN-MISSING chromium-headless-shell@{CHROME} the browser or its system libraries did"
        " not install (prepare.log)' >&2",
    ]


def scripts(planned: dict, restores: list[str], own: dict | None = None) -> tuple[str, str]:
    """Generate preparation and execution scripts, adding Playwright/Chromium only when `_needs_browser(planned)`."""
    need_browser = _needs_browser(planned)
    recorders = {_recorded(one) for one in planned["apps"] if _app_explore(planned, one)} - {None}

    def per_process(_idx: int, number: int, one: dict, _own: dict) -> dict:
        rec = _recorded(one)
        pre_lines = (
            [f"python3 {IN}/{python_tests.RECORDER.name} site {PY_SITE} >/dev/null 2>&1 || true"]
            if rec == "python" else []
        )
        app_env = f"DAODAN_APP_ENV={shlex.quote(json.dumps(_recorder_env(rec, number)))} " if rec else ""
        if not _app_explore(planned, one):  # a Python window's start runs under the recorder, with `app.cjs`
            # its driver waits for the calls as long as for the window, then presses what it read where that is asked
            pressed = _window_pressed(planned, one)
            return {"pre_lines": pre_lines, "app_env": app_env + ("DAODAN_PRESS_WINDOW=1 " if pressed else ""),
                    "extra_timeout": READY + (WINDOW_PRESS if pressed else 0)} if _window_recorded(one) else {}
        seeds = sorted({*(planned.get("seeds") or ()), *one.get("seeds", ())})
        more = f" {shlex.quote(json.dumps(seeds))}" + (f" {one['pilot']}" if one.get("pilot") else "")
        return {
            "driver": EXPLORER,
            "more": more,
            "pre_lines": pre_lines,
            "app_env": app_env,
            "extra_timeout": EXPLORE,
        }

    verify_browsers = _playwright_verify_runs(planned)
    return runner.build_scripts(
        planned,
        restores,
        own,
        extra_prepare=_browser_prepare(recorders) if need_browser else (),
        extra_after_prepare=(
            [f"{T}/node/bin/node {IN}/{javascript.PLAYWRIGHT_PREPARE.name}"
             f" {shlex.quote(json.dumps(verify_browsers))} >&2"]
            if verify_browsers else ()
        ),
        extra_execute=[f"export DAODAN_PLAYWRIGHT={T}/npm/lib/node_modules/playwright-core"] if need_browser else (),
        per_process=per_process,
    )


_TEXT, _TEXTS = {"type": "string"}, {"type": "array", "items": {"type": "string"}}
_LINE = {"type": ["integer", "null"]}
# The keys `explore.cjs`, `login_wall.cjs` and a window's presses (`app.cjs`) write beside those of `EXPLORATION`, which
# no reader's check needs. The host's mask leaves them whole in the record, as it does the schema's
# (`container._driver_names`): a short private value is a part of them (`us` of `status`, `it` of `limits`, `de` of
# `detail`). The tests that run the driver fail for a key that neither they nor the schema name.
EXPLORATION_WORDS = frozenset((
    "visits", "origin", "limits", "click", "closed", "declared", "depth", "opened", "presses", "proofs", "render",
    "revealedPresses", "seconds", "settle", "signIns", "workers", "passive", "digest", "reads",  # the run and its bounds
    "pressed", "skipped", "failed", "recorded",  # totals
    "status", "exchanges", "cache", "network", "other_origin", "worker", "count",  # pages, requests and calls
    "reason", "ref", "message", "dialogs", "popups", "left_the_app", "filled", "invalid", "type",
    "structure", "before", "after", "common", "redrawn", "renamed",  # controls
    "asks", "marked", "challenge", "refused", "protocol", "host",  # a page's login
    "detail", "examples", "files", "kinds", "of", "shows", "caps", "missed", "answered", "unmarked", "signed_in",
    "unverified", "answerable", "user", "typed", "unanswered",  # gaps
))
# What `explore.cjs` writes, as far as the readers of the pages index or iterate it (`observed_entries.candidates`,
# `_join_control_calls`, `flows`, `visual`). `joined` and `handler_id` are the host's own (`_join_control_calls`):
# a driver file that carries them is no exploration.
EXPLORATION = {
    "type": "object", "required": ["pages"],
    "properties": {
        "pages": {"type": "array", "items": {"$ref": "#/$defs/page"}},
        "gaps": {"type": "array", "items": {"type": "object", "required": ["kind"], "properties": {"kind": _TEXT}}},
        "totals": {"type": "object"},
    },
    "$defs": {
        "page": {"type": "object", "required": ["url"], "properties": {
            "url": _TEXT, "title": _TEXT, "redirected": _TEXT, "errors": _TEXTS,
            "controls": {"type": "array", "items": {"$ref": "#/$defs/control"}}}},
        "control": {"type": "object", "required": ["role", "name"], "not": {"anyOf": [
            {"required": ["joined"]}, {"required": ["handler_id"]}]}, "properties": {
            "role": _TEXT, "name": _TEXT, "state": _TEXT, "occurrence": {"type": "integer"},
            "run_id": _TEXT, "press_id": {"type": "integer", "minimum": 1},
            "requests_omitted": {"type": "integer", "minimum": 1},
            # a window's press (`app.cjs`): whether it reached the app, and what its reader's wait heard of the GUI
            "delivery": _TEXT, "effect": _TEXT,
            "url": {"type": ["string", "null"]}, "navigated": _TEXT, "opened_by": _TEXTS,
            # An in-place observation has no executable references or trusted evidence of another click.
            "arrival": {"type": "object", "required": ["url", "login", "controls"], "additionalProperties": False,
                        "properties": {"url": _TEXT, "login": {"type": "boolean"},
                                       "omitted": {"type": "integer", "minimum": 1},
                                       "controls": {"type": "array", "items": {"$ref": "#/$defs/seen"}}}},
            "server_node": _TEXT, "server_python": _TEXT,
            "requests": {"type": "array", "items": {"type": "object", "required": ["method", "url"], "properties": {
                "method": _TEXT, "url": _TEXT, "path": _TEXT, "cookies_set": _TEXTS}}},
            "client_stores": {"type": "array", "items": {"type": "object", "required": ["store", "link", "key"],
                                                         "properties": {"store": _TEXT, "link": _TEXT, "key": _TEXT}}},
            "calls": {"type": "array", "items": {"type": "object", "required": ["name"], "properties": {
                "name": _TEXT, "line": _LINE, "source": {"type": ["string", "null"]}, "url": _TEXT}}},
            "handler": {"type": "object", "required": ["name", "url", "line"], "properties": {
                "name": _TEXT, "url": _TEXT, "source": {"type": ["string", "null"]}, "line": _LINE,
                "start": {"type": "object", "properties": {"line": _LINE, "column": _LINE}}}},
            # each site meets the recorder's contract or is left out (`_join_control_calls`): one cannot void a file
            "server_sites": {"type": "array", "items": {"type": "object"}},
            "server_protocol": {"type": "array", "items": {"type": "object"}},
            "revealed": {"type": "array", "items": {"$ref": "#/$defs/control"}}}},
        "seen": {"type": "object", "required": ["role", "name", "occurrence"], "additionalProperties": False,
                 "properties": {"role": _TEXT, "name": _TEXT, "occurrence": {"type": "integer", "minimum": 0}}},
    },
}


def _exploration(back: Path, number: int) -> dict | None:
    """A missing, partial or malformed browser result is no result: it must not erase a separate planning gap."""
    from daodan.core import observed_entries

    explored = runner.checked_json(back / f"explore-{number}.json", EXPLORATION)
    if explored:
        # The driver writes these texts whole and the run masks the file: only here are they shortened, so that a
        # private value is never cut before the mask looks for it.
        def short(holder, key, limit):
            value = holder.get(key) if isinstance(holder, dict) else None
            if isinstance(value, str):
                holder[key] = value[:limit]
            elif isinstance(value, list):
                holder[key] = [one[:limit] if isinstance(one, str) else one for one in value]

        for gap in explored.get("gaps", []):
            if gap["kind"] == "page_without_controls" and isinstance(gap.get("detail"), str):
                errors = gap.get("errors")
                first = errors[0] if isinstance(errors, list) and errors else None
                for part, limit in ((first, 200), (gap.get("shows"), 300)):  # the two texts the detail quotes
                    if isinstance(part, str) and len(part) > limit:
                        gap["detail"] = gap["detail"].replace(part, part[:limit])
                short(gap, "errors", 200)
                short(gap, "shows", 300)
        for page in explored["pages"]:
            short(page, "errors", 200)
            short(page.get("login"), "challenge", 80)
            for control in observed_entries._walk(page.get("controls", [])):
                short(control, "reason", 320)
                for field in control.get("filled") or ():
                    short(field, "error", 160)
                for request in control.get("requests", []):
                    status = request.get("status")
                    if "status" in request and status != "unanswered" and not (type(status) is int and 100 <= status <= 599):
                        request["status"] = "withheld"
                        explored.setdefault("gaps", []).append({
                            "kind": "output_withheld", "detail": "A request response code is unavailable."})
                    if type(request.get("failed")) is not bool:
                        request.pop("failed", None)
                    if "cookies_set" in request:
                        clean_cookies = [
                            name.strip() for name in request.get("cookies_set") or ()
                            if isinstance(name, str) and 1 <= len(name.strip()) <= 128 and "=" not in name
                        ]
                        if clean_cookies:
                            request["cookies_set"] = list(dict.fromkeys(clean_cookies))
                        else:
                            request.pop("cookies_set", None)
                if "client_stores" in control:
                    clean_stores = [
                        {"store": item["store"], "link": item["link"], "key": item["key"].strip()}
                        for item in control.get("client_stores") or ()
                        if isinstance(item, dict)
                        and item.get("store") in ("localStorage", "sessionStorage", "cookies")
                        and item.get("link") in ("scrive", "legge")
                        and isinstance(item.get("key"), str) and 1 <= len(item["key"].strip()) <= 128
                    ]
                    if clean_stores:
                        control["client_stores"] = clean_stores
                    else:
                        control.pop("client_stores", None)
                if "server_protocol" in control:
                    clean_proto = [
                        ev for ev in control.get("server_protocol") or ()
                        if dynamic.well_formed_protocol_event(ev)
                    ]
                    if clean_proto:
                        control["server_protocol"] = clean_proto
                    else:
                        control.pop("server_protocol", None)
            code = page.get("status")
            if "status" in page and not (isinstance(code, int) and 100 <= code <= 599):
                del page["status"]
                explored.setdefault("gaps", []).append({
                    "kind": "output_withheld", "detail": "The page response code is unavailable."})
    return explored


def _explore_extra_outcome(one: dict, number: int, found: dict, back: Path) -> tuple[dict, list[dict]]:
    command = f"{_command(one)} in {one['root']}"
    explored = _exploration(back, number)
    if explored is None or not isinstance(explored.get("totals"), dict):
        record = f"explore-{number}.json"
        # where the driver said nothing, what the host found of its record
        # the host withholds a record it cannot check (`output_withheld`, beside this gap): not always the driver's doing
        unread = f"{record} is not a record the driver writes" if (back / record).is_file() else f"no {record} came back"
        return {}, [{
            "kind": "explore_failed",
            "path": one["declared_in"],
            "detail": (
                f"{command} is up and the exploration produced no usable result: "
                f"{found.get('between_error') or _tail(_text(back / f'driver-{number}.log')) or unread}"
            ),
        }]
    gaps = [{"path": one["declared_in"], **item} for item in explored.get("gaps", [])]
    receipt = {"explored": explored["totals"]}
    # A page gap names its URL. Associate it with the launch here, before merging gaps across modules.
    if any(item["kind"] in ("explore_page_failed", "output_withheld") for item in gaps):
        receipt["exploration_incomplete"] = True
    return receipt, gaps


def _outcome(
    one: dict,
    number: int,
    built: str | None,
    ended: str,
    back: Path,
    explore: bool = False,
) -> tuple[dict, list[dict]]:
    """One app's entry and its gaps, from the build mark, `app-<n>.json`, and optional `explore-<n>.json`."""
    extra = _window_extra_outcome if one.get("surface") == "desktop" else _explore_extra_outcome
    return runner.outcome(one, number, built, ended, back, extra_outcome=extra if explore else None)


def _ordinary_outputs(run_plan: dict) -> list[str]:
    """Only the driver results and diagnostics for the processes in this execution. The app's own log stays in
    the VM: nothing reads it, and it can hold what the browser sent (a query, a body)."""
    names = []
    for idx, one in enumerate(run_plan["apps"]):
        number = one.get("_index", idx)
        if not one.get("passive"):  # its visit runs after the execution, in a phase of its own (`passive_run`)
            names.extend((f"app-{number}.json", f"driver-{number}.log"))
            if _app_explore(run_plan, one):
                names.append(f"explore-{number}.json")
            elif _window_recorded(one):
                names.append(f"startup-{number}.json")
                if _window_pressed(run_plan, one):
                    names.append(f"explore-{number}.json")
            if not _app_explore(run_plan, one) and runner.by_window(one):
                names.append(f"window-{number}.json")
        if one.get("build") and not one.get("image"):
            names.append(f"build-{number}.log")
        names.extend(f"verify-{number}-{i}.log" for i in range(len(one.get("verify", ()))))
    return names


def _browser_run_options(run_plan: dict) -> dict:
    need_browser = _needs_browser(run_plan)
    verify_browsers = bool(_playwright_verify_runs(run_plan))
    recorders = {_recorded(one) for one in run_plan["apps"] if _app_explore(run_plan, one)} - {None}

    windows = any(_window_recorded(one) for one in run_plan["apps"])

    def browser_inputs() -> dict:
        extra = {
            **({f"{IN}/{python_tests.RECORDER.name}": python_tests.RECORDER}
               if "python" in recorders or windows else {}),
            **({f"{IN}/{javascript.PLAYWRIGHT_PREPARE.name}": javascript.PLAYWRIGHT_PREPARE}
               if verify_browsers else {}),
        }
        if not need_browser:
            return extra
        return {
            **{f"{IN}/{path.name}": path for path in DRIVERS},
            f"{IN}/{BROWSER[2]}": preparation.fetched(*BROWSER),
            **({f"{IN}/{javascript.RECORDER.name}": javascript.RECORDER} if "javascript" in recorders else {}),
            **extra,
        }

    return {
        "inputs": browser_inputs,
        "env": {"PLAYWRIGHT_BROWSERS_PATH": BROWSERS} if need_browser else {},
        "registries": tuple(dict.fromkeys([
            *(javascript.ARCHIVES if need_browser else ()),
            *(javascript.BROWSER_HOSTS if verify_browsers else ()),
        ])),
        "extra_timeout": (EXPLORE if need_browser else 0) + (READY if windows else 0)
        + (WINDOW_PRESS if any(_window_pressed(run_plan, one) for one in run_plan["apps"]) else 0),
        "keep_root": need_browser or verify_browsers,
        **({"outputs": {OUT: _ordinary_outputs(run_plan)}}
           if run_plan.get("passive_requested") or run_plan.get("_private") else {}),
        **({"replay_execution": False} if run_plan.get("passive_requested") else {}),
        **({"after_execute": passive_run.Visits({
            one.get("_index", idx): {"port": one.get("port"), "seeds": sorted({*(run_plan.get("seeds") or ()),
                                                                              *one.get("seeds", ())}),
                                     **({"serve": True, "build": bool(one.get("build")),
                                         "recorded": _recorded(one) is not None} if not one.get("image") else {})}
            for idx, one in enumerate(run_plan["apps"]) if one.get("passive")}, READY)}
           if any(one.get("passive") for one in run_plan["apps"]) else {}),
        # a process app's second start joins the pod, which a run without services would not have
        **({"in_pod": True} if any(one.get("passive") and not one.get("image") for one in run_plan["apps"]) else {}),
    }


def observe(project: Path, planned: dict, out_dir: Path, engine=None, *, report=None) -> dict:
    """Run planned apps in one container run, activating browser exploration only where `_app_explore` is True.
    The result's `sites` are the calls the Python windows made until they showed (`_window_recorded`), by folder,
    where the recorder answered."""
    sites: dict[str, list[dict]] = {}

    def extra_outcome(one: dict, number: int, found: dict, back: Path, run_plan: dict) -> tuple[dict, list[dict]]:
        if not _app_explore(run_plan, one):
            if runner.by_window(one):
                return _window_extra_outcome(one, number, found, back, _explore_asked(run_plan, one), sites)
            return {}, []
        extra_fields, extra_gaps = _explore_extra_outcome(one, number, found, back)
        if "explored" in extra_fields:
            unobserved = sorted({*(run_plan.get("_ready_siblings") or ()), *(one.get("services") or ())})
            if unobserved:
                extra_gaps = [*extra_gaps, {
                    "kind": FRONTIERS_GAP,
                    "path": one["declared_in"],
                    "services": unobserved,
                    "detail": (
                        f"{_command(one)} in {one['root']} was explored beside non-HTTP frontiers "
                        f"({', '.join(unobserved)}), which Daodan does not instrument at runtime "
                        "(OpenTelemetry auto-instrumentation was rejected in benchmarks/frontiers: "
                        "0/50 spans carried a snapshot site and it conflicted with the call recorders): "
                        "database, cache, queue and server-side client links rely on static links and the call recorder"
                    ),
                }]
        return extra_fields, extra_gaps

    result = runner.run_processes(
        project,
        planned,
        out_dir,
        engine=engine,
        script_builder=scripts,
        run_options=_browser_run_options,
        extra_outcome=extra_outcome,
        report=report,
    )
    # Process launches have separate lifetimes. Pod services can actually be up together.
    processes = {one["declared_in"] for one in planned["apps"] if not one.get("image")}
    servers = [one["root"] for one in result["apps"] if one.get("port") and one["declared_in"] in processes
               and one["state"] in module_runtime.STARTED]
    if len(servers) > 1 and planned.get("explore"):
        result["gaps"].append({"kind": "sequential_starts", "roots": servers,
                               "detail": f"These servers were not running together during exploration: {', '.join(servers)}. "
                                         "Requests between them may have failed."})
    # a folder's `sites`, even empty, where its recorder answered: they replace the calls that start gave before
    return {**result, "sites": sites} if sites else result


def startup(folder: Path, digest: str, answered: dict[str, list[dict]]) -> list[dict]:
    """The calls of every window's start until it showed, kept for snapshot `digest` (`startup.json` in `folder`,
    Daodan's own): those of a folder whose recorder `answered` now replace that folder's, the others' stay."""
    from daodan.core.run_store import _write_json_atomic
    file = Path(folder) / "startup.json"
    try:
        raw = json.loads(file.read_text(encoding="utf-8"))
        entries = raw["starts"] if isinstance(raw, dict) and raw.get("digest") == digest and isinstance(raw.get("starts"), dict) else {}
        held = {
            key: [site for site in found if dynamic.well_formed(site)]
            for key, found in entries.items()
            if isinstance(key, str) and isinstance(found, list)
        }
    except (OSError, ValueError, AttributeError):
        held = {}
    starts = {**held, **answered}
    file.parent.mkdir(parents=True, exist_ok=True)
    _write_json_atomic(file, {"digest": digest, "starts": starts})
    return python_tests.merged([site for found in starts.values() for site in found])


def _join_control_calls(manifest: Path, pages: list[dict], declared_in: str, family_name: str | None) -> list[dict]:
    """Place each pressed control's recorded server interval sites (`server_sites`) onto snapshot references via
    `dynamic.control_calls`, and attach confirmed client call edges between functions executed during the press (`calls`)."""
    from daodan.core import code_graph, dynamic, engine_pass, observed_entries, resolve_edges
    if not Path(manifest).is_file():
        return pages
    controls = [control for page in pages for control in observed_entries._walk(page.get("controls") or [])
                if control.get("state") == "pressed"]
    if not controls:
        return pages
    observer = control_observers(dynamic.observers()).get(family_name)
    rel_folder = posixpath.dirname(str(declared_in or "").partition("#")[0])
    try:
        with code_graph.Snapshot(manifest) as snapshot:
            store = resolve_edges.default_edge_store(manifest)
            edges, binding, _ = resolve_edges.read_edge_store(store, snapshot.store)
            obsolete = engine_pass.superseded_languages((binding or {}).get("languages") or {}, manifest=manifest)
            edges = [edge for edge in edges or () if edge["language"] not in obsolete]
            files = set(snapshot.rel)
            decls_by_file: dict[str, list[tuple[str, int, int, str]]] = {}
            decl_names: dict[str, str] = {}
            for ident, rel, l0, l1, name in snapshot.connection.execute(
                "SELECT id, file, l0, l1, name FROM sem_declarations WHERE kind IN ('function','method','class')"
            ):
                decls_by_file.setdefault(rel, []).append((ident, l0, l1 or l0, name))
                if name:
                    decl_names[ident] = f"{rel}::{name}"

            def decl_at(source: str | None, line: int | None) -> str | None:
                if not line:
                    return None
                rel = observed_entries._project(source, files, rel_folder)
                if not rel:
                    return None
                found = [d for d in decls_by_file.get(rel, ()) if d[1] <= line <= d[2]]
                if not found:
                    found = [d for d in decls_by_file.get(rel, ()) if abs(d[1] - line) <= 1]
                return min(found, key=lambda d: (d[2] - d[1], abs(d[1] - line)))[0] if found else None

            server = dynamic.control_calls(snapshot, observer, controls) if observer else {}
            by_caller = {}
            for edge in edges:
                if (edge.get("reference_id") is not None and edge.get("caller")
                        and edge.get("verdict") != "dead-end" and edge.get("confidence") != "uncertain"):
                    by_caller.setdefault(edge["caller"], []).append(edge)
            for number, control in enumerate(controls):
                rows = list(server.get(number, []))
                caught = control.get("handler") or {}
                handler_id = decl_at(
                    caught.get("source") or caught.get("url"),
                    (caught.get("start") or {}).get("line") or caught.get("line"),
                )
                if handler_id:
                    control["handler_id"] = handler_id
                if edges and (control.get("calls") or handler_id):
                    ran_ids = {
                        d for call in control.get("calls") or ()
                        if (d := decl_at(call.get("source"), call.get("line")))
                    }
                    if handler_id:
                        ran_ids.add(handler_id)
                    for caller in sorted(ran_ids):
                        for edge in by_caller.get(caller, ()):
                            # Only project callees whose body also ran during this press belong to the interval;
                            # static `external` edges on unexecuted branches are never attributed to a click.
                            if edge.get("target_id") in ran_ids:
                                rows.append(edge)
                joined = {}
                for row in rows:
                    caller = row["caller"] or f"{row['file']}::<module>"
                    callee = row.get("target_id") or row.get("symbol") or ""
                    item = {
                        "caller": caller, "callee": callee,
                        **({"caller_name": decl_names[caller]} if caller in decl_names else {}),
                        **({"callee_name": decl_names[callee]} if callee in decl_names else {}),
                        "reference_id": row["reference_id"], "file": row["file"], "line": row["l0"],
                        "verdict": row["verdict"], "resolver": row["resolver"],
                        **({"confidence": row["confidence"]} if row.get("confidence") else {}),
                        **({"conflict": True} if (row.get("payload") or {}).get("conflict") else {}),
                    }
                    joined.setdefault((caller, callee, item["reference_id"]), item)
                if joined:
                    control["joined"] = sorted(
                        joined.values(), key=lambda item: (item["file"], item["line"], item["reference_id"], item["callee"])
                    )
    except (OSError, ValueError, sqlite3.Error):
        return pages
    return pages


def _passive_verdict(back: Path, number: int) -> dict:
    """What `passive_run` decided for one app: the checked report (`passive.checked`), or the gap; a missing or
    malformed verdict is a scan not started, never a clean one."""
    from daodan.core import passive
    try:
        found = json.loads((back / f"passive-{number}.json").read_text(encoding="utf-8"))
        if found.get("gap") == passive_run.NOT_STARTED:
            return {"passive_gap": found["gap"]}
        if found.get("gap") == passive_run.NOT_FINISHED:  # a visit behind ZAP whose reading is lost: no alert
            found = {"passive": {"version": passive_run.ZAP_VERSION, "coverage": passive_run.NOT_FINISHED, "alerts": []}}
        return {"passive": passive.checked(found["passive"])}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {"passive_gap": passive_run.NOT_STARTED}


def record(manifest: Path, planned: dict, out_dir: Path, digest: str, read: bool = True, again: bool = False) -> int:
    """Keep explored pages beside `manifest` (`observed_entries.write`), one app per folder with snapshot `digest`.
    `read` is False for a run that failed (a refused copy): what it left in `out_dir` is not kept. `again` is True for
    a run that follows an answer of the person in the same analysis (`start_dialogue`): the pages of a start it planned
    and did not explore stay as the run before left them."""
    from daodan.core import observed_entries
    file = Path(manifest).with_name(observed_entries.FILE)
    held = observed_entries.stored(manifest)
    started = {posixpath.normpath(one["root"] or ".") for one in planned["apps"]}
    roots = started | {posixpath.normpath(r or ".") for r in planned.get("no_ui") or ()}
    # Keep ordinary observations for unselected apps, never an old scan verdict (nor the empty row it came with).
    before = [observed_entries.ordinary(one) for one in held if one.get("digest") == digest and one.get("pages")]
    apps = [one for one in before if one.get("root") not in roots]
    unavailable = {gap["root"]: gap for gap in planned.get("gaps", ())
                   if gap.get("kind") in ("passive_scan_not_started", "passive_scan_not_piloted")}
    # A requested start the plan could not start (a deferred surface, a missing build) keeps its decision too.
    for root, gap in sorted(unavailable.items()):
        if root not in started:
            row = next((one for one in apps if one["root"] == root), None)
            if row is None:
                apps.append(row := {"root": root, "digest": digest, "declared_in": gap["path"], "pages": []})
            row["passive_gap"] = gap["kind"]
    kept = 0
    for number, one in enumerate(planned["apps"]):
        root = posixpath.normpath(one["root"] or ".")
        folder = Path(out_dir)
        if (planned.get("beside") or {}).get("per_app"):
            folder, number = folder / f"module-{number}", 0
        explored = _exploration(folder / Path(OUT).name, number) if read else None
        if explored is not None:
            pages = _join_control_calls(manifest, explored["pages"], one["declared_in"], one.get("family", "node"))
            kept += 1
        elif root in unavailable:
            # The plan's isolation decision survives a failed or interrupted pilot.
            # Never count the gap as a visit or reuse the previous run's pages.
            pages = []
        else:
            continue
        apps.append({
            "root": root,
            "digest": digest,
            "declared_in": one["declared_in"],
            "pages": pages,
            **({"passive_gap": unavailable[root]["kind"]} if root in unavailable else {}),
            **(_passive_verdict(folder / Path(OUT).name, number) if read and one.get("passive") else {}),
        })
    if again:
        rows = {one["root"] for one in apps}
        apps += [one for one in before if one.get("root") not in rows]
    apps.sort(key=lambda one: one["root"])
    if apps == held:
        return kept
    if apps:
        observed_entries.write(manifest, apps)
    else:
        file.unlink(missing_ok=True)
    return kept


def explore(
    manifest: Path,
    project: Path,
    record_: dict,
    digest: str,
    folder: Path,
    engine=None,
    pages: list[dict] = (),
    picked: list[dict] | None = None,
    choices: list[dict] | None = None,
    report=None,
    graphs: dict | None = None,
    checks: list[dict] | None = None,
    again: bool = False,
) -> AppResult:
    """Plan UI exploration from `record_`, `technologies`, and cached `ui.json`, run in container, cache on `digest`.
    `again` is True for a run that follows an answer of the person in the same analysis (`record`)."""
    from daodan.core import (commands, edge_store, egress, egress_proxy, node_preparation,
                             observed_entries, technologies, ui_context)
    from daodan.core.dynamic import execution_cache

    needs = recipe.Needs(record_, project, choices)
    planned = plan(
        record_,
        explore=True,
        pages=pages,
        units=technologies.recorded(manifest).get("units") or (),
        picked=picked,
        project=project,
        choices=choices,
        ui_record=ui_context.recorded(manifest),
        verify=picked is not None or choices is not None,
        checks=checks,
        needs=needs,
    )
    attempts = recipe.predict(folder, record_, planned, project, picked, choices, digest, needs)
    cache = Path(folder) / "explore.json"
    drivers = hashlib.sha256()
    prep_files = sorted(Path(runner.preparation.__file__).resolve().parent.glob("*.py"))
    for path in (Path(__file__), Path(runner.__file__), Path(runner.container.__file__), Path(module_runtime.__file__),
                 Path(node_preparation.__file__), Path(passive_run.__file__), Path(zap.__file__),
                 Path(egress.__file__), Path(egress_proxy.__file__),
                 *prep_files,
                 *DRIVERS, runner.WINDOW_PROBE, runner.WINDOW_READER, runner.WINDOW_TK, javascript.RECORDER,
                 javascript.PLAYWRIGHT_PREPARE, python_tests.RECORDER,
                 runner.preparation.libraries.TABLE, runner.preparation.libraries.PKGCONFIG):
        drivers.update(hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).digest())
    per_app = planned["beside"].get("per_app")
    beside_entries = [planned["beside"], *(per_app.values() if isinstance(per_app, dict) else (per_app or ()))]
    user_vars = []
    secret_hashes = {}
    for beside in beside_entries:
        if not isinstance(beside, dict):
            continue
        user_vars.extend(beside.get("user_vars") or ())
        if beside.get("user_files"):
            supplied = commands.start_files(str(Path(project).resolve()))
            for root, path, _ in beside["user_files"]:
                if data := (supplied.get(commands.env_slot_key("starts", root)) or {}).get(path):
                    secret_hashes[f"{root}:{path}"] = hashlib.sha256(data).hexdigest()
    if user_vars:
        all_user = commands.env_values(str(Path(project).resolve()))
        for root, var_name in dict.fromkeys(tuple(item) for item in user_vars):
            val = (all_user.get(commands.env_slot_key("starts", root)) or {}).get(var_name)
            if val is not None:
                secret_hashes[f"{root}:{var_name}"] = hashlib.sha256(val.encode("utf-8")).hexdigest()
    digest = observed_entries.exploration_digest(digest, record_)
    families = {one.get("family", "node") for one in planned["apps"]}
    controls = [(family, observer.LANGUAGES, execution_cache.observer_inputs(observer))
                for family, observer in sorted(control_observers(dynamic.observers()).items()) if family in families]
    # Standalone callers have no open snapshot. Never reuse joined pages against an unknown edge store.
    if graphs is None and not edge_store.default_edge_store(manifest).is_file():
        graphs = {}
    graph_key = execution_cache.graph_inputs(graphs, sorted(graphs)) if graphs is not None else None
    key = hashlib.sha256(
        json.dumps([digest, planned, drivers.hexdigest(), controls, graph_key, secret_hashes,
                    commands.memory_gb(str(Path(project).resolve()))],
                   sort_keys=True).encode()
    ).hexdigest()
    try:
        kept = json.loads(cache.read_text(encoding="utf-8"))
        if choices is None and graph_key is not None and kept["key"] == key and planned["apps"]:
            again = {**kept["result"], "reused": True}
            recipe.ended(folder, attempts, planned, again)
            return again
    except (OSError, ValueError, KeyError, TypeError):
        pass
    cache.unlink(missing_ok=True)
    seen = recipe.recorded(folder, attempts, planned, lambda: observe(
        project, planned, folder, engine, **({"report": report} if report else {})))
    if isinstance(seen.get("sites"), dict):  # each start's calls replace only those it gave before
        seen["sites"] = startup(folder, digest, seen["sites"])
    seen["kept"] = record(manifest, planned, folder, digest, read=seen["state"] != "failed", again=again)
    if (choices is None and graph_key is not None and seen["state"] == "ran" and planned["apps"]
            and execution_cache.reusable(seen["gaps"], planned["gaps"])):
        Path(folder).mkdir(parents=True, exist_ok=True)
        execution_cache._write_json_atomic(cache, {"key": key, "result": seen})
    return seen
