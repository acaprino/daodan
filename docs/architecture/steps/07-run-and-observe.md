# Step 07 · `run_and_observe` — Dynamic observation

> **Pipeline position:** Step 7 (`run_and_observe`, fifth step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-7-of-8--run_and_observe-observe-real-tests-and-live-ui-opt-in) · **Index:** [`docs/architecture/README.md`](../README.md) · **Related:** [`daodan.core.delegated_tasks`](../../../daodan/core/delegated_tasks/README.md) · [AI touchpoints](../services/ai-touchpoints.md#command-discovery-task)

## Responsibility

Plan every runnable test command and application start declared by the project. Only when explicitly enabled, execute selected test suites under exact call recorders and explore started web/webview apps in an isolated container pod to close static call holes and prove UI control handlers.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `run_and_observe` (`RunAndObserve` in `daodan/core/pipeline/__init__.py`) |
| **Inputs** | `RunAndObserve.INPUTS`: Step 2 `snapshot`, Step 4 `premap` (`tests`, `starts`, `builds`, `targets`, `services`, `ci_steps`), `technologies` and `modules`, Step 5 `entry_points`, Step 6 `edges` (`engine-edges.sqlite`); also user/assistant commands (`commands.py`), `run_commands` mode (`none` \| `preselected` \| `chosen`) |
| **Outputs** | Before anything runs, writes the `commands` task's record `commands-box.json` (`RunAndObserve.discover_commands`, version 6, a stub until an engine is set for it); always writes `dynamic-runs/offered.json`; when enabled, writes observed edges into `engine-edges.sqlite` (`code_graph.write_observed`), Dockerfile test stage results into `dynamic-runs/stages/stages.json`, and UI control traces into `observed-controls.json` |
| **Executes project code** | Always only inside Daodan's container (`EXECUTES = "container"` via `container.run_in_container` + pod services) |
| **Failure policy** | Non-fatal (`WITHOUT = "the graph is the static one; run the analysis again"`) |
| **Default behavior** | Opt-in (`run_commands = "none"`): plans all alternatives without starting containers, then ends with `step.skipped` |

## Source modules and catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/dynamic/__init__.py`](../../../daodan/core/dynamic/__init__.py) | Step entry point (`run`), alternative planning (`offered`, `preselected`, `picked`), CI service/step wiring, position-based join onto snapshot references (`join`), contract validation | Package in `daodan/core/` |
| `daodan/core/dynamic/python.py`, `python_record.py` | `dynamic-record-python`: runs Python tests (or generic scripts) under `sys.monitoring` | Package in `daodan/core/` |
| `daodan/core/dynamic/javascript.py`, `playwright_*.cjs`, `control_coverage.js` | `dynamic-record-javascript`: runs JS/TS tests (or generic scripts) under Daodan's call recorder, the project's own Playwright tests included | Package in `daodan/core/` |
| `daodan/core/dynamic/jvm.py` | `dynamic-record-jvm`: runs Gradle, Maven, Ant and sbt tests (`jvm.RUNNERS`) under a Java agent (Java & Kotlin) | Package in `daodan/core/` |
| `daodan/core/dynamic/go.py` | `dynamic-record-go`: instruments a disposable copy of Go sources and runs `go test` | Package in `daodan/core/` |
| `daodan/core/dynamic/dotnet.py` | `dynamic-record-dotnet`: runs `dotnet test` under Daodan's recorder (C#) | Package in `daodan/core/` |
| `daodan/core/dynamic/rust.py`, `clang.py`, `callgrind.py`, `callgrind_sites.py` | `dynamic-callgrind-rust` (`cargo test`) & `dynamic-callgrind-clang` (`ctest`, `meson test`, `bazel test`, Make's `check` or `test` goal): exact call recording under Valgrind Callgrind | Package in `daodan/core/` |
| `daodan/core/dynamic/app.py`, `runner.py`, `app.cjs`, `explore.cjs`, `webkit.cjs`, `login_wall.cjs` | Launches declared `web` / `webview` apps (the runner families of `runner.FAMILIES`, with the task runners of `runner.TASK_RUNNERS`: Node with npm, pnpm, Yarn and Bun, Angular's `ng serve`, Cargo, Go, .NET, Python, Gradle, Maven and the others it lists; container `image` starts of a Dockerfile or a Compose service, built with BuildKit) and presses UI controls via Playwright/Chromium, Playwright's `_electron` pilot, or Tauri WebKitGTK Web Inspector on Xvfb | Package in `daodan/core/` |
| [`daodan/core/commands.py`](../../../daodan/core/commands.py), `dynamic/execution_cache.py`, [`observed_entries.py`](../../../daodan/core/observed_entries.py), [`daodan/core/delegated_tasks/commands.py`](../../../daodan/core/delegated_tasks/README.md) | Command precedence/persistence (in `.daodan` `commands` / `command_choice`), the memory the person gives the project's containers on this machine (`memory_gb`, in the per-user cache; `runner.shape`: without it the container is sized as it starts from the host's free memory, a CI runner's 4 CPUs and 16 GiB at most, `runner.automatic`; no container has a fixed memory: `container.run_in_container` and `container.build_image` give each what the host gives as it starts, never under what its tool starts with, `container.granted`); a module's build, test or start that fails while the kernel's `oom_kill` count of the container rises is the gap `memory_limit_reached` and the live phase `memory`, `module_runtime.memory_kills`), execution reuse/retry policy, observed UI entry extraction, and the `commands` task (v6) | In `daodan/core/` |

## Mechanics

1. Every run plans alternatives and executes only on opt-in. Each observer plans before its own picked commands run, and the planning itself executes nothing.
   - It calls `plan()` of each observer that has a language with a fresh static graph. When the step runs, a language with a fresh graph and no observer is the gap `no-observer`, and an observer's language with no fresh graph is the gap `no-static-graph`. A run that only plans says neither.
   - `script_discovery` combines declared starts with proposals from the configured tools. For Python desktop UIs, the `commands` delegate receives the toolkit imports from Stack Analyser with their source locations, the unit’s Python files and its usual command evidence. It can propose a launcher or report insufficient evidence. Declared packaging entry points remain available with the delegate disabled.
   - The optional UI detector can also return a desktop start command found in its project context. The planner imports these proposals from `ui.json` even with the `commands` delegate disabled. The `proposed_by` field identifies which tool supplied a proposal.
   - After the observers it writes every slot's runnable alternatives into `dynamic-runs/offered.json`, before the Dockerfile stage tests and the app start.
   - Command order (`dynamic.SOURCES`): user, assistant, CI workflow step, project file script, build-tool convention (`dynamic.PRECEDENCE` is its first three: who states a command). A proposal (the assistant's or another author's, grade `proposto`) is offered and never preselected until the person confirms it in the App (`commands.confirm`), which makes it the user's (`confermato`). So the preselected command is the first of user, CI, project, convention. Commands are never guessed.
   - Generic project scripts (`./scripts/check.sh`) run verbatim with recorder hooks injected via environment in supported languages (Python, JS/TS, Go, Rust, C/C++, Java/Kotlin).
   - With `run_commands = "none"` (default), execution stops here as `step.skipped`. With `"preselected"` or `"chosen"`, only selected slots launch containers; `chosen` with no saved choice ends as `step.skipped` too.
2. Before running tests or an app:
   - Daodan starts any CI service containers (`premap`'s `services`, e.g. Postgres/Redis from GitHub Actions, GitLab CI, or Compose) in a shared network namespace (`container.start_pod`, reachable on `localhost` or service name, outbound restricted to the egress proxy).
   - Daodan executes CI pre-test steps (`ci_steps`) at the end of preparation.
3. Observers use exact recorders rather than sampling: every observer returns exact `{file, line, column, name, role, callees}` sites, never stack samples, which lack call-site coordinates. `dynamic.join` places each observed call onto the snapshot's reference by exact position and saves it via `code_graph.write_observed` with resolver `NAME@VERSION`.
4. `dynamic/app.py` explores live UIs:
   - Takes each app's `surface` from the start, else from the technologies of its module, else `web`; a module `ui.json` marks as having no interface is not explored. `desktop` is the exception (`STATED`): only a start or a `ui.json` target states it. A desktop toolkit among a module's technologies, an import included, leaves a start that states no surface on `web` and is the gap `ui_execution_deferred:desktop` («no start of the folder states the desktop surface»).
   - The browser-based surfaces are `web` (headless Chromium via Playwright, with V8 precise coverage taken by `explore.cjs`) and `webview` (Electron via Playwright's `_electron` pilot on Xvfb; Tauri via `tauri dev --no-watch` + WebKitGTK Web Inspector `webkit.cjs` on Xvfb).
   - On the `desktop` surface the selected command starts on a private X11 display (`preparation.display.command_prefix`) and is ready when a window is visible (`DAODAN_READY_WINDOW=1`, `window_probe.py`): any window, a splash screen or an error dialog too. The window is not explored: where the exploration was asked, the app carries the gap `window_not_explored`.
   - For web content, reads interactive controls from the accessibility tree and presses each once within its limits (`LIMITS` in `explore.cjs`: 25 pages, 300 presses, 900 s, depth 3). Value fields such as text boxes and sliders are not pressed.
   - Detects authentication barriers (`login_wall.cjs` → `login_not_passed`).
   - Records which project functions executed (`observed-controls.json`).
   - Deferred surfaces (`tui`, `android`, `ios`, `windows`, or declared Tauri mobile targets) emit `ui_execution_deferred:<surface>`.
5. `execution_cache.py` governs reuse and retry:
   - A run whose tests ran to their end (`ran`, whatever their exit code: a failing test is the code's outcome) is reused on the same key even if it placed zero rows (`execution_cache.finished`).
   - Every other outcome (`timeout`, `killed`, `not_started`, `no_tests`) and a run with a gap of `execution_cache.RETRIED` (`service_unavailable`, `ci_step_failed`, `ci_step_not_run`, `approval_required`) is run again on the next analysis where its slot is picked.
   - Every run whose observed rows a static analyzer's rebuild of the graph replaced (`execution_cache.read`) is run again on the next analysis where its slot is picked.

## Active surfaces

A surface is what an app's interface runs on. The closed list is `registry_build.SURFACES`; `dynamic/app.py` runs the
ones in `ACTIVE` and records a gap for the others.

| Surface | State | How it runs |
|---|---|---|
| `web` | Active | Headless Chromium with Playwright |
| `webview` | Active | Electron through Playwright's `_electron` pilot, Tauri through WebKitGTK's Web Inspector, both on Xvfb |
| `desktop` | Active, only where a start or a `ui.json` target states it (`STATED`) | The start runs on a private X11 display until a window is visible; the window is not explored (`window_not_explored`) |
| `tui`, `android`, `ios`, `windows` | Deferred | Not run: the gap `ui_execution_deferred:<surface>` names the folder, the module, the technology and the file that declares it |

- **Which surface a start runs on (`app.surface`):** the surface the start states, else the first surface of the
  technologies of the module that holds its folder (active ones first), else `web`. The registry gives a technology
  its `surface` only where the framework or toolkit decides it.
- **Login walls:** `login_wall.cjs` reads what a page shows of a login from standard signals only (a `401` document,
  credential fields by `type` and `autocomplete`, a navigation carrying OAuth 2.0 or SAML parameters). The exploration
  gives no credential: the pages that show a login are counted in the gap `login_not_passed`
  ([Detect login walls from standard signals without a model](../../adr/2026-11-30-detect-login-walls-from-standard-signals-without-a-model.md)).
- **In the map:** the envelope turns `ui.json` targets and the explored pages into `dispositivo` (device),
  `applicazione` (application) and `schermata` (screen) nodes; a press that navigated is an `attiva` (activates)
  relation graded `observed` between two screens (`visual._ui_nodes`,
  [Model UI navigation as `attiva` edges between existing species](../../adr/2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md)).
  The node species are defined in [Map model](../../concepts/map-model.md).

## Explicit gaps and edge cases

- An observed edge proves a call *can* reach a callee, never that it *only* reaches it; unexecuted code keeps its static status.
- Every test run finishes with a structured outcome: `ran`, `timeout` (exit 124 or 137 at limit), `killed` (exit 137 before limit, e.g. OOM), `not_started`, or `no_tests`.
- Recorded gaps: `no-observer`, `no-static-graph`, `no_start_command`, `start_runner_not_supported`, `runner_not_observed`, `chosen_command_gone`, `service_unavailable`, `service_incomplete`, `tests_not_in_ci`, `ci_step_failed`, `ci_step_not_run`, `ci_step_incomplete`, `observer-failed`, `observer-malformed`, `tests_not_started`, `explore_failed`, `login_not_passed`, `frontiers_not_observed`, `ui_execution_deferred:<surface>`, `approval_required`, `host_unreachable`.
- Per-language outcomes, not gaps: `not-run` (nothing to run, nothing picked, or no test ran) and `not-observed` (the tests ran and placed no row); Step 8 says its `not-observed` gap, with the outcome's `reason`, for every language left with no observed edge.

## Handoffs

- **Upstream:** [02 · `read_code`](02-read-code.md), [04 · `find_modules`](04-find-modules.md), [05 · `find_entry_points`](05-find-entry-points.md), [06 · `link_calls`](06-link-calls.md), [Container & Egress](../services/container-and-egress.md).
- **Downstream:**
  - [08 · `assemble_graph`](08-assemble-graph.md) reports what a run left unobserved, the unexecuted files and the observed edges that contradict a proven one (`pipeline.RUNTIME_GAPS`), and attaches UI control observations to `graph.ready`.
