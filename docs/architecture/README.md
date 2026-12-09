# Daodan analysis architecture: technical index

> Step-by-step walkthrough: [How Daodan Works](../how-daodan-works.md).  
> Reference guide (Italian — modules, their properties and classification, entry points, flows): [`docs/concetti-e-definizioni.md`](../concetti-e-definizioni.md).  
> The `.daodan` project file format (Italian — metadata and contents, with examples): [`docs/formato-daodan.md`](../formato-daodan.md).  
> Normative architecture contract: [`docs/specs/architettura.md`](../specs/architettura.md).  
> The process as the code runs it today (Italian): [`docs/plugins/codebase-map.md`](../plugins/codebase-map.md#pipeline).  
> Machine-generated adapter & version tree: [`docs/pipeline/`](../pipeline/index.html) · Interactive simulator: [`docs/daodan-pipeline-explainer.html`](../daodan-pipeline-explainer.html) · Build tool cards: [`docs/build-tools/README.md`](../build-tools/README.md).

Daodan splits codebase analysis across eight sequential pipeline steps (`steps/`) supported by shared cross-cutting services (`services/`) and standalone packages. Each step owns one question and declares explicit inputs, outputs, and failure policies. By the contract no step duplicates work owned upstream. Where today's code does, the departure is listed in [Where the code departs from the contract](#where-the-code-departs-from-the-contract).

## Pipeline steps (`steps/`, 1 → 8)

| # | Step ID | Step spec | Key code location | Runs project code | Packaging status |
|---|---|---|---|---|---|
| 1 | `list_files` | [01 · File inventory](steps/01-list-files.md) | `daodan/core/file_inventory.py`, `tree_scope.py`, `source_files.py` + [`daodan/formats/`](../../daodan/formats/README.md) + [`daodan/secrets/`](../../daodan/secrets/README.md) | No (host) | Standalone format & secrets engines (`daodan.formats`, `daodan.secrets`); walk in `daodan/core/` |
| 2 | `read_code` | [02 · Code reader](steps/02-read-code.md) | `daodan/core/snapshot.py`, `daodan/core/languages/`, `resolution.py`, `snapshot_store.py`, `semantic_store.py`, `retrieval.py` | No (host) | In `daodan/core/` |
| 3 | `recognize_stack` | [03 · Stack recognition](steps/03-recognize-stack.md) | `daodan/core/stack_recognition.py`, `stack_analyser.py` (fork `acaprino/stack-analyzer-daodan`), `registry_hosts.py`, `service_registry.py` | No (host, pinned Node) | External pinned fork + adapter in `daodan/core/` |
| 4 | `find_modules` | [04 · Module discovery](steps/04-find-modules.md) | `daodan/core/premap/`, `modules.py`, `build_units.py`, `module_taxonomy.py`, `technologies.py`, `ui_context.py` | Container (build tools) | Package in `daodan/core/` + standalone `daodan.ui` |
| 5 | `find_entry_points` | [05 · Entry points](steps/05-find-entry-points.md) | `daodan/core/entry_points/`, `binder.py`, `entries.py` | Container (framework tools + Noir) | Package in `daodan/core/` |
| 6 | `link_calls` | [06 · Call resolution](steps/06-link-calls.md) | `daodan/core/indexers/`, `engine_pass.py`, `resolve_edges.py`, `code_graph.py`, `edge_store.py`, `edge_view.py` | Container (all 9 analyzers) | Package in `daodan/core/` |
| 7 | `run_and_observe` | [07 · Dynamic observation](steps/07-run-and-observe.md) | `daodan/core/dynamic/`, `commands.py`, `observed_entries.py`, `boxes/commands.py` | Container (always, unless the person turns it off before the start) | Package in `daodan/core/` |
| 8 | `assemble_graph` | [08 · Graph assembly](steps/08-assemble-graph.md) | `daodan/core/pipeline/__init__.py` (`AssembleGraph`), `modules.py`, `flows.py`, `entries.py`, `http_wrappers.py`, `link_types.py`, `link_strategies.py`, `node_model.py`, `visual.py`, `project_file.py` | No (host) | In `daodan/core/` |

## Cross-cutting services (`services/`) and standalone packages

| Component | Spec | Key code location | Packaging status |
|---|---|---|---|
| Pipeline orchestration, planner and router | [Pipeline orchestration](services/pipeline-orchestration.md) | `daodan/core/pipeline/`, `daodan/core/router.py`, `daodan/core/pipeline_tree.py` | In `daodan/core/` |
| Container isolation and egress firewall | [Container & Egress](services/container-and-egress.md) | `daodan/core/container.py`, `kiri_linux.py`, `container_runner.py`, `preparation.py`, `docker_build.py`, `egress.py`, `network_guard.py` | In `daodan/core/` |
| Secrets and masking boundary | [Secrets & Masking](services/secrets-and-masking.md) | `daodan/secrets/`, `daodan/core/secret_mask.py`, `container.py`, `file_inventory.py`, `review_guard.py` | Standalone classifier + host/container guards in `daodan/core/` |
| AI touchpoints and provenance | [AI touchpoints](services/ai-touchpoints.md) | `daodan/core/engines.py`, `llm_orchestrator.py`, `boxes/`, `flows.py`, `system_map.py`, `daodan/ui/` | In `daodan/core/`, `daodan/ui/`, and plugins |
| Format registry & language disambiguation | [`daodan/formats/README.md`](../../daodan/formats/README.md) | `daodan/formats/` (`register.py`, `catalog.py`, `detection.py`, `rules/`, `data/`) | Standalone (zero imports from `daodan.core`) |
| Secret & environment file classifier | [`daodan/secrets/README.md`](../../daodan/secrets/README.md) | `daodan/secrets/` (`__init__.py`, `__main__.py`, `data/secret-files.json`) | Standalone (zero imports from `daodan.core`) |
| UI surface & target detector | [`daodan/ui/README.md`](../../daodan/ui/README.md) | `daodan/ui/` (`__init__.py`, `llama.py`, `packet.py`, `server.py`, `validate.py`) | Standalone (zero imports from `daodan.core`) |
| Analysis black boxes (`commands`, `runnable`) | [`daodan/core/boxes/README.md`](../../daodan/core/boxes/README.md) | `daodan/core/boxes/` (`__init__.py`, `commands.py`, `runnable.py`, `module_commands.py`, `module_graph.py`) | Package in `daodan/core/` |
| Outbound egress firewall proxy | [Container & Egress (`egress_proxy`)](services/container-and-egress.md#standalone-egress-proxy-egress_proxypy) | `daodan/core/egress_proxy.py` | Standalone (zero dependencies, zero regex, zero default whitelist) |

## Where the code departs from the contract

Where today's code contradicts [`architettura.md`](../specs/architettura.md). Verified against `develop` on 9 December 2026:

| Area | Departure | Spec |
|---|---|---|
| `find_modules` | Build-tool recognition has two owners: pre-map sources omitted from `build-tools.json` (`premap.BUILD_TOOLS`) run on every project and look for their own files (CMake, Meson, Bazel, Make, autotools, sbt, .NET among them); `ui_context.ensure` instantiates `LlamaServerModel` directly inside the step | [04 · `find_modules`](steps/04-find-modules.md#contract-departures) · [AI touchpoints](services/ai-touchpoints.md#contract-departures) |
| `find_entry_points` | Host tree-sitter entry readers and the union with Noir run with the links outside the step; static entries are split across `entry-points.json`, `entry-candidates.json`, and `premap.json` | [05 · `find_entry_points`](steps/05-find-entry-points.md#contract-departures) |
| `assemble_graph` | No dedicated record file (`flow-links.json` is a shared cache whose digest omits `link_strategies.py`); Tauri is named in link code (`link_strategies.IpcCommandAdapter`, `flows.link_facts`); model-written `flow-rules.json` enters the route union | [08 · `assemble_graph`](steps/08-assemble-graph.md#contract-departures) |
| Container & egress | Image pulls and `docker_build.pinned` `HEAD` leave outside the proxy; most container phases still run as default root user | [Container & Egress](services/container-and-egress.md#isolation-gaps-and-limits) |
| Secrets & masking | Unwired `content_scanner` at inventory; `ui_context.build_packet`, explorer live routes, `edit-impact`, `.daodan` export, and direct plugin reads bypass Secretlint | [Secrets & Masking](services/secrets-and-masking.md#known-secret-holes) |
| AI touchpoints | Several model outputs lose `modello` provenance or promote silently to `confirmed`/`accepted`; MCP assistants can turn the dynamic step off (`run_commands='none'`) without a mechanical gate; `commands` box covers starts/tests only | [AI touchpoints](services/ai-touchpoints.md#contract-departures) |

## Graph algorithms

Every traversal and metric of the graph is a classic algorithm, named here and beside its code. The algorithms that several modules need live once in [`daodan/core/graph_algorithms.py`](../../daodan/core/graph_algorithms.py), on the standard library; that file also says which ready libraries were evaluated. Only the fusion in the last row uses embeddings.

### One implementation, in `graph_algorithms.py`

| Algorithm | Function | Used by | Reference |
|---|---|---|---|
| Graph search (reachability) | `reachable` | `system_brief._groups` (what an entry point reaches), `flows.py` (everything the entry handlers reach), `system_map.py` (`_reachable`, `_dependencies`), `app_view._joined`, `languages/cfamily.py` (files above an include), `languages/rust.py` (functions startup reaches), `resolution.included_definition` (the files a C or C++ file includes), `technologies._resolved_libraries` (the packages a workspace member needs), `premap/make.py` (what a target needs, through the steps that are not units), `indexers/css.py` (the components above a Vue component; the sheets and scripts a page loads), `boxes/module_graph.py` (the files an entry or an import root reaches inside its module; the variables a command node's open names refer to) | Cormen et al., *Introduction to Algorithms* |
| Breadth-first search (BFS), multi-source, with depth, parent and an optional depth limit | `breadth_first_search` | `dependency_graph.bfs_importers` (files that import a changed file), `source_reader.py` (symbols within `hops` resolved calls), `flow_paths._write_coverage` (the writes below an uncertain call, each with the reason of the call that stopped it), `premap/cmake._preset_field` (the first preset along `inherits` that sets a field), `premap/compose.py` (the image services a service depends on, in order), `premap/requirements.py` (an included requirements file goes with the first file that includes it), `premap/task_commands.py` (the first file along a command file's imports that declares a name), `indexers/css.py` (the Sass and Less files one compilation shares, in order), `boxes/module_graph.subgraph` (the command nodes that run a unit's nodes, two steps up) | Moore 1959 |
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
| Graph search that a node can refuse | `context_packet.py` (`close`: an id without a row ends it, within the evaluation cap; `closable`: the same search from one id, outside the cap), `code_graph.py` (the implementers of a class: one that is not a single callable class ends it) | The search answers no as soon as one node fails; `close` also counts its visits against a cap | Cormen et al. |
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

Where a walk only picks the nodes of some types, tree-sitter's own query does it: `nodes_of_types` in `languages/_treesitter.py`, measured in [`benchmarks/tree-walk/`](../../benchmarks/tree-walk/README.md) (the same nodes, in about a quarter of the time or less). It gives the nodes by position, a node before those inside it. It is used by `dynamic/callgrind.py` (calls and callables), `indexers/clang.py` (lambdas), `indexers/kotlin.py` (implicit operators), `indexers/rust.py` (`mod` items), `languages/semantic.py` (macro definitions), `entries.py` (functions) and `premap/command_nodes.py` (the rules, recipes, assignments and section names of a project's command files).

Left as they are, with the reason:

- `languages/_treesitter.py` (`check_syntax_errors`, `mask_comments`, the fallback of `_ast_call_nodes`), `languages/semantic.py` (the error lines) and `daodan/formats/rules/header.py` (`_errors`; `daodan.formats` imports nothing from `daodan.core`) follow only the children flagged with an error, or accept stand-in nodes without a `children` list.
- `comment_rewriter.py` and `flows._selector` prune by a line range or by a condition on each node that the walk cannot name once.
- `languages/python.py` and `semantic_store._slice_names` walk Python's own `ast` and must not enter a nested function, class or lambda; `ast.walk` of the standard library has no such stop.
- A stack that pairs an opening with its closing (`{` with `}`, `#if` with `#endif`) in the stylesheet and C readers is not a walk.
- `languages/comments.py` picks comments by type but is given the tree and not the grammar's name, which a query needs.
- A recursive descent that carries state down the path is the reader itself, not a walk that picks nodes: the enclosing scope in `languages/semantic.py` (`walk`), a name prefix in the language readers (`cfamily.py`, `csharp.py`, `java.py`, `javascript.py`, `rust.py`), the nesting of rules in `indexers/css.py`, a route prefix in `entry_points/` (`express.py`, `django_routes.py`, `fastapi_routes.py`).
- Other trees are not syntax trees and are walked beside their data: PyYAML nodes (`premap/compose.py`, `premap/command_nodes.py`, `registry_hosts.py`), the component tree of stack-analyser (`stack_recognition.py`, `daodan/ui/__init__.py`), folders (`stack_recognition.py`, `tree_scope.py`), the tree of observed calls (`observed_entries.py`).

## Module collaboration flow

The steps run in this order; the frame says where each one runs.

```mermaid
flowchart TB
  subgraph H1["On the host · no project code runs"]
    direction LR
    S1["1 · list_files"] --> S2["2 · read_code"] --> S3["3 · recognize_stack"]
  end
  subgraph C["In the container, behind the egress proxy"]
    direction LR
    S4["4 · find_modules"] --> S5["5 · find_entry_points"] --> S6["6 · link_calls"] --> S7["7 · run_and_observe<br>(only if asked)"]
  end
  subgraph H2["On the host · no project code runs"]
    S8["8 · assemble_graph"]
  end
  H1 --> C --> H2
```

What each step reads is not the step before it: it is the list below (`INPUTS` of each class of `STEPS` in `daodan/core/pipeline/__init__.py`; steps 1 and 2 run before them, in `snapshot.read_project`).

| Step | Reads the output of | Who chooses what runs in it |
|---|---|---|
| 1 · `list_files` | the project folder | `daodan.formats` names the language of each file |
| 2 · `read_code` | 1 | |
| 3 · `recognize_stack` | 1 | |
| 4 · `find_modules` | 1, 3 | `CatalogRouter`: a source that `build-tools.json` names runs only if step 3 found its build tool; the sources it does not name run on every project, and all run when there is no stack record of the inventory |
| 5 · `find_entry_points` | 1, 2, 3, 4 | `CatalogRouter`: a framework's source runs only if step 3 found its framework (`READERS`); Noir runs on every project, and all run when there is no stack record of the inventory |
| 6 · `link_calls` | 2, 4 | The plan (`pipeline.plan`): one analyzer per technology of the pre-map |
| 7 · `run_and_observe` | 2, 4, 5, 6 | The plan: one observer per technology with a static graph, and only the commands asked for |
| 8 · `assemble_graph` | 2, 4, 5, 6, 7 | |
