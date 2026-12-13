# Collect dependencies during module discovery and indexing

- **Status:** Accepted
- **Date:** 2026-12-13

## Context

A manifest can declare a version range even when the build fails. A lockfile may cover several platforms, and a
build script can add dependencies only for the target it configures. A compiler can identify the package behind
a reference even when the project never names that package directly. No single file or tool answers all three
questions about what the project requests, what the build selects and what the code references.

## Decision

Collect dependency evidence in both `find_modules` and `link_calls` for every applicable unit. Each expert uses
the project's own tools and keeps all the evidence they provide for its scope. A successful first pass never
disables discovery in the second.

Reuse the sited declarations from Step 3 whenever the recorded scanner ran with the expected version.
An imprecise declaration can corroborate a precise one only when the match is unique. Preserve groups,
targets, aliases, markers, direct constraints and conflicting versions in their own evidence. A local
edge applies within the package ecosystem and manifest that reported it. It cannot suppress an external
alternative in a different condition. A lock records resolution, an installed tree records presence,
and only the index or an observation establishes actual use.

Share parsed static units inside a single inventory. Persist the digest of the evidence consumed by
the graph so that changing a workspace or retrying a failed model invalidates the old projection.
The [source matrix](../../benchmarks/box-context/dependency-sources/build-units-audit.md) records
the data that would be lost by removing the remaining readers.

- **Module discovery (step 4).** Build the pre-map from maintained readers and the build tools' own models.
  Keep units, workspaces, toolchains, commands and services alongside dependencies. Preserve project references
  and package declarations with their original constraints and sites. Ask the tools for their models in the
  container even when declarations are available. Keep the resolved graphs they return, including direct and
  transitive relationships, versions and conditions where supplied. In `daodan/core/premap/`, `packages` and
  `package_graphs` are separate facets. `technologies.derive` associates declarations and reachable resolutions
  with modules as `libraries` and `resolved_libraries`. The npm reader also reports installations in Kiri
  and records a registry tag separately from the observed release.
- **Indexing (step 6).** Start from the pre-map. Each analyzer prepares its environment and lets the native
  tools resolve the inputs of the actual build or index, including dependencies introduced by configuration,
  plugins or generated code. Collect the build tool's resolution where it exposes one, including packages
  absent from the pre-map. Keep the compiler's evidence of references separately.
  `engine_pass.index_stage` runs the adapter. `code_graph.write_store` records external symbols with their
  reference sites, resolver and confidence in `engine-edges.sqlite`, with package coordinates in `externals`
  when available. `edge_store.language_coverage` counts the sites per package.
  The Python indexer also records distributions found in each restored environment under
  `indexer.installed_packages`. The map and project revisions keep these as `installed_libraries` on the
  owning module, with the run root and producer. Installation alone creates no reference.
  `engine_pass.indexed_dependencies` supplies step 9 with the current distributions and referenced external
  coordinates, retaining the indexed file and producer. A partial producer leaves an explicit coverage gap.
- Keep the evidence for each fact with its producer. A requirement, a selected version and a reference in the
  code can coexist. Use the tool's graph to establish a transitive path. A reference alone establishes
  neither directness nor execution. Retain the earlier evidence and report the cause when a source fails or
  returns a partial answer.
- Reuse an analyzer's edges and index only while the native resolutions it depends on still match.
  `engine_pass._model_options` binds both to the graphs supplied by that analyzer's `MODELS`. A changed
  resolution can require a new index even when the manifest itself is unchanged. The live map and observed
  controls follow that resolution too. A failed model is retried on the next analysis with a runner.
  An incomplete restore leaves usable evidence with state `partial` and the next pass retries it.
- Daodan delegates recognition and resolution to maintained tools. A pre-map adapter states `NAME`, `VERSION`
  and `RANK`. A source with `run(context)` reads files on the host without executing project code. A source
  with `commands(context)` describes commands for `container_runner` and reads the answers with `read`.
  All model, restore and build commands run only in Daodan's container.
- `premap.join` keeps one entry per `IDENTITY` key and all sources that state it. For conflicting fields,
  `RANKS` gives precedence in the order `model`, `reader`, `scanner`, then `SOURCES` order breaks ties.
  The entry's `conflicts` keeps the other values and their sources.

## Alternatives considered

- Defer all resolution to the analyzer. This discards graphs available before indexing and leaves gaps when an
  analyzer cannot run.
- Stop at the pre-map. This misses dependencies selected only when the build runs for a specific configuration.
- Write a resolver or rely on a single scanner. Scanners lack build units and source sets, and a custom resolver
  would have to duplicate each tool's rules.

## Consequences

- Coverage depends on the tool. Cargo, Bazel, Poetry, uv and CMake with Conan or vcpkg can supply package graphs
  during module discovery. Indexing can reveal additional external references. Step 6 has no common inventory
  of everything a build restores. A plugin that no source file references requires evidence from the build
  tool itself. An absent reference leaves its use unknown.
- With `fast_scan=True`, readers give an initial map. Without a runner a command is `not_run` with a
  `model_not_run` gap. A full pass can complete the model in the container. A failed source (`source_failed`),
  including one that states an unknown facet, leaves the other sources' facts intact.
- Build-tool recognition has two owners. `daodan/data/build-tools.json` gates the sources it names. Other sources
  look for their own files on every project, a departure from the single stack recognizer.
- Model commands reach the network through the egress proxy. An unapproved host waits for approval.
  Analysis builds do not enable the optional execution of tests and applications in `run_and_observe`.

## Evidence

- [Pre-map tools survey](../research/stack-project-model-tools.md)
- [Module discovery](../architecture/steps/04-find-modules.md) and [call resolution](../architecture/steps/06-link-calls.md)
- [Cargo workspace resolution and fallback](../../tests/test_cargo_resolution.py)
- [Reindexing after a changed uv resolution](../../tests/test_codebase_map_premap_uv_pip.py)
- [Declared and resolved versions](../../tests/test_resolved_dependency_view.py)
- [External packages and resolver provenance](../../tests/test_codebase_map_edge_view.py)
- [Tool coverage benchmarks](../../benchmarks/tool-coverage/README.md)

## Related

[Step 9](../architecture/steps/09-check-dependencies.md) checks those records after collection. A disabled
observer leaves the recorded installations available to that check.

- [Recognize the stack only with the pinned stack-analyser fork, first, from the inventory alone](2026-11-27-recognize-the-stack-only-with-the-stack-analyser-fork-from-the-inventory-alone.md)
- [Install the most specific version of each declared toolchain, with mise, in the container](2026-12-12-install-the-most-specific-declared-toolchain-version-with-mise.md)
- [Run the analysis as nine steps with one owner per fact](2026-12-13-run-the-analysis-as-nine-steps-with-one-owner-per-fact.md)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Approve every other host in the App, holding the connection, or for one analysis by an explicit command-line flag](2026-12-12-approve-other-hosts-in-the-app-holding-the-connection-or-for-one-analysis-by-a-flag.md)
