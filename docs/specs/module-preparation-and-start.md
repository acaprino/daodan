# Module preparation and start

[← Pipeline contract](pipeline-contract.md) · [L4 · Contracts 2 of 4](../README.md#l4--reference) · [Visual envelope →](visual-envelope.md)

This page specifies how Daodan prepares, verifies and starts a module that a person selected to run. It is part of step 7,
[`run_and_observe`](../architecture/steps/07-run-and-observe.md). Every command and every file of the analysed project
runs in Kiri, Daodan's container engine
([ADR](../adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)), on a copy of the project, never on the
host ([ADR](../adr/2026-12-11-run-project-code-only-in-daodans-container.md)). Terms are in the
[glossary](../concepts/glossary.md); the record of a gap is in [Gaps](../concepts/gaps.md).

The code is `daodan/core/dynamic/runner.py` (the scripts and the outcomes), `daodan/core/dynamic/module_runtime.py` (the
tests and the status lines), `daodan/core/dynamic/app.cjs` (start, readiness, stop), `daodan/core/dynamic/recipe.py`
(what each start needs, said before it runs) and `daodan/core/preparation/` (one module per technology, registered in
`TECHNOLOGIES`).

## Contract

A run has two scripts in one container: `prepare`, which has the network behind the egress proxy, and `execute`.

### 1. Plan

**Example.** Cedar tests the whole Rust workspace. Its cart crate also has a proposed test with a different
feature enabled. Selecting that test runs Cargo in the cart folder with those arguments. Leaving the proposal
unchecked keeps the original workspace run.

**Example.** Cedar's CI runs the same test step with all features and with the defaults disabled.
The reviewer chooses the second variant. Only that set of arguments reaches the recorder, even when both
variants point to the same line.

**Example.** Two wrappers at one CI location both ask Python to run the same cart tests.
The selection contains only the arguments passed to Python. If they fit both wrappers, Daodan
leaves the check unresolved and can still try to start the application.

- One plan entry per selected start command, at the folder (`root`) of that command.
- An entry carries its runtime `family`, its `surface`, its `build` when the start needs one, the services of its
  build unit, and, for a module to verify, its tests (`verify`) and the `technologies` of the build units at that folder.
- Step 7 passes the [selected observer suites](../adr/2026-12-21-verify-only-selected-suites-before-application-starts.md) to the launcher.
  Their checks keep the declared working directory and arguments. Rediscovering another test in the folder grants
  no permission to run it. A model proposal requires an explicit choice. Where the runner supplies the
  invocation (Cargo, Go, .NET, Python, tox, Gradle, Maven, Ant, sbt), the dynamic observer of that family plans it.
- Before startup, `module_runtime.tests` matches the selected arguments to the declaration.
  The Python observer and the start check share `python.invocation` for pytest and unittest.
  If several distinct commands at the same site match those interpreter arguments, the check
  has no executable command and reports `module_test_unresolved`.
- Cargo supplies membership through `cargo metadata`. The [Rust observer](../../daodan/core/dynamic/rust.py)
  plans the conventional or CI workspace suite once per workspace and preserves explicit commands in member crates
  as well as package-, manifest- or exclusion-targeted CI `cargo test` commands (`-p`, `--manifest-path`, `--exclude`).
  A member uses its nearest declared Rust toolchain. A newly visible CI command follows the ordinary
  preselection rules independently of proposals for that member.
- The toolchains are those the registered technologies state for the entry, each with the file that declares it.
- A start whose family is not one of `runner.FAMILIES`, or whose technology gives a reason, is not prepared: it is the
  gap `start_runner_not_supported`, which names the runner.

### 2. Preparation

**Example.** Cedar's CI sets a profile in the cart job. Daodan knows the job runs in
the cart folder but cannot tell which test the script runs. A person can choose that
profile for a cart test. The app start and the other tests receive no such setting.

- [Unbound GitHub Actions settings](../adr/2026-12-23-offer-unbound-ci-job-settings-only-for-explicit-test-selections.md)
  are available one variable at a time for eligible test folders. The selector shows the
  job and hides the value. Selecting the CI profile alone leaves these settings inactive.

- A documented setup script is a [local, optional preparation](../adr/2026-12-22-offer-local-setup-scripts-by-citation-and-content.md).
  Show the citation and exact command. Require explicit selection for the
  relevant start or test. Changing the script invalidates that choice.
  Keep CI prerequisites attached to their own suites and use the service
  lifecycle for selected Compose services.

- [CI prerequisites](../adr/2026-12-23-plan-module-commands-with-the-model-and-resolve-tool-versions-in-preparation.md) come from
  GitHub, Forgejo and Gitea Actions, GitLab CI and SourceHut Builds. A linked setup step follows its test. Unlinked installations and model proposals
  require selection for the module. Kiri [checks each literal Ubuntu installation](../adr/2026-12-26-install-a-ci-jobs-apt-names-on-daodans-image-and-check-each-one.md)
  with dpkg before the restore, on Daodan's image whatever release the job names: the step's
  name says the job's. A preceding shell command can prevent moving an installation. The affected
  step carries the reason. Kiri retains the
  prepared image for execution. Other selected commands run with the CI steps after the restore.
  BuildKit can also [offer literal APT requests](../adr/2026-12-22-offer-dockerfile-packages-only-by-explicit-selection.md)
  from a Dockerfile `RUN` instruction at its build context. These always require selection.
  The Python specialist targets the interpreter of the selected suite or app, including inherited environments,
  isolated environments created for scripts with no manifest, and an enclosing or single unambiguous Python
  environment when a module's `verify` suites include Playwright (`playwright_prepare.cjs` also installs the
  suite's declared browser revision).
  Checks, linked CI steps and starts use the [same prepared interpreter](../adr/2026-12-23-share-the-prepared-python-environment-within-each-module.md).
  The selected suite's dependency groups and extras are prepared before it runs.
  A local uv lock freezes the start. Indexing retains its separate wheel-only environment.
- The script installs Daodan's tools, then the toolchains needed by the commands. A project declaration
  constrains the release. Where two ask for different releases, the one that the project writes itself goes before
  the tag of a container image. Tools without a constraint use the latest stable release
  ([ADR](../adr/2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)), then restores the dependencies
  ([ADR](../adr/2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md)). It prints
  `DAODAN-PREPARE toolchains`, `DAODAN-PREPARE dependencies` and `DAODAN-PREPARE jvm` as each phase opens. The
  preparation has 3600 s.

  **Example.** The shop's dev container is built on `node:18`, and its workflow asks for Node 20. The preparation
  installs Node 20. Node 18 is a `toolchain_unavailable` gap at the dev container's file.

- Node: each folder has its own scope (Node or Bun, package manager). A folder takes the nearest runtime declaration at
  or above it. The pnpm version comes from Corepack's `packageManager` declaration, else from an exact `engines.pnpm`,
  else from the lockfile: the newest release that reads its format
  ([ADR](../adr/2026-12-26-let-the-lockfile-format-bound-an-undeclared-pnpm.md)).
- JVM: each build has one JDK, chosen from what the build states. The same JDK runs its build, its tests and its start.
  For Maven starts, preparation runs `mvn -B -DskipTests install` so multi-module reactors install sibling JARs into
  `$HOME/.m2` before `mvn -pl <module> spring-boot:run`.
- Before a verified module's commands, the script checks in the module's folder that the restore succeeded and that the
  declared Node or Bun range accepts the runtime in use. A failed check prints `DAODAN-ENVIRONMENT <n> failed`.

For desktop starts, inspect the restored binaries with `ldd`. For the
selected Python virtual environments, also check [Ubuntu's direct native
dependencies](../adr/2026-12-22-resolve-desktop-wheel-libraries-from-ubuntu-dependencies.md) when
the upstream distribution matches. These packages support execution
inside Kiri. Keep them separate from project dependency evidence.

### 3. Build and tests before the start

For each module, in this order; each later step runs only while the module's status `c` is 0.

| Step | Command | Limit | Log | On failure |
| --- | --- | --- | --- | --- |
| Environment check | the technologies' checks | | `execute.log` | gap `module_environment_failed`; nothing else runs |
| Build | the declared build, in the module's folder | 900 s | `build-<n>.log` | gap `build_failed` |
| Tests | each test of `verify`, in its own folder | 900 s each | `verify-<n>-<i>.log` | see below |
| Start | the declared start, through `app.cjs` | 90 s to be ready (990 s for an entry whose `pilot` is `tauri`) | `driver-<n>.log`, `app-<n>.log` | see section 4 |

- Every selected check runs even after another failed. Each prints its own exit code
  (`DAODAN-MODULE <n> test <i> <code>`). The module's record has one result per required test: `passed`, `failed`,
  `not_run` or `no_tests`. A suite that runs no test is `no_tests`, with the gap `no_tests`: code 5 from pytest or
  from unittest (from Python 3.12), told by its runner or by the command it starts (`python -m pytest`), or code 0
  with pytest's summaries all skipped or deselected where the log is pytest's alone (pytest, tox): a script that runs
  pytest beside another runner has tests Daodan does not count. It does not stop the start, and the module stays
  `not_verified`. Otherwise `passed` means code 0: Daodan reads no other runner's summary.
- The module's record also has `voices`, its report voice by voice in the order they run (`environment`, `build`,
  `test:<i>`, `start`): each with its state (`passed`, `failed`, `no_tests`, `not_run`), exit code and gap kind; the
  environment of a module no technology checks is `not_run`. A
  voice that did not run because an earlier one failed is `not_run` with `after`, that voice: everything waits for
  the environment and the build. A test stops nothing, neither another test nor the start
  (`module_runtime.voices`).
- A failed test does not stop the start of its module
  ([ADR](../adr/2026-12-18-try-a-modules-start-whatever-its-tests-say.md)). It has one gap: `module_test_failed`
  (exit code, or the time limit), `module_test_unresolved` (no command could be resolved) or `memory_limit_reached`
  when the kernel killed a process at the container's memory limit. A build or a start killed there carries
  `memory_limit_reached` in place of its own gap.
- A module that became ready without every required test `passed` has state `not_verified`: it started, and its
  tests do not vouch for it. Each failed test has its gap above, a suite that ran no test `no_tests`, and a test with
  no recorded result makes the gap `module_verification_incomplete`.
- A module started from an image is started without its required tests, which the image cannot run: they are
  `not_run`, the module is `not_verified` where it became ready, and the gap is `module_tests_need_image_runner`.
- Builds, tests and starts run on the CPUs and the memory of the run's shape
  ([ADR](../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md)).

### 4. Start and readiness

`app.cjs` starts the command in its own session (`setsid`) and waits up to the limit of section 3. The started
processes are the members of that session: a process may make a process group of its own, as pnpm 12 does for a script
when it has no terminal, and still belongs to the start; only its own `setsid` (a daemon) takes it out.

| Case | Rule | Driver state | Gap |
| --- | --- | --- | --- |
| Verified web module | The address answers HTTP twice, at least 1 s apart, each with any status but 502, 503 and 504 (RFC 9110: nothing serves behind the answer yet), and the process is still alive | `ready` | |
| Other start with a port | A TCP connection to the port on loopback succeeds | `ready` | |
| Desktop or webview pilot start (Electron, Tauri) | A window opens | `ready` | |
| Desktop or webview pilot start, no window within the limit | | `not_launched` | `app_not_started` |
| Desktop or webview pilot start, the display cannot be probed | | `display_failed` | `display_failed` |
| Declared port already answers before the start (verified web module) | The command is not started | `port_in_use` | `app_port_in_use` |
| Untargeted command exits zero | The runner reports `completed` | `exited` | |
| Other process ends first | | `exited` | `app_not_started` |
| An address is known and never becomes ready | | `not_ready` | `not_ready` |
| Untargeted command still alive at the deadline | The runner had to stop it and reports `running` | `no_address` | |
| Other start without an address | | `no_address` | `port_not_declared` |

An [untargeted command](../adr/2026-12-22-separate-process-outcomes-from-observation-coverage.md) has no required web
or desktop target, pod, declared port or observed address. Its receipt is partial. The same applies to
a verified listener whose HTTP probe returned an error, or a window that could not be explored.
The HTTP record keeps the status and path of the probe. A failed required check still leaves a start
`not_verified`. The result of a start remains separate from its observation coverage.

- The address is the port the person gave, else the declared one, else the URL the process printed among its own
  listeners. For a verified web module with no declared port and no printed URL matching an owned listener, it is the
  one TCP port in the listen state on loopback or on every interface that belongs to the started processes
  (`port_source: process`), ignoring unowned outbound URLs printed in logs (such as a discovery or upstream service
  address). Two such ports select none.
- For a verified web process, the driver checks ownership across every live process in the start's session and
  descendant process tree (`session` and `ppid` closure, covering children spawned in a new process group or `setsid`
  session) before each HTTP probe and after each successful response. A declared or printed port may select one of
  several listeners owned by those processes. A listener shared with another process or without proof of ownership
  cannot give readiness. The driver reports `not_ready` at the deadline. Kiri image starts
  use `--pod` and have no local process to verify: their `not_ready` ends with what the container printed last.
- The exploration, when the module has one, uses the started process. The driver then stops every process group of
  the start's session and descendant tree (`SIGTERM`, `SIGKILL` after 10 s). A process that outlives the stop is the
  gap `app_not_stopped`.

**Example.** The [shop](../overview/what-is-daodan.md)'s `catalog` service listens on port `8080` and prints
`connecting to http://localhost:8761/eureka/` at startup, with no declared port. Daodan verifies that `catalog`'s
process owns port `8080`, ignores the unowned `8761` log line, and marks the service `ready` on `8080`.
- Chromium distinguishes visits by path and query in memory. The structured HTTP addresses
  in `explore-<n>.json` retain the origin and path only. Two visits can therefore have the
  same displayed address. Observed entries also omit queries from older HTTP records.
- When reading scripts and separate source maps for attribution, the driver checks
  the exact origin of each resource. A redirect response, an address with credentials
  or a different origin supplies no attribution. Inline maps remain available.
- For an explicitly requested web exploration with the passive option, a late network
  approval can retry a failed preparation. Once the shared execution phase starts, the
  engine retains its first result and reports `execution_not_repeated` if a retry would
  have occurred. This includes the ordinary visit used when isolation is unavailable.

### 5. What the run reports

**Example.** Cedar's script finishes the cart tests and then fails while packaging the report.
The person sees that tests ran and the script failed. If the script stops while loading the settings
instead, the report shows where it stopped and no evidence of tests running.

- In the standalone Python observer a failing wrapper needs both a recorded process and a pytest
  or unittest summary with evidence of a test beyond skips. Without them, the observer reports
  `tests_not_started` and keeps the exit code and diagnostic. Native runner codes, timeouts and
  memory kills keep their own interpretation. See the [outcome decision](../adr/2026-12-22-separate-process-outcomes-from-observation-coverage.md).

- Events. From the runner, per module: `plan` (technologies, toolchains, services, dependency manager, tests) and
  `result` (state and versions). From the container's phases: `node-restore`, `node-generate`, `prepare`, `execute`.
  From the script's own bounded status lines only: the preparation's phases (`toolchains`, `dependencies`, `jvm`),
  and per module `version` (tool and version in use), `environment_failed`, `build`, `test` (path and outcome:
  `running`, `passed`, `failed`, or `no_tests` for a code 5 that says no test ran), `start` and `memory`, and how far the
  tool of a preparation, a build or a test is (`unit`, `done`, `total`), a `progress` event with `within` beside the
  step's count ([contract](../architecture/analysis-playbook.md#report-the-progress-of-a-tool)). Each module event carries
  the module's folder.
- Versions are reported for `node`, `npm`, `bun`, `pnpm`, `yarn`, `java`, `python` and `pip`.
- Files of the run: `prepare.log`, `execute.log`, `node-restore.log`, `build-<n>.log`, `verify-<n>-<i>.log`,
  `driver-<n>.log`, `app-<n>.log` and `app-<n>.json` (the driver's record). The record carries the app's
  output (`tail`) only for a start that failed; nothing reads it once the app is ready.
  When a run holds private `.env` values, Daodan's own fixed output filenames (`out/app-0.json`, `out/verify-0-0.log`,
  etc.) are exempt from path-name rejection (their contents are still scrubbed) and bounded CI-step status markers
  (`@@daodan-step-<token>`) are read before log masking, while any project-created filename containing a private value
  is still withheld (`output_withheld`).

**Example.** The [shop](../overview/what-is-daodan.md)'s `.env` sets `SHOP_BURN_AFTER=0`. Daodan still masks `0` in
logs and JSON values, but keeps `out/app-0.json` and parses the CI step's exit status instead of withholding `/daodan/out`.
  The runner reads the record and `explore-<n>.json` only when they meet their JSON Schemas
  (`runner.RECORD`, `app.EXPLORATION`). The app's processes share that folder: a file that does not
  is no record (`app_not_started`) or no exploration (`explore_failed`). The detail of `explore_failed` ends with a
  cause: the driver's own word or, where it said nothing, that `explore-<n>.json` is not a record the driver writes,
  or that none came back.
- For an explicit passive web request the shared execution copies individual files
  from `/daodan/out`. Use the original module numbers for driver logs,
  app records, `explore-<n>.json` for browser visits, local build logs and
  scheduled test logs. The app's own log, recorder directories and other files
  stay outside this list. Phase logs and image builds keep their separate paths.

## The start recipe

Before anything is built or run, `daodan/core/dynamic/recipe.py` describes each selected start and says whether it is
ready. The outcome is then written beside that prediction
([ADR](../adr/2026-12-23-build-a-start-recipe-before-every-start-and-record-its-prediction.md)). The
prediction describes. It decides nothing: no reason or state changes a run.

**Example.** The [shop](../overview/what-is-daodan.md)'s web app has a Dockerfile with no `EXPOSE`, built on a base
image. Before building, Daodan records «to verify: the port; the built image will tell». If the image exposes 8080, the
app starts and the record keeps the prediction with the success. If it exposes nothing, the record keeps the same
prediction with the cause `image_port_missing`, and says that no process was launched.

`app.explore` writes the prediction right after the plan, before it looks for a kept result, and the outcome when the run
returns.

**One gathering.** `recipe.Needs` finds the variables, files, services and CI steps of each start, once per analysis.
`app.plan` hands them to the executor (`planned["beside"]`) and the recipe describes the same ones, so the two cannot
disagree. `runner.py` looks for none of them. It adds only what the work itself shows, such as the port of a built
image, and reads a value the person wrote when it delivers it.

**Sources of variables.** `dynamic.VARIABLE_SOURCES` lists them: the CI's jobs that declare services, the CI's test steps,
the example files of the folder, the environment files Compose and the Dockerfiles name, the Kubernetes manifests that run
the start's image, and the person. Each source is a function that takes the command and gives names, each with where it
comes from. The CI, the example files and the manifests are whole profiles, and the first of them that gives a value is
the default. A new source is one more function in that list.

**Example.** The shop's CI job declares a PostgreSQL service and sets `LOG_LEVEL=debug`. The shop's `.env.example` says
`LOG_LEVEL=info`. Two sources give the same name, so the App shows both, with `debug` preselected. The start receives
`debug`, and the recipe names the CI's job. Had the job declared no service, the start would receive `info`: a variable
that a CI job sets only for its tests is offered to a start and never preselected.

| Part of the recipe | Holds | Comes from |
| --- | --- | --- |
| `command` | the way of starting and the technology that prepares it (`family`); the Dockerfile, context and target of an image; never the words of the command | the `starts` entry |
| `port` | number, or none; `port_declared_in` names the manifest it comes from | the port the person gave for that start, else the `starts` entry, else its Kubernetes manifests ([rule](../reference/build-tools/families/kubernetes-profiles.md#what-a-start-takes-from-the-manifests)) |
| `variables` | names, each with its source (none where nothing chose one) and whether it has a value | Compose, `dynamic.variables_of`; what the manifests give is of one start, so another start of the folder can have its own list (`alternatives[].variables`) |
| `files` | paths, each with what asks for it; a file the person supplied is its path in the container, with the source `user` | Compose binds, the environment files the start takes, the files supplied for the paths of its manifests |
| `services` | names, each with the file that declares it | `dynamic.service_plans`, the Compose entry |
| `success` | `http_answer`, `port_open`, `window` or `listener_exit_or_live_process` | the rules of [start and readiness](#4-start-and-readiness) |

The declaring file of the start and the source of the choice are beside the recipe. What is missing is in its reasons.
An Electron or Tauri start succeeds with its window, like a desktop one, whether explored or verified directly, so it
has no port to look for. Inside Kiri's root container, an Electron module exports `ELECTRON_DISABLE_SANDBOX=1` (the
variable Electron's `electron_main_delegate.cc` reads before its root check) and installs `python3-xlib` so `app.cjs`
can verify the window on `DISPLAY=:99`.

**Example.** The [shop](../overview/what-is-daodan.md)'s desktop client is an Electron package started without browser
exploration. Daodan sets `ELECTRON_DISABLE_SANDBOX=1`, launches it on `Xvfb :99`, and marks it `ready` as soon as
`window_probe.py` sees its window, without waiting for a TCP port.

A build context that is an address and not a folder is written `remote`: the address can hold credentials. A path outside
the project is written `outside`.

### The three states

`incomplete` wins over `to_verify`, which wins over `ready`. A recipe keeps all its reasons, not only the first.

**Incomplete.** A check Daodan already applies prevents the start, on facts known before building.

| Reason | What stops the start |
| --- | --- |
| `start_runner_not_supported`, `build_command_missing`, `ui_execution_deferred:<surface>` | the plan refuses it, with this gap |
| `not_planned` | the plan leaves it out and gives no gap of its own |
| `private_settings_unavailable` | the run cannot give it its private settings: they no longer match the choice, the copy of the project does not carry the chosen file (Git ignores it, or it is gone), the image does not mount it, the image runs beside CI steps, or a test of the folder that runs before the start uses a private value; `about` names the file or the variable |
| `image_outside_project` | the Dockerfile or the build context of its image lies outside the project |
| `value_missing` | a variable the person chose to supply has no value; `about` names it |
| `chosen_command_gone` | the project no longer offers the chosen start |

**Example.** The person says they will write `DB_PASSWORD` for the shop's API and never does. The recipe says
«incomplete: `DB_PASSWORD` has no value». The App [asks for it](#what-the-person-is-asked-during-the-run) before the run.
Without an answer the API stops after its image was built, and the shop's other starts go on. The record shows that the
cause was known before the build.

**To verify.** The start can be attempted and a condition is uncertain. A reason names what is uncertain (`about`) and
the observation that settles it (`settled_by`). A reason without the two does not enter.

| Reason | What is uncertain | What settles it |
| --- | --- | --- |
| `image_port` | the port of an image that declares none | the ports of the built image |
| `process_port` | the port of a web process that declares none | the listener that belongs to the started process |
| `served_address` | whether a command of no stated kind serves the web | a listener, a clean exit or a live process at the deadline |
| `variable_sources_disagree` | a variable to which two CI jobs, or two Kubernetes profiles, give different values, so none is chosen | the outcome of the start without it |
| `variable_not_selected` | a variable that a source of the folder names and nothing selects, whose chosen source is gone (`gap: chosen_source_gone`), or that the manifests give and Daodan leaves to the person: a secret (`manual_secret`), a value only the cluster knows or that is not one alone (`manual_cluster`) | the outcome of the start without it |
| `variable_not_delivered` | a variable of an example file chosen for an image: only a run with private settings gives it to the container | the outcome of the start without it |
| `deployment_file_missing` | a file the manifests mount from a Secret, a ConfigMap or a projected volume and the person has not supplied; `about` is its path, or its folder with a final `/` where nobody names the file | the outcome of the start without it |
| `deployment_config_missing` | a Secret or a ConfigMap that gives the start variables and is not in the project; `about` names it | the outcome of the start without it |
| `companion_unresolved` | a service, a CI step or an example file that cannot be used as declared (`gap` says why) | the outcome of the start without it |

**Example.** Two jobs of the shop's CI give `LOG_FORMAT` two different values, and Daodan chooses neither. The recipe
says «to verify: `LOG_FORMAT` has two sources that disagree; the start without it will tell». It does not say that the
variable is required. A variable the person left out in the App is their decision and raises no doubt.

**Ready.** Every applicable check passed and nothing above applies. It does not promise success: Daodan holds no list of
the variables a program reads, so a missing one that no source names cannot be flagged.

### Before the approval

The App shows the state of each start in the list of commands, before the person runs it. `recipe.foreseen` describes
every start offered as if it were the one approved in its folder, with the settings saved there. The
[pipeline plan](pipeline-contract.md) carries the state and the reasons in `alternatives[].readiness`. If the
description fails, the list stays the same and shows no state.

| Badge | State | What the person can do in the list |
| --- | --- | --- |
| Pronto | `ready` | run it |
| Da verificare | `to_verify` | run it as it is, or settle the doubt: type the port, choose the source of a variable, write its value or choose «Non impostata», choose a missing file |
| Incompleto | `incomplete` | write the missing value or the build command, turn off the CI's steps (or take away the private value or the file that cannot go with them), or take the private value away from the folder's tests. The other causes need a change to the project or a start Daodan does not support yet |

The state never disables the run button. A line beside the button counts the starts in each state.

**One set of rules.** Only the engine decides a state. When the person picks a command, chooses a source or leaves a
field, the App asks `POST /api/app/foresee` with the same `choices` the button would send and the names of the values typed
(`plan.foresee`). The values stay in the page, and nothing is kept or run. The App puts the answer into words
(`viewer/app/readiness.ts`). Typing alone asks nothing, so the field in use stays where it is. An answer covers every start
in the list, because a choice made for a test can change the start of its folder. While the analysis runs, or when the
answer fails, no start shows a state once the person has changed something.

**Example.** The shop's Dockerfile starts beside a step of the CI, and `LABEL` does not reach the image. The person writes
a value for `LABEL`. An image with a private value cannot start beside the CI's steps, so the badge becomes «Incompleto»
and says to turn them off. The person turns them off and the badge becomes «Pronto».

**The port of a start.** Each start with an address has the field «Porta», images included. `choices[].port` keeps it
(`commands._choice`) and it wins over the declared port, in the plan and in the run. It belongs to the words
the person approved (`dynamic.given_port`): another start of the same folder, or a command written in its place, does not
take it. Emptying the field takes it away.

**Example.** The shop's Dockerfile has no `EXPOSE`. The App shows «Da verificare» and says that Daodan will look for the
port in the built image. The person types 8080 in «Porta», the badge becomes «Pronto», and the run waits for the app on
8080 even when the image exposes nothing.

**Example.** The Compose file in the shop's `api` folder reads `DB_PASSWORD` from `api/.env`, and nothing selects it for
the API's own start. The App shows «Da scegliere» beside the name. If the person runs it anyway, the start goes without
the variable and the doubt stays. If the person chooses «Non impostata», the doubt goes and the choice is kept.

**The files of a start.** `alternatives[].files` lists each file its manifests mount from a Secret, a ConfigMap or a projected
volume, `{path, saved}`, with `saved` true once the person has supplied it. `POST /api/app/start-file?root=…&path=…` keeps the
bytes in [the vault](../reference/configuration.md#the-vault) and `POST /api/app/start-file/remove` (`{root, path}`) forgets them.
The first refuses a path that no start of the folder has. Neither answers while an analysis runs or the vault is closed.
The [ADR](../adr/2026-12-24-give-a-start-the-file-a-person-chooses-for-a-path-its-manifests-name.md) has the rules of delivery
and masking.

**Example.** The shop's API mounts `/keys/public.pem` from a Secret. The App shows «Da verificare» and the field
`/keys/public.pem`. The person chooses the file, the field says «Nella cassaforte, cifrato su questo PC» and the doubt
goes. The run puts the file in the API's container before the API starts. Taking it away brings the doubt back.

### What the person is asked during the run

In the App, Daodan asks in the conversation of «Esplorazione» for what only the person has, and runs again the starts that
got an answer (`start_dialogue.explore`):

| When | What it asks |
| --- | --- |
| Before the first run | the variables that the recipe names with `value_missing`, and of those with `variable_not_selected` only a secret of the manifests that has no offered value. A value only the cluster knows is never asked |
| After a start that stopped | the variables that its output names: the lines kept and those read above them |
| After an exploration that met a login | the user and the password, where a user and a password can open it |

MCP and the command line ask nothing: the reason or the gap stays. The
[ADR](../adr/2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md) has the rules, the limits and the examples.

### The record of the attempts

`dynamic-runs/app/attempts.jsonl`, one JSON object per line, only added to. Each attempt has two rows with the same
`attempt` identifier.

| Row | Written | Fields |
| --- | --- | --- |
| `predicted` | before the kept result is looked up and before any build | `run` (shared by the starts of one run), `at`, `snapshot`, `root`, `declared_in`, `source` of the choice, `recipe`, `state`, `reasons` |
| `ended` | when the run returns | `at`, `state` as the run returned it, `stopped_at`, `causes`, `launched`, `environment`, `reused` |

- `stopped_at` is `plan`, `preparation`, `build`, `launch`, `readiness` or `verification`; none for a start that
  succeeded and for one of which the run says nothing (no container engine, a network answer still awaited, a run that
  stopped whole, memory that ran out in a step the run does not name, a gap that can belong to another start).
- `launched` says whether the program was started: yes, no, or none where the run cannot tell. An image whose container
  does not become ready stops at `launch` with none: the run does not separate a program that ended from a port that
  never opened.
- `causes` are the gap kinds of this start. `environment` are the kinds the whole run said that another try can clear
  (`execution_cache.RETRIED`): a host, a service, memory.
- A test that fails after the start gives `not_verified`, `stopped_at: verification` and `launched: true`.
- A `predicted` row with no `ended` row is an interrupted run. A run that raises an exception has its `ended` rows, with
  the cause `explore_failed`.
- A new run is a new attempt, a kept result included (`reused`). The retries inside one run belong to the same attempt.
  A start the person leaves out is no attempt.
- No row holds a value, a hash of a value, a command argument, the text of a gap or the output of a process. An argument
  can carry a secret that no detector recognises.
- A failure to describe or to write is logged and changes no run. The recipe enters neither the run's plan (`app.plan`) nor the key of the
  kept result, and starts nothing a second time.

[`benchmarks/start-recipe`](../../benchmarks/start-recipe/README.md) reads the records as a matrix of prediction and
outcome.

## Environment files in Kiri

**Today.** A locally approved command can [select assignments by file and name](../architecture/services/secrets-and-masking.md#reading-a-private-file-at-start)
through `file_env`. An unselected private file retains its placeholders. Selecting a key for the file and
exporting a variable to the process are independent decisions. Each Compose service receives the references
it declares. The [Kiri probe](../../tests/test_kiri_dotenv.py) covers the database connection and the effect
of process precedence. Implicit process defaults from examples and CI cannot override a key selected only
for the file. The graphical selector offers only process variables. A test that uses private inputs runs
separately. If shared pre-start verification requires that test, Kiri stops the affected module and reports
why. BuildKit test stages reject those inputs.

Daodan now [checks environment files with the secret check](../architecture/services/secrets-and-masking.md#environment-files-by-name)
before using their contents for prompts, defaults or the Kiri copy. If the secret check finds a secret in an
example or cannot check the entire example, Daodan withholds all its assignments, including any previously
cached defaults. A clean scan does not grant access to private values. Source requests retain the path and line numbers
of a private environment file with the assignments withheld. The project files stay unchanged.

See [Project settings in Kiri](../reference/configuration.md#project-settings-in-kiri) for the three choices.

### Rules for an authorised run

These are a prerequisite for [addresses and connections](../adr/2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md).
The [database probe](../../benchmarks/module-runtime/README.md#does-replacing-the-environment-file-change-what-the-app-can-connect-to)
tests delivery and disclosure together. The application opens the connection with the selected URL.
When it prints the URL, the published log shows `database=[.env:DATABASE_URL]`.

1. **Check every environment file in scope.** Apply the check above to the files identified
   by `daodan.secrets` within each consumer's existing perimeter. A file name alone cannot make values public.
2. **Resolve references privately.** Only a local selection grants access to a value for this run, module,
   consumer and phase. A label in a log or a model response is inert. Daodan rejects model-supplied
   environment selections, even if a label names a real key. Permission to contact a host grants no access
   to credentials.
3. **Preserve how the project reads configuration.** In Kiri, give each authorised consumer the real inputs
   through the channels the project uses. Keep file paths, quoting, interpolation, empty and missing values, and
   the original precedence between files, process variables and Compose. A file-only key stays file-only.
   Let the project's loader interpret the file in Kiri. Use the isolated Compose reader for Compose.
   Never expose a whole private file to satisfy one approved key.
4. **Limit access to the approved work.** A start's values do not automatically reach installers, builds, tests,
   other modules or services. If a required input is missing, denied or cannot be isolated faithfully, report the
   affected operation and cause without the value. Do not run that operation with a substitute. Remove private
   copies and bindings on success, failure and cancellation. Keep them out of reusable images and caches.
5. **Protect what leaves the run.** Replace known private values, including short PINs and booleans. Check
   the remaining text with the secret check before publishing a log, diagnostic or file. Withhold unchecked
   content and report `output_withheld`. If an approval would reveal a destination containing a private
   value, keep the connection closed and omit the prompt. Of a file that takes a ConfigMap's place only the
   credentials are [private](../adr/2026-12-24-give-a-start-the-file-a-person-chooses-for-a-path-its-manifests-name.md#delivery). A hidden port must not turn a successful start
   into a failure, and a start's own address keeps the port that its plan showed. Model input, App and MCP results, the graph, `.daodan` and exports
   inherit the checked output. Keep the reverse mapping private. See the [limits of literal matching](../architecture/services/secrets-and-masking.md#how-daodan-checks-a-runs-output).

## Control during the preparation

- The interface shows the phase in progress from the events above.
- A download that needs a host outside the allowed ones opens a network request: the action's state is
  `awaiting_approval` with the hosts, and the run goes on with the person's answer. See
  [Container and egress](../architecture/services/container-and-egress.md).

## Tools with a preparation in the runner

Derived from `runner.FAMILIES`, `preparation.TECHNOLOGIES` and `preparation.RESTORES`.

| Ecosystem | Start and build families | Dependency restore |
| --- | --- | --- |
| JavaScript and TypeScript | `node` (Node.js or Bun) | npm, pnpm, Yarn, Bun, Lerna |
| JVM | `gradle`, `maven`, `ant`, `sbt`, `clojure` | Gradle, Maven, Clojure CLI |
| Python | `python`, `tox` | uv, pip (through uv), Poetry |
| Go, Rust, .NET | `go`, `cargo`, `dotnet` | Go modules, Cargo, .NET SDK |
| Native builds | `cmake`, `meson`, `autotools`, `bazel`, `zig` | Conan and vcpkg, for CMake only |
| Task runners | `make`, `mise`, `just`, `task` | |
| Images and services | `image` (Dockerfile, built with BuildKit) | Compose and CI services run beside the module in the same pod |

A desktop start also gets a virtual display (`preparation/display.py`). The reasons for each tool's source and limits are
in the ADRs of the build tools, listed in the [ADR index](../adr/README.md).

## Verification

| What | Where |
| --- | --- |
| Two modules with distinct Node and pnpm versions, tests before the start | `tests/test_codebase_map_dynamic_app.py` (`test_selected_modules_prepare_distinct_node_and_pnpm_and_verify_before_start`) |
| A failed test stops no start, and the module is `not_verified` | same file (`test_a_failed_module_check_stops_no_start_and_the_module_is_not_verified`) |
| Status lines are believed only within their bounds | same file (`test_module_progress_uses_only_known_markers_even_when_a_chunk_breaks_mid_line`) |
| The start uses the JDK of the preparation | same file (`test_java_start_uses_the_same_exact_jdk_as_preparation`) |
| Own listener, two listeners, a server that answers 503 | same file (`test_verified_web_module_uses_its_own_listener_when_no_url_is_declared`, `test_verified_web_module_with_two_listeners_needs_an_explicit_address`) |
| Real Kiri, each module with its own tools and passed tests ([real proof](../development.md#real-proofs)) | same file (`test_real_kiri_runs_the_selected_node_modules_with_their_own_tools_and_passed_tests`) |
| Toolchains and restores | `tests/test_codebase_map_preparation.py` |
| The state of each start, its record, no value in it and no change to the run | `tests/test_start_recipe.py` |
| Whether the predictions of the recipe hold | [`benchmarks/start-recipe`](../../benchmarks/start-recipe/README.md) |
| Start of every project of `examples/`, with versions, tests, outcome and gaps | [`benchmarks/module-runtime`](../../benchmarks/module-runtime/README.md) |
| The pnpm version rule | [`benchmarks/pnpm-version`](../../benchmarks/pnpm-version/README.md) |
| Kiri started on Linux as root | [`benchmarks/kiri-everywhere`](../../benchmarks/kiri-everywhere/README.md) |

---

[Reading guide](../README.md#l4--reference) · [How does the App receive a map? →](visual-envelope.md)
