# Review new evidence in one forward analysis

- **Status:** Proposed
- **Date:** 2026-12-27

## Context

A shop exposes its administration panel through a separate launch. At step 4 the model may name only the
shop. The indexes and routes of steps 5 and 6 give the step 4 questions no evidence they lack: one task
already receives them, one could use them through a rule without a model, one needs an expression those
steps do not produce. Only what a run observes is new. Repeating earlier classifications without new
evidence can change a decision by chance. A second full analysis makes later observations available
earlier, at the cost of coordinating two runs and preventing one set of results from affecting the other.

## Decision

Prefer a single forward run for evaluation. Keep the step 4 evaluations where they are and add one review
after observation in step 7. The accepted profile and UI decisions stay as they are, with their
restrictions on mechanical steps, approval and model transport.

- Keep the UI, runnable, stack and host questions in `FindModules.run`, with their records and their
  freshness. Keep steps 1, 2, 3, 5 and 9 free of model calls. Step 6 keeps only its existing
  classification of unknown entry shapes.
- After Kiri, select each subject and question whose relevant evidence the run changed, including
  withdrawals and changes of ownership. Resolve deterministic joins first: an observed fact that settles
  a question is recorded without a call. Present the valid evidence of steps 1 to 7 to the model without
  its earlier judgment. Compare answers locally after validation.
- Publish one cumulative, versioned review view after observation. The step 4 answers stay in their task
  records, and tool records and historical plans stay under their owners. Reject stale answers and bypass
  model views when AI is disabled. A change to permissions, profile or contract also requires validation
  before reuse.
- Plan launches from the step 4 answers and add no question before Kiri.
  [`module_commands.ensure`](../../daodan/core/delegated_tasks/module_commands.py) already asks `runnable`
  again when the entries of step 6 change a module's row: measure it, do not extend it. Any revised
  command requires human selection. A review never starts a second Kiri round.
- Only deterministic code builds edges. Use the existing numbered paths to synthesise the map in step 8,
  with no further review of the four questions. Avoid duplicate work in `App._follow`. Check dependencies
  from raw facts in step 9.

## Alternatives considered

- Deferring the four evaluations to step 6 breaks nothing, because steps 5 and 6 do not read them. It
  gains nothing either. `stack_review` and `hosts` are read only when a view is built. The references of
  step 5 that would help `stack_review` are a tool's fact, to try as a rule. `hosts` sends six fields and
  lacks the expression, which neither step produces. The row of `runnable` already holds the entries of
  step 6. For UI, pages might tell a web app from documentation. Nobody has measured it, and a desktop
  window has no page.
- Reviewing every subject after observation can reveal missed dependencies but repeats unchanged
  questions. Retain it as a comparison for the selection rule.
- Two full passes can recover opportunities that only become visible after observing a first run. Measure
  this gain against the cost of isolating, scheduling and resuming both passes.

## Consequences

The planner cannot benefit retroactively from observations made after the launch. A missed launch may
need a later human decision. The selection rule can also miss a relevant fact. Compare against exhaustive
review on recorded inputs and count lost observations as well as improvements before adopting the policy.
The map's links, paths and cards do not read the four answers today, so a review changes what Daodan shows
of a module, not an edge. Two launches competing for one root still need a distinct identity throughout
planning and observation.

## Evidence

- [What a run leaves to a model](../../benchmarks/run-review/README.md#result): on 18 projects already run, only the type of
  an interface stays open after the tools. On it the answers of step 4 were wrong once in 45, never twice in a project, so
  no prototype is built. The rule and its limits are there
- [Current task inventory](../architecture/services/ai-touchpoints.md#inventory)
- [Which stack errors reached the model](../../benchmarks/stack-review/README.md#which-errors-reach-the-model)
- [Why not wait for step 6](../specs/proposed/ia-revisione-cumulativa.md#11-perché-non-attendere-il-6)
- [Proposed contract and comparison](../specs/proposed/ia-revisione-cumulativa.md#8-casi-di-accettazione-e-misure)

## Related

- [Run independent checks within selected steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)
- [Run configured AI profiles across non-mechanical steps](2026-12-23-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)
- [Let a UI model speak only for the interfaces it names](2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md)
- [Build every edge in deterministic code](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
- [Separate a proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
- [Share structured model calls](2026-12-27-share-structured-model-calls-across-analysis-tasks.md)
- [Isolate the tool baseline across two analysis passes](2026-12-27-isolate-the-tool-baseline-across-two-analysis-passes.md)
