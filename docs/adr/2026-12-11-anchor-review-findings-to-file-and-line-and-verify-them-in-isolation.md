# Anchor review findings to file and line and verify them in isolation

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

The literature on agent and review design draws two lessons:

- A model asked to review its own answer, with no fresh external evidence, confirms its own errors (Huang et al.).
  "Reflection" and debate loops add overconfidence and cost.
- A claim is only as good as the source span it cites. Correct answers and verifiable citations are separate
  properties (ALCE).

A review that lets reviewers and verifiers state findings or verdicts without evidence in the code cannot tell a
defect from a plausible story.

## Decision

- A finding is a falsifiable hypothesis. It must carry `file`, `line`, `evidence`, `severity`, `confidence`, `premise`
  and `premise_provenance` (`daodan/review/contracts/evidenced-finding.toml`).
- If a decided finding lacks a repository-relative file, an integer line or a premise, it is not written to the
  experience ledger and is counted as skipped (`review_experience.placed`, `derive_rows`).
- A verifier may discard a finding (`FALSE_POSITIVE`, `PREMISE_REFUTED`) only with a `file:line` counterexample.
  Without one, the finding stays `contested` (`review_experience.has_counterexample`, `disposition`).
- Verification never runs as self-review. It runs on a fresh isolated worker that has not seen the discovery trace or
  any other finding, and it checks the finding against the code. If the host has no isolated binding, verification is
  declared unavailable; it never runs in a shared context.

## Alternatives considered

- Self-review or reflection loops without external evidence: rejected. The model confirms its own errors.
- Findings and verdicts without a citation: rejected. They cannot be checked.

## Consequences

- The citation check tests only the shape of the reference (`COUNTEREXAMPLE`, `.+:\d+`), not that the line exists or
  supports the claim. An existing line does not prove a finding, so the verifier still tests premise and reachability.
- When reviewers agree on a premise they were all given, that agreement is an echo, not corroboration (the
  shared-context provenance rule of `review-quality-gates`).

## Evidence

- [`docs/research/prompt-design-literature.md`](../research/prompt-design-literature.md), «Agent architecture and
  review loops»
- [`daodan/review/contracts/evidenced-finding.toml`](../../daodan/review/contracts/evidenced-finding.toml)
- [`daodan/core/review_experience.py`](../../daodan/core/review_experience.py)
- [`verification-panel.md`](../../plugins/senior-review/skills/review-quality-gates/references/verification-panel.md)

## Related

- [Verify each review finding with one adversarial verifier under a dynamic budget](2026-12-11-verify-each-review-finding-with-one-adversarial-verifier-under-a-dynamic-budget.md)
- [Run review jobs in waves on an isolated worker without a shell, give discovery jobs the gated map documents and, on request, two read-only map queries](2026-12-18-run-review-jobs-in-waves-on-an-isolated-worker-with-the-gated-map-documents-and-on-request-its-read-only-queries.md)
- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
