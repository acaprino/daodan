# Step 02 · `read_code` — Code reader

[← List files](01-list-files.md) · [L3 · Pipeline 2 of 9](../../README.md#l3--architecture) · [Recognize stack →](03-recognize-stack.md)

> **Pipeline position:** Step 2 (`read_code`, runs before `pipeline.STEPS` via `snapshot.read_project` / `snapshot.write_reading`)  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-2-of-9--read_code-parse-symbols-imports-and-call-sites) · **Index:** [`docs/architecture/README.md`](../README.md)

## Responsibility

Parse every file the inventory lists into a syntax tree, without executing anything, and record its symbols, imports,
exports and call sites. Resolve the references that have one unambiguous binding, then publish the snapshot
(`manifest.sqlite`) in one atomic write. It is the only reader of file contents. The tables of the snapshot are
described in the [data model](../../concepts/data-model.md).

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `read_code` (`snapshot.write_reading`) |
| **Reads** | The Step 1 inventory (header `reading: "not-started"`; any other store is refused) and an optional `previous` snapshot to reuse |
| **Writes** | `manifest.sqlite`: the `inventory` table with corrected rows, file entries, symbols, imports, references, the `sem_*` tables, `sem_coverage`, `observed_coverage`, `meta_changesets`. The header keeps `schema`, `target`, `root`, `git`, `scope`, `unread`, `excluded`, `excluded_unknown` and `gaps` from the inventory and adds `created_at`, `parser_fingerprint` and `metrics`; it has no `reading` field |
| **Executes project code** | Never: syntax parsing on the host |
| **Failure policy** | A failed reading is fatal, and the `os.replace` that publishes leaves any earlier snapshot intact ([ADR](../../adr/2026-12-11-publish-the-snapshot-once-after-two-staged-writes.md)). One file's failure is not: see [Gaps](#gaps) |
| **Fingerprint** | `snapshot_store.logical_digest`: every header field (`created_at` and `metrics` included) and every file entry; the derived `sem_*` tables are not hashed. `build_semantic_store` stores it, computed with `ensure_ascii=False`, as `sem_meta.manifest_digest` |

The lexical search index `retrieval.sqlite` is not written by this step: the callers `snapshot.cmd_write` (unless
`--no-index`), `snapshot._refresh_locked` and `mcp_service` build it beside the snapshot with `retrieval.ensure_index`
([ADR](../../adr/2026-10-27-search-lexically-by-default-and-keep-embeddings-and-the-static-packet-optional.md)). A
failed index leaves the snapshot usable: `mcp_service` emits `index_failed`.

A line over 10,000 characters is indexed once, in the document of its file. The symbols on it keep their name, path
and signature in the index, without that line as their text.

**Example.** `web/vendor/chart.js` is a library squeezed into one line that holds 3,000 functions. Search for a word
written inside it and you get the file. Search for the name of one of its functions and you get that function.

### Contract departures

None: the step matches [`pipeline-contract.md`](../../specs/pipeline-contract.md#the-nine-steps).

## Mechanics

| Module | Role |
|---|---|
| [`daodan/core/snapshot.py`](../../../daodan/core/snapshot.py) | `read_project` (the two writes), `write_reading`, the streaming pass `_SnapshotPass`, `file_entry` |
| [`daodan/core/languages/`](../../../daodan/core/languages/__init__.py) | One adapter per language (`get_adapter`, 17 `SUPPORTED_LANGUAGES`); `_treesitter.py` holds the parsers and the tree walks ([Syntax tree walks](../README.md#syntax-tree-walks), [ADR](../../adr/2026-12-04-pick-syntax-nodes-by-type-with-a-tree-sitter-query.md)) |
| [`daodan/core/symbol_records.py`](../../../daodan/core/symbol_records.py) | A parse result as the snapshot records it: qualified names, line spans, body hashes, signatures (`symbol_spans`) |
| [`daodan/core/parser_identity.py`](../../../daodan/core/parser_identity.py) | `parser_fingerprint` (the reader's own source files and the installed parser packages), `parser_profile` (the backend of one file), `BACKENDS`, `grammar_gaps` |
| [`daodan/core/snapshot_store.py`](../../../daodan/core/snapshot_store.py) | SQLite storage (`SnapshotWriter`, `open_snapshot`), `inventory_digest`, `logical_digest` |
| [`daodan/core/semantic_store.py`](../../../daodan/core/semantic_store.py), [`resolution.py`](../../../daodan/core/resolution.py) | The semantic tables, the resolver (`_Resolver`), symbol digests, `meta_changesets` |
| [`daodan/core/ast_parser.py`](../../../daodan/core/ast_parser.py), [`analyze_file.py`](../../../daodan/core/analyze_file.py) | Not part of the step: a dispatcher over the same adapters (`parse_file`, `parse_content`) and a one-file CLI that uses it |

1. **Two writes.** `snapshot.read_project` stages the inventory in a temporary file beside `out`, runs `write_reading`
   into a second temporary file, seals the semantic store (`build_semantic_store`) and publishes `out` once.
2. **No second walk.** `write_reading` reads the exact file list and languages of the inventory. A file that changed
   on disk since is read as it is and its row corrected. A file the plan puts in no parse node
   (`pipeline.plan.parse_nodes`) is kept as `file-level` with the note `no parse node in the plan`.
3. **Order.** `_SnapshotPass.sources` writes every file except C and C++, which wait for their include context
   (`c_family`, `import_resolution.c_family_contexts`); then the Python files the host interpreter rejected are read
   again (`newer`).
4. **Reuse.** A `previous` snapshot is reusable when its schema, root, target and `parser_fingerprint` match. A file
   then keeps its entry when its bytes, language, parser profile and, for C and C++, include context are the same and
   its status is `parsed`, `file-level` or `parse-skipped`. Between two SQLite snapshots the verified headers are
   copied in bulk.

   No reader takes a snapshot with another `parser_fingerprint` (`store_graph._preflight`): a version of Daodan that
   changes a reader makes the saved ones old. The app reads the commit again into the same run when a person chooses its
   branch or analyzes it again (`MapService.index`, `one_commit`), and the working run does so at its refresh, where every
   file counts as changed (`compare_files`). A published run keeps its snapshot, for the documents written on it.

   **Example.** You analyzed the shop with one version of Daodan, then updated it. You choose the same branch, still at
   the same commit. Daodan reads the files again, and the map opens as after a first analysis.
5. **Symbol deltas.** When the previous semantic store is reused (same `RESOLVER_VERSION`, and its
   `sem_meta.manifest_digest` still equal to its `logical_digest`) and a symbol changed, `meta_changesets` gets one
   row of counts and `meta_changeset_deltas` one row per symbol, with `change_kind` `added`, `removed`,
   `interface_changed`, `effects_changed` or `body_only`.
6. **Parsers** ([ADR](../../adr/2026-11-27-read-source-code-with-tree-sitter-except-sql-and-pl-sql.md)):
   - Python: the standard library's `ast`. A file it rejects, in a folder that states a newer Python
     (`.python-version` or `requires-python`), is parsed by the interpreter `uv` provides for that statement, outside
     the project and for syntax only (`languages/python_newer.py`).
   - Tree-sitter reads JavaScript, TypeScript and TSX, Java, Kotlin, Go, Rust, C# and C/C++.
     The outline and external call categories share the call targets, assembled from the innermost call out.
     The API tables distinguish the name called from its receiver. A match such as `http.Get` suggests a possible
     effect without establishing which library provides the function or whether it ran. Kotlin declaration kinds
     come from keywords and modifiers. The Rust outline and binding resolver share the nodes for imports and
     attributes. Tauri registrations use the names visible at the registration site. Ambiguous bindings and
     unresolved build conditions leave the destination unproven.
   - Vue, Svelte, Astro: `sfc.py` gives the script blocks and the frontmatter to the TypeScript reader and reads Vue
     and Svelte templates with the framework's grammar; an Astro template is not read, and the file's notes say so.
   - Stylesheets and markup: `stylesheet.py` reads CSS, SCSS, Sass, LESS and PostCSS, with a recovery tokenizer
     (`_parse_sheet_recovery`) where the grammar is missing or reports an error, and expands Tailwind's layout
     utilities under `@apply`; `markup.py` reads `<style>` blocks. `.pug`, `.styl` and `.stylus` files have no reader
     and say so in their notes.
   - SQL and PL/SQL: declared regex readers (`sql.py`, `plsql.py`). `sqlglot`, when installed, adds the tables and
     CTEs a SQL statement references.

     **Example.** The shop declares a standalone procedure and a package procedure both named `post`.
     SQL records the position of the standalone name. PL/SQL keeps the first procedure in the package
     and lists the standalone one once, even if its `CREATE` spans two lines.
7. **Status.** Each file entry ends as `parsed`, `file-level`, `parse-error` or `parse-skipped`.
8. **Resolution.** `semantic_store._Resolver.reference` binds a reference when one declaration is in its lexical
   scope (reason `unique-lexical-binding`), through an import with one internal target (`direct-internal-import`), or
   by a rule of `resolution.py`: a method of the receiver's own class or
   project bases (`instance_method`), a Python module attribute (`module_attribute`), a C or C++ function with one
   external definition (`included_definition`). No rule infers a type; the rest stays unresolved with a reason
   ([ADR](../../adr/2026-12-11-resolve-references-lexically-only-when-unambiguous.md)).

   **Example.** `api/orders.py` imports `save_order` and calls it. The import leads to one function, so this step
   links the call. The next line calls `order.save()`. This step does not work out what `order` is, so it leaves that
   call open, with the reason, and step 5 asks the type checker.

## Gaps

Header gaps (the header's `gaps`, added to those of Step 1); the record of a gap is in
[Gaps](../../concepts/gaps.md):

| Kind | Cause |
|---|---|
| `file_unreadable` | A file listed by the inventory can no longer be read: it loses its inventory row |
| `file_too_large` | A file grew past `MAX_FILE_BYTES` since the inventory: it loses its inventory row |

What a file's reading could not do is not a gap record: it is the entry's `status`, its `parser_notes` and its row of
`sem_coverage`.

| Case | `status` | `sem_coverage` |
|---|---|---|
| Over `MAX_PARSE_BYTES` (2,000,000 bytes): hashed, not parsed | `parse-skipped` | `lexical` |
| Tree-sitter grammar not installed: note `grammar unavailable: …`, header `metrics.grammars_unavailable` | `parse-skipped` | `lexical` |
| Parser exception, or bytes that are not UTF-8 | `parse-error` | `lexical` |
| Python syntax error: the definitions closed before the error are kept as symbols, no semantic fact | `parse-error` | `lexical` |
| Tree-sitter syntax error: every fact outside the `ERROR` nodes is kept, with the unread line ranges | `parse-error` | `partial` (`syntax-error`) |
| Stylesheet with a line over `MAX_STYLESHEET_LINE` (10,000 characters): no rule symbols | `file-level` | `lexical` |

**Example.** In `web/cart.ts` and in `api/cart.py` somebody left a line `total =` with nothing after the sign. From
the TypeScript file Daodan keeps the functions above and below that line, and gives its number. From the Python file
it keeps only functions that surely ended above it, and nothing below.

**Example.** `web/catalog.ts` is a list of products, 2.5 MB of code. Daodan records the file and does not parse it, so
its status is `parse-skipped`. You see a file with no functions, which does not mean that it has none. In the same
way, a stylesheet squeezed into one very long line shows no rules.

A reference with no lexical caller never proves dead code: Steps 5 and 7 supply compiler and runtime evidence.

## Handoffs

- [Pipeline orchestration](../services/pipeline-orchestration.md) reads `sem_coverage` (`pipeline.plan.stored`) to
  plan `link_calls`; a missing grammar blocks the analyzers that depend on it (`engine_pass.unparsed`).
- [03](03-recognize-stack.md), [04](04-find-modules.md) and [06](06-find-entry-points.md) bind their records to
  `inventory_digest`, which is the same value on the inventory and on the snapshot.
- [05 · `link_calls`](05-link-calls.md) refuses a store that holds only its inventory and anchors compiler
  occurrences on the snapshot's call sites.
- [06 · `find_entry_points`](06-find-entry-points.md) binds routes to the snapshot's functions.
- [08 · `assemble_graph`](08-assemble-graph.md) derives the `imports` and `calls` edges between modules from the
  symbols.

---

[Reading guide](../../README.md#l3--architecture) · [How does Daodan recognize the technology stack? →](03-recognize-stack.md)
