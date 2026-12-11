# Cross-cutting · AI touchpoints

> **Role:** Complete inventory of every place a language model, embedding model, or MCP/plugin AI assistant enters Daodan's analysis, its provenance and guards, and where the code departs from the architecture contract.  
> **Contract:** [`architettura.md`](../../specs/architettura.md) · **Target engines:** [`2026-12-09-motori-vago-mukade.md`](../../specs/2026-12-09-motori-vago-mukade.md) · **Index:** [`docs/architecture/README.md`](../README.md) · **Related:** [Secrets & Masking](secrets-and-masking.md) · [Container & Egress](container-and-egress.md) · [`daodan.core.delegated_tasks`](../../../daodan/core/delegated_tasks/README.md) · [`daodan.ui`](../../../daodan/ui/README.md)

## Responsibility

A model runs inside the eight pipeline steps only where configured by the user (the UI model in Step 4 `find_modules` and the `commands` task in Step 7 `run_and_observe`); elsewhere model output enters as shipped registry data or through post-pipeline/interface workflows driven by the App's engine or an external assistant.

Commands proposed by a model stay `proposto` and run only when explicitly picked by a person, but several other model outputs reach the map, project file, or reports without model provenance: links from model rules (emitted `confirmed`), entry kinds in path cards and flows, system-map names (stored `accepted`), Meta-Code card purposes, registry types and categories, UI model targets and `uses` edges, proposed modules in `.daodan` (`dedotto`/`analysis`), learned review facts, and `covered` coverage cells.

Here **model** means a language model (local or remote), an embedding model, or an AI assistant connected via MCP or a plugin skill. Parsers, compilers, build tools, Noir, and SCIP are not models, nor is "model" in "build model" or "evidence model".

## Shared transport and guard baseline

Rules shared across model touchpoints (exceptions are noted on individual touchpoints):

- **Default off:** with no engine configured (`engines.setting`, `delegated_tasks.engine_of`, `ui_runtime.configured`), Daodan sends no text to any model. `OPENAI_API_KEY` alone selects nothing. Once an App engine is configured, `App._follow` automatically runs `link()` and `map()` after every fresh pass; once a task engine is configured, the `commands` task runs on every analysis.
- **Engine adapters (`daodan/core/engines.py`):** every LLM call in Daodan (App, delegated tasks `commands` and `runnable`, and Step 4 UI detection) runs exclusively through **Mukade CLI** (`MukadeRemote` for `remote` endpoints — OpenAI Chat/Responses, Anthropic, Ollama, vLLM, `llama-server` — and `MukadeHarness` for `claude_code`, `codex`, `opencode`, `pi`, `hermes`, `deepseek_harness`, `antigravity`), with **Vago CLI** discovering local installations and `mukade models` listing models. All legacy adapters and aliases (`OpenAICompatible`, `ClaudeCode`, `Codex`, `Command`, `McpTool`, `openai`, `claude`, `mukade`, and direct `/v1/chat/completions` HTTP in `daodan/ui/llama.py`) have been removed. `pyproject.toml` lists no LLM SDK.
- **Outbound network:** model endpoints are outside Daodan's container egress proxy (`network_guard.validate_url(allow_http=True, allow_local=True)` accepts any host; Mukade enforces credential/HTTPS/redirect guards and passes keys only via `--key-env`). Where local harness CLIs or an external MCP host forward text is outside Daodan's control.
- **Secret masking:** every prompt and tool answer sent by Daodan's own code (`llm_orchestrator.mask_prompt`, `App._tools`, `delegated_tasks._masked`, `ui_context._EngineUIModel`), every MCP result/error (`mcp_server._invoke`), persisted context packets (`context_packet.persist_packet`), and `source_reader` CLI output pass through Secretlint `14.0.1` fail-closed. Full rules, unmasked channels (`embedding_worker`, explorer routes, direct plugin reads), and open holes live in [Secrets & Masking](secrets-and-masking.md).
- **Default limits:** `engines.TURNS = 24` tool rounds (`--max-tool-rounds`, `MukadeRemote` only), `engines.SECONDS = 900`; 120 s for `/api/app/probe`.

## Touchpoint summary

| Touchpoint | Stage | Model | Produces | Marked as | On by default |
|---|---|---|---|---|---|
| [Registry types, names and sites](#registry-types-names-and-sites-written-by-a-model) | Shipped data (`recognize_stack`) | Unnamed, offline | `type`, `name`, `kind`, `site` of registry entries | `by: model` in additions only; `registry`, `inferred` in map | Yes (shipped) |
| [Registry categories](#registry-categories-proposed-by-a-model) | Shipped data (`recognize_stack`, `find_modules`) | Unnamed, offline | `category` of 245 registry entries | `by: catalog`, indistinguishable from curated | Yes (shipped) |
| [UI detection model](#ui-detection-model) | `find_modules` | Any Mukade engine (`DAODAN_UI_ENGINE`, `DAODAN_UI_MODEL_URL`, or managed `llama-server` via `mukade ask remote`) | `ui.json` targets, proposed starts, UI nodes, `no_ui` folders | Starts `proposto`; nodes `ui`, `inferred`; `uses` `confirmed` | No |
| [Module proposals](#module-proposals) | MCP → `find_modules` | MCP client's model | Proposed modules in `modules.json` | `proposed`, `inferred`; `dedotto`, `analysis` in `.daodan` | No |
| [Engine adapters](#engine-adapters) | Shared service | `MukadeRemote` (`remote`), `MukadeHarness` (`claude_code`, `codex`, …) | Answers to callers | Caller decides (`engine` adapter name in task records) | No |
| [Command discovery task](#command-discovery-task) | `run_and_observe` | Configured engine | `commands-box.json` (v5): start/test commands | `by: assistant`, `proposto` | No |
| [Commands an assistant sets](#commands-an-assistant-sets-over-mcp) | MCP → `run_and_observe` | Person's assistant | Command row in `.daodan` / `commands.HELD` | `stated_by: assistant`, `proposto` | Tool always available |
| [Preselection asked by an assistant](#preselection-asked-by-an-assistant) | MCP → `run_and_observe` | Person's assistant | Choice to run `preselected` slots | Not recorded | No (`none`) |
| [Recorded link rules in route union](#recorded-link-rules-in-the-route-union) | `assemble_graph` | Writer of `flow-rules.json` | Route counts, `routes-not-joined`, verdict | Not marked on counts/gap | When file exists |
| [Link rules](#link-rules-written-by-a-model) | After pipeline (`flows.py`) | App engine or MCP assistant | `flow-rules.json`, store/route/action links | Origin `dedotto`, emitted `confirmed` | Auto with App engine |
| [Entry-shape classifications](#entry-shape-classifications) | After pipeline (`flows.py`, `entries.py`) | App engine or MCP assistant | Entries, flows, path cards | `source: modello`, lost in cards/flows | Auto with App engine |
| [Event-path decisions](#event-path-decisions) | After pipeline (`flow_paths.py`) | App engine or MCP assistant | Traced flows, dispositions (`entry-reviews.sqlite`) | No author | Auto with App engine |
| [System map](#system-map) | After pipeline (`system_map.py`) | App engine, MCP assistant, `system-mapper` | `system-map.json` | Status recomputed on load; no author | Auto with App engine |
| [Flow cards](#flow-cards) | After pipeline (`MapService.flows`) | MCP client or App engine (`remote`, `claude_code`, `codex`) | `flow-cards.json` | "your card"; no author | No |
| [Meta-Code cards](#meta-code-cards) | After pipeline (`snapshot.py meta-upsert`) | Person's assistant (plugin) | `cards.sqlite`, symbol descriptions | Freshness only | No |
| [Embedding ranking](#embedding-ranking) | After pipeline (`retrieval.py`) | EmbeddingGemma2 (local CPU ONNX) | Dense ranks and retrieval leads | Provenance `embedding` | No |
| [Free questions in the App](#free-questions-in-the-app) | App | App engine | In-memory answer text (tools may write) | Question state | No |
| [MCP read tools](#mcp-read-tools) | MCP | MCP client | Masked project text and persisted context packets | `masked_secrets` or `withheld` | No |
| [Analysis runs of `codebase-map`](#analysis-runs-of-the-codebase-map-plugin) | `codebase-map` plugin | Person's assistant and sub-agents | Phase Markdown documents | Delivery status (`produced`/`inherited`/`skipped`) | No |
| [Explorer requests and findings](#explorer-requests-and-findings) | Map page and MCP | Person's assistant | Findings in explorer panel | Panel only | No |
| [Tasks outside the pipeline](#delegated-tasks-outside-the-pipeline) | CLI, `visual.py`, benchmarks | Configured engine | `runnable-box.json` (`runnable.VERSION`, read by `visual.py`), `module_commands` (v6) | Adapter name | No |
| [Learned review facts](#senior-review-learned-facts) | `senior-review` plugin | Host assistant and workers | Ledger rows, learned facts declining later findings | `verdict_source` stored, not checked | No |
| [Rigor and reviewer roster](#senior-review-rigor-and-roster) | `senior-review` plugin | Host assistant | Rigor, reviewer `selection` | `selection` only | No |
| [Coverage account](#senior-review-coverage-account) | `senior-review` plugin | Isolated worker self-report | `COVERAGE.json` (`covered`/`open`) | Not marked as self-reported | No |
| [Direct reads by workers](#direct-reads-by-review-and-map-workers) | `senior-review` & `codebase-map` | Host assistant and workers | Project text sent to host model | Not applicable | Guard only in review |

## Touchpoints by stage

### Shipped data

#### Registry types, names and sites written by a model
- **Where & model:** Shipped offline JSON in `daodan/data/registry-additions.json` (`"by": "model"`, no model name/pin/date/prompt recorded). Read by [03 · `recognize_stack`](../steps/03-recognize-stack.md) (`stack_recognition.found`), [04 · `find_modules`](../steps/04-find-modules.md) (`technologies.ensure`), and `visual.py`; no project text leaves the machine.
- **Produces & marks:** `registry_build.apply_additions` copies `type`, `name`, `kind`, and `site` into `service-registry.json` (`sync_additions` sorts `(id, by)`, so a `model` record overrides a `catalog` type). `registry_build.build` drops `by`, emitting `from: ['additions', ...]`; stack records say `source: "registry"` and `visual.py` emits provenance `registry`, status `inferred`.
- **Guards & provenance:** `registry_build.check` validates schema, closed enums, and no `signs`/`wrong_signs`/`hosts` (recognition stays with `stack-analyser`), never checking correctness or reading `by`. Tested by `test_the_built_file_is_what_its_additions_make_of_it`.
- **Contract gap:** `architettura.md` («Le tecnologie come nodi») mentions model provenance for framework/library/tool types only; code also takes service types, names, kinds, and sites from `by: model` records and drops the mark in built registry and map.

#### Registry categories proposed by a model
- **Where & model:** Shipped offline data: `daodan/data/REGISTRY-NOTICES.md` notes a model proposed `category` for 245 entries on 19 November 2026 (inputs and list of 245 not recorded). Read by `stack_recognition.found`/`tools`, `premap._chosen`, `technologies.py`, `visual.py`, `app_view.py`, and `project_rows.py`.
- **Produces & marks:** `registry_build.apply_additions` overwrites the rule-type category (`CATEGORY_OF_TYPE`), driving `support`, build-tool gating (`tools`), module splits, node species (`external:` vs `technology:`), and UI tiles. Stored with `by: catalog`, indistinguishable from hand-curated records; nodes carry `registry`/`inferred`.
- **Contract gap:** attributes model-proposed categories to the catalogue, departing from «Provenienza e stato».

### Step 4 · `find_modules`

#### UI detection model
- **Where & model:** `FindModules.run` → `ui_context.ensure` → `ui.json` (`daodan/ui/v1`), read by [07 · `run_and_observe`](../steps/07-run-and-observe.md) (`dynamic.app`), `pipeline/plan.py`, and `visual._ui_nodes`; also standalone `daodan ui detect` ([`daodan/ui/README.md`](../../../daodan/ui/README.md)). Accepts `DAODAN_UI_ENGINE` (any Mukade engine JSON), loopback `DAODAN_UI_MODEL_URL` (Ollama / `llama-server`), or managed `llama-server` (`LLAMA_RELEASE = "b12924"`, CPU, user-supplied GGUF). Every inference call runs strictly through **Mukade CLI** (`mukade ask remote --schema` or `MukadeHarness`); only `/health` uses HTTP directly.
- **Receives & network:** `ui_context._EngineUIModel` passes `packet.compact_prompt` (≤ 20,000 chars) through **Secretlint fail-closed** (`llm_orchestrator.mask_prompt`) before invoking Mukade CLI in an empty temp folder; `daodan/ui/llama.py` also invokes `mukade ask remote --schema` with `--key-env` (never passing keys in argv or direct HTTP chat requests).
- **Produces & marks:** when `state == "ran"`, produces proposed starts (`by: assistant`, `proposto`, `proposed_by: daodan.ui`), target surfaces overriding registry (`dynamic.app.surfaces`), `ui_execution_deferred:<surface>` gaps, `dispositivo`/`applicazione`/`schermata` nodes (`provenance: ui`, `inferred`; mapped to `analysis` in `project_rows.from_envelope`), and `no_ui` filtering in `dynamic.app.plan` and `pipeline/plan.py`.
- **Guards & gaps:** strict JSON Schema (`--schema`) + `validate.check_command` (shell safety & grounding) + SHA-256 binary/GGUF verification + `_sanitized_env` + Secretlint fail-closed. Known gaps: `visual._ui_nodes` emits app-uses-module as `confirmed`; malformed/empty response without `ui_model_error` still writes `state == "ran"` with empty targets, silently dropping starts as `no_ui` with no gap; `architettura.md` does not name `daodan.ui` or `ui.json`.

#### Module proposals
- **Where & model:** written via MCP `codebase_map_modules(proposals=...)` (`MapService.modules`) or `daodan modules propose`, stored in `proposals.json` (`daodan/module-proposals/v1`) and merged in `modules.ensure_structure` / `sync_with_premap` (`module_records.load_ledger`). Reachable by MCP clients and by the App engines that reach Daodan's MCP server (`remote`, `claude_code`, `codex`; `engines._allowed` lets `codebase_map_modules` through by name, `proposals` included; the other harnesses refuse a task with Daodan's MCP tools).
- **Receives & produces:** Daodan sends nothing itself; `modules.brief` provides module summaries and symbol names (masked over MCP/App, unmasked on CLI). Proposals become `provenance: proposed`, `status: inferred` (or `incomplete` with `member_missing`/`evidence_missing`), superseded by `codebase-modules.json` (`proposal_superseded`).
- **Guards & gaps:** `module_records.validate_modules` (closed fields, 1–500 members, resolved against snapshot; never promoted to `confirmed`). Known gap: `project_rows.from_envelope` writes `proposed` as `analysis` and `dedotto`, losing model provenance in `.daodan`.

### Shared service

#### Engine adapters
- **Where & model:** `daodan/core/engines.py`, `llm_orchestrator.py`, `app.py`, `delegated_tasks/__init__.py`, `ui_context.py`. Invoked by App (`App._engage`, `/api/app/probe`), delegated tasks (`delegated_tasks.run`, `daodan delegate`), and Step 4 UI detection (`ui_context.ensure`). Configured via App engine screen (`/api/app/engine`, saved to `settings.sqlite` + OS keyring `daodan/openai-api-key`), `DAODAN_ENGINE` / `DAODAN_API_*`, `DAODAN_TASK_<NAME>` / `DAODAN_TASK`, or `DAODAN_UI_ENGINE` / `DAODAN_UI_MODEL_URL`.
- **Guards & gaps:** `App._chosen`/`App.configure` drop stored keyring key on origin change; every HTTP LLM endpoint (`remote`: OpenAI, Anthropic, local Ollama, `llama-server`) executes via `MukadeRemote` (`mukade ask remote --json --ephemeral` with `--schema` / `--mcp` + server-side `--allow-tools` on `daodan mcp` and `--key-env`), and every local harness (`claude_code`, `codex`, `opencode`, `pi`, `hermes`, `deepseek_harness`, `antigravity`) executes via `MukadeHarness` in an empty temporary `cwd` outside the project. `vago` and `mukade` binaries resolve only from explicit absolute overrides, `DAODAN_TOOLS_DIR` / bundle `tools/`, or absolute `PATH` entries. Daodan MCP launches with `-I`/`-P` and `--allow-tools` enforced server-side.

### Step 7 · `run_and_observe`

#### Command discovery task
- **Where & model:** `RunAndObserve.run` calls `discover_commands` (`delegated_tasks/commands.py`, `NAME="commands"`, `VERSION = 5`) before `dynamic.run` on every pass regardless of `run_commands`; also `daodan delegate commands`. Full input/output contract in [`daodan/core/delegated_tasks/README.md`](../../../daodan/core/delegated_tasks/README.md#il-compito-commands).
- Each unit supplies its identity, root, manifest, tools and up to 8 `ENTRY`, 20 `FOUND`, 20 `CALL` and 20 `GUI_IMPORT` entries. A `GUI_IMPORT` gives the technology ID, matched import, project-relative file and source line (`stack_recognition.imports`: the source signs of the technologies the registry puts on `desktop`, alone or among other surfaces). The file index includes the sources, in the import's language, of units with desktop toolkit evidence alongside manifests, CI files and documentation. The delegate can select files within the 24,000-character source budget per unit. Secretlint masks the prompt before each call.
- Daodan stores the result in `commands-box.json` (`daodan/box/v1`, task version 6). Validated proposals enter the planner with `grade: proposto` and `proposed_by: daodan.box.commands`. A delegate explanation for a missing start is in `output.gaps`. Validation and engine failures are recorded in the top-level `gaps` array. A read-only call is retried once after a timeout, a transport error or HTTP 408, 409, 429 or 5xx (`engines._remote_retry_cause`); when the retry fails the same way, the provider is down (`unreachable`): `delegated_tasks.run` sends no further call of the task and keeps one `box_engine_failed` gap with the remedy to retry later.
- **Guards & gaps:** `Draft202012Validator` schema check + `delegated_tasks.commands.check` (valid argv, root, port, `has`, a piece of the cited line copied as it is, within 3 lines of `declared_in`; `rests_on`/`why` for proposals) + `proposto` never preselected (`dynamic.preselected` / `dynamic.app.chosen` skip it; runs only under `run_commands=chosen` matching argv). Known gaps: `check` does not compare argv against `has`, and skips `has` when `declared_in` matches a pre-map place or `CALL` (`trusted`); once merged, declared vs. proposed commands both read as `proposto` and lose `source`; `ASKED` requests only starts/tests (not builds/prep/debug), `_module` omits module edges, and file-pick runs only when evidence exceeds 24,000 chars (`architettura.md` gap).

#### Commands an assistant sets over MCP
- **Where & model:** MCP `codebase_map_set_command` (`MapService.set_command`) writes to `.daodan` `commands` table (or in-process `commands.HELD` outside App checkout); read by `pipeline/plan.py` and [07 · `run_and_observe`](../steps/07-run-and-observe.md) via `commands.merged`. Not exposed to App engines (`App._tools` / `engines._allowed` expose 6 tools only).
- **Produces, marks & guards:** inserts `stated_by: assistant`, grade `proposto`, `author = egress.person()` (local user label, not assistant name); refuses to overwrite a user's command (`commands.set`). Validated by `commands.entry` and `project_schema.sql` CHECK constraints. Runs only after human confirmation (`commands.confirm`) or explicit `App.run` tick matching argv (`dynamic._same`). Matches `architettura.md` row «L'assistente»; CLI enforcement against running `proposto` is unverified.

#### Preselection asked by an assistant
- **Where & model:** MCP `codebase_map_create_run` and `codebase_map_index` accept `run_commands='preselected'` (default `'none'`; `'chosen'` belongs to the App).
- **Produces & gaps:** runs `dynamic.preselected` (which excludes `proposto`) inside Daodan's container without recording who requested it in `state.json`. Known gap: the human-confirmation requirement («ask the person first») exists only as prose in tool docstrings and `plugins/codebase-map/skills/map/references/mcp.md`, not in code (`architettura.md` says «quando la chiede» the person).

### Step 8 · `assemble_graph`

#### Recorded link rules in the route union
- **Where:** `AssembleGraph.routes` loads `flow-rules.json` (written earlier by a model via `MapService.flows`) and passes it to `flows.cached_links` whenever present, with no switch to exclude it. No model runs in Step 8.
- **Produces, marks & gaps:** affects `{offered, called, linked, observed}`, `routes-not-joined`, `assembly` verdict (`ready` vs `partial`), and `flow-links.json`. Neither counts nor gaps indicate model rules participated; rule-deduced edges carry origin `dedotto`, identical to rule-free joins. Validated by `flows.load_rules` + `validate_rules(recorded=True)`. Known gaps: `architettura.md` («Chiamate HTTP e punti di connessione») lists only tools, and `pipeline/__init__.py`'s docstring still claims «with no rule of the model»; no test covers `AssembleGraph` with recorded `flow-rules.json`.

### After the pipeline

#### Link rules written by a model
- **Where & model:** `MapService.flows(rules=...)` / `App.link` / `App.map` / MCP assistant (including `system-mapper`), writing `flow-rules.json` (`daodan/flow-rules/v1`: `scrive`, `legge`, `rotta`, `offre`, `attiva`, `ingresso`, plus shape rules). Applied by `flows.cached_links` (`flow-links.json`), read by `visual._flows`, `App._record`, `system_brief`, and Step 8.
- **Receives & guards:** `llm_orchestrator.LINKS` (run ID, rule format, unit technologies, up to 3 unknown entry shapes) + 6 read/flows tools (all Secretlint-masked); `flows.validate_rules` enforces closed fields/types (`llm_orchestrator.capture_refusals` returns refusals to the model). `ROUNDS = 3` is prompt-only.
- **Marks & gaps:** rule objects carry no author field (`_FIELDS` forbids it). Links get origin `dedotto` and `visual._link_relations` emits non-uncertain/non-observed routes and store reads as `confirmed` immediately without human confirmation; `project_rows.from_envelope` keeps `confirmed` and drops `origin` (`RELATION_ATTRS` lacks it), departing from «Identità e storia» and «Provenienza e stato».

#### Entry-shape classifications
- **Where & model:** `flows.link_facts` and `entries.py`, driven by `App.link` (`LINKS`), `App.map` (`flow_questions.Review`, one closed JSON question per turn with optional `discovery-budget.json`), or MCP `codebase_map_flows` (`shape_offset`, `shape_answers`, `rules`).
- **Produces, marks & guards:** appends `{reader, shape, link: ingresso, entry, source: modello}` to `flow-rules.json`; `nessun ingresso` silently drops every occurrence with no gap. Registry rules (`source: registro`) take precedence; `shape_answers` binds to a SHA-256 question ID (`flow_questions.page`/`answered`); conflicting classifications are rejected. Known gap: `flow_paths._inventory` (path cards) and `visual._flows` (envelope flows) drop `source: modello`, losing model provenance.

#### Event-path decisions
- **Where & model:** `flow_paths.record` via `App.map` (`flow_questions.Review`), MCP `codebase_map_flows(trace_decision=...)`, or `flows.py paths --decision FILE`. Writes accepted chains into `system-map.json` (`system_map.record`) and `excluded`/`unresolved` dispositions into `entry-reviews.sqlite` (`flow_paths._save_review`).
- **Guards & gaps:** `flow_paths._chain` verifies directed steps from handler to a certain store `scrive`; `_correct` verifies link and snapshot line quote; `system_map.validate` enforces closed `FLOW_TYPES`. Known gaps: `area` is checked against `[area]` built from the answer itself (any string passes); flow names, data labels, and 1–400 char disposition reasons are unverified; neither flow nor disposition records an author (`architettura.md` «Provenienza e stato» gap).

#### System map
- **Where & model:** `system_map.py` fed by deterministic `system_brief.py` via `MapService.flows` (`brief`, `map`, `about`), driven by `App.map`, MCP assistant, or plugin `system-mapper` role. Writes `system-map.json` (`daodan/system-map/v1`); not included in `daodan/visual@1` or `.daodan`.
- **Guards & gaps:** `system_map.validate` (closed fields, 8 areas, unique names), arrow verification against proven links or `path:line` cites (`_check_arrow`), `refused_proposals` ledger, declared `codebase-system-map.json` IDs protected (`confirmed` only when declared there). Known gap: no author/provenance field; model names and groupings load as `accepted`, while `architettura.md` («Che cos'è un nodo») defines the system map as «le cose con il nome che dà una persona».

#### Flow cards
- **Where & model:** `MapService.flows(card=...)` over MCP (MCP clients, or App engines `remote`, `claude_code`, `codex` through Daodan's MCP server), writing `flow-cards.json` (`daodan/flow-cards/v1`). Returned under `flow["card"]` and injected by name into `system_brief.py`'s «Cards» section without a freshness filter.
- **Guards & gaps:** `flows.check_card` validates keys, lengths (name ≤ 200, text ≤ 8,000), `CARD_TYPES`, one flow-edge `file:line` citation per line, and `confinement.reject_link_chain`. Prose is unverified, stored unmasked, and carries no author/provenance; stale cards stay returned with `fresh: false`.

#### Meta-Code cards
- **Where & model:** written only by `daodan snapshot meta-upsert` (`semantic_store.upsert_meta_cards`, `card_store.write_cards`), dispatched by `codebase-map` plugin `deepen.md` (`map-analyst`, `model: inherit`). Read by `visual._symbols`, `app_view.symbols`, `semantic_map.py`, `context_packet.py`, `edit-impact`, and `meta-query`.
- **Produces, guards & gaps:** rows in `cards.sqlite` bound to symbol digests (`fresh`, `stale_body`, `stale_interface`, `stale_callee`, `orphan`), validated by `card_store.validate_card` (closed keys, ≤ 8 KiB, batches 1–500, atomic). Never promoted to confirmed facts or edges; `context_packet.py` and `semantic_map.py` skip stale cards. Known gaps: no author column; `visual._symbols` copies even stale card purposes as unmarked `description` (`responsibility` in `app_view`); `snapshot.cmd_edit_impact` prints unmasked source; plugin write confinement is prompt-level (`mechanical_wired = false`).

#### Embedding ranking
- **Where & model:** `retrieval.search` fuses dense ranks from `daodan embedding_worker` (local CPU ONNX `EmbeddingGemma2` `onnx/model_q4.onnx`, 768 dims, SHA-256 pinned in `embedding_worker.py`, `HF_HUB_OFFLINE=1`) via MCP `codebase_map_context(embedding_result=...)` or `daodan snapshot search --embedding-result` (never `codebase_map_search` or App).
- **Produces, guards & gaps:** SQLite vector index + `daodan/embedding-result/v1` receipt fused with BM25 via weighted RRF (`0.75` dense / `0.25` BM25, `k = 60`, `exact-rrf75-25-k60-v1`), adding `candidate` leads (`scope_planner`, cap 60 in `context_packet._project`). Isolated subprocess (`-I -B`), 300 s limit, `validate_result` binds query/snapshot/receipt. Known gaps: no Secretlint pass on embedded text; runtime package versions and index provider profile are not checked against Gemma pins; tests use `LocalEncoder` only and no benchmark measures fusion; `scope_planner` merges BM25 and embedding into the same `retrieval lead` label.

### Interfaces

#### Free questions in the App
- **Where & model:** `App.ask` / `App.answer` (`/api/app/ask`, `/api/app/answer`) using the configured App engine (`remote`, `claude_code`, `codex`; the other harnesses refuse a task with Daodan's MCP tools).
- **Behavior & guards:** sends `llm_orchestrator.SYSTEM` + Secretlint-masked question (`mask_prompt`) with 6 masked tools (`codebase_map_read` included). Answer text stays in memory (`App.asked`), never becomes a graph fact, though tool calls can still write validated flow rules, map updates, module proposals and flow cards. One question runs at a time. No test covers `mask_prompt` failure without Secretlint.

#### MCP read tools
- **Where & model:** `daodan mcp --project <dir>`, `.mcp.json`, and App engines (`App.mcp`). Exposes deterministic read-only tools (`codebase_map_read`, `_search`, `_outline`, `_edit_impact`, `_context`, `_artifact`, `_status`, etc.) and `daodan://project/live` (`mcp_server.py`, `mcp_service.py`).
- **Guards & gaps:** `mcp_server._invoke` masks every result, error, and live resource fail-closed via `secret_mask.tool_result` (neutralizing `secretlint-disable`); `context_packet.persist_packet` and `source_reader.main` apply the same fail-closed gate. Remaining unchecked paths (`codebase_map_ui` live routes, `flows.Source.lines`, `code_graph.Index`, `codebase_map_ui_done`) are tracked in [Secrets & Masking](secrets-and-masking.md#secretlint-boundary-models-mcp-cli-and-plugins).

#### Analysis runs of the `codebase-map` plugin
- **Where & model:** `plugins/codebase-map/skills/map/SKILL.md` with host assistant and `model: inherit` sub-agents writing phase documents (`01-structure.md`–`07-final-report.md`, `08-interconnect-map.md`, `knowledge/`, `partitions/`) under `.daodan/map/runs/<run>/`, gated by `snapshot.prepare|check|publish` and MCP run tools.
- **Guards & gaps:** `snapshot.check_delivery` validates presence, provenance headers, stale markers (`<!-- xray:stale`), sections, coverage, and unchanged source — never claim truth; documents never enter the graph or `.daodan`. Write confinement, worker isolation, and the never-run-project-code rule are prompt-only (`write-confinement.toml`, `mechanical_wired = false`); direct host reads bypass Secretlint.

#### Explorer requests and findings
- **Where & model:** map page (`codebase_map_ui` / App server on `127.0.0.1`) + MCP `codebase_map_ui_requests` / `codebase_map_ui_done`. Stores requests outside the snapshot (`<shared>/explorer/<sha256[:32]>.json`, cap 200 open) and renders returned findings in «Sessione e review» (`viewer/src/session.tsx`) with no grade/author and no graph write.
- **Guards & gaps:** closed kinds/scopes, `reject_link_chain` on result paths, Host/Origin/`X-Daodan-Token` checks (`visual.make_server`). Explorer HTTP responses bypass Secretlint; `MapService._ui_result` opens any project-relative JSON file named by the assistant.

#### Delegated tasks outside the pipeline
- **`runnable` (`daodan/core/delegated_tasks/runnable.py`, `runnable.VERSION`):** classifies every build unit onto the canonical `module_taxonomy.py` schema (`category`, `kind`, `surfaces`, `runnable`, `description`; see [`daodan/core/delegated_tasks/README.md`](../../../daodan/core/delegated_tasks/README.md#il-compito-runnable) and [04 · `find_modules`](../steps/04-find-modules.md#canonical-module-taxonomy-module_taxonomypy)). Invoked via `daodan delegate runnable` or `benchmarks/box-context`; reads `premap.command_nodes` via `module_commands._nodes`. Writes `runnable-box.json` beside the manifest, which **`visual.build_envelope` now reads** (overlaying module classifications when `state == "ran"` and emitting a gap if an on-disk record is unreadable or version-mismatched). Orthogonal contradictions are flagged as `box_module_inconsistent` without overwriting the model's words; unanswered units stay in (`runnable.units`).
- **`module_commands` (`daodan/core/delegated_tasks/module_commands.py`, `TASK` version 6):** benchmark/research variant (not in `delegated_tasks.TASKS`; its `TASK` shares the task name `commands` with the pipeline implementation at `commands.VERSION`; `benchmarks/box-context` uses `prepared`, `repeated` and `premap_id`, and its `_nodes` helper is reused by `runnable.py`). Reads READMEs and example `.env` files whole (`CALL_CHARS` is a target, not a hard cap), masked by Secretlint.
- **Shared gaps:** neither task is named in `architettura.md` outside the `commands`/`runnable` row.

### `senior-review` plugin

#### Senior-review learned facts
- **Where & model:** `plugins/senior-review/` skills (`code-review`, `team-review`, `pr-review`, light shape) + `daodan review_experience brief|record` (`review_experience.py`), driven by host coordinator and `isolated-worker` sub-agents (`model: inherit`).
- **Produces, guards & gaps:** appends `daodan/review-outcome/v1` rows to `.daodan/review-experience/ledger.jsonl`; `evaluate` activates a learned fact automatically after `form_after` (default 3) distinct run/review forming rows on the same digests (causing future discovery jobs to decline matching findings as `DECLINED_BY_FACT`). Known gaps: `row_problem`/`evaluate` ignore `verdict_source`; `USER_DISMISSED`/`USER_CONFIRMED` have no writer and `REPORT.html` accept/reject never reaches the ledger; `review-experience/settings.json` is never read; `lens_check` trusts coordinator-written `work.json` and `has_counterexample` checks only `.+:\d+`; no test covers a `REAL` row ending a fact.

#### Senior-review rigor and roster
- **Where & model:** `daodan review_roster compute --rigor` and `daodan composition bind` (`review_roster.py`, `composition.py`), driven by the host coordinator before dispatching reviewers.
- **Guards & gaps:** risk signals on a branch force `deep` regardless of `--rigor`; `apply_selection` validates selection structure and `review_roster.check` rejects unknown roles. Known gaps: without risk signals the model can pick `quick` (lowering verification to `critical`); at `deep`, `selection` is not checked against `DEEP_ROSTER`; `review_roster.py`'s line 1 docstring still claims the model never chooses its own rigor.

#### Senior-review coverage account
- **Where & model:** `daodan composition account` (`composition.py`), aggregating `isolated-worker` JSON self-reports (`read`, `partial`, `status`, `member_results`) into `COVERAGE.json` (`daodan/review-coverage/v1`).
- **Guards & gaps:** binds results to prepared job and normalizes paths (`composition.relative`). Known gap: a cell becomes `covered` solely on the worker's self-report without consulting any Read trace (`plugins/senior-review/README.md` claims traceable readings), and nothing marks `covered` cells as self-reported.

#### Direct reads by review and map workers
- **Where & model:** host assistant and plugin workers (`senior-review` and `codebase-map`) reading project files directly via host Read/Grep/Glob/Bash tools.
- **Guards & gaps:** `senior-review` registers a PreToolUse hook (`review_guard.evaluate`) active only with `.team-review/guard.json` or isolated-worker events, blocking flagged files rather than masking. Full gaps (Bash unmatched, Grep not re-scanned after write, non-Gap fail-open, no read guard in `codebase-map`) are tracked in [Secrets & Masking](secrets-and-masking.md#secretlint-boundary-models-mcp-cli-and-plugins).

## Where no model enters

- [01 · `list_files`](../steps/01-list-files.md): `file_inventory.py` writes path, size, hash, and language with zero model imports.
- [02 · `read_code`](../steps/02-read-code.md): `snapshot.read_project` and `write_reading` invoke no model subcommands (`search --embedding-result`, `meta-upsert` run only post-pipeline).
- [03 · `recognize_stack`](../steps/03-recognize-stack.md): runs pinned `stack-analyser` with zero model imports (reads offline-built registry data above).
- [04 · `find_modules`](../steps/04-find-modules.md) (apart from `ui.json`, module proposals, and shipped registry categories): `premap/`, `module_derive.py`, `build_units.py`, `module_taxonomy.py`, `technologies.py`, and `modules.py` call no model ("model" in pre-map/plan means the build tools' model).
- [05 · `find_entry_points`](../steps/05-find-entry-points.md): `entry_points/` imports no model; registry shape rules carry `source: registro`.
- [06 · `link_calls`](../steps/06-link-calls.md): "engine" means SCIP/CSS call-resolution analyzers (`engine_tools.py`); "evidence model" is a data model.
- [07 · `run_and_observe`](../steps/07-run-and-observe.md) (apart from `commands` task, `ui.json`, and assistant commands): observers, Playwright/WebKitGTK exploration, and `observed_entries.py` call no model (`login_wall.cjs` notes Mozilla Fathom was evaluated and rejected).
- [08 · `assemble_graph`](../steps/08-assemble-graph.md) (apart from reading recorded `flow-rules.json` in `AssembleGraph.routes`): `AssembleGraph.run` aggregates deterministic module, edge, and step records.
- **Post-pipeline readers & helpers:** `visual.py`, `flows.py`, `flow_paths.py`, `system_map.py`, `system_brief.py`, `system_levels.py`, `http_wrappers.py`, `semantic_map.py`, `scope_planner.py`, `context_packet.py`, `retrieval.py`, `comment_rewriter.py`, `rewrite_comments.py`, `doc_review.py`, `review_experience.py`, `review_roster.py`, and `composition.py` import neither `engines` nor `llm_orchestrator`.
- **App, MCP, hooks & dependencies:** `engines.probe` sends only a random word; `App._record` writes revisions as `daodan`; only a person answers `egress.reply`; `visual.py` live actions and `--hook` start no model; `secret_mask` is rule-based; ADR 2026-11-07 keeps viewer drill-down/filtering at zero model calls (unverified in `viewer/`); `pyproject.toml` lists no LLM SDK.

## Contract departures

Departures from [`docs/specs/architettura.md`](../../specs/architettura.md) across model and masking boundaries:

- **Secretlint coverage («Servizi comuni»):** `snapshot.py edit-impact`, explorer live routes, `.daodan` export, and direct plugin worker reads bypass Secretlint (`review_guard` blocks files instead of masking). *(Note: `context_packet.persist_packet`, `source_reader.main`, and `ui_context._EngineUIModel` now pass Secretlint fail-closed.)*
- **Model provenance («Provenienza e stato»):** rule-derived links (`visual._link_relations`), model-chosen entry kinds in path cards and envelope flows (`flow_paths._inventory`, `visual._flows`), traced flows, system-map records, flow cards, and Meta-Code cards lose model provenance; `project_rows.from_envelope` writes `proposed` and `ui` as `analysis`; `registry_build.build` drops `by: model` and attributes model-proposed categories to `by: catalog`.
- **No silent grade promotion («Identità e storia»):** `visual._link_relations` emits links from model-written rules as `confirmed`, and `visual._ui_nodes` emits the UI model's app-uses-module relation as `confirmed`.
- **Tool-only route union («Chiamate HTTP e punti di connessione»):** `AssembleGraph.routes` applies model-written `flow-rules.json` alongside tool routes.
- **`commands` task scope («Lo strumento configurato per i compiti `commands` e `runnable`»):** `delegated_tasks.commands.ASKED` asks only starts and tests (not builds/preparations/debug), `_module` omits module edges, and file-pick runs only above 24,000 characters.
- **Human-only preselection («Strumenti nativi, Noir e sorgenti dedicate»):** an MCP assistant can pass `run_commands='preselected'` without a mechanical human gate.
- **Human-named system map («Che cos'è un nodo»):** `system_map.record` stores model-authored names as `accepted` with no provenance field.
- **Registry model scope («Le tecnologie come nodi»):** names model provenance for types only, while code also takes names, kinds, sites, and categories from model records.
- **Engine-agnostic steps («Principi» 3):** `ui_context.ensure` inside `find_modules` instantiates `LlamaServerModel` directly.
- **No silent drops («Principi» 7 & «Superfici attive»):** `dynamic.app.plan` drops `no_ui` starts with no gap, and `ui.json` targets override registry surfaces.
