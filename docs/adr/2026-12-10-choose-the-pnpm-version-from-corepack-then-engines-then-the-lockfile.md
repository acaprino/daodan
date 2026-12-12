# Choose a folder's pnpm from Corepack's declaration, then an exact `engines.pnpm`, then the lockfile format

- **Status:** Accepted
- **Date:** 2026-12-10

## Context

The pnpm restore is `corepack pnpm install`. Corepack reads only `packageManager` and `devEngines.packageManager`,
and without them it gives the latest pnpm. `umami` and `solid-hackernews` did not start because that pnpm was not
the project's: `solid-hackernews` failed with `ERR_PNPM_BROKEN_LOCKFILE`.

On 9 December 2026 Daodan read the root `package.json` and `pnpm-lock.yaml` of 238 projects, as data. 30 projects
have a root pnpm lockfile:
- `named`: 23 declare `packageManager`.
- `default`: 3 declare nothing, and their lockfile is one the latest pnpm reads.
- `old_lockfile`: 3 declare nothing and have a format-6 lockfile.
- `engines`: 1 has only `engines.pnpm`.

The decision rules were written before the measure. Rule A: an exact `engines.pnpm` in at least 2 projects. Rule B:
`old_lockfile` in at least 2 projects. Below the threshold, a case stays a gap.

## Decision

`preparation/node.py` `pnpm(target_folder, manifests, read)` picks the pnpm of each pnpm restore folder, in this order:

1. A Corepack declaration at the folder or above (`corepack_names`): Corepack decides, and Daodan picks nothing.
2. Else an exact `engines.pnpm` (`preparation.EXACT`) in the nearest manifest that declares one. A range stops the
   search.
3. Else the `lockfileVersion` of the folder's `pnpm-lock.yaml`, read from YAML parser events (`pnpm_lock_version`),
   mapped through `PNPM_LOCKS` (`{"6": "8"}`).

The chosen version is installed with `corepack install -g pnpm@<version>` in the folder's scope (`restore_scoped`).
When a run asks for one version only, that version becomes Corepack's default for the restore.

## Alternatives considered

- Leave the `engines` case a gap: rule A said so, with one project. Step 2 entered anyway on 2026-12-10, with the
  specification `module-preparation-and-start`.
- Read pnpm's constraint from Renovate's extraction: not possible. Renovate 44.239.1 derives it only when it
  rewrites a lockfile (`getConstraintFromLockFile`). `PNPM_LOCKS` is therefore a one-row table written by hand.

## Consequences

- Rule A was adopted below its threshold. Nobody has measured whether `umami` gets past
  `ERR_PNPM_UNSUPPORTED_ENGINE`.
- A range in `engines.pnpm` is not honoured.
- `PNPM_LOCKS` has a row in the register of upstream gaps. It goes when Renovate's extraction reports pnpm's
  constraint.
- A Modal run on 10 December 2026 restored `solid-hackernews` with the version from the table, with no
  `restore_failed`. The table stays.

## Evidence

- [benchmarks/pnpm-version](../../benchmarks/pnpm-version/README.md)
- [docs/upstream-gaps.md](../upstream-gaps.md), row "Renovate 44.239.1"
- [Spec: Module preparation and start](../specs/module-preparation-and-start.md#2-preparation), item 2 "Preparation"
- [`tests/test_codebase_map_preparation.py`](../../tests/test_codebase_map_preparation.py)

## Related

- [Install the most specific version of each declared toolchain, with mise, in the container](2026-12-12-install-the-most-specific-declared-toolchain-version-with-mise.md)
- [Run project commands for observation only when the person asks](2026-11-28-run-project-commands-for-observation-only-when-the-person-asks.md)
