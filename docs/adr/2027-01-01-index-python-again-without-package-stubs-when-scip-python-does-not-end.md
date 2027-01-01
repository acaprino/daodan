# Index Python again without package stubs when scip-python does not end

- **Status:** Accepted
- **Date:** 2027-01-01

## Context

scip-python 0.6.8 is the latest release and carries a Pyright older than 1.1.317. Some recursive generic types take
that Pyright an endless time, or overflow its stack. numpy 2.6.0, published on 28 December 2026, is such a case: one
`np.mean(x)` is enough. A project that leaves numpy open gets that version. Three of the four projects that
`evidence30` cut at 2400 seconds were there, in up to three Python projects each.

scipy 1.18.1 overflows the stack with any numpy, on `scipy.signal.get_window` for instance: scip-python ends with an
error.

scip-python has no option to skip a file or to bound a type check, and the file it leaves when it stops is cut. Daodan's
limit stopped it after 50 minutes, and Python had no index at all.

**Example.** The shop's `stats.py` calls `np.mean(prices)`. Before, its Python step took 50 minutes and gave nothing,
and the calls between the shop's own files were lost with it.

## Decision

- scip-python prints where it is between two files. A run that prints nothing for 180 seconds is inside one file's
  types, and it is stopped. The longest silence measured on a run that ends is 33 seconds.
- After such a stop, or after an error of scip-python's own, it runs once more in the same container with the `.pyi`
  files of the installed packages moved away. Pyright then reads the packages' sources.
- The result is `partial`, with the gap `library_types_unread`. It never enters the cache of complete indexes.
- A kill by the memory limit is not repeated, and neither is an error where no package has a stub.
- The rule names no package and no version.

## Alternatives considered

- A longer limit: the computation does not end.
- No installed packages in the second run: every call into a library loses its name.
- An older numpy: the index would describe a version the project does not get.
- A version rule for numpy 2.6 that skips the first run: some projects with that numpy end well, and would lose names.
- The repair of Pyright 1.1.317 inside scip-python, applied by Daodan: the owner's rule of 10 December 2026 keeps
  patches of a tool out of this repository
  ([scip-dotnet](2026-12-10-build-scip-dotnet-from-the-owners-fork-at-a-pinned-commit.md)). The owner chose a fork
  the same day ([decision](2027-01-01-install-scip-python-from-the-owners-fork.md)). It does not replace the second
  run: with that repair numpy 2.6.0 ends, and scipy 1.18.1 on it still overflows.

## Consequences

- A project whose types have no end waits three minutes for each of its Python projects, at every analysis. Since the
  fork, no measured one does: what is left ends with an error at once.
- A value whose type only a stub states has no name in that index, and the gap says so.
- The second run reads the packages' sources, which takes more memory: sympy's 1,532 files took 6.6 GB, and with 5 GB
  they had no index.
- A file that is slow for another reason, for more than three minutes, loses the stubs too. None was seen.

## Evidence

- [`benchmarks/scip-indexing`](../../benchmarks/scip-indexing/README.md)
- `tests/test_codebase_map_indexers_ts_py.py`

## Related

- [Install scip-python from the owner's fork](2027-01-01-install-scip-python-from-the-owners-fork.md)
- [Read an index only when its own indexer ended, and keep every one that did](2027-01-01-read-an-index-only-when-its-own-indexer-ended.md)
- [Give each analyzer one time limit, shared by its units](2027-01-01-give-each-analyzer-one-time-limit-shared-by-its-units.md)
- [Install Python environments with pinned uv, and never run pip](2026-11-28-install-python-environments-with-pinned-uv-and-never-run-pip.md)
