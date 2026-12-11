# Reuse an observation run that reached its end, and retry the ones the environment failed

- **Status:** Accepted
- **Date:** 2026-11-28

## Context

A test run under a recorder costs minutes, memory and downloads, and on the same snapshot the same code gives the same
calls. Some runs, however, end the way they do because of the environment rather than the code: a service the CI
starts beside the tests did not come up, a CI step before the tests failed, a host request was left unanswered. The
JavaScript observer reused such runs, and the app run had a rule of its own.

## Decision

- One rule for every observer and for the app run, in `daodan/core/dynamic/execution_cache.py`:
  - `finished` — a run whose tests ran to their end (`ran`, whatever their exit code) is not run again on the same
    snapshot; an interrupted run (`timeout`, `killed`), one that did not start (`not_started`) and one with no tests
    are run again, together with the evidence they already produced (`merge_sites`).
  - `RETRIED` — a finished run that said `service_unavailable`, `ci_step_failed`, `ci_step_not_run` or
    `approval_required` is not reused (`reusable`, `retried`); the next analysis tries it again. A gap that comes from
    the plan itself (a service whose image the CI computes) does not count, because a new attempt cannot change it.
- A run is reused even when it placed no row.
- The cache key (`execution_cache.key`) holds the manifest, the parser and resolver versions, the observer's
  `NAME@VERSION`, the fingerprint of its recorder files (`recorder_fingerprint`), each language's analyzer and the plan.
  A cache whose observed rows a static analyzer has since replaced on the same snapshot is not read.

## Alternatives considered

- Reuse every finished run, whatever its gaps: rejected by the owner; a run with a service that did not start would
  stay wrong until the snapshot changed.
- A rule in each observer: rejected; it already disagreed between the JavaScript observer and the app run.

## Consequences

- A failing test is the code's outcome and is reused; a failure of the environment is retried at every analysis until
  it goes away.
- A run with no preparation (`not_run`) is retried at every analysis.
- Changing an observer's code or recorder invalidates its cached runs without a version bump.

## Evidence

- [Step 07 · `run_and_observe`](../architecture/steps/07-run-and-observe.md)
- [`daodan/core/dynamic/execution_cache.py`](../../daodan/core/dynamic/execution_cache.py)
- [`tests/test_codebase_map_dynamic.py`](../../tests/test_codebase_map_dynamic.py),
  [`tests/test_codebase_map_dynamic_app.py`](../../tests/test_codebase_map_dynamic_app.py),
  [`tests/test_codebase_map_dynamic_services.py`](../../tests/test_codebase_map_dynamic_services.py)

## Related

- [Run the analysis as eight steps with one owner per fact](2026-11-25-run-the-analysis-as-eight-steps-with-one-owner-per-fact.md)
