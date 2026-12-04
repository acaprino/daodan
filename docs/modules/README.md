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

Every traversal and metric of the graph is a classic algorithm, named here and beside its code. All are written in Daodan on the standard library; none uses embeddings except the fusion in the last row.

| Algorithm | Where | Used for | Reference |
|---|---|---|---|
| Breadth-first search (BFS), multi-source, with predecessor tree | `dependency_graph.bfs_importers` | Files that import a changed file, with depth and the file each was reached through | Moore 1959; Cormen et al., *Introduction to Algorithms* |
| BFS, depth-limited | `source_reader.py` (graph packet) | Symbols within `hops` resolved calls of the selected files | as above |
| BFS, reachability | `system_brief._groups` | Everything an entry point reaches, to find shared resources | as above |
| BFS over reversed call edges (change impact analysis) | `semantic_store.py` (edit and validation queues) | Callers affected by a changed symbol | Bohner & Arnold 1996 |
| BFS with per-edge pruning and an edge budget | `flows._bfs_trace`, `flow_paths._bfs_steps` | A flow from an entry to an effect; an uncertain edge is a barrier, a gap ends the path | BFS; source-to-sink reachability as in Reps, Horwitz & Sagiv 1995 |
| Best-first search | `scope_planner.py` (priority-sorted frontier) | Resumable, budgeted selection of the code scope | Pearl 1984 |
| Strongly connected components, Kosaraju-Sharir | `dependency_graph._kosaraju_cycles`, `store_graph_metrics.build_pagerank_and_cycles` (on SQLite tables) | Import cycles | Sharir 1981 |
| Strongly connected components, Tarjan | `semantic_store._tarjan_scc` | Recursion groups among impacted symbols and in flow paths | Tarjan 1972 |
| Topological sort | `flow_paths.py` (`graphlib.TopologicalSorter`) | Order of the component DAG | Kahn 1962 |
| PageRank and Personalized PageRank, power iteration, damping 0.85 | `dependency_graph.pagerank_and_cycles`, `store_graph_metrics.build_pagerank_and_cycles` | Reading order of files on import edges; a reading aid, never proof of runtime behavior | Brin & Page 1998 |
| BM25 | `retrieval.py` (SQLite FTS5) | Lexical search over symbols | Robertson & Zaragoza 2009 |
| Reciprocal Rank Fusion, k = 60, weights 0.75 / 0.25 | `retrieval.py` | Merges the embedding rank (EmbeddingGemma2, `embedding_worker.py`) with the BM25 rank | Cormack, Clarke & Büttcher 2009 |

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
