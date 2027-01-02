# Graph algorithms and syntax tree walks

[← The map model](../concepts/map-model.md) · [L3 · Understand the graph](../README.md#shared-services) · [Views and project file →](services/views-and-project-file.md)

This page lists every traversal and metric Daodan computes on a graph, and every walk over a syntax tree: the one
shared implementation of each, who uses it, and the variants that stay beside their data with the reason. The rule
is in [Give each graph algorithm one named
implementation](../adr/2026-12-11-give-each-graph-algorithm-one-named-implementation.md)
and [Pick syntax nodes by type with a tree-sitter
query](../adr/2026-12-04-pick-syntax-nodes-by-type-with-a-tree-sitter-query.md).
Module paths are relative to `daodan/core/` unless they start with `daodan/`.

## Graph algorithms

Every traversal and metric of a graph is a classic algorithm, named here and beside its code. The algorithms that
several modules need live once in [`daodan/core/graph_algorithms.py`](../../daodan/core/graph_algorithms.py), on
[NetworkX](https://networkx.org/) (BSD-3-Clause, pure Python, no dependency of its own); that file also says which
ready libraries were evaluated. Only the fusion in the last row uses embeddings.

### One implementation, in `graph_algorithms.py`

| Algorithm | Function | Used by | Reference |
|---|---|---|---|
| Graph search (reachability) | `reachable` (on `nx.generic_bfs_edges`) | `system_brief._groups` (what an entry point reaches), `flows.py` (everything the entry handlers reach), `system_map.py` (`_reachable`, `_dependencies`, `inside` cycle/ancestor checks in `_check_nodes`, `record` and `_above`), `app_view._joined`, `languages/cfamily.py` (files above an include), `languages/rust.py` (functions startup reaches), `resolution.included_definition` (the files a C or C++ file includes), `technologies._resolved_libraries` (the packages a workspace member needs), `premap/make.py` (what a target needs, through the steps that are not units), `premap/requirements.py` (the files the requirements files include, to the last; those that the files a command installs take in its run), `indexers/css.py` (the components above a Vue component; the sheets and scripts a page loads), `delegated_tasks/module_graph.py` (the files an entry reaches inside its module; the variables a command node's open names refer to) | Cormen et al., *Introduction to Algorithms* |
| Breadth-first search (BFS), with depth, parent and optional depth limit or goal | `breadth_first_search` (`nx.generic_bfs_edges`, with a virtual root for multiple starts) | `system_levels._witness` (constrained paths to an endpoint), `dependency_graph.bfs_importers` (files that import a changed file), `source_reader.py` (symbols within `hops` resolved calls), `flow_paths._write_coverage` (the writes below an uncertain call, each with the reason of the call that stopped it), `premap/cmake._preset_field` (the first preset along `inherits` that sets a field), `premap/compose.py` (the image services a service depends on, in order; the shell scripts a CI script runs, each once, three levels deep; the Make targets a `make` command reaches in `_made`), `premap/requirements.py` (an included requirements file goes with the first file that includes it), `premap/task_commands.py` (the first file along a command file's imports that declares a name), `indexers/css.py` (the Sass and Less files one compilation shares, in order), `delegated_tasks/module_graph.subgraph` (the command nodes that run a unit's nodes, two steps up) | Moore 1959 |
| Strongly connected components, Tarjan | `strongly_connected_components` (`nx.strongly_connected_components`, nodes and edges added in sorted order) | `dependency_graph.pagerank_and_cycles` (import cycles), `semantic_store._tarjan_scc` (recursion groups among impacted symbols), `flow_paths._PathGraph` (call-graph components of a path), `code_graph.dependency_digests` (one digest per import cycle, after everything it imports), `app_view._lift_system_nodes` (system nodes lifted component by component, no iteration cap) | Tarjan 1972 |
| Topological sort by in-degree, ties broken by a key | `lexicographical_topological_sort` (`nx.lexicographical_topological_sort`) | `semantic_store._component_order` (components of impacted symbols, callees before callers, ties by symbol name) | Kahn 1962 |
| Transitive closure over the condensation, forward or backward | `_closure` (`nx.condensation`, `nx.topological_sort`; NetworkX counts one node's `descendants` at a time), through `closure` (each node's seed united with those of what it reaches, or of what reaches it; `reach_counts` is the `closure` of one bit per node, how many nodes each node reaches) and `condensation_reachability` (the visible ends across a condensed hidden subgraph, as sets) | `delegated_tasks/module_graph.collect` (how many files of its module each import root reaches, all roots in one pass), `app_view._junctions` (fan-in and fan-out of a hidden connector across any number of hidden layers), `flow_paths._PathGraph` (the entries that reach each component of the call graph, as bits, and the components that reach an effect) | Purdom 1970; Tarjan 1972; Kahn 1962 |
| Vertex-disjoint paths using dominators and split-vertex flow | `disjoint_paths_checker` (`nx.immediate_dominators`, `nx.node_disjoint_paths`), `disjoint_step_paths` for one query | `system_levels._witness` (reuses the dominator trees for steps leading to the same result) | Cooper, Harvey & Kennedy 2006, Menger 1927 |
| Least cost from several starts; with costs 0 and 1, the totals of a 0-1 BFS | `least_cost` (`nx.multi_source_dijkstra_path_length`) | `flows.investigate` (the uncertain steps before each link of an investigation, cheapest first within the edge budget) | Dijkstra 1959 |
| PageRank and Personalized PageRank, power iteration | `pagerank` (kept on `math.fsum`: `nx.pagerank` needs SciPy and raises when the iterations run out) | `dependency_graph.pagerank_and_cycles` (damping 0.85 by default): reading order of files on import edges; a reading aid, never proof of runtime behavior | Brin & Page 1998 |

### Kept beside their data, with the reason

| Algorithm | Where | Why it is not the shared function | Reference |
|---|---|---|---|
| PageRank, and strongly connected components by Kosaraju-Sharir | `store_graph_metrics.build_pagerank_and_cycles` | Runs on SQLite tables so that memory stays bounded on a graph of any size; a test checks it gives the same ranks as `graph_algorithms.pagerank` | Brin & Page 1998; Sharir 1981 |
| BFS with per-edge pruning and an edge budget | `flows._bfs_trace`, `flow_paths._bfs_steps` | Each edge is judged on its own: an uncertain edge is a barrier, a store read or write is an effect, a gap ends the path | BFS; source-to-sink reachability as in Reps, Horwitz & Sagiv 1995 |
| BFS over installed package edges | `premap/npm_installed.cjs` | npm’s bundled `treeverse.breadth` visits live Arborist nodes inside Kiri. This keeps workspace ownership, links and aliases at the point where npm resolves them. | Moore 1959 |
| BFS on SQLite tables, one level or one row of the queue per pass | `store_graph.py` (callers and callees within `hops`; transitive importers, each with the import it was reached through), `store_consumers.py` (the files that import one file) | The closure stays on disk, so memory stays bounded on a graph of any size | Moore 1959 |
| BFS that carries a label along each path | `indexers/css.py` (CSS Modules: a class and the chain of `composes` it was reached through) | The answer is the label of each path, not the set of nodes | Moore 1959 |
| BFS over reversed call edges (change impact analysis) | `semantic_store.build_stale_callers` (edit and validation queues) | Each caller is classified while it is reached (contract changed, body only, stopped) | Bohner & Arnold 1996 |
| Best-first search | `scope_planner.py` (priority-sorted frontier) | The frontier is a checkpoint saved between calls, with budgets | Pearl 1984 |
| Graph search that a node can refuse | `context_packet.py` (`close`: an id without a row ends it, within the evaluation cap; `closable`: the same search from one id, outside the cap), `code_graph.py` (the implementers of a class: one that is not a single callable class ends it) | The search answers no as soon as one node fails; `close` also counts its visits against a cap | Cormen et al. |
| Product graph BFS and bounded conflict-based search | [`system_levels._contract`](services/hidden-node-projection.md#mechanics) (including `_lift_state_chain` layered state lifting in `_witness`) | Uses shared reachability, Tarjan, BFS and `disjoint_paths_checker`. Daodan tracks grade, conflict, profile and compatible representations while sharing prefixes. NetworkX and rustworkx `all_simple_paths` enumerate every path. An unresolved search for a witness records a gap after `WITNESS_BUDGET` expansions. | [Decision](../adr/2026-12-13-project-simple-paths-by-hidden-component.md) · [Tarjan and Zwick, Martens et al., Sharon et al.](../research/graph-construction-literature.md#projecting-edges-through-hidden-nodes) |
| Topological sort | `flow_paths.py` (the order of the condensation of the call graph), `container.start_services` (Compose dependencies first, reporting services blocked by cycles) | Both use the standard library (`graphlib.TopologicalSorter`) | Kahn 1962 |
| Iterative depth-first search with scoped memoization | `code_graph.Traversal.ends` | Each SCIP frame combines ordered alias and implementation results. Answers that depend on a cycle are valid only while the matching ancestor is active. | Cormen et al. |
| Depth-first walk, pre-order, of an accessibility tree | `dynamic/window_reader.py` | It runs in the container under the system interpreter, where Daodan's modules are not, on a tree it asks of the accessibility bus one node at a time, within a cap of nodes | Cormen et al. |
| Depth-first walk, pre-order, of a Tk widget tree, with subtrees the visitor refuses | `dynamic/window_tk.py` | It runs in the container under the system interpreter, where Daodan's modules are not, on a tree it asks of the Tk application one widget at a time (`winfo children`), within a cap of nodes; a clone menu is not entered | Cormen et al. |
| BM25 | `retrieval.py` | Already SQLite FTS5 | Robertson & Zaragoza 2009 |
| Reciprocal Rank Fusion, k = 60, weights 0.75 / 0.25 | `retrieval.py` | One use: merges the embedding rank (EmbeddingGemma2, `embedding_worker.py`) with the BM25 rank | Cormack, Clarke & Büttcher 2009 |

## Syntax tree walks

A source file read by tree-sitter is a tree, with no cycles: a walk only has to go down. There is one walk,
`descendants` in [`daodan/core/languages/_treesitter.py`](../../daodan/core/languages/_treesitter.py): depth-first,
pre-order (a parent before its children), in document order or right to left, over all children or only the named
ones, and not going below a node the caller names (a comment, a nested function).

| Kind of walk | Used by |
|---|---|
| Every node, or every named node, with a test on each | `indexers/csharp.py`, `indexers/typescript.py`, `languages/semantic.py` (three places), `entries.py` (two places), `http_wrappers.py` |
| Stop at a kind of node | `languages/markup.py` (an element), `languages/comments.py` and `languages/reading.py` (a comment), `languages/stylesheet.py` (`_extract_ts_span`, a comment) |
| Do not enter a nested function | `entries._returns_jsx`, `flows._object_keys` (the returns of a function are not those of a function inside it) |

Where a walk only picks the nodes of some types, tree-sitter's own query does it: `nodes_of_types` in
`languages/_treesitter.py`, measured in [`benchmarks/tree-walk/`](../../benchmarks/tree-walk/README.md) (the same
nodes, in about a quarter of the time or less). It gives the nodes by position, a node before those inside it. It is
used by `dynamic/callgrind.py` (calls and callables), `dynamic/rust.py` (test functions), `indexers/clang.py`
(lambdas), `indexers/css.py` and `review_diff.py` (export statements), `indexers/go.py` (import specs),
`indexers/kotlin.py` (implicit operators), `indexers/rust.py` (`mod` items), `languages/javascript.py` (call
expressions), `languages/semantic.py` (macro definitions), `entries.py` (functions), `premap/shell.py` (shell
commands), `preparation/python.py` (calls) and `manifest_syntax.py`, through which the readers of manifests and command
files pick their nodes (`premap/command_nodes.py`: the rules, recipes, assignments and section names).

Left as they are, with the reason:

- `languages/_treesitter.py` (`check_syntax_errors`, the fallback of `_ast_call_nodes`),
  `languages/semantic.py` (the error lines) and `daodan/formats/rules/header.py` (`_errors`; `daodan.formats` imports
  nothing from `daodan.core`) follow only the children flagged with an error, or accept stand-in nodes without a
  `children` list.
- `daodan/formats/rules/header.py` (`_cpp_declared`) walks with a `TreeCursor` to skip `#if`/`#ifdef` blocks guarded by
  `__cplusplus` and stop at the first C++-only declaration (`daodan.formats` imports nothing from `daodan.core`).
- `languages/markup.py` (`form_submissions`) carries the enclosing `<form method>` down an explicit stack while
  skipping `<style>` and `<script>` elements.
- `languages/stylesheet.py` (`_parse_with_tree_sitter`) pairs block entry and exit (`visit`/`close` tags) on an
  explicit stack to build nested rule nodes and record line spans.
- `comment_rewriter.py` and `flows._selector` prune by a line range or by a condition on each node that the walk
  cannot name once.
- `languages/python.py` and `semantic_store._slice_names` walk Python's own `ast` and must not enter a nested
  function, class or lambda; `ast.walk` of the standard library has no such stop.
- A stack that pairs an opening with its closing (`{` with `}`, `#if` with `#endif`) in the stylesheet and C readers
  is not a walk.
- `languages/comments.py` picks comments by type but is given the tree and not the grammar's name, which a query needs.
- A recursive descent that carries state down the path is the reader itself, not a walk that picks nodes: the
  enclosing scope in `languages/semantic.py` (`walk`), a name prefix in the language readers (`cfamily.py`,
  `csharp.py`, `java.py`, `javascript.py`, `rust.py`), the nesting of rules in `indexers/css.py`.
- Other trees are not syntax trees and are walked beside their data: PyYAML nodes (`premap/compose.py`,
  `premap/command_nodes.py`), the component tree of stack-analyser (`stack_recognition.py`,
  `daodan/ui/__init__.py`), folders (`stack_recognition.py`, `tree_scope.py`), the tree of observed calls
  (`observed_entries.py`).
