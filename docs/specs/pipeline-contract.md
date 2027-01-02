# Pipeline contract

[← Specifications](README.md) · [L4 · Contracts 1 of 4](../README.md#l4--reference) · [Module preparation →](module-preparation-and-start.md)

This page is normative: it states who owns each fact of an analysis, in which order the nine steps run, how a command
is known, what the plan holds and how the App follows it. It states what the code does. How each step works is in
[`docs/architecture/`](../architecture/README.md); the words used here are in the
[glossary](../concepts/glossary.md); the files a step writes are described in
[Data model](../concepts/data-model.md).

## Problem

An analysis has many parts: listing files, reading code, recognizing technologies, finding modules and entry points,
resolving calls, running tests, assembling a graph and checking dependencies. When two parts establish the same fact, their answers diverge
and nobody knows which one holds. The contract gives each fact one owner and a fixed order
([Run independent checks within the selected analysis steps](../adr/2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)).

## Principles

1. **One competence per step.** The step that recognizes the stack finds no module; the step that finds modules
   does not recognize build tools.
2. **One owner per fact.** A step does not rediscover what another establishes: it reads the owner's record.
3. **Each step is a module of its own.** It declares what it reads (`INPUTS`), what it writes (`OUTPUTS`), what the
   run does when it fails (`WITHOUT`) and where what it runs runs (`EXECUTES`). It knows no user interface, transport
   or model engine.
4. **Registries are data** ([Registries](#registries)): a new entry is a row, not a branch in the code.
5. **The official tool, never a hand-written rule.** For each language, build tool and framework Daodan uses that
   tool's own parser, compiler or command.
6. **Project code runs only in Daodan's container**, never on the host
   ([Run the analysed project's code only in Daodan's container](../adr/2026-12-11-run-project-code-only-in-daodans-container.md)).
   Without a container the step records a gap with its cause.
7. **What could not be done is written down** as a [gap](../concepts/gaps.md) with cause and remedy.

## Internal API

The [analysis service playbook](../architecture/analysis-playbook.md) describes the executable interface.
`pipeline.REGISTRY` orders the nine services and checks their dependencies. `Step.INPUTS` includes the
optional inputs named in `Step.OPTIONAL`. `Step.PRODUCTS` defines the named outputs and their projections.
The local `SnapshotContext` and `Context` give each service access to its records and trusted capabilities.
Both batch and session calls validate the projected products before accepting a report. A bad cached
projection causes a cache miss. An invalid new projection follows the step's failure policy. The journal's
`outputs` lists the products actually supplied, which can be a subset of the declared `OUTPUTS`.

`analysis.Session` uses the same services for Python and JSON calls. Its `daodan/analysis/v1` messages
carry session-bound references and typed summaries. The host chooses the execution policy before the first
call. `python -B -m daodan analysis` prints the JSON Schemas for the calls and replies, plus the separate
evidence and answer schemas for delegated AI tasks. The [task protocol](../architecture/services/ai-task-protocol.md#contracts-and-owners)
shows which fields stay local, which reach the model and how the owning step checks the reply.

## The nine steps

The step ids are stable: code, events, the journal and the App use them (`pipeline.IDS`). The numbers 1 to 9 give the
order, not the identity. The plan is not a step ([The plan](#the-plan)).

| # | Id | Owns | Reads | Writes | Runs project code |
|---|---|---|---|---|---|
| 1 | `list_files` | The list of files | The target folder and its perimeter, from the caller | The inventory: for each file its path, size, modification time, hash and language; in its header the files no reader reads (`unread`) and those that are not the project's own code (`excluded`) | No |
| 2 | `read_code` | The content of each file | The inventory | The snapshot (`manifest.sqlite`): symbols, imports, references and how each file's reading ended | No |
| 3 | `recognize_stack` | The stack | `inventory` | `stack.json`: build tools, frameworks, libraries and services, each with the file that shows it, and the releases that the lockfiles record | No |
| 4 | `find_modules` | The build model | `inventory`, `stack` | `modules.json` (its structure: the `imports` and `calls` edges are added by the first reader of the whole graph, `modules.ensure_graph`), `premap.json` (units, toolchains, packages, releases of the lockfiles, test, start and build commands, services), `technologies.json`, `runnable-box.json`, `compose-services-box.json`, `ui.json` | Container |
| 5 | `link_calls` | Where each call lands | `snapshot`, `premap` | `engine-edges.sqlite`: the proven edges, the uncertain candidates and the holes | Container |
| 6 | `find_entry_points` | Where a user or a request enters and where code mentions an address | `inventory`, `stack`, `premap`, `snapshot`, optional `edges` | `entry-points.json` for bound routes and pages, `entry-candidates.json` for desktop handlers, [`address-sites.json`](../architecture/steps/06-find-entry-points.md#candidate-addresses) for static candidates and `address-judgements.json` for optional cited inferences | Container for framework tools, no execution for candidate addresses |
| 7 | `run_and_observe` | What is really called | `snapshot`, `premap`, `technologies`, `modules`, `entry_points`, `edges` | `commands-box.json`, the offered commands, the observed edges, the controls pressed with the functions they started | Container |
| 8 | `assemble_graph` | The union, and what is missing | `snapshot`, `modules`, `entry_points`, `edges`, `observed` | Static links, [address evidence](../architecture/steps/08-assemble-graph.md#static-addresses) separate from call edges, gaps and the event `graph.ready` or `graph.failed` | No |
| 9 | `check_dependencies` | Dependency security | `snapshot`, `premap`, `technologies`, current `edges` when available, local catalog | `security.json` and the security summary in the journal | No |

The «Runs project code» column is the step's `EXECUTES`: `no`, or `container` for Daodan's container
([Container isolation and egress firewall](../architecture/services/container-and-egress.md)). No step runs anything
of the project on the host.

What each step may not do:

- `list_files` and `read_code` execute nothing of the project. `read_code` is the only reader of file contents: a
  later step that finds a store holding only its inventory does not read the files itself.
- `recognize_stack` emits URL sites as versioned host mentions. A mention selects no tool, declares no module,
  proves no configuration or use and creates no graph edge. This step takes no fact of the pre-map
  ([Recognize the stack from the inventory with Daodan's internal package](../adr/2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)).
- `find_modules` does not recognize a build tool the stack owns: a pre-map source that `daodan/data/build-tools.json`
  names runs only for a tool `recognize_stack` found. It states no route, page or event.
- `find_entry_points` resolves no call. A row with no unique target carries a gap, never a guessed function.
- `link_calls` adds an edge only where its analyzer proves it; what the index does not decide is an uncertain
  candidate or a hole.
- `run_and_observe` runs only what the caller asked (`run_commands`) and never a command graded `proposto`
  (proposed) that the person did not confirm.
- `assemble_graph` executes nothing and changes no fact of another step: it joins them and reports what is missing.
- `check_dependencies` reads stored evidence only. No project execution, network access, graph construction
  or optional observation is required. Report coverage and the number of matches are separate results.

The architecture pages give each step's sources, mechanics and gaps:
[01](../architecture/steps/01-list-files.md) · [02](../architecture/steps/02-read-code.md) ·
[03](../architecture/steps/03-recognize-stack.md) · [04](../architecture/steps/04-find-modules.md) ·
[05](../architecture/steps/05-link-calls.md) · [06](../architecture/steps/06-find-entry-points.md) ·
[07](../architecture/steps/07-run-and-observe.md) · [08](../architecture/steps/08-assemble-graph.md) ·
[09](../architecture/steps/09-check-dependencies.md).
For each language, build tool and framework, [`docs/pipeline/`](../pipeline/index.html) lists what each step uses; it
is generated from the code's declarations (`daodan/core/pipeline_tree.py`).

### Order and dependencies

- `list_files` (`file_inventory.write`) and `read_code` (`snapshot.read_project`) run before the pipeline. The
  snapshot they write is the pipeline's input (`pipeline.INPUTS`: `inventory`, `snapshot`).
- The pipeline runs the seven other steps in the order of `pipeline.STEPS`. A caller may run a slice (`start`, `stop`)
  that names steps of `STEPS` only. With `discovery_only=True`, the runner selects steps 3, 4, 6 and 9 within that
  range. Step 9 uses any existing current index. It can run alone with `start="check_dependencies"`.
- Every input of a step other than the snapshot is the output of a step before it.
- `link_calls` is the first step that needs the files read: a store that holds only its inventory stops it.
- `find_entry_points` uses current edges for desktop handlers. Routes need no edges. When `link_calls` fails,
  `find_entry_points` and `check_dependencies` still run if selected. A blocking failure in
  steps 6–8 also preserves the selected dependency check. An interruption stops all work.

### Failure

| Step | Do later steps require its result? | When it fails |
|---|---|---|
| `list_files`, `read_code` | Yes | A snapshot that cannot be read stops the run at the first step that opens it, and the plan shows `list_files` `failed`. A store that holds only its inventory shows `read_code` `pending` and stops the run at `link_calls` |
| `recognize_stack` | No | The run goes on; every source of steps 4 and 6 runs |
| `find_modules` | Yes | The run stops |
| `link_calls` | Yes | Run the selected entry point and dependency checks. Skip observation and assembly. Propagate unexpected errors after the checks. |
| `find_entry_points` | No | The run goes on without routes |
| `run_and_observe` | No | The run goes on; the graph is the static one |
| `assemble_graph` | No | Record the assembly failure and run step 9 if selected. Propagate unexpected assembly errors after the check. |
| `check_dependencies` | No | Record unavailable coverage and the reason. The graph verdict stands. |

A step raises `StepFailed(cause, remedy)` to stop dependent work. Only the independent dependency check
can follow a failed assembly. Cancellation and an explicit stop at step 8 always end the pass there.

### Freshness and skipping

- `recognize_stack`, `find_modules` and `find_entry_points` are not run when their records are fresh: the step ends
  with `step.skipped` (`reason: "inputs unchanged"`) and its result is read from its records.
- `link_calls` and `run_and_observe` skip per analyzer or observer. Steps 8 and 9 run whenever selected.
  A cached build model does not imply a current security catalog.
- `run_and_observe` uses the saved selection by default, or the preselection where no selection exists.
  With `run_commands` set to `none` it plans, runs nothing and records `step.skipped` with the cause
  ([execution decision](../adr/2026-12-21-verify-only-selected-suites-before-application-starts.md)).
  Yes runs every eligible command. The worker uses `preselected` for defaults or `chosen` for locally approved
  alternatives. Each named Dockerfile test stage is independent. A retry leaves new defaults unselected.
  Module verification may only repeat selected suites. A failed check leaves the module unverified and
  permits the start attempt.

The plan and the analysis revision include the same sources, including file readers, in their step and action
results. `state` records progress, `reused`
identifies prior results and `outcome` measures success (`total`, `partial`, `none`). A step skipped by choice
has no outcome. The dynamic step records `requested` separately and lists individual runs under `work`.
If planning fails before a command exists, its observer contributes a `not_planned` entry with outcome
`none`. Another observer's success then yields `partial`. The `observed.languages` summary counts only
languages whose result has state `observed`.
Test completion and the assertion results are separate. An approved command missing on replay is recorded
as `no_longer_offered` with outcome `none`; one the observer's plan of the chosen commands together holds no run of, as `not_planned` with outcome `none` and a `not_planned` gap. For application starts, `work[].tests` records each check's
`path`, `state` (`passed`, `failed` or `not_run`) and `exit` when available.
Graph assembly derives its outcome from its own verdict. The dependency check records coverage independently.
It keeps confirmed matches, possible matches, release notices and warnings on tag targets in separate counts.
The history keeps available times, causes and remedies. It excludes the working plan's policy, command choices
and environment values.

### Events

Each step reports on one event bus, and every event is appended to the journal `pipeline-events.jsonl` beside the
snapshot (`pipeline.events`).

| Field | Content |
|---|---|
| `step` | The step's id |
| `analyzer` | The analyzer or observer the event comes from, or none |
| `kind` | `step.started`, `step.finished`, `step.failed`, `step.skipped`, `analyzer.started`, `analyzer.finished`, `analyzer.unavailable`, `progress`, `gap`, `log`, `graph.ready`, `graph.failed` |
| `level` | `debug`, `info`, `warning`, `error` |
| `message`, `data`, `at` | Text to read, structured data, instant |

An event of level `warning` or `error` carries `cause` and `remedy` in its data.

## How commands are known

A command that tests, starts or builds the project is never guessed: it comes from a source and carries which one.
Where no source gives one, the step records a gap.

| Source (`source`) | Who states it | `grade` |
|---|---|---|
| `user` | The person, in the App. The command is kept in the project's `.daodan` file with its author and instant ([Project file](project-file.md)), never in the analysed project. Without a project file (MCP, command line) it holds for the process only | `confermato` (confirmed) |
| `assistant` | An assistant over MCP (`codebase_map_set_command`), or the delegated task `commands` | `proposto` (proposed) |
| `ci` | A test step of the project's CI: GitHub, Forgejo and Gitea Actions, GitLab CI and SourceHut Builds are read | None: the project declares it |
| `project` | A file of the project: a script of a manifest, a runner's configuration | None: the project declares it |
| `convention` | The build tool's own command where the project writes none | None |

Rules:

- **Order.** Where several sources give a command for the same slot (kind, folder and, for tests, runner), the order
  is `user`, `assistant`, `ci`, `project`, `convention` (`dynamic.SOURCES`).
- **Preselection.** The command a slot arrives with is the first of `user`, `ci`, `project`, `convention`. A
  `proposto` command is listed and never preselected.
- **Not approved here.** A command the person did not approve on this computer is `proposto`, whoever stated it and
  whatever author it names, until that person confirms it; a choice not approved there does not hold
  ([Keep each stated command as a log, with its source and author, and trust only what the person approved](../adr/2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md)).
- **Confirmation.** Only the App confirms a `proposto` command (`commands.confirm`); it then becomes the person's,
  `confermato`. MCP only proposes.
- **One entry per slot.** A new command replaces the one of the same kind, folder and runner, but an assistant's
  never replaces the person's.
- **The delegated task `commands`.** Before anything runs, `run_and_observe` gives the configured tool the modules,
  their entries and the commands the pre-map found. For starts and tests the tool marks each `confirmed`, `corrected`
  or `added`; a declared command cites the line that holds it, a proposed one the places it rests on. What the project
  does not show is dropped with a gap. With no engine configured the record is a stub and the declared commands stay
  available. See [`daodan.core.delegated_tasks`](../../daodan/core/delegated_tasks/README.md) and
  [AI touchpoints](../architecture/services/ai-touchpoints.md#command-discovery-task).
- **Where it runs.** Every command runs only in the container, and the hosts it reaches are approved only in the App, or all
  at once for one analysis by the command line's `--dangerously-allow-all-hosts`
  ([Network egress with approval](../architecture/services/container-and-egress.md#network-egress-with-approval)).

## The plan

The plan is one object shared by the App, MCP and the command line. It is a function, `pipeline.plan.current(manifest)`,
computed at each call from the snapshot, the journal and the egress state; it has no file of its own
([Compute the plan on each call and share it across surfaces](../adr/2026-11-25-compute-the-plan-on-each-call-and-share-it-across-surfaces.md)).
The journal remains the chronicle.

It is complete in its constraints and incremental in its actions: the steps and the policy are known before anything
starts; the actions that depend on discovery are added as `recognize_stack`, `find_modules` and `find_entry_points`
write their records.

| Key | Content |
|---|---|
| `steps` | The nine ids in order, each `{id, state, executes, stops}`; `cause` and `remedy` when failed, `started_at` and `ended_at` where the journal has them |
| `policy` | `network` (`canonical`, `approved`, `blocked`, `other: "ask"`, `answered_in: "app"`), `container` (`engine: "daodan"`, or `"off"` with `cause` and `remedy`), `memory_gb` (`kept`, `default`) |
| `actions` | Each `{id, step, kind, target, project_code, container, state}`; `started_at` and `ended_at` where its analyzer started |
| `gaps` | The plan's gaps: `no-analyzer`, `no-observer`, and always `download_size_unknown` (no source gives the size of a download before it runs) |

| Field | Allowed values |
|---|---|
| step `state` | `pending`, `running`, `done`, `failed`, `skipped` |
| step `executes` | `no`, `container` |
| step `stops` | `true` where the steps after it need it |
| action `kind` | `read`, `recognize`, `model`, `entries`, `resolve`, `observe`, `explore`, `assemble`, `security` |
| action `state` | The step states, plus `not_possible` (with `cause` and `remedy`) and `awaiting_approval` (with `hosts`) |
| action `project_code` | `true` only where `container` is `true` |

Rules:

- Step 9's `security` summary distinguishes `ready`, `partial` and `unavailable`. The corresponding
  `outcome` is `total`, `partial` or `none`. Coverage is independent of the number of advisories.
  The summary omits the local report path and retains at most five alerts.
- An action's `target` is counts and names (languages, files, a folder), never a list of paths.
- An `observe` or `explore` action carries `alternatives`, the commands that can run in its slots, each with
  `preselected` and `chosen` (a start also has `readiness`, its state and reasons before the approval, and `given_port`,
  the port the person gave); `none_chosen`, the slots the person chose to leave empty; and `variables`, the
  environment variables of each slot. The plan reads the alternatives the last run of `run_and_observe` wrote and
  plans none itself; an `explore` action without them shows the starts of the fresh pre-map.
- A `resolve`, `observe` or `explore` action carries the times of its analyzer from the journal: `started_at`, the
  `at` of its `analyzer.started` since the step began, and `ended_at`, the `at` of the event that ended it. An
  analyzer that never started has neither: one already fresh, one that cannot run here, a folder on a surface not
  run yet. The apps of one exploration share its times. The actions that come from a record (`recognize`, `model`,
  `entries`) and the step-wide ones have none: their time is their step's.

  **Example.** In the shop, step 5 starts `scip-python` at 10:02:10 and ends it at 10:03:40, then starts
  `scip-typescript`. The plan gives `link_calls:scip-python` both times and `link_calls:scip-typescript` only
  `started_at`, so the App can say that the first took a minute and a half and the second is still at work. On the
  next analysis `scip-python` is already fresh: its action is `skipped` and has no times.
- A `resolve` or `observe` action carries `needs`, the ids of the actions it waits for. A node does not start for a
  language whose need failed; a `resolve` action whose languages all wait on a failed reading is `not_possible`
  with the cause.
- The plan is read by the App (`run.plan` of the state), MCP (`plan` of `codebase_map_status`) and the command line
  (`daodan snapshot plan MANIFEST`).

The adapter graph behind the actions is described in
[Pipeline orchestration](../architecture/services/pipeline-orchestration.md).

## The App follows the plan

The App reads the plan and the steps' results. It does not rebuild them from the events and keeps no list of phases
of its own.

- The App's state carries `run.plan`, the same plan `codebase_map_status` and `daodan snapshot plan` give
  (`viewer/app/plan.ts`).
- The path of the analysis is «Repository», the choice of the context, then the steps of the plan in the plan's order
  (`viewer/app/path.ts`). A step's title comes from `pipeline_tree.py`, by the step's `id`.
- Each step has a page (`viewer/app/plan-step.tsx`); its header opens what was done in the step
  (`viewer/app/step-tools.tsx`).
- The views are read again when a step of the plan becomes `done` or `skipped` (`viewer/app/model.ts`).
- What waits for the person (hosts to approve, proposed commands, conflicts of the project file, network answers of a
  received file) is one list (`viewer/app/requests.ts`). Its drawer opens by itself when something new asks and takes
  no focus (`viewer/app/requests-drawer.tsx`).

## Registries

Registries are data files the steps consult.

| File | Content | Read by |
|---|---|---|
| `daodan/formats/data/file-formats.json` | What a file is: the language of an extension, presentation formats, build files. It collects nothing | `list_files`, `read_code` (`daodan.formats`) |
| `daodan/formats/data/file-criteria.json` | The one register of the files step 1 collects: each criterion once, with the modules that need it (or `stack-analyzer`) and for which technologies. Written by `daodan formats criteria` from the `PROJECT_FILES` of the modules and the scanner's `--inventory` | `list_files` (`source_files.is_inventory_path`, `register.READ_DOT_DIRECTORIES`) |
| `daodan/formats/data/linguist-catalog.json` | Names, types and `vendor`/`documentation` paths from Linguist | `list_files` (`daodan.formats`) |
| `daodan/formats/data/language-rules.toml` | Rules that tell apart the languages sharing an extension | `list_files` (`daodan.formats`) |
| `daodan/data/service-registry.json`, built from `registry-additions.json`; `marks/` | Each technology: name, `kind` (`service`, `project`), node type, site, `support` (`full`, `partial`, `none`) and, where present, `category` (`framework`, `library`, `tool`, `service`), logo and `surface` | `recognize_stack`, the map, the App |
| `daodan/data/build-tools.json` | Build tool id → the pre-map sources it gates | `find_modules` (`premap.BUILD_TOOLS`) |
| `daodan/data/package-managers.json` | The registry and toolchain hosts a run reaches without asking | The egress firewall (`egress.REGISTRIES`) |
| `daodan/data/system-libraries.tsv` | System libraries for the container preparation | `preparation.libraries` |
| `daodan/data/system-pkgconfig.tsv`, `daodan/data/system-cmake.tsv` | The Ubuntu package of each pkg-config module and of each CMake package's configuration file, for a build's system packages | `preparation.pkgconfig`, `preparation.configure_packages`, `preparation.libraries` |
| `daodan/data/entry-queries.json` | Tree-sitter queries for entries | `entries.py`, which the sources of `find_entry_points` use |
| `daodan/data/http-clients.json` | HTTP client functions as the analyzers name them | The static links (`flows.py`, `http_wrappers.py`) |
| `daodan/data/secret-patterns.json`, built by `daodan secrets build` from `daodan/secrets/data/secret-rules.json`, Secretlint's pinned source and the pinned catalogues of Betterleaks, Kingfisher, Titus and Microsoft security-utilities | The rules Daodan's engine runs (`daodan/secrets/engine.py`): name, RE2 expression, secret group, keywords, path, and for Secretlint's rules their scope and ported check | `secret_mask` |

## Common services

- [Container isolation and egress firewall](../architecture/services/container-and-egress.md): the container engine,
  the preparation, the proxy and the approval of hosts.
- [Secrets and masking](../architecture/services/secrets-and-masking.md) covers environment file checks,
  private input delivery in Kiri and masking for model and MCP traffic. The
  [boundary table](../architecture/services/secrets-and-masking.md#secret-check-boundary) lists current exceptions.
- [Pipeline orchestration](../architecture/services/pipeline-orchestration.md): the runner, the plan, the journal
  and the routers that gate sources.
- [AI touchpoints](../architecture/services/ai-touchpoints.md): every place a model enters.

---

[Reading guide](../README.md#l4--reference) · [How does a module start in the container? →](module-preparation-and-start.md)
