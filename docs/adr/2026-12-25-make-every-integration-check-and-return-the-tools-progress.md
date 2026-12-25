# Make every integration check and return the tool's progress

- **Status:** Accepted
- **Date:** 2026-12-25

## Context

The figures of a container say whether a long step works or stands still, whatever tool runs in it. They cannot say how
much is left. Some tools tell a program how much they have done and the total, others do not, and nothing in Daodan's
guides asked whoever integrates one to look. A reader written for one tool (`uv`) had already been rejected as fitted to
a single case.

## Decision

Progress is part of every integration of a build tool, toolchain, package manager, test runner or analyzer, new or
changed ([how](../architecture/analysis-playbook.md#report-the-progress-of-a-tool)).

- **Always checked.** The integration looks in the tool's official documentation for how much is done and the total, and
  writes one of five states in the tool's card, with its source: `total`, `percent`, `events`, `undocumented`, `none`.
- **Always returned where it exists.** A `total` or a `percent` leaves the container as one line of one form,
  `DAODAN-PROGRESS <run> <unit> <done> <total>`, the same for every tool. The host and
  the page know no tool. No code carries this part yet.
- **Never made up.** Without an official form the step keeps the container's figures. Nothing is estimated, and no text
  written for people is read.

## Alternatives considered

- Read a tool's progress only if its work lasts two minutes or more in at least three measured projects. The check would
  start from the projects seen and not from the tool. The owner chose to check and return always.
- Read on the host the text each tool writes for people: it depends on the version and the language of that text, and
  lets private values out.
- Accept numbers a tool gives in fields no page describes (npm, pnpm): they change without notice.

## Consequences

- Each card has a `Progress` section, checked again at every release of the tool.
- The line is defined and not read yet: `module_runtime.Progress` accepts only the marks Daodan had before, and no
  integration returns it. What is missing and in which order is in the
  [specification](../specs/proposed/avanzamento-degli-strumenti.md).
- Only APT, for the system packages, documents how much of a whole download is done. With the other package managers
  that wait keeps the container's figures.

## Evidence

- The states and their sources: [build tool cards](../reference/build-tools/README.md#capability-matrix) and
  [tools without a card](../reference/languages.md#progress-of-the-tools-without-a-card), checked on the official
  documentation on 25 December 2026. None was tried in the container.

## Related

- [Say how a long step goes with the figures of its container](2026-12-25-say-how-a-long-step-goes-with-the-figures-of-its-container.md)
- [Rate each build tool's support on a 1–5 scale](2026-12-11-rate-build-tool-support-on-a-one-to-five-scale-by-role.md)
