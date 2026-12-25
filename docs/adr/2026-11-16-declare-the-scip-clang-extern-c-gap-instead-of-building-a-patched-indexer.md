# Declare scip-clang's `extern "C"` gap instead of building a patched indexer

- **Status:** Accepted
- **Date:** 2026-11-16

## Context

scip-clang v0.4.1, the official C and C++ indexer Daodan runs in its container, writes no occurrence for names
declared in an `extern "C"` block: the C library's functions (`printf`, `fopen`, `strlen`, which glibc declares inside
`__BEGIN_DECLS`) and the project's own C as C++ sees it. `SymbolFormatter::getContextSymbol` does not handle
`LinkageSpecDecl` and returns nothing. On tinyxml2 that is 91 calls. The fix upstream is four lines (PR #548, for
issue #544), open and unreviewed. Building scip-clang means building LLVM 21.1.8 with Bazel: the LLVM toolchain alone
is 2.02 GB, the build takes about 20 GB of disk and 40 to 70 minutes on 8 cores.

## Decision

- Daodan runs the official scip-clang release (`VERSION` in `daodan/core/indexers/clang.py`) and builds no patched
  indexer.
- A C++ call to a name the index defines nowhere, or only in C files, is a hole with the cause `EXTERN_C`
  (`clang.py`), naming scip-clang issue #544 and its unreleased fix, never a guessed edge.
- The defect has a row in the register of upstream defects (`docs/upstream-gaps.md`). When a release contains PR
  #548, Daodan moves to it and removes `EXTERN_C` with its test.

## Alternatives considered

- A scip-clang built with the patch: rejected; the build would cost every user the time and disk above.

## Consequences

- C library calls from C++ stay holes with a stated cause.
- The owner's rule of 2026-12-10 on official tools with a defect ([upstream register](../upstream-gaps.md)) puts a fix
  in a fork released at a pinned commit; a fork release built once, rather than a build per user, has not been evaluated
  for scip-clang.

## Evidence

- [`docs/upstream-gaps.md`](../upstream-gaps.md#scip-clang), «scip-clang: names declared in `extern "C"`»: measured
  on Modal on 2026-11-16; on 2026-12-09 the PR was still open and absent from v0.4.3.
- [`tests/test_codebase_map_indexers_clang.py`](../../tests/test_codebase_map_indexers_clang.py)

## Related

- [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)
