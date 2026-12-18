# Keep a person's approvals on their computer, and never rewrite an author in the `.daodan`

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

The owner's rule: the history of who did what must not be confused with the permission to act on this computer, and
no attribution is made up or rewritten.

A `.daodan` carries network answers, commands and the choice of what runs, each with its author. A row applied when
its author was the label of the person who opened the file. The label travels in every file the person passes on,
so a file written by someone else could name the person as author and approve a host or a command in their place.
To avoid that, a file received through the App had its rows relabelled as imported and its choice deleted: the file
changed its own history when it was opened.

## Decision

- **The file tells, the computer permits.** In the `.daodan` an author says who did something. Whether a row applies
  is kept on the person's computer, in their own folder beside the machine-local token
  (`egress.APPROVALS_FILE`, `egress.approved`, `egress.approve`), never in the file.
- **An approval names one row at one place.** It is the digest of the row's content, author and instant
  (`project_file.fingerprint`), under the place of the file on disk. A file received, copied or moved is at another
  place and starts with nothing approved, whatever author its rows name.
- **The row first, then the approval.** A person's answer, command or choice is written to the file and then
  approved. If the approval is not kept, the row waits as a proposal: nothing applies by mistake.
- **No author is rewritten.** `project_file.copy` copies the file whole. Confirming someone's row adds a row by the
  person who confirms ([Keep network answers as a log in the project's `.daodan`, applied only where the person approved them](2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md), [Keep each stated command as a log, with its source and author, and trust only what the person approved](2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md)).
- **A person the system does not name signs nothing.** Without a user name, no row that lasts is written.

## Alternatives considered

- Approvals in the file, in a table of their own: rejected; whoever writes the file writes the approval.
- Trusting the author's label, with a machine-local suffix: rejected; the label is in every file the person passes on.
- Relabelling the rows of a received file: rejected; it rewrites authors and deletes a choice.

## Consequences

- The approvals of rows that no longer hold, and of files that are no longer there, are dropped at the next
  approval.
- A project file restored at the same place with the same rows keeps its approvals; any other row asks again.
- Whoever can write the person's own folder can approve in their place, as they can change the person's token.

## Evidence

- [`daodan/core/egress.py`](../../daodan/core/egress.py), [`daodan/core/commands.py`](../../daodan/core/commands.py),
  [`daodan/core/project_file.py`](../../daodan/core/project_file.py)
- [`docs/specs/project-file.md`](../specs/project-file.md#outside-the-revisions), «Outside the revisions»
- [`tests/test_codebase_map_egress.py`](../../tests/test_codebase_map_egress.py),
  [`tests/test_codebase_map_commands.py`](../../tests/test_codebase_map_commands.py),
  [`tests/test_codebase_map_app.py`](../../tests/test_codebase_map_app.py)

## Related

- [Keep network answers as a log in the project's `.daodan`, applied only where the person approved them](2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md)
- [Keep each stated command as a log, with its source and author, and trust only what the person approved](2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md)
- [Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md)
