# Retry observation failures caused by the environment

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

A recorded test run costs time, memory and downloads. A companion service can fail to start, a build
step can stop or a toolchain download can fail independently of the checkout. A later analysis can
have different host decisions or a different memory limit. The graph can still hold earlier calls
when someone declines a new run.

## Decision

- One rule for every observer and for the app run, in `daodan/core/dynamic/execution_cache.py`:
  - `finished` — a run whose tests ran to their end (`ran`, whatever their exit code) is not run again on the same
    snapshot; an interrupted run (`timeout`, `killed`), one that did not start (`not_started`) and one with no tests
    are run again, together with the evidence they already produced (`merge_sites`).
  - `RETRIED` — a finished run that said `service_unavailable`, `ci_step_failed`, `ci_step_not_run`,
    `approval_required`, `host_unreachable`, `host_denied`, `toolchain_unavailable`, `memory_limit_reached`,
    `passive_scan_not_started` or `passive_scan_not_finished` is retried the next time its slot is selected.
    The new attempt still requires the usual permissions and enforces every denial. A gap that comes from
    the plan itself (a service whose image the CI computes) does not count, because a new attempt cannot change it.
- A run is reused even when it placed no row.
- The cache key (`execution_cache.key`) holds the manifest, the parser and resolver versions, the observer's
  `NAME@VERSION`, the fingerprint of its recorder files (`recorder_fingerprint`), each language's analyzer and the plan.
  A cache whose observed rows a static analyzer has since replaced on the same snapshot is not read.

### What survives a retry

- A stored observation remains evidence about its producing run. Keep test and application evidence
  separate. When a later analysis declines or fails to refresh one of them, assembly reports
  `observed-earlier` with the available time of each stale source and the reason. Two runs can
  share one destination without sharing a timestamp. Historical calls cannot certify that run.
- Use Kiri outcomes for a correction only through the existing, selected planning path with its
  disclosure controls. An observation never grants permission to launch another command.
- Step 9 can use an installed package that its inventory can bind to the current checkout. Neither a
  process log nor a model suggestion can establish a package version. Keep the security check usable
  when execution is declined. Do not create a second inventory from logs.

## Alternatives considered

- Reuse every finished run, whatever its gaps: rejected by the owner; a run with a service that did not start would
  stay wrong until the snapshot changed.
- A rule in each observer: rejected; it already disagreed between the JavaScript observer and the app run.

## Consequences

- An ordinary test failure remains reusable. A restore or setup error by itself does not establish a network
  failure. A separate environmental gap triggers a retry.
- A run with no preparation (`not_run`) is retried at every analysis.
- Changing an observer's code or recorder invalidates its cached runs without a version bump.

## Evidence

- [Step 07 · `run_and_observe`](../architecture/steps/07-run-and-observe.md)
- [`daodan/core/dynamic/execution_cache.py`](../../daodan/core/dynamic/execution_cache.py)
- [Preserving earlier observations](../../tests/test_findings_pipeline.py) and [dependency inputs](../architecture/steps/09-check-dependencies.md)
- [`tests/test_findings_reuse.py`](../../tests/test_findings_reuse.py),
  [`tests/test_codebase_map_dynamic.py`](../../tests/test_codebase_map_dynamic.py),
  [`tests/test_codebase_map_dynamic_app.py`](../../tests/test_codebase_map_dynamic_app.py),
  [`tests/test_codebase_map_dynamic_services.py`](../../tests/test_codebase_map_dynamic_services.py)

## Related

- [Run independent checks within the selected analysis steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)
