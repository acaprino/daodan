# Verify each review finding with one adversarial verifier under a dynamic budget

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

senior-review used to verify each finding with a four-lens panel. Lens 0 checked the premise, with `premise-auditor`
and the full context. Lenses 1 and 2 gave two independent verdicts, and a split verdict was contested. Lens 3 confirmed
two `REAL` verdicts. That came to four judges per bug and dozens of coordinator turns. Verification also had a fixed
count limit, so a large review could silently drop severe findings past 25. The change to one verifier with a dynamic
budget came from a run on Bank of Anthos. It was recorded in the `whole-source-coverage` benchmark, which is no longer
in the repository.

## Decision

- Each selected, deduplicated finding gets **one** fresh `senior-review:isolated-worker`, dispatched as check `lens: 1`.
  This worker has seen neither the discovery job nor any other finding. It opens the source once and makes three checks
  in one pass: (1) the premise holds and the path is reachable; (2) the finding is not a false positive; (3) if it is
  `REAL`, its severity is recalibrated.
- How a finding survives (`daodan/core/review_experience.py`, `disposition`, `has_counterexample`):
  - `REAL`: stays `verified`, with the verifier's severity.
  - `FALSE_POSITIVE` or `PREMISE_REFUTED`: filtered, but only when the verifier gives a `file:line` counterexample.
  - `UNCERTAIN`, or a refutation without a counterexample: stays `contested`, with the original severity.
- Which findings are eligible depends on rigor (`review_roster.VERIFICATION`). Every eligible finding has confidence of
  50% or more:
  - `critical` (`quick`): `Critical` findings only;
  - `critical-high` (`standard`, and the light review's default): `Critical` and `High`;
  - `all-above-floor` (`deep`): `Critical`, `High` and `Medium`.
- `Low` findings are never verified automatically.
- Dynamic cost guard:
  - Budget: 25% of the discovery tokens, with a floor of 10 verifier calls. If the host does not expose token counts,
    the budget is `max(10, discovery jobs)` calls.
  - Order: by severity (`Critical`, `High`, then `Medium`), then by confidence within a severity. `Critical` and
    `High` have no fixed count.
  - When `Critical` and `High` findings exceed the budget, an interactive run pauses and asks. An unattended run stops
    and labels the rest `unverified (cost-guard)`.
  - `Medium` findings (`deep` only) use only the budget left after `Critical` and `High`.
  - `--rigorous` lifts the guard and includes `Low`.
- The token estimate uses the same ratio (`composition.VERIFICATION_CAP_RATIO = 0.25`). The rules for the procedure
  live in `plugins/senior-review/skills/review-quality-gates/references/verification-panel.md`.

## Alternatives considered

- Four-lens panel per finding: rejected. It needed four judges per bug and dozens of coordinator turns.
- A fixed limit on the number of verified findings: rejected. It does not scale with the size of the review, and it
  silently cuts severe findings.

## Consequences

- `Low` findings spend no verification tokens; they stay in the report as unverified. Small reviews still verify all
  their serious findings because of the floor.
- One verifier is one opinion. A finding it cannot refute with code evidence stays `contested`; it is never dropped.
- The floor of 10 calls and the pause are rules in the prompts, not in code.
- Run records from the earlier panel (Lens 0, 2 and 3) can still be read. A split Lens 1/2 verdict reads as `CONTESTED`.

## Evidence

- [`plugins/senior-review/README.md`](../../plugins/senior-review/README.md), «Freno ai costi dinamico»
- [`verification-panel.md`](../../plugins/senior-review/skills/review-quality-gates/references/verification-panel.md)
- [`tests/test_senior_review_worker.py`](../../tests/test_senior_review_worker.py)
  (`test_single_verifier_and_dynamic_cost_guard_contracts`)

## Related

- [Anchor review findings to file and line and verify them in isolation](2026-12-11-anchor-review-findings-to-file-and-line-and-verify-them-in-isolation.md)
