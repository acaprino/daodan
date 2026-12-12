# Keep network answers as a log in the project's `.daodan`, applied only where the person approved them

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

The answers that last, «Always» and «Block», first lived in a file of the user's shared Daodan folder, with «Block»
valid for every project. The owner decided that both lists belong to the project. A `.daodan` file travels between
people, so a saved approval must not open a host on another person's machine without that person seeing it, and the
file must still tell who answered what, and when.

## Decision

- «Always for this project» and «Block always» are rows of the project's `.daodan`, table `network_answers` (host,
  `always` or `block`, author, instant; outside the revisions), never in the analysed project (`egress.load`,
  `egress.keep`, `project_file.keep_answer`). An answer given before the first analysis creates the file with the
  schema alone.
- The table is a log in addition only. The answer that holds for a host is its last row; a new answer, a
  confirmation and a host forgotten (`forget`) are new rows, and no row is changed or deleted.
- «Only this analysis» and «No» belong to the analysis (`egress.SESSION_FILE` in the shared folder) and are not saved.
- A saved answer applies only where the person approved that very row on their computer
  ([Keep a person's approvals on their computer, and never rewrite an author in the `.daodan`](2026-12-12-keep-a-persons-approvals-on-their-computer-and-never-rewrite-an-author-in-the-daodan.md)). The others, from a received file, are shown once in the App (host, answer, author, date) to be
  confirmed (`/api/app/project/network`, `egress.adopt`): a confirmed answer is given again by the confirming
  person, the others are forgotten and ask again. MCP and the command line never apply them.
- An analysis without an open `.daodan` (MCP, command line) reads the lists of the `.daodan` the App keeps beside its
  checkout (`repository.project_path`, found by `egress.project_file_of`) and writes none. A folder that is no checkout
  of the App has no lists, and «Always» and «Block» are refused for it.

## Alternatives considered

- Lists in the user's shared folder, with a global block list: rejected; the lists are the project's.
- Trusting every row of a received file: rejected; it would open hosts without the reader's consent.
- One row a host, replaced by the latest answer: rejected; the earlier answer and its author were lost.

## Consequences

- Reading the answers that hold is one query on the log's index by host.
- The log grows by one row at each answer; an answer is a person's act, so the rows are few.
- Open gap: session answers are plain files writable by any process of the same user.

## Evidence

- [`docs/specs/project-file.md`](../specs/project-file.md#outside-the-revisions), «Outside the revisions»
- [Container isolation and egress firewall](../architecture/services/container-and-egress.md)
- [`tests/test_codebase_map_egress.py`](../../tests/test_codebase_map_egress.py),
  [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py)

## Related

- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)
- [Keep each repository's map and its history in one SQLite `.daodan` file, outside the checkout](2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md)
- [Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)
