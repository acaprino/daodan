# Record a confirmation as its own edit that holds, and never let it replace who wrote the value

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

The owner's rule: a confirmation must not cancel or replace the original author, a change to one field must not alter
the attribution of the others, a proposal of the model is never promoted to confirmed by itself, and every piece of
information tells who produced it, who changed it and who confirmed it, revision by revision.

`manual_edits` knew two actions, `set` and `release`. A person who agreed with a value had no way to say so. A
conflict settled by keeping a value wrote a `set` by who settled it: the value changed author with no change of
value. Revisions made by hand in the App were signed with the bare user name, while commands and network answers
were signed with the person's label of the computer.

## Decision

- **A third action, `confirm`.** It is a choice that holds as a `set` does: the next analysis keeps the value, and
  another value is a conflict. It changes neither the value nor who wrote it, and it opens no version.
- **The edit names whose value it confirms.** `manual_edits.value_of` points at the `set` whose value is confirmed.
  With none, the value is the analysis's, and its producer is the one the object's version names for the field at
  the revision read (`project_file._field_producer`), as [Follow every field of an
  object](2026-12-18-follow-every-field-of-an-object-and-tell-its-history-with-the-analyses.md) decides. Who
  confirmed is the author of the confirmation's revision.
- **Keeping a value in a conflict is a confirmation.** `resolve` writes a `confirm` for `manual` and for `incoming`:
  the value kept by hand stays of who set it, the incoming one of the analysis that brought it. Agreeing that the
  analysis took the object away ends the choice with a `release`: no value is left to hold.
- **One history by field.** `project_file.field_history` reads the versions, the edits and the conflicts of one field
  and tells its value, who wrote it and who confirmed it at each revision. The App serves it at
  `/api/app/project/field`. Nothing is stored for it.
- **One label for a person.** A revision made by hand in the App is signed with `egress.person`, as a command and a
  network answer are. A person the system does not name signs nothing.

## Alternatives considered

- A `set` with the same value as a confirmation: rejected; who confirms becomes who wrote the value, and a
  confirmation of a value of the analysis claims it as a manual one.
- A `confirmed` flag on the version or in `version_fields`: rejected; it would not hold at the next analysis without
  a second mechanism beside `manual_edits`, and it would repeat in every version.
- Deducing whose value a `confirm` confirms from the edits before it: rejected; a confirmation of an incoming value
  follows a `set` of another value, so the rule would guess.

## Consequences

- The schema gains `manual_edits.value_of`, so the format's version rises and the reference corpus is written again.
- A confirmed value the model writes again with other words raises a conflict at each analysis that changes it.
- The App confirms a field and shows its history. The map shows who confirmed a name or a description
  (`viewer/src/words.ts`) and confirms nothing.

## Evidence

- [`docs/specs/project-file.md`](../specs/project-file.md#manual_edits), «`manual_edits`»
- [`daodan/core/project_schema.sql`](../../daodan/core/project_schema.sql),
  [`daodan/core/project_file.py`](../../daodan/core/project_file.py), [`daodan/core/app.py`](../../daodan/core/app.py)
- [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py),
  `test_a_confirmation_holds_as_a_choice_and_never_replaces_who_wrote_the_value`

## Related

- [Name the producer of each field once, and keep an object's origin under manual edits](2026-12-12-name-the-producer-of-each-field-once-and-keep-an-objects-origin-under-manual-edits.md)
- [Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)
- [Follow every field of an object, and tell its history with the analyses' changes](2026-12-18-follow-every-field-of-an-object-and-tell-its-history-with-the-analyses.md)
- [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
