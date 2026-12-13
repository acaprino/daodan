# Change the `.daodan` format in place, without migrations, and raise its version at each change

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

The project file's schema is still changing. A first version of the code carried a v1-to-v2 migration with its
tests, and the owner had it removed. Asked again when the schema gained the producers of each field, the owner
answered that the format has no backward compatibility.

A file written with an earlier schema and the same version number was refused with the list of the tables that
differ, which says nothing to the person who holds it.

## Decision

- The format has one version at a time (`project_file.FORMAT_VERSION`, `PRAGMA user_version` in
  `daodan/core/project_schema.sql`), now 2. The schema changes in place, with no migration code.
- Every change of the schema raises the version, so a file written before it is refused with «this file asks for
  version N of Daodan's format, this one reads M».
- `project_file.open_project` refuses, with its cause, a file that is not Daodan's (`application_id`), has another
  version, or has a schema other than the DDL's.
- Daodan never deletes a refused file, since it may hold manual edits: the person removes it and a new analysis writes
  it again.

## Alternatives considered

- Versioned migrations (`MIGRATIONS`, `migrate`, `upgrade` on open): rejected by the owner; they were removed with
  their tests, and rejected again for the producers of each field.
- Keeping the version at 1 across schema changes: rejected; the refusal named tables, not the version.

## Consequences

- Every DDL change, such as a new table or column, invalidates every existing `.daodan`, including the manual edits
  it holds. Proposals that touch the DDL say so and isolate the change.
- The reference corpus files are written again after each change (`tests/references/project_files.py
  --from-existing`).

## Evidence

- [`docs/specs/project-file.md`](../specs/project-file.md#recognising-and-opening-the-file), «Recognising and opening the file»
- [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py)

## Related

- [Name the producer of each field once, and keep an object's origin under manual edits](2026-12-12-name-the-producer-of-each-field-once-and-keep-an-objects-origin-under-manual-edits.md)
