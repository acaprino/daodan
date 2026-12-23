# Give layers, placement and redraw one reviewer

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

A notice opened over a drawer. It stood in front, yet the drawer added room for it at the bottom and all its content
moved up. The buttons stayed visible and clickable. No reviewer owned that defect: accessible perception looks for a
blocked action, the UI race auditor for a wrong order of events.

The notice is one case. Whenever an element appears, resizes or leaves, the interface decides who stands in front, who
gives up room and how much is redrawn. A choice that contradicts the element's role is a defect even when every
control still works.

Few of these defects have a word of their own in the code. A layer is often a `z-index`. A page that moves is a
padding, and a list drawn again is an assignment like any other.

## Decision

- [`ui-layering-auditor`](../../daodan/review/roles/ui-layering-auditor.md) owns the class. It judges one transition by
  those three questions, against the element's role. Movement alone is never a defect: a section the person expands is
  meant to push what follows.
- The mechanism decides the owner, not the consequence. What an element covers or moves when it appears, resizes or
  leaves belongs to this reviewer, even when that blocks an action. A barrier that no transition causes stays with
  accessible perception, and a result that depends on the order of events with the UI race auditor.
- The reviewer is a member of `accessibility-auditor` in [`catalog.toml`](../../daodan/review/catalog.toml). That job
  already reads the views and styles that `SIGNAL_PATHS` in [`review_roster.py`](../../daodan/core/review_roster.py)
  knows by their ending, so the class needs no signal of its own and the computed roster gets no further job.

## Alternatives considered

- Widen accessible perception. Its mandate leaves out harmless differences of presentation, and this class would blur
  that line. On ten real defects six other reviewers together found five, this one alone nine.
- A signal of its own, a pattern on the changed lines. It sent the reviewer to 48 of 88 known repairs, and to plain
  spacing such as `padding: calc(var(--pad) * 2)` too. Every way of writing a style asked for one more piece of it.
- A job of its own on the same files. It would read them a second time: 16 to 19 % more estimated tokens for the review
  of a stylesheet on a branch. The shared job still found eight of the ten defects.

## Consequences

- Every review of a view or a style pays for 5 KB more of instructions, in a job it already had.
- A layer or a room written only in a plain script, with no view or style in the same change, does not bring in the
  reviewer. The roster answers `unknown`, the review records the gap, and only the coordinator of a team review can add
  the reviewer.
- React in a `.js` file, an Astro, ERB, Razor or Twig template, indented Sass and a Flutter or SwiftUI view have the
  same limit.
- In all these files a changed line that names a control, the keyboard or the focus still brings in the job.
- One review gets a further job: a dependency update that a view uses, given to a team without `accessibility-auditor`.
  Each of its three members then has a job of its own.
- A review without findings does not show that a view is free of these defects. On fourteen further repairs, with more
  files to read, the shared job found three, and one without this reviewer.
- The reviewer reads source. Distances and the winning layer stay `derived`. Recording the geometry of the controls around
  a press in step 7 was tried on 23 December 2026 and
  [did not meet its rule](../../benchmarks/ui-flows-auth/layout.md#eighteen-projects-rules-2-to-5-it-does-not-hold): it
  costs too much on a page with many controls.

## Evidence

- [Trials on real, ordinary and planted code](../../benchmarks/review-recall/interface-layers.md)
- [Examples and edge cases](../reference/plugins/senior-review-catalog.md#layers-placement-and-redraw-by-example)
- [Selection](../../tests/test_senior_review_roster.py) and [membership](../../tests/test_senior_review_composition.py)
  tests

## Related

- [Run the light review as one job with folded specialists](2026-10-19-run-the-light-review-as-one-job-with-folded-specialists.md)
