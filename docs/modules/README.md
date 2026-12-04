# Daodan analysis modules: technical index

> Step-by-step walkthrough: [How Daodan Works](../how-daodan-works.md).  
> Normative architecture contract: [`docs/specs/architettura.md`](../specs/architettura.md).  
> Machine-generated adapter & version tree: [`docs/pipeline/`](../pipeline/index.html) · Interactive simulator: [`docs/daodan-pipeline-explainer.html`](../daodan-pipeline-explainer.html).

Daodan splits codebase analysis across separate modules. Each module owns one question, declares explicit inputs, outputs, and failure policies, and never duplicates work owned by an upstream module.

## Pipeline step modules (Steps 1 → 8)

| # | Step ID | Module spec | Key code location | Runs project code | Packaging status |
|---|---|---|---|---|---|
| 1 | `list_files` | [01 · File Inventory](01-file-inventory.md) | `daodan/core/file_inventory.py`, `tree_scope.py`, `source_files.py` + [`daodan/formats/`](../../daodan/formats/README.md) | No (host) | Standalone format engine (`daodan.formats`); walk in `daodan/core/` |
| 2 | `read_code` | [02 · Code Reader](02-code-reader.md) | `daodan/core/snapshot.py`, `daodan/core/languages/`, `resolution.py`, `snapshot_store.py`, `semantic_store.py`, `retrieval.py` | No (host) | In `daodan/core/` |
| 3 | `recognize_stack` | [03 · Stack Recognition](03-stack-recognition.md) | `daodan/core/stack_recognition.py`, `stack_analyser.py` (fork `acaprino/stack-analyzer-daodan`), `registry_hosts.py`, `service_registry.py` | No (host, pinned Node) | External pinned fork + adapter in `daodan/core/` |
| 4 | `find_modules` | [04 · Module Discovery](04-module-discovery.md) | `daodan/core/premap/`, `modules.py`, `build_units.py`, `technologies.py` | Container (build tools) | Package in `daodan/core/` |
| 5 | `find_entry_points` | [05 · Entry Points](05-entry-points.md) | `daodan/core/entry_points/`, `binder.py`, `entries.py` | Container (framework tools + Noir) | Package in `daodan/core/` |
| 6 | `link_calls` | [06 · Call Resolution](06-call-resolution.md) | `daodan/core/indexers/`, `engine_pass.py`, `resolve_edges.py`, `code_graph.py`, `edge_store.py`, `edge_view.py` | Container (SCIP indexers) | Package in `daodan/core/` |
| 7 | `run_and_observe` | [07 · Dynamic Observation](07-dynamic-observation.md) | `daodan/core/dynamic/`, `commands.py`, `observed_entries.py` | Container (opt-in) | Package in `daodan/core/` |
| 8 | `assemble_graph` | [08 · Graph Assembly](08-graph-assembly.md) | `daodan/core/pipeline/__init__.py` (`AssembleGraph`), `modules.py`, `flows.py`, `http_wrappers.py`, `node_model.py`, `visual.py`, `project_file.py` | No (host) | In `daodan/core/` |

## Cross-cutting and standalone modules

| Module | Spec | Key code location | Packaging status |
|---|---|---|---|
| Format registry & language disambiguation | [`daodan/formats/README.md`](../../daodan/formats/README.md) | `daodan/formats/` (`register.py`, `catalog.py`, `detection.py`, `rules/`, `data/`) | Standalone (zero imports from `daodan.core`) |
| Dynamic planner, router & orchestrator | [Dynamic Planner & Router](dynamic-planner.md) | `daodan/core/pipeline/`, `daodan/core/router.py`, `daodan/core/pipeline_tree.py` | In `daodan/core/` |
| Outbound egress firewall proxy | [`docs/specs/egress-proxy.md`](../specs/egress-proxy.md) | `daodan/core/egress_proxy.py` | Standalone (zero dependencies, zero regex, zero default whitelist) |
| Container isolation, preparation & secret masking | [Container & Egress](container-and-egress.md) | `daodan/core/container.py`, `container_runner.py`, `preparation.py`, `docker_build.py`, `egress.py`, `secret_mask.py` | In `daodan/core/` |

## Graph algorithms

Every traversal and metric of the graph is a classic algorithm, named here and beside its code. The algorithms that several modules need live once in [`daodan/core/graph_algorithms.py`](../../daodan/core/graph_algorithms.py), on the standard library; that file also says which ready libraries were evaluated. Only the fusion in the last row uses embeddings.

### One implementation, in `graph_algorithms.py`

| Algorithm | Function | Used by | Reference |
|---|---|---|---|
| Graph search (reachability) | `reachable` | `system_brief._groups` (what an entry point reaches), `flows.py` (everything the entry handlers reach), `system_map.py` (`_reachable`, `_dependencies`), `app_view._joined`, `languages/cfamily.py` (files above an include), `languages/rust.py` (functions startup reaches), `resolution.included_definition` (the files a C or C++ file includes), `technologies._resolved_libraries` (the packages a workspace member needs), `premap/make.py` (what a target needs, through the steps that are not units), `indexers/css.py` (the components above a Vue component; the sheets and scripts a page loads) | Cormen et al., *Introduction to Algorithms* |
| Breadth-first search (BFS), multi-source, with depth, parent and an optional depth limit | `breadth_first_search` | `dependency_graph.bfs_importers` (files that import a changed file), `source_reader.py` (symbols within `hops` resolved calls), `flow_paths._write_coverage` (the writes below an uncertain call, each with the reason of the call that stopped it), `premap/cmake._preset_field` (the first preset along `inherits` that sets a field), `premap/compose.py` (the image services a service depends on, in order), `premap/requirements.py` (an included requirements file goes with the first file that includes it), `indexers/css.py` (the Sass and Less files one compilation shares, in order) | Moore 1959 |
| Strongly connected components, Tarjan | `strongly_connected_components` | `dependency_graph.pagerank_and_cycles` (import cycles), `semantic_store._tarjan_scc` (recursion groups among impacted symbols, and in flow paths), `code_graph.dependency_digests` (one digest per import cycle, after everything it imports) | Tarjan 1972 |
| PageRank and Personalized PageRank, power iteration, damping 0.85 | `pagerank` | `dependency_graph.pagerank_and_cycles`: reading order of files on import edges; a reading aid, never proof of runtime behavior | Brin & Page 1998 |

### Kept beside their data, with the reason

| Algorithm | Where | Why it is not the shared function | Reference |
|---|---|---|---|
| PageRank, and strongly connected components by Kosaraju-Sharir | `store_graph_metrics.build_pagerank_and_cycles` | Runs on SQLite tables so that memory stays bounded on a graph of any size; a test checks it gives the same ranks as `graph_algorithms.pagerank` | Brin & Page 1998; Sharir 1981 |
| BFS with per-edge pruning and an edge budget | `flows._bfs_trace`, `flow_paths._bfs_steps` | Each edge is judged on its own: an uncertain edge is a barrier, a store read or write is an effect, a gap ends the path | BFS; source-to-sink reachability as in Reps, Horwitz & Sagiv 1995 |
| BFS on SQLite tables, one level or one row of the queue per pass | `store_graph.py` (callers and callees within `hops`; transitive importers, each with the import it was reached through), `store_consumers.py` (the files that import one file) | The closure stays on disk, so memory stays bounded on a graph of any size | Moore 1959 |
| BFS that carries a label along each path | `indexers/css.py` (CSS Modules: a class and the chain of `composes` it was reached through) | The answer is the label of each path, not the set of nodes | Moore 1959 |
| BFS over reversed call edges (change impact analysis) | `semantic_store.build_stale_callers` (edit and validation queues) | Each caller is classified while it is reached (contract changed, body only, stopped) | Bohner & Arnold 1996 |
| Best-first search | `scope_planner.py` (priority-sorted frontier) | The frontier is a checkpoint saved between calls, with budgets | Pearl 1984 |
| Graph search that a node can refuse | `context_packet.py` (`close`, `closable`: an id without a row ends it, within the evaluation cap), `code_graph.py` (the implementers of a class: one that is not a single callable class ends it) | The search answers no as soon as one node fails, and counts its visits against a cap | Cormen et al. |
| Depth-first enumeration of simple paths, with a path budget | `system_levels.py` | It lists paths, not nodes | Cormen et al. |
| Depth-first post-order | `container.py` (the start order of Compose services, dependencies first) | It must accept a cycle, which `graphlib.TopologicalSorter` refuses | Tarjan 1976 |
| Topological sort | `flow_paths.py` | Already the standard library (`graphlib.TopologicalSorter`) | Kahn 1962 |
| BM25 | `retrieval.py` | Already SQLite FTS5 | Robertson & Zaragoza 2009 |
| Reciprocal Rank Fusion, k = 60, weights 0.75 / 0.25 | `retrieval.py` | One use: merges the embedding rank (EmbeddingGemma2, `embedding_worker.py`) with the BM25 rank | Cormack, Clarke & Büttcher 2009 |

## Syntax tree walks

A source file read by tree-sitter is a tree, with no cycles: a walk only has to go down. There is one walk, `descendants` in [`daodan/core/languages/_treesitter.py`](../../daodan/core/languages/_treesitter.py): depth-first, pre-order (a parent before its children), in document order or right to left, over all children or only the named ones, and not going below a node the caller names (a comment, a nested function).

| Kind of walk | Used by |
|---|---|
| Every node, with a test on each | `indexers/csharp.py`, `indexers/typescript.py`, `languages/semantic.py` (three places; the members of a TypeScript type over named children only), `entries.py` (two places), `http_wrappers.py` |
| Stop at a kind of node | `languages/markup.py` (an element), `languages/comments.py` and `languages/reading.py` (a comment) |
| Do not enter a nested function | `entries._returns_jsx`, `flows._object_keys`, `entry_points/express.py` (the returns of a function are not those of a function inside it) |

Where a walk only picks the nodes of some types, tree-sitter's own query does it: `nodes_of_types` in the same file, measured in [`benchmarks/tree-walk/`](../../benchmarks/tree-walk/README.md) (the same nodes, in a quarter of the time or less). It gives the nodes by position, a node before those inside it. It is used by `dynamic/callgrind.py` (calls and callables), `indexers/clang.py` (lambdas), `indexers/kotlin.py` (implicit operators), `indexers/rust.py` (`mod` items), `languages/semantic.py` (macro definitions) and `entries.py` (functions).

Left as they are, with the reason:

- `languages/_treesitter.py` (`check_syntax_errors`, `mask_comments`, the fallback of `_ast_call_nodes`), `languages/semantic.py` (the error lines) and `daodan/formats/rules/header.py` (`_errors`; `daodan.formats` imports nothing from `daodan.core`) follow only the children flagged with an error, or accept stand-in nodes without a `children` list.
- `comment_rewriter.py` and `flows._selector` prune by a line range or by a condition on each node that the walk cannot name once.
- `languages/python.py` and `semantic_store._slice_names` walk Python's own `ast` and must not enter a nested function, class or lambda; `ast.walk` of the standard library has no such stop.
- A stack that pairs an opening with its closing (`{` with `}`, `#if` with `#endif`) in the stylesheet and C readers is not a walk.
- `languages/comments.py` picks comments by type but is given the tree and not the grammar's name, which a query needs.
- A recursive descent that carries state down the path is the reader itself, not a walk that picks nodes: the enclosing scope in `languages/semantic.py` (`walk`), a name prefix in the language readers (`cfamily.py`, `csharp.py`, `java.py`, `javascript.py`, `rust.py`), the nesting of rules in `indexers/css.py`, a route prefix in `entry_points/` (`express.py`, `django_routes.py`, `fastapi_routes.py`).
- Other trees are not syntax trees and are walked beside their data: PyYAML nodes (`premap/compose.py`, `registry_hosts.py`), the component tree of stack-analyser (`stack_recognition.py`, `daodan/ui/__init__.py`), folders (`stack_recognition.py`, `tree_scope.py`), the tree of observed calls (`observed_entries.py`).

## Module collaboration flow

```mermaid
flowchart TD
  F["daodan.formats<br>(standalone)"] --> M1["01 · list_files"]
  M1 --> M2["02 · read_code"]
  M1 --> M3["03 · recognize_stack<br>(stack-analyser fork)"]
  M2 --> PL["Dynamic Planner<br>(pipeline.plan)"]
  M3 --> RT["CatalogRouter<br>(build-tools.json, READERS)"]
  RT --> M4["04 · find_modules"]
  RT --> M5["05 · find_entry_points"]
  M4 --> M5
  M2 --> M5
  PL --> M6["06 · link_calls<br>(SCIP + CSS)"]
  M4 --> M6
  PL --> M7["07 · run_and_observe<br>(opt-in)"]
  M6 --> M7
  M4 --> M7
  M5 --> M7
  M2 --> M8["08 · assemble_graph"]
  M4 --> M8
  M5 --> M8
  M6 --> M8
  M7 --> M8
  CE["Container & egress_proxy<br>(standalone firewall)"] -. "isolates execution" .-> M4
  CE -.-> M5
  CE -.-> M6
  CE -.-> M7
```
