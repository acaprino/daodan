# An uncertain verdict names what would decide it, and severity follows the shown consequence

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

The adversarial verifier answers `UNCERTAIN` when it can neither confirm a finding nor cite a `file:line` that
refutes it. The finding then survives as `contested`, with the reviewer's severity. The report said that it
was contested and not why: the author could not tell whether a test, a deployment value or a file outside the
scope would settle it.

The six-phase audit of `cloudflare/security-audit-skill` (`HUNTING.md`, `VALIDATION-AND-REPORTING.md`, read at
`ff8913c`) keeps such a candidate in a state of its own with its exact blockers named, and forbids raising the
impact of a result beyond what was observed. Both rules are about verification, not about a class of defect.

## Decision

- An `UNCERTAIN` verdict carries a `blocker`: the one fact that would decide the finding and where it can be
  observed (a test in Daodan's container, a configuration or deployment value, a file outside the read scope).
  The verification record and the report show it beside the contested finding.
- The severity vote follows the consequence the evidence shows, not the worst it suggests: a crash is not code
  execution, work spent for one caller is not unavailability for the others, an action the principal may
  already take is not a gain of privilege.
- Texts only: the verifier prompt, `verification-panel.md` and the two consolidation references. No text of
  the source is copied.

## Alternatives considered

- Withholding the severity of a contested finding, as the source does: rejected. A contested finding stays
  fail-open with the reviewer's severity, which the gate of the light review reads.
- A field of the delivery checked by `review_experience`: rejected. The blocker is prose for the author and no
  code decides on it.
- The source's list of runs allowed during validation: not needed. Project code runs only in Daodan's
  container.

## Consequences

- Nothing is measured: no case shows a contested finding settled sooner, or a severity lowered, by these rules.
- A blocker that names a test is a candidate for the container reproduction grant, which stays the
  coordinator's decision.

## Evidence

- [`panel-and-critic-prompts.md`](../../plugins/senior-review/skills/review-quality-gates/references/panel-and-critic-prompts.md)
  and [`verification-panel.md`](../../plugins/senior-review/skills/review-quality-gates/references/verification-panel.md).
- `daodan/core/review_experience.py`, `disposition`: `UNCERTAIN` gives `CONTESTED`, unchanged.
- [Register of upstream repositories](../reference/upstream-repositories.md), area Review.
