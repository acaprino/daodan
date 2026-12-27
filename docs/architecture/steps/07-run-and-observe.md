# Step 07 · `run_and_observe` — Dynamic observation

[← Find entry points](06-find-entry-points.md) · [L3 · Pipeline 7 of 9](../../README.md#l3--architecture) · [Assemble graph →](08-assemble-graph.md)

> **Pipeline position:** Step 7 (`run_and_observe`, fifth step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-7-of-9--run_and_observe-observe-real-tests-and-live-ui) · **Index:** [`docs/architecture/README.md`](../README.md) · **Related:** [`daodan.core.delegated_tasks`](../../../daodan/core/delegated_tasks/README.md) · [AI touchpoints](../services/ai-touchpoints.md#command-discovery-task)

## Responsibility

Plan every test command and application start the project declares. Unless disabled, run the picked tests
in Daodan's container under an exact call recorder, and start and explore the picked apps, so that what really ran
closes holes the static steps left and proves which functions a control of the interface reaches.

Check [which interfaces can launch](../../technology-support.md#interfaces-and-devices) and
[which controls have been tested](../services/ui-agent/lettori.md#copertura-per-interfaccia) for your toolkit.
The [UI agent guide](../services/ui-agent/README.md) follows a click on Chromium, Tkinter and GTK.
The [native gesture benchmark in Kiri](../../../benchmarks/ui-vision/step7.md) uses the step's
drivers, Python recorder and host-side graph join. The ordinary step keeps its scripted exploration.
See the [integration plan](../../plans/esplorazione-ui-guidata-dall-ai.md#dal-benchmark-al-passo-7)
for the remaining checks before enabling a model during an analysis.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `run_and_observe` (`RunAndObserve` in `daodan/core/pipeline/__init__.py`) |
| **Reads** | `RunAndObserve.INPUTS`: `snapshot`, `premap` (`tests`, `starts`, `builds`, `targets`, `services`, `ci_steps`), `technologies`, `modules`, `entry_points`, `edges` (`engine-edges.sqlite`); the commands the person and the assistant stated (`commands.py`) and `ui.json`; the mode `run_commands` (`dynamic.RUN_COMMANDS`: `none`, `preselected`, `chosen`) |
| **Planning records** | The [`commands` task](../../../daodan/core/delegated_tasks/README.md#the-commands-task) writes `commands-box.json` (a stub without an engine). Each run writes the alternatives to `dynamic-runs/offered.json` and the base plan to `dynamic-runs/base.json`. |
| **Module edges** | Before command discovery, `script_discovery.assist` calls `modules.ensure_graph` to fill missing `imports` and `calls` in `modules.json`. In a full pass this step writes them [before step 8](../../adr/2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md). |
| **Observation records** | When commands run, `code_graph.write_observed` stores observed edges in `engine-edges.sqlite`. Observer records go under `dynamic-runs/<observer>/`, Dockerfile test stages in `dynamic-runs/stages/stages.json` and explored controls in `observed-controls.json`. The prediction and the outcome of each start go in `dynamic-runs/app/attempts.jsonl`. |
| **Executes project code** | Only in Daodan's container (`EXECUTES = "container"`, through `container.run_in_container`) |
| **Failure** | A missing, corrupt or stale [pre-map](04-find-modules.md#pre-map-ownership-and-recovery) raises `StepFailed` before command discovery, even in mode `none`. On observation failure the static graph remains available. |
| **Default** | `chosen` uses the local selection, or the preselection when no choice exists. An empty selection stays empty. With `none`, the step lists alternatives and ends `step.skipped` without starting a container. [Execution decision](../../adr/2026-12-21-verify-only-selected-suites-before-application-starts.md) |

The step guarantees that planning runs nothing, that a command is never guessed, and that an observed edge proves a
call can reach a callee, never that it reaches only that one. A call no test executed keeps what the static steps
gave it. How one module is prepared, built, tested and started is the contract of
[`module-preparation-and-start.md`](../../specs/module-preparation-and-start.md).

**Example.** In a test, `gateway.charge(order)` reaches the cash gateway, and the map gets that arrow as observed. It
does not say that the shop never charges a card: the test paid in cash. A run adds what it saw and never removes what
the earlier steps found.

### Contract departures

Where the code departs from [`pipeline-contract.md`](../../specs/pipeline-contract.md#the-nine-steps):

- **A model engine inside the step.** The contract says a step knows no model engine. `discover_commands` runs the
  `commands` task, and `delegated_tasks.ensure` resolves the task's engine from its setting in the environment. The
  task runs in every mode of `run_commands`, `none` included.
- **An input the step does not declare.** `RunAndObserve.INPUTS` does not name `ui`, the output of `find_modules`
  that holds `ui.json`; `script_discovery.proposed` and `app.explore` read it (`ui_context.recorded`).
- **A chosen proposal runs without confirmation.** The contract says the step never runs a `proposto` command the
  person did not confirm. With `chosen`, `dynamic.picked` runs every alternative the person ticked in the App, a
  `proposto` one included (`dynamic._same` names it by its words); `commands.confirm` is not called. A proposal is
  never run with `preselected`.

The departures of the `commands` task itself are in
[AI touchpoints](../services/ai-touchpoints.md#contract-departures).

## Mechanics

| Module | Role |
|---|---|
| `dynamic/__init__.py` | The step (`run`), the alternatives (`offered`, `preselected`, `picked`), CI services and steps (`services`, `ci_steps`), the join by position (`join`), the observer contract (`malformed`) |
| `dynamic/python.py`, `javascript.py`, `jvm.py`, `go.py`, `dotnet.py`, `rust.py`, `clang.py` | One observer per technology, with its recorder beside it (`python_record.py`, `javascript_record.js`, `jvm_record/`, `go_record.go`, `dotnet_record/`, `callgrind.py` with `callgrind_run.py` and `callgrind_sites.py`) |
| `dynamic/runner.py`, `module_runtime.py`, `app.cjs` | The container run of a build, test or start: runner families, preparation scripts, readiness, memory accounting |
| `dynamic/app.py`, `explore.cjs`, `webkit.cjs`, `login_wall.cjs`, `window_probe.py`, `window_reader.py`, `window_tk.py` | Surface planning and the exploration of a started app |
| `dynamic/recipe.py` | What each selected start gets beside its command (`Needs`, for the plan and the run), said before it runs, and the record of prediction and outcome |
| `dynamic/start_dialogue.py`, `ui_dialogue.py` | What the person is asked between two runs of the starts, and the conversation of the App it is asked in |
| `dynamic/execution_cache.py` | Reuse and retry of a run |
| `commands.py`, `script_discovery/`, `delegated_tasks/commands.py` | Stated commands and their authors, proposals from `ui.json` and from the `commands` task |
| `test_runners.py` | The runner names the pre-map and the observers share |

### Observers

Each observer declares `NAME`, `VERSION` and `LANGUAGES` and gives `plan` (from the pre-map alone) and `observe` (in
the container). The resolver of its rows is `NAME@VERSION`.

| `NAME` | Languages | Runs | Recorder |
|---|---|---|---|
| `dynamic-record-python` | Python | `pytest`, `unittest`, `tox` | `sys.monitoring` |
| `dynamic-record-javascript` | JavaScript, TypeScript | the runners of `test_runners.JAVASCRIPT_RUNNERS`, the project's own Playwright tests included | Daodan's call recorder |
| `dynamic-record-jvm` | Java, Kotlin | Gradle, Maven, Ant, sbt (`jvm.RUNNERS`) | a Java agent |
| `dynamic-record-go` | Go | `go test` on an instrumented, disposable copy of the sources | source instrumentation |
| `dynamic-record-dotnet` | C# | `dotnet test` | [Daodan's IL rewriter and a startup hook](../../adr/2026-12-11-record-dotnet-calls-with-daodans-own-il-rewriter-and-startup-hook.md) |
| `dynamic-callgrind-rust` | Rust | `cargo test`, also for a suite of [cargo-nextest](../../reference/build-tools/cargo.md#a-suite-of-cargo-nextest) | Valgrind Callgrind |
| `dynamic-callgrind-clang` | C, C++ | `ctest`, `meson test`, `bazel test`, a makefile's `check` or `test` goal | Valgrind Callgrind |

Every recorder is exact: a site is `{file, line, column, name, role, callees}`, never a stack sample, which names
no call site
([Observe calls with exact recorders injected through the command's environment](../../adr/2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md)).

**Example.** Cedar's Rust test launches the shop binary and checks its status.
Cargo starts the test under Callgrind once. The child is followed by that recorder
even if the test starts it with a clean environment.

The [Cargo runner removes its own setting](../../adr/2026-12-26-run-a-test-that-timed-out-under-callgrind-once-at-normal-speed.md)
before starting the test. A failed suite reports its recorded outcome, and its recorded calls are kept.

Callgrind slows a program tens of times, so a deadline of the project can pass for that alone. Where CTest gives a test
the status `Timeout`, or the error a Rust test ended with holds the words of a timeout value, `dynamic/callgrind_run.py`
runs that test once more, alone and without Callgrind, in the same container. No test of Bazel, Make, Autotools or a C
or C++ script runs again: a timeout there is `tests_failed`. Meson has no time limit under Callgrind. No limit gets
longer, and the command is not repeated. The two outcomes stay apart: `tests` are the recorded run's, and `normal_speed`
has each second one beside the exit code its program had under Callgrind. A test that then passes is named by the gap
`recorder_timeouts`. Every other failure stays `tests_failed`. The run's `exit_code` is the one its command ends with.
Cargo and CTest end with 0 where the second runs explain every failure. A script can also go on after a failed test and
end with 0: the gap is then still `tests_failed`.

**Example.** Cedar's test gives the shop server five seconds to answer. Under Callgrind it fails with `operation timed
out`. It runs again at normal speed and passes, so you read that Callgrind made it late, not that the shop is broken.
What it would have called after those five seconds is missing from the map, and the gap says so. A test that fails with
`left: 3, right: 4` does not run again.

### The run

1. **Discover commands** (`RunAndObserve.discover_commands` → `script_discovery.assist`). The `commands`
   [delegated task](../../concepts/glossary.md) (`module_commands` `VERSION = 16` by default whenever an AI profile is
   configured, reusing `runnable-box.json` from Step 4 and exposing every non-source operational script, task file and
   container/service configuration under `FILES:` for whole-file second-turn reading while withholding private `.env`
   values) reads the static graph and confirms, corrects or proposes starts and tests
   ([AI touchpoints](../services/ai-touchpoints.md#command-discovery-task)). A failure here is a warning, never the
   step's.
2. **Plan** (`dynamic.run`). The planner reads `premap.current(manifest)` even when no observer applies.
   It merges the stated commands and proposals from the `commands` task and `ui.json` in memory
   (`script_discovery.proposed`). Each observer whose languages have a fresh graph plans from that model.
   The alternatives are written to `dynamic-runs/offered.json`, with the app's
   starts and the Dockerfile stages. Beside them, `dynamic-runs/base.json` (`dynamic.base`, `dynamic.base_of`) is the
   base plan: what each slot preselects from the project's declarations alone, never a command the person stated or a
   proposal, as the items of a plan of the model (`module_commands.item`): a declared test has the words of its FOUND
   fact, not the observer's; each test comes after the CI steps its job runs first and each start that needs a build
   after that build. Its `revision` is the identity of the whole plan, places included. Stating, choosing or a new
   answer of the model leaves it as it is. `dynamic.command_slots` separates independent suites that an observer
   plans together in one folder with the same runner. The App uses the resulting `suite` on each additional
   declaration to keep selections and local variable values separate.
   - The sources of a command, in order (`dynamic.SOURCES`): `user`, `assistant`, `ci`, `project`, `convention`.
   - A proposal (grade `proposto`, proposed: the assistant's, or a command the person did not approve on this computer) is offered and never
     preselected. It becomes the person's (`confermato`, confirmed) only through `commands.confirm`
     ([Keep each stated command as a log, with its source and author, and trust only what the person approved](../../adr/2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md)).

     **Example.** The project declares no start command, and the model proposes `npm run demo`. You find it in the
     list as `proposto`, and with the preselected commands nothing starts. It runs only if you choose it.

   - A command whose runner no observer declares goes to the observers of the units of its folder, where the
     recorder enters it from its environment (`dynamic.scripted`). .NET's recorder does not follow such a command.
3. **Pick** (`dynamic.picked`). The App asks once for the whole step. On Yes, `dynamic.all_commands` includes
   one alternative per eligible suite, one start per app folder and each named CI stage.
   Retry replays the locally approved set (`commands.chosen`). New defaults remain outside this set.
   The plan lists missing approvals under `none_chosen`. MCP and the CLI can ask for `preselected`.
   The module launcher verifies only matching suites in its own environment. A command-line flag
   identifies who chose a suite. The selected source, folder, runner, declaration and arguments
   identify the check. A failing test leaves the module unverified and the start still runs.
   A test step's variables require an explicit choice
   to enter the start environment. Nested pytest suites without an independent run get `not_planned`.
   A [local choice](../../reference/configuration.md#project-settings-in-kiri) can grant file assignments
   (`file_env`) and process variables (`env`) independently. A change to a suite's arguments invalidates
   its private selection. A BuildKit test stage rejects private test inputs.
4. **Run the tests.** Every host the project declares passes `egress.preflight`, then the engine is asked once.
   CI services follow the test folders of their jobs. Unbound jobs use the root. Resolve service versions and
   diagnostics inside the folder. Separate different service or preparation contexts before execution,
   and the steps a CI job runs before the tests (`ci_steps`) run at the end of the preparation
   ([Run CI and Compose services with their consuming modules](../../adr/2026-12-22-run-ci-and-compose-services-with-their-consuming-modules.md)).
   A run's tests end in one state of `dynamic.TESTS`: `ran`, `timeout` (exit 124, or 137 at the limit), `killed`
   (137 before it), `not_started`, `no_tests`.
5. **Join** (`dynamic.join`). Each observed call is placed on the snapshot's reference at the same position and
   saved by `code_graph.write_observed` with confidence `observed`. Project destinations retain their
   declaration IDs during deduplication, including same-named lambdas at different positions in one file.

   **Example.** A shop test monkeypatches `payments.charge` with `fake_charge` in `tests/test_payments.py`. Daodan
   records the run without marking a conflict on the proven product link to `gateway.charge`, so the checkout flow
   stays `verified`.
   A language's outcome is `observed`, or why not:
   `no-observer`, `no-static-graph`, `not-run`, `unavailable`, `failed`, `not-observed`.
6. **Stage tests** (`dynamic._stage_tests`, `runner.stage_tests`): a Dockerfile stage the CI builds by name is built
   with BuildKit, and its `RUN` instructions are the check
   ([Build the Dockerfile stage a CI names as a test](../../adr/2026-12-06-build-the-dockerfile-stage-a-ci-names-as-a-test-read-with-buildx.md)).
7. **Start and explore the apps** (`dynamic._app`, `app.plan`, `app.observe`). The start uses the selected
   tests for module verification. If a suite needs private inputs that shared verification cannot isolate,
   Daodan stops that module and explains why. The observer can run the suite separately. Each module with
   private start inputs gets a separate copy. [Delivery](../services/secrets-and-masking.md#reading-a-private-file-at-start)
   waits for successful preparation and build and for the test phase to finish. The result keeps
   required checks under `work[].tests`.

   **Example.** Cedar approves a private setting for its web start. The build and tests see only
   placeholders. If a test fails, the approved start can still receive the setting and answer
   a request. Its module stays `not_verified`. A failed build prevents delivery and startup.

   Before anything is built, the [start recipe](../../specs/module-preparation-and-start.md#the-start-recipe) says
   whether each selected start is `ready`, `to_verify` or `incomplete`, and why. The outcome is recorded beside it.

   In the App Daodan [asks the person](../../specs/module-preparation-and-start.md#what-the-person-is-asked-during-the-run)
   for a variable a start lacks and for the user and the password of a login, and starts again what got an answer.
   The prediction changes no plan, no command and no outcome. The App shows the same state for every start it offers,
   [before the approval](../../specs/module-preparation-and-start.md#before-the-approval).

   Services without a UI appear in the plan and start without a browser. For
   web content `explore.cjs` reads the controls from the accessibility tree and presses each once, within `LIMITS`
   (25 pages, 300 presses, 900 seconds, depth 3). Value fields (text boxes, sliders) are not pressed. The exploration
   is seeded with the static page routes of Step 6. What a press ran is kept in `observed-controls.json`
   ([Explore programmatically first](../../adr/2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md)).

   **Example.** Daodan opens the shop, presses the button Add to cart and records which functions ran. The page also
   has a price slider, outside any form. Daodan does not move it, because somebody has to choose a value. What only
   the slider changes was never tried, which does not mean that it is broken.

**Lifetime of passive results.** `observed_entries.expire_passive` removes the
previous step's `passive` and `passive_gap` from the working observations before
planning. This also covers skipped steps and launcher exceptions. Other controls
retain their normal snapshot and dependency checks. Saved revisions stay intact.

**Explicit passive request.** The [ordinary launcher](../../specs/proposed/zap-passive-scan.md#current-behaviour)
keeps the web visit and records the isolation gap. It starts no scanner. The
execution group requests [individual results and logs](../services/container-and-egress.md)
from Kiri and keeps its first execution if network approval arrives late.
Preparation can still retry. An exploration with explicit choices bypasses
the exploration result cache for both reading and writing.

**Reuse and retry** (`execution_cache.py`, [Retry observation failures caused by the
environment](../../adr/2026-12-22-retry-observation-failures-caused-by-the-environment.md)). A run whose tests ended
`ran`, whatever their exit code, is reused on the same key even if it placed no row. Every other outcome, and a run with
an unplanned gap of `execution_cache.RETRIED` (`service_unavailable`, `ci_step_failed`, `ci_step_not_run`,
`approval_required`, `host_unreachable`, `host_denied`, `toolchain_unavailable`, `memory_limit_reached`,
`passive_scan_not_started`, `passive_scan_not_finished`, `proxy_connections_full`, `execution_not_repeated`,
`display_failed`), runs again at the next analysis where its slot is picked. So does a run whose observed rows a rebuild
of the static graph replaced.

**Example.** One test of the shop fails. The suite still ran to its end, so the next analysis of the same code does
not run it again: Daodan expects the same result. A suite stopped by the time limit or by lack of memory does run
again, because the next try can end differently.

**Memory** (`runner.shape`,
[Size project containers like a CI runner](../../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)).
A container takes the memory the person set for the project on this machine (`commands.memory_gb`, kept in the
per-user cache), else what the host has free as the container starts (`runner.automatic`). A build, test or start
during which the kernel's `oom_kill` count rises is the gap `memory_limit_reached` (`module_runtime.memory_kills`).

### Mobile web testing

Daodan runs your project's Playwright test command in Kiri. If your suite selects a
[mobile device profile](https://playwright.dev/docs/emulation#devices), Playwright emulates its viewport,
user agent and touch support in the browser. A test can tap **Add to cart** on a phone layout and check
that the displayed total changes. Your suite defines the profiles, actions and assertions.

When exploring a module, Daodan reports its detected native Android and iOS targets as [gaps](#explicit-gaps-and-edge-cases).
It does not launch native apps on physical devices, Android emulators or iOS simulators.

### Active surfaces

A surface is what an app's interface runs on. The closed list is `registry_build.SURFACES`; `dynamic/app.py` runs the
ones in `ACTIVE` and records a gap for the others.

| Surface | State | How it runs |
|---|---|---|
| `web` | Active | Headless Chromium with Playwright |
| `webview` | Active | Electron through Playwright's `_electron` pilot, Tauri through WebKitGTK's Web Inspector (`webkit.cjs`) |
| `desktop` | Active, only where a start or a `ui.json` target states it (`STATED`), or where what starting a Python program runs uses a desktop toolkit, walked on Python's graph of `link_calls` (scip-python): what importing its module runs and what its function calls (`script_discovery/launchers.py`, `reaches`; the same walk puts a start on any surface the registry gives the toolkit it reaches, `tui` or `webview` too), unless the targets `ui.json` gives the folder are all on other surfaces (`app.stated`) | The start runs on a private X11 display, inside a session bus of its own, and is ready when a window is visible (`DAODAN_READY_WINDOW=1`, `window_probe.py`): any window, a splash screen or an error dialog too. Its controls are then read by the reader of its toolkit ([Desktop windows](../services/desktop-windows.md#readers)): Tk's own `send` for a Tk application (`window_tk.py`), the accessibility bus for the others (`window_reader.py`, AT-SPI: Qt 6, GTK 3 and GTK 4 put them there; Kivy and Dear PyGui put none). A Python start runs under the call recorder: the calls made until the window showed are saved as observed edges of the run `app`, apart from the tests' (`edge_store.RUNS`); each start's replace only its own (`app.startup`). Where the exploration is asked, the driver presses each control a press is the use of (a button, a menu item, a check box, a tab), through the reader that read it, between two marks of the recorder (`pressWindow`, `app.cjs`): the presses are kept as one page of the exploration, `window:/`, and a pressed control whose interval holds calls of the project is an observed entry as a page's control is. One start and one reading: a press that ends the app leaves the controls after it unpressed, and what a press reveals (a dialog, a second window) is not read again |
| `tui`, `android`, `ios`, `windows` | Deferred, whether a start, a module's technology, a platform target of the pre-map (`record['targets']`) or a `ui.json` target names it | Not run: the gap `ui_execution_deferred:<surface>` names the folder and, where known, the technology, the module and the file that declares it. A start's own gap takes the place of its technology's |

- **Which surface a start runs on (`app.surface`):** the surface the start states, else the first surface of its
  folder (`app.surfaces`: the `ui.json` targets of the folder where there are any, else the technologies of the
  module there, active ones first), else `web`. A module's technologies never give `desktop`: a toolkit among them
  says its files use it, not that the start opens a window.
- **A folder the UI model does not name** is started and explored as when no model ran
  ([decision](../../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)). Chromium is not installed when no planned
  start needs it.

  **Example.** The shop has two sites, `apps/shop` and `apps/admin`, and the model names `apps/shop` alone. Daodan explores
  both, and the map shows `admin` as an application found by the run.
- **Webview coverage.** The [Kiri controls](../../../benchmarks/minimum-product/w3.md#web-and-webviews)
  verify the appearance of a new button after a click in Chromium, Electron and Tauri.
  The WebKitGTK driver observes only the first Tauri window and its main document.
  Other windows, frames and shadow roots remain outside this measurement.
- **Desktop starts that are not Python.** Those that [the build tool or a desktop entry](../../adr/2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md)
  puts on `desktop` (Rust, C and C++, .NET, Go, Gradle, Maven, or any program a menu entry runs) use a private X11
  display, unless an explicit UI assessment rules out an inferred surface. A Go one is compiled first, in the time of a
  build. Their controls are read and not pressed. A visible window, test completion and an observed interaction are
  separate facts.
- **Verified HTTP starts.** `app.cjs` matches listening sockets in procfs to descriptors
  of the processes it started (the members of the start's session). It checks declared and printed ports as well as ports
  discovered at runtime. An unverified listener gets no HTTP probe. The runner reports
  the reason under `not_ready`. Image starts have a separate Kiri service lifecycle.
  [Process outcomes](../../adr/2026-12-22-separate-process-outcomes-from-observation-coverage.md) keep HTTP status and path,
  command completion, worker liveness and partial observations distinct.
  A private setting can mask even one digit of an HTTP status. In that case the runner
  drops the probe, keeps the independent start state and reports `output_withheld`.
  A plain TCP check requires an owned listener too. The fallback probe for a command
  with no stated interface carries `surface_defaulted`. If the driver times out
  before writing a receipt, the launch gap retains the timeout exit code.
- **Page results.** Chromium records the main document response when available.
  A navigation failure or HTTP error sets `exploration_incomplete` on the affected
  launch. The map retains `http_error` on its screen, the highest observed error
  code when visits share a route. Recording a server interval signals only processes
  in the launch session that report an installed handler. An unrecorded app keeps running.
- **Browser presses.** In `observed-controls.json`, `run_id` identifies the browser
  exploration and `press_id` identifies one dispatch in that run. Keep the first ten
  fetch, XHR and same-origin main document HTTP requests in order, including form
  submissions. `requests_omitted` counts any others. Each
  `status` is the matching response code, `unanswered` at interval close or
  `withheld` after masking. A failed transfer also carries `failed`. The final
  `effect` distinguishes staying on the same page, navigation and leaving the app.
  A matching route edge keeps one example. The complete bounded record stays
  with its control. [Limits on attribution](../../adr/2026-12-22-bind-web-responses-to-browser-requests-within-one-press.md).
- **Addresses in the exploration report.** `explore.cjs` uses the full URL for navigation,
  source lookup and login detection. The WHATWG URL parser removes credentials, queries and
  fragments from the HTTP addresses written for pages, links, requests, destinations,
  popups and script examples. Every query the browser context sent, popups included, is also
  written as `?[query]`, before any text is shortened, in the report's free text (Playwright's
  errors, page errors, page text), in `between_error`
  and in the app's log ([masking](../services/secrets-and-masking.md)). Paths, labels and the
  application's other output can still contain sensitive text. This reduction alone does not
  establish a safe export for traffic.
- **Exchanges per visit.** Each browser and Electron visit writes `exchanges` on its page or
  control: responses from the app's origin by network, cache and service worker, failed requests
  by Chromium's error name and requests to another origin. The counts come from the context's
  events and Chromium's cache events, with a `Network` domain that keeps no bodies, and add no
  request. The report says how many visits opened and closed. A press after a lost proxy fails
  with Chromium's error and the presses saved before it stay. A Tauri window has no counts.
  The counts never prove that every exchange was seen
  ([measure](../../../benchmarks/zap-proxy/README.md#browser-exchange-accounting-before-measurement)).
- **Auxiliary reads.** The debugger and coverage collector match a script by parsed
  protocol, host and effective port. The reader accepts a separate source map only
  on that origin. It disables automatic redirects in its own Playwright client.
  An unavailable map leaves the script unmapped. This restriction does not change
  the redirects followed by the application's browser.
- **Login walls.** `login_wall.cjs` reads a login from standard signals only (a `401` document, credential fields by
  `type` and `autocomplete`, a navigation carrying OAuth 2.0 or SAML parameters).
  [The detector](../../adr/2026-11-30-detect-login-walls-from-standard-signals-without-a-model.md)
  receives no personal credentials. The explorer fills forms with synthetic values by HTML type.
- **With the person's login.** The driver types the user and the password that
  [the person gave](../../adr/2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md#the-login) only in a login of
  the app's origin, before a session, and answers with them an HTTP login of that origin, also for the scripts and the
  source maps it reads. The press waits for its requests up to `login` (30 s). The arrival proves nothing: the session
  begins when a page that had been sent to the login opens with the cookies and the `localStorage` the press left. Up to
  `proofs` pages (3) are tried. The pages sent to the login are then read again, and so is the one the press arrived at.
  A visit that ends at the login again has the same press made once more, up to `signIns` times a run (3). The record's
  `limits` has the three bounds.
- **After a password form.** When the explorer fills a password, the form passes browser validation and
  the submit control is pressed, it reads the same tab on the app's origin. The press stores an
  [`arrival`](../../../benchmarks/ui-flows-auth/arrival.md) with the reduced URL, a login signal and up to
  30 controls by role, name and occurrence. It does not repeat the form to press those controls, which add no presses
  or handler evidence. After synthetic values it queues no visit and copies no cookies: `login_not_passed` still
  describes clean visits, and an arrival without a visible login leaves access unverified.
- **Guided visits in synthetic benchmarks.** A library pilot can supply `onArrival` to keep the same
  tab open after the scripted measurement closes. The [text session](../../../benchmarks/ui-vision/session.md)
  accepts one button at a time. The [MCP agent](../../../benchmarks/ui-vision/agent.md) can also request
  a crop and propose a point when the required button is missing. With native desktop readers enabled,
  it calls `readWindow` again after each action and passes one selected control to `pressWindow`. The test window
  counts callbacks in place of a project recorder. These runs establish UI effects only. Standard
  launchers install neither the guided callback nor the agent's MCP server.
- **In the map:** the envelope turns `ui.json` targets and the explored pages into `dispositivo` (device),
  `applicazione` (application) and `schermata` (screen) nodes, and a press that navigated into an `attiva`
  (activates) relation between two screens (`visual._ui_nodes`,
  [Model UI navigation as `attiva` edges between existing species](../../adr/2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md)).
  The species are defined in [Map model](../../concepts/map-model.md#species).

## Gaps

### Explicit gaps and edge cases

Every gap is a `gap` event of the step with its `kind`, `detail` and, where known, `remedy`. A run that only plans
says none of them.

| Kind | Cause |
|---|---|
| `no-observer` | A language has a fresh static graph and no observer |
| `no-static-graph` | An observer's language has no fresh graph in the store: an observed edge answers a reference of a graph that is there |
| `no_test_command`, `no_tests` | The project declares no test command for a unit, or the command ran no test |
| `runner_not_observed` | A declared command that no observer took |
| `chosen_command_gone` | A command the person chose that this analysis does not offer |
| `observer-failed`, `observer-malformed` | An observer raised, or its result breaks the observer contract; nothing of it is kept and the other observers run |
| `tests_not_started` | A run's tests, or a Dockerfile stage's build, did not start; the detail gives the cause |
| `service_unavailable`, `service_incomplete` | A CI service does not start, or starts without part of what its job declares |
| `tests_not_in_ci`, `ci_step_failed`, `ci_step_not_run`, `ci_step_incomplete` | No workflow Daodan reads runs these tests; a CI step before the tests failed or could not run; a test step's variables do not all reach the tests |
| `approval_required`, `host_unreachable` | A declared host nobody decided stops the run before it starts; a failed restore names a declared host it could not reach |
| `memory_limit_reached` | The kernel killed a process at the container's memory limit |
| `no_start_command`, `start_runner_not_supported` | The project declares no start, or a start whose runner family the step does not prepare |
| `build_failed`, `app_not_started`, `explore_failed`, `browser_unavailable` | The app's build failed, it did not become ready, its exploration failed, or Playwright could not prepare the browser |
| `sequential_starts` | Multiple process servers answered during separate runs. Requests from one to another may have failed. |
| `ui_execution_deferred:<surface>` | A deferred surface, or `desktop` where no start of the folder states it |
| `window_not_explored` | A native window opened: its controls were read by its toolkit's reader (`window_tk.py`, `window_reader.py`; the app's `read` and `controls`) and none was pressed (its toolkit gave none, or no call recorder ran), or a press ended the app before the others |
| `login_not_passed` | Pages of the exploration show a login it did not pass; the gap counts them, a login in a dialog over a public page included. Its [keys](../../reference/gap-kinds.md#the-keys-of-login_not_passed) say what became of the person's user and password |
| `frontiers_not_observed` | An explored app runs beside non-HTTP services (a database, a cache, a queue), whose calls are not instrumented ([Reject OpenTelemetry auto-instrumentation for runtime frontiers](../../adr/2026-12-01-reject-opentelemetry-for-runtime-frontiers.md)) |

**Example.** Daodan starts the shop's web app and its server, but never both at the same time. It presses Order in the
web app, and `POST /orders` finds nobody to answer. `sequential_starts` names the two folders. The request can have
failed for this reason alone, so do not read it as a defect of the shop.

**Example.** The shop also has an Android app in `mobile/`. Daodan starts the web page and not the phone app, because
it runs no emulator. The gap `ui_execution_deferred:android` names the folder and the file that declares the app. The
phone app was not tried, so the map says nothing about whether it works. The shop's `TillAdmin`, written in .NET with WPF,
has the gap `ui_execution_deferred:windows` for the same reason: it is for Windows alone, and Daodan's container is Linux.

[Gap kinds](../../reference/gap-kinds.md#run_and_observe) has more examples: a test that fails, a missing service, a
page behind a login.

Observers and `explore.cjs` add gaps of their own tool (`recorder_failed`, `explore_cap`, `page_without_controls`
among them). The gaps of one module's preparation, build, tests and start (`not_ready`, `port_not_declared`,
`display_failed` among them) are in
[`module-preparation-and-start.md`](../../specs/module-preparation-and-start.md#4-start-and-readiness). The states
`not-run` and `not-observed` of a language are outcomes, not gaps: Step 8 says the `not-observed` gap, with the
outcome's `reason`, for every language left with no observed edge.

## Handoffs

- [08 · `assemble_graph`](08-assemble-graph.md) reads the step's result: the languages' outcomes, `ui_controls` and
  `ui_gaps`. It reports what a run left unobserved, the files no test executed and the observed edges that
  contradict a proven one (`pipeline.RUNTIME_GAPS`).
- The links read `observed-controls.json` as entries (`observed_entries`, `flows._observed_entries`); see
  [06 · `find_entry_points`](06-find-entry-points.md).
- `edge_view` gives an observed end only where neither the store's proven rows nor the lexical resolver answer
  ([05 · `link_calls`](05-link-calls.md#reading-the-store)).
- The App and the plan read `dynamic-runs/offered.json` (`dynamic.offered_of`).
- Upstream: [02 · `read_code`](02-read-code.md), [04 · `find_modules`](04-find-modules.md),
  [Container & Egress](../services/container-and-egress.md).

---

[Reading guide](../../README.md#l3--architecture) · [How do requests meet routes in the graph? →](08-assemble-graph.md)
