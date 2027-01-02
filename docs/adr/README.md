# Architecture decision records

[← Project file](../specs/project-file.md) · [Reading guide](../README.md#decisions-research-measures) · [Research →](../research/README.md)

An ADR records one decision of Daodan: the forces behind it, the rule in force and the code that carries it, the
options rejected, what follows and the evidence. The rest of the documentation describes the system as it is; the
reasons live here.

## Rules

- One decision per ADR.
- An ADR holds only what is in force. When a decision changes, the ADRs it touches are deleted, and what still holds
  of them is written, with the change, in one new ADR, coherent and verified on the code. Every link to a deleted ADR
  then points to the new one. No ADR is superseded in whole or in part, and no dated note inside an ADR records a
  change.
- File name: `YYYY-MM-DD-<english-kebab-slug>.md`, where the date is the decision date. Slugs are unique and carry no
  id.
- Date: the decision date the sources state; for an ADR that joins others, the date of the latest decision it holds.
  Where the sources state none, the date the ADR was recorded, followed by «(recorded; the sources state no decision
  date)».
- English. Code identifiers and stored Italian enum values stay verbatim, in backticks.

## Status values

- **Accepted**: in force.
- **Proposed**: described and not yet accepted; the code does not carry it, or carries only the part the ADR says.

## Template

```markdown
# <Title as a decision, e.g. "Run project code only in Daodan's container">

- **Status:** Accepted | Proposed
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
(links to related ADRs, one per line. Omit the section if none.)
```

## Index

### Isolation and execution

| Date | Decision | Status |
| --- | --- | --- |
| 2026-11-27 | [Open only package registries and toolchain hosts without asking](2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md) | Accepted |
| 2026-11-28 | [Observe calls with exact recorders injected through the command's environment](2026-11-28-observe-calls-with-exact-recorders-injected-through-the-environment.md) | Accepted |
| 2026-11-29 | [Reuse the session the project's own tests create before asking for a login](2026-11-29-reuse-the-session-the-projects-tests-create-before-asking-for-a-login.md) | Proposed |
| 2026-11-30 | [Detect login walls in the exploration from standard signals, without a model or word lists](2026-11-30-detect-login-walls-from-standard-signals-without-a-model.md) | Accepted |
| 2026-11-30 | [Run the rootless BuildKit daemon unconfined, as a documented exception](2026-11-30-run-the-rootless-buildkit-daemon-unconfined-as-a-documented-exception.md) | Accepted |
| 2026-12-01 | [Reject OpenTelemetry auto-instrumentation for runtime frontiers](2026-12-01-reject-opentelemetry-for-runtime-frontiers.md) | Accepted |
| 2026-12-07 | [Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md) | Accepted |
| 2026-12-08 | [Start Kiri on Linux as root with `pivot_root` and a `daemon` cgroup leaf](2026-12-08-start-kiri-on-linux-as-root-with-pivot-root-and-a-cgroup-leaf.md) | Accepted |
| 2026-12-09 | [Accept hardening gaps inside the container perimeter, never at the host boundary](2026-12-09-accept-hardening-gaps-inside-the-perimeter-never-at-the-host-boundary.md) | Accepted |
| 2026-12-09 | [Explore programmatically first, and let a model act only on the gaps through a closed-schema channel](2026-12-09-explore-programmatically-first-and-let-a-model-act-only-on-the-gaps.md) | Proposed |
| 2026-12-09 | [Recognise access barriers only from protocol signals, official parsers and servers' structured logs](2026-12-09-recognize-access-barriers-from-protocol-signals-and-structured-logs.md) | Proposed |
| 2026-12-09 | [Relay TLS tunnels without interception](2026-12-09-relay-tls-tunnels-without-interception.md) | Accepted |
| 2026-12-10 | [Leave no project file out for its name; mask secrets with Daodan's engine, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md) | Accepted |
| 2026-12-10 | [Size project containers like a CI runner: four CPUs, memory from what is free](2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md) | Accepted |
| 2026-12-11 | [Keep Git and host programs from running code the checkout names](2026-12-11-keep-git-and-host-programs-from-running-code-the-checkout-names.md) | Accepted |
| 2026-12-11 | [Record .NET calls with Daodan's own IL rewriter and a startup hook](2026-12-11-record-dotnet-calls-with-daodans-own-il-rewriter-and-startup-hook.md) | Accepted |
| 2026-12-11 | [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md) | Accepted |
| 2026-12-11 | [Stage long command scripts as files verified by SHA-256](2026-12-11-stage-long-command-scripts-as-sha-256-verified-files.md) | Accepted |
| 2026-12-12 | [Keep each stated command as a log, with its source and author, and trust only what the person approved](2026-12-12-keep-each-stated-command-as-a-log-with-its-source-and-author-and-trust-only-what-the-person-approved.md) | Accepted |
| 2026-12-12 | [Keep network answers as a log in the project's `.daodan`, applied only where the person approved them](2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md) | Accepted |
| 2026-12-13 | [Run passive ZAP in Kiri inside the analysis VM](2026-12-13-run-passive-zap-in-kiri.md) | Proposed |
| 2026-12-16 | [Mask with one catalogue of pinned rule sources, run in Daodan's own engine](2026-12-16-mask-with-one-catalogue-of-pinned-rule-sources-run-in-daodans-own-engine.md) | Accepted |
| 2026-12-18 | [Try a module's start whatever its tests say, and call it not verified](2026-12-18-try-a-modules-start-whatever-its-tests-say.md) | Accepted |
| 2026-12-21 | [Verify only selected suites before application starts](2026-12-21-verify-only-selected-suites-before-application-starts.md) | Accepted |
| 2026-12-21 | [Withhold a PKCS#12 key store whole, and name what stays unread](2026-12-21-withhold-a-pkcs12-key-store-whole-and-name-what-stays-unread.md) | Accepted |
| 2026-12-22 | [Retry observation failures caused by the environment](2026-12-22-retry-observation-failures-caused-by-the-environment.md) | Accepted |
| 2026-12-22 | [Run CI and Compose services with their consuming modules](2026-12-22-run-ci-and-compose-services-with-their-consuming-modules.md) | Accepted |
| 2026-12-22 | [Scope host decisions and waiting to one analysis](2026-12-22-scope-host-decisions-and-waiting-to-one-analysis.md) | Accepted |
| 2026-12-23 | [Build a start recipe before every start, and record its prediction beside the outcome](2026-12-23-build-a-start-recipe-before-every-start-and-record-its-prediction.md) | Accepted |
| 2026-12-23 | [Offer unbound CI job settings only for explicit test selections](2026-12-23-offer-unbound-ci-job-settings-only-for-explicit-test-selections.md) | Accepted |
| 2026-12-24 | [Give a start what its Kubernetes manifests declare, only over an exact image link](2026-12-24-give-a-start-what-its-kubernetes-manifests-declare-only-over-an-exact-image-link.md) | Accepted |
| 2026-12-24 | [Give a start the file a person chooses for a path its manifests name](2026-12-24-give-a-start-the-file-a-person-chooses-for-a-path-its-manifests-name.md) | Accepted |
| 2026-12-24 | [Make the run's proxy the transparent gateway of its network](2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md) | Accepted |
| 2026-12-24 | [Ask in the conversation for what a start needs, and give the answer to no model](2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md) | Accepted |
| 2026-12-24 | [Keep what a person gives in one file their password opens](2026-12-24-keep-what-a-person-gives-in-one-file-their-password-opens.md) | Accepted |
| 2026-12-25 | [Let a person turn Daodan's Linux machine on and off by hand](2026-12-25-let-a-person-turn-the-linux-machine-on-and-off-by-hand.md) | Accepted |
| 2026-12-25 | [Say how a long step goes with the figures of its container](2026-12-25-say-how-a-long-step-goes-with-the-figures-of-its-container.md) | Accepted |
| 2026-12-26 | [Run a test that timed out under Callgrind once more at normal speed, and keep both outcomes](2026-12-26-run-a-test-that-timed-out-under-callgrind-once-at-normal-speed.md) | Accepted |
| 2026-12-27 | [Observe nextest suites with cargo test under Callgrind](2026-12-27-observe-nextest-suites-with-cargo-test-under-callgrind.md) | Accepted |

### Pipeline and tools

| Date | Decision | Status |
| --- | --- | --- |
| 2026-11-16 | [Declare scip-clang's `extern "C"` gap instead of building a patched indexer](2026-11-16-declare-the-scip-clang-extern-c-gap-instead-of-building-a-patched-indexer.md) | Accepted |
| 2026-11-25 | [Compute the plan on each call and share it across the App, MCP and the CLI](2026-11-25-compute-the-plan-on-each-call-and-share-it-across-surfaces.md) | Accepted |
| 2026-11-25 | [Find entry points with each framework's own tool first and Noir on every project](2026-11-25-find-entry-points-with-framework-tools-first-and-noir-everywhere.md) | Accepted |
| 2026-11-27 | [Detect generated files only from `.gitattributes`](2026-11-27-detect-generated-files-only-from-gitattributes.md) | Accepted |
| 2026-11-27 | [Join flow links only on a shared literal key, with one link type](2026-11-27-join-flow-links-only-on-a-shared-literal-key.md) | Accepted |
| 2026-11-27 | [List HTTP client functions in a data table keyed by the analyzer's symbol](2026-11-27-list-http-client-functions-in-a-data-table.md) | Accepted |
| 2026-11-27 | [Read source code with tree-sitter; keep SQL and PL/SQL on declared regex readers](2026-11-27-read-source-code-with-tree-sitter-except-sql-and-pl-sql.md) | Accepted |
| 2026-11-27 | [Resolve calls through one evidence model over SCIP indexes from the official compilers](2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md) | Accepted |
| 2026-11-27 | [Use GitHub Linguist only as pinned static data](2026-11-27-use-github-linguist-only-as-pinned-static-data.md) | Accepted |
| 2026-12-04 | [Pick syntax nodes by type with a tree-sitter query](2026-12-04-pick-syntax-nodes-by-type-with-a-tree-sitter-query.md) | Accepted |
| 2026-12-06 | [Bind extension evidence to inventoried files and read every inventoried manifest](2026-12-06-stack-and-manifests.md) | Accepted |
| 2026-12-09 | [Leave Noir's lost Express mount prefixes to an upstream release](2026-12-09-leave-noirs-lost-express-mount-prefixes-to-an-upstream-release.md) | Accepted |
| 2026-12-09 | [Take Express, Hono, Django, FastAPI and Flask routes from Noir only](2026-12-09-take-express-hono-django-fastapi-and-flask-routes-from-noir-only.md) | Accepted |
| 2026-12-09 | [Take modules from the build, and use PageRank only as a reading order](2026-12-09-take-modules-from-the-build-and-pagerank-only-as-a-reading-order.md) | Accepted |
| 2026-12-10 | [Build scip-dotnet from the owner's fork at a pinned commit](2026-12-10-build-scip-dotnet-from-the-owners-fork-at-a-pinned-commit.md) | Accepted |
| 2026-12-11 | [Give each graph algorithm one named implementation](2026-12-11-give-each-graph-algorithm-one-named-implementation.md) | Accepted |
| 2026-12-11 | [Keep the file-format register independent of `daodan.core`](2026-12-11-keep-the-file-format-register-independent-of-daodan-core.md) | Accepted |
| 2026-12-11 | [Publish the snapshot once, after two staged writes](2026-12-11-publish-the-snapshot-once-after-two-staged-writes.md) | Accepted |
| 2026-12-11 | [Report calls between separately indexed languages as `not-joined`](2026-12-11-report-separately-indexed-language-pairs-as-not-joined.md) | Accepted |
| 2026-12-11 | [Resolve references lexically only when unambiguous](2026-12-11-resolve-references-lexically-only-when-unambiguous.md) | Accepted |
| 2026-12-11 | [Run analyzers lightest first and stop the heavier ones after an out-of-memory](2026-12-11-run-analyzers-lightest-first-and-stop-heavier-ones-after-an-out-of-memory.md) | Accepted |
| 2026-12-12 | [Keep the service registry as Daodan's own data, built from pinned public catalogs and its own additions](2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md) | Accepted |
| 2026-12-12 | [Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes](2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md) | Accepted |
| 2026-12-13 | [Collect dependencies during module discovery and indexing](2026-12-13-collect-dependencies-during-module-discovery-and-indexing.md) | Accepted |
| 2026-12-13 | [Check dependencies against one verified local edition](2026-12-13-check-dependencies-against-one-verified-local-edition.md) | Accepted |
| 2026-12-13 | [Separate component identity from advisory coverage](2026-12-13-separate-component-identity-from-advisory-coverage.md) | Accepted |
| 2026-12-13 | [Evolve the dependency check with each technology Daodan recognizes](2026-12-13-evolve-the-dependency-check-with-each-technology-daodan-recognizes.md) | Accepted |
| 2026-12-13 | [Find addresses and connections in Daodan, not in the stack recognizer](2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md) | Proposed |
| 2026-12-14 | [Recognize the stack from the inventory with Daodan's internal package](2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md) | Accepted |
| 2026-12-19 | [Refuse known malicious releases through the producer, before dependency code runs](2026-12-19-refuse-known-malicious-releases-through-the-producer-before-dependency-code-runs.md) | Accepted |
| 2026-12-21 | [Keep bundled sources and their links in the analysis](2026-12-21-keep-bundled-sources-and-their-links-in-the-analysis.md) | Accepted |
| 2026-12-21 | [Keep the destinations a call leaves open beside the links](2026-12-21-keep-the-destinations-a-call-leaves-open-beside-the-links.md) | Accepted |
| 2026-12-21 | [Keep the resolved directory on local dependencies](2026-12-21-keep-the-resolved-directory-on-local-dependencies.md) | Accepted |
| 2026-12-21 | [Leave a refused answer open and go on with the map](2026-12-21-leave-a-refused-answer-open-and-go-on-with-the-map.md) | Accepted |
| 2026-12-21 | [Preserve technical module identity across nested builds](2026-12-21-preserve-technical-module-identity-across-nested-builds.md) | Accepted |
| 2026-12-21 | [Separate call declarations from implementation evidence](2026-12-21-separate-call-declarations-from-implementation-evidence.md) | Accepted |
| 2026-12-21 | [Stop native actions when the window changes](2026-12-21-stop-native-actions-when-the-window-changes.md) | Accepted |
| 2026-12-22 | [Run independent checks within the selected analysis steps](2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md) | Accepted |
| 2026-12-23 | [Share the prepared Python environment within each module](2026-12-23-share-the-prepared-python-environment-within-each-module.md) | Accepted |
| 2026-12-26 | [List Next.js routes with the functions its build uses](2026-12-26-list-nextjs-routes-with-the-functions-its-build-uses.md) | Accepted |
| 2026-12-26 | [Record version support by operation](2026-12-26-record-version-support-by-operation.md) | Accepted |
| 2026-12-30 | [Collect files from one register its consumers declare](2026-12-30-collect-files-from-one-register-its-consumers-declare.md) | Accepted |
| 2026-12-30 | [Keep folder matches as stack mentions](2026-12-30-keep-folder-matches-as-stack-mentions.md) | Accepted |
| 2026-12-31 | [Read lockfiles with OSV-SCALIBR's readers inside Mercury](2026-12-31-read-lockfiles-with-osv-scalibrs-readers.md) | Accepted |
| 2026-12-31 | [Maintain file recognition and dependency extraction together in Mercury](2026-12-31-maintain-mercury-manager-and-reader-sources.md) | Accepted |
| 2027-01-01 | [Give each analyzer one time limit, shared by its units](2027-01-01-give-each-analyzer-one-time-limit-shared-by-its-units.md) | Accepted |
| 2027-01-01 | [Index Python again without package stubs when scip-python does not end](2027-01-01-index-python-again-without-package-stubs-when-scip-python-does-not-end.md) | Accepted |
| 2027-01-01 | [Install scip-python from the owner's fork](2027-01-01-install-scip-python-from-the-owners-fork.md) | Accepted |
| 2027-01-01 | [Keep only complete safe SCIP records when a protected value blocks an index](2027-01-01-keep-only-complete-safe-scip-records.md) | Accepted |
| 2027-01-01 | [Read an index only when its own indexer ended, and keep every one that did](2027-01-01-read-an-index-only-when-its-own-indexer-ended.md) | Accepted |
| 2027-01-02 | [Relate overrides with the package managers' own readers](2027-01-02-relate-overrides-with-the-package-managers-own-readers.md) | Accepted |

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
| 2026-12-10 | [Lay out Yarn Plug'n'Play projects in node_modules only for the index](2026-12-10-lay-out-yarn-plug-n-play-in-node-modules-only-for-the-index.md) | Accepted |
| 2026-12-11 | [Configure Meson projects without downloading wraps](2026-12-11-configure-meson-without-downloading-wraps.md) | Accepted |
| 2026-12-11 | [List mise tasks from the shared configuration files only](2026-12-11-list-mise-tasks-from-the-shared-configuration-files.md) | Accepted |
| 2026-12-11 | [Model Makefiles with Make's own database, only in the container](2026-12-11-model-makefiles-with-makes-own-database-in-the-container.md) | Accepted |
| 2026-12-11 | [Model monorepo tasks with the project's own Nx and Turborepo, and Turborepo with a dry run](2026-12-11-model-monorepo-tasks-with-the-projects-own-nx-and-turborepo.md) | Accepted |
| 2026-12-11 | [Rate each build tool's support on a 1–5 scale, judging support tools by their role](2026-12-11-rate-build-tool-support-on-a-one-to-five-scale-by-role.md) | Accepted |
| 2026-12-11 | [Restore Conan and vcpkg dependencies only for CMake consumers, with Conan's in Release](2026-12-11-restore-conan-and-vcpkg-dependencies-only-for-cmake-consumers.md) | Accepted |
| 2026-12-11 | [Run recorded monorepo tests live, never from the task runner's cache](2026-12-11-run-recorded-monorepo-tests-live-never-from-the-runners-cache.md) | Accepted |
| 2026-12-18 | [Take programmatic commands from four sources, and give launch files to the model as command nodes](2026-12-18-take-programmatic-commands-from-four-sources.md) | Accepted |
| 2026-12-21 | [Preserve CI alternatives and report unread configuration](2026-12-21-preserve-ci-alternatives-and-report-unread-configuration.md) | Accepted |
| 2026-12-21 | [Query Node projects at their declared workspace scope](2026-12-21-query-node-projects-at-their-declared-workspace-scope.md) | Accepted |
| 2026-12-22 | [Run recorded package tests with the manager that restored the package](2026-12-22-run-recorded-package-tests-with-the-restore-manager.md) | Accepted |
| 2026-12-22 | [Offer Dockerfile packages only by explicit selection](2026-12-22-offer-dockerfile-packages-only-by-explicit-selection.md) | Accepted |
| 2026-12-22 | [Separate process outcomes from observation coverage](2026-12-22-separate-process-outcomes-from-observation-coverage.md) | Accepted |
| 2026-12-22 | [Bind web responses to browser requests within one press](2026-12-22-bind-web-responses-to-browser-requests-within-one-press.md) | Accepted |
| 2026-12-22 | [Resolve desktop wheel libraries from Ubuntu dependencies](2026-12-22-resolve-desktop-wheel-libraries-from-ubuntu-dependencies.md) | Accepted |
| 2026-12-22 | [Offer local setup scripts by citation and content](2026-12-22-offer-local-setup-scripts-by-citation-and-content.md) | Accepted |
| 2026-12-23 | [Resolve project toolchains in Kiri and use the latest stable release by default](2026-12-23-resolve-project-toolchains-and-use-the-latest-stable-by-default.md) | Accepted |
| 2026-12-23 | [Verify Gradle and Maven wrapper distributions and resolve unwrapped builds](2026-12-23-verify-gradle-and-maven-wrappers-and-resolve-unwrapped-builds.md) | Accepted |
| 2026-12-24 | [Start a Cargo binary with the subcommand the project's own systemd service gives it](2026-12-24-start-a-cargo-binary-with-the-subcommand-its-systemd-service-gives.md) | Accepted |
| 2026-12-27 | [Read the window of a start from its build tool and its desktop entry](2026-12-27-read-the-window-of-a-start-from-its-build-tool-and-its-desktop-entry.md) | Accepted |
| 2026-12-27 | [Install a program with a window before it starts](2026-12-27-install-a-program-with-a-window-before-it-starts.md) | Accepted |
| 2026-12-27 | [Ask Go and Cargo which system libraries a program with a window is compiled with](2026-12-27-ask-go-and-cargo-which-system-libraries-a-program-with-a-window-is-compiled-with.md) | Accepted |
| 2026-12-27 | [Install the Ubuntu packages the configure of a C or C++ project lacks](2026-12-27-install-the-ubuntu-packages-the-configure-of-a-c-or-cpp-project-lacks.md) | Accepted |
| 2026-12-27 | [Meet a project's minimum with the latest release and the tool's own switch](2026-12-27-meet-a-projects-minimum-with-the-latest-release-and-the-tools-own-switch.md) | Accepted |
| 2026-12-25 | [Return the finest progress each tool gives](2026-12-25-return-the-finest-progress-each-tool-gives.md) | Accepted |
| 2026-12-26 | [Let the lockfile format bound a pnpm the project does not declare](2026-12-26-let-the-lockfile-format-bound-an-undeclared-pnpm.md) | Accepted |
| 2026-12-26 | [Install a CI job's APT names on Daodan's image and check each one](2026-12-26-install-a-ci-jobs-apt-names-on-daodans-image-and-check-each-one.md) | Accepted |

### Models

| Date | Decision | Status |
| --- | --- | --- |
| 2026-10-26 | [Use EmbeddingGemma 2 q4 as the one local embedder, pinned and isolated](2026-10-26-use-embeddinggemma-2-q4-as-the-local-embedder.md) | Accepted |
| 2026-10-27 | [Search lexically by default; keep embeddings opt-in and the static context packet out of the default](2026-10-27-search-lexically-by-default-and-keep-embeddings-and-the-static-packet-optional.md) | Accepted |
| 2026-12-04 | [Let the commands model choose from an index of files what it reads](2026-12-04-let-the-commands-model-choose-from-an-index-what-it-reads.md) | Accepted |
| 2026-12-04 | [Split a graph too large for one call by communities over Daodan's cycles, with neighbours by personalised PageRank](2026-12-04-split-a-large-graph-by-communities-over-daodans-cycles-with-neighbours-by-personalised-pagerank.md) | Accepted |
| 2026-12-05 | [Design the static start-discovery prototype after Netlify Build Info and Railpack](2026-12-05-design-static-start-discovery-after-netlify-build-info-and-railpack.md) | Accepted |
| 2026-12-05 | [Do not use Alizer to choose the modules to start and observe](2026-12-05-do-not-use-alizer-to-choose-modules.md) | Accepted |
| 2026-12-09 | [Call every model through Mukade CLI and discover harnesses with Vago CLI](2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md) | Accepted |
| 2026-12-09 | [Classify modules with `runnable` v10 on the canonical module taxonomy](2026-12-09-classify-modules-with-runnable-v10-on-the-canonical-taxonomy.md) | Accepted |
| 2026-12-14 | [Run a selected Codex in a read-only sandbox](2026-12-14-run-a-selected-codex-in-a-read-only-sandbox.md) | Accepted |
| 2026-12-22 | [Separate a model proposal from permission to run it](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md) | Accepted |
| 2026-12-23 | [Plan module commands with the model and resolve tool versions in preparation](2026-12-23-plan-module-commands-with-the-model-and-resolve-tool-versions-in-preparation.md) | Accepted |
| 2026-12-28 | [Run configured AI profiles across non-mechanical pipeline steps](2026-12-28-run-configured-ai-profiles-across-non-mechanical-pipeline-steps.md) | Accepted |
| 2026-12-28 | [Ask a model which module each Compose service starts, and draw the answer as a relation](2026-12-28-ask-a-model-which-module-each-compose-service-starts.md) | Accepted |
| 2026-12-27 | [Let a UI model speak only for the interfaces it names, and keep detection a stub until a person configures one](2026-12-27-let-a-ui-model-speak-only-for-the-interfaces-it-names.md) | Accepted |
| 2026-12-27 | [Share a single structured model call across analysis tasks](2026-12-27-share-structured-model-calls-across-analysis-tasks.md) | Accepted |

### Map, project file and UI

| Date | Decision | Status |
| --- | --- | --- |
| 2026-11-18 | [Draw cloud-service pictograms instead of using the providers' icon packages](2026-11-18-draw-cloud-service-pictograms-instead-of-shipping-provider-icons.md) | Accepted |
| 2026-11-26 | [Give each map node a species from a closed list, and derive its natures](2026-11-26-give-each-map-node-a-closed-species-and-derive-its-natures.md) | Accepted |
| 2026-11-26 | [Show frameworks and tools as technology nodes, and libraries as tiles of their module](2026-11-26-show-frameworks-and-tools-as-technology-nodes-and-libraries-as-tiles.md) | Accepted |
| 2026-11-28 | [Keep each repository's map and its history in one SQLite `.daodan` file, outside the checkout](2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md) | Accepted |
| 2026-11-28 | [Version in the `.daodan` the envelope the App shows, without symbols](2026-11-28-version-the-envelope-the-app-shows-without-symbols.md) | Accepted |
| 2026-11-28 | [Write manual edits only to the `.daodan`, never to the analysed project](2026-11-28-write-manual-edits-only-to-the-daodan-file.md) | Accepted |
| 2026-11-29 | [Use Rune Icons Brands marks as published until Daodan redraws them](2026-11-29-use-rune-brand-marks-as-published-until-redrawn.md) | Accepted |
| 2026-12-09 | [Model UI navigation as `attiva` edges between existing species, inside `run_and_observe`](2026-12-09-model-ui-navigation-as-attiva-edges-between-existing-species.md) | Accepted |
| 2026-12-09 | [Take a flow step's verb from the kind of the edge it crosses](2026-12-09-take-a-flow-steps-verb-from-the-kind-of-its-edge.md) | Accepted |
| 2026-12-12 | [Build the map and its views on the service, draw them with Sigrid's GraphCanvas and ELK, and serve them on one local transport](2026-12-12-build-the-map-on-the-service-draw-it-with-graphcanvas-and-elk-and-serve-it-on-one-transport.md) | Accepted |
| 2026-12-12 | [Carry flows as references to map entities, one per entry point, and leave grouping by outcome to a model](2026-12-12-carry-flows-as-references-to-map-entities-one-per-entry-point.md) | Accepted |
| 2026-12-12 | [Change the `.daodan` format in place, without migrations, and raise its version at each change](2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md) | Accepted |
| 2026-12-12 | [Name the producer of each field once, and keep an object's origin under manual edits](2026-12-12-name-the-producer-of-each-field-once-and-keep-an-objects-origin-under-manual-edits.md) | Accepted |
| 2026-12-12 | [Keep a person's approvals on their computer, and never rewrite an author in the `.daodan`](2026-12-12-keep-a-persons-approvals-on-their-computer-and-never-rewrite-an-author-in-the-daodan.md) | Accepted |
| 2026-12-12 | [Give a node or a flow that comes again the id it had](2026-12-12-give-a-node-or-flow-that-comes-again-the-id-it-had.md) | Accepted |
| 2026-12-12 | [Keep an edge the same edge when its grade changes](2026-12-12-keep-an-edge-the-same-edge-when-its-grade-changes.md) | Accepted |
| 2026-12-12 | [Keep cards, the system map and the decisions on entries as versioned records of the `.daodan`](2026-12-12-keep-cards-the-system-map-and-entry-decisions-as-versioned-records-of-the-daodan.md) | Accepted |
| 2026-12-12 | [Record a confirmation as its own edit that holds, and never let it replace who wrote the value](2026-12-12-record-a-confirmation-as-its-own-edit-that-holds-and-never-replaces-who-wrote-the-value.md) | Accepted |
| 2026-12-13 | [Project simple paths by hidden component](2026-12-13-project-simple-paths-by-hidden-component.md) | Accepted |
| 2026-12-18 | [Follow every field of an object, and tell its history with the analyses' changes](2026-12-18-follow-every-field-of-an-object-and-tell-its-history-with-the-analyses.md) | Accepted |
| 2026-12-21 | [Follow a line shift only when one correspondence is possible](2026-12-21-follow-a-line-shift-only-when-one-correspondence-is-possible.md) | Accepted |
| 2026-12-22 | [Keep the reference registers separate from execution](2026-12-22-keep-reference-registers-separate-from-execution.md) | Accepted |
| 2026-12-22 | [Record an identical publication only once](2026-12-22-record-an-identical-publication-only-once.md) | Accepted |
| 2026-12-23 | [Keep store reads beside the directed flow](2026-12-23-keep-store-reads-beside-the-directed-flow.md) | Accepted |
| 2026-12-23 | [Prove call-return arrows, unambiguous member scopes, interpolated strings and runtime wrappers](2026-12-23-prove-call-returns-unambiguous-scopes-and-runtime-wrappers.md) | Accepted |
| 2026-12-23 | [Deduce shared in-memory stores from non-local SCIP project values](2026-12-23-deduce-shared-in-memory-stores-from-non-local-scip-project-values.md) | Accepted |
| 2026-12-23 | [Link standard protocol boundaries from HTML5 forms, SQL ASTs and standard-library SCIP tables](2026-12-23-link-standard-protocol-boundaries-from-html-sql-and-stdlib-scip-tables.md) | Accepted |
| 2026-12-23 | [Observe standard runtime protocol frontiers in existing recorders](2026-12-23-observe-standard-runtime-protocol-frontiers-in-existing-recorders.md) | Accepted |
| 2026-12-23 | [Show a flow's branches only where their succession was read](2026-12-23-show-a-flows-branches-only-where-their-succession-was-read.md) | Accepted |
| 2026-12-23 | [Compare the analysed commit on request](2026-12-23-compare-the-analysed-commit-on-request.md) | Accepted |
| 2026-12-24 | [Protect a saved copy of the project file with a password](2026-12-24-protect-a-saved-copy-of-the-project-file-with-a-password.md) | Accepted |

### Review

| Date | Decision | Status |
| --- | --- | --- |
| 2026-09-03 | [Confine map writes through prompts and role contracts, not hooks](2026-09-03-confine-map-writes-through-prompts-and-role-contracts-not-hooks.md) | Accepted |
| 2026-10-19 | [Run the light review as one job with folded specialists](2026-10-19-run-the-light-review-as-one-job-with-folded-specialists.md) | Accepted |
| 2026-11-07 | [Route reviewer models deterministically over qualified configurations](2026-11-07-route-reviewer-models-deterministically-over-qualified-configurations.md) | Proposed |
| 2026-12-11 | [Anchor review findings to file and line and verify them in isolation](2026-12-11-anchor-review-findings-to-file-and-line-and-verify-them-in-isolation.md) | Accepted |
| 2026-12-11 | [Verify each review finding with one adversarial verifier under a dynamic budget](2026-12-11-verify-each-review-finding-with-one-adversarial-verifier-under-a-dynamic-budget.md) | Accepted |
| 2026-12-18 | [Run review jobs in waves on an isolated worker without a shell, and give discovery jobs the gated map documents and two read-only map queries](2026-12-18-run-review-jobs-in-waves-on-an-isolated-worker-with-the-gated-map-documents-and-its-read-only-queries.md) | Accepted |
| 2026-12-19 | [Bring security classes in by mechanism, as standalone roles required by boundary paths](2026-12-19-bring-security-classes-in-by-mechanism.md) | Accepted |
| 2026-12-19 | [Cite observed links as evidence that a call happens](2026-12-19-cite-observed-links-as-evidence-that-a-call-happens.md) | Accepted |
| 2026-12-19 | [An uncertain verdict names what would decide it, and severity follows the shown consequence](2026-12-19-an-uncertain-verdict-names-what-would-decide-it.md) | Accepted |
| 2026-12-19 | [Refute a finding on redundant authority or required behaviour](2026-12-19-refute-a-finding-on-redundant-authority-or-required-behaviour.md) | Accepted |
| 2026-12-19 | [Look for unit and scale errors where arithmetic is checked](2026-12-19-look-for-unit-and-scale-errors-where-arithmetic-is-checked.md) | Accepted |
| 2026-12-19 | [Compare sibling handlers by the ends a run saw](2026-12-19-compare-sibling-handlers-by-the-ends-a-run-saw.md) | Accepted |
| 2026-12-19 | [Compute a review's flow units in the bind and give each job its cut links, by default with a bound map](2026-12-19-compute-a-reviews-flow-units-in-the-bind-and-give-each-job-its-cut-links.md) | Accepted |
| 2026-12-19 | [Select reviewers from dependency consumers](2026-12-19-select-reviewers-from-dependency-consumers.md) | Accepted |
| 2026-12-22 | [Give layers, placement and redraw one reviewer](2026-12-22-give-layers-placement-and-redraw-one-reviewer.md) | Accepted |
