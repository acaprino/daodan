# Run the light review as one job with folded specialists

- **Status:** Accepted
- **Date:** 2026-10-19

## Context

The light review runs before each commit of the task cycle. It also reviews a decision record or a plan. Its method
said "proportionate to risk", and the model read that as license to do everything. The first live run of the cycle,
on 2026-10-19, reviewed a change inside one function. It dispatched seven reviewers, among them a security auditor
and a Git-history pass. The run took 40 minutes and cost 30.90 USD.

## Decision

- The light shape runs the project's tools first, then **one** reviewer (`review_roster.LIGHT_ROSTER`):
  - `senior-review:code-auditor` for a changeset;
  - `senior-review:premise-auditor`'s claim check for a plan, a specification or a document.
- `composition.bind` folds every required specialist into that single job. It refuses a light plan with more than one
  discovery job ("use branch review").
- A request for `deep` rigor on the light shape lowers it to `standard`, with advice to run the branch review. Strong
  signals bring the same advice before a merge: a changed interface, a sensitive path, a manifest or a contract.
- Verification uses the same single verifier and dynamic cost guard as the branch review, with `critical-high` by
  default and `critical` under `quick`.

## Alternatives considered

- Several reviewers, as in the first run: rejected after the 40-minute, 30.90 USD run on a one-function change.
- One job per member: tried and withdrawn. On a private case it cost 48% to 62% more tokens and found no more defects.

## Consequences

- Known limit: a composed job can miss a defect that the role finds on its own. In case J2, the composed job scored
  0/7 and the role alone 2/2.
- A deeper review is the branch review. The light review never adds a hidden second discovery job.

## Evidence

- [`daodan/core/review_roster.py`](../../daodan/core/review_roster.py) (module docstring, `LIGHT_ROSTER`, `compute`)
- [`daodan/core/composition.py`](../../daodan/core/composition.py) (`bind`)
- [`tests/test_senior_review_composition.py`](../../tests/test_senior_review_composition.py)
  (`test_light_with_two_roster_roles_is_an_error`)
- [`light.md`](../../plugins/senior-review/skills/review-method/references/light.md)

## Related

- [Route reviewer models deterministically over qualified configurations](2026-11-07-route-reviewer-models-deterministically-over-qualified-configurations.md)
