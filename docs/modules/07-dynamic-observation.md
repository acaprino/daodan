# Module 07 · Dynamic observation (`run_and_observe`)

> **Pipeline position:** Step 7 (`run_and_observe`, fifth step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../how-daodan-works.md#step-7-of-8--run_and_observe-observe-real-tests-and-live-ui-opt-in) · **Module index:** [`docs/modules/README.md`](README.md)

## Responsibility

Plan every runnable test command and application start declared by the project. Only when explicitly enabled, execute selected test suites under exact call recorders and explore started web/webview apps in an isolated container pod to close static call holes and prove UI control handlers.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `run_and_observe` (`RunAndObserve` in `daodan/core/pipeline/__init__.py`) |
| **Inputs** | Step 2 `snapshot`, Step 4 `premap` (`tests`, `starts`, `builds`, `targets`, `services`, `ci_steps`), Step 6 `edges` (`engine-edges.sqlite`), user/assistant commands (`commands.py`), `run_commands` mode (`none` \| `preselected` \| `chosen`) |
| **Outputs** | Always writes `dynamic-runs/offered.json`; when enabled, writes observed edges into `engine-edges.sqlite` (`code_graph.write_observed`) and UI control traces into `observed-controls.json` |
| **Executes project code?** | Always only inside Daodan's container (`EXECUTES = "container"` via `container.run_in_container` + pod services) |
| **Failure policy** | Non-fatal (`WITHOUT = "the graph is the static one; run the analysis again"`) |
| **Default behavior** | Opt-in (`run_commands = "none"`): plans all alternatives without starting containers, then ends with `step.skipped` |

## Source modules and observers

| File | Role | Status |
|---|---|---|
| [`daodan/core/dynamic/__init__.py`](../../daodan/core/dynamic/__init__.py) | Step entry point (`run`), alternative planning (`offered`, `preselected`, `picked`), CI service/step wiring, position-based join onto snapshot references (`join`), contract validation | Package in `daodan/core/` |
| `daodan/core/dynamic/python.py`, `python_record.py` | `dynamic-record-python`: runs Python tests (or generic scripts) under `sys.monitoring` | Package in `daodan/core/` |
| `daodan/core/dynamic/javascript.py`, `playwright_*.cjs`, `control_coverage.js` | `dynamic-record-javascript`: runs JS/TS tests (or generic scripts) under Daodan's call recorder, the project's own Playwright tests included | Package in `daodan/core/` |
| `daodan/core/dynamic/jvm.py` | `dynamic-record-jvm`: runs Gradle/Maven tests under a Java agent (Java & Kotlin) | Package in `daodan/core/` |
| `daodan/core/dynamic/go.py` | `dynamic-record-go`: instruments a disposable copy of Go sources and runs `go test` | Package in `daodan/core/` |
| `daodan/core/dynamic/dotnet.py` | `dynamic-record-dotnet`: runs `dotnet test` under Daodan's recorder (C#) | Package in `daodan/core/` |
| `daodan/core/dynamic/rust.py`, `clang.py`, `callgrind.py`, `callgrind_sites.py` | `dynamic-callgrind-rust` (`cargo test`) & `dynamic-callgrind-clang` (`CTest`): exact call recording under Valgrind Callgrind | Package in `daodan/core/` |
| `daodan/core/dynamic/app.py`, `runner.py`, `app.cjs`, `explore.cjs`, `webkit.cjs`, `login_wall.cjs` | Launches declared `web` / `webview` apps (runner families of `runner.py`: node, cargo, go, dotnet, python, gradle, maven, image) and presses UI controls via Playwright/Chromium, Playwright's `_electron` pilot, or Tauri WebKitGTK Web Inspector on Xvfb | Package in `daodan/core/` |
| [`daodan/core/commands.py`](../../daodan/core/commands.py), `dynamic/execution_cache.py`, [`observed_entries.py`](../../daodan/core/observed_entries.py) | Command precedence/persistence (in `.daodan` `commands` / `command_choice`), execution reuse/retry policy, and observed UI entry extraction | In `daodan/core/` |

## Mechanics

1. Every run plans alternatives first and executes only on opt-in: it calls `plan()` of each observer whose language has a fresh static graph (the others are the gaps `no-observer` and `no-static-graph`), lists the pre-map's app starts as they are, executes nothing, and writes every slot's runnable alternatives into `dynamic-runs/offered.json`.
   - Command order (`dynamic.SOURCES`): user, assistant, CI workflow step, project file script, build-tool convention (`dynamic.PRECEDENCE` is its first three: who states a command). A proposal (the assistant's or another author's, grade `proposto`) is offered and never preselected, so the preselected command is the first of user, CI, project, convention. Commands are never guessed.
   - Generic project scripts (`./scripts/check.sh`) run verbatim with recorder hooks injected via environment in supported languages (Python, JS/TS, Go, Rust, C/C++, Java/Kotlin).
   - With `run_commands = "none"` (default), execution stops here as `step.skipped`. With `"preselected"` or `"chosen"`, only selected slots launch containers; `chosen` with no saved choice ends as `step.skipped` too.
2. Before running tests or an app, Daodan starts any CI service containers (`premap`'s `services`, e.g. Postgres/Redis from GitHub Actions, GitLab CI, or Compose) in a shared network namespace (`container.start_pod`, reachable on `localhost` or service name, outbound restricted to the egress proxy) and executes CI pre-test steps (`ci_steps`) at the end of preparation.
3. Observers use exact recorders rather than sampling: every observer returns exact `{file, line, column, name, role, callees}` sites, never stack samples, which lack call-site coordinates. `dynamic.join` places each observed call onto the snapshot's reference by exact position and saves it via `code_graph.write_observed` with resolver `NAME@VERSION`.
4. `dynamic/app.py` explores live UIs:
   - Takes each app's `surface` from the start, else from the technologies of its module, else `web`; a module `ui.json` marks as having no interface is not explored.
   - Active surfaces are `web` (headless Chromium via Playwright, with V8 precise coverage taken by `explore.cjs`) and `webview` (Electron via Playwright's `_electron` pilot on Xvfb; Tauri via `tauri dev --no-watch` + WebKitGTK Web Inspector `webkit.cjs` on Xvfb).
   - Reads interactive controls from the accessibility tree, presses each once within its limits (25 pages, 300 presses, 900 s, depth 3; value fields such as text boxes and sliders are not pressed), detects authentication barriers (`login_wall.cjs` → `login_not_passed`), and records which project functions executed (`observed-controls.json`).
   - Deferred surfaces (`desktop`, `tui`, `android`, `ios`, `windows`, or declared Tauri mobile targets) emit `ui_execution_deferred:<surface>`.
5. `execution_cache.py` governs reuse and retry: a run that ended `ran` with exit code 0 is reused on the same key even if it placed zero rows; every other outcome (failing tests, `timeout`, `killed`, `not_started`, `no_tests`) and a run with a `service_unavailable`, `ci_step_failed`, `ci_step_not_run` or `approval_required` gap is run again on the next analysis, and so is every run after a static analyzer rewrote the graph.

## Explicit gaps and edge cases

- An observed edge proves a call *can* reach a callee, never that it *only* reaches it; unexecuted code keeps its static status.
- Every test run finishes with a structured outcome: `ran`, `timeout` (exit 124 or 137 at limit), `killed` (exit 137 before limit, e.g. OOM), `not_started`, or `no_tests`.
- Recorded gaps: `no-observer`, `no-static-graph`, `no_start_command`, `start_runner_not_supported`, `runner_not_observed`, `chosen_command_gone`, `service_unavailable`, `service_incomplete`, `tests_not_in_ci`, `ci_step_failed`, `ci_step_not_run`, `ci_step_incomplete`, `observer-malformed`, `explore_failed`, `login_not_passed`, `frontiers_not_observed`, `ui_execution_deferred:<surface>`, `approval_required`, `host_unreachable`.
- Per-language outcomes, not gaps: `not-run` (no test started) and `not-observed` (no row placed); Step 8 turns the latter into its `not-observed` gap.

## Handoffs

- **Upstream:** [02 · Code Reader](02-code-reader.md), [04 · Module Discovery](04-module-discovery.md), [05 · Entry Points](05-entry-points.md), [06 · Call Resolution](06-call-resolution.md), [Container & Egress](container-and-egress.md).
- **Downstream:**
  - [08 · Graph Assembly](08-graph-assembly.md) reconciles observed edges against proven edges, reports unexecuted files and runtime conflicts, and attaches UI control observations to `graph.ready`.
