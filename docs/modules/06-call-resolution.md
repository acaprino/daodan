# Module 06 · Call resolution (`link_calls`)

> **Pipeline position:** Step 6 (`link_calls`, fourth step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../how-daodan-works.md#step-6-of-8--link_calls-resolve-call-targets-with-compilers) · **Module index:** [`docs/modules/README.md`](README.md)

## Responsibility

Resolve every call site and stylesheet reference in the Step 2 snapshot to its target definition using each language's official compiler/type-checker (via SCIP indexes) or CSS dialect compiler. Emit proven edges, uncertain candidates, and typed holes under one language-agnostic evidence model.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `link_calls` (`LinkCalls` in `daodan/core/pipeline/__init__.py`) |
| **Inputs** | Step 2 full `snapshot` (refuses an inventory-only store with `StepFailed`) + Step 4 `premap` |
| **Outputs** | `engine-edges.sqlite` (per-language edges, uncertain candidates, externals, typed holes, coverage) + `engine-report.json` |
| **Executes project code?** | Container for every build-backed indexer (`NEEDS_CONTAINER = True`); `stylesheet` and `scip-python` (on Linux/macOS) run on the host without executing project code |
| **Failure policy** | Fatal on unreadable/inventory-only snapshot; inside the pass, a failed stage does not stop other languages, except an out-of-memory error (`MEMORY_EXHAUSTED`), which halts heavier remaining stages |
| **Freshness** | Skips per analyzer when that analyzer's rows in `engine-edges.sqlite` match the current `logical_digest` |

## Source modules and indexer roster

| File | Role | Status |
|---|---|---|
| [`daodan/core/engine_pass.py`](../../daodan/core/engine_pass.py), [`resolve_edges.py`](../../daodan/core/resolve_edges.py) | Builds `ENGINES` from adapter declarations, runs stages one by one (`run_pass`, `index_stage`), and manages background pass process lifecycle (`ensure_edges`, `edge_state`, `stop_pass`, `reset_pass`) | In `daodan/core/` |
| [`daodan/core/indexers/__init__.py`](../../daodan/core/indexers/__init__.py) | Auto-discovers adapter modules declaring `NAME` and sorts them lightest-first by `(MIN_FREE, NAME)` | Package in `daodan/core/` |
| [`daodan/core/code_graph.py`](../../daodan/core/code_graph.py) | Language-agnostic SCIP protobuf decoder (`Index`), cycle-safe alias/implementation chain walker (`Traversal`), graph builder (`build`), `Snapshot.computed` anonymous-call classifier, store writer, and the digest of each file with everything it imports (`dependency_digests`: one digest per import cycle, a strongly connected component found with Tarjan's algorithm in [`graph_algorithms.py`](README.md#graph-algorithms)) | In `daodan/core/` |
| [`daodan/core/edge_store.py`](../../daodan/core/edge_store.py), [`edge_view.py`](../../daodan/core/edge_view.py) | SQLite persistence for engine edges and unified read view combining lexical references (authority) with engine edges and conflict surfacing | In `daodan/core/` |
| `daodan/core/indexers/components.py`, `python_unbound.py`, `typescript_unbound.js`, `typescript_types.py`, `runtime.py` | Vue (`@vue/language-core` Volar) / Svelte (`svelte2tsx`) translators, Pyright & TypeScript unbound-member diagnostics, isolated `@types` install, and pinned host Node (`v22.23.4`) | Package in `daodan/core/` |

### Analyzers ordered by RAM (`MIN_FREE`)

`indexers.analyzers()` schedules lighter stages first so an OOM in a heavy build never discards cheaper results:

| Order | Analyzer (`NAME`) | Adapter | Version / Tool | `MIN_FREE` | Where it runs |
|---|---|---|---|---|---|
| 1 | `stylesheet` | `indexers/css.py` + `css_*.py` | Sass, Less, Stylus, Tailwind, `css-tree` | 1.5 GiB | Host |
| 2 | `scip-python` | `indexers/python.py` | `@sourcegraph/scip-python` `0.6.8` + Pyright | 1.9 GiB | Host (container on Windows) |
| 3 | `scip-clang` | `indexers/clang.py`, `clang_run.py` | `scip-clang` `v0.4.1` (LLVM 21) | 2 GiB | Container (or Dockerfile stage) |
| 4 | `scip-java` | `indexers/java.py`, `jvm.py` | `scip-java` `0.14.2` (Maven / Gradle) | 2 GiB | Container |
| 5 | `scip-typescript` | `indexers/typescript.py` | `scip-typescript` `0.6.2` (+ Volar / `svelte2tsx`) | 3 GiB | Container |
| 6 | `scip-dotnet` | `indexers/csharp.py` | `scip-dotnet` `0.2.16` (Roslyn / MSBuild) | 4 GiB | Container |
| 7 | `scip-go` | `indexers/go.py` | `scip-go` `v0.2.9` | 4 GiB | Container (or Dockerfile stage) |
| 8 | `scip-kotlin` | `indexers/kotlin.py`, `jvm.py` | `scip-java` `0.14.2` + Kotlin Analysis API | 5 GiB | Container |
| 9 | `scip-rust` | `indexers/rust.py` | `rust-analyzer` `2026-11-09` (`cargo check` + proc macros) | 8 GiB | Container |

## Mechanics

1. `engine_pass` asks `pipeline.plan` which analyzers match the snapshot's languages and skips any language whose files were not parsed (`engine_pass.unparsed`).
2. Each build-backed indexer runs an ecosystem-faithful build inside the container:
   - Python: installs published wheels only into a clean `uv` (`0.11.28`) environment outside the project (stripping `.pth` import lines and `sitecustomize`, never touching `.venv` or executing sdist setup scripts); runs Pyright (`python_unbound.py`) to explain `Any`/`Unknown` holes.
   - TypeScript / JS / Vue / Svelte: restores each lockfile folder (npm/pnpm/Yarn), translates `.vue`/`.svelte` via Volar/`svelte2tsx`, runs `scip-typescript`, then runs `typescript_unbound.js` for `any`/index-signature hole causes.
   - Java / Kotlin: selects the declared JDK (with one-time declared JDK escalation or `RAISE_LEVELS` fallback recorded as `build_edited` if needed); Kotlin adds `KotlinAsk.kt` for cross-module overload disambiguation.
   - C / C++ & Go: reads compile databases from CMake, Meson, Make (under Bear), Autotools, Bazel, or cgo, and reproduces Dockerfile build stages via `docker_build.py` when headers or files only exist inside a Docker build stage.
   - Rust & C#: runs `rust-analyzer scip` (recording failed build scripts/macros as gaps) and `scip-dotnet` per solution/project on the declared `global.json` SDK.
3. `code_graph.py` applies one evidence model across all languages:
   - Tree-sitter locates true call sites (distinguishing `f` called vs `g` passed in `f(g)`).
   - `Traversal` follows SCIP definitions, adapter `hops()`, and `is_implementation` links with cycle protection until reaching a snapshot callable (`confirmed`), an external package symbol (`externals`), an ambiguous candidate (`uncertain` with reason), or a dead end (`holes`).
   - Anonymous/computed calls (`Snapshot.computed`) resolve immediate function literals (`(() => {})()`) and `super()` statically, and classify the rest into typed holes (`call-result`, `element`, `dynamic-import`, `computed-callee`) ready for Step 7.
4. Every language enforces the accounting invariant `sites = answered + holes`. If a stage would leave any snapshot call site unaccounted for, the write aborts rather than saving a corrupted store. Coverage is `complete` only when zero files are missing, zero holes remain, and no call terminates only in a value; otherwise it is `lower-bound`.

## Explicit gaps and edge cases

- Without a container, Go, Rust, C/C++, Java, Kotlin, C#, and TS/JS record `unavailable` with cause and remedy and never execute on the host.
- Unresolved dynamic calls stay as typed holes with compiler diagnostics (`Any`, `#if` uncompiled branch, C++ `extern "C"` scip-clang #544, C# source generators) rather than false guesses.
- Each analyzer reads only its own index; Step 8 surfaces inter-language seams (e.g. Java↔Kotlin, Go↔C, Python↔C/C++) as `APART` / `not-joined`.
- Matching `MEMORY_EXHAUSTED` stops subsequent stages and prints `MEMORY_REMEDY`, while already completed stages stay cached.

## Handoffs

- **Upstream:** [02 · Code Reader](02-code-reader.md), [04 · Module Discovery](04-module-discovery.md), [Dynamic Planner & Router](dynamic-planner.md), [Container & Egress](container-and-egress.md).
- **Downstream:**
  - [07 · Dynamic Observation](07-dynamic-observation.md) closes static holes in `engine-edges.sqlite` with observed runtime edges.
  - [08 · Graph Assembly](08-graph-assembly.md) derives inter-module edges and static HTTP client links from resolved calls.
