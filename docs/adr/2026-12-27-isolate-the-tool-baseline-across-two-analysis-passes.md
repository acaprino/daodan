# Isolate the tool baseline across two analysis passes

- **Status:** Proposed
- **Date:** 2026-12-27

## Context

A shop declares an administration panel. Observations from a first run can help classify it on a later
review. A comparison is misleading if a previous model answer has already hidden a launch, supplied a
link rule or affected the view used as a baseline. A fast scan also removes the container needed for
observations. The analysis session orders producers before consumers and gives each fact one owner.

## Decision

This is the two-pass alternative to [calling models on complete evidence with minimal verifiable context in one forward analysis](2026-12-27-call-models-on-complete-evidence-with-minimal-verifiable-context.md).
The forward approach is the first candidate for evaluation.

For an explicitly selected full two-pass analysis, coordinate two ordered sessions outside
[`daodan/analysis/v1`](../specs/pipeline-contract.md). Bind the analysis identity, revision, pass number,
model policy, read view and write destination locally to acquisition, `pipeline.Context` and artifact readers.
Keep the existing single-pass entry points and the nine-step registry. This coordination is proposed.

- Run all applicable tools with the container available in pass 1. Disable model resolution, calls, AI
  planning and model overlays before any access, including reads of existing artifacts. Keep valid human
  choices and provenance. Freeze the resulting baseline and its product digests.
- Give pass 2 a separate writable view, including its own rules, links and mutable stores. Give review tasks
  read-only access to eligible baseline evidence. Validate its identity and dependencies before use. A
  reference to a later baseline observation never becomes a reverse dependency in the live session.
- Allow model calls only in steps 4, 6, 7 and 8. A review may question earlier conclusions using the
  current prefix. Only the owner can validate a change. Defer changes that would invalidate consumed
  inputs until an explicit new session can revalidate the affected products. Compare review strategies
  in the [proposed specification](../specs/proposed/ia-due-passate.md#31-revisione-cumulativa-dal-primo-passo-a-quello-corrente).
- Reuse applicable observations and decisions for the same analysis. Respect denied actions. New or
  changed model proposals require human selection. Run project code only in Kiri.
- Keep graph synthesis in step 8. The model may suggest rules before route assembly and cite existing
  numbered paths during synthesis. Code constructs the edges. Step 9 uses raw facts. After it finishes,
  project security and coverage facts onto the view deterministically, without an additional model call.
- Scope `events.Bus.emit`, `plan.current`, retries and private completion markers to their pass. Publish a
  consistent terminal view atomically. `App._follow` observes the overall result and never schedules a
  duplicate consolidation in this mode. Retain the last complete view on interruption.

## Alternatives considered

- A fast scan omits the very observations that may resolve an ambiguous classification.
- A shared writable snapshot lets rules and derived views affect the baseline retroactively.
- Backward dependencies inside a single session would break the producer order of the registry.
- Calling the model after the dependency check adds work to joins that already have stable identifiers.

## Consequences

The coordinator and pass-aware readers require changes across acquisition, the pipeline, persistence and
the App. A second session can reuse unchanged work but adds storage and verification costs. Duplicate
launches under a single root remain ambiguous until planning and observations share an identity for each
launch. No efficacy gain or default activation follows from this proposal.

## Evidence

- [Which stack errors reached the model](../../benchmarks/stack-review/README.md#which-errors-reach-the-model)
- [Existing analysis calls](../architecture/services/ai-touchpoints.md#inventory)
- [Proposed comparison and acceptance cases](../specs/proposed/ia-due-passate.md#9-verifiche-e-misure)

## Related

- [Run configured AI profiles across non-mechanical steps](2026-12-23-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md)
- [Build every edge in deterministic code](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
- [Separate a proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
- [Share a single structured model call across analysis tasks](2026-12-27-share-structured-model-calls-across-analysis-tasks.md)
