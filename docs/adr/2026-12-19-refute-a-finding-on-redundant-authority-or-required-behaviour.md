# Refute a finding on redundant authority or required behaviour

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

The adversarial verifier may return `FALSE_POSITIVE` only with a `file:line` that supports one of four grounds:
a misread or unreachable path, a framework convention, a documented design choice, or preexisting code that a
changeset policy excludes.

The seven triage rules of `trailofbits/skills` (`vulnerability-triage-brocards`, read at `c8b8821`; the skill
credits William Woodruff's "Brocards for vulnerability triage") were compared with those grounds. Rule 3
(the path is used in practice) is the first ground, rule 5 (documented behaviour) the third, and rule 1 (who
can do what, to which harm) is what a finding's `trigger` and consequence already state. Rules 6 and 7 are
about a remedy's cost and about report identifiers, which a review finding does not have. Two rules had no
ground:

- rule 2: the trigger needs an authority that already grants the consequence;
- rule 4: the behaviour is what a specification requires of the code that implements it.

## Decision

- Ground `b` also covers behaviour a specification requires. The verifier cites the `file:line` that names the
  specification and the clause. A clause outside the read scope is the `blocker` of an `UNCERTAIN` verdict,
  never a refutation from memory. Code or documents that declare a posture stricter than the specification are
  judged against that posture.
- A new ground `e`, redundant authority: every actor who can cause the trigger already holds, by an access
  rule at a cited `file:line`, the authority to produce the same consequence on the same resources. An actor
  who causes it through another principal's session, token or process is judged by its own authority.
- Texts only: the verifier prompt and `verification-panel.md`. No text of the source is copied (CC BY-SA 4.0).

## Alternatives considered

- Bringing in the seven rules as a list the verifier walks: rejected. Three duplicate existing grounds and two
  do not apply; a second list beside the grounds would be two names for the same test.
- Lowering only the severity where the actor already holds the authority: kept as it is in the severity step
  ("an action the principal may already take is not a gain of privilege") for a consequence that is partly
  held. Ground `e` is for the case where it is wholly held.
- Letting the verifier refute on a specification it recalls: rejected. The verifier reads files only; a clause
  it cannot read is a blocker.

## Consequences

- Nothing is measured: no case shows a false finding removed, or a real one kept, by these grounds.
- Ground `e` is the one most able to remove a real finding (a confused deputy, a request forged through a
  signed-in user). The sentence on the other principal's session is there for that; a run on labelled cases
  would show whether it holds.

## Evidence

- [`panel-and-critic-prompts.md`](../../plugins/senior-review/skills/review-quality-gates/references/panel-and-critic-prompts.md),
  step 2, and [`verification-panel.md`](../../plugins/senior-review/skills/review-quality-gates/references/verification-panel.md).
- [An uncertain verdict names what would decide it](2026-12-19-an-uncertain-verdict-names-what-would-decide-it.md):
  the `blocker` this decision reuses.
- [Register of upstream repositories](../reference/upstream-repositories.md), area Review.
