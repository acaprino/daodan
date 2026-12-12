# Pick syntax nodes by type with a tree-sitter query

- **Status:** Accepted
- **Date:** 2026-12-04

## Context

About ten walks of a syntax tree only picked the nodes of some types, with Daodan's walk `_treesitter.descendants`.
tree-sitter's own tool for that is the query, which Daodan already used for entry points. The decision rule was
written before the measurement: the query replaces the walk for a pick only if, on every corpus, it returns the same
nodes and takes at most 1.1 times the walk's time.

The measurement of 4 December 2026 ran 13 picks on six public projects (redis, fmt, okhttp, tokio, vite, react; up to
400 files each). The query returned the same nodes in every case, in 0.08 to 0.262 of the walk's time. A query does
not return its captures in document order: sorted by position it matched the walk's order except for nodes that span
the very same bytes (a node and its only child).

## Decision

- A pick of nodes by type uses `nodes_of_types(language, root, types)` in `daodan/core/languages/_treesitter.py`: a
  tree-sitter query, compiled once and cached, whose nodes come sorted by position (by start, the longer first). A
  type the grammar lacks is left out.
- Its callers: `dynamic/callgrind.py`, `indexers/clang.py`, `indexers/kotlin.py`, `indexers/rust.py`,
  `languages/semantic.py`, `entries.py` and `premap/command_nodes.py`.
- `descendants` stays for a pick whose types can nest with the same span and that needs a parent before its child,
  for walks that do more than pick a type, and for `languages/comments.py`, which has the tree but not the grammar's
  name.

## Alternatives considered

- Keep the walk for every pick: rejected by the rule; the query is the official tool and met both conditions.

## Consequences

- The gain is small (about 0.2 to 0.7 seconds per walk on 400 files, far less than reading and indexing them), and
  on a tree whose nodes Python has already read the walk costs only about twice the query. The point is the official
  tool in its place.
- Walks that went right to left now go by position: the same results, in file order.

## Evidence

- [`benchmarks/tree-walk`](../../benchmarks/tree-walk/README.md)
- [Syntax tree walks](../architecture/README.md#syntax-tree-walks)

## Related

- [Read source code with tree-sitter; keep SQL and PL/SQL on declared regex readers](2026-11-27-read-source-code-with-tree-sitter-except-sql-and-pl-sql.md)
- [Give each graph algorithm one named implementation](2026-12-11-give-each-graph-algorithm-one-named-implementation.md)
