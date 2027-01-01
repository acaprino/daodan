# Cross-cutting · AI touchpoints

[← Services](../README.md#services) · [L3 · Inspect the results](../../README.md#shared-services) · [Review →](review.md)

> **Contract:** [Pipeline contract](../../specs/pipeline-contract.md) ·
> **Decisions:** [every model through Mukade, harnesses through Vago](../../adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md),
> [configured AI profiles across non-mechanical steps](../../adr/2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md),
> [code gathers, the model judges, a person confirms](../../adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md),
> [no edge from a model](../../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md) ·
> **Related:** [Secrets and masking](secrets-and-masking.md) · [`daodan.core.delegated_tasks`](../../../daodan/core/delegated_tasks/README.md) ·
> [`daodan.ui`](../../../daodan/ui/README.md) · [Glossary](../../concepts/glossary.md)

## Responsibility

This page is the single inventory of every place where a model is called or where a model's output enters the map.
Use the [task protocol](ai-task-protocol.md) to decide when to ask, define the exchange and check the reply.
A **model** here is a language model (remote or local), the local embedding model, or an AI assistant that reaches
Daodan over MCP or a plugin. Parsers, compilers, build tools and call-resolution analyzers are not models; "build
model" and "evidence model" are data models.

It also owns the engine adapters: the one code path through which Daodan itself calls a language model.

## Contract

- **Profile required before an analysis.** With no profile or engine configured, Daodan sends no text to any model, and
  the App prompts the person to configure an AI profile on first use and lets them choose which profile runs before
  every analysis (`App.select`, `App.retry`). `OPENAI_API_KEY` alone selects no engine (`engines.setting`: `engine`
  stays `None`).
- **One transport.** Every language-model call of Daodan's own code runs through the Mukade command line
  (`engines.MukadeRemote`, `engines.MukadeHarness`, `daodan/ui/remote_model.py`). Only `app.py`, `ui_context.py`,
  `graph_consolidation.py` and `delegated_tasks/__init__.py` import `engines` or `llm_orchestrator`.
  `dynamic/ui_session.py` takes an engine from its caller and imports `llm_orchestrator` to mask; only
  `benchmarks/ui-vision` and tests call it.
- **Masked input.** A private environment file can supply a path and key names to a model. Its assignments
  stay hidden even when a command can read them in Kiri. Only checked examples can supply text. If
  the secret check cannot read a guarded prompt or MCP result, Daodan withholds it. See
  [the secret check boundary](secrets-and-masking.md#secret-check-boundary) for the exceptions.
- **Checked output.** A model's answer is validated before it is stored: a JSON Schema, then a check against the
  project. What fails is dropped with a gap.
- **Proposals only.** A command from a model is `proposto` (proposed): `dynamic.preselected` never picks it, and it
  runs only when a person does. A module proposal stays `proposed` and `inferred`.
- **Attribution.** The [project file](../../specs/project-file.md#technical_records) versions the system map,
  flow cards and Meta-Code cards. It records the tool that wrote the payload, manual edits and confirmations.
  A model name is available only when the producer supplied it. The account that started an analysis is
  recorded separately. Names arriving in a file are unverified.
- **Limits.** One task lasts at most `engines.SECONDS = 900` s; `remote` makes at most `engines.TURNS = 24` tool
  rounds; an engine probe lasts 120 s.

### Contract departures

Where the code departs from the [pipeline contract](../../specs/pipeline-contract.md), the concept pages or an ADR:

- **Route union.** The contract takes [connection points](../../concepts/flows-and-links.md) from tools alone, and the
  module docstring of `daodan/core/pipeline/__init__.py` says the routes are counted "with no rule of the model";
  the code does [otherwise](#recorded-link-rules-in-the-route-union).
- **Scope of the `commands` task.** `commands.ASKED` covers starts, tests and installations. The model can validate
  CI prerequisites and propose missing packages and their installer. `_module` gives no module edges. The
  file-pick call runs only when a unit's files exceed `READ = 24_000` bytes, the index's sizes.
- **Observation over MCP.** Omitting `run_commands` uses the saved choices or the preselection. Passing
  `preselected` overrides the selection for the pass. Passing `none` skips tests and apps for the pass.
  [Command discovery and build tools](../../overview/safety-model.md#what-runs-by-default) can still run.
- **Engine inside a step.** `ui_context.ensure` (`_runtime_engine`) and the questions of `FindModules.TASKS`
  (`delegated_tasks.ensure`), called by `find_modules`, resolve their own engine.
- **Silent empty answer.** A UI model answer with no valid target and no `ui_model_error` gap is stored as `ran` with
  no targets (`daodan.ui.detect`).

## Mechanics

### Engine adapters

`daodan/core/engines.py` gives one call: `engine.run(task, say, cancelled)` returns `{state, text, session, cause}`,
`state` one of `done`, `failed`, `cancelled`, with `truncated`, `timeout` or `unreachable` where they apply and
`attempts`: for each Mukade process its elapsed `ms`, the usage its reply gives and why it was tried again. `task` holds `prompt` and optionally `system`, `tools`, `mcp`, `cwd`,
`schema`, `schema_name`. `engines.configured` builds the engine of a setting and refuses a setting that names none.

- **Role boundary.** A *harness* is a local coding-agent command line (`MUKADE_HARNESSES`: `claude_code`, `codex`,
  `opencode`, `pi`, `hermes`, `deepseek_harness`, `antigravity`). Vago lists the harness installations of the machine
  (`vago list --json`, schema `vago.installations/1`); Daodan calls no other Vago command. Mukade lists models
  (`mukade models --json`) and runs every prompt (`mukade ask --json`, schema `mukade.ask/1`). Daodan masks the text,
  builds the command line, offers its own MCP server and keeps the setting and the key.
- **Binary resolution** (`tool_executable`). In order: an absolute `DAODAN_VAGO` or `DAODAN_MUKADE` (a relative value
  resolves nothing); an absolute `DAODAN_TOOLS_DIR`; `<python folder>/../tools` when Python runs isolated (`-I`); the
  absolute entries of `PATH`. The working folder is never searched. A missing binary is a failure
  (`mukade is not installed`), with no fallback.
- **Process.** The prompt goes to Mukade on standard input and the answer is read whole at the end
  (`_run_tool_json`). Each process starts in an empty temporary folder, with temporary `MUKADE_DATA_DIR` and
  `MUKADE_INTENT_DIR` unless both are absolute already. A timeout or a cancellation ends the process tree
  (`_stop_process`).
- **`remote`** (`MukadeRemote`, `DECODES = True`). An HTTP endpoint given as `base_url`, `protocol` (`openai-chat`,
  `openai-responses`, `anthropic`) and `model`, or a named Mukade endpoint profile (`endpoint`), which excludes
  `base_url` and a key. It runs `mukade ask remote - --json --ephemeral --timeout`, with `--no-tools` when the task has
  no MCP server, `--schema` for a task's JSON Schema and `--mcp <file> --max-tool-rounds` for an MCP server. The key
  is set only in the child's environment (`DAODAN_MUKADE_API_KEY`) and named with `--key-env`. `base_url` may be any
  `http(s)` host, local ones included (`network_guard.validate_url`): model endpoints are outside the container's
  egress proxy. A task with no MCP server is retried once after a timeout when it sets `retry_on_timeout` or
  `retry_on_transient`, and with the second also after a transport error or HTTP 408, 409, 429 or 5xx
  (`_remote_retry_cause`); a second failure of that kind marks the outcome `unreachable`. Every structured call sets
  `retry_on_transient` (`delegated_tasks.turn`).
- **Harness** (`MukadeHarness`, `DECODES = False`). It runs `mukade ask <harness> - --json --timeout --cwd <folder>`,
  with `--ephemeral` for `claude_code`, `codex`, `opencode` and `pi`, and optional `--model`, `--provider`, `--effort`,
  `--root` and the harness's executable flag (`MUKADE_EXE_FLAGS`). `--cwd` is the task's `cwd`, else a temporary
  folder, never the project. Before a task, Daodan reads what `--no-tools` takes away from the harness
  (`engines.no_tools`, once per binary and harness). Only a [selected Codex](../../adr/2026-12-14-run-a-selected-codex-in-a-read-only-sandbox.md)
  can run with partial isolation. An unknown or unsupported capability stops the call. Without MCP the harness
  gets `--no-tools`. With MCP, `claude_code` gets a strict MCP configuration and no native tools. Codex ignores
  the user's config and runs read-only with the shell disabled. Both receive the task's allowed tool names.
  Other harnesses cannot use Daodan's MCP adapter. A harness reads the answer's schema in its instruction
  (`delegated_tasks.instruction`).
- **Tool allowlist.** Daodan's MCP server is started with `-I` (or `-P` when the App is not isolated) and
  `--allow-tools` naming only the task's tools (`_allowed`, `_mcp_entry`); the server registers no other tool
  (`mcp_server.create_server`). `remote` refuses a tool list for a server that is not Daodan's.
- **Settings and named profiles.** A setting is `{engine, endpoint, base_url, model, protocol, effort, harness_exe,
  harness_root, harness_target, api_key}`. `settings.sqlite` holds named profiles in `profiles` (`id`, `label`,
  `active`, setting fields) while keeping `setting` synchronized for `default`; remote API keys live in the system
  keyring under `daodan`/`openai-api-key` (`default`) or `daodan`/`openai-api-key:<profile_id>`. `engines.catalog_profiles`
  merges saved profiles, Mukade `endpoints.json` profiles (`endpoint:<name>`) and selectable Vago local harnesses
  (`harness:<name>`). CLI and MCP runs select any cataloged profile via `DAODAN_PROFILE` or `--profile`
  (`engines.resolve_profile`, `delegated_tasks.raw_setting`, `mcp_server._mcp_task_environment`,
  `resolve_edges.main`). `engines.described` reports `profiles`, `active_profile` and each key only as `set` or
  `missing`. `App.configure` creates, renames, selects or deletes profiles and forgets a profile's stored key when the
  origin of its `base_url` changes.

  **Example.** A person has Codex installed locally and two OpenAI-compatible profiles saved in Daodan (`openai-fast`
  and `openai-deep`). Before starting an analysis of the shop repository, Daodan shows the profile selector with those
  three choices and runs every non-mechanical touchpoint of the pass on the chosen profile. On a fresh machine with no
  profile, the Start button opens the profile setup screen first.
- **Engine screen of the App** (`viewer/app/engine-form.tsx`, `engine.ts`). `GET /api/app/engine/harnesses` returns
  Vago's installations, cached until `?refresh=1`; one is `selectable` when it is not bundled, has an executable, has
  status `ok`, `shadowed` or `running`, and is a harness Mukade runs. `POST /api/app/engine/models` lists Mukade's
  models for the draft setting, `POST /api/app/engine` saves it, and `POST /api/app/probe` tries it without keeping it:
  `engines.probe` asks for a random word with `--no-tools` and reports `tools: false` for a harness other than
  `claude_code` and `codex`.
- **Desktop packaging.** The release workflow runs `.github/scripts/bundle-tools.mjs`. It takes the release of
  `acaprino/mukade` tagged `MUKADE_TAG` (a pre-release or a draft stops the build), downloads its `*-windows-x64.zip`
  asset once, compares its SHA-256 with the digest GitHub gives, copies `mukade.exe`, `mukade-chat.exe` (which runs
  `ask remote` and `models remote` for `mukade`), `vago.exe` and their licences into `tools/`, refuses `vago-ui.exe`
  and `mukade-ui.exe`, runs each copy's `--identity` against the tag, and writes `tools/PROVENANCE.json`. `tests/test_daodan_desktop.py` checks the folder against that file. The window
  (`apps/desktop/src-tauri/src/life.rs`) starts the server with `DAODAN_TOOLS_DIR`, `MUKADE_DATA_DIR` and
  `MUKADE_INTENT_DIR` set.

### Inventory

For each touchpoint: where it is, what goes in, what comes out, how it is checked, and what happens with no engine.

| Touchpoint | Where | Goes in | Comes out | Checked by | With no engine |
|---|---|---|---|---|---|
| Registry records written by a model | shipped `daodan/data/registry-additions.json`, records `by: model` | nothing of the project | `type`, `name`, `kind`, `site` of registry entries (`registry_build.apply_additions`) | `registry_build.check` (shape only) | always present: shipped data |
| Engine probe | `App.probe` → `engines.probe` | a fixed sentence with a random word, nothing of the project | `{engine, reachable, tools, detail}`, not kept | the word is in the answer | refused: no engine to try |
| Address review | Step 6 on a full scan, with a configured engine | Masked, numbered use and evidence lines per site, with separate caller groups | `address-judgements.json` with accepted fields and citations |
| Host review | On request only: `daodan delegate hosts` | masked, numbered catalogue sites from the verified scan | `hosts-box.json`, which no view reads | schema and in-batch site citations, no free text or new signs | stub, no calls |
| Stack review | On request only: `daodan delegate stack_review` (`CALLS = 64`, guidance on) | masked, numbered questions and sites of one module from the verified Step 4 records | `stack-review-box.json`, which no view reads | schema, then `stack_review.check`: the question's own citations and the sites each decision needs | stub, no calls |
| [UI detection](#ui-detection-model) | `find_modules` → `ui_context.ensure`; standalone `daodan ui detect` | masked packet of at most 20,000 characters | `ui.json`: targets and proposed starts | `--schema`, `daodan/ui/validate.py` | stub record, gap `ui_model_unavailable` |
| `runnable` task | `find_modules` → `runnable.ensure` (reused by `module_commands.ensure`), `daodan delegate runnable` | masked module rows | `runnable-box.json`: module category, kind, surfaces, `runnable` and description overlaid on `runtime_stack`, MCP, pre-map view and `visual.build_envelope` | schema, then `runnable.check` | stub record, `box_engine_unavailable` |
| `compose_services` task | `find_modules` → `compose_services.ensure`, `daodan delegate compose_services` | masked list of the modules and the Compose services, with the repository's name at its origin, or its folder's name where it has none | `compose-services-box.json`: the module each service starts, which `visual.build_envelope` draws as `on` | schema, then `compose_services.check` | stub record, `box_engine_unavailable`. With an engine and no Compose service, no call |
| Module proposals | MCP `codebase_map_modules(proposals=…)` → `modules.propose` | what the assistant read over MCP (masked) | `proposals.json` (`daodan/module-proposals/v1`) | `module_records.validate_modules` | nothing is proposed |
| [Command discovery](#command-discovery-task) | `run_and_observe` → `RunAndObserve.discover_commands` when `variant: "commands"`; `daodan delegate commands` | masked unit headers and files | `commands-box.json` | schema, then `commands.check` | stub record, gap `box_engine_unavailable` |
| [Module planner](#module-planner-variant) | `run_and_observe` → `RunAndObserve.discover_commands` by default whenever an engine is configured, and post-Kiri `module_commands.revise` on failed modules | masked evidence of one module (`FILES:` operational index included), Daodan's base plan, registered guidance, masked Kiri failure report | the planner record: a plan per module | schema, then `module_commands.check` | not selected: the setting names no engine |
| Command set by an assistant | MCP `codebase_map_set_command` → `commands.set(…, "assistant")` | nothing sent by Daodan | a `proposto` command | `commands.entry` | tool stays available |
| Preselection asked by an assistant | MCP `codebase_map_create_run`, `codebase_map_index` with `run_commands='preselected'` | nothing | the preselected commands run in the container | `dynamic.preselected` skips `proposto` | not applicable: without the argument the pass uses the saved choices or the preselection |
| [Entry-shape classification](#link-rules-and-entry-shapes) | `find_entry_points` → `graph_consolidation.classify_entry_shapes`, `App.map`, or MCP `codebase_map_flows(shape_answers=…)` | masked closed question | `ingresso` rules with `source: modello` in `flow-rules.json` | `flow_questions.answered`, `validate_rules` | `stub`; nothing written |
| [Link rules](#link-rules-and-entry-shapes) | `assemble_graph` → `graph_consolidation.consolidate_links` (before `AssembleGraph.routes`), `App.link`, or MCP `codebase_map_flows(rules=…)` | masked system brief, route gaps and up to 4 requested files (or MCP tools in `App.link`) | `flow-rules.json` | `flows.validate_rules`, `flows.cached_links` | `stub` / `no_engine`; nothing written |
| [Recorded rules in the route union](#recorded-link-rules-in-the-route-union) | `assemble_graph` → `AssembleGraph.routes` | no model runs inside `routes` | route counts, gap `routes-not-joined` | `flows.load_rules` | applies when `flow-rules.json` exists |
| Event-path decisions | `assemble_graph` → `graph_consolidation.consolidate_system_map`, `App.map`, or MCP `codebase_map_flows(trace_decision=…)` → `flow_paths.record` | masked numbered steps | flows in `system-map.json`, dispositions in `entry-reviews.sqlite` | `flow_paths._chain`, `_correct` | `stub`; not asked |
| System map | `assemble_graph` → `graph_consolidation.consolidate_system_map`, `App.map`, or MCP `codebase_map_flows(map=…)` → `system_map` | masked brief (`system_brief.py`) | `system-map.json` (`daodan/system-map/v1`) | `system_map.validate`; refused records are dropped | `stub` / `no_engine`; nothing written |
| Flow cards | `assemble_graph` → `graph_consolidation.consolidate_cards`, or MCP `codebase_map_flows(card=…)` | masked traced flows and step `path:line` sites | `flow-cards.json` (`daodan/flow-cards/v1`) | `flows.check_card`: every non-empty line cites an exact step site | `stub`; nothing written |
| Meta-Code cards | `assemble_graph` → `graph_consolidation.consolidate_cards`, or `daodan snapshot meta-upsert` | masked symbol source excerpts from snapshot | rows of `cards.sqlite` bound to snapshot digests | `card_store.validate_card` (8 KiB a card) | `stub`; nothing written |
| [Embedding ranking](#embedding-ranking) | `retrieval.search` with an embedding result | query and documents, unmasked, local | dense ranks fused with BM25 | pinned model digests | lexical ranking only |
| Free question in the App | `App.ask` | masked question, masked tool results | answer text in memory | none: it is not a fact | refused before anything starts |
| MCP read tools | `daodan mcp`, `daodan://project/live` | nothing sent by Daodan | masked project text | `mcp_server._invoke` | not applicable: the client's model |
| `codebase-map` analysis run | plugin skill and sub-agents | files the host assistant reads itself | phase documents under the run folder | delivery checks of `snapshot.py`; never the graph | not applicable |
| Explorer requests and findings | map page, MCP `codebase_map_ui_requests`, `codebase_map_ui_done` | the person's request (at most 200 open) | findings shown in the page, no graph write | closed kinds and scopes, link check on result paths | not applicable |
| <a id="senior-review-plugin"></a>`senior-review` | plugin skills with `review_guard`, `review_experience`, `review_roster`, `composition` | files the host assistant reads, flagged ones blocked | ledger rows, roster, `COVERAGE.json`, report | see [Review](review.md) | not applicable |

Steps [01 · `list_files`](../steps/01-list-files.md), [02 · `read_code`](../steps/02-read-code.md),
[03 · `recognize_stack`](../steps/03-recognize-stack.md), [05 · `link_calls`](../steps/05-link-calls.md)
and [09 · `check_dependencies`](../steps/09-check-dependencies.md) call no model. Step 3 reads the shipped registry and
Step 9 compares recorded versions against the verified local advisory catalog. `secret_mask` is rule-based.
`comment_rewriter.py`, `rewrite_comments.py`, `doc_review.py`, `semantic_map.py` and the `review_*.py` modules import
no engine: the assistant that drives them is the model.

### UI detection model

`ui_context.ensure` builds a context packet from the snapshot and runs `daodan.ui.detect`. The engine is the
first one set, in this order (`_engine_choice`): `DAODAN_UI_ENGINE` (any engine setting as JSON),
`DAODAN_UI_MODEL_URL` (a loopback OpenAI-compatible server), a managed `llama-server` with a GGUF file the person
supplies (`ui_runtime.py`, llama.cpp release `b12924`, verified by SHA-256), then the general `DAODAN_PROFILE` or
`DAODAN_ENGINE`. With none, the record is a stub
([decision](../../adr/2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)).

**When the answer is asked again.** `ui.json` is reused while its `inputs_digest` matches. The digest covers the files
of the project, the module graph, the stack and technology records, and the engine (`_engine_identity`):

- a setting without its `api_key`, or an address and its model, both without the user, password and query of a URL;
- for a GGUF file, its declared SHA-256 or its path, size and date. Nothing is started to read them.

So a new key for the same engine asks nothing, and no secret enters the record or the digest. With AI off the record
becomes a stub. A fast scan asks nothing and keeps an answer that is still valid for the configured engine.

**Example.** The shop was analyzed with a small local model, which found the storefront and missed the admin panel.
You point `DAODAN_UI_MODEL_URL` at a larger one and analyze again, with no change to the code. Daodan asks the new
model, and the panel can appear. A third analysis with the same model reuses that answer.

**Limit.** The key holds what the setting says. When a remote endpoint starts to serve another model under the same
name, nothing changes in the setting and the old answer is reused.

- **In:** `compact_prompt(packet)`, masked by `llm_orchestrator.mask_prompt`; the task carries no tools.
- **Out:** `ui.json` with `state` `ran` or `stub`. A target that ran gives proposed starts (`by: assistant`,
  `proposto`, `proposed_by: daodan.ui`; `ui_context.proposed_starts`) and the nodes described
  [below](#where-model-output-decides-an-edge).
- **Standalone:** `daodan ui detect` calls `RemoteModel`, which runs `mukade ask remote --schema --no-tools`
  itself and refuses a non-loopback endpoint unless `allow_remote`. Its prompt goes through the check `daodan ui`
  gives it (`llm_orchestrator.mask_prompt`, as above); `daodan.ui` alone has none and sends nothing, with the gap
  `ui_model_error` (`RemoteModel.prompt`).

### Command discovery task

`RunAndObserve.run` calls `discover_commands` (`script_discovery.assist`) before `dynamic.run` on every pass; a
fresh record is reused without a call; with no engine and no setting the stub is kept and the snapshot is not read.
The [`commands` task](../../../daodan/core/delegated_tasks/README.md#the-commands-task) documents the record version,
input, calls, output and checks. See [`commands.py`](../../../daodan/core/delegated_tasks/commands.py) for its implementation.

- **In:** one unit at a time, four side by side, each call at most 24,000 characters of the unit's header and
  numbered file text, masked by `delegated_tasks._masked`.
- **Out:** `commands-box.json` (`daodan/box/v1`), `state` `ran`, `stub` or `failed`.
- **Checked:** `delegated_tasks.well_formed` (JSON Schema, item by item), then `commands.check` against the project.
- **Enters the plan** through `commands.merged`: `by: assistant`, grade `proposto`,
  `proposed_by: daodan.box.commands`.

The `runnable` task (`runnable.py`, `VERSION = 10`) classifies each module (`category`, `kind`, `surfaces`,
`runnable`, `description`). Step 4 asks it (`FindModules.run`), and so do the command line
(`daodan delegate runnable <manifest>`) and the [module planner](#module-planner-variant) when the `commands` setting
selects it (`module_commands.ensure`): all call `runnable.ensure`. `visual.py` overlays a record that ran and reports an
unreadable or incompatible file as a gap.

The `compose_services` task (`compose_services.py`, `VERSION = 1`) says which module of the project each Compose service
starts, or that the service is somebody else's product. Step 4 asks it after `runnable`, once for the whole project.
[Its contract and examples](../steps/04-find-modules.md#which-module-each-compose-service-starts-compose_services) are in
the step's page.

### Module planner variant

[`module_commands.py`](../../../daodan/core/delegated_tasks/module_commands.py) (`VERSION = 16`) is the default per-module implementation of command discovery whenever an engine is configured (via the App's `settings.sqlite`, `DAODAN_ENGINE`, `DAODAN_TASK` or `DAODAN_TASK_COMMANDS`). It is not in
`delegated_tasks.TASKS`: the catalog lists it under `tasks.commands.variants.module_commands`, while legacy `commands.py` (`VERSION = 11`) runs only when no engine is configured (`stub`) or when `variant: "commands"` is explicitly requested.

- **Selected** by default whenever an engine is configured for `commands` and `variant` is not `"commands"` (`module_commands.enabled`).
  `script_discovery.assist` then calls `module_commands.ensure` in place of `commands.ensure`.
- **In:** for each unit `runnable.units` keeps (every module but those whose `runnable: false` comes with a complete
  classification that agrees, [example](../../../daodan/core/delegated_tasks/README.md#the-runnable-task)), and the
  system unit, its masked evidence and Daodan's base plan,
  at most `CALL_CHARS = 60_000` characters a call.
- **Guidance** is registered, reviewed text only. Nothing of the checkout supplies it. `skills` chooses it:

  | `skills` | Added to the call |
  |---|---|
  | `off` | nothing |
  | `repository` | the two [startup adaptations](../../reference/startup-skills.md) in the system prompt ([sources](../../../daodan/core/delegated_tasks/NOTICE.txt)), and diagnosis by phase on a correction |
  | `method` | also the debugging method |
  | `technology` | also the [planner cards](../../reference/planner-cards.md) of the module's technologies, at most 2,000 characters |
  | `both`, the default | method and cards |

- **Out:** a plan per module, each item `proposto`. `script_discovery.proposed` reads it through
  `module_commands.merged` only when it was made on the current base plan.
- **Correction** from Kiri's report (`module_commands.revise`) runs after `app.explore` in Step 7 when a module voice fails without waiting on host approval: the masked failure report goes to `module_commands.revised`, and any updated plan items enter `commands-box.json` and `runs/offered.json` as `proposto` for human confirmation. Multi-round unattended retries remain benchmark-only (`benchmarks/module-runtime`).

### Link rules, system map and documentation cards

During a full pass (`fast_scan=False`) with an active AI profile, `daodan/core/graph_consolidation.py` consolidates
entry shapes, link rules, the system map and documentation cards through closed JSON schemas over secret-masked
snapshot evidence (so every profile—`remote`, `claude_code`, `codex` and `--no-tools` local harnesses—participates
across App, CLI and MCP):

1. **Step 6 (`classify_entry_shapes`)** classifies unknown syntax entry shapes (`flow_questions.page`) into
   `flow-rules.json` (`ingresso` rules with `source: modello`, under `model_rules`).
2. **Step 8 (`consolidate_links`, before `AssembleGraph.routes`)** proposes `flow-rules.json` from the masked system
   brief, route gaps and up to four requested snapshot files, checks them with `flows.validate_rules` and
   `flows.cached_links`, and writes them under `model_rules` with `project_rules: true` before `AssembleGraph.routes`
   computes the route union.
3. **Step 8 (`consolidate_system_map` and `consolidate_cards`, after `AssembleGraph.routes`)** reviews bounded event
   paths (`flow_paths.record`), records `system-map.json` (`system_map.record`), writes line-by-line verified Flow
   Cards (`flow-cards.json`, checked by `flows.check_card`) and upserts Meta-Code symbol cards (`cards.sqlite`, checked
   by `card_store.validate_card` and bound to snapshot digests by `semantic_store.upsert_meta_cards`).

An object the schema leaves open (a rule, a node, a flow) declares `additionalProperties: true`, and Daodan's own validator
checks it. Without it a provider that decodes to the schema lets the model write only `{}`.

**Example.** The model finds that the shop's `api.post` calls a route. With `{"type": "object"}` its rule arrives as `{}` and
adds nothing. With `additionalProperties: true` it arrives whole, and `flows.validate_rules` accepts or refuses it.

What these calls add to the map, and how much of it is false, is in [map-synthesis](../../../benchmarks/map-synthesis/README.md#result).

A call that gives no usable answer leaves a [`box_*` gap](#gaps) that names the request and its cause, as a `gap`
event of the step and in the consolidation's `gaps`. The map and the cards end `failed` when no call was answered,
else `ran` with what the answers gave. The link rules stay open (`project_rules: false`) after any such gap, so the
next analysis asks again, and the rules an earlier pass wrote on the same inputs stay. The verdict on the static graph does not change. A
provider that is down twice stops the other calls of that consolidation, and the next one tries it again.

**Example.** The shop's provider answers HTTP 503 while Daodan writes the cards. Daodan tries once more, then sends no
other card request. The person sees the graph without cards and this gap:
`flow_cards: the provider answered HTTP 503, twice: no further call was sent`.

<a id="when-the-link-rules-are-asked-again"></a>**When the link rules are asked again.** Settled rules are reused while
their `inputs_digest` matches (`_rules_digest`): the files of the project, its technologies and routes, the question
and the engine's setting (`flows`, `DAODAN_PROFILE` or `DAODAN_ENGINE`). At the start of steps 6 and 8
(`_current_rules`):

- on other inputs, the link rules of the model are dropped before the new question. If the call then fails, the links
  of that analysis have none of them;
- with AI off, all of `model_rules` is dropped, shapes included;
- a fast scan drops them in the same way in step 8 and asks nothing;
- [supplied rules](../../concepts/flows-and-links.md#supplied-rules-and-rules-the-analysis-asked-for) always stay.

A static edge or an observation of step 7 that changes with no change of a file or of a route does not ask again.

**Example.** A model wrote that `apiPost` calls a route of the shop. You rename it `sendOrder` and analyze again. The old
rule is dropped and Daodan asks for new ones. If the provider is down, the person sees the checkout without that link
and the gap of the failed call, never a link drawn from the old rule.

**Example.** A payment handler and a retry job both touch the same payment store. Once Daodan verifies the
rules, the map request can show both entries next to that resource. The shared store alone establishes
no call between them.

The two Step 8 requests use [`system_brief.fit`](../../../daodan/core/system_brief.py) to render snapshot
facts before prompt masking. The brief budget is 12,000 characters for link rules and 14,000 for the
map. Daodan rebuilds the latter with the saved rules. The brief includes counts and groups of shared
resources. A particular write still needs its own [path evidence](../../../daodan/core/flow_paths.py).

**Example.** In the shop project, `web/api.ts` wraps `fetch` in `apiPost('/orders')` and `server/http.py` registers
handlers with `@route('POST', '/orders')`. In Step 8, `consolidate_links` reads `web/api.ts`, writes the validated
`rotta` and `offre` rules to `flow-rules.json`, and `AssembleGraph.routes` links the checkout call to `create_order` in
the same pass. `consolidate_cards` then writes the Flow Card for checkout, rejecting any sentence that does not cite an
exact `file:line` step of that flow.

When `App._follow` runs after a fresh pass in the desktop App, it reuses fresh `flow-rules.json`, `system-map.json` and
cards written by Step 8 without repeating model calls, and falls back to `App.link` (MCP tools on `remote`,
`claude_code` and `codex`) and `App.map` (`flow_questions.Review`) whenever rules or map reviews remain open.

**Example.** In a bookmarks project no button can be followed to the database. Daodan still asks the model which parts
make up the system. The person sees a map with the web app and its database, and the cause that no flow is proved.

### Recorded link rules in the route union

`AssembleGraph.routes` loads `flow-rules.json` when the file exists (`flows.load_rules`) and passes its rules to
`flows.cached_links` together with the tool routes. No model runs in the step. The rules change the counts `{offered,
called, linked, observed}`, the gap `routes-not-joined` and `flow-links.json`. An edge of `flow-links.json` that exists
through a rule says `rule: true`; the counts and the gap do not say that rules took part.

### Where model output decides an edge

1. **Link rules.** A model writes `flow-rules.json`; it never writes an edge. `flows.link_facts` applies the rules
   deterministically, gives each resulting edge the origin `dedotto` (deduced) and marks it `rule: true`.
   `visual._link_relations` then emits a route link as `uncertain`, `observed` or `declared` when the edge says so,
   and as `confirmed` otherwise. A link that exists only because of a model-written rule is therefore `confirmed`
   with origin `dedotto` and `generators: ["model"]`: no person confirmed it, and the map says a model's rule gave
   it. A supplied rule can come from a person or from an assistant and the file does not say which, so it counts as a
   model's too.
2. **UI relations.** When `ui.json` has `state: ran`, `visual._ui_nodes` creates, for each target that has a
   surface, a kind and a technology, an `applicazione` node (provenance `ui`, status `inferred`) and a `dispositivo`
   node for its surface, joined by `contains` and `on` relations. When a module owns the target's `root`
   (`_module_for_root`), it also emits `uses` from the application to that module. The target and its root are the
   model's answer: the three relations are `inferred` with `generators: ["model"]`. A folder the browser explored and
   no target names gets its `applicazione` from the run (`generators: ["run"]`), with no device.
3. **Compose services.** For each service of `compose-services-box.json` with a module, `visual.build_envelope` emits `on`
   from that module to the service, `inferred` with `generators: ["model"]`. Its evidence is the service's own line,
   because the Compose file does not name the module.

All follow the
[decision](../../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
that every edge names its generators and is no more certain than the weaker of its two nodes.

### Embedding ranking

`embedding_worker.py` runs EmbeddingGemma 2 (`onnx/model_q4.onnx`, 768 dimensions) on the CPU in a subprocess started
with `-I -B` and `HF_HUB_OFFLINE=1`, 300 s limit; the model, its data and its tokenizer are pinned by SHA-256
([decision](../../adr/2026-10-26-use-embeddinggemma-2-q4-as-the-local-embedder.md)). `retrieval.search` fuses its
ranks with BM25 by reciprocal rank fusion, weights 0.75 and 0.25, `k = 60` (`exact-rrf75-25-k60-v1`). It runs only
when a caller passes an embedding result (`codebase_map_context(embedding_result=…)`,
`daodan snapshot search --embedding-result`); the default is lexical
([decision](../../adr/2026-10-27-search-lexically-by-default-and-keep-embeddings-and-the-static-packet-optional.md)).
No text leaves the machine and no secret check runs.

## Gaps

| Kind | Cause |
|---|---|
| `box_engine_unavailable`, `box_setting_invalid` | no engine is set for a delegated task (the record is a stub); its setting cannot be read |
| `box_prompt_withheld` | The secret check could not read the text; the call is not sent |
| `box_engine_failed` | the engine failed, was cancelled, gave an answer Mukade says is cut (`truncated`: nothing of it is used, even when its first object is whole), or was unreachable twice (no further call of the task, or of the Step 6 or 8 consolidation, is sent) |
| `box_answer_malformed`, `box_item_malformed` | the answer, or one item of it, breaks the schema |
| `box_commands_dropped` | `commands.check` did not find the command in the project |
| `box_places_unchecked`, `box_evidence_partial` | no project was given to check against; Git could not list the files outside the snapshot |
| `box_modules_dropped` | an answer of `runnable` or `compose_services` for something that is not in the list, or a second one for the same thing. For `compose_services` also a module that is not in the list, or one given to somebody else's product |
| `box_module_inconsistent` | a `runnable` answer contradicts the module taxonomy, or says `false` with no classification; the model's words are kept, and its `false` does not take the module out of the plan |
| `box_modules_unanswered` | a unit, a module or a Compose service no call answered; the record is asked again on the next run |
| `ui_model_unavailable`, `ui_runtime_error` | no UI engine is configured; the configured one could not be built |
| `ui_model_error` | the UI model call failed, its answer was cut, or its prompt could not be masked |
| `ui_execution_deferred:<surface>` | a detected surface that the dynamic step does not run |
| `routes-not-joined`, `routes-unavailable` | HTTP calls no single route answers; the links could not be computed |

Kinds are defined in the [gap-kind reference](../../reference/gap-kinds.md).

## Handoffs

- [04 · `find_modules`](../steps/04-find-modules.md) writes `ui.json` and merges module proposals;
  [07 · `run_and_observe`](../steps/07-run-and-observe.md) reads `commands-box.json` and `ui.json` when it plans;
  [08 · `assemble_graph`](../steps/08-assemble-graph.md) reads `flow-rules.json` for the route union.
- [Views and project file](views-and-project-file.md) builds the envelope from `flow-links.json`, `ui.json`,
  `runnable-box.json` and `compose-services-box.json`, and writes `.daodan`.
- [Review](review.md) owns the `senior-review` workflow; [Secrets and masking](secrets-and-masking.md) owns the
  masking of every text named here.
- [Configuration](../../reference/configuration.md) lists the environment variables; [MCP tools](../../reference/mcp-tools.md)
  lists the tools an assistant calls.
