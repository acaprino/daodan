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
| `daodan/core/dynamic/javascript.py` | `dynamic-record-javascript`: runs JS/TS tests (or generic scripts) under Daodan's call recorder | Package in `daodan/core/` |
| `daodan/core/dynamic/jvm.py` | `dynamic-record-jvm`: runs Gradle/Maven tests under a Java agent (Java & Kotlin) | Package in `daodan/core/` |
| `daodan/core/dynamic/go.py` | `dynamic-record-go`: instruments a disposable copy of Go sources and runs `go test` | Package in `daodan/core/` |
| `daodan/core/dynamic/dotnet.py` | `dynamic-record-dotnet`: runs `dotnet test` under Daodan's recorder (C#) | Package in `daodan/core/` |
| `daodan/core/dynamic/rust.py`, `clang.py`, `callgrind.py`, `callgrind_sites.py` | `dynamic-callgrind-rust` (`cargo test`) & `dynamic-callgrind-clang` (`CTest`): exact call recording under Valgrind Callgrind | Package in `daodan/core/` |
| `daodan/core/dynamic/app.py`, `app.cjs`, `explore.cjs`, `webkit.cjs`, `login_wall.cjs`, `playwright_*.cjs`, `control_coverage.js` | Launches declared `web` / `webview` apps (Node/npm/pnpm/Yarn/Bun, Cargo, Go, .NET, Python, Gradle, Maven, Angular, Docker/Compose via BuildKit) and presses UI controls via Playwright/Chromium, Electron CDP, or Tauri WebKitGTK Web Inspector on Xvfb | Package in `daodan/core/` |
| [`daodan/core/commands.py`](../../daodan/core/commands.py), `dynamic/execution_cache.py`, [`observed_entries.py`](../../daodan/core/observed_entries.py) | Command precedence/persistence (in `.daodan` `commands` / `command_choice`), execution reuse/retry policy, and observed UI entry extraction | In `daodan/core/` |

## Mechanics

1. Every run plans alternatives first and executes only on opt-in: it calls each observer's `plan()` and `app.plan()` (executing nothing) and writes every slot's runnable alternatives into `dynamic-runs/offered.json`.
   - Command precedence (`dynamic.PRECEDENCE`): confirmed user command > assistant proposal (never preselected until confirmed by the user in the App) > CI workflow step > project file script > build-tool convention. Commands are never guessed.
   - Generic project scripts (`./scripts/check.sh`) run verbatim with recorder hooks injected via environment in supported languages (Python, JS/TS, Go, Rust, C/C++, Java/Kotlin).
   - With `run_commands = "none"` (default), execution stops here as `step.skipped`. With `"preselected"` or `"chosen"`, only selected slots launch containers.
2. Before running tests or an app, Daodan starts any CI service containers (`premap`'s `services`, e.g. Postgres/Redis from GitHub Actions, GitLab CI, or Compose) in a shared network namespace (`container.start_pod`, reachable on `localhost` or service name, outbound restricted to the egress proxy) and executes CI pre-test steps (`ci_steps`) at the end of preparation.
3. Observers use exact recorders rather than sampling: every observer returns exact `{file, line, column, name, role, callees}` sites, never stack samples, which lack call-site coordinates. `dynamic.join` places each observed call onto the snapshot's reference by exact position and saves it via `code_graph.write_observed` with resolver `NAME@VERSION`.
4. `dynamic/app.py` explores live UIs:
   - Infers each app's `surface` from the start command or its module's technologies (`web`, `webview`, or deferred surfaces).
   - Active surfaces are `web` (headless Chromium via Playwright + V8 coverage `control_coverage.js`) and `webview` (Electron via CDP on Xvfb; Tauri via `tauri dev --no-watch` + WebKitGTK Web Inspector `webkit.cjs` on Xvfb).
   - Reads interactive controls from the accessibility tree, presses each once, detects authentication barriers (`login_wall.cjs` → `login_not_passed`), and records which project functions executed (`observed-controls.json`).
   - Deferred surfaces (`desktop`, `android`, `ios`, `windows`, or declared Tauri mobile targets) emit `ui_execution_deferred:<surface>`.
5. `execution_cache.py` governs reuse and retry: completed test runs can be reused on the same snapshot even if they placed zero rows, while interrupted runs (`timeout`, `killed`) or environment-blocked runs (failed service, failed CI step, unanswered egress host) are always retried on the next analysis.

## Explicit gaps and edge cases

- An observed edge proves a call *can* reach a callee, never that it *only* reaches it; unexecuted code keeps its static status.
- Every test run finishes with a structured outcome: `ran`, `timeout` (exit 124 or 137 at limit), `killed` (exit 137 before limit, e.g. OOM), `not_started`, or `no_tests`.
- Recorded gaps: `no_start_command`, `runner_not_observed`, `chosen_command_gone`, `service_unavailable`, `ci_step_failed`, `ci_step_not_run`, `observer-malformed`, `not-run`, `not-observed`, `login_not_passed`, `ui_execution_deferred:<surface>`, `approval_required`, `host_unreachable`.

## Handoffs

- **Upstream:** [02 · Code Reader](02-code-reader.md), [04 · Module Discovery](04-module-discovery.md), [05 · Entry Points](05-entry-points.md), [06 · Call Resolution](06-call-resolution.md), [Container & Egress](container-and-egress.md).
- **Downstream:**
  - [08 · Graph Assembly](08-graph-assembly.md) reconciles observed edges against proven edges, reports unexecuted files and runtime conflicts, and attaches UI control observations to `graph.ready`.
