# Prepare each module from its CI and project declarations

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

A CI job can install executables, data and headers missing from the module's language manifests.

## Decision

Use the module's CI job as a primary source of prerequisites. Resolve its runner, conditions, working directory,
toolchains, services, variables and setup before the selected build, test or start. Keep the source of each step.
Report declared packages in the module stack and installation commands alongside starts and tests.
Bind a suite to the first applicable job. Keep its module root, each command's working directory and source.
Unbound installations remain optional in the stack and require selection. When needed, the optional
`commands` model validates, corrects or completes that list, or constructs an installation from cited evidence.
Proposals stay separate from declarations. The person selects them. Only Kiri installs and runs them.

Keep one development start per interface and one test command per suite. A command line can prove it starts with
`--help` or `--version`. Build only where a start requires it. Score coverage per module, including failed starts.

## Alternatives considered

Listing every CI command mixes release jobs with development. Installing a fixed list misses project requirements.

## Consequences

`premap.renovate` reads GitHub Actions and GitLab CI. `dynamic.variables_of` offers prerequisites by module.
Unresolved conditions stay visible and cannot select setup steps. A CI fact whose condition does not resolve stays
in the pre-map, its literal installations offered but not selected; only the dynamic step decides what runs. A name
APT refuses fails its own step, not the preparation. Confirmations match the module, command and
source. The technology specialist targets the restored environment. Measure starts and tests per module.

## Evidence

- [Module runtime](../../benchmarks/module-runtime/README.md)
- [Command discovery](../../daodan/core/delegated_tasks/commands.py)

## Related

- [Run project commands for observation only when the person asks](2026-12-12-run-project-commands-for-observation-only-when-the-person-asks.md)
- [Restore dependencies before execution](2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md)
- [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md)
