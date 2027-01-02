# Offer unbound CI job settings only for explicit test selections

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

**Example.** Cedar's CI runs a script in the cart folder with a test configuration.
The test runner is hidden inside that script. A reviewer selects the configuration by
its name and job when running the cart suite. The shop start keeps its original settings.

A job can declare useful settings even when Daodan has no proof of which suite it
runs. A folder match alone gives insufficient evidence for a default.

## Decision

In [`mercury_ci._job_settings`](../../daodan/core/premap/mercury_ci.py), use the existing
GitHub Actions evaluator and shell working directories. For a job
with no linked suite, retain literal workflow and job settings with the folders of
shell steps proven eligible on Linux. Job settings override workflow settings.
Exclude Actions expressions. Leave linked jobs, service variables and step overrides
on their existing paths.

In [`dynamic.variables_of`](../../daodan/core/dynamic/__init__.py), offer each setting
as a separate `ci-job` source to tests in those folders. Show
the name and job in the selector and keep the value hidden. Neither profile selects
the source. A choice records the variable and source ID. `dynamic.resolve_env` puts it in the private
environment of the selected suite only. A changed command cannot inherit this input.
A missing source cannot substitute a different value. Choosing a variable selects
no step, service, start or additional command.

## Alternatives considered

Guessing the test from the script's name would require rules for individual
projects. Applying a whole job to every suite in the folder could change existing
test environments. Typing each value again loses its link to the job.

## Consequences

Settings remain in the local CI facts. The selector and saved choice contain no
literal from this source. Private suites stay isolated from application starts.
Choosing settings may leave independent failures in the dependency installation.
GitLab scripts retain their existing handling.

## Evidence

- [Two pinned CI jobs](../../benchmarks/module-runtime/README.md#choosing-an-unbound-jobs-settings)
- [Folder, profile and replay controls](../../tests/test_findings_selection.py)
- [Command selector](../../viewer/test/app-commands.test.ts)

## Related

- [Verify only selected suites before application starts](2026-12-21-verify-only-selected-suites-before-application-starts.md)
- [Run CI and Compose services with their consuming modules](2026-12-22-run-ci-and-compose-services-with-their-consuming-modules.md)
