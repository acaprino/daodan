# Step 06 · `link_calls` — Call resolution

> **Pipeline position:** Step 6 (`link_calls`, fourth step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-6-of-8--link_calls-resolve-call-targets-with-compilers) · **Index:** [`docs/architecture/README.md`](../README.md)

## Responsibility

Resolve every call site and stylesheet reference in the Step 2 snapshot to its target definition using each language's official compiler/type-checker (via SCIP indexes) or CSS dialect compiler. Emit proven edges, uncertain candidates, and typed holes under one language-agnostic evidence model.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `link_calls` (`LinkCalls` in `daodan/core/pipeline/__init__.py`) |
| **Inputs** | Step 2 full `snapshot` (refuses an inventory-only store with `StepFailed`) + Step 4 `premap` |
| **Outputs** | `engine-edges.sqlite` (`EDGE_SCHEMA = 5`; tables `meta`, `edges`, `holes`, `externals`: per-language edges, uncertain candidates, externals, typed holes, coverage) + `engine-report.json`; the index of each stage is kept in `index-cache/<NAME>/` |
| **Executes project code** | Container for every analyzer (`NEEDS_CONTAINER = True`): all 9 analyzers (including `scip-python` via `python_prep.py` and `stylesheet` via container-batched `node_runner` + `tailwind_runner`) run exclusively inside Daodan's container via `SandboxSession` and `egress.preflight`, never on the host |
| **Failure policy** | Fatal on unreadable/inventory-only snapshot; inside the pass, a failed stage does not stop other languages, except an out-of-memory error (`MEMORY_EXHAUSTED`), which halts heavier remaining stages |
| **Freshness** | An analyzer is skipped when the store is bound to this snapshot (`read_edge_store`: `EDGE_SCHEMA`, `logical_digest`, parser fingerprint, resolver version) and each of its languages' entries is `fresh`, written by the same adapter code and engine pin (`from_source`) and under the same pre-map facts (`configured_languages`). A stage that does run reuses its index from `index-cache/` when its inputs are unchanged (`engine_pass._inputs`: the adapter, its options, the manifests and build files, the files' dependency digests). A contract with an `approval_required` or `host_denied` gap is never kept |

## Source modules and catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/engine_pass.py`](../../../daodan/core/engine_pass.py), [`resolve_edges.py`](../../../daodan/core/resolve_edges.py) | Builds `ENGINES` from adapter declarations, runs stages one by one (`run_pass`, `index_stage`), and manages background pass process lifecycle (`ensure_edges`, `edge_state`, `stop_pass`, `reset_pass`) | In `daodan/core/` |
| [`daodan/core/indexers/__init__.py`](../../../daodan/core/indexers/__init__.py) | Auto-discovers adapter modules declaring `NAME` and sorts them lightest-first by `(MIN_FREE, NAME)` | Package in `daodan/core/` |
| [`daodan/core/code_graph.py`](../../../daodan/core/code_graph.py) | Language-agnostic SCIP protobuf decoder (`Index`), cycle-safe alias/implementation chain walker (`Traversal`), graph builder (`build`), `Snapshot.computed` anonymous-call classifier, store writer, and the digest of each file with everything it imports (`dependency_digests`: one digest per import cycle, a strongly connected component found with Tarjan's algorithm in [`graph_algorithms.py`](../README.md#graph-algorithms)) | In `daodan/core/` |
| [`daodan/core/edge_store.py`](../../../daodan/core/edge_store.py), [`edge_view.py`](../../../daodan/core/edge_view.py) | SQLite persistence for engine edges, and the read view that gives one answer per reference: the edge store's rows when it has any (a hole is no answer), else the lexical resolver, which is the floor. Where the two disagree the store wins and the difference is counted (`coverage.lexical_disagreements`); `conflicts` lists only lexical targets a caller overrides; an observed end answers only where neither does | In `daodan/core/` |
| `daodan/core/indexers/components.py`, `python_unbound.py`, `typescript_unbound.js`, `typescript_types.py`, `runtime.py` | Vue (`@vue/language-core` Volar) translator and Svelte through scip-typescript's own `svelte2tsx`, Pyright & TypeScript unbound-member diagnostics, isolated `@types` install, and pinned host Node (`v22.23.4`) | Package in `daodan/core/` |

### Analyzers ordered by RAM (`MIN_FREE`)

`indexers.analyzers()` schedules lighter stages first so an OOM in a heavy build never discards cheaper results:

| Order | Analyzer (`NAME`) | Adapter | Version / Tool | `MIN_FREE` | Where it runs |
|---|---|---|---|---|---|
| 1 | `stylesheet` | `indexers/css.py` + `css_*.py` | Sass, Less, Stylus, Tailwind, `css-tree` | 1.5 GiB | Container |
| 2 | `scip-python` | `indexers/python.py`, `python_prep.py` | `@sourcegraph/scip-python` `0.6.8` + Pyright | 1.9 GiB | Container |
| 3 | `scip-clang` | `indexers/clang.py`, `clang_run.py` | `scip-clang` `v0.4.1` (LLVM 21) | 2 GiB | Container (or Dockerfile stage) |
| 4 | `scip-java` | `indexers/java.py`, `jvm.py` | `scip-java` `0.14.2` (Maven / Gradle) | 2 GiB | Container |
| 5 | `scip-typescript` | `indexers/typescript.py` | `scip-typescript` `0.6.2` (+ Volar / `svelte2tsx`) | 3 GiB | Container |
| 6 | `scip-dotnet` | `indexers/csharp.py` | `scip-dotnet` `0.2.16` (Roslyn / MSBuild) | 4 GiB | Container |
| 7 | `scip-go` | `indexers/go.py` | `scip-go` `v0.2.9` | 4 GiB | Container (or Dockerfile stage) |
| 8 | `scip-kotlin` | `indexers/kotlin.py`, `jvm.py` | `scip-java` `0.14.2` + Kotlin Analysis API | 5 GiB | Container |
| 9 | `scip-rust` | `indexers/rust.py` | `rust-analyzer` `2026-11-09` (`cargo check` + proc macros) | 8 GiB | Container |

## Mechanics

1. `engine_pass` asks `pipeline.plan` which analyzers match the snapshot's languages and skips any language whose files were not parsed (`engine_pass.unparsed`).
   - Each stage runs in its own process (`resolve_edges --engine NAME`).
   - `MIN_FREE` is also a start condition: a stage whose free memory is below it does not start (`failed`, with `MEMORY_REMEDY`), and that alone does not stop the later ones.
   - Before an indexer that builds in a container starts, every host the project declares passes `egress.preflight`: an undecided host stops the stage with `approval_required` (where a person can answer, the stage waits for the answer instead).
2. Every analyzer runs inside Daodan's container (`NEEDS_CONTAINER = True`):
   - Python (`indexers/python.py`, `python_prep.py`): inside the container behind Daodan's egress proxy, pinned `uv` (`0.11.28`) builds an inert wheel-only virtualenv (`--only-binary :all:`, stripping `.pth` import lines and `sitecustomize`), then `scip-python` and Pyright (`python_unbound.py`) index the project and explain `Any`/`Unknown` holes.
   - Stylesheets (`indexers/css.py`): inside the container (`SandboxSession`), pinned Node parsers (`css_engines/`) run in a single batched container call, and `css_typescript.js`, `css_tailwind.js`, and `css_packages.js` share the same container lease.
   - TypeScript / JS / Vue / Svelte: restores each lockfile folder (npm/pnpm/Yarn/Bun), translates `.vue` via Volar before the indexer, runs `scip-typescript` (which turns `.svelte` into TypeScript itself with its own `svelte2tsx`), then runs `typescript_unbound.js` for `any`/index-signature hole causes.
   - Java / Kotlin: selects the declared JDK (with one-time declared JDK escalation or `RAISE_LEVELS` fallback recorded as `build_edited` if needed); Kotlin adds `KotlinAsk.kt` for cross-module overload disambiguation.
   - C / C++ & Go: reads compile databases from CMake, Meson, Make (under Bear), Autotools, Bazel, or cgo, and reproduces Dockerfile build stages via `docker_build.py` when headers or files only exist inside a Docker build stage.
   - Rust & C#: runs `rust-analyzer scip` (recording failed build scripts/macros as gaps) and `scip-dotnet` per solution/project on the declared `global.json` SDK.
3. `code_graph.py` applies one evidence model across all languages:
   - The sites are the calls and reads the snapshot lists (`sem_references`, from Step 2, which tells `f` called from `g` passed in `f(g)`).
   - `Traversal` follows SCIP definitions, adapter `hops()`, and `is_implementation` links with cycle protection until reaching a function, method or class of the snapshot (`project-callable`), an external symbol (`external`, its package in `externals`), a project value, a namespace, or a dead end (a hole).
   - The end of the traversal is the edge's `verdict`; `confirmed` / `uncertain` / `observed` is its `confidence`, and an adapter's `refine` may mark an edge `uncertain` with its candidates.
   - Anonymous/computed calls (`Snapshot.computed`) resolve immediate function literals (`(() => {})()`) statically and `super()` where the index names the parent constructor, and classify the rest into typed holes (`call-result`, `element`, `dynamic-import`, `super-call`, `computed-callee`) ready for Step 7.
   - A named site without an answer is a hole of class `no-position`, `no-document`, `no-occurrence`, `dangling-local`, `undefined-project-symbol`, `cycle` (`code_graph.HOLES`), or the adapter's own cause.
4. Every language enforces the accounting invariant `sites = answered + holes` over all the calls and reads (a site the store does not answer and the lexical resolver resolved counts as answered `lexical`). A violation fails the whole stage: nothing is written for any language of that analyzer.
5. Coverage is `complete` only when zero files are missing, zero files are unread, zero holes remain, and no call terminates only in a value; otherwise it is `lower-bound`.

## Explicit gaps and edge cases

- Without a container, every analyzer (`scip-go`, `scip-rust`, `scip-clang`, `scip-java`, `scip-kotlin`, `scip-dotnet`, `scip-typescript`, `scip-python`, `stylesheet`) records `unavailable` with cause and remedy and never executes on the host.
- Unresolved dynamic calls stay as typed holes with compiler diagnostics (`Any`, `#if` uncompiled branch, C++ `extern "C"` scip-clang #544, C# source generators) rather than false guesses.
- Each analyzer reads only its own index; Step 8 surfaces inter-language seams (e.g. Java↔Kotlin, Go↔C, Python↔C/C++) as `APART` / `not-joined`.
- Matching `MEMORY_EXHAUSTED` stops subsequent stages, each `failed` with `MEMORY_REMEDY` as its remedy, while already completed stages stay cached.

## Handoffs

- **Upstream:** [02 · `read_code`](02-read-code.md), [04 · `find_modules`](04-find-modules.md), [Pipeline orchestration](../services/pipeline-orchestration.md), [Container & Egress](../services/container-and-egress.md).
- **Downstream:**
  - [07 · `run_and_observe`](07-run-and-observe.md) closes static holes in `engine-edges.sqlite` with observed runtime edges.
  - [08 · `assemble_graph`](08-assemble-graph.md) derives inter-module edges and static HTTP client links from resolved calls.
