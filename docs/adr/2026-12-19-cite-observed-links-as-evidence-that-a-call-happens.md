# Cite observed links as evidence that a call happens

- **Status:** Accepted
- **Date:** 2026-12-19

## Context

A review finding needs a reachable trigger. A reviewer establishes it by reading source, and the verifier
tries to refute it the same way. Reading is weakest where a call is dispatched at run time: a callback, a
handler table, an injected dependency.

The map already knows more. The dynamic observation runs the project's tests and visits its apps under exact recorders, and
the join saves an end with the confidence `observed` for every call a recorded run executed, a statically
proven one too. `edge_view` lists those ends in the call's `observations`; an observed end answers the
reference only where neither the proven edges nor the lexical resolver do. A discovery job that carries
`map_run` reads them in the answers of `codebase_map_graph` (the call keeps its proven target and lists the
run's ends) and `codebase_map_trace` (a second link, origin `osservato`, at the same site). The review texts
called every answer of those tools a lead and said nothing of the difference.

## Decision

- `reviewer-common.md`: a link whose `confidence` is `observed` shows that the call reaches that callee, for
  the code the run saw. Where the candidate changed neither end, the reviewer names it in the finding's
  `trigger` with its `resolver`. The source at its site is still read and cited.
- The verifier does not refute, by reading alone, a link the trigger cites as `observed` on ends the candidate
  did not change.
- In both texts a link no run observed says nothing about execution: tests do not exercise every path.
- No code changes. The finding's `evidence_class` keeps its meaning: an observed call is not the defect
  reproduced.

## Alternatives considered

- A new `evidence_class` for an observed path: rejected. The class describes how the defect was shown, and a
  field added to the result is a contract change with no measured need.
- Map tools for the verifier: rejected for now. The verifier reads one file and the finding; the reviewer that
  holds `map_run` carries the observation into the finding.
- Comparing two sibling handlers by what their runs called, for the lens `control-parity`: left to its own
  decision. The data is there: a proven call a run executed has an observed end at the same site, and the
  coverage names the files whose calls no run executed (`observed.files.not_executed`). Only the absence of an
  observed end says nothing: the call may be unexecuted, mocked or not joined.

## Consequences

- Nothing is measured: no case shows a finding kept or dropped by this rule.
- The rule applies only to a job with `map_run`, on a map whose step 7 ran.
- An observed link is as old as its run. The texts bound it to unchanged ends; they do not check it.

## Evidence

- `daodan/core/edge_view.py`: the meaning of `observed`, and `call_ends`, which gives the proven end of a call
  and each end a run saw.
- `tests/test_codebase_map_graph_observations.py`: the graph answer and the trace carry `confidence` and
  `resolver` on an observed end.
- [`daodan/review/reviewer-common.md`](../../daodan/review/reviewer-common.md),
  [`panel-and-critic-prompts.md`](../../plugins/senior-review/skills/review-quality-gates/references/panel-and-critic-prompts.md),
  [`verification-panel.md`](../../plugins/senior-review/skills/review-quality-gates/references/verification-panel.md).
