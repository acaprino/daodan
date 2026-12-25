# Keep each repository's map and its history in one SQLite `.daodan` file, outside the checkout

- **Status:** Accepted
- **Date:** 2026-11-28

## Context

The owner chose a project file, `.daodan`, holding the graph, the flows and their history, with stable ids for nodes and
edges, Daodan's and the sources' versions per revision, and manual edits with author and starting revision (2026-11-26).
The App keeps one checkout per commit of a repository; a file inside a checkout would be read as a source. Two SQLite
stores of Daodan already recognised their files by pragma with the standard library alone. The file travels between
people, so a copy must be consistent and a received one must not act on the receiver's machine unseen.

## Decision

- A `.daodan` is a SQLite database (3.38 or later, JSON functions, `STRICT` tables), written and read only with Python's
  `sqlite3` (`daodan/core/project_file.py`). Its identity is `PRAGMA application_id = 0x44414F44` (`DAOD`), its format
  version `PRAGMA user_version`; the DDL lives only in `daodan/core/project_schema.sql`, and `open_project` has SQLite
  compare the file's schema with one built in memory from the same DDL. `journal_mode=DELETE` keeps it one file.
- The App keeps one file per repository, `project.daodan`, beside the folders of its commits and never inside a checkout
  (`repository.project_path`), so one file holds the history of every commit.
- Every analysis and every manual edit is a revision (UUID, parent, author, UTC instant, reason). An object has a stable
  `object_id` and versions with a validity interval `[from_rev, until_rev)`: the state at revision R is every version
  with `from_rev <= R` and `until_rev` null or greater than R. Creating opens an interval, changing closes it and opens
  another, deleting closes it. A revision is written in one transaction from an expected head, with integrity checks
  before commit.
- A copy is made with SQLite's backup API (`project_file.copy`) and recognised before it replaces its target. The person
  who saves it can [protect it with a password](2026-12-24-protect-a-saved-copy-of-the-project-file-with-a-password.md).
- A received copy keeps its history: its edits count like the others and their authors show in the history. Nothing in it
  is changed, and none of its network answers, commands and choice applies until the person who received it
  [approves it on their computer](2026-12-12-keep-a-persons-approvals-on-their-computer-and-never-rewrite-an-author-in-the-daodan.md).
- Across copies, project and revision UUIDs identify; numeric row ids hold only inside one copy.

## Alternatives considered

- A file inside the checkout: rejected; it would be read as a source and split history per commit.
- A hand-written format or a parser of the DDL: rejected; SQLite gives versioning, identity, backup and schema
  comparison.
- WAL journaling: rejected; it leaves `-wal` files beside the one file meant to be handed over.

## Consequences

- Two copies edited separately diverge; comparing them uses project and revision UUIDs.
- Older SQLite builds refuse the DDL's JSON `CHECK`s with `trusted_schema=OFF`: the schema is read and compared first,
  and `trusted_schema=OFF` is set only where SQLite marks the JSON functions innocuous
  (`project_file.untrusted_schema_allowed`).
- The App writes the file. A completed publication from the command line or MCP (`daodan snapshot publish`,
  `codebase_map_publish`) records one revision through the same writer (`project_recording.published`); a single MCP
  tool call writes none. MCP and the command line read the analysis, not the file's map; they read the network answers
  and commands of the repository's file when there is one, and write none of them.

## Evidence

- [`docs/specs/project-file.md`](../specs/project-file.md)
- [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py),
  [`tests/test_codebase_map_project_acceptance.py`](../../tests/test_codebase_map_project_acceptance.py)

## Related

- [Keep network answers as a log in the project's `.daodan`, applied only where the person approved them](2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md)
- [Protect a saved copy of the project file with a password](2026-12-24-protect-a-saved-copy-of-the-project-file-with-a-password.md)
- [Give each map node a species from a closed list, and derive its natures](2026-11-26-give-each-map-node-a-closed-species-and-derive-its-natures.md)
