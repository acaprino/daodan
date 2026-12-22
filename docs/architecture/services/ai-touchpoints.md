# Cross-cutting · AI touchpoints

[← Services](../README.md#services) · [L3 · Inspect the results](../../README.md#shared-services) · [Review →](review.md)

> **Contract:** [Pipeline contract](../../specs/pipeline-contract.md) ·
> **Decisions:** [every model through Mukade, harnesses through Vago](../../adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md),
> [code gathers, the model judges, a person confirms](../../adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md),
> [no edge from a model](../../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md) ·
> **Related:** [Secrets and masking](secrets-and-masking.md) · [`daodan.core.delegated_tasks`](../../../daodan/core/delegated_tasks/README.md) ·
> [`daodan.ui`](../../../daodan/ui/README.md) · [Glossary](../../concepts/glossary.md)

## Responsibility

This page is the single inventory of every place where a model is called or where a model's output enters the map.
A **model** here is a language model (remote or local), the local embedding model, or an AI assistant that reaches
Daodan over MCP or a plugin. Parsers, compilers, build tools and call-resolution analyzers are not models; "build
model" and "evidence model" are data models.

It also owns the engine adapters: the one code path through which Daodan itself calls a language model.

## Contract

- **Default off.** With no engine configured, Daodan sends no text to any model. `OPENAI_API_KEY` alone selects no
  engine (`engines.setting`: `engine` stays `None`).
- **One transport.** Every language-model call of Daodan's own code runs through the Mukade command line
  (`engines.MukadeRemote`, `engines.MukadeHarness`, `daodan/ui/remote_model.py`). Only `app.py`, `ui_context.py` and
  `delegated_tasks/__init__.py` import `engines` or `llm_orchestrator`. `dynamic/ui_session.py` takes an engine
  from its caller and imports `llm_orchestrator` to mask; only `benchmarks/ui-vision` and tests call it.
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
- **Engine inside a step.** `ui_context.ensure`, called by `find_modules`, resolves its own engine
  (`_runtime_engine`).
- **Silent empty answer.** A UI model answer with no valid target and no `ui_model_error` gap is stored as `ran` with
  no targets (`daodan.ui.detect`).

## Mechanics

### Engine adapters

`daodan/core/engines.py` gives one call: `engine.run(task, say, cancelled)` returns `{state, text, session, cause}`,
`state` one of `done`, `failed`, `cancelled`. `task` holds `prompt` and optionally `system`, `tools`, `mcp`, `cwd`,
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
  (`_remote_retry_cause`); a second failure of that kind marks the outcome `unreachable`.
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
- **Settings.** A setting is `{engine, endpoint, base_url, model, protocol, effort, harness_exe, harness_root,
  harness_target, api_key}`. Each part comes from the first source that has it: `DAODAN_ENGINE` and
  `DAODAN_API_ENDPOINT`/`_BASE_URL`/`_MODEL`/`_PROTOCOL`/`_KEY`, the saved setting, `OPENAI_API_KEY` for the origin
  `https://api.openai.com` alone (`general_key`), the defaults. `engines.kept` writes all but the key to
  `settings.sqlite` in the App's work folder and the key to the system keyring (`daodan`/`openai-api-key`);
  `engines.described` shows the key only as `set` or `missing`. `App.configure` forgets the stored key when the
  origin of `base_url` changes. A delegated task reads its own setting from `DAODAN_TASK_<NAME>` or `DAODAN_TASK`
  ([`delegated_tasks` README](../../../daodan/core/delegated_tasks/README.md#engines-and-settings)).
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
| Host review | `find_modules` → `hosts.ensure`, `daodan delegate hosts` | masked, numbered catalogue sites from the verified scan | `hosts-box.json` | schema and in-batch site citations, no free text or new signs | stub, no calls |
| Stack review | `find_modules` → `stack_review.ensure` (guidance on), `daodan delegate stack_review` | masked, numbered questions and sites of one module from the verified Step 4 records | `stack-review-box.json`: proposals | schema, then `stack_review.check`: the question's own citations and the sites each decision needs | stub, no calls |
| [UI detection](#ui-detection-model) | `find_modules` → `ui_context.ensure`; standalone `daodan ui detect` | masked packet of at most 20,000 characters | `ui.json`: targets and proposed starts | `--schema`, `daodan/ui/validate.py` | stub record, gap `ui_model_unavailable` |
| Module proposals | MCP `codebase_map_modules(proposals=…)` → `modules.propose` | what the assistant read over MCP (masked) | `proposals.json` (`daodan/module-proposals/v1`) | `module_records.validate_modules` | nothing is proposed |
| [Command discovery](#command-discovery-task) | `run_and_observe` → `RunAndObserve.discover_commands`; `daodan delegate commands` | masked unit headers and files | `commands-box.json` | schema, then `commands.check` | stub record, gap `box_engine_unavailable` |
| [Module planner](#module-planner-variant) | the same call, when the `commands` setting says `variant: "module_commands"` | masked evidence of one module, Daodan's base plan, registered guidance | the planner record: a plan per module | schema, then `module_commands.check` | not selected: the setting names no engine |
| `runnable` task | `daodan delegate runnable` or the [module planner](../../../daodan/core/delegated_tasks/module_commands.py) | masked module rows | `runnable-box.json` for module selection and display | schema, then `runnable.check` | stub record, `box_engine_unavailable` |
| Command set by an assistant | MCP `codebase_map_set_command` → `commands.set(…, "assistant")` | nothing sent by Daodan | a `proposto` command | `commands.entry` | tool stays available |
| Preselection asked by an assistant | MCP `codebase_map_create_run`, `codebase_map_index` with `run_commands='preselected'` | nothing | the preselected commands run in the container | `dynamic.preselected` skips `proposto` | not applicable: without the argument the pass uses the saved choices or the preselection |
| [Link rules](#link-rules-and-entry-shapes) | `App.link`, or MCP `codebase_map_flows(rules=…)` | masked prompt `LINKS`, masked tool results | `flow-rules.json` | `flows.validate_rules` | `no_engine`; nothing written |
| [Recorded rules in the route union](#recorded-link-rules-in-the-route-union) | `assemble_graph` → `AssembleGraph.routes` | no model runs | route counts, gap `routes-not-joined` | `flows.load_rules` | applies when the file exists |
| Entry-shape classification | `App.map` or MCP `codebase_map_flows(shape_answers=…)` | masked closed question | `ingresso` rules with `source: modello` | `flow_questions.answered`, `validate_rules` | not asked |
| Event-path decisions | `App.map` or MCP `codebase_map_flows(trace_decision=…)` → `flow_paths.record` | masked numbered steps | flows in `system-map.json`, dispositions in `entry-reviews.sqlite` | `flow_paths._chain`, `_correct` | not asked |
| System map | `App.map` or MCP `codebase_map_flows(map=…)` → `system_map` | masked brief (`system_brief.py`) | `system-map.json` (`daodan/system-map/v1`) | `system_map.validate`; refused records are reported | `no_engine`; nothing written |
| Flow cards | MCP `codebase_map_flows(card=…)` | masked flow | `flow-cards.json` | `flows.check_card`: every line cites a step | nothing written |
| Meta-Code cards | `daodan snapshot meta-upsert`, driven by the `codebase-map` plugin | what the assistant read | rows of `cards.sqlite` | `card_store.validate_card` (8 KiB a card) | nothing written |
| [Embedding ranking](#embedding-ranking) | `retrieval.search` with an embedding result | query and documents, unmasked, local | dense ranks fused with BM25 | pinned model digests | lexical ranking only |
| Free question in the App | `App.ask` | masked question, masked tool results | answer text in memory | none: it is not a fact | refused before anything starts |
| MCP read tools | `daodan mcp`, `daodan://project/live` | nothing sent by Daodan | masked project text | `mcp_server._invoke` | not applicable: the client's model |
| `codebase-map` analysis run | plugin skill and sub-agents | files the host assistant reads itself | phase documents under the run folder | delivery checks of `snapshot.py`; never the graph | not applicable |
| Explorer requests and findings | map page, MCP `codebase_map_ui_requests`, `codebase_map_ui_done` | the person's request (at most 200 open) | findings shown in the page, no graph write | closed kinds and scopes, link check on result paths | not applicable |
| <a id="senior-review-plugin"></a>`senior-review` | plugin skills with `review_guard`, `review_experience`, `review_roster`, `composition` | files the host assistant reads, flagged ones blocked | ledger rows, roster, `COVERAGE.json`, report | see [Review](review.md) | not applicable |

Steps [01 · `list_files`](../steps/01-list-files.md), [02 · `read_code`](../steps/02-read-code.md),
[03 · `recognize_stack`](../steps/03-recognize-stack.md), [05 · `link_calls`](../steps/05-link-calls.md)
and [06 · `find_entry_points`](../steps/06-find-entry-points.md) call no model. Step 3 reads the shipped registry.
`secret_mask` is rule-based. `comment_rewriter.py`, `rewrite_comments.py`, `doc_review.py`, `semantic_map.py` and the
`review_*.py` modules import no engine: the assistant that drives them is the model.

### UI detection model

`ui_context.ensure` builds a context packet from the snapshot and runs `daodan.ui.detect`. An engine is used when one
of three is set (`_runtime_engine`): `DAODAN_UI_ENGINE` (any engine setting as JSON), `DAODAN_UI_MODEL_URL` (a
loopback OpenAI-compatible server), or a managed `llama-server` with a GGUF file the person supplies
(`ui_runtime.py`, llama.cpp release `b12924`, verified by SHA-256). With none, the record is a stub
([decision](../../adr/2026-12-11-leave-ui-detection-a-stub-until-a-person-configures-an-engine.md)).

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
`runnable`, `description`). In `daodan/` the command line asks it (`daodan delegate runnable <manifest>`, which
calls `runnable.ensure`), and so does the [module planner](#module-planner-variant) when the `commands` setting
selects it (`module_commands.ensure`). `visual.py` overlays a record that ran and reports an unreadable or
incompatible file as a gap.

### Module planner variant

[`module_commands.py`](../../../daodan/core/delegated_tasks/module_commands.py) (`VERSION = 16`) is the per-module variant of command discovery. It is not in
`delegated_tasks.TASKS`: the catalog lists it under `tasks.commands.variants.module_commands`. It stays behind
its setting until the [plan](../../plans/avvio-guidato-dal-modello.md) promotes it.

- **Selected** when the `commands` task setting carries `variant: "module_commands"` (`module_commands.enabled`).
  `script_discovery.assist` then calls `module_commands.ensure` in place of `commands.ensure`.
- **In:** for each unit `runnable.units` keeps, and the system unit, its masked evidence and Daodan's base plan,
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
- **Correction** from Kiri's report runs only in `benchmarks/module-runtime`.

### Link rules and entry shapes

After a pass ends `fresh`, `App._follow` calls `App.link` and then `App.map`. `link` asks the engine only when the run
has no recorded rules. The engine reads the project through six tools of Daodan's MCP server (`App._tools`:
`codebase_map_modules`, `_stack`, `_search`, `_graph`, `_read`, `_flows`) and records rules with `codebase_map_flows`.
`flows.validate_rules` enforces the closed rule format; a refusal goes back to the model
(`llm_orchestrator.capture_refusals`). The limit of three correction rounds (`ROUNDS`) is stated in the prompt only.
`App.map` asks one closed question per engine turn (`flow_questions.Review`): entry shapes, then event paths, then
the system map. A shape answer is bound to the SHA-256 of the question it answers, and conflicting classifications
of one shape are refused. An answer the App cannot take (not one bare JSON object, a kind outside the allowed answers,
a decision the service refuses) gets the same question once more, with the cause. After a second refusal the question
[stays open](../../adr/2026-12-21-leave-a-refused-answer-open-and-go-on-with-the-map.md) and the map goes on; three open
questions in a row end it. The state names them in `discovery.unanswered`. The parts of the system are asked last,
whatever the entries proved. Only `remote`, `claude_code` and `codex` can reach the MCP server.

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
   it. The file names no author for a rule, so a rule a person writes there counts as a model's.
2. **UI relations.** When `ui.json` has `state: ran`, `visual._ui_nodes` creates, for each target that has a
   surface, a kind and a technology, an `applicazione` node (provenance `ui`, status `inferred`) and a `dispositivo`
   node for its surface, joined by `contains` and `on` relations. When a module owns the target's `root`
   (`_module_for_root`), it also emits `uses` from the application to that module. The target and its root are the
   model's answer: the three relations are `inferred` with `generators: ["model"]`.

Both follow the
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
| `box_engine_failed` | the engine failed, was cancelled, or was unreachable twice (no further call of the task is sent) |
| `box_answer_malformed`, `box_item_malformed` | the answer, or one item of it, breaks the schema |
| `box_commands_dropped` | `commands.check` did not find the command in the project |
| `box_places_unchecked`, `box_evidence_partial` | no project was given to check against; Git could not list the files outside the snapshot |
| `box_module_inconsistent` | a `runnable` answer contradicts the module taxonomy; the model's words are kept |
| `box_modules_unanswered` | a unit or module no call answered; the record is asked again on the next run |
| `ui_model_unavailable`, `ui_runtime_error` | no UI engine is configured; the configured one could not be built |
| `ui_model_error` | the UI model call failed or its prompt could not be masked |
| `ui_execution_deferred:<surface>` | a detected surface that the dynamic step does not run |
| `routes-not-joined`, `routes-unavailable` | HTTP calls no single route answers; the links could not be computed |

Kinds are defined in the [gap-kind reference](../../reference/gap-kinds.md).

## Handoffs

- [04 · `find_modules`](../steps/04-find-modules.md) writes `ui.json` and merges module proposals;
  [07 · `run_and_observe`](../steps/07-run-and-observe.md) reads `commands-box.json` and `ui.json` when it plans;
  [08 · `assemble_graph`](../steps/08-assemble-graph.md) reads `flow-rules.json` for the route union.
- [Views and project file](views-and-project-file.md) builds the envelope from `flow-links.json`, `ui.json` and
  `runnable-box.json`, and writes `.daodan`.
- [Review](review.md) owns the `senior-review` workflow; [Secrets and masking](secrets-and-masking.md) owns the
  masking of every text named here.
- [Configuration](../../reference/configuration.md) lists the environment variables; [MCP tools](../../reference/mcp-tools.md)
  lists the tools an assistant calls.
