# Keep the `.daodan` format at version 1, without migrations, until the first release

- **Status:** Accepted
- **Date:** 2026-11-28

## Context

The project file's schema was still changing, and a first version of the code carried a v1-to-v2 migration with its
tests. Daodan is in development and has never been released, so no `.daodan` of a user exists that a migration must
preserve.

## Decision

- Until the first release the format has one version, 1 (`project_file.FORMAT_VERSION`, `PRAGMA user_version = 1` in
  `daodan/core/project_schema.sql`). The schema changes in place, with no migration code.
- `project_file.open_project` refuses, with its cause, a file that is not Daodan's (`application_id`), has another
  version («this file asks for version N of Daodan's format, this one reads 1»), or has a schema other than the DDL's.
- Daodan never deletes a refused file, since it may hold manual edits: the person removes it and a new analysis writes
  it again.

## Alternatives considered

- Versioned migrations from the start (`MIGRATIONS`, `migrate`, `upgrade` on open): rejected by the owner; they were
  removed with their tests.

## Consequences

- Every DDL change, such as a new table or column, invalidates every existing `.daodan`, including the reference
  corpus files, until they are regenerated. Proposals that touch the DDL say so and isolate the change.
- The first release must decide the versioning and migration rule from then on.

## Evidence

- [`docs/specs/project-file.md`](../specs/project-file.md#recognising-and-opening-the-file), «Recognising and opening the file»
- [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py)
