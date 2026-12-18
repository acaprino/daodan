# Keep cards, the system map and the decisions on entries as versioned records of the `.daodan`

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

The owner's rule: every piece of information has its provenance, its author and its history, in one mechanism, and
it travels in the `.daodan`. The cards «sono importantissime» and belong in the file, versioned (the owner's word).

The cards of the symbols lived in `cards.sqlite` beside the runs, and only a card's purpose reached the file. The
cards of the flows, the system map and the decisions on the entries lived in files of the run. None had an author, a
date of each change or a history, and none travelled with the project file.

## Decision

- Each card of a symbol, card of a flow, node, flow and area of the system map, and decision on an entry is one
  object of the project file, of kind `record` (`technical_records`), with its item as payload and a key
  (`<kind>:<id>`) by which it is recognised from one analysis to the next, as a node is by its own.
- No table and no mechanism of its own: a record has the versions, revisions, producers, evidence, manual edits,
  confirmations, conflicts and field history every object has.
- The stores of the run stay where the analysis and MCP read and write them. The App reads them as they are when it
  records an analysis (`project_records.rows`) and adds their rows to the rows of the map.
- The producer is who writes the store: an assistant over MCP, recorded as origin `model` with the tool's name. The
  assistant's model is not told to Daodan, so none is recorded.

**Update of 2026-12-18.** The same writer now records a completed publication from MCP or the command line.
Individual tool calls still update only their own store. The [project file specification](../specs/project-file.md#recording-a-published-run)
describes the boundary, the local destination and how the analysis preserves the dates of the cards.

## Alternatives considered

- A table for the cards and one for the system map: rejected; a second mechanism beside the versions, to be given its
  own history, edits and conflicts.
- Putting the records in the envelope the views read: rejected; the envelope goes to the browser, and the cards of a
  large project are thousands.
- Writing the file at each MCP call: rejected for now; MCP runs on folders with no project file, and one writer, the
  recording of an analysis, keeps the revisions in order.

## Consequences

- An item written to its store after the recording of an analysis enters the file at the next one.
- A store that cannot be read ends its records in that revision, with a gap that says why; they take their ids back
  when the store is read again.
- A card written again by the assistant under a value a person confirmed raises a conflict.
- The App and the map do not show the records of an opened `.daodan` yet.

## Evidence

- [`docs/specs/project-file.md`](../specs/project-file.md#technical_records), «`technical_records`»
- [`daodan/core/project_records.py`](../../daodan/core/project_records.py),
  [`daodan/core/project_rows.py`](../../daodan/core/project_rows.py), [`daodan/core/app.py`](../../daodan/core/app.py)
- [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py),
  `test_cards_the_system_map_and_entry_decisions_are_versioned_records_with_producer_edits_and_history`

## Related

- [Name the producer of each field once, and keep an object's origin under manual edits](2026-12-12-name-the-producer-of-each-field-once-and-keep-an-objects-origin-under-manual-edits.md)
- [Record a confirmation as its own edit that holds, and never let it replace who wrote the value](2026-12-12-record-a-confirmation-as-its-own-edit-that-holds-and-never-replaces-who-wrote-the-value.md)
- [Give a node or a flow that comes again the id it had](2026-12-12-give-a-node-or-flow-that-comes-again-the-id-it-had.md)
