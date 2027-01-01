# Record version support by operation

- **Status:** Accepted
- **Date:** 2026-12-26

## Context

**Example.** The shop uses Next.js 16.5.3, installed by Yarn 4 without `node_modules`. The stack catalog
gives Next.js full credit for detection and a dedicated reader. The reader cannot load `next` there, so
page discovery leaves a gap.

## Decision

Keep project compatibility in the [version register](../upstream-gaps.md#version-support). Identify the
operation, versions, conditions, outcome and evidence together. The integration owner maintains those
claims under the [review protocol](../upstream-gaps.md#maintaining-version-support).

Keep `registry_build.support` in [the catalog builder](../../daodan/core/registry_build.py) as a measure of
reader availability. Keep version selection in [preparation](../../daodan/core/preparation/__init__.py).
A compatibility entry describes evidence and has no effect on which version runs.

## Alternatives considered

One compatibility range per technology loses differences between operations and configurations.
Using a bundled tool's version as the project version loses the actual choice made for a module.

## Consequences

An unlisted combination remains unverified. A new measurement can change the documented coverage
without changing a reader or the tool's support score.

## Evidence

[Next.js repeat](../../benchmarks/minimum-product/w2.md) · [Reader tests](../../tests/test_codebase_map_premap_nextjs.py) · [Runtime versions in the pilot](../../benchmarks/minimum-product/results/pilot-2026-12-25-dr-d28.jsonl)

## Related

- [Rate build tool support by role](2026-12-11-rate-build-tool-support-on-a-one-to-five-scale-by-role.md)
- [Resolve project toolchains in Kiri](2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md)
