# Step 02 · `read_code` — Code reader

> **Pipeline position:** Step 2 (`read_code`, runs before `pipeline.STEPS` via `snapshot.read_project` / `snapshot.write_reading`)  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-2-of-8--read_code-parse-symbols-imports-and-call-sites) · **Index:** [`docs/architecture/README.md`](../README.md)

## Responsibility

Parse every source file listed by Step 1 into concrete syntax trees without executing code, extract symbols, imports, exports, and call sites, and compute symbol digests. Run conservative unique-binding lexical resolution, then publish the atomic SQLite snapshot. Its callers `snapshot.cmd_write`, `snapshot._refresh_locked` and `mcp_service` build the BM25 lexical search index beside it.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `read_code` |
| **Inputs** | Step 1 inventory (`reading: "not-started"`) and optional `previous` snapshot for incremental reuse |
| **Outputs** | Atomic `manifest.sqlite` (the `inventory` table with corrected rows, files, symbols, imports, references, `sem_*` semantic tables, `sem_coverage`, `meta_changesets`). The callers `snapshot.cmd_write`, `snapshot._refresh_locked` and `mcp_service` then build `retrieval.sqlite` (FTS5 BM25 index) beside it with `retrieval.ensure_index`: it is not written by `read_project`. `cmd_write` skips it with `--no-index`, and `store_consumers.temporary_snapshot` builds none |
| **Executes project code** | Never (host only; syntax parsing only) |
| **Failure policy** | A failed reading is fatal: it stops the run, and the atomic `os.replace` preserves any previous snapshot. One file's failure is not: a parser exception or non-UTF-8 bytes give that file `parse-error` with the cause in `parser_notes`, and a file that can no longer be read loses its inventory row and enters the header's `gaps` (`file_unreadable`, `file_too_large`). A failed search index leaves the snapshot usable and is reported (`mcp_service` emits `index_failed`; `snapshot.cmd_write` returns 1) |
| **Downstream fingerprint** | `snapshot_store.logical_digest` (changes whenever the read store is rewritten: it hashes `created_at` and `metrics` too); `build_semantic_store` stores it, computed with `ensure_ascii=False`, as `sem_meta.manifest_digest` |

## Source modules and catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/snapshot.py`](../../../daodan/core/snapshot.py) | Two-write entry point (`read_project`), reading pass (`write_reading`), incremental file reuse, atomic publication | In `daodan/core/` |
| [`daodan/core/languages/`](../../../daodan/core/languages/__init__.py) | Readers for 17 languages (`SUPPORTED_LANGUAGES`), one adapter each from `get_adapter`: `python.py` (`ast`), tree-sitter readers (`javascript.py`, `typescript.py`, `java.py`, `kotlin.py`, `go.py`, `rust.py`, `csharp.py`, `cfamily.py`), SFC (`sfc.py` for Vue/Svelte/Astro), `stylesheet.py`, `markup.py`, and the regex readers `sql.py`, `plsql.py`; helpers `python_newer.py` (isolated `uv` parse-only interpreter), `semantic.py`, `reading.py`; `_treesitter.py` holds the parsers, the one walk of a syntax tree (`descendants`) and the pick of nodes by type through a tree-sitter query (`nodes_of_types`): see [Syntax tree walks](../README.md#syntax-tree-walks) | Package in `daodan/core/` |
| [`daodan/core/resolution.py`](../../../daodan/core/resolution.py) | Resolution policy shared by `semantic_store._Resolver` and `semantic_index.build_semantic_index` (`builtin-lexical`): a method of the receiver's own class or project bases (`instance_method`), a Python module attribute (`module_attribute`), a C/C++ function with one external definition (`included_definition`); no rule infers a type. The unique-binding walk and the direct-import rule are `_Resolver.lexical` and `_Resolver.reference` in `semantic_store.py` | In `daodan/core/` |
| [`daodan/core/snapshot_store.py`](../../../daodan/core/snapshot_store.py) | SQLite storage (`SnapshotWriter`, `open_snapshot`), `inventory_digest`, `logical_digest` | In `daodan/core/` |
| [`daodan/core/semantic_store.py`](../../../daodan/core/semantic_store.py) | Semantic tables (`sem_coverage`, `sem_bindings`, `sem_modules`), symbol digests (`body_hash`, `interface_hash`, `effects_hash`), `meta_changesets`; change impact analysis in `build_stale_callers` (a breadth-first search over reversed call edges) and the recursion groups among the impacted symbols (strongly connected components, Tarjan) | In `daodan/core/` |
| [`daodan/core/retrieval.py`](../../../daodan/core/retrieval.py) | FTS5 BM25 lexical search index (`retrieval.sqlite`, weights 0/10/5/3/1 on id/name/path/signature/body); with the optional embeddings, Reciprocal Rank Fusion of the two ranks (`exact-rrf75-25-k60-v1`) | In `daodan/core/` |
| [`daodan/core/graph_algorithms.py`](../../../daodan/core/graph_algorithms.py) | The graph algorithms every module shares, each under its name (graph search, breadth-first search, Tarjan's strongly connected components, PageRank): see [Graph algorithms](../README.md#graph-algorithms) | In `daodan/core/` |
| [`daodan/core/parser_identity.py`](../../../daodan/core/parser_identity.py) | Parser backend table (`BACKENDS`) and parser fingerprint for cache/reuse validity | In `daodan/core/` |

## Mechanics

1. `snapshot.read_project` runs four actions in order. On failure, any prior published snapshot stays intact.
   1. It stages the Step 1 inventory in a temporary file beside `out`.
   2. It runs `write_reading` into a second temporary file.
   3. It seals the semantic store (`build_semantic_store`).
   4. It publishes `out` once via `os.replace`.
2. `write_reading` never re-walks the tree or re-detects languages; it reads the exact file list and language tags from Step 1 and updates a row only if a file changed on disk mid-read. It refuses a store whose header is not `reading: "not-started"`. The published header is rebuilt (`schema`, `target`, `root`, `created_at`, `git`, `scope`, `unread`, the inventory's `excluded`, `excluded_unknown` and `gaps`, `parser_fingerprint`, `metrics`): it no longer carries `reading`.
3. When given a `previous` snapshot with the same schema, root, target and parser fingerprint (`parser_fingerprint()`):
   - A file with the same bytes, language, parser profile and, for C and C++, include context reuses its record unless it was a `parse-error`.
   - Symbol deltas are recorded only when the previous snapshot's semantic store can be reused too: both snapshots are SQLite and the previous one has its JSON cache, at least one file header was copied from it, its `sem_meta.resolver_version` is `RESOLVER_VERSION`, and its `sem_meta.manifest_digest` is still its `logical_digest`. Then, when at least one symbol changed, `meta_changesets` records one row of counts and `meta_changeset_deltas` one row per changed symbol (`change_kind`: `added`, `removed`, `interface_changed`, `effects_changed`, `body_only`).
4. Parsing across 17 languages:
   - Python: stdlib `ast`. If a file fails to parse under Daodan's Python 3.12+ grammar and its folder declares a newer Python (`.python-version` or `requires-python`), `languages/python_newer.py` invokes a `uv`-managed interpreter outside the project, with no packages, for syntax parsing only.
   - Tree-sitter languages (JS, TS/TSX, Java, Kotlin, Go, Rust, C#, C, C++): parsed via `tree-sitter`. Files with syntax errors keep all facts outside `ERROR` nodes: the file entry records `status = "parse-error"`, and its `sem_coverage` row records `partial` (`reason = "syntax-error"`) with the unread line ranges.
   - Single-file components (`.vue`, `.svelte`, `.astro`): `sfc.py` passes `<script>` and frontmatter blocks to the JS/TS readers and parses Vue and Svelte templates with the framework's grammar; an Astro template is not read, and the file's notes say so.
   - Stylesheets and markup: `stylesheet.py` reads CSS, SCSS, Sass, LESS and PostCSS from the tree-sitter tree (`_parse_sheet_recovery`, a tokenizer, where the grammar is missing or reports an error) and expands Tailwind's layout utilities under `@apply`; `snapshot.py` keeps a stylesheet with a line over `MAX_STYLESHEET_LINE = 10,000` characters as `file-level`; `markup.py` extracts `<style>` blocks.
   - SQL and PL/SQL: regex readers (`sql.py`, `plsql.py`). They are a derogation from the tree-sitter rule, and each module states it. `sqlglot`, when installed, adds the tables and CTEs a SQL statement references.
   - A file over `MAX_PARSE_BYTES` (2,000,000 bytes) is hashed and not parsed (`parse-skipped`). The file `status` values are `parsed`, `file-level`, `parse-error`, `parse-skipped`.
5. `semantic_store._Resolver` resolves a reference only when a single unambiguous binding exists in scope, via direct internal import, or through one of the shared rules of `resolution.py` (the `resolution.py` row of [Source modules and catalogs](#source-modules-and-catalogs) lists them). Dynamic receivers, computed properties, and type-only imports stay unresolved with an explicit reason for Step 6.
6. `snapshot_store.py` computes two fingerprints:
   - `inventory_digest`: the header's `schema`, `root`, `target` and `scope` and each file's path, `raw_hash` and `language`. It is not stored in the snapshot: Steps 3 to 5 compute it and bind their records to it.
   - `logical_digest`: every header field and every file entry (header, symbols, per-file semantic facts); the derived `sem_*` tables are not hashed.

## Explicit gaps and edge cases

- If optional `tree-sitter` packages are missing, affected files are `parse-skipped` (note `grammar unavailable: …`, header `metrics.grammars_unavailable`) and `lexical` in `sem_coverage`. `pipeline.plan` and `engine_pass.unparsed` then block dependent Step 6 analyzers with an install remedy instead of producing empty graphs.
- A Python syntax error gives `parse-error`: the definitions closed before the error are kept as symbols (prefix salvage) and no semantic fact is kept (`sem_coverage` `lexical`); tree-sitter languages recover around `ERROR` nodes (`sem_coverage` `partial`).
- A call with zero lexical callers never proves dead code. Step 6 and Step 7 supply compiler and runtime evidence.

## Handoffs

- **Upstream:** [01 · `list_files`](01-list-files.md).
- **Downstream:**
  - [Pipeline orchestration](../services/pipeline-orchestration.md) reads `sem_coverage` (`pipeline.plan.stored`) to build the `read_code` → `link_calls` → `run_and_observe` DAG.
  - [05 · `find_entry_points`](05-find-entry-points.md) binds routes to snapshot functions (`binder.py`).
  - [06 · `link_calls`](06-link-calls.md) refuses an inventory-only snapshot and anchors SCIP occurrences onto snapshot call sites.
