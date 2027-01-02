# Step 05 · `link_calls` — Call resolution

[← Find modules](04-find-modules.md) · [L3 · Pipeline 5 of 9](../../README.md#l3--architecture) · [Find entry points →](06-find-entry-points.md)

> **Pipeline position:** Step 5 (`link_calls`, third step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-5-of-9--link_calls-resolve-call-targets-with-compilers) · **Index:** [`docs/architecture/README.md`](../README.md)

## Responsibility

Resolve every call and read the Step 2 snapshot lists, and every stylesheet reference, to the declaration it reaches.
Each language is answered by its official compiler or type checker through a [SCIP](../../concepts/glossary.md)
index, or by the compilers of the stylesheet dialects. The step writes proven edges, uncertain candidates and
typed holes under one evidence model that knows no language
([Resolve calls through one evidence model over SCIP indexes from the official compilers](../../adr/2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md)).
The difference between a gap and a hole is in [Gaps](../../concepts/gaps.md#gap-and-hole).

**Example.** Step 2 left `order.save()` open. The type checker finds that `order` is an `Order`, so the call gets its
arrow to `Order.save`. In another function nothing gives `order` a type. That call stays without an arrow, even if
only one class of the project has a `save`: a matching name proves nothing.

Dependency discovery continues even when [Step 4](04-find-modules.md) returned a full graph. For example,
`indexers.jvm` runs Maven or Gradle with the compiler plugins for `scip-java`. A dependency selected by that
build can appear as an external target even if no manifest named it directly. The edge records the site,
resolver and confidence. The symbol links it to the manager, package and version in `externals` when known.
These references supplement the pre-map. They cannot establish the full set of packages installed during
preparation or which code ran
([dependency ADR](../../adr/2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md)).

For Python, the indexer reports the distributions it found after preparation for each run root. The
map keeps those versions in `installed_libraries` even for packages with no call site. A failed restore
leaves the index available with state `partial` and a cause. The next analysis attempts the restore again.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `link_calls` (`LinkCalls` in `daodan/core/pipeline/__init__.py`) |
| **Reads** | `snapshot` with its files read, and `premap` (units, packages, toolchains, declared hosts) |
| **Writes** | `engine-edges.sqlite` (`EDGE_SCHEMA = 5`; tables `meta`, `edges`, `holes`, `externals`) and `engine-report.json` beside the manifest; each stage's index in `index-cache/<NAME>/` |
| **Executes project code** | Only in Daodan's container (`EXECUTES = "container"`): every analyzer declares `NEEDS_CONTAINER = True`, Python and the stylesheets included. See [Run the analysed project's code only in Daodan's container](../../adr/2026-12-11-run-project-code-only-in-daodans-container.md) |
| **Failure** | Fatal (`WITHOUT = None`) when the store cannot be read, holds only its inventory or lacks a current pre-map. Inside the pass a failed stage stops no other language, except a stage that ran out of memory, which stops the heavier ones after it |
| **Freshness** | Per analyzer, not per step. A stage is skipped when the store is bound to this snapshot (`read_edge_store`: `EDGE_SCHEMA`, `logical_digest`, parser fingerprint, resolver version) and each of its languages' entries is `fresh`, written by the same adapter code and engine pin (`engine_pass.from_source`) under the same pre-map facts (`configured_languages`). A stage that runs reuses its index from `index-cache/` when its inputs are unchanged (`engine_pass._inputs`: the adapter's fingerprint, its options, the manifests and build files, a digest of each file with everything it imports) |

The step guarantees, for each language it writes, the accounting invariant `sites = answered + holes` over all the
calls and reads of the snapshot (`edge_store.language_coverage`). A site the lexical resolver resolved and the store
does not answer counts as answered `lexical`. A store that would break the invariant is not written
(`code_graph.write_store` raises), so no language of that analyzer gets an entry.

For both freshness checks, `engine_pass._model_options` includes a digest of the pre-map's `package_graphs`
from the sources named in the analyzer's `MODELS`. For example, resolving the same Python requirement to
a newer version invalidates the Python edges and cached index. A change to Cargo's graph alone leaves them
valid. The TypeScript and stylesheet stages also track the Node dependency graphs. The cache key covers
all files supplied to an adapter, including TSX files whose class names feed the stylesheet graph. It includes
`pyrightconfig.json` for Python and compiler configuration files for the web analyzers. The languages that
trigger a stage can therefore be a subset of its inputs.

A cache hit requires matching SHA-256 checksums for the stored artifacts, including Python's generated
Pyright configuration and distribution file inventory when available. Missing or damaged files cause a
cache miss. Entries written before checksums were introduced are rebuilt on first use.

Both `engine_pass.run_pass` and a standalone stage (`resolve_edges --engine NAME`) require a current
pre-map before indexing. If the record is missing, corrupt or stale, the caller gets the cause and the
remedy to [resume at Step 4](04-find-modules.md#pre-map-ownership-and-recovery). Index and report
destinations cannot overwrite `premap.json`.

## Mechanics

| Module | Role |
|---|---|
| `engine_pass.py` | Builds `ENGINES` from the adapters' declarations, plans and runs the stages (`pass_plan`, `run_pass`, `index_stage`), keeps the pass's state and lifecycle (`edge_state`, `ensure_edges`, `stop_pass`, `reset_pass`) |
| `resolve_edges.py` | The command line of one stage (`--engine NAME`) and of the detached pass (`--pass`); re-exports the names the adapters use |
| `indexers/` | One adapter per analyzer; `indexers.analyzers()` discovers every module that declares `NAME` |
| `code_graph.py` | Decodes SCIP (`Index`, over `scip_pb2.py`, the compiled `scip.proto`), follows chains (`Traversal`), builds the graph (`build`), writes the store (`write_store`, `write_observed`) |
| `edge_store.py` | The SQLite schema, the binding to the snapshot, each language's coverage |
| `edge_view.py` | The read view every consumer uses instead of opening the store |
| `edge_grading.py` | Grades a position against the snapshot's declarations and gives the byte column of a callee's name |

### Analyzers

`indexers.analyzers()` sorts by `(MIN_FREE, NAME)`, lightest first
([Run analyzers lightest first and stop the heavier ones after an out-of-memory](../../adr/2026-12-11-run-analyzers-lightest-first-and-stop-heavier-ones-after-an-out-of-memory.md)).
`MIN_FREE` is the free memory a stage needs to start. Every analyzer declares `NEEDS_CONTAINER = True`: its tool
runs in Daodan's container, never on the host.

| Order | `NAME` | Adapter | Tool | `MIN_FREE` |
|---|---|---|---|---|
| 1 | `stylesheet` | `indexers/css.py`, `css_*.py`, `css_engines/` | Sass, Less, Stylus, Tailwind, `css-tree` | 1536 MiB |
| 2 | `scip-python` | `indexers/python.py`, `python_prep.py`, `python_unbound.py` | `scip-python` `0.6.8`, [from the owner's fork](../../adr/2027-01-01-install-scip-python-from-the-owners-fork.md), with Pyright `1.1.414` | 1920 MiB |
| 3 | `scip-clang` | `indexers/clang.py`, `clang_run.py` | `scip-clang` `v0.4.1` | 2 GiB |
| 4 | `scip-java` | `indexers/java.py`, `jvm.py` | `scip-java` `0.14.2` | 2 GiB |
| 5 | `scip-typescript` | `indexers/typescript.py`, `components.py`, `typescript_config.js`, `typescript_unbound.js` | `scip-typescript` `0.6.2` (TypeScript, JavaScript, Vue, Svelte) | 3 GiB |
| 6 | `scip-dotnet` | `indexers/csharp.py` | `scip-dotnet` `0.2.16`, [built from the owner's fork](../../adr/2026-12-10-build-scip-dotnet-from-the-owners-fork-at-a-pinned-commit.md) | 4 GiB |
| 7 | `scip-go` | `indexers/go.py` | `scip-go` `v0.2.9` | 4 GiB |
| 8 | `scip-kotlin` | `indexers/kotlin.py`, `jvm.py`, `KotlinAsk.kt` | `scip-java` `0.14.2` with the Kotlin Analysis API | 5 GiB |
| 9 | `scip-rust` | `indexers/rust.py` | `rust-analyzer` `2026-11-09` | 8 GiB |

### The pass

1. **Plan** (`engine_pass.pass_plan`). `pipeline.plan` names the analyzer of each language the snapshot holds. A
   language none of whose files was parsed gets no stage and is `unavailable` (`engine_pass.unparsed`).
2. **Run the stages in order** (`run_pass`), each in its own process (`resolve_edges --engine NAME`). The report is
   rewritten after every stage.
   - A stage whose free memory is below its `MIN_FREE` does not start: it is `failed` with `MEMORY_REMEDY`, and the
     later stages still try.
   - A stage whose log holds a word of `MEMORY_EXHAUSTED` ran out of memory: every stage after it is `failed`,
     «not started», with `MEMORY_REMEDY`. The stages already done stay in the store.

   **Example.** The Python analyzer finishes, then the TypeScript one runs out of memory. The Python arrows stay. The
   Go analyzer, which needs even more memory, is not started. You see TypeScript and Go as `failed`, with the advice
   to close programs, instead of a map that looks complete and has no Go calls.

3. **One stage** (`index_stage`). The adapter takes the project's structure from the pre-map (`module.structure`).
   Before an indexer that builds starts, every host the project declares passes `egress.preflight`; then the stage
   acquires the container engine and runs `module.index` within [the analyzer's time](#time-and-phases). Every
   adapter follows [one rule for what it reads](#what-a-cut-or-failed-run-leaves). The stage publishes
   the cache only after the graph passes validation and the store is written. Any gap of `INCOMPLETE_GAP_KINDS`
   (`analyzer_strategy.py`) makes its languages `partial`: they are shown, never cached, and asked again. A snapshot
   replaced while the indexer worked ends the stage: its index describes other files.
4. **Build the graph** (`code_graph.build`), the same for every language:
   - The sites are the calls and reads of `sem_references`.
   - `Traversal` follows the definitions the index states, the adapter's `hops()` and `is_implementation` links,
     with cycle protection and no step limit. It ends on a function, method or class of the snapshot
     (`project-callable`), an external symbol (`external`, its package in `externals`), a project value
     (`project-value`), a namespace, or a dead end.
   - The end's class is the edge's `verdict`. Its `confidence` is `confirmed`, `uncertain` (an adapter's `refine`
     marks it, with its candidates) or `observed` (written by Step 7).
   - Indexers count a column in UTF-16 or UTF-32 units and the snapshot in bytes. Each line is read once for the whole
     graph (`code_graph._wide`), so its length does not matter.

     **Example.** The shop keeps a copy of its built frontend: one line of a megabyte, with an accented letter in it. Its
     graph takes as long as that of the same program written on many lines. Daodan used to read the line again from its
     start for every name on it, and the analysis ended at its time limit with no map.
   - A call whose callee has no name is read from its expression (`Snapshot.computed`): a function literal called
     where it is written is a certain edge, `super()` reaches the constructor the index names, and every other is a
     hole of its class.
5. **Coverage** (`edge_store.language_coverage`). A language is `complete` when no file is missing or unread, no
   site is a hole and no call ends only in a value; otherwise it is `lower-bound`.

   **Example.** The report says `lower-bound` for Python: the map has at least these arrows, and there may be others,
   because a call was left open or a file could not be read. A function that no arrow reaches may still have a caller.
   `complete` appears only when nothing was left open.

#### Time and phases

One analyzer has four hours in its containers (`engine_pass.TIME_LIMIT`, `container.StageTime`), beside each phase's own
limit. Where each unit has container runs of its own (Python projects, Java and Kotlin builds), each one still to do gets
an equal part of what is left, and its preparation leaves time for its execution. Where the units share one run (Go, Rust,
C#, C and C++), they take the time in order. The seconds a connection waits for the person are not counted. Reading the
index and writing the graph happen outside the containers and are measured, not limited.

**Example.** The shop has two Python services. The first asks for a package from a host that never answers. Its install
is cut, its files are indexed with what was installed, and the second service keeps its own half of the time. The map
says which install was cut.

`engine-report.json` lists under `phases` what each phase took and how it ended, with `graph` and `store` for Daodan's own
work. The same line goes to `engine-pass.log` as the phase ends, and one as `graph` or `store` starts, so a pass stopped
from outside has said where it was.
[The benchmark](../../../benchmarks/scip-indexing/README.md) shows how to read them.

#### What a cut or failed run leaves

A run ends in one of four ways, and the adapters follow
[one rule](../../adr/2027-01-01-read-an-index-only-when-its-own-indexer-ended.md):

| Run | What is read |
|---|---|
| `done`: the script ended, with any exit code | The index of each indexer that ended well. C and C++ also keep the index of a scip-clang that ended with an error code, with an `analysis_failed` gap, and Kotlin that of a build that ended with an error, with a `build_failed` gap |
| `timeout`: the container was cut | The index of each indexer that had ended with code 0 before the cut, and Kotlin's as above when the preparation had made it |
| `failed`: the preparation, the engine or the copy of the outputs failed | Nothing: a file may be half copied |
| `gap`: the engine cannot run | Nothing |

One index that cannot be read, or one document outside the checkout, costs only itself (`GraphBatch.unread`).

**Example.** The shop has three Go modules, and the analysis is cut while scip-go works on `tools`. The calls of the two
finished modules stay on the map, Go is `partial`, and a gap says that `tools` was cut off at its time limit.

**Example.** The shop's Maven build has Java and Kotlin. Its Java is indexed, and the step that adds the Kotlin runs out of
disk. The Java calls stay on the map. Java is `partial`, and a `build_failed` gap names that step and its error.

**Example.** scip-dotnet finishes the shop's solution, but the disk fills while the results are copied out. Daodan reads
none of them and says that the copy failed.

The [implementation decision](../../adr/2026-12-21-separate-call-declarations-from-implementation-evidence.md)
uses the coverage of the language that supplied the static edges. For a known contract,
`declaration_id` keeps the definition. An unresolved choice preserves the supported
`implementation_candidates` and the reason in `implementation_gap`. A single remaining
implementation in a partial index cannot settle the choice. Nor can one of a contract that belongs to a package:
the call stays `external`, with that implementation as its candidate.

**Example.** The shop calls `gateway.charge(order)` on the interface `PaymentGateway`, and the project has a card
gateway and a cash gateway. The arrow goes to the interface, with the two as candidates. If Daodan could read only the
card gateway, it would still not say that every payment goes by card.

What each adapter adds:

- **Python**: a wheel-only virtualenv built in the container with pinned `uv` (`--only-binary :all:`, `.pth` import
  lines and `sitecustomize` removed), then `scip-python`. Without a lock, Poetry Core converts registry
  constraints to PEP 508. Local, VCS and custom-source dependencies stay out of public registry requests.
  For each `uv.lock` among its inputs, a successful run records the selected interpreter's PEP 508
  environment in `uv_targets`. The [dependency check](../services/security.md) uses it only with the
  same snapshot and index. A fallback interpreter or a missing probe leaves the universal view in place.
  Where scip-python is silent for three minutes, or ends with an error, it runs once more without the type stubs of the
  installed packages ([when and why](../../reference/build-tools/families/python.md#the-index-step-5)).
  Pyright checks up to 16 member positions in flight, matching responses by request ID. A batch that
  exceeds 120 seconds, or a pass over 15 minutes, stops the checker. The stage retains usable SCIP edges, marks
  `checker_not_run` and retries on the next pass. Diagnostics explain `Any` and `Unknown` holes
  ([Install Python environments with pinned uv, and never run pip](../../adr/2026-11-28-install-python-environments-with-pinned-uv-and-never-run-pip.md)).
- **Stylesheets**: the pinned Node parsers of `css_engines/` run together in one container run, and again for the
  sheets an `@import` adds. The project's Tailwind runs in a container of its own. An engine that gives no answer is an
  `analysis_failed` gap and the others' answers stay. An unresolved local plugin produces a hole. The adapter writes store rows directly.
  The adapter receives every supported snapshot file, including bundled scripts, markup, components and sheets.
  `StylesheetStrategy` passes the `vendored` label separately. A reference to a bundled declaration keeps its
  source location and records an external checkout dependency. The banner or folder may supply a package and
  version (`sheet_package`). Unknown fields stay unknown. References inside the dependency are resolved by the
  same parsers. Changing only the label preserves the links and changes the cached origin information.
  The label alone establishes neither ownership nor runtime use. Step 9 continues to consume recorded package
  facts. A checkout label alone cannot establish a package ecosystem, installation or advisory match.
- **TypeScript, JavaScript, Vue, Svelte**: `.vue` files are translated with `@vue/language-core` before the indexer;
  Vue source maps preserve the original UTF-16 offsets across CRLF line breaks.
  `scip-typescript` reads `.svelte` through `svelte2tsx`. `typescript_unbound.js` names the cause of `any` holes
  ([Lay out Yarn Plug'n'Play projects in node_modules only for the index](../../adr/2026-12-10-lay-out-yarn-plug-n-play-in-node-modules-only-for-the-index.md)).
- **Java, Kotlin**: the JDK the build declares; an index made after raising its level says so in a `build_edited`
  gap. Kotlin adds `KotlinAsk.kt`, which asks the Kotlin Analysis API
  ([Take Gradle and Maven only from verified official distributions](../../adr/2026-12-23-verify-gradle-and-maven-wrappers-and-resolve-unwrapped-builds.md)).
- **C, C++, Go**: compile databases from CMake, Meson, Make under Bear, Bazel and cgo; a build that exists only
  inside a Dockerfile stage is replayed (`docker_build.py`,
  [Widen the Dockerfile stage replay only with an indexer that reads it](../../adr/2026-12-06-widen-dockerfile-stage-replay-only-with-an-indexer-that-reads-it.md)).
- **Rust, C#**: `rust-analyzer` after `cargo check` with build scripts and procedural macros; `scip-dotnet` on the
  SDK `global.json` declares.

### Reading the store

`edge_view.load_edge_view` gives one answer per reference: the store's rows when it has any (a hole is no answer),
else the lexical resolver
([Resolve references lexically only when unambiguous](../../adr/2026-12-11-resolve-references-lexically-only-when-unambiguous.md)).
Where the two disagree the store wins and the difference is counted in `coverage.lexical_disagreements`. A caller
may replace the lexical target of a reference (`lexical_overrides`): that target stays, and `conflicts` lists each
such reference for which the store names another target. An observed end answers only a reference neither of them
answers.

## Gaps

**Example.** A shop's private setting appears as a byte sequence in a library symbol. The
original binary stays withheld. An unrelated local document can still establish a read
without revealing that setting.

For Python and TypeScript, the [SCIP output rule](../../adr/2027-01-01-keep-only-complete-safe-scip-records.md)
allows a separate, rechecked index of complete surviving records. A successful recovery is
partial, even when the tool exited successfully. It cannot populate the complete-index cache.

The pass emits each gap as a `gap` event of `link_calls` and keeps it in the stage's entry of
`engine-report.json`. A stage that cannot run is said with `analyzer.unavailable` or a failed `analyzer.finished`.

| Kind or state | Cause |
|---|---|
| state `unavailable` | No container engine (the build runs only in a container), the snapshot parsed no file of the language, or the stage's module cannot be imported; the event carries what to install |
| state `failed` | Not enough free memory, a stage after an out-of-memory, a stage that ended without a report, or a store that would break `sites = answered + holes` |
| `approval_required` | A host the project declares that nobody decided: the stage does not start (`egress.preflight`). Where a person can answer, the stage waits for the answer instead. Also a run of the stage that asked for a host nobody decided (`egress.approval_gap`) |
| `host_denied` | A run of the stage reached a host the person refused, or an allowed host whose connection the proxy refused (`egress.requests`) |
| `host_unreachable` | A failed restore names a declared host it could not reach (`preparation.unreached`) |
| `build_not_indexed` | A build, unit or run of the indexer gave no index while another kept the language fresh |
| `library_types_unread` | The Python index was made without the packages' type stubs |
| `time_limit_reached` | The time of an analyzer or of one of its phases ended, with the phase named ([Time and phases](#time-and-phases)) |
| `scip_records_withheld` | Protected documents or external symbols were excluded from a derived index |
| `language_not_indexed` | The index holds none of a language's files while another language of the same analyzer is fresh |
| `build_edited` | The index was made on a build Daodan edited: a raised Java level or a root pom without its compiler plugin's settings (`jvm.edited`), a Yarn Plug'n'Play project laid out in `node_modules` |

Examples are in [Gap kinds](../../reference/gap-kinds.md#link_calls) (`build_not_indexed`, `language_not_indexed`) and
in [Gaps](../../concepts/gaps.md#network-refusals) (`approval_required`, `host_denied`).

The holes are rows of the `holes` table, not gaps. Their classes are `code_graph.HOLES`: `no-position`,
`no-document`, `no-occurrence`, `dangling-local`, `undefined-project-symbol`, `cycle` for a named site, and
`call-result`, `element`, `computed-callee`, `super-call`, `dynamic-import` for a callee with no name. An adapter
may give a cause of its own, such as scip-clang's `extern "C"` hole
([Declare scip-clang's `extern "C"` gap instead of building a patched indexer](../../adr/2026-11-16-declare-the-scip-clang-extern-c-gap-instead-of-building-a-patched-indexer.md),
tracked in [`upstream-gaps.md`](../../upstream-gaps.md)). A site answered only by dead ends counts as the hole
`dead-end`.

Each analyzer reads only its own index, so a call between two separately indexed languages is not resolved here;
Step 8 reports it as `not-joined`.

## Handoffs

- [09 · `check_dependencies`](09-check-dependencies.md) reads installed Python distributions directly from the
  validated index metadata. A missing HTTP link cache has no bearing on the installed packages.

- [07 · `run_and_observe`](07-run-and-observe.md) plans an observer only for a language with a fresh graph and
  writes observed edges into the same store (`code_graph.write_observed`), which close holes.
- [08 · `assemble_graph`](08-assemble-graph.md) derives the `calls` edges between modules and the HTTP client calls
  from the resolved edges, and reports each language's missing files and seams.
- Every other reader goes through `edge_view`. The artifacts are described in
  [Data model](../../concepts/data-model.md#the-artifacts).
- Upstream: [02 · `read_code`](02-read-code.md), [04 · `find_modules`](04-find-modules.md),
  [Pipeline orchestration](../services/pipeline-orchestration.md),
  [Container & Egress](../services/container-and-egress.md).

---

[Reading guide](../../README.md#l3--architecture) · [Where can a request enter the code? →](06-find-entry-points.md)
