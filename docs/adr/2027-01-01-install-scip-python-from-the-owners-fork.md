# Install scip-python from the owner's fork

- **Status:** Accepted
- **Date:** 2027-01-01

## Context

scip-python 0.6.8, the official Python indexer, carries a Pyright older than 1.1.317. Comparing numpy's array with a
recursive protocol never ends there with numpy 2.6.0, and overflows the stack with scipy 1.18.1. Daodan then
[reads the project again without the packages' type stubs](2027-01-01-index-python-again-without-package-stubs-when-scip-python-does-not-end.md):
Python is `partial`, waits three minutes at every analysis and loses part of numpy's names.

Pyright repaired it in 1.1.317 by remembering whether a class fits a protocol. A third party proposes the same change to
scip-python (PR [#260](https://github.com/sourcegraph/scip-python/pull/260), open), and no release has it. The owner's
rule of 10 December 2026 keeps patches of a tool out of this repository.

**Example.** The shop's `stats.py` calls `np.mean(prices)` and leaves numpy's version open, so it gets 2.6.0. The
published scip-python never ends that file. The fork's ends it in seconds, at the first run.

## Decision

- Daodan installs the package of the owner's fork, `acaprino/scip-python`: branch `daodan-0.6.8`, the commit of release
  0.6.8 plus the commit of PR #260. It is pinned by commit and SHA-256 (`COMMIT` and `PACKAGE` in
  `daodan/core/indexers/python.py`), and the index states `0.6.8+daodan.<commit>` (`VERSION`).
- The fork's own workflow, `daodan-package`, builds the package, runs scip-python's snapshot tests and checks that a
  program on numpy 2.6.0 ends with it and not with the published one. Only then does it publish the release Daodan
  downloads. A published package is never replaced: a new commit takes a new number.
- The host downloads the package once and checks it. npm installs it in the container without scripts, as before.
- The second run without stubs stays, for what still does not end.

## Alternatives considered

- The published release alone: rejected, each project on numpy 2.6.0 stays `partial`.
- The fork's source built in the container, as scip-dotnet's is: each analysis would install the build tools of the
  whole Pyright repository.
- The package kept in this repository: a binary file of several megabytes, and its history with it.
- A newer Pyright inside scip-python: a much larger change to a tool that uses Pyright's internal code.

## Consequences

- The three projects of `evidence30` that numpy 2.6.0 had stopped are read at the first run. Their step 5 went from 669,
  656 and 635 s to 141, 512 and 376 s. Their Python stays `partial` for packages without a wheel.
- scipy 1.18.1 with numpy 2.5.5 ends too. With numpy 2.6.0 it still overflows, and gets the second run.
- Indexes made by the published release are made again once, because the version they state changed.
- When a release contains the change, Daodan returns to it and the fork's branch is deleted
  ([register](../upstream-gaps.md#register-of-forks-and-gaps)).

## Evidence

- [`benchmarks/scip-indexing`](../../benchmarks/scip-indexing/README.md#python-the-types-that-never-end)
- The fork's [workflow](https://github.com/acaprino/scip-python/blob/daodan-0.6.8/.github/workflows/daodan-package.yml)

## Related

- [Build scip-dotnet from the owner's fork at a pinned commit](2026-12-10-build-scip-dotnet-from-the-owners-fork-at-a-pinned-commit.md)
- [Index Python again without package stubs when scip-python does not end](2027-01-01-index-python-again-without-package-stubs-when-scip-python-does-not-end.md)
