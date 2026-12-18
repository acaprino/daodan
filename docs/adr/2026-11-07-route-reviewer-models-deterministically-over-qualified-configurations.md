# Route reviewer models deterministically over qualified configurations

- **Status:** Proposed
- **Date:** 2026-11-07

## Context

Today every reviewer job inherits the session model. The isolated worker and every role file declare `model: inherit`,
and the verifier and critic briefs say the same. Nothing in the review picks a model, and no model has been measured
as qualified for any family of reviews.

A cheaper model per job could save cost. The research weighed the options:

- A router can be deterministic when it runs and still depend on learned predictors or extra model calls.
- A cascade costs a second review whenever the first one is not enough.
- A model's own report about itself is no authority.
- Quality belongs to a whole configuration (model, provider, effort, prompt, tools, review method), not to a
  commercial name.
- The roster already has a field for review rigor (`rigor`). A model level must not overload it.

## Decision

- Inheriting the session model stays the default. It is also the baseline that any router is measured against. An
  explicit choice by the user is checked for compatibility and never silently replaced.
- A router, if one is built, is a pure function. It uses no network and no model.
  - It runs after `composition.bind` and before dispatch.
  - It never changes the roster, the members, scope, permissions, isolation or verification.
- A candidate configuration qualifies only if it meets all of these:
  - the policy and the binding allow it;
  - it meets the job's technical needs;
  - it is qualified for the job's obligations, with a profile that is not stale;
  - it fits the budget;
  - it keeps the review method intact.
- Among qualified configurations the router picks the lowest key of (estimated cost, estimated latency, provider,
  model, variant).
- If no configuration qualifies, the router returns the cause and a gap, and nothing is dispatched automatically. The
  choice is recorded in the dispatch record before the call.
- Configurations are qualified per review family, never by commercial name. An unknown candidate stays unclassified.
- If a model level is ever stored, it goes in a separate field, `model_tier`, in the profile, never in the roster's
  rigor contract.

## Alternatives considered

- A model that picks the model: rejected. The selection must involve no AI.
- Learned predictors such as QueRE: at most a later experiment. They need many queries and a trained predictor.
- Universal tiers (T1–T4) by name or price: rejected. Price and context size do not measure quality for a review
  family.
- A cascade by default: not adopted. It costs a second review whenever the first is not enough, and zero findings is
  no certificate. A cascade is weighed separately, with a cap on attempts and a total budget.

## Consequences

- Nothing is implemented. The router benchmark (`benchmarks/model-routing/`) is only proposed.
- First steps:
  1. Choose one host and one review family.
  2. Authorize the binding extension.
  3. Set quality criteria before the held-out test.
- The light review keeps exactly one discovery job. A cascade must not add a hidden second one.

## Evidence

- [`docs/research/review-model-routing.md`](../research/review-model-routing.md)
- [`docs/research/review-model-tiering.md`](../research/review-model-tiering.md)
- [`plugins/senior-review/roles/isolated-worker.md`](../../plugins/senior-review/roles/isolated-worker.md)

## Related

- [Run review jobs in waves on an isolated worker without a shell, give discovery jobs the gated map documents and, on request, two read-only map queries](2026-12-18-run-review-jobs-in-waves-on-an-isolated-worker-with-the-gated-map-documents-and-on-request-its-read-only-queries.md)
- [Run the light review as one job with folded specialists](2026-10-19-run-the-light-review-as-one-job-with-folded-specialists.md)
- [Call every model through Mukade CLI and discover harnesses with Vago CLI](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md)
