# Architecture decision records

An ADR records one decision of Daodan: the forces behind it, the rule in force and the code that carries it, the
options rejected, what follows and the evidence. The rest of the documentation describes the system as it is; the
reasons live here.

## Rules

- One decision per ADR.
- An ADR is not rewritten when its decision changes. The change is a new ADR that supersedes the old one: the old
  ADR's status becomes «Superseded by» or «Accepted, partially superseded by» with a link to the new one, and each
  lists the other under Related. A dated note inside an old ADR is never the way to record a change.
- File name: `YYYY-MM-DD-<english-kebab-slug>.md`, where the date is the decision date. Slugs are unique and carry no
  id.
- Date: the decision date the sources state. Where they state none, the date the ADR was recorded, followed by
  «(recorded; the sources state no decision date)».
- English. Code identifiers and stored Italian enum values stay verbatim, in backticks.

## Status values

- **Accepted**: in force.
- **Proposed**: described and not yet accepted; the code does not carry it, or carries only the part the ADR says.
- **Superseded by** a later ADR: no longer in force.
- **Accepted, partially superseded by** a later ADR: in force except for the part the later ADR replaces.

## Template

```markdown
# <Title as a decision, e.g. "Run project code only in Daodan's container">

- **Status:** Accepted | Proposed | Superseded by [<title>](<file>) | Accepted, partially superseded by [<title>](<file>)
- **Date:** YYYY-MM-DD

## Context
(the forces and the problem, as they stood when deciding; no step ids, no commit hashes)
## Decision
(what is decided, stated as the rule in force; name the code that carries it: path and symbol)
## Alternatives considered
(each rejected option with the one-line reason; "None recorded." if none)
## Consequences
(what follows, including accepted limits and gaps)
## Evidence
(links to benchmarks/<name>/README.md, docs/research/*.md, docs/upstream-gaps.md, relative links from docs/adr/)
## Related
(links to related ADRs, one per line; a supersede is marked "partially supersedes this decision" or "partially
superseded by this decision". Omit the section if none.)
```

## Index

### Isolation and execution

| Date | Decision | Status |
| --- | --- | --- |
| 2026-11-27 | [Open only package registries and toolchain hosts without asking](2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md) | Accepted |
| 2026-11-27 | [Use Daodan's own zero-dependency egress proxy](2026-11-27-use-daodans-own-zero-dependency-egress-proxy.md) | Accepted |
| 2026-11-28 | [Approve every other host only in the App, holding the connection like a PC firewall](2026-11-28-approve-other-hosts-only-in-the-app-holding-the-connection.md) | Accepted, partially superseded |
| 2026-11-28 | [Keep each stated command with its source and author, and trust only the person's own](2026-11-28-keep-each-stated-command-with-its-author-and-trust-only-the-persons-own.md) | Accepted |
| 2026-11-28 | [Keep network answers in the project's `.daodan`, applied only from their author](2026-11-28-keep-network-answers-in-the-project-file-trusted-only-from-their-author.md) | Accepted |
| 2026-11-28 | [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md) | Accepted |
| 2026-11-28 | [Reuse an observation run that reached its end, and retry the ones the environment failed](2026-11-28-reuse-an-observation-run-that-reached-its-end.md) | Accepted |
| 2026-11-28 | [Run ZAP as a passive proxy of the exploration, and leave active scanning out](2026-11-28-run-zap-as-a-passive-proxy-of-the-exploration.md) | Proposed |
| 2026-11-28 | [Run project commands for observation only when the person asks](2026-11-28-run-project-commands-for-observation-only-when-the-person-asks.md) | Accepted |
| 2026-11-28 | [Start Compose services from the resolved model in Daodan's pod](2026-11-28-start-compose-services-from-the-resolved-model-in-daodans-pod.md) | Accepted |
| 2026-11-29 | [Pass access barriers the project's way first, then with test credentials kept in the system keyring](2026-11-29-pass-access-barriers-the-projects-way-first-then-with-test-credentials-in-the-keyring.md) | Proposed |
| 2026-11-30 | [Detect login walls in the exploration from standard signals, without a model or word lists](2026-11-30-detect-login-walls-from-standard-signals-without-a-model.md) | Accepted |
| 2026-11-30 | [Run the rootless BuildKit daemon unconfined, as a documented exception](2026-11-30-run-the-rootless-buildkit-daemon-unconfined-as-a-documented-exception.md) | Accepted |
| 2026-12-01 | [Reject OpenTelemetry auto-instrumentation for runtime frontiers](2026-12-01-reject-opentelemetry-for-runtime-frontiers.md) | Accepted |
| 2026-12-06 | [Name environment files with one rule, by name alone, and open a true one only in the container](2026-12-06-name-environment-files-with-one-rule-and-open-a-true-one-only-in-the-container.md) | Accepted, partially superseded |
| 2026-12-07 | [Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md) | Accepted |
| 2026-12-08 | [Start Kiri on Linux as root with `pivot_root` and a `daemon` cgroup leaf](2026-12-08-start-kiri-on-linux-as-root-with-pivot-root-and-a-cgroup-leaf.md) | Accepted |
| 2026-12-09 | [Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md) | Accepted |
| 2026-12-09 | [Explore programmatically first, and let a model act only on the gaps through a closed-schema channel](2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md) | Proposed |
| 2026-12-09 | [Recognise access barriers only from protocol signals, official parsers and servers' structured logs](2026-12-09-recognize-access-barriers-from-protocol-signals-and-structured-logs.md) | Proposed |
| 2026-12-09 | [Relay TLS tunnels without interception](2026-12-09-relay-tls-tunnels-without-interception.md) | Accepted |
| 2026-12-10 | [Leave no project file out for its name; mask secrets with Secretlint where a text leaves](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-with-secretlint.md) | Accepted |
| 2026-12-10 | [Size project containers like a CI runner: four CPUs, memory from what is free](2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md) | Accepted |
| 2026-12-11 | [Keep Git and host programs from running code the checkout names](2026-12-11-keep-git-and-host-programs-from-running-code-the-checkout-names.md) | Accepted |
| 2026-12-11 | [Record .NET calls with Daodan's own IL rewriter and a startup hook](2026-12-11-record-dotnet-calls-with-daodans-own-il-rewriter-and-startup-hook.md) | Accepted |
| 2026-12-11 | [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md) | Accepted |
| 2026-12-11 | [Stage long command scripts as files verified by SHA-256](2026-12-11-stage-long-command-scripts-as-sha-256-verified-files.md) | Accepted |
| 2026-12-12 | [Allow every public host for one analysis only by an explicit command-line flag](2026-12-12-allow-every-public-host-for-one-analysis-only-by-an-explicit-command-line-flag.md) | Accepted |

### Pipeline and tools

| Date | Decision | Status |
| --- | --- | --- |
| 2026-11-12 | [Build the service registry from pinned public catalogs and curated additions](2026-11-12-build-the-service-registry-from-pinned-public-catalogs.md) | Accepted, partially superseded |
| 2026-11-14 | [Build the pre-map from the build tools' own models](2026-11-14-build-the-pre-map-from-the-build-tools-own-models.md) | Accepted |
| 2026-11-16 | [Declare scip-clang's `extern "C"` gap instead of building a patched indexer](2026-11-16-declare-the-scip-clang-extern-c-gap-instead-of-building-a-patched-indexer.md) | Accepted |
| 2026-11-21 | [Recognize technologies only with the pinned stack-analyser fork](2026-11-21-recognize-technologies-only-with-the-stack-analyser-fork.md) | Accepted, partially superseded |
| 2026-11-25 | [Compute the plan on each call and share it across the App, MCP and the CLI](2026-11-25-compute-the-plan-on-each-call-and-share-it-across-surfaces.md) | Accepted |
| 2026-11-25 | [Find entry points with each framework's own tool first and Noir on every project](2026-11-25-find-entry-points-with-framework-tools-first-and-noir-everywhere.md) | Accepted |
| 2026-11-25 | [Run the analysis as eight steps with one owner per fact](2026-11-25-run-the-analysis-as-eight-steps-with-one-owner-per-fact.md) | Accepted, partially superseded |
| 2026-11-27 | [Detect generated files only from `.gitattributes`](2026-11-27-detect-generated-files-only-from-gitattributes.md) | Accepted |
| 2026-11-27 | [Give `assemble_graph` no record of its own](2026-11-27-give-assemble-graph-no-record-of-its-own.md) | Accepted, partially superseded |
| 2026-11-27 | [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md) | Accepted |
| 2026-11-27 | [List HTTP client functions in a data table keyed by the analyzer's symbol](2026-11-27-list-http-client-functions-in-a-data-table.md) | Accepted |
| 2026-11-27 | [Read source code with tree-sitter; keep SQL and PL/SQL on declared regex readers](2026-11-27-read-source-code-with-tree-sitter-except-sql-and-pl-sql.md) | Accepted |
| 2026-11-27 | [Recognize the stack first, from the inventory alone](2026-11-27-recognize-the-stack-first-from-the-inventory-alone.md) | Accepted |
| 2026-11-27 | [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md) | Accepted |
| 2026-11-27 | [Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md) | Accepted |
| 2026-12-04 | [Pick syntax nodes by type with a tree-sitter query](2026-12-04-pick-syntax-nodes-by-type-with-a-tree-sitter-query.md) | Accepted |
| 2026-12-06 | [Bind extension evidence to inventoried files and read every inventoried manifest](2026-12-06-stack-and-manifests.md) | Accepted |
| 2026-12-08 | [Classify build units on four orthogonal axes, with a deterministic unit key](2026-12-08-classify-build-units-on-four-orthogonal-axes-with-a-deterministic-key.md) | Accepted, partially superseded |
| 2026-12-09 | [Leave Noir's lost Express mount prefixes to an upstream release](2026-12-09-leave-noirs-lost-express-mount-prefixes-to-an-upstream-release.md) | Accepted |
| 2026-12-09 | [Take Express, Hono, Django, FastAPI and Flask routes from Noir only](2026-12-09-take-express-hono-django-fastapi-and-flask-routes-from-noir-only.md) | Accepted |
| 2026-12-09 | [Take modules from the build, and use PageRank only as a reading order](2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md) | Accepted |
| 2026-12-10 | [Build scip-dotnet from the owner's fork at a pinned commit](2026-12-10-build-scip-dotnet-from-the-owners-fork-at-a-pinned-commit.md) | Accepted |
| 2026-12-11 | [Add edges only from analysis or observation, never from a model](2026-12-11-add-edges-only-from-analysis-or-observation-never-from-a-model.md) | Accepted, partially superseded |
| 2026-12-11 | [Give each graph algorithm one named implementation](2026-12-11-give-each-graph-algorithm-one-named-implementation.md) | Accepted |
| 2026-12-11 | [Keep the file-format register independent of `daodan.core`](2026-12-11-keep-the-file-format-register-independent-of-daodan-core.md) | Accepted |
| 2026-12-11 | [Publish the snapshot once, after two staged writes](2026-12-11-publish-the-snapshot-once-after-two-staged-writes.md) | Accepted |
| 2026-12-11 | [Report calls between separately indexed languages as `not-joined`](2026-12-11-report-separately-indexed-language-pairs-as-not-joined.md) | Accepted |
| 2026-12-11 | [Resolve references lexically only when unambiguous](2026-12-11-resolve-references-lexically-only-when-unambiguous.md) | Accepted |
| 2026-12-11 | [Run analyzers lightest first and stop the heavier ones after an out-of-memory](2026-12-11-run-analyzers-lightest-first-and-stop-heavier-ones-after-an-out-of-memory.md) | Accepted |
| 2026-12-12 | [Keep the service registry as Daodan's own authored data](2026-12-12-keep-the-service-registry-as-daodans-own-authored-data.md) | Accepted |
| 2026-12-12 | [Mark each edge with its generators and keep it no more certain than its nodes](2026-12-12-mark-each-edge-with-its-generators-and-keep-it-no-more-certain-than-its-nodes.md) | Accepted |
| 2026-12-12 | [Keep a lone Dockerfile a runtime file, and loose files in one virtual module](2026-12-12-keep-a-lone-dockerfile-a-runtime-file-and-loose-files-in-one-virtual-module.md) | Accepted |
| 2026-12-12 | [Complete the module graph's edges in the first reader that needs them](2026-12-12-complete-the-module-graphs-edges-in-the-first-reader-that-needs-them.md) | Accepted |

### Build tools

| Date | Decision | Status |
| --- | --- | --- |
| 2026-11-28 | [Install Node packages without their lifecycle scripts, then run the scripts in a phase of their own](2026-11-28-install-node-packages-without-lifecycle-scripts-then-rebuild.md) | Accepted |
| 2026-11-28 | [Install Python environments with pinned uv, and never run pip](2026-11-28-install-python-environments-with-pinned-uv-and-never-run-pip.md) | Accepted |
| 2026-11-28 | [Read deployment profiles offline with their official tools](2026-11-28-read-deployment-profiles-offline-with-their-official-tools.md) | Accepted |
| 2026-11-28 | [Restore dependencies in the preparation and run from what it restored](2026-11-28-restore-dependencies-in-the-preparation-and-run-from-what-it-restored.md) | Accepted |
| 2026-12-05 | [Take command nodes from the build tool first, and read a file statically only as a fallback](2026-12-05-take-command-nodes-from-the-build-tool-first-and-read-files-statically-as-a-fallback.md) | Accepted |
| 2026-12-06 | [Build the Dockerfile stage a CI names as a test, read with Buildx's own `build` command](2026-12-06-build-the-dockerfile-stage-a-ci-names-as-a-test-read-with-buildx.md) | Accepted |
| 2026-12-06 | [Widen the Dockerfile stage replay only with an indexer that reads it](2026-12-06-widen-dockerfile-stage-replay-only-with-an-indexer-that-reads-it.md) | Accepted |
| 2026-12-10 | [Choose a folder's pnpm from Corepack's declaration, then an exact `engines.pnpm`, then the lockfile format](2026-12-10-choose-the-pnpm-version-from-corepack-then-engines-then-the-lockfile.md) | Accepted |
| 2026-12-10 | [Lay out Yarn Plug'n'Play projects in node_modules only for the index](2026-12-10-lay-out-yarn-plug-n-play-in-node-modules-only-for-the-index.md) | Accepted |
| 2026-12-11 | [Configure Meson projects without downloading wraps](2026-12-11-configure-meson-without-downloading-wraps.md) | Accepted |
| 2026-12-11 | [Install the declared toolchains exactly, with mise, in the container](2026-12-11-install-declared-toolchains-exactly-with-mise.md) | Accepted |
| 2026-12-11 | [List mise tasks from the shared configuration files only](2026-12-11-list-mise-tasks-from-the-shared-configuration-files.md) | Accepted |
| 2026-12-11 | [Model CMake builds with a recent CMake, and configure them for the index and the run with Ubuntu 24.04's](2026-12-11-model-cmake-with-a-recent-cmake-and-build-with-ubuntus.md) | Accepted |
| 2026-12-11 | [Model Makefiles with Make's own database, only in the container](2026-12-11-model-makefiles-with-makes-own-database-in-the-container.md) | Accepted |
| 2026-12-11 | [Model monorepo tasks with the project's own Nx and Turborepo, and Turborepo with a dry run](2026-12-11-model-monorepo-tasks-with-the-projects-own-nx-and-turborepo.md) | Accepted |
| 2026-12-11 | [Rate each build tool's support on a 1–5 scale, judging support tools by their role](2026-12-11-rate-build-tool-support-on-a-one-to-five-scale-by-role.md) | Accepted |
| 2026-12-11 | [Restore Conan and vcpkg dependencies only for CMake consumers, with Conan's in Release](2026-12-11-restore-conan-and-vcpkg-dependencies-only-for-cmake-consumers.md) | Accepted |
| 2026-12-11 | [Run recorded monorepo tests live, never from the task runner's cache](2026-12-11-run-recorded-monorepo-tests-live-never-from-the-runners-cache.md) | Accepted |
| 2026-12-11 | [Take Gradle and Maven only from verified official distributions, never through the project's wrapper](2026-12-11-take-gradle-and-maven-only-from-verified-official-distributions.md) | Accepted |

### Models

| Date | Decision | Status |
| --- | --- | --- |
| 2026-10-26 | [Use EmbeddingGemma 2 q4 as the one local embedder, pinned and isolated](2026-10-26-use-embeddinggemma-2-q4-as-the-local-embedder.md) | Accepted |
| 2026-10-27 | [Search lexically by default; keep embeddings opt-in and the static context packet out of the default](2026-10-27-search-lexically-by-default-and-keep-embeddings-and-the-static-packet-optional.md) | Accepted |
| 2026-12-04 | [Let the commands model choose from an index of files what it reads](2026-12-04-let-the-commands-model-choose-from-an-index-what-it-reads.md) | Accepted |
| 2026-12-04 | [Split a graph too large for one call by communities over Daodan's cycles, with neighbours by personalised PageRank](2026-12-04-split-a-large-graph-by-communities-over-daodans-cycles-with-neighbours-by-personalised-pagerank.md) | Accepted |
| 2026-12-05 | [Ask the commands task only for the starts and tests the dynamic step runs](2026-12-05-ask-the-commands-task-only-for-the-starts-and-tests-the-dynamic-step-runs.md) | Accepted |
| 2026-12-05 | [Choose the modules to start with a model before asking their commands](2026-12-05-choose-the-modules-to-start-with-a-model-before-asking-their-commands.md) | Accepted, partially superseded |
| 2026-12-05 | [Describe a module to the commands model by its subgraph, in three levels](2026-12-05-describe-a-module-to-the-commands-model-by-its-subgraph-in-three-levels.md) | Accepted |
| 2026-12-05 | [Design the static start-discovery prototype after Netlify Build Info and Railpack](2026-12-05-design-static-start-discovery-after-netlify-build-info-and-railpack.md) | Accepted |
| 2026-12-05 | [Do not use Alizer to choose the modules to start and observe](2026-12-05-do-not-use-alizer-to-choose-modules.md) | Accepted |
| 2026-12-05 | [Let code gather the facts, the model judge, and only a person confirm](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md) | Accepted |
| 2026-12-06 | [Keep `module_commands` v6 out of the pipeline until it passes its promotion gate](2026-12-06-keep-module-commands-v6-out-of-the-pipeline-until-it-passes-its-gate.md) | Accepted |
| 2026-12-09 | [Call every model through Mukade CLI and discover harnesses with Vago CLI](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md) | Accepted |
| 2026-12-09 | [Classify modules with `runnable` v10 on the canonical module taxonomy](2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md) | Accepted |
| 2026-12-11 | [Leave UI detection a stub with a declared gap until a person configures an engine](2026-12-11-leave-ui-detection-a-stub-until-a-person-configures-an-engine.md) | Accepted |
| 2026-12-12 | [Gather the commands of every module, then let the model select](2026-12-12-gather-the-commands-of-every-module-then-let-the-model-select.md) | Accepted |
| 2026-12-12 | [Give the project's text only to a harness that runs with no tool](2026-12-12-give-the-projects-text-only-to-a-harness-that-runs-with-no-tool.md) | Accepted |

### Map, project file and UI

| Date | Decision | Status |
| --- | --- | --- |
| 2026-11-07 | [Build the codebase explorer as an original read-only viewer on React Flow and ELK](2026-11-07-codebase-explorer.md) | Accepted, partially superseded |
| 2026-11-18 | [Carry flows as references to existing map entities, with variants inside one flow](2026-11-18-carry-flows-as-references-to-existing-map-entities.md) | Accepted, partially superseded |
| 2026-11-18 | [Draw cloud-service pictograms instead of using the providers' icon packages](2026-11-18-draw-cloud-service-pictograms-instead-of-shipping-provider-icons.md) | Accepted |
| 2026-11-24 | [Draw and navigate graphs with Sigrid's GraphCanvas](2026-11-24-draw-graphs-with-sigrid-graphcanvas.md) | Accepted, partially superseded |
| 2026-11-26 | [Compute every map view on the service, in one place](2026-11-26-compute-every-map-view-on-the-service-in-one-place.md) | Accepted |
| 2026-11-26 | [Give each map node a species from a closed list, and derive its natures](2026-11-26-give-each-map-node-a-closed-species-and-derive-its-natures.md) | Accepted |
| 2026-11-26 | [Show frameworks and tools as technology nodes, and libraries as tiles of their module](2026-11-26-show-frameworks-and-tools-as-technology-nodes-and-libraries-as-tiles.md) | Accepted |
| 2026-11-28 | [Keep each repository's map and its history in one SQLite `.daodan` file, outside the checkout](2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md) | Accepted |
| 2026-11-28 | [Keep the `.daodan` format at version 1, without migrations, until the first release](2026-11-28-keep-the-daodan-format-at-version-1-without-migrations-until-the-first-release.md) | Accepted |
| 2026-11-28 | [Version in the `.daodan` the envelope the App shows, without symbols](2026-11-28-version-the-envelope-the-app-shows-without-symbols.md) | Accepted |
| 2026-11-28 | [Write manual edits only to the `.daodan`, never to the analysed project](2026-11-28-write-manual-edits-only-to-the-daodan-file.md) | Accepted |
| 2026-11-29 | [Use Rune Icons Brands marks as published until Daodan redraws them](2026-11-29-use-rune-brand-marks-as-published-until-redrawn.md) | Accepted |
| 2026-12-01 | [Keep node positions across open, close and filter with ELK's interactive layout](2026-12-01-keep-node-positions-with-elks-interactive-layout.md) | Accepted |
| 2026-12-09 | [Model UI navigation as `attiva` edges between existing species, inside `run_and_observe`](2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md) | Accepted |
| 2026-12-09 | [Take a flow step's verb from the kind of the edge it crosses](2026-12-09-take-a-flow-steps-verb-from-the-kind-of-its-edge.md) | Accepted |
| 2026-12-12 | [Keep one flow per entry point and leave grouping by outcome to a model](2026-12-12-keep-one-flow-per-entry-point-and-leave-grouping-by-outcome-to-a-model.md) | Accepted |
| 2026-12-12 | [Serve the map through the MCP server for a harness and through the App for the rest](2026-12-12-serve-the-map-through-mcp-for-a-harness-and-through-the-app-for-the-rest.md) | Accepted |

### Review

| Date | Decision | Status |
| --- | --- | --- |
| 2026-09-03 | [Confine map writes through prompts and role contracts, not hooks](2026-09-03-confine-map-writes-through-prompts-and-role-contracts-not-hooks.md) | Accepted |
| 2026-10-19 | [Run the light review as one job with folded specialists](2026-10-19-run-the-light-review-as-one-job-with-folded-specialists.md) | Accepted |
| 2026-11-07 | [Route reviewer models deterministically over qualified configurations](2026-11-07-route-reviewer-models-deterministically-over-qualified-configurations.md) | Proposed |
| 2026-11-08 | [Run review jobs in waves on one isolated worker without a shell](2026-11-08-run-review-jobs-in-waves-on-one-isolated-worker-without-a-shell.md) | Accepted |
| 2026-11-28 | [Import security attack classes as standalone review roles](2026-11-28-import-security-attack-classes-as-standalone-review-roles.md) | Accepted |
| 2026-12-11 | [Anchor review findings to file and line and verify them in isolation](2026-12-11-anchor-review-findings-to-file-and-line-and-verify-them-in-isolation.md) | Accepted |
| 2026-12-11 | [Verify each review finding with one adversarial verifier under a dynamic budget](2026-12-11-verify-each-review-finding-with-one-adversarial-verifier-under-a-dynamic-budget.md) | Accepted |
