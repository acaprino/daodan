# Module 02 · Code reader (`read_code`)

> **Pipeline position:** Step 2 (`read_code`, runs before `pipeline.STEPS` via `snapshot.read_project` / `snapshot.write_reading`)  
> **Guide:** [How Daodan Works](../how-daodan-works.md#step-2-of-8--read_code-parse-symbols-imports-and-call-sites) · **Module index:** [`docs/modules/README.md`](README.md)

## Responsibility

Parse every source file listed by Step 1 into concrete syntax trees without executing code, extract symbols, imports, exports, and call sites, and compute symbol digests. Run conservative unique-binding lexical resolution, then publish the atomic SQLite snapshot and BM25 lexical search index.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `read_code` |
| **Inputs** | Step 1 inventory (`reading: "not-started"`) and optional `previous` snapshot for incremental reuse |
| **Outputs** | Atomic `manifest.sqlite` (files, symbols, imports, references, `sem_*` semantic tables, `sem_coverage`, `meta_changesets`) and `retrieval.sqlite` (FTS5 BM25 index) |
| **Executes project code** | Never (host only; syntax parsing only) |
| **Failure policy** | Fatal: stops the run; atomic `os.replace` preserves any previous snapshot on error |
| **Downstream fingerprint** | `snapshot_store.logical_digest` (changes whenever the read store is rewritten) |

## Source modules

| File | Role | Status |
|---|---|---|
| [`daodan/core/snapshot.py`](../../daodan/core/snapshot.py) | Two-write entry point (`read_project`), reading pass (`write_reading`), incremental file reuse, atomic publication | In `daodan/core/` |
| [`daodan/core/languages/`](../../daodan/core/languages/__init__.py) | 17 language readers: `python.py` (`ast`), `python_newer.py` (isolated `uv` parse-only interpreter), tree-sitter readers (`javascript.py`, `typescript.py`, `java.py`, `kotlin.py`, `go.py`, `rust.py`, `csharp.py`, `cfamily.py`), SFC (`sfc.py` for Vue/Svelte/Astro), `stylesheet.py`, `markup.py`, `sql.py`, `plsql.py`, `semantic.py`; `_treesitter.py` holds the parsers, the one walk of a syntax tree (`descendants`) and the pick of nodes by type through a tree-sitter query (`nodes_of_types`): see [Syntax tree walks](README.md#syntax-tree-walks) | Package in `daodan/core/` |
| [`daodan/core/resolution.py`](../../daodan/core/resolution.py) | Unique-binding lexical resolver (`builtin-lexical`) for direct local imports and single-candidate calls | In `daodan/core/` |
| [`daodan/core/snapshot_store.py`](../../daodan/core/snapshot_store.py) | SQLite storage (`SnapshotWriter`, `open_snapshot`), `inventory_digest`, `logical_digest` | In `daodan/core/` |
| [`daodan/core/semantic_store.py`](../../daodan/core/semantic_store.py) | Semantic tables (`sem_coverage`, `sem_bindings`, `sem_modules`), symbol digests (`body_hash`, `interface_hash`, `effects_hash`), `meta_changesets`; change impact analysis in `build_stale_callers` (a breadth-first search over reversed call edges) and the recursion groups among the impacted symbols (strongly connected components, Tarjan) | In `daodan/core/` |
| [`daodan/core/retrieval.py`](../../daodan/core/retrieval.py) | FTS5 BM25 lexical search index (`retrieval.sqlite`, weights 0/10/5/3/1 on id/name/path/signature/body); with the optional embeddings, Reciprocal Rank Fusion of the two ranks (`exact-rrf75-25-k60-v1`) | In `daodan/core/` |
| [`daodan/core/graph_algorithms.py`](../../daodan/core/graph_algorithms.py) | The graph algorithms every module shares, each under its name (graph search, breadth-first search, Tarjan's strongly connected components, PageRank): see [Graph algorithms](README.md#graph-algorithms) | In `daodan/core/` |
| [`daodan/core/parser_identity.py`](../../daodan/core/parser_identity.py) | Parser backend table (`BACKENDS`) and parser fingerprint for cache/reuse validity | In `daodan/core/` |

## Mechanics

1. `snapshot.read_project` stages the Step 1 inventory in a temporary file beside `out`, runs `write_reading` into a second temporary file, seals the semantic store (`build_semantic_store`), and publishes `out` once via `os.replace`. On failure, any prior published snapshot stays intact.
2. `write_reading` never re-walks the tree or re-detects languages; it reads the exact file list and language tags from Step 1 and updates a row only if a file changed on disk mid-read.
3. When given a `previous` snapshot with the same parser fingerprint (`parser_fingerprint()`), unchanged files reuse their parsed records directly, and `meta_changesets` records symbol deltas (`added`, `removed`, `body_only`, `effects_changed`, `interface_changed`).
4. Parsing across 17 languages:
   - Python: stdlib `ast`. If a file fails to parse under Daodan's Python 3.12+ grammar and its folder declares a newer Python (`.python-version` or `requires-python`), `languages/python_newer.py` invokes a `uv`-managed interpreter outside the project, with no packages, for syntax parsing only.
   - Tree-sitter languages (JS, TS/TSX, Java, Kotlin, Go, Rust, C#, C, C++): parsed via `tree-sitter`. Files with syntax errors keep all facts outside `ERROR` nodes and record `status = "partial"` with the broken line ranges.
   - Single-file components (`.vue`, `.svelte`, `.astro`): `sfc.py` passes `<script>` and frontmatter blocks to the JS/TS readers and parses templates with their framework grammars.
   - Stylesheets and markup: `stylesheet.py` tokenizes CSS, SCSS, Sass, LESS, and PostCSS, expands Tailwind `@apply`, and caps minified lines at `MAX_STYLESHEET_LINE = 10,000` chars to file-level; `markup.py` extracts `<style>` blocks.
   - SQL and PL/SQL: dedicated readers (`sql.py`, `plsql.py`), with optional `sqlglot` for SQL DDL.
5. `resolution.py` resolves a reference only when a single unambiguous binding exists in scope or via direct internal import. Dynamic receivers, computed properties, and type-only imports stay unresolved with an explicit reason for Step 6.
6. `snapshot_store.py` computes two fingerprints:
   - `inventory_digest`: depends only on perimeter, paths, `raw_hash`, and `language`.
   - `logical_digest`: depends on symbols, semantic tables, and header metadata.

## Explicit gaps and edge cases

- If optional `tree-sitter` packages are missing, affected files are recorded as unparsed (`sem_coverage`). `pipeline.plan` and `engine_pass.unparsed` then block dependent Step 6 analyzers with an install remedy instead of producing empty graphs.
- Syntax errors in Python (`ast`) leave the file lexical-only (no partial AST recovery); tree-sitter languages recover around `ERROR` nodes (`partial`).
- A call with zero lexical callers never proves dead code; Step 6 and Step 7 supply compiler and runtime evidence.

## Handoffs

- **Upstream:** [01 · File Inventory](01-file-inventory.md).
- **Downstream:**
  - [Dynamic Planner & Router](dynamic-planner.md) reads `sem_coverage` (`pipeline.plan.stored`) to build the `read_code` → `link_calls` → `run_and_observe` DAG.
  - [05 · Entry Points](05-entry-points.md) binds routes to snapshot functions (`binder.py`).
  - [06 · Call Resolution](06-call-resolution.md) refuses an inventory-only snapshot and anchors SCIP occurrences onto snapshot call sites.
