# Return the finest progress each tool gives

- **Status:** Accepted
- **Date:** 2026-12-25

## Context

The figures of a container say whether a long step works or stands still, whatever tool runs in it. They cannot say how
much is left. Some tools tell a program how much of a whole is done, some only how much is done, some nothing, and
nothing in Daodan's guides asked whoever integrates one to look. A reader written for one tool (`uv`) had already been
rejected as fitted to a single case.

## Decision

A step under way shows the finest of three levels: it works or stands still, how much is done so far, how much of the
whole is done with its percentage. Finding and returning that level is part of every integration of a build tool,
toolchain, package manager, test runner or analyzer, new or changed
([how](../architecture/analysis-playbook.md#report-the-progress-of-a-tool)).

- **Always checked.** The integration looks in the tool's official documentation for how much is done and the total, and
  writes one of five states in the tool's card, with its source: `total`, `percent`, `events`, `undocumented`, `none`.
- **Always returned where it exists.** A `total`, a `percent` or the count of the `events` leaves the container as one
  line of one form, `DAODAN-PROGRESS <run> <unit> <done> <total|->`, the same for every tool
  (`daodan/core/tool_progress.py`). The host and the page know no tool: `module_runtime.Progress` reads the line,
  `Bus.within` writes it beside the step's own count, and `underWay` (`viewer/app/plan.ts`) puts it in the one bar of
  the action in progress. The step's own count is of its actions, so it is never the percentage of one of them.
- **Never made up.** Where the tool gives nothing, the step says that it works or stands still, from the
  [figures of its container](2026-12-25-say-how-a-long-step-goes-with-the-figures-of-its-container.md). Nothing is
  estimated, and nothing is read whose form no official page describes or shows.

## Alternatives considered

- Read a tool's progress only if its work lasts two minutes or more in at least three measured projects. The check would
  start from the projects seen and not from the tool. The owner chose to check and return always.
- Show a percentage or nothing. A count with no total still says that the tool gets further, which a busy CPU does not,
  and the owner asked for every level a tool can give.
- Read on the host the text each tool writes for people: it depends on the version and the language of that text, and
  lets private values out.
- Accept numbers a tool gives in fields no page describes (npm, pnpm): they change without notice.
- Let a reader take the place of the reporters a project configured, so that every run of Vitest and Jest has a count. A
  reporter can be code of the project, whose calls step 7 records, and a later command can read the report it writes.

## Consequences

- Each card has a `Progress` section, checked again at every release of the tool.
- The cards say which tools have a reader. Those that give a count and have none yet, and the steps that do not listen
  yet, are in the [specification](../specs/proposed/avanzamento-degli-strumenti.md).
- The count is the tool's: all of its tests done is not the end of the step.
- What the project configured stays. A few runs of Vitest and Jest have no count because the reader cannot name again
  [one of their reporters](../reference/languages.md#progress-of-the-tools-without-a-card).
- Only APT, for the system packages, documents how much of a whole download is done. With the other package managers
  that wait keeps to the container's figures.

## Evidence

- The states and their sources: [build tool cards](../reference/build-tools/README.md#capability-matrix) and
  [tools without a card](../reference/languages.md#progress-of-the-tools-without-a-card), checked on the official
  documentation on 25 December 2026.
- [`tests/test_tool_progress.py`](../../tests/test_tool_progress.py): the line, the readers and what the page is told.
  It passes with pytest 5.4.3, 6.2.5, 7.4.4, 8.4.0 and 9.2.0, also under pytest-xdist 3.9.0 and pytest-cov 7.1.0, with
  unittest of Python 3.8 to 3.14, with Django 2.2, 3.2, 4.2, 5.2 and 6.0, with Gradle 6.9.4, 7.6.4, 8.14.9, 9.2.0 and
  9.9.4, with Maven 3.6.3, 3.8.8, 3.9.11, 3.10.0 and 4.0.0-rc-7, both on tests of JUnit 5.11.4, with Surefire 3.5.2 and
  3.7.0 on tests of JUnit 4 and 5, the second also on TestNG 7.10.2, with Go 1.27.5, with Cargo 1.74.1, 1.89.0 and
  1.100.1, and on the output of CTest 3.28.3 and Meson 1.13.1.
  It passes with the last release of each major version of Jest from 20 to 30, with sixteen of Vitest from 0.10 to 5.1
  (the six from 3.0 have a count) and with Playwright 1.50, 1.62 and 1.66 (the last has one). It passes with Node
  18.20.8, 20.20.2, 22.24.0, 24.24.0, 25.9.0 and 26.15.1 (the last four have a count of its test runner), and with the
  SDKs 6.0.428, 8.0.428, 9.0.321 and 10.0.404 of .NET, on tests of xUnit, NUnit and MSTest.
- In Daodan's own Kiri, on Windows with WSL 2, the count of every reader reached the journal while its tool worked
  ([26 December 2026](https://github.com/acaprino/daodan/actions/runs/51931221576)).
- In Daodan's window on Windows, the page showed the count during the analysis of
  [chi, Klaxon, CleanArchitecture and Alacritty](https://github.com/acaprino/daodan/actions/runs/51931954785), of
  [NormCap](https://github.com/acaprino/daodan/actions/runs/51933760359) and of
  [JavaPoet](https://github.com/acaprino/daodan/actions/runs/51936559504), whose tests of JUnit 4 have no total.
- `viewer/test/app-notices.test.ts`, `viewer/test/app-plan.test.ts`, `viewer/test/browser.mjs`.

## Related

- [Say how a long step goes with the figures of its container](2026-12-25-say-how-a-long-step-goes-with-the-figures-of-its-container.md)
- [Rate each build tool's support on a 1–5 scale](2026-12-11-rate-build-tool-support-on-a-one-to-five-scale-by-role.md)
