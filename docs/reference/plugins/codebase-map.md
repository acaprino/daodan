# Codebase Map plugin reference

This page describes what is specific to the `codebase-map` plugin: how its skill uses runs and snapshots, its entry
modes, its roles, its phases, and its policy and contracts. What the plugin is and how to install it is in its
[README](../../../plugins/codebase-map/README.md). The text a model executes is
`plugins/codebase-map/skills/map/SKILL.md` with its `references/`; this page describes it and does not replace it.
Paths below that start with `references/`, `roles/`, `contracts/`, `policies/` or `hooks/` are inside
`plugins/codebase-map/` (`references/` under `skills/map/`).

Owned by other pages and only linked here: the pipeline ([how Daodan works](../../overview/how-daodan-works.md),
[pipeline contract](../../specs/pipeline-contract.md), [architecture](../../architecture/README.md)); a run folder,
its artifacts and the analysis store ([data model](../../concepts/data-model.md)); the MCP server and its tools
([MCP tools](../mcp-tools.md)); the `daodan` commands ([command line](../cli.md)); languages and parsers
([languages](../languages.md)); the container and the network
([container and egress](../../architecture/services/container-and-egress.md)); search ranking, graph metrics and
embeddings ([algorithms](../../architecture/algorithms.md),
[AI touchpoints](../../architecture/services/ai-touchpoints.md)); [gap kinds](../gap-kinds.md); running the tests
([development](../../development.md)).

## Parts and launch lines

`plugin.toml` declares one skill (`map`), seven roles, one policy (`write-confinement`), one exported contract
(`contracts/context.toml`) and no dependency on another plugin. The plugin holds no code. Three lines name the
`daodan` command without a path, and the host resolves it:

- `.mcp.json` and `plugin.toml`: the MCP server `codebase-map` is `daodan mcp --project ${CLAUDE_PROJECT_DIR}`.
- `hooks/hooks.json`: a PostToolUse hook on `Edit|Write|NotebookEdit|Bash` runs `daodan mcp --hook`
  asynchronously. It refreshes the working run of a project that has a published run, skips an edit outside that
  run's perimeter and never fails the tool that triggered it.

In the skill's texts `${CLAUDE_PLUGIN_ROOT}` is the root of the installed plugin.

## Perimeter

Below its target the map does not analyse what Git ignores, the directories whose name starts with a dot, the
dependency and build directories (`__pycache__`, `build`, `dist`, `node_modules`, `target`, `vendor`, `venv`) and
symbolic links. Four dot directories are read: `.config`, `.github`, `.maestro`, `.mise`. Both lists are data in
`daodan/formats/data/file-formats.json`. The rule has one owner, `daodan/core/tree_scope.py`, and every tool that
walks the tree applies it ([step 1](../../architecture/steps/01-list-files.md)).

- The target is analysed as given: naming a dot directory as the target is the way to map it. A dot file beside the
  code (`.eslintrc.json`) is not a directory and stays.
- A target that its repository ignores is analysed whole, as a root of its own.
- A file that Git tracks is never ignored.
- The exclusion is declared: `daodan snapshot scope <target>` prints it, the `scope` block of the manifest keeps it
  (`git_ignore` is `applied` or `unavailable`), and the scope confirmation and the final report repeat it.
- A path the snapshot left out is not opened, searched or cited in a phase file.

## Runs and snapshots as the skill uses them

Each analysis is an isolated run in `.daodan/map/runs/<run-id>/`, registered in `.daodan/map/runs.json` (`schema` 2,
with `active` and `latest_completed`). Several runs can proceed together and share no file.

- **Identity.** The run id is the slug of the target path plus `-YYYYMMDD-HHMMSS`, or `--run-name` normalised to
  `[a-z0-9-]`, with `-2`, `-3` on a collision.
- **Contents.** `state.json` (phases, flags, lineage), `snapshot/manifest.sqlite` (or `manifest.json` with
  `--format json`), `changes.json` and `changes.md` for an update, `knowledge/` from Phase 0, and the phase files
  `01-structure.md` to `07-final-report.md`. A team run adds `partitions/<name>/` and `08-interconnect-map.md`.
- **Registry.** `daodan snapshot register`, `unregister` and `publish` are the only writers of the registry, under
  one lock; `publish` sets `latest_completed`.
- **Mirror.** The root `.daodan/map/` mirrors the last published run. Only `daodan snapshot publish` replaces it,
  whole, after `daodan snapshot check` reports `complete` and `may_publish`. Partial, single-phase, docs-only and
  stopped runs never publish.

`daodan snapshot write` writes the manifest and, beside it, the lexical index and the module graph, then starts the
pass that resolves calls in the background ([`daodan snapshot`](../cli.md)). `daodan snapshot resolve <run-dir>`
returns the path and format the state declares. The map is written with the runtime that serves it: the index
records its SQLite version and the fingerprint of the parsers, and reads as `stale` when either differs.

### Updating a run

A second run on the same target compares the parent's snapshot with the work tree
(`daodan snapshot diff --verify`) and calls no model: changed files and symbols, the files that import a changed
one (one hop), and the claims of the phase files that cite changed symbols. Above 40% of affected files
(`--threshold`, default `0.4`) the recommendation is a full run. `--update` requires a usable parent and stops
without one; `--no-update` skips the detection.

- The analyze entry carries the untouched claims forward (`daodan snapshot carry`) and derives again only the ones
  marked stale. The gate refuses publication while a mark remains.
- The team entry updates by partition: a partition with no affected file is copied whole, one with an affected file
  is analysed again in both waves.

The skill's texts are `references/run.md` (runs and perimeter), `references/snapshot.md` and
`references/update.md`.

## Entry modes

The plugin has no command of its own: a host entry point loads `codebase-map:map` and chooses one of two entries.
Both end, for every delivered run, published or partial, by dispatching `codebase-map:system-mapper` on the whole
system.

**Analyze** (`references/entry-analyze.md`). The coordinator resolves scope and flags, writes the first snapshot,
prepares the run (`daodan snapshot prepare`) and dispatches one isolated `codebase-map:map-analyst`, which runs the
declared phases and writes the artifacts. The coordinator does not read the analysed source; it verifies the delivery
with `daodan snapshot check` and publishes.

| Control | Effect |
|---|---|
| `--critical` | Priority to authentication, payment and persistence flows in phases 3 and 4 |
| `--comments` | Comment audit in phase 6 |
| `--format sqlite\|json` | Snapshot storage; SQLite by default |
| `--run-name`, `--update`, `--no-update` | Run identity and update base |
| `--docs-only` | Phases 0 and 6; never published |
| `--phase N`, N from 1 to 6 | Phases 0 and N; never published. `--phase 7` is refused |
| `--stop-after N`, N from 1 to 6 | Stops this invocation after N; later artifacts are `not_yet_produced` |
| `--resume-from [N]` with the exact `--run-name` | Resumes an interrupted run in the same mode and flags |

**Team** (`references/entry-team-analyze.md`), for monorepos, repositories in several languages and targets larger
than one context. `--partition` names the partitions; without it the first rule that matches decides: workspace
manifests (pnpm, npm, Lerna, Nx, Turbo, Cargo, uv); a conventional layout (`apps/`, `packages/`, `services/`); a
split by layer (such as `backend`/`frontend`); a split by language (at least two languages with at least 20 files
each, stylesheets not counted); otherwise one partition named `root`.

1. Wave 1: one `partition-structure-worker` for each partition.
2. Wave 2, after every Wave 1 worker is recorded delivered or failed: a `partition-behavior-worker` and a
   `partition-quality-worker` for each partition. They read the Wave 1 output of every partition, to cite the
   boundaries between partitions.
3. `partition-synthesizer` consolidates into `01` to `07` in the run directory.
4. `semantic-interconnect-mapper` writes `08-interconnect-map.md`.

Team controls: `--critical`, `--comments`, `--run-name`, `--update`, `--no-update`, `--depth=lite|full`,
`--partition <path>` (repeatable) and `--partition-name`, `--skip-interconnect`, `--skip-synthesis` (never
published), `--yes`. `--phase` and `--docs-only` are refused.

## Phases

| Phase | Subject | File |
|---|---|---|
| 0 | Knowledge discovery: the project's instructions and documentation indexes | `knowledge/navigation.md`, `knowledge/documentation-leads.md` |
| 1 | Structure | `01-structure.md` |
| 2 | Interfaces | `02-interfaces.md` |
| 3 | Flows | `03-flows.md` |
| 4 | Semantics | `04-semantics.md` |
| 5 | Patterns and risks | `05-risks.md` |
| 6 | Documentation health | `06-documentation.md` |
| 7 | Final report, the view for people | `07-final-report.md` |

- Phase 0 reads no code: each of its rows is a lead with status `documented` or `unverified`, never `verified`.
- The paths that gate entry into the product (authentication, onboarding, consent, first-run setup) are mandatory
  critical paths in phase 3 and a category `Usability-blocking` in phase 5. For client code the trace covers the
  style cascade.
- Depth `lite` runs phases 0, 1, 2 and 5 and condenses 7. In a team run it dispatches no behavior worker, and the
  quality worker writes only `05-risks.md`.
- Every phase file records `## Source reading`: the manifest, the files and ranges read, the parser diagnostics and
  the gaps.
- The final report declares three coverages: files in the inventory, files read in depth, files exercised at run
  time. The third is what the dynamic step observed (`daodan snapshot runtime <run-dir>`); the model's phases run
  nothing ([safety model](../../overview/safety-model.md)).

## Roles

Every role uses the model of the session (`model: inherit`).

| Role | Tools | Dispatched by | Writes |
|---|---|---|---|
| `map-analyst` | Read, Glob, Grep, Bash, Write | The analyze coordinator | The artifacts of its run; in mode `cards`, only the card store |
| `partition-structure-worker` | Read, Glob, Grep, Bash, Write | Team entry, Wave 1 | `partitions/<name>/01-structure.md`, `02-interfaces.md` |
| `partition-behavior-worker` | Read, Glob, Grep, Bash, Write | Team entry, Wave 2 (not in lite) | `partitions/<name>/03-flows.md`, `04-semantics.md` |
| `partition-quality-worker` | Read, Glob, Grep, Bash, Write | Team entry, Wave 2 | `partitions/<name>/05-risks.md`, `06-documentation.md` (only 05 in lite) |
| `partition-synthesizer` | Read, Glob, Grep, Write | Team entry, after Wave 2 | `01` to `07` of the run |
| `semantic-interconnect-mapper` | Read, Write, Glob, Grep, Bash | Team entry after the synthesis, or a host documentation workflow | `08-interconnect-map.md` |
| `system-mapper` | The MCP tools `codebase_map_flows`, `codebase_map_search`, `codebase_map_read`, `codebase_map_modules` | Both entries, at the end | Through `codebase_map_flows`: the system map (nodes, flows, areas, correspondences), and the link rules when the run has none |

- Every role but `system-mapper` declares a table `Method loads`: which sections of the references it reads, and when.
- Partition workers write only the files they own and touch neither `state.json` nor the rest of `.daodan/map/`.
  The analyst never publishes and asks no question.
- `semantic-interconnect-mapper` gives each row a `file:line` and one status (`verified`, `documented`,
  `unverified`, `disputed`) and declares its output a fallible index of hypotheses.
- The format of the system map and its rules are in `daodan/references/system-map.md`; its concepts are in
  [map model](../../concepts/map-model.md).

## Tools the skill calls

The skill names its tools as files (`snapshot.py`, `modules.py`): each is the command `daodan <name>` of the
installed application. Options and exit codes are in the [command line reference](../cli.md).

| Need | Command |
|---|---|
| Scope, snapshot, run life cycle | `daodan snapshot scope`, `write`, `resolve`, `diff`, `carry`, `prepare`, `check`, `publish`, `register`, `unregister`, `runtime` |
| Search and impact | `daodan snapshot search`, `edit-impact`, `symbols-at`, `stale-callers`, `context` |
| Cards | `daodan snapshot meta-query`, `meta-upsert`; `daodan semantic_map` |
| Symbols, graph, verified source | `daodan source_reader outline`, `graph`, `read` |
| Module graph | `daodan modules build`, `query`, `brief`, `propose` |
| Phase 5 and 6 leads | `daodan usage_finder`, `doc_review`, `rewrite_comments` (analysis and report only) |

## Locating the code of a request

The loop is `references/locate.md`; the choice of a tool for a question is `references/tools-guide.md`.

Take the concrete names out of the request, search each group of names (`codebase_map_search`), expand a hit with
`codebase_map_outline` and `codebase_map_graph` at one hop, read the symbols kept (`codebase_map_read`), bound the
edit (`codebase_map_edit_impact`), then reproduce with a test and fix.

- A missing or stale index is a `gaps` entry that names `codebase_map_index`, not an empty result.
- A read verifies the bytes against the snapshot and fails with `source changed for <file>; refresh the manifest`
  on an edited file; a search does not detect the edit.

The budget is about 6 searches and 10 symbol reads for a task; an empty search is reworded once. Lexical search is
the default path
([ADR](../../adr/2026-10-27-search-lexically-by-default-and-keep-embeddings-and-the-static-packet-optional.md)).

## Digests, cards and impact

**Digests.** Each symbol of a SQLite snapshot has three digests (`daodan/core/semantic_store.py`): `body_hash` on
the text of its range, `interface_hash` (prefix `v2:`) on its contract (kind, name, export and declared signature;
a class adds its direct members), and `effects_hash` on the calls and references inside its range. Between two
refreshes the changes are recorded as `added`, `removed`, `body_only`, `effects_changed` or `interface_changed`, in
a buffer of 16 changesets and 4 MiB.

**Cards.** A card is a model's reading of one symbol: `purpose`, `preconditions`, `postconditions`, `invariants`,
`side_effects`, `failure_modes`, `notes`, `confidence`. It is kept outside the runs with the symbol's digests at the
time of writing ([card store](../../architecture/services/views-and-project-file.md)). Freshness is computed at
each read: `fresh`, `stale_body`, `stale_interface`, `stale_callee`, `orphan`, and `uncovered` for a symbol with no
card.

Cards are written by deepening an area (`references/deepen.md`): the coordinator lists the symbols without a fresh
card with `daodan semantic_map` and dispatches `map-analyst` in mode `cards`, in batches of at most 100 symbols,
which writes through `daodan snapshot meta-upsert`. `meta-query` and `codebase_map_meta_query` read them.

**Impact.** Three questions, each a command and an MCP tool with the same answer
([before and after an edit](../mcp-tools.md#before-and-after-an-edit)):

- `edit-impact` (`daodan/edit-impact/v2`): what to know before editing a symbol or a file. Its `disclosure` has five
  levels: L0 the verified source of the target, L1 callers and callees at one hop, L2 the second hop, L3 a backward
  slice for Python, L4 related tests, obligations and the DO NOT TOUCH status.
- `symbols-at`: maps line ranges, or a unified diff against a base snapshot, to the symbols that contain them.
- `stale-callers`: compares the digests of two snapshots and classifies the callers of changed symbols as
  `edit_impact` (inspect or edit), `validation_impact` (run the tests again) or `do_not_touch`.

## Bounded context

`daodan snapshot context` and `codebase_map_context` prepare the evidence of one intervention for one recipient. No
model is called and no index is refreshed implicitly. A packet is evidence for an attempt: it authorises no write,
completes no task and passes no gate. The static packet is not the default path. The texts are `references/scope.md`
and `references/context.md`; the four records are exported by `contracts/context.toml`:

| Record | Written by | Statuses |
|---|---|---|
| `daodan/context-request/v1` | The caller; intents `analysis`, `docs`, `bug`, `change`, `test`, `finish` | |
| `daodan/scope-plan/v1` | `scope_planner.py` | `incomplete`, `needs_localization`, `needs_split`, `ready_for_attempt` |
| `daodan/context-packet/v1` | `context_packet.py` | `ready`, `needs_split`, `incomplete`, with a `status_reason` (`missing_support`, `core_too_large`, `core_conflict`, `projection_limit`, `work_limit`, `not_localized`, `empty_core`) |
| `daodan/map-slice/v1` | `map_slice.py`, a projection for planners | `ok`, `abstain`, `unavailable` |

In a scope plan `task_complete`, `validation_complete` and `write_authorized` are always false.

## Consuming the map

`references/standalone.md` is the reading contract of every consumer, the entries included:

1. Find a complete run (`codebase_map_runs`, `codebase_map_status`); without MCP, read `runs.json` and the mirror.
   Work bound to one invocation keeps its run directory; the mirror serves who wants the latest state.
2. Navigate before reading widely.
3. Verify the impact before editing, and check material behaviour on the current source.
4. Declare absent, incomplete or drifting evidence (`codebase_map_diff`) and go on with ordinary exploration. A
   read-only consumer never starts an analysis, an update or a deepening implicitly.

[senior-review](../../../plugins/senior-review/README.md#prerequisite) requires a complete map of the whole project
and reads it with the map's tools; no phase of the review analyses the project in its place
([review](../../architecture/services/review.md)).

## Write policy

`policies/write-confinement.toml`: every writer of the map creates files only under its run directory
(`.daodan/map/runs/${run}`), plus the card store. The derived stores (`engine-edges.sqlite`, `retrieval.sqlite`,
`embeddings.sqlite`) live beside the manifest under `snapshot/`. Enforcement is at the level of the prompts and of
the ownership contracts in the roles (`level = "prompt"`, `mechanical_wired = false`); the reason is in the
[ADR](../../adr/2026-09-03-confine-map-writes-through-prompts-and-role-contracts-not-hooks.md).

A store that the project's repository tracks is refused, and Daodan's own store carries a `.gitignore`
([data model](../../concepts/data-model.md)). Two records stay outside the project, in Daodan's shared folder
([configuration](../configuration.md)): `passes/` and `explorer/`.

## Limits and thresholds

Facts of the code that the commands above meet and no other page states.

| Fact | Code |
|---|---|
| The MCP event journal `mcp-events.json` holds at most 10,000 events; a further event is refused | `daodan/core/mcp_service.py` (`MAX_EVENTS`) |
| `daodan classifier` labels a file with no critical pattern `high-complexity` above 300 lines of code or from 8 importers, and `critical` from 15 importers | `daodan/core/classifier.py` (`HIGH_LOC_THRESHOLD`, `HIGH_FAN_IN_THRESHOLD`, `CRITICAL_FAN_IN_THRESHOLD`) |
| `usage_finder`, `classifier` and `analyze_file`, run on a folder without a run's snapshot, read it into a temporary snapshot and run no pipeline | `daodan/core/store_consumers.py` (`temporary_snapshot`) |
| Before scip-clang runs, a command of a compiler that is not clang gets clang's builtin headers | `daodan/core/indexers/clang_run.py` (`builtin_headers`) |
| What a C or C++ macro argument names is moved back to the argument | `daodan/core/indexers/clang.py` (`macro_arguments`) |
| C or C++ none of whose files is indexed, each for a reason that is not a failure (no build compiles it, no compiled file includes it, or its build cannot run here), is `unavailable`, not `failed` | `clang.py` (`nothing_failed`), `daodan/core/engine_pass.py` |
| A C# project in the format of Visual Studio .NET 2002 or 2003 is `unavailable` and is not run | `daodan/core/indexers/csharp.py` (`LEGACY`, `legacy`) |
