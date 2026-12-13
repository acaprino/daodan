# Keep an edge the same edge when its grade changes

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

An edge has no key: at each analysis it is recognised by a signature. The grade (how well the edge is proven) was
part of that signature, so an edge that went from inferred to confirmed was written as one edge removed and one edge
added. Its history broke at the very change the history is for. The owner's word: a change of grade is a change to
the same edge.

## Decision

- The grade is no part of an edge's signature (`project_rows._signature`): the ends, the kind, the profile and the
  attributes `link_type`, `key`, `conflict`, `site` identify it; for an `attiva` edge also `control_name` and `event`.
- An edge whose grade changes keeps its id and gets a new version that says the new grade.
- Of several edges that share a signature, each is matched with the one of its own grade first.

## Alternatives considered

- Keep the grade in the signature and link the new edge to the old one: rejected; two objects for one relation, and
  every reader of a history would have to follow the link.
- Give edges a stable key of their own: rejected; no measured need, the signature without the grade is enough.

## Consequences

- The history of an edge shows its grades revision by revision; `project_file.changes` lists it as changed, never as
  removed and added.
- Two edges that the grade alone told apart would become one. Measured on the reference corpus: 116,166 active edges,
  none told apart by the grade alone.
- The edge a flow step walks names its grade inside its key (`step:<verb>:<grade>:…`, `project_rows.from_envelope`).
  The key only tells apart, inside one analysis, two steps that walk the same call with different confidence; an edge
  is matched by its signature, never by its key, so a step whose confidence changes walks the same edge, with a new
  version.

## Evidence

- [`docs/specs/project-file.md`](../specs/project-file.md#recognising-the-same-node-at-re-analysis), «Recognising the
  same node at re-analysis»
- [`daodan/core/project_rows.py`](../../daodan/core/project_rows.py), `_signature` and `match`
- [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py),
  `test_the_example_of_the_spec_rename_reanalyse_conflict_and_resolution`
- [`tests/test_codebase_map_project_rows.py`](../../tests/test_codebase_map_project_rows.py),
  `test_a_step_whose_confidence_changes_walks_the_same_edge_with_a_new_version`

## Related

- [Give a node or a flow that comes again the id it had](2026-12-12-give-a-node-or-flow-that-comes-again-the-id-it-had.md)
- [Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
