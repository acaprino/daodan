# Data model: a run and its artifacts

[← Modules](modules.md) · [L2 · Concepts 5 of 5](../README.md#l2--concepts) · [Architecture →](../architecture/README.md)

One analysis of a project is a **run**. In its folder, Daodan keeps a **snapshot** of what it read and the
records it derived from that snapshot. Reading those records together gives you the map.

Suppose you want to check why the [example shop](../overview/what-is-daodan.md) connects a request to
`create_order`. Start with the result and work back to the source.

1. In `flow-links.json`, find the link for `POST /orders` or the gap explaining why it is missing.
2. In `entry-points.json`, find the server route and its handler.
3. In `manifest.sqlite`, look up the function and its location in the source.

The diagram follows the records in the order Daodan writes them. [How Daodan works](../overview/how-daodan-works.md)
follows the same example through the analysis. The [architecture](../architecture/README.md) and
[pipeline contract](../specs/pipeline-contract.md) identify who writes and reads each record.

## The chain

```text
project files
   │  1 list_files ─ 2 read_code
   ▼
snapshot/manifest.sqlite ── file inventory, then every file as read (symbols, references, imports)
   │
   ├─ 3 recognize_stack ──► stack.json
   ├─ 4 find_modules ─────► premap.json, modules.json (+ modules.md) ─► technologies.json ─► runnable-box.json,
   │                         compose-services-box.json ─► ui.json
   ├─ 5 link_calls ───────► engine-edges.sqlite (+ engine-report.json, engine-pass.log)
   ├─ 6 find_entry_points ► entry-points.json
   ├─ 7 run_and_observe ──► commands-box.json, observed edges in engine-edges.sqlite, observed-controls.json
   ├─ 8 assemble_graph ───► module edges in modules.json, flow-links.json, the verdict in engine-report.json
   └─ 9 check_dependencies ► security.json (separate from the graph)
                                   │
                                   ▼
                    the graph (no file of its own: the records above, read together)
                                   │  visual.build_envelope
                                   ▼
                    daodan/visual@1 envelope (built on request; exported as visual.json)
                                   │  project_rows.from_envelope
                                   ▼
                    project.daodan (the App's project file, one revision per analysis)
```

Every file in the middle block lies in the same folder as `manifest.sqlite`. Each step names what it reads and
writes (`INPUTS`, `OUTPUTS` in `daodan/core/pipeline/__init__.py`), and a step reads only the records of the
steps before it.

Three links of the chain are not files of their own:

- The **inventory** is a set of tables of `manifest.sqlite`, not a separate file.
- The **graph** has no file: it is the module graph, the edge store and the links read together.
- The **envelope** is built from the run each time it is asked (`visual.build_envelope`); only an export writes it,
  as `visual.json`.

The commands of step 7 are in `commands-box.json`; no file is named `commands.json`.

## The layout on disk

A **store** is the folder that holds runs. Inside it:

```text
<store>/
  runs.json                 the registry: active runs and the latest published one
  cards.sqlite              the semantic cards of the project, shared by its runs
  live-pulse.jsonl          one line per refresh or service event, for listeners
  views/<run>/<digest>/visual.json   exported envelopes
  runs/<run-id>/
    state.json              the run's identity: target, flags, status, the snapshot it binds
    mcp-events.json         the events of the run as the service records them
    snapshot/
      manifest.sqlite       the snapshot
      ...                   every derived record listed below
```

## The artifacts

All paths are relative to `runs/<run-id>/snapshot/` unless they start with another folder.

| Artifact | Format | Written by | Read by | What it holds |
|---|---|---|---|---|
| File inventory | Tables of `manifest.sqlite` | Step 1 `list_files` (`file_inventory.write`) | Step 2; steps 3 and 4, which need nothing else of the snapshot; step 6 | One row per file of the perimeter: size, time, hash of the bytes, language. The header names the files left out and why. It is staged in a temporary file and removed once step 2 has published the snapshot |
| `manifest.sqlite` | SQLite (`manifest.json` when the run asks for the JSON format) | Step 2 `read_code` (`snapshot.write_reading`) | Every later step and every query | The snapshot: the inventory plus, per file, its outline, declarations, references and imports as the parser read them |
| `retrieval.sqlite` | SQLite | `retrieval.ensure_index`, after the snapshot is written | Code search | The lexical index of the snapshot |
| `stack.json` | JSON `daodan/stack/v3` | Step 3 `recognize_stack` (`stack_recognition.ensure`) | Steps 4 and 6, `technologies` | The frameworks, libraries, tools and services the pinned stack-analyser found, each with its signs, the build tools that choose the pre-map's sources, and the exact releases that the [lockfiles](../architecture/steps/03-recognize-stack.md#lockfiles) record |
| `premap.json` | JSON `daodan/premap/v1` | [Step 4 `find_modules`](../architecture/steps/04-find-modules.md#pre-map-ownership-and-recovery) (`FindModules.ensure_premap`) | Steps 4 to 9, the static links | The pre-map holds build units, toolchains, packages, the releases of the lockfiles, declared services and commands, and the gaps, each fact with the sources that state it |
| `modules.json`, `modules.md` | JSON `daodan/module-graph/v1`, and its Markdown view | Step 4 derives the structure from the pre-map (`modules.ensure_structure`). Steps 7 and 8 fill missing `imports` and `calls` edges (`modules.ensure_graph`). | Steps 7 and 8, the links, the envelope, the MCP module queries | The module graph: modules with provenance and status, their files, and the edges between them. See [Modules](modules.md) |
| `proposals.json` | JSON `daodan/module-proposals/v1` | The module tool, from a model's answer | `modules` | The ledger of proposed modules, verified against the snapshot when the graph is derived |
| `technologies.json` | JSON `daodan/technologies/v1` | Step 4 (`technologies.ensure`) | Step 7, the links, the envelope | The technologies of the project and, per module, the frameworks, libraries, services and tools its files declare |
| `ui.json` | JSON | Step 4 (`ui_context.ensure`) | The plan, step 7, the envelope | The interfaces of the project: per target its folder, surface, kind and technology. A stub with the gap `ui_model_unavailable` when no model is configured. `inputs_digest` covers the project and the engine that answered |
| `engine-edges.sqlite` | SQLite, schema 5 | Step 5 `link_calls`, one analyzer per language (`resolve_edges.run_pass`); step 7 adds observed ends | Every reader of calls, through `edge_view` | Per reference, the declaration it reaches, with a verdict and a confidence (`confirmed`, `uncertain`, `observed`), and the holes: references no analyzer resolved |
| `engine-report.json`, `engine-pass.log` | JSON, text | The pass of step 5; the pipeline adds the verdict of step 8 | `engine_pass`, the App's status | The state of the pass per language, and the assembly's verdict (`ready`, `partial`, `failed`) with its gaps |
| `entry-points.json` | JSON `daodan/entry-points/v1` | Step 6 `find_entry_points` (`entry_points.ensure`) | The links, the envelope, the App's entry list | Where flows start: the routes and pages the frameworks' own tools report, bound to functions of the snapshot |
| `security.json` | JSON `daodan/security/v1` | Step 9 replaces it atomically | The person reviewing the [dependency check](../architecture/steps/09-check-dependencies.md) | Exact matches, unresolved requests, registry tags, release notices, catalog status and coverage gaps |
| `commands-box.json` | JSON box | Step 7, before it runs anything (the delegated task `commands`) | Step 7, the plan | The start and test commands the task checked or proposed; a stub when no engine is set |
| `runnable-box.json` | JSON box | Step 4 (the delegated task `runnable`) | Step 7, the envelope | Per module, its category, kind, surfaces and whether it runs |
| `compose-services-box.json` | JSON box | Step 4 (the delegated task `compose_services`) | The envelope | Per Compose service, whether it starts something of the project, and which module |
| `observed-controls.json` | JSON | Step 7, when it explores an app in a browser (`observed_entries.write`) | The links, the envelope | Per explored app, the pages opened and the controls pressed |
| `model-calls.jsonl` | JSON lines | Every structured model call (`delegated_tasks.turn`) | Nothing yet; it is there to read what a run cost | One line per Mukade process: task, attempt, how it ended, elapsed time, and the tokens and cost the reply gave. No text of the project or of the model |
| `pipeline-events.jsonl` | JSON lines | The event bus of the pipeline (`pipeline.events`) | The App's and the explorer's live view, `pipeline.runtime` | The journal: one line per event (`step.started`, `step.finished`, `step.skipped`, `gap`, `graph.ready`, ...) |
| `flow-rules.json` | JSON `daodan/flow-rules/v1` | The flows tool, with supplied rules (`rules`); steps 6 and 8 with an AI profile (`model_rules`, `inputs_digest`) | `flows`, step 8, the envelope | The project's link rules. See [Flows and links](flows-and-links.md#supplied-rules-and-rules-the-analysis-asked-for) |
| `flow-links.json` | JSON; the links are `daodan/flow-links/v4` | `flows.cached_links`, first called by step 8 | Step 8, the envelope, the flow queries | A cache of the links: entries, edges between symbols, stores, routes, gaps and the calls left open, with the key of the inputs they were computed from |
| `entry-candidates.json` | JSON | `entries.cached_syntax` | The flows tool | A cache of the places where a flow may start, as read from the syntax trees |
| `system-map.json` | JSON `daodan/system-map/v1` | The system map tool, from a model's answer | The MCP flow queries | The system map a model proposed and Daodan verified |
| `visual.json` | JSON `daodan/visual@1` | `visual.export`, in `<store>/views/<run>/<digest>/` | `visual.py serve` | One exported envelope. See [the envelope's fields](../specs/visual-envelope.md) |
| `project.daodan` | SQLite, format version 4 | The App, after the pass ends (`project_file.analyse`) | The App | The project file: the map as versioned objects, manual edits, network answers and commands. See [the project file format](../specs/project-file.md) |

A **box** is the record of a task delegated to a model; a **gap** is a recorded absence with its cause. Both words
are in the [glossary](glossary.md), and gaps have their own page: [Gaps](gaps.md).

## Where a run folder lives

The same layout is used by every surface; only the place of the store changes.

- **App.** The App clones a repository under its work folder (by default `~/.daodan/app`, or `--work DIR`) at
  `repositories/<owner>/<name>/<commit>/source`. The store is beside the checkout, in
  `repositories/<owner>/<name>/<commit>/.daodan/map`, so nothing is written inside the project. The run is named
  `app-<first 12 characters of the commit>`. The project file is one level up,
  `repositories/<owner>/<name>/project.daodan`, one for all commits.
- **MCP.** The server is bound to one project folder. Its store is `<project>/.daodan/map`, or a custom store: a
  project-relative path that starts with a dot folder and carries the marker `.daodan-map-store.json`. Daodan writes
  a `.gitignore` in the store, and refuses a store that the project's repository tracks.
- **Command line.** `daodan snapshot write PROJECT --out FILE` writes the snapshot at `FILE`, the path of the
  manifest itself and not of a folder, and every derived record beside it. There is no `state.json` and no registry;
  a card store, if any, is `cards.sqlite` in the same folder.

The surfaces are described in [Surfaces](../overview/surfaces.md).

## Working run and published run

A store keeps one **published run**: the latest run whose delivery passed its checks. `runs.json` names it in
`latest_completed`, and its `state.json` has the status `complete`.

The **working run** is the run named `working`. It follows the published run as the source changes: a refresh
compares the files with the snapshot, reads again only what changed (everything, when more than 40% of the files
changed), rebuilds the index, runs steps 3, 4, 6 and 9 and starts the engine pass. It writes how it went in
`runs/working/refresh.json`.

Queries on these two runs are gated. A query answers from the published or the working run only when the files on
disk still match the snapshot, and from the working run only when its last refresh ended `fresh`. Otherwise the
answer is `needs_refresh`, with the command to run. Any other run is a fixed picture and is never gated.

## Freshness and reuse

A derived record is never trusted for being there. Each one stores a digest of what it was derived from, and its
owner compares that digest with the current inputs before the record is used:

- `stack.json`, `premap.json`, `entry-points.json` and the structure of `modules.json` bind to the **inventory
  digest**: the paths, the hashes and the languages of the files. They stay fresh when a file is parsed differently
  but its bytes are the same.
- The `imports` and `calls` edges of `modules.json` and `engine-edges.sqlite` bind to the **logical digest**, which
  covers everything the snapshot holds of each file.
- `flow-links.json` binds to a key of its inputs: the link rules, the versions of the analyzers, and a stamp of the
  files it reads (the snapshot, the edge store, the module graph and its ledger, the pre-map, the entry points, the
  technologies, the observed controls).

When the pipeline runs, steps 3, 4 and 6 ask their records whether they are fresh; a fresh step is not run and the
journal says `step.skipped`. Steps 5 and 7 skip one analyzer at a time. Steps 8 and 9 always run when selected. The live views keep a
stamp of the files an envelope was built from and build it again only when one of them changes.

Reuse also works inside the snapshot: a new snapshot may be written from a previous one, and a file whose bytes are
unchanged keeps its reading.

## The snapshot is the identity

Everything binds to the snapshot, not to the project folder as it is at the moment of a query.

- A run names its snapshot in `state.json` (`snapshot.path`, `snapshot.format`); a run with no snapshot, or with two,
  is refused.
- Every derived record lies beside the snapshot and stores the digest of the snapshot it was derived from. Writing a
  new snapshot at the same path makes all of them stale at once, and stops an engine pass still running on the old one.
- The envelope's `meta` carries the snapshot's logical digest (`snapshot_digest`), the module graph's
  (`modules_digest`) and the card store's (`cards_digest`). The App records the same three in the analysis of each
  revision of the project file, so a revision says exactly which snapshot it describes.
- Observed controls are kept with the digest of the snapshot they were observed on, and count only for that snapshot.

The reason for one published snapshot per reading is in the ADR
[Publish the snapshot once, after two staged writes](../adr/2026-12-11-publish-the-snapshot-once-after-two-staged-writes.md);
the reason for the project file is in
[Keep each repository's map and history in one SQLite `.daodan` file](../adr/2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md).

---

[Reading guide](../README.md#l2--concepts) · [Which part of the analysis owns each fact? →](../architecture/README.md)
