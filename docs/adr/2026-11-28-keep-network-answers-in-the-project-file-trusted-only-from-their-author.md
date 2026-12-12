# Keep network answers in the project's `.daodan`, applied only from their author

- **Status:** Accepted
- **Date:** 2026-11-28

## Context

The answers that last, «Always» and «Block», first lived in a file of the user's shared Daodan folder, with «Block»
valid for every project. The owner decided that both lists belong to the project. A `.daodan` file travels between
people, so a saved approval must not open a host on another person's machine without that person seeing it.

## Decision

- «Always for this project» and «Block always» are rows of the project's `.daodan`, table `network_answers` (host,
  `always` or `block`, author, instant; outside the revisions), never in the analysed project (`egress.load`,
  `egress.keep`, `project_file.keep_answer`). An answer given before the first analysis creates the file with the
  schema alone.
- «Only this analysis» and «No» belong to the analysis (`egress.SESSION_FILE` in the shared folder) and are not saved.
- A saved answer applies only if its author is the person who runs Daodan (`egress.person`). Rows of other authors, from
  a received file, are shown once in the App (host, answer, author, date) to be confirmed (`/api/app/project/network`,
  `project_file.adopt`): confirmed rows become the confirming person's, the others are dropped and ask again. MCP and the
  command line never apply them.
- An analysis without an open `.daodan` (MCP, command line) reads the lists of the `.daodan` the App keeps beside its
  checkout (`repository.project_path`, found by `egress.project_file_of`) and writes none. A folder that is no checkout
  of the App has no lists, and «Always» and «Block» are refused for it.

## Alternatives considered

- Lists in the user's shared folder, with a global block list: rejected; the lists are the project's.
- Trusting every row of a received file: rejected; it would open hosts without the reader's consent.

## Consequences

- The author is the local user name plus a machine-local token (`egress.person`), so a file from another machine asks
  even when the user names are equal; a copy received in the App (`project_file.copy` with `received_by`) relabels
  rows that carry the receiver's own label as imported, so every received row waits for confirmation.
- The table was added in place; the format version did not change ([Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)).
- Open gaps: author labels, token part included, travel in clear in an exported `.daodan`, and `egress.project_file_of`
  accepts any `repositories/<a>/<b>/<c>/source` layout, so a crafted layout with a known label can pre-approve a host;
  session answers are plain files writable by any process of the same user.

## Evidence

- [`docs/specs/project-file.md`](../specs/project-file.md#outside-the-revisions), «Outside the revisions»
- [Container isolation and egress firewall](../architecture/services/container-and-egress.md)
- [`tests/test_codebase_map_egress.py`](../../tests/test_codebase_map_egress.py),
  [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py)

## Related

- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)
- [Keep each repository's map and its history in one SQLite `.daodan` file, outside the checkout](2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md)
