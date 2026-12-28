# Call models on complete evidence with minimal verifiable context in one forward analysis

- **Status:** Proposed
- **Date:** 2026-12-27

## Context

Static parsers, official build tools, compiler indexers, framework route readers and isolated runtime
recorders gather exact facts across an analysis, while a language model can classify ambiguous module
roles and interfaces, propose missing launch plans or cross-boundary link rules, and synthesise grounded
system maps and documentation cards.

Asking the static classification questions immediately after module discovery leaves the model blind to
the cross-module call graph, the indexed package-usage facts and the framework routes and pages extracted
right afterwards. In consequence, interface detection receives raw file excerpts without the build tools'
extracted start commands or the discovered pages, module runnability runs on incomplete rows and is
invalidated and asked a second time once entry points arrive, technology review runs dozens of calls
without knowing which module files import a single-file package declaration, and six-field host rows carry
neither the call expression nor its constant bindings. Later in graph assembly, arbitrary list caps, fixed
top-of-file line slices, inlined Python docstrings, single-flow sequential turns and unranked symbol
batches either truncate terminal store writes or waste turns and prompt-cache prefixes. Conversely,
measured on recorded runs, repeating the static classifications after runtime observation gives the model
nothing new that deterministic tools cannot write by themselves.

The guiding rule is **complete graph, essential context, verifiable answer**, ordered by five priorities:
(1) completeness of the recorded graph, preserving all tool evidence, gaps and conflicts on disk;
(2) correctness, with every edge built by deterministic code carrying provenance and every model output
checked against closed schemas, exact `path:line` citations or container outcomes;
(3) efficacy, calling the model only once the static or runtime evidence needed to decide is complete;
(4) efficiency, projecting the smallest sufficient context with named graph, slicing, coverage and
positional-layout algorithms; and (5) empirical measurement after those structural defects are removed.

## Decision

Keep a single forward analysis pass and concentrate language-model calls into three evidence-complete
points, feeding each call a bounded, non-destructive projection of the full graph (`daodan/core/pipeline/__init__.py`,
`daodan/core/graph_algorithms.py`, `daodan/core/technologies.py`, `daodan/core/ui_context.py`,
`daodan/core/delegated_tasks/`, `daodan/core/graph_consolidation.py`).

Today the code already carries the shared Mukade turn (`delegated_tasks.turn`), the omission-safe UI
contract (`ui_context.proposed_starts`, `dynamic.app.plan`), the coherent-exclusion check in
`runnable.units`, the engine-aware UI cache key (`ui_context._inputs_digest`) and the separation of
supplied link rules from analysis-requested rules (`graph_consolidation._current_rules`, `flows.load_rules`).
The remaining points below are proposed and, once implemented, replace the module-step placement in
[Run configured AI profiles across non-mechanical pipeline steps](2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md).

- **Preserve the complete graph on disk and make module discovery purely mechanical.** `ListFiles`,
  `ReadCode`, `RecognizeStack`, `FindModules`, `LinkCalls` and `CheckDependencies` invoke no language
  model. `FindModules.run` writes `premap.json`, `modules.json` and `technologies.json` with all gaps and
  source conflicts intact. In `technologies.runtime_stack`, cross-reference declared packages against
  `engine_pass.indexed_dependencies` deterministically without mutating `technologies.json`.
- **Ask static classification questions once at the end of `FindEntryPoints.run` (including
  `discovery_only` runs, skipped on `fast_scan=True`).**
  - `classify_entry_shapes` records the digest of classified syntax shapes so
    `graph_consolidation.consolidate_links` never repeats the call when shapes are unchanged.
  - `runnable.ensure` runs once over the enriched module graph (`imports` and `calls` edges when
    `LinkCalls` ran) and the discovered entry points, keeping declared `starts` and image plans separate
    from web pages so pages cannot evict start processes; `module_commands.ensure` reuses that record.
  - `ui_context.build_packet` includes `premap.json` start facts, recognized window and desktop-entry
    surfaces, condensed module edges and per-folder route/page counts, adding file slices only for
    candidate modules that still lack a start.
  - `stack_review.ensure` and the review of service addresses run here too, each with the context and
    the question its experiment chooses: for the stack, questions built from the technologies the
    tools miss, with the evidence of the deterministic index cross-check; for addresses, the call with
    the lines that declare the interpolated names and the values of configuration files. The answer
    on addresses is shown to the person: today only the MCP stack tool and the command line return it.
  - The kind `runnable` gives a module is right in 87% to 89% of the answers on the rows of the container,
    against 75% to 79% without it, so its question stays as it is.
  - `compose_services.ensure` runs here too. It reads what Compose resolved and the names of the modules,
    so the later place changes nothing in its question.
- **Keep every model task and measure its request.** The owner's rule of 27 December 2026: that a
  model answers a task is not in question. A measure never ends in removing a task: it compares
  variants of context and of question on the same projects, with the rule written before the counts,
  and the variant that recovers the most verified facts with no false addition becomes the request.
  When none beats the tools alone, another variant is tried.
- **Gate operational planning and never re-ask static classifications after Kiri.** In `RunAndObserve`,
  `module_commands.ensure` skips the initial call for modules whose declared goals already have verified
  `ready` recipes, orders remaining operational subgraphs with `graph_algorithms.least_cost` (0-1 BFS),
  and runs `module_commands.revise` only on real Kiri failures. Deterministic tools record what a run
  settles: `visual._ui_nodes` emits no `applicazione` node for an explored page with neither controls nor
  a window, and `technologies.reviewed_modules` surfaces a current-revision `ready` root start alongside
  the static `runnable` verdict without rewriting `runnable-box.json`.
- **Select and order prompt context with four named algorithms and strict verification.**
  - *Tarjan SCC + BFS / 0-1 BFS* (`strongly_connected_components`, `lexicographical_topological_sort`,
    `closure` / `reach_counts`, `breadth_first_search`, `least_cost` in `daodan/core/graph_algorithms.py`):
    condense cycles, trace the minimal witness spine from entry through frontier to terminal `effect`
    (`scrive store:*`) with uncertain edges as barriers instead of truncating `flow["edges"][:16]`, and
    generate Meta-Code symbol cards bottom-up (callees before callers, passing 1-hop verified callee
    `purpose`).
  - *1-hop program slicing* (`languages/_treesitter.py`, `semantic_store._slice_names`): extract the
    enclosing symbol around a target `site` together with the 1-hop definitions and constants it
    references, never blind top-of-file ranges (`1..160`).
  - *Budgeted Maximum Coverage* (`budgeted_maximum_coverage` in `daodan/core/graph_algorithms.py`,
    Khuller, Moss & Naor 1999): greedily maximise uncovered facts per character/token across modules,
    wrapper-grouped route gaps, UI snippets and resource-grouped `flow_paths` batches (replacing 16
    single-flow sequential turns with 1–2 grouped calls).
  - *U-shaped positional layout and cache-stable prefixes*: keep `SYSTEM` instructions and closed JSON
    Schemas invariant across calls (removing `flows.__doc__` from user prompts); place deterministic tool
    facts and condensed graph structure at the start of the user message, supporting code slices in the
    middle, and the closed question with citable IDs and `path:line` verification rules at the end.
- **Bypass every model overlay when AI is disabled.** Keep supplied rules separate from analysis-asked
  rules in `flow-rules.json`, ignore all model records and rules when no profile is active, and keep
  `CheckDependencies` strictly on raw tool facts.

## Alternatives considered

- **Keep static classifiers in `FindModules.run`:** rejected because `LinkCalls` edges, indexed package
  references and `FindEntryPoints` routes/pages are unavailable there, causing blind prompts and duplicate
  `runnable` calls before `RunAndObserve`.
- **Turn a model task off when a measure finds no gain:** rejected by the owner. The measure of the four
  calls made at module discovery showed defects of the request, not of the model: the stack questions
  held none of the missing technologies and the address review sent six fields with no code.
- **Re-examine static classifications with a model after Kiri:** rejected; on 18 projects with 210 recorded
  starts, deterministic tools settle runnability and UI presence alone, records hold no package or sited
  host trace, and UI typing failed to justify a prototype.
- **Fixed positional slices (`[:24]`, `[:25]`, `1..160`, `edges[:16]`) or generic prompt compression:**
  rejected because blind cuts drop terminal effects and target call sites, while generic text compression
  degrades code accuracy and breaks prompt caching.
- **Two full analysis passes by default:** kept as an explicit comparison baseline; a single forward pass
  with complete static evidence at `FindEntryPoints` avoids pass-coordination overhead first.

## Consequences

- `FindModules` becomes as mechanical and deterministic as `ListFiles`, `ReadCode`, `RecognizeStack`,
  `LinkCalls` and `CheckDependencies`; runs stopping before `FindEntryPoints` make zero model calls, while
  `discovery_only` runs still receive static classifications at `FindEntryPoints`.
- `runnable` and `classify_entry_shapes` execute at most once per snapshot and profile, `module_commands`
  makes zero calls when deterministic evidence already settles a module, `stack_review` makes none on a
  module with no verifiable question, and
  `AssembleGraph` flow reviews collapse from up to 16 sequential turns into grouped batches with higher cache reuse.
- `daodan/core/graph_algorithms.py` and `docs/architecture/algorithms.md` gain one shared implementation
  of `budgeted_maximum_coverage`.
- As in any single forward pass, observations made during `RunAndObserve` cannot retroactively add a
  missed launch to the already executed container run without human selection on a subsequent run.

## Evidence

- [Proposed specification and acceptance cases](../specs/proposed/ia-revisione-cumulativa.md) ·
  [Implementation plan](../plans/ia-revisione-cumulativa.md)
- [Zero-AI baseline across the reference corpus](../../benchmarks/step4-baseline/README.md)
- [What the four model calls at module discovery are worth](../../benchmarks/step4-value/README.md#result)
- [What a run leaves to a model](../../benchmarks/run-review/README.md#result)
- [Which stack errors reached the model](../../benchmarks/stack-review/README.md#which-errors-reach-the-model)
- [Literature surveys](../research/README.md): [graphs for context](../research/context-graph-literature.md)
  (*DocAgent*, *DraCo*, *GraphCoder*, *Hierarchical Context Pruning*, *LIDL*, *RepoScope*, *RepoAtlas*),
  [context cost](../research/context-cost-literature.md) (*TurnCost*, *Don't Break the Cache*, *Sam-Bodden*),
  [prompt design](../research/prompt-design-literature.md) (*Lost in the Middle*, *ManyIFEval*, *Huang et al.*, *ALCE*)
- [Shared graph algorithms](../architecture/algorithms.md)

## Related

- [Run configured AI profiles across non-mechanical pipeline steps](2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)
- [Let a UI model speak only for the interfaces it names](2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)
- [Share a single structured model call across analysis tasks](2026-12-27-share-structured-model-calls-across-analysis-tasks.md)
- [Give each graph algorithm one named implementation](2026-12-11-give-each-graph-algorithm-one-named-implementation.md)
- [Make every edge in deterministic code](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
- [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
- [Find addresses and connections in Daodan, not in the stack recognizer](2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md)
- [Isolate the tool baseline across two analysis passes](2026-12-27-isolate-the-tool-baseline-across-two-analysis-passes.md)
