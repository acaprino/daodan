# Compare sibling handlers by the ends a run saw

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

The lens `control-parity` looks for a control that one path applies and a sibling path skips. It reads source,
and source is weakest exactly where controls live: middleware, decorators, registrations, injected
dependencies. A reviewer cannot always tell from the text whether the check runs on the sibling.

The map holds what the runs saw. For every call a recorded run executed, a proven one too, the join saves an
end with the confidence `observed`; the graph answer lists it in the call's `observations` and a trace gives
it as a second link at the same site. The coverage names the files whose calls no run executed
(`observed.files.not_executed`). None of the three security sources reads a recording this way.

## Decision

- `control-parity-auditor`, on a job with `map_run`, compares the members of a group by those ends:
  - an observed end into the control at a site on a member's own path (the handler or what it calls) shows the
    control runs there, and refutes a finding on that path where the candidate did not change the code;
  - a member whose handler has observed ends and none into the control supports a finding and does not
    establish it: the control may be mocked or its call not joined, so the path is read;
  - a member in a file no run executed has no run to compare.
- `reviewer-common.md` says where an observed end appears in the two answers, and that a call with no
  observed end says nothing about execution.
- Texts only.

## Alternatives considered

- Reporting a sibling with no observed end into the control as a finding by itself: rejected. Absence has
  three causes (unexecuted, mocked, not joined) and only one is a defect.
- A tool that answers "which handlers of this group reached this callee": rejected for now. The two map
  answers carry the data, and a tool for one lens has no measured need.
- Counting an end at a layer above the handler: rejected. A caller that enters below the middleware skips
  it; the end has to be on the member's own path.

## Consequences

- Nothing is measured: no case shows a parity finding kept or refuted by these ends.
- The check applies only to a discovery job with `map_run`, on a map whose step 7 ran. Elsewhere the lens
  reads source as before.
- A run is as old as its map: the texts bound an observed end to code the candidate did not change.

## Evidence

- `daodan/core/edge_view.py`, `call_ends`: the proven end of a call and each end a run saw.
- `daodan/core/code_graph.py`, `write_observed`: the run's facts, the executed and not executed files among
  them, under the coverage's `observed`.
- [`control-parity-auditor.md`](../../daodan/review/roles/control-parity-auditor.md) and
  [`reviewer-common.md`](../../daodan/review/reviewer-common.md).
- [Cite observed links as evidence that a call happens](2026-12-19-cite-observed-links-as-evidence-that-a-call-happens.md).
