# Run independent checks within the selected analysis steps

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

The analysis once ran six steps named `stack`, `scan`, `parse`, `analyze`, `dynamic` and `union`. Their order was
inconsistent: `scan` held the build model together with routes and events, and `stack` ran after `scan`, which needed
its result. Steps carried too many tasks, rediscovered each other's facts and grew case-specific code.

Two facts cannot be written where they are first established. The edges between modules read the symbols of the
reading and the edge store, which `link_calls` and `run_and_observe` write after `find_modules` has written the
modules. The assembled graph gathers what every other step left, so a record of its own would be a second copy of
facts whose owners already store them.

A package may be selected in a lockfile, restored into a workspace or identified only during indexing. Whether
a person chooses to run tests or the HTTP linker can match a route has no bearing on the version in that
workspace. Advisories can also change while all project inputs remain identical.

## Decision

- The analysis has nine steps with stable semantic ids, used by code, events, the journal and the App: `list_files`,
  `read_code`, `recognize_stack`, `find_modules`, `link_calls`, `find_entry_points`, `run_and_observe`,
  `assemble_graph`, `check_dependencies` (`pipeline.IDS` in `daodan/core/pipeline/__init__.py`). The numbers 1 to 9
  are presentation order only. `list_files` and `read_code` write the snapshot in `snapshot.read_project`; the other seven are `pipeline.STEPS`.
- One competence per step and one owner per fact. A step never rediscovers what an earlier step established: it
  reads that step's record. Where the owner could not establish a fact, the step that needs it uses a fallback and
  writes the fallback beside the datum.
- Every step declares `NAME`, `INPUTS` (the optional ones in `OPTIONAL`) and `PRODUCTS`, from which `OUTPUTS` is
  derived (`pipeline/contracts.py`, `Step`); `EXECUTES`, `WITHOUT`, `DISCOVERY` and `AFTER_FAILURE` are declared
  where they differ from their defaults. A failure the step foresees (`StepFailed`) stops dependent work and records
  a cause and remedy. An unexpected error propagates when `WITHOUT` is `None`. Otherwise the runner logs `WITHOUT`
  as the remedy and continues.
  One orchestrator, `pipeline.run`, runs the steps in order. It skips steps 3, 4 and 6 when their
  records are fresh (`pipeline._fresh`, `step.skipped`); steps 5 and 7 skip per analyzer.
  After a blocking failure, the runner keeps the independent services listed in
  `AFTER_FAILURE` in their original order within the selected steps. In the v1 catalog,
  `after_failure` names the first successor and `continuations` lists them all.
  Both the batch runner and the stepwise session use the same policy.
- Link calls before finding entry points so that a desktop handler can use the current index.
  A route reader needs no edge. If step 5 fails, continue with step 6 and step 9 when selected.
  After a blocking failure at step 6, 7 or 8, run step 9 when selected.
  A failed prerequisite never enables a new command. The original error remains visible,
  including an unexpected exception propagated after those checks. An interruption
  stops the run immediately. A slice ending before the check never starts it.
- Nothing left undone is silent. Every `warning` or `error` event carries a `cause` and a `remedy`: `events.Bus.emit`
  raises without them. Everything a step could not do is a gap with its cause, and its remedy where the code knows
  one.
- Catalog gating fails open. `router.CatalogRouter.select` passes every candidate source when the upstream
  recognizer did not run (`detected is None`). A source the catalog does not name always passes. This holds for the
  build-tool sources of `find_modules` (`premap._chosen`, `daodan/data/build-tools.json`) and for the framework
  sources of `find_entry_points` (`registry_build.READERS`).
- The module graph (`modules.json`) has two writes, both by `daodan/core/modules.py`:
  - `find_modules` writes its structure (`modules.ensure_structure` with the pre-map's units
    and the shared inventory): the modules and their members, with no symbol read and no `imports` or `calls` edge, marked
    `structure_only`;
  - `modules.ensure_graph`, which every reader of the whole graph calls, adds the `imports` and `calls` edges
    (`modules._complete`); on a missing or stale graph it derives the whole graph first (`modules.write_graph`). The
    first caller after the reading or the edge store changes writes them (`modules.graph_state`: `logical_digest`,
    `_edges_stamp`); every later caller finds them fresh and writes nothing. A write checks that the snapshot and the
    ledger did not change during the derivation, and replaces the file whole. In a full run the first caller is
    `run_and_observe` (`script_discovery.assist`), and `assemble_graph`'s call (`AssembleGraph.run`) may write them
    again after the edges a run observed; outside the pipeline it is whichever reader asks first: the MCP service,
    the envelope (`visual`), the flows, the system map or the brief.
- `assemble_graph` joins what the other steps wrote and writes no record of its own. The graph is the envelope
  (`visual.build_envelope`), built on request from the owners' records; persistence is the project's `.daodan` file.
  The step reports, as `gap` events of the journal, what the graph does not hold, and ends with `graph.ready` or
  `graph.failed`; its verdict (`ready`, `partial`, `failed`) goes into `engine-report.json` (`assembly`,
  `complete`). `pipeline.runtime` reads the runtime gaps from the journal, between the last two
  `graph.ready`/`graph.failed` events.
- The static links are computed once per input and shared: `flows.cached_links` writes `flow-links.json`, keyed by
  `LINKS_SCHEMA`, the digest of the link readers (`_links_reader_digest`), the recorded link rules, the inputs' stamp
  and the fingerprints of the analyzers' adapters (`flows._links_key`, `engine_pass.adapter_fingerprint`). Whichever
  caller needs them first (`AssembleGraph.routes` in a run; outside it `visual._flows`, the system map, the brief,
  `flow_paths` or the MCP service) writes it; the others read it.
- `check_dependencies` owns the security verdict. In a full pass it follows assembly. A discovery-only pass
  runs steps 3, 4 and 6 and 9. Both use the same local catalog and the same recorded inputs. The check reads step 4's
  records (the pre-map and the module technologies) and the installed distributions and external package coordinates
  that step 5's indexes recorded in the edge store (`CheckDependencies.INPUTS`, `engine_pass.indexed_dependencies`).
  Step 7 is optional. Neither a route join nor a successful graph verdict is required. Only step 9 replaces
  `security.json` beside the manifest.
- `check_dependencies` decides nothing before an install. Refusing a known malicious release before its install is
  the decision of the producer that reads the lock
  ([Refuse known malicious releases through the producer, before dependency code runs](2026-12-19-refuse-known-malicious-releases-through-the-producer-before-dependency-code-runs.md));
  its gaps reach this step as inventory gaps.

## Alternatives considered

- Run the check inside module discovery. The Python indexer may still add installed distributions.
- Run the check inside HTTP linking or the optional observer. Either can leave a complete inventory unchecked.
- Wait for a complete inventory before reporting. A failed restore would hide the packages already known.
- Find entry points before the index. This prevents the binder from using the current edges.
- Stop every step on an unavailable graph. The last security record could then describe another pass.
- Keep the six steps: rejected; `scan` mixed the build model with entry points, and the stack came after the step
  that needed it.
- Make `list_files` and `read_code` steps of the orchestrator: not done; their callers keep `snapshot.read_project`,
  and the plan reports their state from the snapshot header.
- The module edges in `find_modules`: rejected; the edge store is not written yet at that step.
- The module edges written by one later step alone, with every reader only reading: rejected; a reader outside the
  pipeline (MCP, the App, an export) would find a graph without edges after a run that stopped before that step.
- A record of `assemble_graph`'s own: rejected; it would copy facts whose owners store them, and be one more thing to
  invalidate.

## Consequences

- The plan records coverage and findings separately from graph completeness. A missing catalog is an unavailable
  check. A partial index retains the usable evidence. A catalog update can change a result on a cache hit.
- Rechecking a saved snapshot requires neither project execution nor a new graph. The watcher can see new
  advisories but cannot discover a new installation. A new analysis refreshes the inventory.
- Journals written with the old names are read through one table, `events.LEGACY`.
- The order follows the owners: `find_entry_points` runs after `read_code`, `recognize_stack` and `find_modules`,
  because it needs symbols, frameworks and restored packages.
- With fail-open gating, a missing stack record makes every gated source run: slower, but no fact is lost.
- Steps left open by a killed process are closed as failed, with cause and remedy, by `events.close_open`.
- Build-tool recognition has two owners, a declared departure from this contract
  ([pre-map ADR](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)).
- One owner per fact holds as one owner per write: `find_modules` owns the structure of `modules.json`,
  `modules.ensure_graph` its edges, whichever reader triggers it. A reader that needs the edges calls `ensure_graph`;
  one that needs only the modules reads the structure (`ensure_structure`, `load_graph`).
- No stale assembly can survive a change in a step it reads; the cost is a re-read of the owners' records at every
  analysis.
- The cache of links is only as fresh as its key: a link reader left out of `_links_reader_digest` does not
  invalidate `flow-links.json` when it changes.
- A failure to compute the links is a `routes-unavailable` gap and stops no other report.

## Evidence

- [Failure handling in both execution modes](../../tests/test_analysis_contracts.py)
  and [the security check after a failed index](../../tests/test_findings_pipeline.py)
- [Step 09 · `check_dependencies`](../architecture/steps/09-check-dependencies.md) and
  [security integration tests](../../tests/test_security.py)

- [Pipeline orchestration](../architecture/services/pipeline-orchestration.md)
- [`pipeline-contract.md`](../specs/pipeline-contract.md), «Principles» and «The nine steps»
- [Step 04 · `find_modules`](../architecture/steps/04-find-modules.md) and
  [Step 08 · `assemble_graph`](../architecture/steps/08-assemble-graph.md)
- [`daodan/core/pipeline/__init__.py`](../../daodan/core/pipeline/__init__.py) (`_run`, `_fresh`, `AssembleGraph`,
  `runtime`), [`daodan/core/modules.py`](../../daodan/core/modules.py) (`ensure_structure`, `ensure_graph`,
  `_complete`, `graph_state`), [`daodan/core/flows.py`](../../daodan/core/flows.py) (`cached_links`, `_links_key`,
  `_links_reader_digest`)
- [`tests/test_codebase_map_pipeline.py`](../../tests/test_codebase_map_pipeline.py),
  [`tests/test_codebase_map_pipeline_modes.py`](../../tests/test_codebase_map_pipeline_modes.py)

## Related

- [Check dependencies against one verified local edition](2026-12-13-check-dependencies-against-one-verified-local-edition.md)
- [Refuse known malicious releases through the producer, before dependency code runs](2026-12-19-refuse-known-malicious-releases-through-the-producer-before-dependency-code-runs.md)
- [Compute the plan on each call and share it across the App, MCP and the CLI](2026-11-25-compute-the-plan-on-each-call-and-share-it-across-surfaces.md)
- [Recognize the stack from the inventory with Daodan's internal package](2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)
- [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)
- [Verify only selected suites before application starts](2026-12-21-verify-only-selected-suites-before-application-starts.md)
- [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
