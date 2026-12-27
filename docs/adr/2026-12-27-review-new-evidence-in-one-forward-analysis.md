# Review new evidence in one forward analysis

- **Status:** Proposed
- **Date:** 2026-12-27

## Context

A shop exposes its administration panel through a route and a separate launch. Module declarations alone
leave the interface ambiguous. Indexes and routes can establish its identity before the planner chooses
what to explore. Repeating earlier classifications without new evidence can change a decision by chance.
A second full analysis makes later observations available earlier, at the cost of coordinating two runs
and preventing one set of results from affecting the other.

## Decision

Prefer a single forward run for evaluation. This is a proposed change to the timing of module tasks and
the context available to UI detection. The accepted profile and UI decisions still describe the current
implementation. Keep their restrictions on mechanical steps, approval and model transport.

- Carry the entire selected sequence locally for both [`analysis.Session`](../../daodan/core/analysis.py)
  and batch [`pipeline`](../../daodan/core/pipeline/__init__.py) execution. A single invocation of a step
  cannot establish the end of the selected run. Keep the nine ordered steps and the v1 request boundary.
- In a full run, defer the UI, runnable, stack and host questions until step 6 has produced or reused its
  facts. Step 4 may review them when the selected analysis stops before 6. Keep steps 1, 2, 3, 5 and 9
  free of model calls. Separate the freshness of the tools from that of the answers, including the
  `_fresh` skip path. Align task declarations and optional products before adoption.
- Select each subject and question when it becomes eligible or its relevant evidence changes, including
  withdrawals and changes of ownership. Resolve deterministic joins first. Present the valid evidence to
  the model without its earlier judgment. Compare answers locally after validation.
- Publish cumulative, versioned review views. Keep tool records and historical plans under their owners.
  Reject stale answers and bypass model views when AI is disabled. A change to permissions, profile or
  contract also requires validation before reuse.
- Bind `RunAndObserve.discover_commands` and the launch plan to the view through step 6. Do not have
  [`module_commands.ensure`](../../daodan/core/delegated_tasks/module_commands.py) classify the same units
  again. After Kiri, review affected questions for step 8. Any revised command requires human selection.
- Only deterministic code builds edges. Use the existing numbered paths to synthesise the map in step 8.
  Avoid duplicate work in `App._follow`. Check dependencies from raw facts in step 9.

## Alternatives considered

- Reviewing at both 4 and 6 spends an earlier call on facts the indexers and route readers do not consume.
- Reviewing every subject at each checkpoint can reveal missed dependencies but repeats unchanged questions.
  Retain it as a comparison for the selection rule.
- Two full passes can recover opportunities that only become visible after observing a first run. Measure
  this gain against the cost of isolating, scheduling and resuming both passes.

## Consequences

The planner cannot benefit retroactively from observations made after the launch. A missed launch may
need a later human decision. The selection rule can also miss a relevant fact. Compare against exhaustive
review on recorded inputs and count lost observations as well as improvements before adopting the policy.
Two launches competing for one root still need a distinct identity throughout planning and observation.

## Evidence

- [Current task inventory](../architecture/services/ai-touchpoints.md#inventory)
- [Which stack errors reached the model](../../benchmarks/stack-review/README.md#which-errors-reach-the-model)
- [Proposed contract and comparison](../specs/proposed/ia-revisione-cumulativa.md#8-casi-di-accettazione-e-misure)

## Related

- [Run independent checks within selected steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)
- [Run configured AI profiles across non-mechanical steps](2026-12-23-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)
- [Keep UI detection a stub until configured](2026-12-11-leave-ui-detection-a-stub-until-a-person-configures-an-engine.md)
- [Build every edge in deterministic code](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
- [Separate a proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
- [Share structured model calls](2026-12-27-share-structured-model-calls-across-analysis-tasks.md)
- [Isolate the tool baseline across two analysis passes](2026-12-27-isolate-the-tool-baseline-across-two-analysis-passes.md)
