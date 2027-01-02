# Maintain file recognition and dependency extraction together in Mercury

- **Status** Accepted
- **Date** 2026-12-31

## Context

A file name can identify several possible readers. A version in a lockfile can describe a package that
was never installed. The upstream manager registry, the parsers and Daodan's own inventory change independently.

## Decision

**Example.** A repository contains `package.json` and `pnpm-lock.yaml`. The first file qualifies for
both npm and Bun readers. Only the lock supplies the selected pnpm versions. A missing workspace manifest
keeps the selection without establishing which package declared it.

Mercury owns the [manager index and selectors](../../mercury/src/managerFiles.ts) and records candidates
separately from declarations, tools and selections in [Inventory](../../mercury/src/inventory.ts).
The Python [boundary](../../daodan/core/mercury.py) accepts sites from the current inventory and computes
reachability on the recorded graph. The existing security inventory consumes these facts.
Preserve the serialized source identifier `stack-analyser` for existing maps.

The [catalog maintainer](../../.claude/agents/stack-catalog.md) reviews the [upstream sources](../../mercury/upstream/README.md)
together. Track changes to filenames separately from changes to reader logic. Only reviewed metadata,
independently maintained selectors and tested parsers enter the recognizer. Installing a dependency of the
analysed project remains outside the static scan.

## Alternatives considered

- Counting every manager match as supported extraction gives credit without a package or a selection.
- Executing another scanner on every project repeats the file walk and makes evidence harder to attribute.

## Consequences

The [Kiri helpers](../../daodan/core/premap/mercury_readers.py) take their parsers from the verified Mercury archive.
Renovate is a reference for names, categories and manager sources. Daodan does not ship, install or run it. The
OSV-Scalibr that the review watches is the one that Mercury compiles, and the comparison refuses any other. The
baseline holds one digest for the sources of each Renovate manager and for each OSV-Scalibr folder that Mercury
reviews or links, shared packages included. Tests, code that a Renovate manager takes from outside its folder and the
other linked Go modules still need a review by hand.

## Evidence

- [Independent lockfile comparison](../../benchmarks/dependency-check/lockfiles/README.md)
- [Version support](../upstream-gaps.md#mercury)
- [Inventory and reader regression cases](../../tests/test_mercury.py)
- [What the comparison reports and leaves out](../../tests/test_mercury_upstream.py)

## Related

[Recognize the stack from the inventory](2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)
