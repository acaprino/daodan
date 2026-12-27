# Run configured AI profiles across non-mechanical pipeline steps

- **Status:** Accepted
- **Date:** 2026-12-27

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

Step 8 used to ask for link rules, event paths, the system map and the cards. [Measured on two
projects](../../benchmarks/map-synthesis/README.md#result), the 160 statements of the cards were all true. The link rules
gave no edge of their own in 12 repetitions. The map came out in 3 of 12 and 6 of its 41 arrows were false.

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
- **Step 4 (`find_modules`) classifies the modules and finds the interfaces, and asks nothing else**
  (`FindModules.TASKS = ("runnable",)`, `technologies.runtime_stack`, `mcp_service.MapService.modules`, `app_view.premap`,
  `visual.build_envelope`). `FindModules.run` executes `runnable` (`runnable-box.json`, reused by Step 7 without a second
  call) and `ui_context.ensure`. Read-time views overlay module category, kind, surfaces, `runnable`, AI description and UI
  targets, with `provenance: "model"`, while leaving `technologies.json` untouched on disk.
- **`hosts` and `stack_review` run only on request** (`daodan delegate hosts`, `daodan delegate stack_review`). No step asks
  them, whatever the settings, and no view reads `hosts-box.json` or `stack-review-box.json`: a record that an earlier
  version left has no effect. Asking `stack_review` again in a pass is a new decision of the owner, after the crossing of
  declared packages with the index is measured on projects with a complete index.

  **Example.** The shop was analysed with an earlier version, which suggested Redis for its API. After the update the map
  shows only the technologies its files declare, and the next analysis asks the model for the modules and the interfaces.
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
  drops the model's rules that are no longer valid (`consolidate_links`) before `AssembleGraph.routes` computes the
  route union, then generates grounded Flow Cards
  (`flow-cards.json`, every non-empty line checked against an exact step `path:line` by `flows.check_card`) and
  Meta-Code symbol cards (`cards.sqlite`, checked by `card_store.validate_card` and bound to snapshot digests via
  `semantic_store.upsert_meta_cards`).
- **Link rules, event paths and the system map are asked only by a person** (`AssembleGraph.SYNTHESIS = ("cards",)`,
  `App._follow` with `ask=False`). No analysis asks them, whatever the settings. A person asks for the links with
  «Collega le chiamate» in the App, and for the links and the map from an assistant with Daodan's tools. What was
  recorded and is still valid stays in the map. Adding `"links"` or `"system_map"` to `SYNTHESIS` asks them again in
  a pass: it is a decision of the owner, after the corrections in the
  [plan](../plans/ia-revisione-cumulativa.md) pass the rule of the same measure.

  **Example.** The shop is analysed with a model configured. The map shows the calls the tools resolved and the cards
  the model wrote. A checkout call that no tool joins to its route stays in the gaps until the person presses
  «Collega le chiamate».

## Alternatives considered

- **Keep `hosts` and `stack_review` in every pass:** rejected on the measure. Up to 64 calls a project corrected nothing.
- **Delete the two tasks:** the benchmarks replay their questions, and the crossing with the index may give `stack_review`
  evidence worth a judgement.
- **Overwrite `technologies.json` with a model's suggestions:** rejected because Step 9 dependency security must never
  evaluate unverified model guesses as declared packages.
- **Keep the cards only in `App._follow` or external MCP plugins:** rejected because CLI and MCP pipeline runs would miss
  `flow-cards.json` and `cards.sqlite`, and harnesses running with `--no-tools` could not participate.
- **Keep the link rules and the system map in every pass until they are corrected:** rejected on the measure. They and the
  event paths take more than half of the tokens of step 8, and the map can show false arrows.
- **Switch them off in step 8 and leave the App to ask by itself:** rejected. The App would do the same work after each
  analysis, in longer sessions.
- **Delete the two functions:** the benchmark replays them, and the plan corrects them before a new measure.
- **Let model-proposed commands auto-execute in Kiri:** rejected; command proposals remain `proposto` and require human
  selection ([Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)).

## Consequences

- With a model the modules keep their kind and the map its interfaces. The review marks and the suggested technologies are
  gone from the map, the App and `codebase_map_stack`.
- The kind that `runnable` gives stays as it is: 75 to 79% right with no container, under the 80% of the rule, and 86 to
  90% on the rows that hold one module. A run in the container has to settle it before a redesign.
- App, CLI and MCP runs share the same multi-profile engine catalog and produce consolidated module metadata,
  `flow-cards.json` and `cards.sqlite` in one full pass whenever a profile is selected.
- A new analysis has no system map until someone asks for one, and a link that needs a rule stays a gap. The levels of the
  map that read `system-map.json` stay empty until then.
- `App._follow` reads the rules and the map recorded before and reuses the fresh cards of Step 8, without duplicate
  model calls. What a person asks for is recorded in the project file when the engine ends, so the map shows it at once.
- Unconfigured environments remain 100% offline and deterministic (`stub` records with explicit gaps), and Steps 1, 2,
  3, 5 and 9 remain purely mechanical.
- The detached CLI scopes its profile to the whole pass and restores the previous selection on exit.
  Graph assembly continues if optional model work fails. Each warning reports the exception type and
  a recovery action without exposing the underlying diagnostic.
- The snapshot reader verifies and masks source before a card receives its excerpt. Each symbol keeps
  its own line range even when the reader combines adjacent selections or returns the entire file.
- AI-guided interactive UI exploration in Step 7 (`dynamic/ui_session.py`) stays deferred to its dedicated wave.

## Evidence

- [What the four model calls of step 4 are worth](../../benchmarks/step4-value/README.md): measured with no container
- [What the synthesis of step 8 adds](../../benchmarks/map-synthesis/README.md#result)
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
- [Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
- [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
