# Report calls between separately indexed languages as `not-joined`

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

Each SCIP analyzer indexes its own language and each `link_calls` stage loads only its own index ([Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)). Some
languages call each other inside one project: Java and Kotlin in one build, Go and C through cgo, a Python C or C++
extension, Java and C or C++ through JNI. A call across such a boundary resolves, in the caller's index, to a symbol
that index does not declare, so it reads as a call to something outside the project. Joining two indexes would need a
rule matching symbols between languages, which Daodan does not have.

## Decision

- `assemble_graph` does not join indexes across languages. Where the project has both languages of a pair in
  `AssembleGraph.APART` (`java/kotlin`, `go/c`, `python/c`, `python/cpp`, `java/c`, `java/cpp`), it reports one
  `not-joined` gap per pair, saying that a project symbol of the other language can read as external.
- The gap counts as missing: the graph is `partial`, not `ready`.

## Alternatives considered

None recorded.

## Consequences

- Cross-language edges are absent, and their callees can show as external, until an official analyzer resolves the
  boundary; the person is told which pairs are affected.
- `APART` lists the pairs two analyzers index apart that call each other in one project; a new pair of that kind is
  added there.

## Evidence

- [Step 08 · `assemble_graph`](../architecture/steps/08-assemble-graph.md), `not-joined`
- [Step 06 · `link_calls`](../architecture/steps/06-link-calls.md)
- [`daodan/core/pipeline/__init__.py`](../../daodan/core/pipeline/__init__.py) (`AssembleGraph.APART`)
- [`docs/build-tools/go.md`](../build-tools/go.md) and [`docs/build-tools/maven.md`](../build-tools/maven.md), cgo and
  Java with Kotlin

## Related

- [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)
- [Declare scip-clang's `extern "C"` gap instead of building a patched indexer](2026-11-16-declare-the-scip-clang-extern-c-gap-instead-of-building-a-patched-indexer.md)
- [Build scip-dotnet from the owner's fork at a pinned commit](2026-12-10-build-scip-dotnet-from-the-owners-fork-at-a-pinned-commit.md)
