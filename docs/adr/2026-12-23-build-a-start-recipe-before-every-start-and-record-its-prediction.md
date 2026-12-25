# Build a start recipe before every start, and record its prediction beside the outcome

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

Daodan finds start commands in one ordered way: every reader follows one contract and one join merges the results.
What a start needs beside its command has no such place. The plan holds the command and the declared port. The
variables, the services and the files are gathered beside it. A port that only the built image declares, and a selected
value that was never supplied, are found by the executor, after it has built images.

The person therefore learns what is missing one attempt at a time. In nine of the ten saved results of Bank of Anthos
none of its 11 starts succeeded: five ended as `image_port_missing` and six as `app_not_started`, and nothing said
beforehand which to expect. The saved runs do not hold the planned port or the source of the variables, so nobody can compute afterwards how many failures were
knowable before the start.

## Decision

The owner's direction of 23 December 2026.

1. **One recipe per selected start, built before anything is built or run.** It has eight parts: command or image,
   port, environment variables, files, companion services, the source of each fact, missing requirements and the
   criterion of a successful start. It is made only of facts Daodan already recorded.
2. **One state per recipe, with its reasons.** `incomplete`: a check Daodan already applies prevents the start, on
   facts available now. `to_verify`: the start can be attempted and a named condition is uncertain. `ready`: every
   applicable check is satisfied and no uncertainty is flagged. A `to_verify` reason names both what is uncertain and
   the observation that settles it. A reason without the two is not valid.
3. **The prediction is frozen, and the outcome is written beside it.** Each attempt has its own identifier. A corrected
   start that is tried again is a new attempt and replaces nothing.
4. **The record holds names and sources, never values,** and no output of the project's processes.
5. **Observation comes before integration.** The recipe first describes the starts and changes no decision. The
   executor receives the recipe as its input only in a later change, compared with the first on the same inputs.

The code is `daodan/core/dynamic/recipe.py`. The [specification](../specs/module-preparation-and-start.md#the-start-recipe)
says how it works, the [plan](../plans/ricetta-avvio.md) what comes next.

## Alternatives considered

- Fixing the port of image starts alone: the next missing fact would again be found one attempt at a time.
- Adding Kubernetes as a source first: of the 208 groups of required start variables in the reference corpus, 56 lack a
  value and need no secret, and 78 lack one and need a secret. Saying what is missing serves all of them.
- Recording and integrating in one change: a different outcome could come from the measure or from the moved code.
- Two states, ready or not: a port inherited from a base image is known only after the build, so it would be counted
  as an error or as a success before anyone looked.
- Reading obligatory variables from the code with rules on their names: a variable that is read can be optional, have
  a default or serve a disabled feature.

## Consequences

- A start is explained before it runs, and the explanation can be proved wrong by its own outcome.
- The recipe and the executor share one gathering of variables, files, services and CI steps (`recipe.Needs`). Before
  the integration each derived them on its own.
- Daodan records no list of the variables a program reads. A start can be `ready` and fail for a variable no source
  names. The measure shows how often: it is the case `ready` and failed.
- `app.explore` hashes the bytes of the runner's files into the key of its kept result. The recipe adds nothing to that
  key. The release that adds the call in `app.py` still makes the first analysis of each project run its starts once
  more, as every change of that file does.
- Two rules decided with this one arrive with the sources they concern, each with its own ADR: secrets are always
  supplied by the person, and Kubernetes is a general source of starts where the link between image, service and
  configuration is proved.

## Evidence

- [Blind discovery](../../benchmarks/blind-discovery/README.md), whose saved results hold the Bank of Anthos starts.
- [Minimum product](../../benchmarks/minimum-product/README.md), whose saved starts lack the port and the variable
  sources.
- The count on `examples/*/commands.json` at `2914c76b` is reported in the [plan](../plans/ricetta-avvio.md#misure-di-partenza).
  It is not yet a benchmark of the repository.

## Related

- [Separate process outcomes from observation coverage](2026-12-22-separate-process-outcomes-from-observation-coverage.md)
- [Plan module commands with the model and resolve tool versions in preparation](2026-12-23-plan-module-commands-with-the-model-and-resolve-tool-versions-in-preparation.md)
- [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
- [Leave no project file out for its name; mask secrets with Daodan's engine, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
