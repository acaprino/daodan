# Python desktop apps: start, window and calls

## Status

**16 December 2026.** The [desktop handler rule](#desktop-handlers-16-december-2026) holds in 5 of 7 windows.
A lambda written as the argument has its entry and its edges since the same day: the 157 of the corpus are in
the graph, and [the presses reach 1 of them](#lambdas-as-handlers-16-december-2026), a timer.
Step 6 keeps the candidates as inferred entries. A press supplies the name of the control and a trace.
The [site review](#verifying-the-542-candidates) found evidence of interface events for 360 of 542 candidates.

B, B0 and F1 measured on 14 and 15 December 2026 (Result): F3 stays; F1's entry points stay, and its reach through
scip-python's graph holds the rule: walking what the start runs, calls included, it gives no false desktop and
reaches every case the snapshot's imports reached, once step 5 is given the `setup.cfg` setuptools reads
(tap-adql-sandbox). F4 measured on 15 December 2026: the window reader
and the presses under the call recorder stay, and so does Tk's own reader with `invoke`; its click on a widget
the app bound is removed. The gateway did not
answer, so F2 is not measured. The decision rules below were written on 14 December 2026, before
any run of the corpus; the plan is in the project thread «Estendere l'avvio e il click delle GUI Python» (F0 to F4).

## Question

Does Daodan find how a real Python desktop app starts, give that start the desktop surface, see the app's own
window and record the calls of its start, first with what it reads by itself and then with the model, without
giving a window to a start that opens none?

| Name | Question |
| --- | --- |
| Local start | Do the readers of the pre-map (`[project.scripts]`, `[tool.poetry.scripts]`, `setup.cfg`, `setup()`) find a start that opens the window, and on the desktop surface? |
| Model start | Does the model (`commands` with `GUI_IMPORT`, the UI detector `daodan.ui`) add the starts and surfaces the readers miss? |
| Own window | Is the window that makes the app ready the app's own, not an error dialog or a splash (R3-28)? |
| Start calls | Does the call recorder give the calls of the start until the window shows, for each toolkit? |

## Component

- The pre-map's Python readers: `daodan/core/premap/python_build.py` (the entry points of `pyproject.toml`,
  `setup.cfg` and a literal `setup()`, where setuptools reads them).
- The launchers that open a window: `daodan/core/script_discovery/launchers.py` (a start whose program uses an
  interface toolkit in what starting it runs is on that toolkit's surface, `desktop` here, walked on scip-python's graph (step 5, `link_calls`): what importing its
  module runs and what its function calls, with the chain in `reaches`). The corpus runs step 5 before it (`resolve_edges.run_pass`), as the pipeline does.
- The surface of a start: `app.surface`, `app.STATED` and `app.ACTIVE` in `daodan/core/dynamic/app.py`.
- The model: the delegated task `commands` (`daodan/core/delegated_tasks/commands.py`, `GUI_IMPORT`) and the UI
  detector (`daodan.ui`).
- The window: `DESKTOP` and `PRIVATE_SCREEN` in `daodan/core/preparation/display.py`, `waitWindow` in
  `daodan/core/dynamic/app.cjs`, `daodan/core/dynamic/window_probe.py`, the library scan
  (`daodan/core/preparation/libraries.py`).
- The start calls: `app._window_recorded`, the interval of `daodan/core/dynamic/python_record.py` that `app.cjs`
  marks once the window shows (`startup-<n>.json`), joined as a run of its own (`code_graph.write_observed`, `run`
  `app`).

## Method

### Corpus

`corpus.json` lists the cases, their toolkit, their role and the title of the app's main window as its code sets
it. A case is a folder with `source.json` (repository, commit, licence, why) and `commands.json` (the starts its
files state, each with its surface, in the schema of `examples/`): the cases already in `examples/` stay there,
the others are in `cases/`. At least one app per toolkit, so that no rule rests on one project's way of starting:

| Case | Toolkit | Start declared in | Role | Window |
| --- | --- | --- | --- | --- |
| `ctk-theme-builder` | CustomTkinter | `[project.scripts]` | gui | CTk Theme Builder |
| `porcupine` (cases/) | tkinter, reached through the package `__init__` | `[project.scripts]` | gui | Porcupine |
| `fluent-m3u8` | PySide6 | README only (`python Fluent-M3U8.py`) | gui | Fluent M3U8 |
| `normcap` | PySide6 | `[project.scripts]` | gui | NormCap |
| `suncal` (cases/) | PyQt6, in the `gui` extra | `setup.cfg`: window in `gui_scripts`, five calculators in `console_scripts` | mixed | Suncal |
| `pyfa` | wxPython | CONTRIBUTING only (`uv run python pyfa.py`) | gui | pyfa |
| `gtimelog` (cases/) | GTK 3 (PyGObject) | `setup()` `gui_scripts`, `./gtimelog` | gui | Time Log |
| `dialect` | GTK 4 (PyGObject) | meson | gui | Dialect |
| `gaphor` (cases/, added 15 December 2026 for the system packages of PyGObject) | GTK 4 (PyGObject), declared with pycairo as requirements | `[project.scripts]`, its command found through entry points | gui | Gaphor |
| `katrain` (cases/) | Kivy | `[project.scripts]` | gui | KaTrain |
| `ibackep` (cases/) | Flet | README only (`cd src`, `python main.py`) | gui | iBackep |
| `tap-adql-sandbox` (cases/) | Dear PyGui | `setup.cfg` `console_scripts` | gui | TAP ADQL sandbox |
| `syncplay` (cases/) | PySide6 through `Qt.py` | `setup()`: client in `gui_scripts`, server in `console_scripts` | mixed | Syncplay |
| `elia` | Textual | `[project.scripts]` | negative | |
| `frogmouth` | Textual | `[project.scripts]` | negative | |
| `mitmproxy` | urwid, web | `[project.scripts]` | negative | |

The roles: `gui` opens a window; `mixed` declares starts that open a window and starts that do not; `negative`
opens none, so any desktop surface there is a false one.

### Runs

Each configuration is a run of the Kiri corpus on this catalogue, with one-time network approvals (the default),
launched by [`corpus.py`](../module-runtime/README.md#rerun) from a cloud session or the owner's computer, never from
GitHub Actions, and only when the owner asks for it:

```sh
CASES=ctk-theme-builder,porcupine,fluent-m3u8,normcap,suncal,pyfa,gtimelog,dialect,gaphor,katrain,ibackep,\
tap-adql-sandbox,syncplay,elia,frogmouth,mitmproxy
launch="uv run --with modal[api-proxy-support] python benchmarks/module-runtime/corpus.py"
export KIRI_CATALOGUE="examples benchmarks/gui-python/cases" KIRI_VERIFY=0
$launch --out runs/<name> --only "$CASES"
$launch --out runs/<name> --only "$CASES" --discovery
# F4, the presses: the cases that open their own window, explored
KIRI_EXPLORE=1 $launch --out runs/<name> --only ctk-theme-builder,gtimelog,normcap,porcupine,suncal,syncplay,tap-adql-sandbox
# B0: develop without the recorder on desktop starts, on the cases of examples/ only (its catalogue): in a checkout
# of 9699f66e4702d9f0ae95448cd38a4e9c6ddee440, which has no launcher, with neither variable set
modal run benchmarks/module-runtime/modal_corpus.py --out runs/<base name>/kiri-corpus-0.json \
  --only ctk-theme-builder,fluent-m3u8,normcap,pyfa,dialect
python benchmarks/gui-python/score.py runs/<name> --base runs/<base name>
```

`verify=false` starts each app without first running its module's required tests (Alfio's choice, 14 December 2026):
the benchmark measures the start, the window and its calls, not the project's tests, and a test that cannot run in the
container (pytest's exit 4) would hide the window. B0 and B ran with them; F1 onwards without.
`explore=true` asks the exploration of each started app, as the product's exploration does (`app.plan`'s `explore`):
for a desktop window it is the press of its controls. Off, the corpus measures the start alone.

`score.py` reads only the shards and the references, never a project, and gives for each case:

| Column | Meaning |
| --- | --- |
| `avvio_locale`, `superficie_locale` | the pre-map has a start with the folder and words of a desktop start of the reference; that start has the desktop surface |
| `avvio_modello`, `superficie_modello` | the same in the model's commands (a run with the discovery); `non_misurato` where the model did not answer, with its gap in `causa_modello` and the case in `modello_non_misurati` |
| `finestra` | `sua`: an app was ready with a window whose title holds the case's; `altra`: ready with another window; `no` |
| `causa` | why there is no window of its own: the run's cause, the gap of the start, or the other window's title |
| `falsi_desktop` | the starts given the desktop surface that open no window (a start the reference states on another surface, any start of a `negative` case) |
| `chiamate_avvio` | the calls the recorder gave of the start of the ready windows (the apps' `startup`), before they are joined on the graph; `toolkit_con_chiamate` in the totals |
| `regressioni` | with `--base`: the cases with their window in the base run and not in this one, measured in both |

The configurations: **B0**, `develop` without the recorder on desktop starts: the `develop` commit that the pull
request adding it merged last (`9699f66e`), so that B and B0 differ by that pull request alone, on the cases of
`examples/`, the only catalogue that commit knows; **B**, the commit before
F1, native, with the recorder; **F1**, the commit of the local readers, native; **F2**, the F1 commit with the
discovery (`janura-bench`), three times. **F3** is measured on B against B0. The cases of `cases/` have no run
without the recorder: their F3 measure is the calls alone.

### Static handlers and the presses

Repeat the seven-case F4 command above with `--wide`, without discovery.
Launch from a checkout of the revision under test: **both** numbered shards land in the launch's folder; run
`score.py` on that folder. Each VM measures the graph before the app starts. The comparison needs no model,
new project instrumentation or change to the presses.

- `window_handlers.py` shares `daodan/core/entry_points/desktop.py` with Step 6. The call must have a single external SCIP symbol whose
  module matches one desktop technology in the stack's imports, as in `launchers`. The entire value node of
  the argument must have a confirmed scip-python read of a project function or method. A lexical answer alone,
  a class or the result of a call does not count. The shard keeps the two ends (`link_calls.handlers.sites`).
  Since 16 December 2026, after the run in Result, a lambda written as the argument is a site too, by its own
  declaration ([Lambdas as handlers](#lambdas-as-handlers-16-december-2026)).
- For each attempted press, `presses` keeps the recorder flag and the endpoints joined by
  `app._join_control_calls`. `score.py` counts handlers by declaration ID, once even if bound several times.
  `pressioni_con_gestore` counts recorded presses that contain at least one of those IDs. `senza_join` counts
  recorded intervals with no joined call. `non_raggiunti` means absent from all joined intervals of this run.
- `dubbi` counts occurrences at resolved toolkit sites. The first two columns count direct lambda arguments
  and arguments constructed by a call resolved to `functools.partial`. The third counts toolkit decorators.
  The last counts calls with a positional string alongside a direct handler, lambda or partial. A string can
  be a label or an event name. The counts can overlap. No handler is inferred from a string or from a
  `partial`. A lambda is still counted here, so the column compares with the earlier run.

## Decision rule

Every threshold counts the cases of the corpus at the time of the run; a case that a run could not measure (the
gateway down, a failed checkout) leaves both sides of the comparison.

- **F1, entry points to a toolkit.** A start of `[project.scripts]` or `[tool.poetry.scripts]` (and, since 14
  December 2026 and before any F1 run, a `console_scripts` the second part reads) gets the desktop
  surface when the module of its function reaches the import of a desktop toolkit of `service-registry.json`
  through the import graph Daodan already resolves. It stays if, against B, it gives the desktop surface to the
  reference's start in at least 2 cases, gives none to a `negative` case or a CLI start of a `mixed` one, and no case
  loses its window. Otherwise it is removed.
- **F1, `setup.cfg` and `setup()`.** Reading their `gui_scripts` and `console_scripts` stays if it finds the
  reference's start in at least 2 cases B did not find, with the same two conditions. Otherwise the
  `manifest_partial` gap stays.
- **F1 as a whole.** The parts that stay are the local recognition if, together, they find the start on the
  desktop surface in at least half of the `gui` and `mixed` cases. Below half, F2 is measured for the cases F1 does
  not reach and nothing of F1 is removed for it.
- **System packages of a toolkit.** A package enters the preparation of a toolkit (`display.DESKTOP`, the library
  table, `python.SOURCE_BUILDS`) only if two cases stop on it, named in the log (`DAODAN-LIBRARIES`, an
  `ImportError` of a shared object, the build of a distribution with no wheel).
  In one case it stays a gap with its cause.
- **F4, reading the window** (written on 15 December 2026, before its first run on the corpus). The window reader
  (`dynamic/window_reader.py`, AT-SPI) stays if, of the cases that open their own window in the last run, at least
  2 of 2 different toolkits give `controlli` (an accessible with a name and an action), and none of them loses its
  window or its start calls (`regressioni`, `chiamate_avvio`). A toolkit that gives no tree is the gap
  `window_not_explored` with that cause, never a press on a point of the screen. Pressing a control under the call
  recorder is measured after, with a rule of its own.
- **F4, pressing a control** (written on 15 December 2026, before its first run on the corpus). The driver presses
  the controls the reader gave, each between two marks of the call recorder (`pressWindow`, `app.cjs`). The presses
  stay if, of the cases whose window gives `controlli`, at least 2 of 2 different toolkits have a press whose
  interval holds calls of the project (`con_chiamate`), and none loses its window or its start calls. A press that
  ends the app leaves the controls after it unpressed, with the gap that names it: starting the app again for them
  is written only if that happens in 2 cases, and so is reading again what a press reveals.
- **F4, a toolkit's own reader** (written on 15 December 2026, before its first run on the corpus). A toolkit that
  puts no tree on the accessibility bus gets a reader of its own only where it has an official way to be asked from
  outside the app. Tk has one, the `send` command (`dynamic/window_tk.py`): it stays if both Tk cases that open
  their own window, porcupine (tkinter) and ctk-theme-builder (customtkinter), give `controlli`, each has a press
  whose interval holds calls of the project (`con_chiamate`), and no case loses its window or its start calls. Its
  two ways to press are measured by one case each, the corpus having no second one: `invoke` by porcupine, the click
  on a widget the app bound by ctk-theme-builder; the way whose case has no press with calls is removed. Dear PyGui
  (one case) and Kivy (none that starts) keep the gap `window_not_explored`: a reader for them is written when a
  second case asks for it.
- **Static desktop handlers** (16 December 2026, before measuring). Keep the rule in Step 6 if at least **2 of
  the 7** F4 cases with a window each give at least one distinct project function or method **not seen in any
  press**. Count a direct argument (positional or keyword) only where scip-python resolves the call to an
  external desktop toolkit symbol and the argument's read to a single project function or method. Use the
  syntax tree for argument boundaries. No inference from method names, labels or proximity on a line.
  Count lambdas, partials, decorators and possible string signals separately, without inferring their targets.
  Compare presses with project calls against 49592238244 (bus and Dear PyGui) and 49612571451 (Tk). Those
  shards lack function IDs, so repeat F4 on the same pins and intersect each recorded press's joined caller
  and callee IDs with the static IDs in that run. Report presses with any match once, distinct handlers
  reached and the remainder per case and toolkit. A window with no controls has no matches. A missing graph
  or a failed start cannot qualify. An interval is evidence of execution, never proof of which call caused it.
- **F2, the model.** The model's starts (`proposto`, never preselected) are kept offered for the desktop if, on the
  median of three runs against F1, they add the window of its own in at least 2 cases and give the desktop surface
  to no start that opens none. `daodan.ui` enters if it gives the right surface in at least 2 cases where neither
  F1 nor `commands` did. Otherwise the part that does not pay is turned off.
- **Own window.** A check that the window is the app's (the second reading of R3-28, or the title against the
  app's name) enters only if at least 2 cases are counted ready with a window that is not theirs (`finestra:
  altra`). Otherwise the probe stays as it is and R3-28 stays a known limit.
- **F3, start calls.** The recorder on desktop starts stays if no case ready with its window in B0 loses it in B
  (`regressioni` of B with `--base` B0), and at least 2 cases of two toolkits give calls of the start
  (`chiamate_avvio` above 0, two entries in `toolkit_con_chiamate`). A corpus run does not join the calls on a
  graph: that they become observed edges of the run `app` is proved by the dynamic step's tests. A toolkit whose
  start gives none keeps the gap `call_tree_not_recorded`, with the toolkit named in Result. Otherwise the recorder
  is removed from desktop starts.

## Result

Runs of 14 December 2026 (the workflow `modal.yml`, since removed; run ids in brackets), scored with `score.py`:

| Configuration | Cases measured | `avvio_locale` | `superficie_locale` | `avvio_modello` | `finestra_sua` | `regressioni` |
| --- | --- | --- | --- | --- | --- | --- |
| B0, native (49375710932) | 5 of `examples/` | 2 | 0 | - | 0 | - |
| B, native (49375715503) | 15 (12 with a window) | 4 | 0 | - | 0 | none |
| B0, discovery (49378299728) | 5 | 2 | 0 | not measured | 0 | - |
| B, discovery (49378296003) | 15 | 4 | 0 | not measured | 0 | none |

- **No case opened its window**, in any run. The causes, the same in B with and without the discovery:
  no start command in 8 cases (dialect, fluent-m3u8, gtimelog, ibackep, pyfa, suncal, syncplay, tap-adql-sandbox);
  a required test of the project that fails before the start in 4 (ctk-theme-builder exit 1, normcap and
  porcupine exit 4, mitmproxy); katrain's start ends on a missing `xclip`; elia's restore does not find its
  `file:///textual` source; frogmouth exits with code 0 before it is ready.
- **The discovery measured nothing.** The gateway (`janura-bench`) did not answer any of the 20 projects:
  two attempts of about 12 s each, both timeouts (`box_engine_failed`). `score.py` counts these cases as
  `modello_non_misurati`, with the gap in `causa_modello`; F2 needs these runs again with the gateway up.
- **F3 is not decided.** B has no regression against B0, but with no ready window the corpus gave no start calls
  (`toolkit_con_chiamate` empty). Cases with no window measured nothing of the recorder, so the corpus leaves the
  rule open; the rule does not count them as calls missing. Only the dynamic step's Modal tests prove the recorder,
  on a Tk window and a Qt window: their first call (`Tk`, `QApplication`) is recorded, with Qt waiting in C
  (49380219127).
- **F1 has its base**: 4 of 12 desktop starts are found locally, none with the desktop surface.

F1 runs of 14 December 2026, scored against B (`score.py <run> --base B`), 12 `gui` and `mixed` cases:

| Configuration | `avvio_locale` | `superficie_locale` | `finestra_sua` | `finestra_altra` | `falsi_desktop` | `toolkit_con_chiamate` | `regressioni` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F1, no stack (49399501916) | 8 | 3 | 1 | 0 | 0 | pyside6 | none |
| F1, stack, snapshot imports (49401735533) | 8 | 8 | 3 | 1 | 1 | customtkinter, dearpygui, kivy, pyside6 | none |
| the same, `verify=false` (49404711877) | 7 | 7 | 4 | 0 | 1 | customtkinter, dearpygui, pyside6, tkinter | none |
| F1, scip-python's graph, `verify=false` (49415207362) | 7 | 5 | 2 | 0 | 0 | pyside6, tkinter | none |

- **F3 stays.** From the second run, cases of four toolkits give the calls of their start and none loses its window
  against B0 or B. Kivy's (katrain, 46 calls) is a window with no title; katrain did not run in the last two.
- **F1, `setup.cfg` and `setup()`**: they find the reference's start in suncal, syncplay, gtimelog and
  tap-adql-sandbox, which B did not find. The part stays.
- **F1, the reach through the snapshot's imports** (second and third run) gave `syncplay-server` the desktop surface:
  PySide2 is imported in `syncplay/messages.py:88`, inside `getInitialLanguage()`. By the rule, that part does not
  stay as it was. The owner chose the imports that run when a module is imported, and then scip-python's graph
  (`link_calls`) over the snapshot's own resolution.
- **F1, the reach through scip-python's graph** (last run): no false desktop. It reaches porcupine and normcap, two
  cases B did not put on the desktop, so the rule holds. It no longer reaches ctk-theme-builder and tap-adql-sandbox,
  which the snapshot's imports reached. Without the desktop surface, they started with no display, so they lost the
  window they had in the third run:
  - ctk-theme-builder: its start imports `customtkinter` only inside functions. `main()` in
    `ctk_tb/controller/ctk_theme_builder.py` imports `ctk_tb.view.control_panel` at line 89, and that module imports
    `customtkinter` at module level. By the rule, an import inside a function does not count, so the start is not
    reached. `pyperclip==1.8.2`, which has no wheel, only makes step 5 `partial`: the other packages install.
  - tap-adql-sandbox: `src/tap_adql_sandbox/__main__.py:14` imports `dearpygui` at module level, but the project
    declares its dependencies in `setup.cfg` (`options.install_requires`). Step 5's environment reads only
    `pyproject.toml`, `uv.lock`, `poetry.lock` and requirements files (`engine_tools.python_manifests`), so
    `dearpygui` is not installed and Pyright resolves no symbol for the import. Step 5 now reads the requirements of
    `setup.cfg` and `setup()` too (`engine_tools.python_inputs`); not yet measured.
- **F1, what the start runs on scip-python's graph** (15 December 2026, run 49496841915 on `8409cc67`,
  `verify=false`, scored against the last run above: no regression). The walk starts from the files importing the
  start's module runs and from its function, and follows the calls the graph resolves, so an import inside a function
  counts only when the start reaches that function (the owner: «the graph is already built, walk it»):

  | `avvio_locale` | `superficie_locale` | `finestra_sua` | `finestra_altra` | `falsi_desktop` | `toolkit_con_chiamate` |
  | --- | --- | --- | --- | --- | --- |
  | 7 | 6 | 3 | 0 | 0 | customtkinter, pyside6, tkinter |

  - ctk-theme-builder is reached again, with its window and 1551 calls: its module calls
    `patch_ctk_tooltip_destroy_binding` (`ctk_tb/utils/tooltip_compat.py`), which uses `customtkinter`.
  - `syncplay-server` stays off the desktop: nothing its start runs reaches `getInitialLanguage()`.
  - tap-adql-sandbox is still not reached, though step 5 now reads `setup.cfg`'s requirements. The shard did not
    carry what step 5 said of its Python environment, so the cause is not read; the shard now carries the Python
    analyzer's gaps and coverage (`link_calls`), and the case is to be run again alone.
  - The surface of any toolkit the registry knows (`launchers.surfaces`, `36203741`: `tui`, `webview`), run
    49504948752 on `3f92c762`: elia and frogmouth, the two Textual cases, are on `tui` (reached through
    `elia_chat/app.py` and `frogmouth/app/app.py`) and are not started, the gap `ui_execution_deferred:tui`,
    where before they were started as a web app that never answered. In the same run tap-adql-sandbox's step 5
    is `fresh` with no gap. Run 49507579654 (`e50860af`, `toolkit_rows`) gives the cause: every `dearpygui` import is
    a `dead-end` the project's own package names (`scip-python python tap-adql-sandbox _ dearpygui/__init__:`), so
    Pyright resolved nothing. The pre-map gave step 5 only the unit's `pyproject.toml` (`premap.python_runs`), which
    has no `[project]`; the requirements setuptools reads from `setup.cfg` never reached the environment, and an
    environment with nothing to install says nothing. The pre-map now names that `setup.cfg` (`python_build`,
    `setup_requirements`, v14), by setuptools' rule for it.
  - Run 49510169752 (`88515d95`, the seven cases a local start reaches): tap-adql-sandbox is reached, on the desktop,
    and opens its own window («TAP ADQL sandbox») with 634 start calls; nothing is lost against the earlier runs:

    | `avvio_locale` | `superficie_locale` | `finestra_sua` | `finestra_altra` | `falsi_desktop` | `toolkit_con_chiamate` |
    | --- | --- | --- | --- | --- | --- |
    | 7 | 7 | 4 | 0 | 0 | customtkinter, dearpygui, pyside6, tkinter |

    gtimelog (command not on the path), normcap (tesseract) and suncal (its GUI module fails at import) are reached
    and on the desktop but do not start. The owner: «they do not start is a big word, we must make them start»; the
    step that recognizes build, test and start prepares them (next entry).
- **Preparing what is recognized** (15 December 2026, `verify=false`, each run scored against the last one above:
  no regression). Three causes, each of the preparation and none of the app:
  - gtimelog had no environment: its folder has `setup.py` and `setup.cfg` alone, and an environment was made only
    beside a `pyproject.toml` or a `requirements.txt`. A `setup.py` alone makes one too (`preparation.python.PYTHON`,
    `392d912f`).
  - suncal's PyQt6 is in its extra `gui`, which no install named. A start whose reach ends in a toolkit that one of
    its project's extras holds gets that extra (`launchers.surfaces` → `extras`, `uv pip install -e 'folder[extra]'`,
    `392d912f`). Run 49517435300: suncal opens «Suncal - v1.7.1», 1585 start calls.
  - normcap's `tesseract` is installed by its CI with APT, in a job whose test command Daodan does not read, so the
    packages were only offered. The owner's decision: a start takes the APT packages of a CI job that installs its
    project (`62205dd3`). Run 49517814840: normcap opens «Introduction to NormCap», 1367 start calls.
  - gtimelog, with its environment, stops on the next cause: `pycairo` has no Linux wheel and its build finds
    neither Python's headers nor cairo (`../cairo/meson.build:51:15: ERROR: Python dependency not found`), so
    PyGObject is not installed (next entry).
- **PyGObject built from source** (15 December 2026, `verify=false`). For the rule «System packages of a toolkit» a
  second PyGObject case joins gtimelog (GTK 3, setuptools): Gaphor (GTK 4, Poetry).
  - Gaphor stopped before the build, on Poetry (run 49523905159: «The currently activated Python version 3.12.3 is
    not supported by the project (>=3.13,<3.16)»), for two causes of the preparation.
    - The record held no Python for it. Renovate's `poetry` manager replaces `pep621` on the same `pyproject.toml`
      and reads the interpreter from a dependency named `python` alone, so `project.requires-python` was lost. The
      Renovate reader states it from the file (`renovate._requires_python`, `3d12e07d`, row in
      `docs/upstream-gaps.md`); run 49526504599 has `python >=3.13,<3.16` among the declared toolchains.
    - A start's Poetry restore used the Python on the path. Where the path holds none for the project, Poetry is
      given the one uv picks for it (`python.POETRY_PYTHON`, `e3f0a613`). Run 49529789827 still stopped: the line
      that takes the project's Python was given only to a folder with a verified test, and this benchmark runs
      with `verify=false`. The interpreter is the environment's, not the tests', so every start takes it
      (`e50176d7`). Run 49532469618: Poetry makes Gaphor's environment on uv's CPython 3.14.6 and its restore
      passes.
  - `python.SOURCE_BUILDS` holds the system packages that pycairo's and PyGObject's own guides name for a build from
    source, installed before the restore for an environment that declares one of the two (`dfe1c65d`; the name is
    matched as PyPI normalizes it, `ffd1054d`). Run 49528209000: gtimelog's restore passes, both are built.
  - What the rule has: gtimelog stops on the build without the packages (run 49526504599) and passes it with them
    (49528209000, 49532469618). Gaphor builds both with them (49532469618); without them it never reached the
    build, and its only stop there is step 5's, whose environment takes wheels alone («pygobject==3.58.1 has no
    usable wheels»).
  - Both now stop one step later, at the start, on a typelib: gtimelog on «Typelib files for Gtk-3.0 are not
    available», Gaphor on `gi.require_version("GtkSource", "5")` («Namespace GtkSource not available»). The
    package of a typelib (`gir1.2-*`) follows the namespaces a project asks, not PyGObject, so it is not in
    `SOURCE_BUILDS`: two cases stop there (next entry).
  - Gaphor has no desktop surface: `gi` has no wheel, so step 5's environment holds none and the graph has no
    `external` node to reach. It is open, with the typelibs.
  - The whole corpus on `e50176d7` (run 49532469618, 16 cases, scored against the last run above): no regression,
    6 own windows (ctk-theme-builder, normcap, porcupine, suncal, syncplay, tap-adql-sandbox), no false desktop.
- **Typelibs of a PyGObject project** (15 December 2026, `verify=false`). Two cases stop on a typelib, so its
  package enters. The table of system libraries also holds each typelib of the `girepository-1.0` folders, from the
  same Contents indexes (387 rows, none in two packages; the library rows are unchanged). The namespaces are the
  calls `gi.require_version("Gtk", "3.0")` of the environment that declares PyGObject, read from the syntax tree
  (`python.typelibs`); their packages join the ones of the source build (`0342633a`).
  - Run 49542702662: Gaphor's `gir1.2-gtksource-5` is installed and the start goes past the typelib. gtimelog's are
    not: it calls `require_version('Gtk', '3.0')`, a function of its own that wraps PyGObject's. The bare name is
    read too, being also PyGObject's after `from gi import require_version` (`da05a20e`).
  - Run 49544676994: gtimelog opens its own window, «Time Log», with 1156 start calls: the first GTK case.
  - Gaphor stops on the next cause, of the image and not of the preparation: «The libadwaita version should be at
    least 1.8 (found: 1.5)». Ubuntu 24.04 ships libadwaita 1.5. It is a gap with its cause.
  - The whole corpus on `da05a20e` (run 49545916754, 16 cases, scored against run 49532469618): no regression, 7 own
    windows (gtimelog joins the six), start calls for six toolkits (customtkinter, dearpygui, gtk3, pyqt6, pyside6,
    tkinter), no false desktop.
- **F4, reading the window** (15 December 2026, `verify=false`, run 49548578752 on `d447d84f`, the 15 cases without
  katrain, scored against run 49545916754). The rule holds: of the 7 cases that open their own window, 4 of 3
  toolkits give controls, and none loses its window or its start calls.

  | Case | Toolkit | Accessibles read | With an action |
  | --- | --- | --- | --- |
  | gtimelog | GTK 3 | 110 | 35 |
  | normcap | PySide6 | 20 | 3 |
  | suncal | PyQt6 | 81 | 53 |
  | syncplay | PySide6 | 162 | 103 |
  | ctk-theme-builder, porcupine | customtkinter, tkinter | 0 | 0 |
  | tap-adql-sandbox | Dear PyGui | 0 | 0 |

  - The three with no tree carry the gap `window_not_explored` with that cause; their start takes the 10 s the
    reader waits for a tree (13 to 19 s against 1 to 5).
  - The start calls move between two runs of the same commit as much as between these two (gtimelog 1156 and 1133,
    suncal 1301 and 1585): no case has none.
  - The session bus and Qt's switch now wrap every desktop start, and the system interpreter has PyGObject
    (`python3-gi`) for the reader: a start that runs with the system interpreter finds `gi` there too.
- **F4, pressing a control** (15 December 2026, `verify=false`, `explore=true`, run 49592238244 on `2d65bd85`,
  the 7 cases that open their own window, scored against run 49548578752). The rule holds: of the 4 cases whose
  window gives controls, all 4, of 3 toolkits, have a press whose interval holds calls of the project, and none
  loses its window or its start calls.

  | Case | Toolkit | Pressed | With calls | Failed | Skipped |
  | --- | --- | --- | --- | --- | --- |
  | gtimelog | GTK 3 | 3 | 2 | 0 | 29, after the press of «Close» ended the app |
  | normcap | PySide6 | 2 | 2 | 0 | 0 |
  | suncal | PyQt6 | 4 | 2 | 36 | 9, at the cap of 40 presses |
  | syncplay | PySide6 | 26 | 4 | 14 | 14, at the cap of 40 presses |

  - Two runs before it measured nothing. Run 49575621785 (`52147262`) pressed nothing: the corpus planned its
    starts without the exploration, which the product asks (`app.plan`'s `explore`); the input `explore` asks it
    now. Run 49581820747 (`4788b087`) pressed 28 controls of normcap and syncplay and recorded the calls of none:
    each mark of the recorder walked every file of every installed distribution (`python_record.write`), 1.5 to
    2 s with a Qt binding installed (measured in a PySide6 window), at or past the 2 s the driver waits after a
    press. The recorder now reads them once per process (`2d65bd85`), and a mark answers in 0.01 s. In that run
    suncal stopped at the box's 1800 s with no log and gtimelog on the Ubuntu mirror («Mirror sync in progress»);
    both ran here.
  - A press that ends the app happened in 1 case (gtimelog's «Close», the third of its 32 controls): under the
    rule, starting the app again for the controls after it stays the gap `window_not_explored`.
  - A failed press is a control not found again at its path, role and name, an action refused, or no answer of
    the reader: the shard keeps only their count. What a press reveals (a dialog, another page of a tab) is not read again, and
    the presses stop at their cap of 40 in suncal and syncplay.
  - The cases take as long as in the runs without presses (normcap 429 s against 632 and 359, suncal 954 against
    1081 and 744, syncplay 327 against 221 and 181): no start nears the box's limit.
- **F4, a toolkit's own reader** (15 December 2026, `verify=false`, `explore=true`). Tk's `send` stays, with
  `invoke`: both Tk cases give controls and presses whose interval holds calls of the project, and no case loses its
  window or its start calls. The click on a widget the app bound is removed: its case has no press with calls.

  | Run | Commit | Case | Read | Controls | Pressed | With calls | Failed |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | 49606357175 | `3c008d61` | porcupine (tkinter) | 65 | 65 | 9 | 8 | 0 |
  | | | ctk-theme-builder (customtkinter) | 156 | 81 | 25 | 21 | 15 |
  | 49612571451 | `9272ca04` | porcupine | 65 | 42 | 5 | 5 | 35 |
  | | | ctk-theme-builder | 156 | 68 | 6 | 6 | 34 |

  - Run 49606357175 is of the 7 cases that open their own window, scored against run 49592238244: 7 own windows,
    no regression, the other five as before (normcap 2 pressed and 2 with calls, suncal 4 and 2, syncplay 26 and 4;
    gtimelog 3 and 1 against 3 and 2, the shard of that run keeping only the counts). The Tk cases no longer wait
    the 10 s of the bus before their presses. tap-adql-sandbox (Dear PyGui) keeps the gap, which now says that no
    Tk application answered either.
  - By which way a press had its calls was not in the shard, which kept an app's totals: a row now carries each
    press that was tried (`presses`; `per_azione` and `falliti` in the score, `10365f0f`). Run 49611591731 on it,
    of the two Tk cases: every press with calls is an `invoke` (porcupine 8 menu entries; ctk-theme-builder 21
    entries of customtkinter's option menus, which are Tk menus); the 4 clicks on ctk-theme-builder's bound
    widgets gave no call, and its 15 failed presses were controls not found again.
  - A review of the reader found, each on a real Tk, that it counted as pressed what Tk had not run: a disabled
    button or entry, and a click outside the window that holds the grab once a press has opened a modal dialog
    (an `invoke` there ran behind the dialog). Corrected in `9272ca04`, with the wait for a handler longer than the
    driver's pause and the reading of a Qt or GTK app that keeps a hidden Tk root. Run 49612571451 is of that
    commit: porcupine has 23 disabled controls fewer; after its fifth press, «Open», Tk's file dialog holds the
    grab and the 34 presses after it are refused (`grabbed by .__tk_filedialog`); in ctk-theme-builder a message
    box of the app holds it after 6 presses and 33 are refused, its 5 bound widgets among them.
  - The click way is removed under the rule: no press with calls in its case, in either run (4 dropped by the
    grab, then 5 refused). It gave calls on a toy app of customtkinter 6.0.0 outside the corpus, which is no
    measure: customtkinter's own buttons are read by no reader, and their case is measured again when a modal
    dialog no longer stops the presses after it.
  - A press that opens a modal dialog stops the presses after it in 2 cases (porcupine, ctk-theme-builder): by the
    rule of «pressing a control», reading again what a press reveals is now asked by two cases. It is not written
    here.
  - The proof on a real Tk that is run again is the Tk window of
    `test_python_gui_from_import_to_selected_command_and_visible_window` (Modal, run 49614258924 on `22237f1a`): a button, a
    menu's entry, a disabled button, a handler that opens a modal dialog and the press refused after it.
- **F1 as a whole**: 7 of 12 starts are found locally, at least half, so F2 is measured only for the cases F1 does not
  reach, once the gateway answers.

### Desktop handlers, 16 December 2026

**Keep the rule.** [The threshold](https://github.com/acaprino/daodan/commit/4d348ccf7) was 2 cases with at
least one unseen function. **5 of 7** qualify in [Modal 49752491758](https://github.com/acaprino/daodan/actions/runs/49752491758)
(`7003d75a3`, seven own windows, no model). The 752 argument sites give **542 distinct candidates**.
The recorder reached 44 in the intervals of 15 controls. **498** did not occur in any joined interval.

The same project commits were pressed in [49592238244](https://github.com/acaprino/daodan/actions/runs/49592238244)
(bus and Dear PyGui) and [49612571451](https://github.com/acaprino/daodan/actions/runs/49612571451) (Tk).
The two press columns give **pressed / with project calls**. Only the replay has IDs. A match counts a
recorded press once, even if several candidates ran. Every recorded press had at least one joined call.

| Case | Toolkit | Earlier | Replay | Matching presses | Candidates | Reached | Unseen |
|---|---|---:|---:|---:|---:|---:|---:|
| ctk-theme-builder | Tkinter in CustomTkinter | 6 / 6 | 6 / 6 | 6 | 54 | 4 | 50 |
| gtimelog | GTK 3 | 3 / 2 | 3 / 1 | 0 | 0 | 0 | 0 |
| normcap | PySide6 | 2 / 2 | 2 / 2 | 2 | 37 | 3 | 34 |
| porcupine | Tkinter | 5 / 5 | 5 / 5 | 5 | 156 | 35 | 121 |
| suncal | PyQt6 | 4 / 2 | 4 / 2 | 2 | 286 | 2 | 284 |
| syncplay | PySide6 via Qt.py | 26 / 4 | 26 / 4 | 0 | 0 | 0 | 0 |
| tap-adql-sandbox | Dear PyGui | 0 / 0 | 0 / 0 | 0 | 9 | 0 | 9 |
| **Total** | | **46 / 21** | **46 / 20** | **15** | **542** | **44** | **498** |

Across both Tk apps, 210 candidates belong to Tkinter (39 reached, 171 unseen, 11 of 11 presses with calls
matched), zero to CustomTkinter itself. PySide6 gives 37 candidates across two apps (3 reached, 34 unseen,
2 of 6 presses with calls matched). The other toolkits each have one case.
Only `Maximize` gave project calls in gtimelog this time. The reason for the difference is unknown.

| Case | Lambda | functools.partial | Decorator | Possible string signal |
|---|---:|---:|---:|---:|
| ctk-theme-builder | 21 | 0 | 0 | 37 |
| gtimelog | 0 | 0 | 0 | 0 |
| normcap | 14 | 0 | 27 | 0 |
| porcupine | 15 | 44 | 0 | 183 |
| suncal | 92 | 0 | 1 | 0 |
| syncplay | 0 | 0 | 0 | 0 |
| tap-adql-sandbox | 15 | 0 | 0 | 0 |
| **Occurrences** | **157** | **44** | **28** | **220** |

- Dear PyGui exposed no controls to the reader. SCIP still identifies `executeQuery` at
  `src/tap_adql_sandbox/__main__.py:479`, passed to `add_menu_item`. In NormCap, the interval for “Ok”
  includes `IntroductionDialog._on_button_clicked`, passed to `connect` at `normcap/gui/introduction.py:60`.
- **An interval can include unrelated work.** NormCap's log hook `_qt_log_wrapper` was the only match for
  “Show on startup”. Porcupine's `_langserver_timer_callback` ran in all five intervals. The count includes
  such callbacks and registrations in tests. Precision and path coverage remain unmeasured.
  Modal dialogs still blocked 34 presses in each Tk case.
- Three indexes were partial. Restore gaps included pyperclip in ctk-theme-builder, docopt in normcap and
  PyGObject in gtimelog. For gtimelog, SCIP reports the `gi.repository` import as a dead end and resolves
  no toolkit call. Syncplay has 11 resolved toolkit calls and no qualifying argument. Neither zero rules
  out handlers in the application.

The [two saved shards](results/49752491758/) retain the pinned commits, one-time network decisions, starts,
window counts, all handler sites and attempted presses with their joined IDs. Run `score.py` on that directory
to repeat the comparison offline. `test_score.py` checks the seven intersections. `test_window_handlers.py`
checks Step 6 against the same rule with stand-in SCIP rows, including a project that would leave a mark if run.

### Lambdas as handlers, 16 December 2026

**The press rule is not met: 1 case, where it asked for 2.** The lambdas stay in the graph, where the argument
alone places them, and out of the count of handlers a press confirmed. Measured in
[Modal 49795830086](https://github.com/acaprino/daodan/actions/runs/49795830086) (`ac014333e`, the same seven
commits and command, no model).

**The need.** The earlier run counted 157 lambdas written as arguments of resolved toolkit calls, in 5 of the 7
cases. Step 6 gave them no entry: the snapshot declares each lambda and holds the calls of its body, but nothing
said that a control starts it, so what the lambda calls had no way in from the interface (Alfio, 16 December
2026: the lambdas must be in the graph, and in what the model is given).

**The change.** `desktop.target` takes a lambda written as the whole argument as its own declaration. Step 6
writes the `desktop:` row with `handler_source: inline`. The links give the edge `attiva` from the function the
lambda is written in to the lambda, and `chiama` from the lambda to what its body calls. The argument is the
lambda in the syntax tree: nothing is inferred from its body, a string or a wrapper. `functools.partial` is
unchanged. `window_handlers.measure` lists the lambda among the sites and still counts it in `dubbi`;
`score.py` counts these sites apart (`scritti`).

**The rule, written before the run** ([`ac014333e`](https://github.com/acaprino/daodan/commit/ac014333e)):

- The lambda sites stay if, in at least 2 cases, a recorded press interval holds a lambda site's ID or a
  function the lambda calls directly, and the 542 earlier candidates and their 44 reached are unchanged.
- If the recorder gives no call a lambda's ID (a lambda has no name to join by), the count is by the functions
  it calls, and Result says so. A count of zero in every case removes the lambda sites from the measure, not
  from the graph: a static registration needs no press to exist.

| Case | Named, earlier | Named, now | Reached, earlier | Reached, now | Lambdas | Lambdas reached | Intervals with calls |
|---|---:|---:|---:|---:|---:|---:|---:|
| ctk-theme-builder | 54 | 54 | 4 | 4 | 21 | 1 | 6 |
| gtimelog | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| normcap | 37 | 37 | 3 | 3 | 14 | 0 | 2 |
| porcupine | 156 | 156 | 35 | 34 | 15 | 0 | 5 |
| suncal | 286 | 286 | 2 | 2 | 92 | 0 | 2 |
| syncplay | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| tap-adql-sandbox | 9 | 9 | 0 | 0 | 15 | 0 | 0 |
| **Total** | **542** | **542** | **44** | **43** | **157** | **1** | **21** |

- **The 542 are the same**, by declaration ID in every case, and the 157 lambda sites are the 157 that `dubbi`
  counted, all distinct.
- **One lambda is in an interval, in one case, and it is a timer.** `ctk_tb/view/control_panel.py:983` is the
  argument of Tk's `after`, in the interval of the menu item «Blue»: work the app schedules, not the handler of
  the control pressed. The recorder does give a lambda its ID, so the count is by ID. The count by the
  functions a lambda calls is not measured: the shard keeps the IDs joined to a press, not the edges of a lambda.
- **The 44 reached are 43.** `porcupine/utils.py::run_in_thread.check`, the poll of a thread, was in the
  interval of «Create an issue on GitHub» in the earlier run and is in none of this one. The static sites of
  porcupine are the same, so the difference is the run's, not the change's; the rule's second clause, read to
  the letter, is not met by it either.
- **What the presses can say is little.** 21 intervals with calls, of 46 controls pressed, against 699 static
  sites: 43 of the 542 named ones (8%) and 1 of the 157 lambdas are in an interval. Of 165 presses tried, 119
  failed: 68 on a modal dialog that held the two Tk windows (34 each), 51 on a control no longer found after
  the tree changed (36 of them in suncal). A site the exploration never presses is not shown to be no handler.
- **A lambda given to a timer is among the sites**, as a named function given to one already was (`schedule` in
  the review below). The shape of the row holds the callee (`desktop:tkinter:*.after#arg1`), so a timer and a
  menu command are told apart by shape, not here.

The [two shards](results/49795830086/) are kept with the fields of the earlier ones.
`test_score.py::test_the_run_with_the_lambdas_keeps_the_named_handlers_and_counts_the_written_ones_apart` repeats
the table offline. `test_window_handlers.py` checks the row of Step 6 and the two edges on stand-in SCIP rows;
`tests/test_codebase_map_entries.py::DesktopTests` checks the tree reader's rows without an index.

### Verifying the 542 candidates

Freeze the population at the two shards of 49752491758. This is a separate precision audit. The original
threshold tests additional coverage and stays unchanged. Check every registration of each declaration
against the toolkit's documented argument role and the event visible in the pinned syntax tree.

1. Count a function once per project when at least one site binds it to a documented interface action,
   window or widget event. Include changes a program can also trigger. Report direct input separately.
2. Keep indirect and unverified cases apart, including custom signals, generic application notifications
   and callbacks whose event source cannot be established. A connection alone does not identify a UI event.
3. If all its sites only pass data, remove a connection, schedule work or install a non-UI callback,
   the original rule has supplied no interface registration for that candidate.

Record each site's evidence and count distinct IDs, giving confirmed sites precedence over uncertain sites.
Missing evidence stays unknown. A press interval never promotes a function. These are static registrations,
with no assumption that the project executed the site or that a user caused a call.

#### Findings

**360 of 542 (66.4%)** have a documented UI event at one or more sites. Of these, **235** have an action
such as a menu command, button, shortcut or pointer event. The other **125** have only widget or window
events among their UI evidence. **129** remain open. The **53** in the last column have no UI registration
among their recorded sites. The review does not rule out bindings elsewhere.

| Project | Candidates | Action | Widget only | Unclear | Other use only |
|---|---:|---:|---:|---:|---:|
| ctk-theme-builder | 54 | 42 | 6 | 1 | 5 |
| normcap | 37 | 7 | 2 | 15 | 13 |
| porcupine | 156 | 61 | 29 | 46 | 20 |
| suncal | 286 | 116 | 88 | 67 | 15 |
| tap-adql-sandbox | 9 | 9 | 0 | 0 | 0 |
| **Total** | **542** | **235** | **125** | **129** | **53** |

Gtimelog and Syncplay supplied no candidates. Repeating the original intersection on the 360 supported
functions finds **19** in **11 of the 20** intervals with calls. The other **341** did not appear in those
intervals. Nine of the eleven intervals contain several supported functions. Only two contain exactly one
(NormCap's “Ok” and an unnamed Suncal control). Even a single overlap cannot establish causation.

Of the **235 functions bound to actions**, **6** appear across the same 11 intervals, exactly one per
interval. In ctk-theme-builder, all six theme choices coincide with the same `reload_preview` function,
registered via `self.file_menu.add_command`. A unique match in the recording does not tell us which
binding ran.

#### Evidence

The [752 site annotations](results/49752491758/handler-audit.json) follow the original order in each project.
The snapshot supplies the callee expression, argument expression and last preceding positional string literal.
The last field is a review judgement for that site. The scorer uses the original project and declaration IDs.
The review adds no toolkit-specific rules to the product or scorer.

- **Action and widget.** Review the event as well as the receiving API. Examples include Tk
  [menu commands](https://www.tcl-lang.org/man/tcl8.6/TkCmd/menu.htm), [bindings](https://www.tcl-lang.org/man/tcl8.6/TkCmd/bind.htm),
  [virtual events](https://www.tcl-lang.org/man/tcl8.6/TkCmd/event.htm), [window protocols](https://www.tcl-lang.org/man/tcl8.6/TkCmd/wm.htm)
  and Dear PyGui [item callbacks](https://dearpygui.readthedocs.io/en/latest/documentation/item-callbacks.html)
  and [input handlers](https://dearpygui.readthedocs.io/en/latest/documentation/io-handlers-state.html).
  For Qt, compare the receiver and [signal](https://doc.qt.io/qt-6/signalsandslots.html) with the documented
  [button](https://doc.qt.io/qt-6/qabstractbutton.html#clicked), [action](https://doc.qt.io/qt-6/qaction.html#triggered),
  [selection](https://doc.qt.io/qt-6/qcombobox.html#currentIndexChanged), [edit](https://doc.qt.io/qt-6/qlineedit.html#editingFinished)
  or [table](https://doc.qt.io/qt-6/qtablewidget.html#cellChanged) event. A matching name on a custom
  receiver can still mislead. The audit does not prove the runtime type of every emitter.
- **Unclear.** `custom` covers project events such as `minusclicked` and `<<AfterSave>>`. `indirect` covers
  computed events, variable traces, callback registration without a known event and ambiguous senders.
  Their origin may require following a second binding or observing the application.
- **Other use.** `schedule` covers [deferred work](https://www.tcl-lang.org/man/tcl8.6/TclCmd/after.htm)
  and [timers](https://doc.qt.io/qt-6/qtimer.html). `data` includes the argument of a
  [background setter](https://doc.qt.io/qt-6/qtablewidgetitem.html#setBackground).
  The remaining uses are [logging](https://doc.qt.io/qt-6/qtlogging.html#qInstallMessageHandler),
  [I/O](https://doc.qt.io/qt-6/qiodevice.html#readyRead) and [removing a connection](https://doc.qt.io/qt-6/qobject.html#disconnect)
  (`logging`, `io`, `remove`).

#### Repeat the review

[49760639687](https://github.com/acaprino/daodan/actions/runs/49760639687) returned four projects and
failed on two calls at the same column in Suncal. The [Suncal retry](https://github.com/acaprino/daodan/actions/runs/49761148694)
used the SCIP callee to disambiguate them. The run checks the pinned revision and stops after the syntax
snapshot. It does not prepare or start the application. To repeat from a checkout containing this change, when the
owner asks for it, run

```sh
KIRI_HANDLER_AUDIT=49752491758 KIRI_CATALOGUE="examples benchmarks/gui-python/cases" KIRI_VERIFY=0 \
  uv run --with 'modal[api-proxy-support]' python benchmarks/module-runtime/corpus.py --out runs/handlers --wide \
  --only ctk-theme-builder,normcap,porcupine,suncal,tap-adql-sandbox
uv run --frozen --no-progress --with pytest pytest benchmarks/gui-python/test_score.py benchmarks/gui-python/test_window_handlers.py -q
```

In the numbered shard, each project's `sites` contains the three extracted fields in order. Compare them with
columns 4–6 in the annotations. The tests check the join, completeness and totals offline. They cannot validate
the judgement for a site. The 66.4% is a share of the reviewed population with static evidence. Runtime
precision and recall remain unmeasured.

## Limits

- One app per toolkit measures the toolkit through that app: a toolkit whose app stops for a cause of its own
  (a project's test, a network service) is not measured, and Result says so.
- `score.py` matches a start by its folder and words: a start written another way (a `python -m` for a script)
  counts as not found.
- Toga is not in the corpus: the two apps found (pinned and checked on 14 December 2026) do not start with
  `python -m` from a checkout, because Toga takes the app's formal name from the installed metadata; a Toga
  app enters when one starts from its own files.
- The window's title is the one the code sets; a title translated at run time by the locale may not hold it.
