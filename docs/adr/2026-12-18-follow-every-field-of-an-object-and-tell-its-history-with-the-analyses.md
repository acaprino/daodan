# Follow every field of an object, and tell its history with the analyses' changes

- **Status:** Accepted
- **Date:** 2026-12-18

## Context

The owner's rule asks that the whole history of every piece of information be reconstructible, with who produced it,
who changed it and who confirmed it kept apart. After [Record a confirmation as its own
edit](2026-12-12-record-a-confirmation-as-its-own-edit-that-holds-and-never-replaces-who-wrote-the-value.md), three
gaps remained:

- A history and a confirmation reached only a node's name and description and a record's payload fields. The module
  classification, a node's status and every edge stayed out.
- A node's history in the App listed only the revisions with an edit on it: a change an analysis made did not show.
- A confirmed value of the analysis named the producer it had at the confirmation. A newer producer of the same value
  (the task `runnable` 10, then 11) opened a version that no history told. And a field that kept a choice over another
  incoming value named the incoming value's producer.

## Decision

- **Any field is followed.** `project_file.fact` admits a column of the object's table that points at no other object,
  or one field of its `attributes` or `payload`, whole, never the identity. History, confirmation and release take it;
  `project_file.find` reaches edges by their identity key too. Writing by hand stays limited to the name, the
  description and the fields of a record.
- **An object has its own history.** `project_file.object_history` reads an object's versions and edits and tells, for
  each revision that changed it, what changed: the fields whose value changed, those whose producer alone changed, its
  origin, its evidence, and the edits. The App serves it at `/api/app/project/object`. Nothing is stored for it.
- **A version names who brought the value it holds.** A field that keeps a choice over another incoming value keeps the
  producer it had (`_merge`); a value taken from a conflict takes the producer that brought it (`resolve`). A
  confirmed value of the analysis then reads its producer from the version at the revision read, so a newer producer
  shows under the same confirmation. This replaces «its producer is the one `version_fields` gives the field at the
  revision of the confirmation» of the earlier ADR.

## Alternatives considered

- Keeping the producer of the confirmation's revision: rejected; a change of producer with an equal value would stay
  in the file and out of every history.
- A table of changes by object: rejected; the versions already hold every state, and a second record would repeat it.
- Letting a person write any field: rejected; the classification is the model's word and the status the analysis's,
  and a person confirms or contests them through a conflict, as the ADR on code, model and person says.

## Consequences

- No schema change. A file written before this keeps, on a field held over a conflict, the producer of the incoming
  value: the history of that field names it until the next analysis writes the field again.
- A confirmation of a classification raises a conflict each time the model changes its answer, as a confirmation of a
  name does.
- The map does not yet show an object's history or confirm a field; the App does.

## Evidence

- [`docs/specs/project-file.md`](../specs/project-file.md#manual_edits), «`manual_edits`»
- [`daodan/core/project_file.py`](../../daodan/core/project_file.py), [`daodan/core/app.py`](../../daodan/core/app.py),
  [`viewer/app/project-screen.tsx`](../../viewer/app/project-screen.tsx)
- [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py),
  `test_a_confirmed_value_tells_who_brings_it_now_and_a_kept_value_never_takes_the_incoming_producer`,
  `test_any_field_but_a_reference_or_the_identity_is_followed_and_an_edge_is_found_by_its_key`

## Related

- [Record a confirmation as its own edit that holds, and never let it replace who wrote the value](2026-12-12-record-a-confirmation-as-its-own-edit-that-holds-and-never-replaces-who-wrote-the-value.md)
- [Name the producer of each field once, and keep an object's origin under manual edits](2026-12-12-name-the-producer-of-each-field-once-and-keep-an-objects-origin-under-manual-edits.md)
- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
