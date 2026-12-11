# Ask the commands task only for the starts and tests the dynamic step runs

- **Status:** Accepted
- **Date:** 2026-12-05

## Context

The `commands` task was scored against the corpus references, which are inventories of every command a project
writes (`actual`: 154). The score rewarded finding more, and an instruction to treat every target, script and CI step
as a command of its own entered that way. The only consumer is `run_and_observe`: it uses starts and tests, reads
`kind`, `root`, `argv`, `runner`, `port` and `surface` (`commands.merged`), runs a build only before a start that
needs it (`needs_build`, `dynamic/app.py`), and reads no `profile`, `env`, `before` or `needs`.

## Decision

The owner's rule: the task serves the dynamic step.

- **Starts and tests only** (`commands.ASKED`). The instruction asks one start per interface a module serves (its
  surface, or none for an API, a worker, a command line), the development start from source, and one command that runs
  its tests; it forbids builds, installs, lint, release, a second place of the same command and another environment of
  the same interface (`commands.SYSTEM`). A build enters only because a start needs it.
- **Modules of interest** are those that start and can be observed: a service, a backend, an API, an interface (web,
  webview, desktop, Android, iOS, terminal), a worker, a command line. A library, a tool's plugin and documentation are
  not.
- **A product's command line starts like any other module**: its expected start is the command that makes it answer
  and exit (`--version`, `--help`), with the build it needs.
- **Scoring is per module**, not per command found: modules with a covered start (the main measure), surfaces, tests,
  builds, cleanliness (starts given outside a module of interest) and cost, each per project.

## Alternatives considered

- An inventory of every command, with every target and script as its own: rejected; it rewards what the dynamic step
  does not use and lengthens the answers.

## Consequences

- Builds, preparations and debug commands are not asked; the tests of a library that the pre-map does not find are
  asked by no one.
- A module that only has a start gap (an Android app without an SDK) is counted apart: there the right answer is the
  gap.

## Evidence

- [`benchmarks/box-context/README.md`](../../benchmarks/box-context/README.md), «Ground truth», and
  [`benchmarks/box-context/starts-and-tests.md`](../../benchmarks/box-context/starts-and-tests.md)
- [AI touchpoints](../architecture/services/ai-touchpoints.md), «Command discovery task»

## Related

- [Run project commands for observation only when the person asks](2026-11-28-run-project-commands-for-observation-only-when-the-person-asks.md)
- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Let the commands model choose from an index of files what it reads](2026-12-04-let-the-commands-model-choose-from-an-index-what-it-reads.md)
- [Choose the modules to start with a model before asking their commands](2026-12-05-choose-the-modules-to-start-with-a-model-before-asking-their-commands.md)
