# Use pnpm declarations and keep lockfile formats separate

- **Status:** Accepted
- **Date:** 2026-12-23

## Context

**Example.** The shop has a pnpm lockfile in format 6 and no version of pnpm. Daodan asks Corepack for the
latest stable pnpm. If that program rejects the lockfile, the user sees the restore error and the file stays intact.

## Decision

Use the project's Corepack declaration in this folder or a parent (`corepack_manager` in
`daodan/core/preparation/node.py`). Otherwise retain an exact `engines.pnpm` (`pnpm`, same file).
With no declaration, install `pnpm@latest` through Corepack. Keep separate Corepack homes for module commands
with different choices. Record installation and restore failures separately.

## Alternatives considered

A table mapping format 6 to pnpm 8 can make an old lockfile readable. The format does not identify the release
that created it or declare which release the project requires.

## Consequences

The [pnpm survey](../../benchmarks/pnpm-version/README.md) found three projects with a format-6 lockfile
and no declared version. They can require a project declaration to restore reproducibly. A range in
`engines.pnpm` still lacks a dedicated resolver.

## Evidence

- [Manager selection and restore tests](../../tests/test_codebase_map_preparation.py)
- [Module isolation tests](../../tests/test_codebase_map_dynamic_app.py)

## Related

- [Project toolchain selection](2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)
