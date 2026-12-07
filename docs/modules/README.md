# Daodan analysis modules: technical index

> Step-by-step walkthrough: [How Daodan Works](../how-daodan-works.md).  
> Normative architecture contract: [`docs/specs/architettura.md`](../specs/architettura.md).  
> The process as the code runs it today, with what is left to reach the contract (Italian): [`docs/plugins/codebase-map.md`](../plugins/codebase-map.md#pipeline).  
> Machine-generated adapter & version tree: [`docs/pipeline/`](../pipeline/index.html) · Interactive simulator: [`docs/daodan-pipeline-explainer.html`](../daodan-pipeline-explainer.html).

Daodan splits codebase analysis across separate modules. Each module owns one question, declares explicit inputs, outputs, and failure policies, and never duplicates work owned by an upstream module.

## Pipeline step modules (Steps 1 → 8)

| # | Step ID | Module spec | Key code location | Runs project code | Packaging status |
|---|---|---|---|---|---|
| 1 | `list_files` | [01 · File Inventory](01-file-inventory.md) | `daodan/core/file_inventory.py`, `tree_scope.py`, `source_files.py` + [`daodan/formats/`](../../daodan/formats/README.md) | No (host) | Standalone format engine (`daodan.formats`); walk in `daodan/core/` |
| 2 | `read_code` | [02 · Code Reader](02-code-reader.md) | `daodan/core/snapshot.py`, `daodan/core/languages/`, `resolution.py`, `snapshot_store.py`, `semantic_store.py`, `retrieval.py` | No (host) | In `daodan/core/` |
| 3 | `recognize_stack` | [03 · Stack Recognition](03-stack-recognition.md) | `daodan/core/stack_recognition.py`, `stack_analyser.py` (fork `acaprino/stack-analyzer-daodan`), `registry_hosts.py`, `service_registry.py` | No (host, pinned Node) | External pinned fork + adapter in `daodan/core/` |
| 4 | `find_modules` | [04 · Module Discovery](04-module-discovery.md) | `daodan/core/premap/`, `modules.py`, `build_units.py`, `technologies.py` | Container (build tools) | Package in `daodan/core/` |
| 5 | `find_entry_points` | [05 · Entry Points](05-entry-points.md) | `daodan/core/entry_points/`, `binder.py` (`entries.py` runs with the links of Step 8) | Container (framework tools + Noir) | Package in `daodan/core/` |
| 6 | `link_calls` | [06 · Call Resolution](06-call-resolution.md) | `daodan/core/indexers/`, `engine_pass.py`, `resolve_edges.py`, `code_graph.py`, `edge_store.py`, `edge_view.py` | Container (SCIP indexers) | Package in `daodan/core/` |
| 7 | `run_and_observe` | [07 · Dynamic Observation](07-dynamic-observation.md) | `daodan/core/dynamic/`, `commands.py`, `observed_entries.py` | Container (opt-in) | Package in `daodan/core/` |
| 8 | `assemble_graph` | [08 · Graph Assembly](08-graph-assembly.md) | `daodan/core/pipeline/__init__.py` (`AssembleGraph`), `modules.py`, `flows.py`, `entries.py`, `http_wrappers.py`, `link_types.py`, `link_strategies.py`, `node_model.py`, `visual.py`, `project_file.py` | No (host) | In `daodan/core/` |

## Cross-cutting and standalone modules

| Module | Spec | Key code location | Packaging status |
|---|---|---|---|
| Format registry & language disambiguation | [`daodan/formats/README.md`](../../daodan/formats/README.md) | `daodan/formats/` (`register.py`, `catalog.py`, `detection.py`, `rules/`, `data/`) | Standalone (zero imports from `daodan.core`) |
| Dynamic planner, router & orchestrator | [Dynamic Planner & Router](dynamic-planner.md) | `daodan/core/pipeline/`, `daodan/core/router.py`, `daodan/core/pipeline_tree.py` | In `daodan/core/` |
| Outbound egress firewall proxy | [`docs/specs/egress-proxy.md`](../specs/egress-proxy.md) | `daodan/core/egress_proxy.py` | Standalone (zero dependencies, zero regex, zero default whitelist) |
| Container isolation, preparation & secret masking | [Container & Egress](container-and-egress.md) | `daodan/core/container.py`, `container_runner.py`, `preparation.py`, `docker_build.py`, `egress.py`, `secret_mask.py` | In `daodan/core/` |

## Where the code departs from the contract

Each spec says what the code does today; where that contradicts [`architettura.md`](../specs/architettura.md) it is written under «Known defects» or «What the step does not do» in the spec of the step. Read in the code on 7 December 2026:

| Step | Departure | Spec |
|---|---|---|
| `list_files`, `read_code` | The gaps `file_too_large` / `file_unreadable` do not reach the published snapshot; a file that vanishes between walk and read is dropped silently | [01](01-file-inventory.md#known-defects) |
| `find_modules` | A `ui.json` failure stops the step; build-tool recognition has two owners (`build-tools.json` gates 13 of 30 sources) | [04](04-module-discovery.md#known-defects) |
| `find_entry_points` | The host tree-sitter entry readers and the union with Noir run with the links, outside the step; two files hold the entries | [05](05-entry-points.md#what-the-step-does-not-do) |
| `assemble_graph` | `modules.json` `calls` edges are frozen at the first completion; the step has no record of its own (`flow-links.json` is a reader's cache); a framework is named in the link code | [08](08-graph-assembly.md#known-defects) |
| Orchestration | Two callers run the first three steps (foreground and the detached pass); readers complete part of the graph | [`codebase-map.md`](../plugins/codebase-map.md#oggi-nel-codice) |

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
