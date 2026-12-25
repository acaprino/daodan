# Preserve CI alternatives and report unread configuration

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

A CI job can declare several builds, switch directories or depend on a matrix.
GitLab pipelines can import templates from another project. Selecting one build
or silently dropping unread steps changes what the project appears to do.

## Decision

Preserve each command site and report the evidence available for it.
`daodan/core/premap/renovate.py` uses `_workflows` to collect workflow facts.
`_gitlab_jobs` reads local job definitions. `_alternatives` preserves separate
sites with their working directories and source positions where available.
A literal command, a conditional alternative and an observed execution answer
different questions. Only supported command forms supply typed facts.

Report an unread include with `include_not_read`. Use the manager patterns
prepared by `benchmarks/minimum-product/ci_managers.py` from Renovate for
`ci_not_read`. Evaluate support on multiple projects. Record unresolved conditions,
computed arguments, unsupported sites and unlabelled commands separately.

## Alternatives considered

- Pick one preferred build. Separate alternatives can have different outputs.
- Infer remote jobs from a template name. The name cannot establish its contents.
- Score a matrix expression as one fixed invocation. Selecting a value requires evidence.

## Consequences

A job can have a recorded site without a runnable command. A job that ran does
not establish which tests executed. Report lost matches alongside additions.
Missing labels alone cannot prove a command was invented. The GitLab comparison
distinguishes separate local builds in OpenGym and unread external templates
in Apache Answer.

## Evidence

- [Command comparison and remaining gaps](../../benchmarks/minimum-product/w2.md#ci-declarations-d046)
- [Replay of pinned workflow data](../../benchmarks/minimum-product/ci_replay.py)
- [Matrix evidence and limits](../../benchmarks/minimum-product/w2.md#matrix-comparison)
- [Conditional argument and runner controls](../../tests/test_findings_ci_conditions.py)
- [CI reader](../../daodan/core/premap/renovate.py)

## Related

- [Take programmatic commands from four sources](2026-12-18-take-programmatic-commands-from-four-sources.md)
- [Take command nodes from the build tool first](2026-12-05-take-command-nodes-from-the-build-tool-first-and-read-files-statically-as-a-fallback.md)
