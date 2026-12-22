# Keep each stated command as a log, with its source and author, and trust only what the person approved

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

What `run_and_observe` runs comes from several sources: the person, an assistant over MCP, the build tool's
convention, the project's files, its CI, the configured `commands` task. A command that runs is project code in the
container, so who stated it decides whether it may run without asking. The project file `.daodan` travels: a person
can receive one from someone else, with that person's commands and choices in it, and the file must still tell who
stated, confirmed and removed each command.

## Decision

- **A command is never guessed.** It comes from a source and says which; with no source, the slot is a gap.
- **Grades by source.** The person's own command stated in Daodan is `confermato`; the build tool's convention, the
  project's files and the CI are `dichiarato`; the assistant's and the configured task's are `proposto`.
- **Where stated commands live.** In the project file (`.daodan`, table `commands`), never in the analysed project,
  each with who stated it (`by`, stored as `stated_by`: `user` or `assistant`), its `author` (`egress.person`) and
  `stated_at` (`daodan/core/commands.py`).
- **The table is a log in addition only.** The command that holds for a kind, folder and runner is the last row of
  that slot. Stating, confirming and removing a command are new rows (`set`, `confirm`, `remove`), and so is each
  choice of what runs (`command_choice`); no row is changed or deleted (`project_file.command_log`).
  Without a project file (MCP or the command line on a folder of their own) they hold for the run (`commands.HELD`)
  and are not saved.
- **A command the person did not approve here is a proposal.** A command is the person's own only where they approved
  that very row on their computer ([Keep a person's approvals on their computer, and never rewrite an author in the `.daodan`](2026-12-12-keep-a-persons-approvals-on-their-computer-and-never-rewrite-an-author-in-the-daodan.md)). Any other is listed with its author and graded `proposto`
  (`commands._graded`). Until the person confirms it, `dynamic.preselected` excludes it, so MCP and
  `snapshot.py write` cannot run it. Confirmation (`commands.confirm`) adds a row by them and keeps `proposed_by`.
  If another person wrote the command, the listing also reports `written_by` from the most recent
  matching statement in the same slot. Confirmation keeps its own `author`. A removal or replacement
  ends that attribution. Local approvals continue to use the original signed row without view fields.
- **A choice holds where it was approved.** What the person chose to run (`command_choice`) is kept with its author;
  a choice the person did not approve on their computer counts as none (`commands.chosen`). A choice names a `proposto` command by its words too
  (`dynamic._same`): if another command arrives in its place, the person chooses again.
- **The assistant only proposes.** MCP sets commands as `assistant` (`codebase_map_set_command`) and never replaces
  the user's (`commands.set`); the App sets, confirms and removes. The user's command comes first
  (`dynamic.PRECEDENCE`: user, assistant, CI).

## Alternatives considered

None recorded.

## Consequences

- The App shows each command in a received `.daodan` as a proposal, even when the author's label is the
  recipient's own. The person can confirm each one in the opened copy without a checkout. Confirmation leaves the
  choice of what runs unapproved. It starts no analysis and grants no network access. Importing a saved copy asks again.
- Running commands requires a checkout. Opening a document does not connect it to the sources named in it.
- MCP and `snapshot.py write` can run only `dichiarato` commands and the person's own. The detached pass
  (`resolve_edges --pass`) can also reuse a locally approved selection of a proposal with `chosen`.
- Commands held without a project file are gone after the run.

## Evidence

- [Step 07 · `run_and_observe`](../architecture/steps/07-run-and-observe.md)
- [`.daodan` format](../specs/project-file.md#outside-the-revisions), «Outside the revisions», tables `commands` and `command_choice`
- [`tests/test_codebase_map_commands.py`](../../tests/test_codebase_map_commands.py)
- [`tests/test_codebase_map_app.py`](../../tests/test_codebase_map_app.py) and [the App in a browser](../../viewer/test/browser.mjs)

## Related

- [Keep network answers as a log in the project's `.daodan`, applied only where the person approved them](2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md)
- [Keep a person's approvals on their computer, and never rewrite an author in the `.daodan`](2026-12-12-keep-a-persons-approvals-on-their-computer-and-never-rewrite-an-author-in-the-daodan.md)
- [Verify only selected suites before application starts](2026-12-21-verify-only-selected-suites-before-application-starts.md)
- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Keep each repository's map and its history in one SQLite `.daodan` file, outside the checkout](2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md)
