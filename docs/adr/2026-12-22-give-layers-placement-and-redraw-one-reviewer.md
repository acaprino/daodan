# Give layers, placement and redraw one reviewer

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

A notice opened over a drawer. It stood in front, yet the drawer added room for it at the bottom and all its content
moved up. The buttons stayed visible and clickable. No reviewer owned that defect: accessible perception looks for a
blocked action, the UI race auditor for a wrong order of events. The change was a class written in a plain `.ts`
module, so the selector chose no interface reviewer at any rigor.

The notice is one case. Whenever an element appears, resizes or leaves, the interface decides who stands in front, who
gives up room and how much is redrawn. A choice that contradicts the element's role is a defect even when every
control still works.

## Decision

- `ui-layering-auditor` owns the class. It judges a transition by those three questions, against the element's role.
  Movement alone is never a defect: a section the person expands is meant to push what follows.
- It is a role of its own. Accessible perception excludes harmless presentation differences by mandate and runs on
  every interface change. Widening it would blur that exclusion and make each of those jobs pay for this check.
- The signal `ui_layering` requires it when a changed line sets a layer, a position or room computed from another
  element, in stylesheets, markup or plain modules. A diff's lines are fragments, so the signal uses the same
  line patterns as the other content signals.
- An obstruction that blocks an action stays with accessible perception, and a result that depends on the order of
  events with the UI race auditor.

## Consequences

- A changeset with such a line gets one more job, or one more member in the single light job. The
  [replay](../../benchmarks/review-dependencies/README.md#interface-layers) measures how often.
- Selection is measured. Whether the reviewer recognises the defect is not.
- The reviewer reads source. Distances and the winning layer stay `derived` until step 7 records the geometry of the
  controls around a press, which is in the [backlog](../backlog.md).
