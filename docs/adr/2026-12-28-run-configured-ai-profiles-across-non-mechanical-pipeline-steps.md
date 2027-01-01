# Run configured AI profiles across non-mechanical pipeline steps

- **Status:** Accepted
- **Date:** 2026-12-28

## Context

Static parsers, official build tools, SCIP indexers, route scanners and runtime recorders gather exact facts, while an
AI counterpart can classify module roles and ambiguous syntax entry shapes, inspect unparsed operational launchers and
task files, deduce cross-layer link rules, synthesize the whole-system map and write grounded documentation cards.

Previously, only one global engine setting was stored in `settings.sqlite`, `runnable` waited for the dynamic
observation, `module_commands` omitted unparsed operational
scripts and editor/container configs from its readable file index, and link rules, the system map and documentation
cards ran only through App post-pass hooks or manual MCP commands—leaving CLI, MCP and headless runs without in-pipeline
consolidation. At the same time, mechanical steps (`list_files`, `read_code`, `recognize_stack`, `link_calls` and
`check_dependencies`) and human execution approval must remain strictly deterministic and free of model guesses.

Step 4 used to ask four questions in every pass. Measured against the references, two gave nothing a person or a later
step could use: `hosts` had no reader in the map, the App or a later step, and none of the questions of `stack_review`
was about one of the 638 technologies the tools leave out.

## Decision

- **Named AI profiles and pre-analysis selection** (`daodan/core/engines.py`, `daodan/core/app.py`,
  `viewer/app/engine-form.tsx`, `viewer/app/repository-screen.tsx`). `settings.sqlite` stores named profiles in
  `profiles` (keeping `setting` synchronized for the `default` profile and isolating remote API keys in the system
  keyring as `openai-api-key` for `default` and `openai-api-key:<profile_id>` for named profiles) and catalogs them
  together with Mukade `endpoints.json` profiles and selectable Vago local harnesses. On first use with zero profiles,
  the App prompts the person to configure a profile before starting an analysis; before every `App.select` or
  `App.retry`, the person chooses which profile runs. CLI and MCP select a profile with `--profile` or `DAODAN_PROFILE`
  (`delegated_tasks.raw_setting`, `mcp_server._mcp_task_environment`, `resolve_edges.main`). With no profile or engine
  configured anywhere, every AI touchpoint remains a declared `stub` and sends nothing.
- **Static mechanical steps make zero model calls.** Steps 1 (`list_files`), 2 (`read_code`), 3 (`recognize_stack`),
  5 (`link_calls`) and 9 (`check_dependencies`) invoke no language model. Step 9 reads only raw `technologies.json` and
  indexer/runtime dependency facts, never model overlays.
- **Step 4 (`find_modules`) classifies the modules, says which one each Compose service starts, finds the interfaces, and
  asks nothing else** (`FindModules.TASKS = ("runnable", "compose_services")`, `technologies.runtime_stack`,
  `mcp_service.MapService.modules`, `app_view.premap`, `visual.build_envelope`). `FindModules.run` executes `runnable`
  (`runnable-box.json`, reused by Step 7 without a second call), `compose_services` (`compose-services-box.json`,
  [its decision](2026-12-28-ask-a-model-which-module-each-compose-service-starts.md)) and `ui_context.ensure`. Read-time
  views overlay module category, kind, surfaces, `runnable`, AI description and UI targets with `provenance: "model"`, while
  leaving `technologies.json` untouched on disk. `visual.build_envelope` alone draws the relation of a module to its Compose
  service, with `generators: ["model"]`.
- **`hosts` and `stack_review` run only on request** (`daodan delegate hosts`, `daodan delegate stack_review`). No step asks
  them, whatever the settings, and no view reads `hosts-box.json` or `stack-review-box.json`: a record that an earlier
  version left has no effect.
- **The four calls of step 4 stay, and what is measured is how to ask** (the owner, 27 December 2026): «Non dobbiamo
  concentrarci sul dire sì no, ma sul capire cosa dare e come porre la richiesta all'AI per avere il miglior risultato
  possibile.» A call that gives too little gets other facts or another question, each variant measured against the one
  before, and no measure removes a call. `hosts` and `stack_review` come back into the analysis with the request their
  experiments choose: for the hosts the code of the call, its configuration and what a run contacts, for the stack the
  missing technologies with the evidence of the index.

  **Example.** The shop's code builds an address from two settings, and the host review saw only the file and the line:
  its answer added no service. Until a variant that gives the model the call and the two settings is measured, the
  analysis does not ask the review, and the map shows only what the shop's files declare.
- **Step 7 (`run_and_observe`) indexes every non-source operational file for bounded reading**
  (`daodan/core/delegated_tasks/module_commands.py`, `_operational_files`). `FILES:` lists unparsed
  scripts (`.bat`, `.cmd`, `.ps1`, extensionless launchers), editor launch/task configs (`.vscode/tasks.json`,
  `launch.json`), `.devcontainer/*`, `Dockerfile*`, `*.service`, `.builds/*.yml` and sibling operational files not
  already covered by `README`, `PROSE`, `CI`, `NODES` or `MANIFESTS`, and marks them whole-file readable in a second
  turn while withholding private `.env` values. Every model-planned or revised command stays `proposto` (`by:
  "assistant"`) and never runs in Kiri without human selection.
- **Step 6 (`find_entry_points`) and Step 8 (`assemble_graph`) consolidate flows, the system map and cards inside full
  passes** (`daodan/core/graph_consolidation.py`, skipped on `fast_scan=True`). `FindEntryPoints.run` classifies unknown
  syntax entry shapes into `flow-rules.json` (`ingresso` rules with `source: "modello"`). `AssembleGraph.run`
  consolidates cross-module `flow-rules.json` (`consolidate_links`, validated by `flows.validate_rules`) before
  `AssembleGraph.routes` computes the route union, then verifies event paths and the whole-system map
  (`consolidate_system_map` → `entry-reviews.sqlite`, `system-map.json`) and generates grounded Flow Cards
  (`flow-cards.json`, every non-empty line checked against an exact step `path:line` by `flows.check_card`) and
  Meta-Code symbol cards (`cards.sqlite`, checked by `card_store.validate_card` and bound to snapshot digests via
  `semantic_store.upsert_meta_cards`).

## Alternatives considered

- **Keep `hosts` and `stack_review` in every pass as they ask today:** rejected on the measure. Up to 64 calls a project
  corrected nothing.
- **Remove the two calls:** rejected by the owner. A weak answer says the request is wrong, not that the question is
  useless.
- **Ask them again at once, as before:** the owner chose to wait for the new request.
- **Overwrite `technologies.json` with a model's suggestions:** rejected because Step 9 dependency security must never
  evaluate unverified model guesses as declared packages.
- **Keep link rules, system map and cards only in `App._follow` or external MCP plugins:** rejected because CLI and MCP
  pipeline runs would assemble incomplete route unions and miss `system-map.json`, `flow-cards.json` and `cards.sqlite`,
  and harnesses running with `--no-tools` could not participate.
- **Let model-proposed commands auto-execute in Kiri:** rejected; command proposals remain `proposto` and require human
  selection ([Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)).

## Consequences

- With a model the modules keep their kind and the map its interfaces. The review marks and the suggested technologies are
  gone from the map, the App and `codebase_map_stack`.
- The kind that `runnable` gives stays as it is. With the facts of the container it is right on 87 to 89% of the modules,
  over the 80% of the rule, and on 75 to 79% with no container.
- App, CLI and MCP runs share the same multi-profile engine catalog and produce consolidated module metadata, joined
  route links, `system-map.json`, `flow-cards.json` and `cards.sqlite` in one full pass whenever a profile is selected.
- `App._follow` reuses fresh `flow-rules.json`, `system-map.json` and cards written by Step 8 without duplicate model
  calls.
- Unconfigured environments remain 100% offline and deterministic (`stub` records with explicit gaps), and Steps 1, 2,
  3, 5 and 9 remain purely mechanical.
- The detached CLI scopes its profile to the whole pass and restores the previous selection on exit.
  Graph assembly continues if optional model work fails. Each warning reports the exception type and
  a recovery action without exposing the underlying diagnostic.
- The snapshot reader verifies and masks source before a card receives its excerpt. Each symbol keeps
  its own line range even when the reader combines adjacent selections or returns the entire file.
- AI-guided interactive UI exploration in Step 7 (`dynamic/ui_session.py`) stays deferred to its dedicated wave.

## Evidence

- [What the four model calls of step 4 are worth](../../benchmarks/step4-value/README.md), with and without the container
- [Which module does each service start](../../benchmarks/service-modules/README.md)
- [AI touchpoints](../architecture/services/ai-touchpoints.md)
- [04 · `find_modules`](../architecture/steps/04-find-modules.md),
  [06 · `find_entry_points`](../architecture/steps/06-find-entry-points.md),
  [07 · `run_and_observe`](../architecture/steps/07-run-and-observe.md),
  [08 · `assemble_graph`](../architecture/steps/08-assemble-graph.md)
- [`tests/test_ai_consolidation.py`](../../tests/test_ai_consolidation.py),
  [`tests/test_codebase_map_pipeline.py`](../../tests/test_codebase_map_pipeline.py),
  [`tests/test_codebase_map_app.py`](../../tests/test_codebase_map_app.py)

## Related

- [Call every model through Mukade CLI and discover harnesses with Vago CLI](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)
- [Let the commands model choose from an index of files what it reads](2026-12-04-let-the-commands-model-choose-from-an-index-what-it-reads.md)
- [Ask a model which module each Compose service starts, and draw the answer as a relation](2026-12-28-ask-a-model-which-module-each-compose-service-starts.md)
- [Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
- [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
