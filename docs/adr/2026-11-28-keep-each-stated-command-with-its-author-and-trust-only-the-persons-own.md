# Keep each stated command with its source and author, and trust only the person's own

- **Status:** Accepted
- **Date:** 2026-11-28

## Context

What `run_and_observe` runs comes from several sources: the person, an assistant over MCP, the build tool's
convention, the project's files, its CI, the configured `commands` task. A command that runs is project code in the
container, so who stated it decides whether it may run without asking. The project file `.daodan` travels: a person
can receive one from someone else, with that person's commands and choices in it.

## Decision

- **A command is never guessed.** It comes from a source and says which; with no source, the slot is a gap.
- **Grades by source.** The person's own command stated in Daodan is `confermato`; the build tool's convention, the
  project's files and the CI are `dichiarato`; the assistant's and the configured task's are `proposto`.
- **Where stated commands live.** In the project file (`.daodan`, table `commands`), never in the analysed project,
  each with who stated it (`by`, stored as `stated_by`: `user` or `assistant`), its `author` (`egress.person`) and
  `stated_at` (`daodan/core/commands.py`).
  Without a project file (MCP or the command line on a folder of their own) they hold for the run (`commands.HELD`)
  and are not saved.
- **Another author's command is a proposal.** It is listed with its author and graded `proposto` (`commands._graded`):
  never preselected (`dynamic.preselected`), never run from MCP or the command line, until the person confirms it
  (`commands.confirm`), which makes it theirs and keeps `proposed_by`.
- **Choices belong to their author.** What the person chose to run (`command_choice`) is kept with its author; another
  author's choice counts as none (`commands.chosen`). A choice names a `proposto` command by its words too
  (`dynamic._same`): if another command arrives in its place, the person chooses again.
- **The assistant only proposes.** MCP sets commands as `assistant` (`codebase_map_set_command`) and never replaces
  the user's (`commands.set`); the App sets, confirms and removes. The user's command comes first
  (`dynamic.PRECEDENCE`: user, assistant, CI).

## Alternatives considered

None recorded.

## Consequences

- The App shows each command in a received `.daodan` as a proposal, even when the author's name matches the
  recipient's. The person can confirm each one in the opened copy without a checkout. Confirmation leaves the
  choice of what runs empty. It starts no analysis and grants no network access. Importing a saved copy asks again.
- Running commands requires a checkout. Opening a document does not connect it to the sources named in it.
- MCP and the command line can run only `dichiarato` commands and the person's own.
- Commands held without a project file are gone after the run.

## Evidence

- [Step 07 · `run_and_observe`](../architecture/steps/07-run-and-observe.md)
- [`.daodan` format](../specs/project-file.md#outside-the-revisions), «Outside the revisions», tables `commands` and `command_choice`
- [`tests/test_codebase_map_commands.py`](../../tests/test_codebase_map_commands.py)
- [`tests/test_codebase_map_app.py`](../../tests/test_codebase_map_app.py) and [the App in a browser](../../viewer/test/browser.mjs)

## Related

- [Keep network answers in the project's `.daodan`, applied only from their author](2026-11-28-keep-network-answers-in-the-project-file-trusted-only-from-their-author.md)
- [Run project commands for observation only when the person asks](2026-11-28-run-project-commands-for-observation-only-when-the-person-asks.md)
- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Keep each repository's map and its history in one SQLite `.daodan` file, outside the checkout](2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md)
