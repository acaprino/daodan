"""Starting the app the project declares, in the container (plan task 11.2; spec of the project's interfaces, 7.1-7.3).

`plan` reads the pre-map's `starts` and `builds` (`premap/npm_start.py` and the others below, and the commands of the
user and the assistant, `commands`): per module the `start` script, else the `dev` one, or the start the step picked for its folder
(`dynamic.picked`), a folder not picked starting nothing; the module's `build` first where the start
reads compiled output (`needs_build`). The command is the declared one, its words (`argv`, `<runner> run <script>` for
a script), never changed; its environment is the container's, plus the variables of the example `.env` files the
project publishes and Git tracks in the app's folder (`_examples`): the test values the app asks for. Beside it run
what the project's CI gives the tests of the app's folder, as every observer's tests get it (`_beside`,
`container.beside`): the services the CI starts, the variables its jobs and test steps give, the steps its jobs run
before those tests (migrations, test data); no other data or credential. Its runner, the
command's program, has its preparation (`_unprepared`): Node's own programs come with Daodan's Node, pnpm and Yarn
with corepack as the restores run them (`preparation.RESTORES`' `before`), its shims on the path and the manager the
folder names fetched in the preparation, and Bun with mise at the version the pre-map states
(`preparation.toolchains`), never one mise would pick. The starts of the other families of the restores
(`preparation.RESTORES`: the runner's, Python's for a program of the environment of a Python folder at or above the
start's, `family`) are those Cargo, Go and MSBuild give (`premap/{cargo,go,dotnet}.py`) and the scripts of a
`pyproject.toml` (`premap/python_build.py`); a Python web app with no script has no start, the `no_start_command` gap,
and the person or the assistant gives its command in the App's list (`commands`). They get what their observers
get: the toolchain the pre-map states for the tool (the rustup file of the folder, Go's, the .NET SDK), else Daodan's
(`preparation.NEEDS`), and the manager's own restore in the app's folder, for Python the environment of the folder that
holds it with the project installed in it, without its dependencies, where it has a build configuration, its programs
first on the start's path (`_restored`). A Gradle or Maven start (`premap/{gradle,maven}.py`, or a person's command with
the wrapper) gets what its tests get (`indexers/jvm.py`, `_jvm`): the JDK its build states, the build tool its wrapper
names, the restore in the build's folder, and the build compiled, since a start has `READY` seconds to answer; two
builds that ask for different versions of one tool get the last one unpacked. Node comes only for the driver and the browser, and the project's Node restore
only for a Node start. One run has one image: the one the Node, Rust, Go and .NET observers share (`typescript.IMAGE`),
where the browser's preparation is proven; Python's environment is restored there on the image's python3, not on the
Python observer's image. Where the project declares none, or a start needs a build nobody declares, or a runner has no
preparation (`start_runner_not_supported`), nothing runs and the gap says why.

A start runs on its surface (`registry_build.SURFACES`, `surface`): the one it states (a command of the user or the
assistant, `commands`), else the one the technologies of the module of its folder decide (the `surface` of their
registry entries, read when the plan is made), an active one first, else `web`, the address it opens, where they
decide none. Only the `ACTIVE` ones run (spec «Superfici attive»): a start on another does not start, and a module
whose technologies have another is not explored where no start of its folder states an active one. Both are the gap
`ui_execution_deferred:<surface>`, the module's with the technology and the file that declares it
(`technology_evidence`); the modules are the physical ones of the stack record (`technologies.derive`).

`observe` is one container run, as the JavaScript observer's (`dynamic/javascript.py`): the preparation with the
registries (Daodan's Node, the project's restore), then the execution, behind the run's proxy: each build, then the
driver (`app.cjs`) which starts the app in its own process group, waits for the declared port or, with none, for the local
address the app prints (never a scan), and stops it (SIGTERM, then SIGKILL after 10 s). What did not happen is a gap
with its cause and the last lines of the log: `build_failed`, `app_not_started` (it exited first), `not_ready` (its
port or printed address never answered within `READY` s), `port_not_declared` (no port, nothing printed),
`app_not_stopped` (a process of its group, or its port, outlived the stop); and, as for an observer, a service that did
not start (`service_unavailable`) and a step of the CI that failed or did not run (`ci_step_failed`,
`ci_step_not_run`).

With `explore` the driver is `explore.cjs` (plan task 11.3): headless Chromium from Playwright, `playwright-core` at
Daodan's pin (`PLAYWRIGHT`) with the browser Daodan carries in (`BROWSER`, its system libraries installed in the
preparation and kept for the run: `keep_root`), opens the app,
reads each page's controls from Playwright's accessibility tree, presses each once and keeps the functions of the
project that ran (`explore-<n>.json`, one file per app, beside `app-<n>.json`), and what a page shows of a login
(`login_wall.cjs`: the gap `login_not_passed`; no credential is given). Back come its counts (`explored`) and
its gaps; a run that wrote no file is `explore_failed` with the driver's reason. A start with a `pilot` (Electron's,
`premap/npm_start.py`) is launched, not started and waited for at a port: the pilot opens, in a window of an X server
(`SCREEN`), the program its words name on the folder they name, and one that opens no window is `app_not_started`. Tauri's runs
its words, the development command, which compiles the app and opens its window, and drives that window through WebKit's own
inspector (`webkit.cjs`). The pages seen are kept per folder
(`record`): a run that explores fewer folders keeps what an earlier run of the same snapshot saw in the others.
"""
from __future__ import annotations

import json
import posixpath
import shlex
from pathlib import Path

from daodan.core import preparation
from daodan.core.dynamic import javascript  # the archives of the browser's system libraries, as the observer reaches them
from daodan.core.dynamic import jvm as jvm_tests  # the programs of the JVM's build tools and what compiles a Maven build
from daodan.core.dynamic import python as python_tests  # the Python recorder carried in for Python apps (`T3.B.17`)
from daodan.core.dynamic import rust  # the standard library Daodan's Rust compiles against, as the observer carries it
from daodan.core.indexers import jvm  # the JDK, the build tools and the phases' head of the analyzer of the same languages
from daodan.core.indexers import typescript  # the image and the restores of the analyzer of the same languages

DRIVER = Path(__file__).with_name("app.cjs").resolve()
EXPLORER = Path(__file__).with_name("explore.cjs").resolve()
LOGIN_WALL = Path(__file__).with_name("login_wall.cjs").resolve()  # the explorer requires it beside itself
WEBKIT = Path(__file__).with_name("webkit.cjs").resolve()  # and this one, for a window of WebKitGTK
DRIVERS = (DRIVER, EXPLORER, LOGIN_WALL, WEBKIT)
PLAYWRIGHT = "1.64.1"  # playwright-core on npm: the pin of the observer's own proof
IN, T = preparation.IN, preparation.T
# The browser of the exploration is Daodan's own, at `PLAYWRIGHT`'s pin: downloaded once on this machine with its sha256
# and carried in (`preparation.fetched`, as Daodan's Node), never fetched by the container (plan step T3.B.32). Its
# version is that `playwright-core`'s `browsers.json` (chromium-headless-shell, revision 1248, Chrome for Testing
# 156.0.8078.4); its address the one that version's registry builds (`cftUrl`: cdn.playwright.dev, builds/cft/...), which
# answers with a redirect to storage.googleapis.com (chrome-for-testing-public): the download here follows it. Neither
# publishes a sha256: this one was computed on 29 November 2026. It is unpacked where the registry looks for it
# (`PLAYWRIGHT_BROWSERS_PATH`, `<name>_<revision>`); a test on Modal asks Playwright's own `install --dry-run` for both.
CHROME = "156.0.8078.4"
BROWSER = (f"https://cdn.playwright.dev/builds/cft/{CHROME}/linux64/chrome-headless-shell-linux64.zip",
           "c3e50596aef52c58f8fda3c6b3411c33d34c88b177b3ed1c2243359fd3b8ba20", "chrome-headless-shell-linux64.zip")
BROWSERS = f"{T}/ms-playwright"
SHELL = f"{BROWSERS}/chromium_headless_shell-1248"
OUT = "/daodan/out"
PY_SITE = f"{T}/py-site"  # sitecustomize.py that preloads python_record.py for Python apps (`T3.B.17`)
READY = 90  # the seconds an app has to answer on its port
BUILD = 900  # the seconds a build may take
EXPLORE = 900  # the seconds the exploration may take, beside its own cap (`explore.cjs`)
MEMORY = 4 * 2**30
ACTIVE = ("web", "webview")  # the surfaces the exploration runs (spec «Superfici attive»); the others wait
WEB = "web"  # the surface of a start that states none: the HTTP address it opens
DEFERRED = "ui_execution_deferred"  # the gap of a surface not run yet: `<DEFERRED>:<surface>`
FRONTIERS_GAP = "frontiers_not_observed"  # non-HTTP runtime frontiers are not auto-instrumented (`T3.B.18`–`T3.B.19`)
REMEDY = ("where the project also starts the folder on web or webview, set that command for the folder in the app: it "
          "runs instead")
TOOLCHAINS = ("node", "bun")  # the stated toolchains the preparation installs (`preparation.toolchains`, mise)
NODE_PROGRAMS = ("node", "npm", "npx")  # the programs of Daodan's Node (`preparation.NODE`, its `bin`)
COREPACK = tuple(manager for manager, spec in preparation.RESTORES.items()  # pnpm and Yarn, as their restores
                 if spec.get("before") == preparation.COREPACK)
MISE = ("bun",)  # the runners mise installs at the version the pre-map states: none of Daodan's own
JVM = {program: tool for tool, programs in jvm_tests.PROGRAMS.items() for program in programs}  # and the wrappers'
# The families of `preparation.RESTORES` a start is prepared for, plus `image` (built via BuildKit, run in the pod).
FAMILIES = ("node", "cargo", "go", "dotnet", "python", "gradle", "maven", "image")
# What compiles a JVM build in the preparation: a start compiles what it runs, and has `READY` seconds to answer.
# What a desktop app needs to show a window in a container: an X server with no screen and the libraries of GTK, from the
# image's archive beside those Playwright's `install-deps` brings (`benchmarks/webview`).
# Tauri's are the ones its documentation names for Debian (v2.tauri.app/start/prerequisites).
SCREEN = {"packages": {"electron": ("libgtk-3-0t64", "libnss3", "libgbm1", "libasound2t64"),
                       "tauri": ("libwebkit2gtk-4.1-dev", "build-essential", "curl", "wget", "file", "libxdo-dev", "libssl-dev",
                                 "libayatana-appindicator3-dev", "librsvg2-dev")}, "display": ":99"}
COMPILE = {"gradle": "gradle --no-daemon --console=plain classes", "maven": jvm_tests.COMPILE["maven"]}
OWN = ("cargo", "go", "dotnet")  # those whose manager is the start's own runner, restored in the app's folder


def family(entry: dict, record: dict) -> str | None:
    """The family of the restores (`preparation.RESTORES`) a start or a build runs in: `image` for a container image
    start (`premap/{compose,dockerfile}.py`), Node's for its own programs and Bun, Gradle's or Maven's for their
    programs and their wrappers (`JVM`), the family of the manager its runner is, else Python's where a Python folder
    of the pre-map (`python-project`) holds its folder (a program of that folder's environment: `python`, a
    framework's command, a script); None for another runner."""
    if entry.get("image"):
        return "image"
    runner = entry["runner"]
    if posixpath.basename(runner) in JVM:  # `./mvnw` in a person's command
        return JVM[posixpath.basename(runner)]
    if runner in NODE_PROGRAMS or runner in MISE:
        return "node"
    if runner in preparation.RESTORES:
        return preparation.RESTORES[runner].get("family", runner)
    from daodan.core import premap
    folder = posixpath.normpath(entry.get("root") or ".")
    held = {posixpath.normpath(root or ".") for root in premap.roots(record, ("python-project",))}
    return "python" if any(root == "." or folder == root or folder.startswith(root + "/") for root in held) else None


def chosen(record: dict) -> dict[str, dict]:
    """The start the exploration runs in each folder of the `starts` of `record`: the user's command
    (`commands.merged`), then the project's (`dynamic.rank`); `start` before `dev`/`run` before `image`. A command
    that is `proposto`, the assistant's or another author's, never runs until the person confirms it."""
    from daodan.core.commands import GRADES
    from daodan.core.dynamic import _start_priority, rank
    found: dict[str, dict] = {}
    for entry in sorted((entry for entry in record.get("starts", []) if entry.get("grade") != GRADES["assistant"]),
                        key=lambda entry: (rank(entry), _start_priority(entry))):
        found.setdefault(entry["root"], entry)
    return found


def _unprepared(entry: dict, toolchains: list[dict], kind: str | None) -> str | None:
    """Why the runner of a start or a build (its program) has no preparation here (see the module's docstring), None
    where it has one; `toolchains` the stated ones the preparation installs, `kind` its `family`."""
    runner = entry["runner"]
    if kind not in FAMILIES:
        return "the exploration has no preparation for it"
    if runner in MISE:
        if any(item.get("tool") == runner and preparation.EXACT.match(str(item.get("version") or ""))
               for item in toolchains):
            return None
        return (f"mise installs {runner} at the version the project states, and the pre-map states no exact {runner} "
                "version (a version file, `packageManager` or `engines`, as Renovate reads them)")
    return None


def _picked(record: dict, picked: list[dict]) -> dict[str, dict]:
    """The `starts` entry of each folder whose alternative (`dynamic.offered`) is among `picked`."""
    from daodan.core.dynamic import _same, slot, source
    found: dict[str, dict] = {}
    for entry in record.get("starts", []):
        named = {"kind": "starts", "root": slot(entry)[0], "source": source(entry),
                 "declared_in": entry.get("declared_in")}
        if any(_same(one, named) for one in picked):
            found.setdefault(entry["root"], entry)
    return found


def plan(record: dict, explore: bool = False, seeds: tuple[str, ...] = (), pages: list[dict] = (),
         units: list[dict] = (), picked: list[dict] | None = None,
         project: Path | str | None = None, choices: list[dict] | None = None) -> dict:
    """`{apps, gaps, roots, toolchains, explore, seeds, beside}` from the pre-map `record`: see the module's docstring. An
    app is the `starts` entry picked for a folder (`picked`, the step's `dynamic.picked`; None: the one `chosen`), with
    its `build` entry where it needs one; a folder not picked starts nothing and gives no gap for it. `beside`, what
    the CI gives the tests of the apps' folders (`_beside`), its gaps among the plan's; `seeds` are routes
    (paths) the exploration opens besides the app's root; `pages`, the framework rows of the entry points
    (`entry_points`), give each app the pages it opens too; `units`, the physical modules of the stack record
    (`technologies.derive`), the technologies that decide the surface of a start stating none (`surface`) and whose
    surface may not be run yet. An app carries the surface it runs on."""
    from daodan.core import premap
    from daodan.core.commands import GRADES
    from daodan.core.dynamic import rank  # the user's command, then the project's (`commands.merged`); a `proposto` one, never
    builds: dict[str, dict] = {}
    for entry in sorted((entry for entry in record.get("builds", []) if entry.get("grade") != GRADES["assistant"]),
                        key=rank):
        builds.setdefault(entry["root"], entry)
    preselected = chosen(record)
    starts = preselected if picked is None else _picked(record, picked)
    toolchains = [item for item in record.get("toolchains", []) if item.get("tool") in TOOLCHAINS]
    held = surfaces(units)
    unit_services: dict[str, list[str]] = {}
    for unit in units:
        if svcs := unit.get("services"):
            u_root = unit_root(unit)
            unit_services[u_root] = sorted({*unit_services.get(u_root, ()), *svcs})
    apps, gaps = [], []
    for root, entry in sorted(starts.items()):
        on = surface(entry, held)
        build = builds.get(root) if entry["needs_build"] else None
        unprepared = [(one, why) for one in (entry, build) if one
                      for why in [_unprepared(one, toolchains, family(one, record))] if why]
        if on not in ACTIVE:
            if entry.get("surface"):  # one its module decides is the module's gap (`_deferred`)
                gaps.append({"kind": f"{DEFERRED}:{on}", "root": root, "path": entry["declared_in"],
                             "detail": f"{entry['declared_in']} starts {root} on the {on} surface, which the "
                                       "exploration does not run yet: the app is not started", "remedy": REMEDY})
        elif unprepared:
            gaps += [{"kind": "start_runner_not_supported", "path": one["declared_in"], "runner": one["runner"],
                      "detail": f"{one['declared_in']} runs with {one['runner']}: {why}: the app is not started"}
                     for one, why in unprepared]
        elif entry["needs_build"] and build is None:
            gaps.extend({key: value for key, value in gap.items() if key != "source"}
                        for gap in record.get("gaps", [])
                        if gap.get("kind") == "build_command_missing" and gap.get("path") == _manifest(entry))
        else:
            kind = family(entry, record)
            norm_root = posixpath.normpath(root or ".")
            planned_entry = {**entry, "surface": on, "family": kind, **({"build": build} if build else {}),
                             "seeds": _pages(pages, root),
                             **({"services": unit_services[norm_root]} if norm_root in unit_services else {}),
                             **({"jvm": _jvm(record, root, kind)} if kind in JVM.values() else {})}
            if kind == "image" and not (planned_entry["image"].get("stages")):
                df = planned_entry["image"].get("dockerfile")
                ctx = planned_entry["image"].get("context") or "."
                match = next((b for b in record.get("docker_builds") or ()
                              if b.get("dockerfile") == df and (b.get("context") or ".") == ctx), None)
                if match and match.get("stages"):
                    planned_entry["image"] = {
                        **planned_entry["image"],
                        "stages": [{"name": st.get("name") or "",
                                    "commands": [{"line": c.get("line"), "original": c.get("original") or ""}
                                                 for c in st.get("commands") or () if isinstance(c.get("line"), int)]}
                                   for st in match["stages"]],
                    }
            apps.append(planned_entry)
            toolchains += [item for item in _stated(record, apps[-1]) if item not in toolchains]
    if not record.get("starts"):
        gaps.append({"kind": "no_start_command", "detail": "no file of the project declares a start (a start or dev "
                                                           "script, a binary, a main package, an executable project, a "
                                                           "Python script or application): nothing is explored"})
    gaps += [{key: value for key, value in gap.items() if key != "source"} for gap in record.get("gaps", [])
             if gap.get("kind") == "no_start_command"]
    # no gap of its modules where a start planned there states an active surface, nor for a folder left out that could
    # start on one; a start on the active surface its module decides leaves the module's other surfaces their gaps, and
    # an explicitly declared deferred target (e.g. Tauri mobile) keeps its gap beside an active desktop/web start.
    left_out = {posixpath.normpath(root or ".") for root, entry in preselected.items()
                if root not in starts and surface(entry, held) in ACTIVE}
    quiet = {posixpath.normpath(root or ".") for root, entry in starts.items() if entry.get("surface") in ACTIVE} | left_out
    gaps += _deferred(units, quiet) + _declared_deferred(record, units, left_out)
    beside = _beside(record, apps, project=project, choices=choices)
    node = any(one["family"] == "node" for one in apps)  # the project's Node restore, only for a Node start
    return {"apps": apps, "gaps": [*gaps, *beside.pop("gaps")],
            "roots": sorted(premap.roots(record, typescript.UNIT_KINDS, typescript.WORKSPACES)) if node else [],
            "toolchains": toolchains, "explore": explore, "seeds": list(seeds), "beside": beside}


def _jvm(record: dict, root: str, tool: str) -> dict:
    """The build a Gradle or Maven start runs in, as its tests' (`dynamic/jvm.py`): `{root, jdk, toolchains}`, the folder
    the outermost unit of the tool that holds the start's (`jvm.build_tools`), else the start's own, the toolchains
    stated for it and the JDK of them it runs on (`jvm.build_jdk`, None for the image's)."""
    folder = posixpath.normpath(root or ".")
    build = next((held for held, tools in jvm.build_tools(record).items() if tool in tools and jvm.inside(folder, held)),
                 "" if folder == "." else folder)
    stated = jvm.applying(jvm.for_tool(jvm.toolchains(record), tool), build)
    return {"root": build, "jdk": jvm.build_jdk({"root": build, "tool": tool}, stated), "toolchains": stated}


def _stated(record: dict, one: dict) -> list[dict]:
    """The toolchains the pre-map states for the family of the app `one` whose manager is its runner (`OWN`), which run
    it in place of Daodan's: the rustup file of its folder (`rust._toolchain`, as the Rust observer), else every one of
    the tool its restore needs (Go's, the .NET SDK, as their observers)."""
    stated = record.get("toolchains") or []
    if (crates := _crates(one)) is not None:
        from daodan.core.dynamic import rust
        return rust._toolchain(stated, crates)
    if one["family"] not in OWN:
        return []
    tool = preparation.RESTORES[one["family"]]["needs"][0]
    return [item for item in stated if item.get("tool") == tool]


def _beside(record: dict, apps: list[dict], project: Path | str | None = None,
            choices: list[dict] | None = None) -> dict:
    """What the project's CI gives the tests of the folder of an app of `apps`, which the app's run gets too, as an
    observer's (`container.beside`): `services` (`dynamic.services`), `env`, the variables of the jobs that declare
    them and of the test steps of those tests, and `steps`, those the jobs run before them (`dynamic.ci_steps`, for
    the pre-map's `tests` of the app's folder that a job of the CI runs: a `ci_steps` fact names them); `paths`, where
    each service is declared; `gaps`, what of it does not run as declared. When `project` or `choices` is given
    (`T3.B.35`), variables and CI pre-steps are resolved through `dynamic.variables_of` and `dynamic.resolve_env`:
    exact-folder CI wins over `.env.example`, choices override profile or single variables, `dotenv_env` names only
    selected `.env` entries, and `user_vars` names (never values) of locally kept user-written variables. Nothing
    without an app."""
    from daodan.core import commands, container, dynamic
    from daodan.core.dynamic import _service_paths, ci_steps, services
    if not apps:
        return {"services": [], "env": {}, "steps": [], "paths": {}, "gaps": []}
    folders = {posixpath.normpath(one["root"] or ".") for one in apps}
    ran = {item.get("tests") for item in record.get("ci_steps") or ()}
    declared = services(record)
    stepped = ci_steps(record, [test for test in record.get("tests") or () if test.get("declared_in") in ran
                                and posixpath.normpath(test.get("root") or ".") in folders])
    if project is None and choices is None:
        return {"services": declared["services"], "env": {**declared["env"], **stepped["env"]}, "steps": stepped["steps"],
                "paths": _service_paths(record), "gaps": [*declared["gaps"], *stepped["gaps"]]}
    try:
        tracked = container.tracked(Path(project)) if project is not None else {}
    except (container.Gap, OSError):
        tracked = {}
    all_user = commands.env_values(str(Path(project).resolve())) if project is not None else {}
    env: dict[str, str] = {}
    dotenv_env: list[tuple[str, str]] = []
    user_vars: list[tuple[str, str]] = []
    chosen_steps: list[dict] = []
    explicit_steps = False
    for one in apps:
        root = posixpath.normpath(one["root"] or ".")
        c = dynamic._slot_choice(choices, "starts", root)
        uvals = all_user.get(commands.env_slot_key("starts", root)) or {}
        ex_files = dynamic._example_files(project, root, tracked=tracked)
        bundle = dynamic.variables_of(record, project, "starts", root, choice=c, user_values=uvals, tracked=tracked)
        resolved = dynamic.resolve_env(bundle, record, uvals, ex_files)
        env.update(resolved["env"])
        for pair in resolved["dotenv_env"]:
            if pair not in dotenv_env:
                dotenv_env.append(pair)
        for var_name in sorted(resolved["secret_env"]):
            if (root, var_name) not in user_vars:
                user_vars.append((root, var_name))
        if c and "ci_steps" in c:
            explicit_steps = True
        for st in resolved["steps"]:
            if st not in chosen_steps:
                chosen_steps.append(st)
    out = {"services": declared["services"], "env": env,
           "steps": chosen_steps if explicit_steps else (chosen_steps or stepped["steps"]),
           "paths": _service_paths(record), "gaps": [*declared["gaps"], *stepped["gaps"]],
           "dotenv_env": dotenv_env}
    if user_vars:
        out["user_vars"] = user_vars
    return out


def _surfaces() -> dict[str, list[str]]:
    """The surfaces of each technology whose registry entry decides some (`registry_build.SURFACES`: one, or the list of
    those it targets), read from the registry."""
    from daodan.core import service_registry
    return {entry["id"]: [entry["surface"]] if isinstance(entry["surface"], str) else list(entry["surface"])
            for entry in service_registry.load()["entries"] if entry.get("surface")}


def surfaces(units: list[dict]) -> dict[str, list[str]]:
    """The surfaces the technologies of each module of `units` decide (`_surfaces`), by the module's folder
    (`unit_root`): the active ones first, in `ACTIVE`'s order."""
    known = _surfaces() if units else {}
    held: dict[str, list[str]] = {}
    for unit in units:
        found = {one for ident in unit.get("technologies") or () for one in known.get(ident, ())}
        held.setdefault(unit_root(unit), sorted(found, key=lambda one: ((*ACTIVE, one).index(one), one)))
    return held


def surface(entry: dict, held: dict[str, list[str]]) -> str:
    """The surface a start runs on: the one it states, else the first its module decides (`surfaces`, `held`: the
    module of its exact folder), else `web`."""
    found = held.get(posixpath.normpath(entry.get("root") or "."))
    return entry.get("surface") or (found[0] if found else WEB)


def unit_root(unit: dict) -> str:
    """The folder of a module of the stack record (`technologies.derive`), `.` the project's root: a physical module is
    one folder (`module_derive`). A start or a test belongs to the module of its exact folder (`plan._alternatives`)."""
    return posixpath.normpath((unit.get("paths") or ["."])[0])


def _deferred(units: list[dict], started: set[str]) -> list[dict]:
    """The gap of each technology of a module of `units` whose surface is not `ACTIVE`, but in the folders `started`
    (`plan`): with the module, the technology and the file that declares it."""
    known = _surfaces() if units else {}
    gaps = []
    for unit in units:
        root = unit_root(unit)
        if root in started:
            continue
        for ident in unit.get("technologies") or ():
            for surface in known.get(ident, ()):
                if surface in ACTIVE:
                    continue
                site = (unit.get("technology_evidence") or {}).get(ident) or {}
                where = f"in {site['path']}" if site.get("path") else "in its files"
                gaps.append({"kind": f"{DEFERRED}:{surface}", "root": root, "module": unit.get("id"),
                             "technology": ident, **{key: site[key] for key in ("path", "line") if site.get(key)},
                             "detail": f"the module {unit.get('name') or root} declares {ident} {where}, whose "
                                       f"{surface} surface the exploration does not run yet: its {surface} interface "
                                       "is not explored", "remedy": REMEDY})
    return gaps


def _declared_deferred(record: dict, units: list[dict], left_out: set[str]) -> list[dict]:
    """The gap of each declared platform target (`record["targets"]`, e.g. Tauri mobile) whose surface is not `ACTIVE`,
    unless its folder was explicitly left out (`left_out`): carries module when known, technology and declaring path."""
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
        gaps.append({"kind": f"{DEFERRED}:{on}", "root": root,
                     **({"module": unit["id"]} if unit.get("id") else {}),
                     "technology": ident, **({"path": path} if path else {}),
                     "detail": f"the module {unit.get('name') or root} declares {ident} {where}, whose "
                               f"{on} surface the exploration does not run yet: its {on} interface is not explored",
                     "remedy": REMEDY})
    return gaps


def _pages(rows: list[dict], root: str) -> list[str]:
    """The pages the sources declare (the rows marked `page`) in the app's folder, as the paths the exploration opens besides `/`;
    a pattern (a `schema` with a `{}`) or a route with no single schema is not a page to open, and an endpoint is not a page."""
    return sorted({row["path"] for row in rows if row.get("page")
                   and isinstance(row.get("schema"), str) and "{}" not in row["schema"]
                   and (root == "." or row["site"].startswith(f"{root}/"))})


def _manifest(entry: dict) -> str:
    return entry["declared_in"].partition("#")[0]


def _command(entry: dict) -> str:
    """The command's words (`argv`) as one shell line: joined, never split; for an image start, its declaration."""
    if entry.get("argv"):
        return shlex.join(entry["argv"])
    image = entry.get("image") or {}
    if image.get("compose_service"):
        return f"image:{image['compose_service']}"
    return f"image:{image.get('dockerfile') or entry.get('declared_in') or 'Dockerfile'}"


def _piloted(planned: dict) -> list[dict]:
    """The planned apps a pilot of the explorer launches (`pilot`), in a window."""
    return [one for one in planned["apps"] if one.get("pilot")]


def _crates(one: dict) -> str | None:
    """The folder of the Cargo package of an app: a Cargo start's own, a Tauri app's `src-tauri`; None for another."""
    root = posixpath.normpath(one["root"] or ".")
    if one.get("pilot") == "tauri":
        return posixpath.normpath(posixpath.join(root, "src-tauri"))
    return root if one.get("family") == "cargo" else None


def _windowed(planned: dict) -> list[str]:
    """The preparation's lines of the apps a pilot launches: the X server and its libraries (`SCREEN`), then each Electron package's
    own installer of its binary (`electron/install.js`, its `install-electron` command), which the restore leaves out; the
    hosts it asks (GitHub's) are the person's to answer, as any other."""
    if not _piloted(planned):
        return []
    apt = 'apt-get -o Acquire::http::Proxy="$HTTP_PROXY" -o Acquire::Languages=none'  # the install says what it weighs
    lines = [f"{{ export DEBIAN_FRONTEND=noninteractive && {apt} -qq update && {apt} -q install -y --no-install-recommends"
             f" {' '.join(dict.fromkeys(['xvfb', *(name for one in _piloted(planned) for name in SCREEN['packages'][one['pilot']])]))} ; }} >&2"
             " || echo 'DAODAN-MISSING xvfb@ubuntu the X server or its libraries did not install (prepare.log)' >&2"]
    find = "node -p \"require.resolve('electron/install.js', { paths: [process.cwd()] })\""
    return lines + [f"( cd {_folder(one['root'])} && node \"$({find})\" ) >&2"
                    " || echo 'DAODAN-MISSING electron@project its binary did not install (prepare.log)' >&2"
                    for one in _piloted(planned) if one["pilot"] == "electron"]


def _chains(planned: dict) -> dict:
    return preparation.toolchains([item for item in planned.get("toolchains") or ()
                                   if preparation.EXACT.match(str(item.get("version") or ""))])


def _folder(root: str) -> str:
    return shlex.quote(posixpath.normpath(posixpath.join("/work", root)))


def _managers(planned: dict) -> list[tuple[str, str]]:
    """`(root, manager)` for each start and build of the planned apps that corepack runs (`COREPACK`), in order."""
    return list(dict.fromkeys((one["root"], run["runner"]) for one in planned["apps"]
                              for run in (one, one.get("build")) if run and run["runner"] in COREPACK))


def _packaged(project: Path, folder: str) -> bool:
    """Whether the Python folder has a build configuration its install runs: a `setup.py`, or a `pyproject.toml` with a
    `[build-system]` table (PEP 518, read with `tomllib`)."""
    import tomllib
    if (project / folder / "setup.py").is_file():
        return True
    try:
        return "build-system" in tomllib.loads((project / folder / "pyproject.toml").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False


def _restored(project: Path, planned: dict) -> dict:
    """What the preparation adds for the apps of the families other than Node's (see the module's docstring), as their
    observers prepare their tests: `{setup, lines, files, hosts, paths}`, `setup` the lines of Daodan's toolchains the
    pre-map states no exact version of (`preparation.NEEDS`, by the managers' `needs`), `lines` the restores and the
    installs, `paths` the shell word of the folder of each Python app's programs, by its root."""
    stated = {item.get("tool") for item in planned.get("toolchains") or ()
              if preparation.EXACT.match(str(item.get("version") or ""))}
    restores: dict[str, list[str]] = {}
    installs, paths, held = [], {}, None
    builds = {(one["jvm"]["root"], one["family"]): one["jvm"] for one in planned["apps"] if "jvm" in one}
    chains = [jvm.jdks(build["jdk"], build["toolchains"]) for build in builds.values()]
    for one in planned["apps"]:
        kind, root = one.get("family", "node"), posixpath.normpath(one["root"] or ".")
        if one.get("pilot") == "tauri":  # its Node restore is the plan's (`roots`); its crates are Cargo's
            kind, root = "cargo", _crates(one)
        if kind in OWN:
            restores.setdefault(kind, [])
            if root not in restores[kind]:
                restores[kind].append(root)
        elif kind == "python":
            if held is None:  # the files the restore reads, its lockfiles too (`preparation.perimeter_files`)
                held = preparation.python_environments(preparation.perimeter_files(project))
            env = preparation.python_environment(held, root)
            if env is None:
                continue  # no environment above it: the start runs on the image's own, and its log says what is missing
            python = preparation.python_interpreter(env, held[env], "/work")
            paths[one["root"]] = f'"$(dirname {python})"'
            folders = restores.setdefault(held[env], [])
            if env not in folders:
                folders.append(env)
                if _packaged(project, env):  # project code (its build backend): the preparation's, with the registries
                    installs.append(f"uv pip install -q --python {python} --no-deps -e {_folder(env)}"
                                    f" > {preparation.LOG} 2>&1 || {{ printf 'DAODAN-RESTORE-FAILED uv %s\\n'"
                                    f" {shlex.quote(env)}; tail -n 30 {preparation.LOG}; echo DAODAN-RESTORE-END; }} >&2")
    needs = sorted({need for manager in restores for need in preparation.RESTORES[manager].get("needs", ())} - stated)
    tools = preparation.setup(needs)
    # Daodan's rustc and cargo compile against the standard library the Rust observer carries (`rust.RUST_STD`)
    std = "rust" in needs
    venvs = any(preparation.RESTORES[manager].get("family") == "python" for manager in restores)
    return {"setup": [*tools["lines"], *([rust.STD_SETUP] if std else [])],
            "files": [*tools["files"], *([rust.RUST_STD] if std else [])],
            "lines": [*([f"mkdir -p {preparation.VENVS}"] if venvs else []),
                      *(preparation.restore(manager, folders) for manager, folders in restores.items()), *installs],
            "hosts": (*tools["hosts"], *(host for manager in restores for host in preparation.RESTORES[manager]["hosts"]),
                      *(host for (root, tool), chain in zip(builds, chains)
                        for host in (*jvm.registries(Path(project) / root), *preparation.RESTORES[tool]["hosts"],
                                     *chain["hosts"]))),
            "paths": paths, "gaps": [gap for chain in chains for gap in chain["gaps"]],
            "jvm": [_jvm_prepared(root, tool, build, chain)
                    for ((root, tool), build), chain in zip(builds.items(), chains)],
            "jvm_files": [file for chain in chains for file in chain["files"]], "builds": list(builds)}


def _major(build: dict) -> int:
    return preparation.jdk_major(build["jdk"]["version"]) if build["jdk"] else jvm.JDK


def _jvm_prepared(root: str, tool: str, build: dict, chain: dict) -> str:
    """The preparation of a JVM build, a script of its own (`jvm.script`: its head works in the build's folder and ends
    alone): the JDKs, the build tool the project asks for, the restore, then the compile a start needs. What fails says
    so in the log, and the start itself then says what is missing."""
    body = f"{preparation.restore(tool, ['.'])}\nstep compile {COMPILE[tool]}\n"
    script = jvm.script("prepare", body, setup="".join(f"{line}\n" for line in chain["lines"]), jdk=_major(build),
                        root=root)
    return f"bash -c {shlex.quote(script)}"


def _jvm_started(build: dict, line: str) -> str:
    """`line`, which starts an app of a JVM build, under the head its preparation ran under (`jvm.script`) and Java's
    proxy settings: the declared words run as written, not offline, so what they resolve past the restore goes through
    the run's proxy. Gradle's daemon, which would outlive the start, is off by its own property."""
    body = (f"{jvm.ON_PATH}\n{preparation.JAVA_PROXY}\nexport JAVA_TOOL_OPTIONS"
            f' GRADLE_OPTS="${{GRADLE_OPTS:-}} -Dorg.gradle.daemon=false"\n{line}\n')
    script = jvm.script("execute", body, jdk=_major(build), root=build["root"])
    return f"DAODAN_OUT={OUT} bash -c {shlex.quote(script)}"


def _recorded(one: dict) -> str | None:
    """Which interval call recorder wraps an explored app (`T3.B.17`): `javascript` for non-Bun Node apps, `python`
    for Python apps; None for desktop pilots and other runtimes."""
    if one.get("pilot"):
        return None
    kind = one.get("family", "node")
    if kind == "node" and one.get("runner") != "bun":
        return "javascript"
    return "python" if kind == "python" else None


def _recorder_env(kind: str, number: int) -> dict[str, str]:
    """Environment injected into the started app process by `app.cjs` (`DAODAN_APP_ENV`) so only the project's app,
    never Playwright's driver, runs under the recorder."""
    intervals = f"{OUT}/intervals-{number}"
    if kind == "javascript":
        return {"NODE_OPTIONS": f"--require {IN}/{javascript.RECORDER.name}", "DYN_ROOT": "/work",
                "DYN_BABEL": javascript.CORE, "DYN_OUT": f"{OUT}/server-{number}-%p.json",
                "DYN_INTERVAL_DIR": intervals}
    return {"PYTHONPATH": PY_SITE, "DYN_ROOT": "/work", "DYN_OUT": f"{OUT}/server-{number}-%p.json",
            "DYN_INTERVAL_DIR": intervals}


def scripts(planned: dict, restores: list[str], own: dict | None = None) -> tuple[str, str]:
    """The preparation's script and the execution's: `restores` are the lines of the project's own Node restore, `own`
    what the other families add (`_restored`)."""
    own = own or {"setup": [], "lines": [], "paths": {}, "jvm": []}
    chains = _chains(planned)
    explore = bool(planned.get("explore"))
    recorders = {_recorded(one) for one in planned["apps"]} - {None} if explore else set()
    managers = _managers(planned)
    # pnpm and Yarn as the restores run them (`preparation.COREPACK_INSTALL`), with corepack's own shims on the path
    # (`corepack enable`) so the declared words run as written, and each folder's manager (its `packageManager`, else
    # corepack's default) fetched in the preparation: the execution fetches none
    corepack = [f"{{ {preparation.COREPACK_INSTALL}; {preparation.COREPACK};"
                f" corepack enable --install-directory {T}/bin {' '.join(sorted({m for _, m in managers}))} ; }} >&2",
                *(f"( cd {_folder(root)} && {manager} --version ) >&2" for root, manager in managers)] \
        if managers else []
    # the browser Daodan carries in (`BROWSER`), unpacked where Playwright's registry looks, and its system libraries
    # with Playwright's own `install-deps`, from the image's archive as its sources name it, plain HTTP through the
    # proxy's apt path (`javascript.ARCHIVES`), as the observer's (`javascript.scripts`)
    npm_packages = " ".join([f"playwright-core@{PLAYWRIGHT}",
                             *([f"@babel/core@{javascript.BABEL}"] if "javascript" in recorders else [])])
    browser = [f"{{ npm install -g --prefix {T}/npm --ignore-scripts --no-audit --no-fund --loglevel=error"
               f" {npm_packages} ; }} >&2",
               f"{{ mkdir -p {SHELL} && unzip -q -o {IN}/{BROWSER[2]} -d {SHELL} && rm -f {IN}/{BROWSER[2]}"
               f" && touch {SHELL}/INSTALLATION_COMPLETE"
               f" && node {T}/npm/lib/node_modules/playwright-core/cli.js install-deps chromium ; }} >&2"
               f" || echo 'DAODAN-MISSING chromium-headless-shell@{CHROME} the browser or its system libraries did"
               " not install (prepare.log)' >&2"]
    # Node for the driver and the browser, whatever the apps' families; then the other families' toolchains and restores
    prepare = ["set -u", f'mkdir -p {T}/bin "$HOME"', *preparation.setup(["node"])["lines"], *own["setup"],
               *chains["lines"], *(browser if explore else []), "cd /work || exit 70", *restores, *corepack, *own["lines"],
               *own["jvm"], *_windowed(planned)]
    execute = ["set -u", f"mkdir -p {OUT}", *([preparation.COREPACK] if managers else []),
               *([f"export DAODAN_PLAYWRIGHT={T}/npm/lib/node_modules/playwright-core"] if explore else []),
               *([f"Xvfb {SCREEN['display']} -screen 0 1280x800x24 -nolisten tcp > {OUT}/xvfb.log 2>&1 &",
                  f"export DISPLAY={SCREEN['display']}",
                  f"for i in $(seq 50); do [ -e /tmp/.X11-unix/X{SCREEN['display'][1:]} ] && break; sleep 0.1; done"]
                 if _piloted(planned) else [])]
    for idx, one in enumerate(planned["apps"]):
        number = one.get("_index", idx)
        folder = _folder(one["root"])
        execute.append("s=$(date +%s); c=0")
        if one.get("build") and not one.get("image"):
            execute += [f"( cd {folder} && timeout -k 30 {BUILD} {_command(one['build'])} ) > {OUT}/build-{number}.log "
                        "2>&1; c=$?", f'echo "DAODAN-APP {number} build $c $(( $(date +%s) - s ))"']
        port = one["port"] or "-"
        seeds = sorted({*(planned.get("seeds") or ()), *one.get("seeds", ())})
        driver, more = (EXPLORER, f" {shlex.quote(json.dumps(seeds))}") if explore else (DRIVER, "")
        more += f" {one['pilot']}" if one.get("pilot") and explore else ""
        path = f'PATH={own["paths"][one["root"]]}:"$PATH" ' if one["root"] in own["paths"] else ""  # its environment's
        rec = _recorded(one) if explore else None
        if rec == "python":
            execute.append(f"{path}python3 {IN}/{python_tests.RECORDER.name} site {PY_SITE} >/dev/null 2>&1 || true")
        app_env = f"DAODAN_APP_ENV={shlex.quote(json.dumps(_recorder_env(rec, number)))} " if rec else ""
        ready = READY + (BUILD if one.get("pilot") == "tauri" else 0)  # its development command compiles first
        cmd_word = "--pod" if one.get("image") else _command(one)
        # the driver is Daodan's, under Daodan's Node: the project's own, which may be older, is the app's alone (PATH)
        line = (f"{path}{app_env}timeout -k 30 {(EXPLORE if explore else 0) + ready + 60} {T}/node/bin/node {IN}/{driver.name} {OUT} {number} "
                f"{folder} {port} {ready} {shlex.quote(cmd_word)}{more} > {OUT}/driver-{number}.log 2>&1")
        execute += ['if [ "$c" = 0 ]; then', f"  {_jvm_started(one['jvm'], line) if 'jvm' in one else line}",
                    f'  echo "DAODAN-APP {number} exit $? $(( $(date +%s) - s ))"', "fi"]
    return "\n".join([*prepare, "exit 0"]) + "\n", "\n".join([*execute, "exit 0"]) + "\n"


def _text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _marks(log: str) -> dict[tuple[int, str], str]:
    """The execution's own marks in its log, `DAODAN-APP <app> build|exit <code> <seconds>`: `{(app, kind): code}`."""
    marks = {}
    for line in log.splitlines():
        parts = line.split()
        if len(parts) == 5 and parts[0] == "DAODAN-APP" and parts[1].isdigit() and parts[2] in ("build", "exit"):
            marks[(int(parts[1]), parts[2])] = parts[3]
    return marks


def _tail(text: str) -> str:
    return " | ".join(line.strip() for line in text.strip().splitlines()[-8:])[-600:]


def _outcome(one: dict, number: int, built: str | None, ended: str, back: Path, explore: bool = False) \
        -> tuple[dict, list[dict]]:
    """One app's entry and its gaps, from the build mark (`built`: its exit code), the driver's file and the run's end."""
    entry = {key: one[key] for key in ("root", "mode", "declared_in")}
    command = f"{_command(one)} in {one['root']}"

    def gap(kind: str, detail: str) -> list[dict]:
        return [{"kind": kind, "path": one["declared_in"], "detail": detail}]

    if built not in (None, "0"):
        return {**entry, "state": "not_started"}, gap(
            "build_failed", f"{_command(one['build'])} in {one['root']} exited with code {built}: "
                            f"{_tail(_text(back / f'build-{number}.log'))}")
    try:
        found = json.loads((back / f"app-{number}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {**entry, "state": "not_started"}, gap(
            "app_not_started", f"{command}: the driver wrote nothing ({ended}): "
                              f"{_tail(_text(back / f'driver-{number}.log'))}")
    state, tail = found.get("state"), found.get("tail") or ""
    if state == "not_launched":  # a pilot's (`explore.cjs`): it waits for a window, not a port
        return {**entry, "state": "not_started"}, gap("app_not_started", f"{command} opened no window: {tail}")
    if state == "exited":
        why = f"exited with code {found.get('exit')}" if found.get("exit") is not None \
            else f"was ended by {found.get('signal')}"
        return {**entry, "state": "not_started"}, gap(
            "app_not_started", f"{command} {why} before its port answered: {tail}")
    if state == "not_ready":
        where = f"its port {one['port']}" if one["port"] else f"the address it printed ({found.get('port')})"
        return {**entry, "state": "not_started"}, gap(
            "not_ready", f"{command}: {where} did not answer in {READY} s: {tail}")
    if state == "no_address":
        return {**entry, "state": "not_started"}, gap(
            "port_not_declared", f"{command} declares no port and printed no local address in {READY} s, and Daodan "
                                 f"scans no port: {tail}")
    entry.update(state="ready", address=found.get("address"), port=found.get("port"), seconds=found.get("seconds"),
                 stopped=found.get("stopped"))
    gaps = []
    left = found.get("left") or []
    if left:
        gaps += gap("app_not_stopped", f"{command}: {len(left)} outlived the stop: {'; '.join(left)}")
    if explore:
        try:
            explored = json.loads((back / f"explore-{number}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            gaps += gap("explore_failed", f"{command} is up and the exploration wrote nothing: "
                                          f"{found.get('between_error') or _tail(_text(back / f'driver-{number}.log'))}")
        else:
            entry["explored"] = explored["totals"]
            gaps += [{"path": one["declared_in"], **item} for item in explored.get("gaps", [])]
    return entry, gaps


def _examples(project: Path, apps: list[dict]) -> list[tuple[str, str]]:
    """The test values of the apps: every variable of the example `.env` files (`.env.example`, `.env.local.sample`)
    that Git tracks in an app's own folder, as `(\"*\", file)` for `container.run_in_container`. They are what the project
    publishes: no secret (D-291) and nothing of Daodan's own. A `.env` or `.env.development` is not one, and a project
    outside Git has none."""
    from daodan.core import container
    tracked = container.tracked(project)
    folders = {"" if one["root"] == "." else one["root"] for one in apps}
    return [("*", path) for path in sorted(tracked)
            if container.example(posixpath.basename(path)) and posixpath.dirname(path) in folders]


def _image_service(number: int, one: dict, tag: str, port: int, beside_env: dict,
                   sibling_names: list[str]) -> dict:
    """A `container.beside` service spec for a project image built via BuildKit (`T3.B.25`), run in the exploration
    pod on `port` after its sibling Compose services settle."""
    spec = one["image"]
    ep = spec.get("entrypoint")
    ep_list = [str(w) for w in ep] if isinstance(ep, list) else [str(ep)] if ep else []
    cmd = spec.get("command")
    cmd_list = [str(w) for w in cmd] if isinstance(cmd, list) else shlex.split(str(cmd)) if cmd else []
    binds = [(str(b), *str(b).split(":")[:2]) for b in spec.get("binds") or ()]
    files = [[posixpath.normpath(src), dst] for _, src, dst in binds
             if src and not posixpath.isabs(src) and src.split("/")[0] != ".."]
    return {
        "name": f"daodan-app-{number}",
        "image": tag,
        "local_image": True,
        "proxied": True,
        "host": "localhost",
        "env": {**(spec.get("env") or {}), **beside_env},
        "args": ["--entrypoint", ep_list[0]] if ep_list else [],
        "command": [*ep_list[1:], *cmd_list],
        "wait": "ports",
        "ports": [str(port)],
        "wait_seconds": READY,
        **({"after": {name: "service_healthy" for name in sibling_names}} if sibling_names else {}),
        **({"files": files} if files else {}),
        **({"dotenv": dict(spec["dotenv"])} if spec.get("dotenv") else {}),
    }


def _merge_services(base: list[dict], extra: list[dict]) -> list[dict]:
    """Merge pod service specs by name, keeping extra aliases if a service name already exists."""
    merged = list(base)
    by_name = {svc["name"]: idx for idx, svc in enumerate(merged)}
    for svc in extra:
        if svc["name"] in by_name:
            idx = by_name[svc["name"]]
            existing = merged[idx]
            aliases = list(dict.fromkeys([*(existing.get("aliases") or ()), *(svc.get("aliases") or ()), svc["name"]]))
            merged[idx] = {**existing, "aliases": aliases}
        else:
            by_name[svc["name"]] = len(merged)
            merged.append(svc)
    return merged


def observe(project: Path, planned: dict, out_dir: Path, engine=None) -> dict:
    """The planned apps in one container run over a copy of `project`, read back from `out_dir`:
    `{state, apps, gaps}`, `state` `ran`, `gap` (no container: `cause`, `remedy`) or `failed` (the preparation or the
    engine failed: `cause`, `remedy`). The run starts within `container.beside` with the plan's `beside`; image starts
    (`one["image"]`) are built first via BuildKit rootless (`container.build_image`) and started in the exploration pod
    with their sibling Compose services (`T3.B.25`). A host the proxy refused that the user has yet to answer (mise's
    downloads, container registries: `egress`) is the `approval_required` gap, whatever the run's end."""
    import contextlib
    from daodan.core import container
    from daodan.core import node_preparation
    import shutil
    from daodan.core.dynamic import APP, _service_gaps, _step_gaps, services as plan_services
    project, out_dir = Path(project).resolve(), Path(out_dir)
    shutil.rmtree(out_dir / Path(OUT).name, ignore_errors=True)  # a former run's outputs are not this one's
    for phase in ("prepare", "execute"):
        (out_dir / f"{phase}.log").unlink(missing_ok=True)
    for old in out_dir.glob("build-*.log"):
        old.unlink(missing_ok=True)
    unrun = list(planned.get("gaps") or ())
    if not planned["apps"]:
        return {"state": "ran", "apps": [], "gaps": unrun}
    beside = planned.get("beside") or {}
    has_images = any(one.get("image") for one in planned["apps"])
    built_images: list[tuple[str, str | None]] = []
    pre_outcomes: dict[int, tuple[dict, list[dict]]] = {}
    build_gaps: list[dict] = []
    extra_services: list[dict] = []
    extra_paths: dict[str, str] = {}
    runnable_apps: list[dict] = []
    eng = engine

    with contextlib.ExitStack() as stack:
        if has_images:
            try:
                eng = stack.enter_context(container.lease(engine))
            except container.Gap as gap:
                return {"state": "gap", "cause": gap.cause, "remedy": gap.remedy, "apps": [], "gaps": unrun}

            def _cleanup_built() -> None:
                for tag, reg in built_images:
                    try:
                        container.remove_image(eng, tag, reg)
                    except (OSError, RuntimeError):
                        pass

            stack.callback(_cleanup_built)
            for number, one in enumerate(planned["apps"]):
                if not one.get("image"):
                    runnable_apps.append({**one, "_index": number})
                    continue
                img_spec = one["image"]
                df_rel = img_spec.get("dockerfile") or one.get("declared_in") or "Dockerfile"
                built = container.build_image(project, img_spec, out_dir=out_dir, engine=eng, timeout=BUILD,
                                              memory=MEMORY, keep_engine=True, log_name=f"build-{number}.log")
                build_gaps += list(built.get("gaps") or ())
                if built["state"] == "gap":
                    return {"state": "gap", "cause": built["cause"], "remedy": built["remedy"], "apps": [],
                            "gaps": [*unrun, *build_gaps]}
                entry_base = {key: one[key] for key in ("root", "mode", "declared_in")}
                if built["state"] != "built":
                    if built.get("asked"):
                        pre_outcomes[number] = ({**entry_base, "state": "not_started"}, [])
                    else:
                        line = built.get("line")
                        where = f"{df_rel}:{line}" if line else df_rel
                        cause = built.get("cause") or "image build failed"
                        pre_outcomes[number] = ({**entry_base, "state": "not_started"}, [{
                            "kind": "image_build_failed", "path": df_rel,
                            **({"line": line} if line is not None else {}),
                            "detail": f"{where}: image build failed: {cause}",
                        }])
                    continue
                tag = built["image"]
                built_images.append((tag, built.get("registry_entry")))
                port = one.get("port") or (built["exposed_ports"][0] if built.get("exposed_ports") else None)
                if not port:
                    pre_outcomes[number] = ({**entry_base, "state": "not_started"}, [{
                        "kind": "image_port_missing", "path": one["declared_in"],
                        "detail": f"{one['declared_in']} ({df_rel}) declares no port (no Compose ports, no Dockerfile "
                                  "EXPOSE): set a port for it in the App or expose one to explore it",
                    }])
                    continue
                sibling_names: list[str] = []
                if img_spec.get("services"):
                    sib = plan_services({"services": img_spec["services"]})
                    build_gaps += list(sib["gaps"])
                    for raw_sib in img_spec["services"]:
                        extra_paths.setdefault(raw_sib["name"], raw_sib["declared_in"])
                    extra_services = _merge_services(extra_services, sib["services"])
                    sibling_names = [s["name"] for s in sib["services"]]
                app_svc = _image_service(number, one, tag, int(port), beside.get("env") or {}, sibling_names)
                extra_services = _merge_services(extra_services, [app_svc])
                runnable_apps.append({**one, "_index": number, "port": int(port), "_service": app_svc["name"]})
        else:
            runnable_apps = list(planned["apps"])

        if not runnable_apps:
            ordered_apps, ordered_gaps = [], [*unrun, *build_gaps]
            for number in range(len(planned["apps"])):
                entry, own = pre_outcomes[number]
                ordered_apps.append(entry)
                ordered_gaps += own
            return {"state": "ran", "apps": ordered_apps, "gaps": ordered_gaps}

        run_plan = {**planned, "apps": runnable_apps} if has_images else planned
        if "dotenv_env" in beside:
            dotenv_env = [tuple(pair) for pair in beside["dotenv_env"]]
        elif beside.get("env"):
            # Direct observe() without plan(..., project=...): default profile is CI when CI gives values, so `.env.example`
            # placeholders never silently override CI (`T3.B.35`).
            dotenv_env = []
        else:
            dotenv_env = _examples(project, runnable_apps)
        secret_env: dict[str, str] = {}
        if beside.get("user_vars"):
            from daodan.core import commands
            all_user = commands.env_values(str(project))
            for root, var_name in beside["user_vars"]:
                val = (all_user.get(commands.env_slot_key("starts", root)) or {}).get(var_name)
                if val is not None:
                    secret_env[var_name] = val
        restored = typescript._prepared(project, run_plan.get("roots") or ())
        restore_lines, shared = node_preparation.options(restored, run_plan.get("toolchains") or (), ())
        others = _restored(project, run_plan)  # the other families (`_restored`)
        prepare, execute = scripts(run_plan, restore_lines, others)
        chains = _chains(run_plan)
        explore = bool(run_plan.get("explore"))
        recorders = {_recorded(one) for one in runnable_apps} - {None} if explore else set()

        def inputs() -> dict:
            return {f"{IN}/{DRIVER.name}": DRIVER,
                    **({**{f"{IN}/{path.name}": path for path in DRIVERS}, f"{IN}/{BROWSER[2]}": preparation.fetched(*BROWSER),
                        **({f"{IN}/{javascript.RECORDER.name}": javascript.RECORDER} if "javascript" in recorders else {}),
                        **({f"{IN}/{python_tests.RECORDER.name}": python_tests.RECORDER} if "python" in recorders else {})}
                       if explore else {}),
                    **{path: file for root, tool in others["builds"]
                       for path, file in jvm.builders(project / root, tool).items()},
                    **{f"{IN}/{name}": preparation.fetched(url, digest, name)
                       for url, digest, name in dict.fromkeys((preparation.NODE, *chains["files"], *others["files"],
                                                               *others["jvm_files"]))}}

        all_services = _merge_services(beside.get("services") or [], extra_services)
        all_paths = {**(beside.get("paths") or {}), **extra_paths}
        with container.beside(all_services, beside.get("env") or {}, beside.get("steps") or []) as said:
            result = container.run_in_container(
                project, ["sh", "-c", execute], image=typescript.IMAGE, out_dir=out_dir, prepare=["sh", "-c", prepare],
                outputs=[OUT], env={**preparation.ENV, "TERM": "dumb", "CI": "true",
                                    **({"PLAYWRIGHT_BROWSERS_PATH": BROWSERS} if explore else {}),
                                    # Electron's downloader reads the proxy's variables only where this one is set
                                    **({"ELECTRON_GET_USE_PROXY": "1"} if _piloted(run_plan) else {})},
                timeout=len(runnable_apps) * (BUILD + READY + (EXPLORE if explore else 0) + 300), prepare_timeout=3600,
                memory=MEMORY, engine=eng, inputs=inputs, keep_root=explore, dotenv_env=dotenv_env,
                **({"keep_engine": True} if has_images else {}),
                **({"secret_env": secret_env} if secret_env else {}), **shared,
                **({"pids": jvm.PIDS} if others["jvm"] else {}),
                registries=tuple(dict.fromkeys([*preparation.NODE_REGISTRIES,
                                                *(javascript.ARCHIVES if explore else ()),
                                                *restored["hosts"], *chains["hosts"],
                                                # the other families' registries, as their observers reach them
                                                *(container.REGISTRIES if others["lines"] else ()), *others["hosts"],
                                                *(host for _, manager in _managers(run_plan)
                                                  for host in preparation.RESTORES[manager]["hosts"])])))
        if result["state"] == "gap":
            return {"state": "gap", "cause": result["cause"], "remedy": result["remedy"], "apps": [],
                    "gaps": [*unrun, *build_gaps]}
        prepared = _text(out_dir / "prepare.log")
        gaps = [*unrun, *build_gaps, *chains["gaps"], *others["gaps"], *preparation.missing(prepared),
                *preparation.restore_gaps(prepared), *(result.get("gaps") or ())]
        if result.get("asked") and not any(gap.get("kind") == "approval_required" for gap in gaps):
            from daodan.core import egress  # a preparation that went on past a refusal: the hosts the user has yet to answer are the cause
            gaps += egress.approval_gap(result["asked"], "ran")
        if result["state"] == "failed":
            return {"state": "failed", "cause": result.get("cause") or "the container run failed",
                    "remedy": f"see prepare.log and execute.log in {out_dir}", "apps": [], "gaps": gaps}
        app_svc_names = {one["_service"] for one in runnable_apps if one.get("_service")}
        non_app_planned = [svc for svc in all_services if svc["name"] not in app_svc_names]
        non_app_started = [row for row in said.services if row.get("name") not in app_svc_names]
        if non_app_planned:  # what the run said of the CI's and Compose's sibling services, as an observer's run does
            gaps += _service_gaps(non_app_started, non_app_planned, all_paths, APP, "the app")
        gaps += _step_gaps(said.ci_steps, "the app")
        marks = _marks(_text(out_dir / "execute.log"))
        back = out_dir / Path(OUT).name
        app_svc_rows = {row["name"]: row for row in said.services if row.get("name") in app_svc_names}
        ready_siblings = sorted({row["name"] for row in non_app_started if row.get("outcome") == "ready" and row.get("name")})
        run_outcomes: dict[int, tuple[dict, list[dict]]] = {}
        for idx, one in enumerate(runnable_apps):
            number = one.get("_index", idx)
            svc_row = app_svc_rows.get(one.get("_service", ""))
            if svc_row and svc_row.get("outcome") != "ready":
                entry = {key: one[key] for key in ("root", "mode", "declared_in")} | {"state": "not_started"}
                own = [{"kind": "app_not_started", "path": one["declared_in"],
                        "detail": f"{_command(one)} in {one['root']} did not start: {svc_row.get('cause') or 'failed'}"}]
            else:
                entry, own = _outcome(one, number, marks.get((number, "build")), result["state"], back, explore)
                if explore and entry.get("state") == "ready" and "explored" in entry:
                    unobserved = sorted({*ready_siblings, *(one.get("services") or ())})
                    if unobserved:
                        own = [*own, {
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
            run_outcomes[number] = (entry, own)
        apps = []
        for number in range(len(planned["apps"])):
            entry, own = pre_outcomes[number] if number in pre_outcomes else run_outcomes[number]
            apps.append(entry)
            gaps += own
        return {"state": "ran", "apps": apps, "gaps": gaps}


def _join_control_calls(manifest: Path, pages: list[dict], declared_in: str, family: str | None) -> list[dict]:
    """Place each pressed control's recorded server interval sites (`server_sites`) onto snapshot references via
    `dynamic.join`, and attach confirmed client call edges between functions executed during the press (`calls`)
    starting from its handler (`T3.B.17`). Leaves pages untouched when `manifest` is not a snapshot."""
    import sqlite3
    from daodan.core import code_graph, dynamic, observed_entries, resolve_edges
    if not Path(manifest).is_file():
        return pages
    observer = javascript if family == "node" else python_tests if family == "python" else None
    folder = posixpath.dirname(str(declared_in or "").partition("#")[0])
    try:
        with code_graph.Snapshot(manifest) as snapshot:
            store = resolve_edges.default_edge_store(manifest)
            edges, _binding, reason = resolve_edges.read_edge_store(store, snapshot.store)
            if reason is not None:
                edges = []
            files = set(snapshot.rel)
            decls_by_file: dict[str, list[tuple[str, int, int, str]]] = {}
            decl_names: dict[str, str] = {}
            for ident, rel, l0, l1, name in snapshot.connection.execute(
                    "SELECT id, file, l0, l1, name FROM sem_declarations WHERE kind IN ('function','method','class')"):
                decls_by_file.setdefault(rel, []).append((ident, l0, l1 or l0, name))
                if name:
                    decl_names[ident] = f"{rel}::{name}"

            def decl_at(source: str | None, line: int | None) -> str | None:
                if not line:
                    return None
                rel = observed_entries._project(source, files, folder)
                if not rel:
                    return None
                found = [d for d in decls_by_file.get(rel, ()) if d[1] <= line <= d[2]]
                if not found:
                    found = [d for d in decls_by_file.get(rel, ()) if abs(d[1] - line) <= 1]
                return min(found, key=lambda d: (d[2] - d[1], abs(d[1] - line)))[0] if found else None

            for page in pages:
                for control in observed_entries._walk(page.get("controls") or []):
                    if control.get("state") != "pressed":
                        continue
                    joined: dict[tuple, dict] = {}
                    raw_sites = control.get("server_sites") or []
                    if observer and raw_sites:
                        if observer is javascript:
                            node = control.get("server_node")
                            norm = [{**site, "role": "call",
                                     "callees": [javascript._callee(c, node) for c in site.get("callees") or ()]}
                                    for site in raw_sites]
                        else:
                            norm = list(raw_sites)
                        for language in observer.LANGUAGES:
                            rows, _facts = dynamic.join(snapshot, language, norm, edges, observer)
                            for row in rows:
                                caller = row["caller"] or f"{row['file']}::<module>"
                                callee = row["target_id"] or row["symbol"]
                                item = {"caller": caller, "callee": callee,
                                        **({"caller_name": decl_names[caller]} if caller in decl_names else {}),
                                        **({"callee_name": decl_names[callee]} if callee in decl_names else {}),
                                        "reference_id": row["reference_id"], "file": row["file"], "line": row["l0"],
                                        "verdict": row["verdict"], "resolver": row["resolver"]}
                                joined.setdefault((item["caller"], item["callee"], item["reference_id"]), item)
                    caught = control.get("handler") or {}
                    handler_id = decl_at(caught.get("source") or caught.get("url"),
                                         (caught.get("start") or {}).get("line") or caught.get("line"))
                    if handler_id:
                        control["handler_id"] = handler_id
                    if edges and (control.get("calls") or handler_id):
                        ran_ids = {d for call in control.get("calls") or ()
                                   if (d := decl_at(call.get("source"), call.get("line")))}
                        if handler_id:
                            ran_ids.add(handler_id)
                        for edge in edges:
                            ref = edge.get("reference_id")
                            caller = edge.get("caller")
                            target = edge.get("target_id")
                            if ref is None or caller not in ran_ids:
                                continue
                            if (target and target in ran_ids) or edge.get("verdict") == "external":
                                callee = target or edge.get("symbol") or ""
                                item = {"caller": caller, "callee": callee,
                                        **({"caller_name": decl_names[caller]} if caller in decl_names else {}),
                                        **({"callee_name": decl_names[callee]} if callee in decl_names else {}),
                                        "reference_id": ref, "file": edge["file"], "line": edge["l0"],
                                        "verdict": edge["verdict"], "resolver": edge["resolver"]}
                                joined.setdefault((item["caller"], item["callee"], item["reference_id"]), item)
                    if joined:
                        control["joined"] = sorted(joined.values(),
                                                   key=lambda item: (item["file"], item["line"], item["reference_id"], item["callee"]))
    except (OSError, ValueError, sqlite3.Error):
        return pages
    return pages


def record(manifest: Path, planned: dict, out_dir: Path, digest: str) -> int:
    """Keep the pages the exploration saw beside `manifest` (`observed_entries.write`), for the entries that read them,
    one app per folder (`root`) with the snapshot it saw (`digest`, the store's): the number of `planned` apps kept. A
    folder this run did not start keeps what an earlier run of the same snapshot saw there; one of another snapshot is
    taken away, and so is the file where no app is left. A file that does not change is not written again."""
    from daodan.core import observed_entries
    file = Path(manifest).with_name(observed_entries.FILE)
    try:
        held = json.loads(file.read_text(encoding="utf-8"))["apps"]
    except (OSError, ValueError, KeyError, TypeError):
        held = []
    roots = {posixpath.normpath(one["root"] or ".") for one in planned["apps"]}
    apps = [one for one in held if isinstance(one, dict) and one.get("digest") == digest
            and one.get("root") not in roots]  # what an earlier run of this snapshot saw in a folder not started now
    kept = 0
    for number, one in enumerate(planned["apps"]):
        try:
            explored = json.loads((Path(out_dir) / Path(OUT).name / f"explore-{number}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        pages = _join_control_calls(manifest, explored["pages"], one["declared_in"], one.get("family", "node"))
        apps.append({"root": posixpath.normpath(one["root"] or "."), "digest": digest,
                     "declared_in": one["declared_in"], "pages": pages})
        kept += 1
    apps.sort(key=lambda one: one["root"])
    if apps == held:
        return kept
    if apps:
        observed_entries.write(manifest, apps)
    else:
        file.unlink(missing_ok=True)
    return kept


def explore(manifest: Path, project: Path, record_: dict, digest: str, folder: Path, engine=None, pages: list[dict] = (),
            picked: list[dict] | None = None, choices: list[dict] | None = None) -> dict:
    """The exploration as the step runs it: plan from the pre-map `record_`, the starts `picked` (`plan`) and the framework rows `pages`, explore in the container, keep the pages
    beside `manifest` (`record`). `{state, apps, gaps, kept}` as `observe` has them (`cause` and `remedy` where it did not run), and
    `reused` where the run of the same snapshot (`digest`, the store's), plan (with what the CI gives it, `beside`) and
    driver is in `folder`: its gaps come
    back, nothing runs. Only a run that ended `ran` is kept for reuse, and not one whose run said a gap of the
    environment (`execution_cache.reusable`, as an observer's: a host the user has yet to answer, a service or a step
    of the CI): the next analysis runs again."""
    import hashlib
    from daodan.core import commands, technologies
    from daodan.core.dynamic import execution_cache
    planned = plan(record_, explore=True, pages=pages, units=technologies.recorded(manifest).get("units") or (),
                   picked=picked, project=project, choices=choices)
    cache = Path(folder) / "explore.json"
    drivers = hashlib.sha256()
    for path in (Path(__file__), *DRIVERS, javascript.RECORDER, python_tests.RECORDER):
        drivers.update(hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).digest())
    secret_hashes = {}
    if planned["beside"].get("user_vars"):
        all_user = commands.env_values(str(Path(project).resolve()))
        for root, var_name in planned["beside"]["user_vars"]:
            val = (all_user.get(commands.env_slot_key("starts", root)) or {}).get(var_name)
            if val is not None:
                secret_hashes[f"{root}:{var_name}"] = hashlib.sha256(val.encode("utf-8")).hexdigest()
    key = hashlib.sha256(json.dumps([digest, planned, drivers.hexdigest(), secret_hashes],
                                    sort_keys=True).encode()).hexdigest()
    try:
        kept = json.loads(cache.read_text(encoding="utf-8"))
        if kept["key"] == key and planned["apps"]:
            return {**kept["result"], "reused": True}
    except (OSError, ValueError, KeyError, TypeError):
        pass
    cache.unlink(missing_ok=True)
    seen = observe(project, planned, folder, engine)
    seen["kept"] = record(manifest, planned, folder, digest)
    if seen["state"] == "ran" and planned["apps"] and execution_cache.reusable(seen["gaps"], planned["gaps"]):
        Path(folder).mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps({"key": key, "result": seen}), encoding="utf-8")
    return seen
