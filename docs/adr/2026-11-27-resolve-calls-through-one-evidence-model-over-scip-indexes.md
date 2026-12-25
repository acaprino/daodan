# Resolve calls through one evidence model over SCIP indexes from the official compilers

- **Status:** Accepted
- **Date:** 2026-11-27

## Context

`link_calls` must say where each call of the snapshot lands, for nine analyzers and more languages. Each language's
compiler or type checker knows the answer, and SCIP is the index format their official indexers share. But a SCIP
reference is not a call: in `f(g)` only `f` is called, while the index records an occurrence for both. The
syntax-only resolution of `read_code` is cheaper but weaker ([Resolve references lexically only when unambiguous](2026-12-11-resolve-references-lexically-only-when-unambiguous.md)).

## Decision

- Tree-sitter finds the call sites: the references the snapshot lists (`sem_references`, from `read_code`). SCIP,
  produced in Daodan's container by each language's official indexer, is the first resolver behind a small internal
  evidence model: site, candidates, source, and a state: resolved, ambiguous or unknown.
- The model needs no new field. The site is the snapshot's reference, the candidates are the `uncertain` rows, the
  source is the `resolver` field, and the unknown state is a typed hole (`code_graph.HOLES` or the adapter's own cause),
  all in `engine-edges.sqlite` (`daodan/core/code_graph.py`, `daodan/core/edge_store.py`).
- One traversal serves every language (`code_graph.Traversal`): definitions, adapter `hops()` and implementation links,
  with cycle protection, to a project callable, an external symbol, a value, a namespace or a hole.
- Each language keeps the invariant `sites = answered + holes`; a stage that breaks it writes nothing.
- One answer per reference (`daodan/core/edge_view.py`): the edge store's rows when it has any, else the lexical
  resolver, which is the floor. Where they disagree the store wins and the difference is counted
  (`coverage.lexical_disagreements`), never hidden. An observed end answers only where neither does.
- No migration to LSIF or LSP. A dedicated compiler API enters only where SCIP shows a measured gap (Pyright's
  diagnostics for `Any` and `Unknown` holes, `KotlinAsk.kt` for cross-module overloads).

## Alternatives considered

- Treat every SCIP reference as a call: rejected; it makes false edges from arguments and reads.
- A migration to LSIF or LSP: rejected; another integration enters only where SCIP shows a measured gap.

## Consequences

- Measured on 2026-11-27: zero false edges per indexer on the audit corpus; what the index does not decide goes to
  `uncertain.reason`.
- Coverage is `complete` only with no missing or unread file, no hole and no call ending only in a value; otherwise
  `lower-bound`.
- Each analyzer reads only its own index, so calls between languages indexed apart are not joined ([Report calls between separately indexed languages as `not-joined`](2026-12-11-report-separately-indexed-language-pairs-as-not-joined.md)).
- Indexer defects stay visible as holes with their upstream cause ([Declare scip-clang's `extern "C"` gap instead of building a patched indexer](2026-11-16-declare-the-scip-clang-extern-c-gap-instead-of-building-a-patched-indexer.md), [Build scip-dotnet from the owner's fork at a pinned commit](2026-12-10-build-scip-dotnet-from-the-owners-fork-at-a-pinned-commit.md)).

## Evidence

- [Step 05 · `link_calls`](../architecture/steps/05-link-calls.md)
- [`tests/test_codebase_map_edge_view.py`](../../tests/test_codebase_map_edge_view.py) (`IndexStoreTests`: each
  reference falls in exactly one of target, candidate, hole)
- [Graph construction literature](../research/graph-construction-literature.md): no published study compares a SCIP
  index with syntax-only resolution.

## Related

- [Read source code with tree-sitter; keep SQL and PL/SQL on declared regex readers](2026-11-27-read-source-code-with-tree-sitter-except-sql-and-pl-sql.md)
- [Resolve references lexically only when unambiguous](2026-12-11-resolve-references-lexically-only-when-unambiguous.md)
- [Declare scip-clang's `extern "C"` gap instead of building a patched indexer](2026-11-16-declare-the-scip-clang-extern-c-gap-instead-of-building-a-patched-indexer.md)
- [Build scip-dotnet from the owner's fork at a pinned commit](2026-12-10-build-scip-dotnet-from-the-owners-fork-at-a-pinned-commit.md)
- [Report calls between separately indexed languages as `not-joined`](2026-12-11-report-separately-indexed-language-pairs-as-not-joined.md)
