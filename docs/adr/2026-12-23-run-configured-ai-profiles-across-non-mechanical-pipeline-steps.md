# Run configured AI profiles across non-mechanical pipeline steps

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

Static parsers, official build tools, SCIP indexers, route scanners and runtime recorders gather exact facts, while an
AI counterpart can classify module roles and ambiguous syntax entry shapes, inspect unparsed operational launchers and
task files, deduce cross-layer link rules, synthesize the whole-system map and write grounded documentation cards.

Previously, only one global engine setting was stored in `settings.sqlite`, `runnable` waited for the dynamic
observation, `stack_review` capped module calls at four per snapshot, `module_commands` omitted unparsed operational
scripts and editor/container configs from its readable file index, and link rules, the system map and documentation
cards ran only through App post-pass hooks or manual MCP commands—leaving CLI, MCP and headless runs without in-pipeline
consolidation. At the same time, mechanical steps (`list_files`, `read_code`, `recognize_stack`, `link_calls` and
`check_dependencies`) and human execution approval must remain strictly deterministic and free of model guesses.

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
- **Step 4 (`find_modules`) classifies and consolidates without mutating raw declarations**
  (`FindModules.TASKS = ("hosts", "stack_review", "runnable")`, `stack_review.CALLS = 64`,
  `technologies.runtime_stack`, `mcp_service.MapService.modules`, `app_view.premap`, `visual.build_envelope`).
  `FindModules.run` executes `hosts`, `stack_review` and `runnable` (`runnable-box.json`, reused by Step 7 without a
  second call) alongside `ui_context.ensure`. Read-time views overlay module category, kind, surfaces, `runnable`, AI
  description, technology scopes, challenged declarations, suggested cataloged technologies (`status: "inferred"`,
  `provenance: "model"`) and UI targets while leaving `technologies.json` untouched on disk.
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

- **Overwrite `technologies.json` with `stack_review` suggestions:** rejected because Step 9 dependency security must
  never evaluate unverified model guesses as declared packages, and `stack_review` receipts bind to raw
  `technologies.json`.
- **Keep link rules, system map and cards only in `App._follow` or external MCP plugins:** rejected because CLI and MCP
  pipeline runs would assemble incomplete route unions and miss `system-map.json`, `flow-cards.json` and `cards.sqlite`,
  and harnesses running with `--no-tools` could not participate.
- **Let model-proposed commands auto-execute in Kiri:** rejected; command proposals remain `proposto` and require human
  selection ([Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)).

## Consequences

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
