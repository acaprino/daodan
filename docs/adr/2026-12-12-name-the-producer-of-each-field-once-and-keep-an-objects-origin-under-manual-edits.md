# Name the producer of each field once, and keep an object's origin under manual edits

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

The owner's rule: every piece of information keeps its own origin and its own history, whatever object holds it. A
change of one field must not alter the attribution of the others, and data common to thousands of values must not be
repeated.

The `.daodan` kept one `provenance` text per version. The producer of a single field was free JSON inside
`attributes_json` (`field_provenance`), written again in every version of every object. A version that carried a
manual edit became `manual`, and the origin it replaced moved to `attributes_json.base_provenance`: two places for one
fact, and an edit of one field changed the origin of the whole object.

## Decision

- **A dictionary of producers.** The table `producers` holds an origin, the tool or task, its version and the model,
  one row for each distinct combination. An empty text means «not recorded».
- **One reference by version, one by field.** A version names its producer (`versions.producer_id`, in place of a
  `provenance` text), and the table `version_fields` gives a field its own. A field with no row has the producer of
  its version. The rows belong to their version, so a producer that changes under an equal value
  opens a new version and stays in the history.
- **An edit keeps the origin.** No version says `manual`. A version with a manual edit keeps its origin and the
  producers of its fields; who chose a value is read from `manual_edits` and the revision's author.
  `field_provenance` and `base_provenance` are gone from `attributes_json`.
- **Nothing is deduced.** A field whose producer the analysis does not name gets no row.
- **The schema changes in place**, as the format's ADR says. The format has no backward compatibility (the owner's
  word): a `.daodan` written with another schema is refused at opening with the cause.

## Alternatives considered

- Keeping `field_provenance` as JSON in `attributes_json`: rejected; the same object repeats in every version, and a
  received file's JSON has to be validated by hand where a foreign key does it.
- A Git repository, or a database with Git-style commits, in place of the SQLite file: rejected; Git gives the author
  of a commit and a textual merge, not the tool or model of a field, a confirmation without a change of value, or the
  three-way merge by field that `conflicts` already does, and the state at a revision stops being one query.
- A v1 to v2 migration: rejected by the owner.

## Consequences

- After a change of the schema the files of the reference corpus are written again with the generator
  (`project_files.py --from-existing`, from the files and folders each file's own nodes name).
- The envelope's `field_provenance` is unchanged for its readers; in the file it is rebuilt from `version_fields`,
  with the manual choices read over it.
- `runnable` fills the version of the task and the model its setting names; where an endpoint profile chooses the
  model, none is recorded. `entries` names its origin and not yet a version or a model.

## Evidence

- [`docs/specs/project-file.md`](../specs/project-file.md#producers-version_fields), «`producers`, `version_fields`»
- [`daodan/core/project_schema.sql`](../../daodan/core/project_schema.sql),
  [`daodan/core/project_file.py`](../../daodan/core/project_file.py),
  [`daodan/core/project_rows.py`](../../daodan/core/project_rows.py)
- [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py)

## Related

- [Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)
- [Write manual edits only to the `.daodan`, never to the analysed project](2026-11-28-write-manual-edits-only-to-the-daodan-file.md)
- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
