# Give a node or a flow that comes again the id it had

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

The owner's rule: the history of a piece of information covers its removals and its restores. An analysis reconciled
its rows with the head alone. A node or a flow that one analysis did not find and a later one found again got a new
id: its earlier versions, edits and conflicts stayed on an object that looked unrelated, and the history of a field
stopped at the removal.

## Decision

- A node, a flow or a record whose key no active object has (`project_rows.KEYED`) takes the id of the object that had
  that key and is no longer active; of several, the one that ended last (`project_rows._returned`). Its history then
  shows the span in which it was not there (`project_file.field_history`, `active`).
- A removal the person accepted ends the choice on the field (`release`), whichever word they used: the object comes
  again as the analysis says it, never with a choice of an absent value.
- Edges, variants, steps and gaps keep their identity by signature, and get a new id when they come again.

## Alternatives considered

- A new id at each return, with a link to the earlier object: rejected; two objects for one thing, and every reader of
  a history would have to follow the link.
- Matching a returning file by digest against closed objects too: rejected; with no measured need, the key is enough.

## Consequences

- A file deleted and, later, another file written at the same path are the same object, as a file whose content
  changes in place already was.
- Reconciling reads the closed versions of nodes, flows and records once an analysis, only when some key is new.

## Evidence

- [`docs/specs/project-file.md`](../specs/project-file.md#recognising-the-same-node-at-re-analysis), «Recognising the
  same node at re-analysis»
- [`daodan/core/project_rows.py`](../../daodan/core/project_rows.py), [`daodan/core/project_file.py`](../../daodan/core/project_file.py)
- [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py),
  `test_an_edited_object_the_analysis_removes_stays_with_a_conflict_and_comes_back_as_itself`

## Related

- [Keep an edge the same edge when its grade changes](2026-12-12-keep-an-edge-the-same-edge-when-its-grade-changes.md)
- [Record a confirmation as its own edit that holds, and never let it replace who wrote the value](2026-12-12-record-a-confirmation-as-its-own-edit-that-holds-and-never-replaces-who-wrote-the-value.md)
- [Keep each repository's map and its history in one SQLite `.daodan` file, outside the checkout](2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md)
