# Resolve references lexically only when unambiguous

- **Status:** Accepted
- **Date:** 2026-12-11 (recorded; the sources state no decision date)

## Context

`read_code` runs on the host and executes nothing, so it has no compiler: it links a reference to its target from
the syntax alone, before `link_calls` brings compiler evidence (SCIP) in the container. A wrong edge misleads every
reader of the graph, while a missing one is visible and can be filled later. Two owners answer over the same facts,
`semantic_store._Resolver` on the snapshot's SQLite tables and `semantic_index.build_semantic_index` in memory, and
they must never disagree.

## Decision

- A reference is resolved only when exactly one binding exists in scope (`_Resolver.lexical`, otherwise
  `ambiguous-binding`), through a direct internal import (`_Resolver.reference`), or through one of the shared rules
  of `daodan/core/resolution.py`:
  - `instance_method`: a method of the receiver's own class or of its project base classes, where the receiver is
    the first parameter of a function declared in a class body;
  - `module_attribute`: an attribute of an imported Python module;
  - `included_definition`: a C or C++ name the file does not declare, seen through a file-scope declaration with
    external linkage in a project header it includes, and defined with external linkage in exactly one project
    file; several definitions give no target.
- No rule infers a type. An instance attribute is never resolved: it is a binding, not a symbol.
- The rules live once, in `resolution.py`; both owners supply its lookups (`ResolutionLookup`) over their own
  storage and record the resolver `builtin-lexical` (`LEXICAL_RESOLVER`).
- What stays unresolved (dynamic receivers, computed properties, type-only imports) keeps its reason for
  `link_calls`.

## Alternatives considered

None recorded.

## Consequences

- A call with no lexical caller never proves dead code; compiler evidence (`link_calls`) and runtime evidence
  (`run_and_observe`) complete the graph, and the engine's edge store overrides the lexical resolver where it has an
  answer.
- A rule added to only one owner would be a contradiction; adding a rule means adding it to `resolution.py`.

## Evidence

- [Step 02 · `read_code`](../architecture/steps/02-read-code.md)
- [`resolution.py`](../../daodan/core/resolution.py) module docstring

## Related

- [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)
