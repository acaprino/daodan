# Design the static start-discovery prototype after Netlify Build Info and Railpack

- **Status:** Accepted
- **Date:** 2026-12-05

## Context

The dynamic step needs to know how to start and test the modules of interest. A library that finds those commands
statically, without running anything, was prototyped beside the commands box. Two maintained tools already solve the
problem for deployment: Netlify Build Info, which detects frameworks and their commands, and Railpack, which plans a
build and a start. The prototype had to take what they prove and leave out what only fits one project.

## Decision

- **Contract.** `discover(project, modules=()) -> bytes` reads only the listed files of an immutable snapshot. It writes
  repeatable JSON (`commands`, `gaps`) and starts no process, imports no analysed source, evaluates no configuration and
  uses no network.
- **From Netlify**, data cards and precedence to the explicit command that invokes the framework. The cards are
  `framework-commands.json`, a mechanical projection of every `dev.command` in `netlify/framework-info` at revision
  `db4604fc35bcea5dfdb502571ba257ea17d877ca`, with the MIT licence beside it. They only recognise invocations
  already declared; a port always comes from the project.
- **From Railpack**, a JSON plan kept apart from the executor, the Procfile among the sources, and an explicit result
  (a gap with its cause) when a module has no start.
- **Not taken:** the fallbacks of both tools to typical script names, `main` or a conventional file. Script names
  serve only to resolve references.
- **Provenance in order of priority:** `declared`, `launcher`, `entry_point`, `framework_default`. The last two are
  `proposed` and need a person's confirmation before any start ([Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)).
- **Admission rule, written before the measure:** a source enters the core only if, disabled alone, it loses an
  expected command that no other source finds, in each of at least two projects.

## Alternatives considered

- Netlify's and Railpack's name-based fallbacks: rejected; a typical name is a guess, not evidence from the project.
- `compose config` as the Compose reader: it loses line numbers and can resolve includes and environment files; the
  prototype reads literal PyYAML nodes and leaves what needs resolution as a gap.

## Consequences

- Measured on 2026-12-05 in a container without network: declarations pass the rule (Actual and Tududi). Launchers do
  not: only Tududi loses a command without them, one project where the rule asks two.
- The prototype covers 2 of 33 modules with an expected start and 0 of 33 tests. Starts that need a build stay
  uncovered. Code entry points and framework defaults as sources of their own are not implemented.
- Nothing in `daodan/` uses the prototype; it lives in `benchmarks/start-discovery/`.

## Evidence

- [`benchmarks/start-discovery/README.md`](../../benchmarks/start-discovery/README.md), «Fonti e reader», «Perimetro
  del prototipo», «Regola dei due progetti (5 dicembre 2026)»
- [`benchmarks/start-discovery/results/source-comparison.json`](../../benchmarks/start-discovery/results/source-comparison.json)

## Related

- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
- [Ask the commands task only for the starts and tests the dynamic step runs](2026-12-05-ask-the-commands-task-only-for-the-starts-and-tests-the-dynamic-step-runs.md)
- [Take command nodes from the build tool first, and read a file statically only as a fallback](2026-12-05-take-command-nodes-from-the-build-tool-first-and-read-files-statically-as-a-fallback.md)
