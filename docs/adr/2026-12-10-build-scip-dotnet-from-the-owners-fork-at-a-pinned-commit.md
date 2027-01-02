# Build scip-dotnet from the owner's fork at a pinned commit

- **Status:** Accepted
- **Date:** 2026-12-10

## Context

scip-dotnet 0.2.16, the official C# indexer, writes an occurrence only for plain identifier names and reads only the
symbol Roslyn binds. Two kinds of name get none: names with type arguments (`new List<Order>()`,
`AddSingleton<A, B>()`) and method groups converted to `System.Delegate` (`app.MapGet("/items", GetItems)`), where
Roslyn gives the method only as the single candidate. On eShop the correction raises resolved C# references from 84.7%
to 92.1%. The release also gives a reduced extension call and a constructed generic call the symbol of the first
overload, whichever one the compiler binds. Upstream, PR #138 (a third party's) covers the names with type arguments and
the overloads, and PR #140 (the owner's) the method groups; both are open.
Since 2026-11-16 Daodan had applied the correction as a patch kept in its own repository. The owner's rule of
2026-12-10 forbids that: a patch rests on code that changes under it.

## Decision

- Daodan builds scip-dotnet in its container from the source of the owner's fork, branch `daodan-0.2.16` of
  `acaprino/scip-dotnet`: the 0.2.16 release plus the commits of the corrections, pinned by commit and SHA-256
  (`VERSION`, `COMMIT`, `SOURCE` in `daodan/core/indexers/csharp.py`). The index states
  `0.2.16+daodan.<commit>` (`BUILD`).
- No patch file lives in Daodan, and its reader does not work around what the fork corrects: an overload's number is
  taken as the index writes it.
- A commit Daodan has pinned stays in the branch's history: a correction is a new commit, never a rewritten one.
- The fork has rows in the register of upstream defects (`docs/upstream-gaps.md`), and the correction is proposed
  upstream from the fork's branch.

## Alternatives considered

- The official release as is: rejected; it loses 7.4 points of resolved C# references on eShop.
- A local patch applied at build time: removed by the owner's rule of 2026-12-10.

## Consequences

- When a release contains PR #138 and PR #140, Daodan returns to it and the fork branch is deleted; if a release holds
  only one, the fork restarts from that release with the other alone.
- The fork's own tests build it and compare its snapshots. Its build in Daodan's container has no run of its own.

## Evidence

- [`docs/upstream-gaps.md`](../upstream-gaps.md#scip-dotnet), «scip-dotnet: names with type arguments and method
  groups»: Roslyn 5.3.0, eShop at commit `913acea`, measured on Modal.
- [`tests/test_codebase_map_indexers_csharp.py`](../../tests/test_codebase_map_indexers_csharp.py)

## Related

- [Recognize the stack from the inventory with Daodan's internal package](2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)
- [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)
