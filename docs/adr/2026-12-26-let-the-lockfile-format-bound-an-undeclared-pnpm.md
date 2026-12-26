# Let the lockfile format bound a pnpm the project does not declare

- **Status:** Accepted
- **Date:** 2026-12-26

## Context

**Example.** The shop has a pnpm lockfile in format 6.0 and names no version of pnpm. The latest pnpm, 12.31.0, refuses
that file. Nothing is installed, so the shop's framework cannot list its pages either.

Each pnpm reads a few lockfile formats. The changelog of
[pnpm 10.0.0](https://github.com/pnpm/pnpm/blob/v10.0.0/pnpm/CHANGELOG.md) removes the conversion from format 6 and
says to use pnpm 9 for it. The one of [pnpm 9.0.0](https://github.com/pnpm/pnpm/blob/v9.0.0/pnpm/CHANGELOG.md) drops
format 5. The format does not say which release wrote the file.

## Decision

Take the pnpm of a folder from the first of these that answers (`pnpm` in `daodan/core/preparation/node.py`):

1. the project's Corepack declaration in this folder or a parent (`corepack_manager`);
2. an exact `engines.pnpm`;
3. the newest release that installs the format of its `pnpm-lock.yaml` without writing it. `PNPM_LINES` names the line
   for each format the latest release refuses: pnpm 9 for format 6.0;
4. the latest stable release.

Yarn follows the same rule: a lockfile with the header of version 1 is restored by Yarn 1 (`yarn`, same file).

Keep separate Corepack homes for module commands with different choices. Record installation and restore failures
separately. A line enters `PNPM_LINES` with pnpm's own statement, a restore measured on a real project, a test and its
row in the [register](../upstream-gaps.md#register-of-forks-and-gaps).

## Alternatives considered

- **Always the latest release.** It was the rule from 23 December. A project that is complete and locked could not be
  restored, although pnpm 9 reads its file.
- **pnpm 8 for format 6.0.** It was the default when the format appeared. pnpm 9 reads the same file and is newer.
- **Convert the lockfile.** It would change the project's file and could change the locked versions.

## Consequences

- The restore installs the versions of the lockfile, and the file stays as it was. The version chosen is Daodan's and
  never enters the pre-map as the project's declaration.
- pnpm [supports only 10 and later](https://github.com/pnpm/pnpm/security/policy). The last release of the 9 line is
  9.15.9, of March 2025, and a defect found in it stays. It is accepted because pnpm runs only in the container, and no
  supported release installs the format.
- pnpm 9 asks for Node 18.12 or later. A project that declares an older Node keeps its restore error.
- Formats 5.x and 6.1 have no line, since no measured project uses them without a declaration. Their restore ends in
  `restore_failed`, with pnpm's own message.
- A range in `engines.pnpm` still has no resolver: the lockfile decides, and pnpm reports a range its release does not
  satisfy.

## Evidence

- [Next Subscriptions, restored and listed](../../benchmarks/tool-coverage/version-support.md#nextjs-14-15-and-16)
- [Survey of the declared pnpm versions](../../benchmarks/pnpm-version/README.md)
- [Manager selection and restore tests](../../tests/test_codebase_map_preparation.py)
- [Module isolation tests](../../tests/test_codebase_map_dynamic_app.py)

## Related

- [Resolve project toolchains in Kiri and use the latest stable release by default](2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)
- [List Next.js routes with the functions its build uses](2026-12-26-list-nextjs-routes-with-the-functions-its-build-uses.md)
