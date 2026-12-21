# Do not use Alizer to choose the modules to start and observe

- **Status:** Accepted
- **Date:** 2026-12-05

## Context

The dynamic step needs to know which modules start and are worth observing: an app with a port, and its tests. The
project's rule is to use a ready, maintained solution before writing code. Alizer (`devfile/alizer`) detects a
repository's components, their languages and their ports. The decision rule was written before the measure: if any
gate a–e fails, Alizer is not fit, and the measure stops there. The gates:

- a: no project code runs;
- b: works offline;
- c: suitable licence and activity in the last 12 months;
- d: an official Linux binary;
- e: identical JSON across two runs with the same input.

## Decision

Module selection does not use Alizer. It starts from Daodan's own static graph, the units the build declares
([Let the model plan each module's environment and start, and correct the plan from Kiri's report](2026-12-18-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md), [Make each build unit a module, keep loose files in one virtual module, and classify modules on four orthogonal axes with a deterministic key](2026-12-12-make-each-build-unit-a-module-and-classify-modules-on-four-orthogonal-axes-with-a-deterministic-key.md)).

## Alternatives considered

- Alizer v1.10.0, the last release with a Linux binary: rejected.
  - Gates a–d pass, but gate e fails. On identical input, `alizer component` returned port 5001 and then 5002,
    because Compose's service is picked while iterating a Go map. `alizer analyze` swapped Python and JavaScript
    between two runs.
  - Its component is any folder with a manifest, a library included. It does not tell which modules start.

## Consequences

- The comparison on the thirteen corpus cases was not run, nor the timings or the three checks on `actual`.
- Daodan keeps its own module selection.

## Evidence

- [benchmarks/alizer](../../benchmarks/alizer/README.md), with the raw outputs in `gates/` and
  `check_gates.py` to rerun the gates
- [benchmarks/box-context](../../benchmarks/box-context/README.md), «Modules of interest»

## Related

- [Let the model plan each module's environment and start, and correct the plan from Kiri's report](2026-12-18-let-the-model-plan-each-modules-environment-and-start-and-correct-it-from-kiris-report.md)
- [Make each build unit a module, keep loose files in one virtual module, and classify modules on four orthogonal axes with a deterministic key](2026-12-12-make-each-build-unit-a-module-and-classify-modules-on-four-orthogonal-axes-with-a-deterministic-key.md)
