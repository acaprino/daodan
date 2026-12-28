# Glossary

[← Reading guide](../README.md#reading-guide) · [L2 · Concepts](../README.md#l2--concepts) · [The map model →](map-model.md)

On a first reading, start with the [map](map-model.md). Its **nodes** are things like files and functions.
Its **links** connect them. Following links from an **entry point** gives a [flow](flows-and-links.md).
A [gap](gaps.md) explains what Daodan could not establish.

The terms below are in alphabetical order. The last section lists the Italian words the code stores or emits as data.

## Terms

**`.daodan` file (project file).** One SQLite database per repository, format version 4, that holds the map, its
revisions, the manual edits, the gaps, the network answers and the commands. The App keeps it as `project.daodan`
beside its checkouts, never inside the analyzed project. A copy saved for someone else can be
[protected with a password](../specs/project-file.md#a-copy-protected-with-a-password). Its schema is
`daodan/core/project_schema.sql`. See the
[project file specification](../specs/project-file.md) and the
[ADR](../adr/2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md).

**`run_commands`.** The setting that says what step 7 may run: `none` (plan and list the offers only, the default),
`preselected` (the alternative each slot arrives with) or `chosen` (what the person picked). A slot is one folder and
runner. See [07 · Dynamic observation](../architecture/steps/07-run-and-observe.md).

**`unit_key`.** The unique, deterministic identifier of a build unit in a project. It is the unit's `name` when that
is unique, else `name@root`, else `name@root@tool`; an unnamed unit takes its `root`, or `root@tool` when the folder
holds more than one. See [Identity](modules.md#identity-id-and-unit_key) and the
[ADR](../adr/2026-12-21-preserve-technical-module-identity-across-nested-builds.md).

**Action.** One unit of work the plan lists for a step: a kind (`read`, `model`, `resolve`, `observe`, ...), a
target, whether it needs the container, and a state. See [The plan](../specs/pipeline-contract.md#the-plan).

**Adapter.** A thin module that wraps one official tool behind a shared interface: a language reader, a build tool's
model command, an entry-point source, a SCIP indexer, a call recorder. The plan picks the adapters that match the
project. See [Pipeline orchestration](../architecture/services/pipeline-orchestration.md).

**Analyzer.** A call-resolution engine: the adapter of one compiler's indexer that step 5 runs for its languages.
See *Engine* and [05 · Call resolution](../architecture/steps/05-link-calls.md#analyzers).

**Arrow.** An edge as it is drawn or named above the code. In the system map, a statement that one node acts on
another, proved by links, declared with a cited line, or refused; in a view, one drawn line that may sum several
relations. See [Flows](map-model.md#flows) and [Summarised arrows](map-model.md#summarised-arrows).

**Barrier.** A link with conflicting destinations. The trace lists the link, records its reason in the gaps
and stops that branch. See [Where a trace stops](flows-and-links.md#where-a-trace-stops).

**Binder.** The one place where a route or handler that a tool reports is tied to a function of the snapshot
(`daodan/core/binder.py`). A row it cannot tie is a gap. See
[06 · Entry points](../architecture/steps/06-find-entry-points.md).

**Box.** The record of a delegated task, in the format `daodan/box/v1`: its `state` (`ran`, `stub`, `failed`), the
engine that answered, the checked `output` and the `gaps`. `commands-box.json`, `runnable-box.json` and
`compose-services-box.json`, kept beside the snapshot, are boxes. See
[AI touchpoints](../architecture/services/ai-touchpoints.md).

**Build unit.** A module that a build tool's manifest declares, such as a `package.json` or a `Cargo.toml`. It is a
module of provenance `build`. See [Modules](modules.md#the-build-unit).

**Call site.** A place in a file where a call is written, with its line; step 2 records them and step 5 resolves
them. See [02 · Read code](../architecture/steps/02-read-code.md).

**Candidate link, proven link.** When several handlers tie, the map can show each candidate as `uncertain`.
The trace has no link to follow there. A proven link is `confirmed`. See
[Candidate and proven links](flows-and-links.md#candidate-and-proven-links).

**Card.** A model's reading of one symbol, kept in `cards.sqlite` and shared by the runs of a project. A *path card*
is another thing: one entry point's numbered steps down to an effect, shown to a model that names flows. See
[Views and project file](../architecture/services/views-and-project-file.md#card-store-card_storepy) and
[Tracing a flow](flows-and-links.md#tracing-a-flow).

**Command node.** One named command that a file of the project declares (a Makefile rule, a package script, a task),
kept in the pre-map's `command_files`. See [Modules](modules.md) and
[Build tools](../reference/build-tools/README.md).

**Compilation database.** `compile_commands.json`: the compiler command of each C or C++ file, which the C and C++
analyzer needs. See [C and C++](../reference/build-tools/families/c-cpp.md).

**Conflict.** At a call site, incompatible destinations cause a [barrier](flows-and-links.md#where-a-trace-stops).
In the `.daodan` file, a conflict arises when a later analysis disagrees with a manual edit. The file keeps the
edit until the person resolves it. See [Manual edits and conflicts](../specs/project-file.md#manual-edits-and-conflicts).

**Connection point.** A place where code leaves its module without calling a symbol: an HTTP route, a store, a Tauri
command or event. The two sides meet only on a key both write. See
[Connection points](flows-and-links.md#connection-points).

**Container shape.** The CPUs and the memory a container of a run is given (`container.shape`), computed from the
machine's free memory. See [Container and egress](../architecture/services/container-and-egress.md).

**Container.** The disposable Linux container in which every command that can execute the project's code runs. It
gets a copy of the project, never a host folder, and reaches the network only through the egress proxy. See
[Container and egress](../architecture/services/container-and-egress.md).

**Context packet.** The bounded selection of files and symbols for one request that `codebase_map_context` returns.
See [MCP tools](../reference/mcp-tools.md).

**Corpus (reference corpus).** The cases in `examples/<case>/`: for each public repository at a fixed commit, the map
a correct analysis should give, written by hand, with every node citing a line of the project. `tests/references/`
checks the corpus; it is the yardstick for Daodan's output, not Daodan's output. See
[Reference corpus](../reference/reference-corpus.md).

**Coverage, verdict.** Coverage says whether a result is whole (`complete`) or a floor (`lower-bound`); the verdict
of a run is `ready`, `partial` or `failed`. See [08 · Assemble graph](../architecture/steps/08-assemble-graph.md).

**Declared module.** A logical module the project states in `codebase-modules.json` at its root. See
[Declared and proposed modules](modules.md#declared-and-proposed-modules).

**Delegated task.** A judgement Daodan hands to a tool the user configures: a model reached through Mukade.
Daodan builds the input, fixes the JSON schema of the answer and checks the answer against the project. An analysis asks
`runnable` (how to classify each module), `compose_services` (which module each Compose service starts) and `commands`
(how to start and test each module). See [AI touchpoints](../architecture/services/ai-touchpoints.md).

**Delivery, phase file, mirror.** In the Codebase Map plugin, the delivery is the set of artifacts a run declares,
a phase file is one of its `0N-*.md` documents, and the mirror is the store's copy of the published run. See
[Codebase Map](../reference/plugins/codebase-map.md).

**Deployment profile (profile).** A named way the project deploys, such as a Compose profile, a Kustomize overlay
or a Helm values file. A link may hold for one profile only, and a flow then has one variant per profile. See
[Profiles](../specs/visual-envelope.md#profiles) and the
[ADR](../adr/2026-11-28-read-deployment-profiles-offline-with-their-official-tools.md).

**Digest.** A hash a derived record stores of what it was derived from. The *inventory digest* covers the paths,
hashes and languages of the files; the *logical digest* covers everything the snapshot holds of each file. See
[Freshness and reuse](data-model.md#freshness-and-reuse).

**Divergence.** A point of a flow where steps from the same site go to different targets in different deployment
profiles. See [Variants and divergences](../specs/visual-envelope.md#variants-and-divergences).

**Edge (link, relation).** A connection between two nodes of the map: a containment, an import, a dependency, a call,
an HTTP call that reaches a route, a write or a read of a store. The edge's kind gives its family (`Struttura`,
`Dipendenza`, `Comunicazione`, `Flusso`). A model writes no edge directly; the cases where its output decides
one, marked by the edge's *Generator*, are in the [safety model](../overview/safety-model.md). See
[Map model](map-model.md#edges-families-and-kinds), *Provenance* and the
[ADR](../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md).

**Egress proxy.** Daodan's own transparent proxy, the gateway of a run's network and the container's only way out
(`daodan/core/egress_proxy.py`). No program is told about it: every outside name resolves to it, and it relays a
TLS connection at port 443 by the host that connection names, without looking inside. Plain HTTP at port 80 is
refused, apart from the files of an apt archive. It opens the package registries and toolchain hosts without asking.
Any other host needs a person's answer (`always`, `once`, `no`, `block`), given in the App; the command line's
`--dangerously-allow-all-hosts` answers `once` for every public host of one analysis. See
[Container and egress](../architecture/services/container-and-egress.md).

**Engine pass.** The detached process that runs one call-resolution stage per analyzer on a snapshot, skips the
languages that are fresh, adds each language's edges as its stage ends and runs the dynamic step when `run_commands`
asks (`daodan/core/engine_pass.py`). See
[How Daodan works](../overview/how-daodan-works.md#how-an-analysis-is-started-and-where-its-results-live).

**Engine.** Three different things, told apart by context:

- the *container engine*: Kiri;
- a *model engine*: the endpoint or local harness a person configures for reasoning tasks (`daodan/core/engines.py`),
  see [AI touchpoints](../architecture/services/ai-touchpoints.md);
- a *call-resolution engine* (analyzer): a compiler's indexer that step 5 runs, see
  [05 · Call resolution](../architecture/steps/05-link-calls.md).

**Entity, relation, membership.** The envelope's names for a node, an edge, and the fact that a node lies in a group.
See the [visual envelope specification](../specs/visual-envelope.md).

**Entry point.** A place where a request or an action enters the code, bound to the function it reaches: a route, a
UI control, a command, a message, a scheduled job. The closed list of entry kinds is in the last section. See
[Flows and links](flows-and-links.md#entry-points); how they are found is in
[06 · Entry points](../architecture/steps/06-find-entry-points.md).

**Envelope (`daodan/visual@1`).** The JSON document the App draws, built from a run by `daodan/core/visual.py`:
`meta`, `entities` (nodes), `relations` (edges), `memberships`, `gaps`, `flows`, `technologies` and, where the
project declares them, `profiles`. It infers
nothing: every value comes from the record of the step that owns it. See the
[visual envelope specification](../specs/visual-envelope.md) and the
[ADR](../adr/2026-11-28-version-the-envelope-the-app-shows-without-symbols.md).

**Evidence.** The places that prove a fact: a file and, where known, a line. Nodes, edges, modules and gaps carry
it. See [Fields of every entity](../specs/visual-envelope.md#fields-of-every-entity).

**Execution (phase).** The phase of a container run after the preparation, in which the command itself runs. See
*Preparation* and [Container and egress](../architecture/services/container-and-egress.md).

**Exploration.** The part of step 7 that opens a started application in a headless browser, presses its controls
and records the pages and the functions they start. See
[07 · Dynamic observation](../architecture/steps/07-run-and-observe.md).

**Explorer (live explorer).** The map page of one run that the MCP server serves through `codebase_map_ui`; it is
the same page as the App's map. See [Surfaces](../overview/surfaces.md#mcp-server).

**Facet.** One named part of the pre-map, such as `units`, `starts`, `tests`, `command_files` or `profiles`. See
[Data model](data-model.md).

**Family.** For an edge, the sort of statement its kind makes: `Struttura`, `Dipendenza`, `Comunicazione` or
`Flusso`, derived and never stored; see [Edges: families and kinds](map-model.md#edges-families-and-kinds). For a
build manifest, the group of build tools that share one ecosystem; see
[Manifests that share a folder](modules.md#manifests-that-share-a-folder).

**Fast scan.** A run of steps 3, 4, 6 and 9 with the host readers only: every container command is left `not_run`. See
[Pipeline orchestration](../architecture/services/pipeline-orchestration.md).

**Flow.** An automatic trace follows links from an entry point and can branch. A named process in the system
map is also a flow. [Reading the result](flows-and-links.md#reading-the-result) explains the difference between
a complete trace and verified reachability. A flow holds references to existing nodes and edges. See
[Map model](map-model.md#flows), [Tracing a flow](flows-and-links.md#tracing-a-flow) and the
[ADR](../adr/2026-12-12-carry-flows-as-references-to-map-entities-one-per-entry-point.md).

**Freshness.** Whether a derived record still matches the inputs it stores a digest of; a fresh record is reused and
a stale one is derived again. See [Freshness and reuse](data-model.md#freshness-and-reuse).

**Gap.** A record of what Daodan could not do or establish, with its cause and, where there is one, a remedy. Whatever
is skipped, blocked or unresolved becomes a gap instead of being dropped; the envelope and the `.daodan` file carry
gaps. A hole is the narrower record of step 5. See [Gaps](gaps.md); every identifier is in
[Gap kinds](../reference/gap-kinds.md).

**Gated query.** A query that answers only while the snapshot matches the source, and otherwise answers
`needs_refresh`. See [Data model](data-model.md).

**Generator.** Who produced an edge: `analysis` (the static analysis of the code), `model` (a rule or an answer a
model wrote, applied by Daodan's code) or `run` (a recorded execution in the container). An edge lists every one that
applies in `generators`; the list is derived from the edge's own facts (`edge_view.generators`). It differs from
*Origin* (how) and *Status* (how far to trust). See
[Candidate and proven links](flows-and-links.md#candidate-and-proven-links).

**Grade.** How well a fact is established. An edge's grade is its status (`edges.grade` in the `.daodan` file); a
stated command's grade is `confermato` or `proposto`. See *Provenance* and
[How commands are known](../specs/pipeline-contract.md#how-commands-are-known).

**Harness.** A coding-agent program installed on the machine (such as a command-line assistant) that Vago discovers
and that can serve as an engine. See *Vago* and [AI touchpoints](../architecture/services/ai-touchpoints.md).

**Hole.** A reference the index of a call-resolution engine does not answer, kept with its class and reason in the
`holes` table of `engine-edges.sqlite`, beside the resolved edges. A hole is no answer: it never reads as "this call
goes nowhere". See [Gap and hole](gaps.md#gap-and-hole) and
[05 · Call resolution](../architecture/steps/05-link-calls.md).

**Inventory (file inventory).** The list of the files of the perimeter that step 1 writes into the snapshot: for
each file its size, hash and language, and in its header the files left out. See
[01 · File inventory](../architecture/steps/01-list-files.md).

**Journal.** `pipeline-events.jsonl` beside the snapshot: one line per event of the pipeline. See
[Events](../specs/pipeline-contract.md#events).

**Key.** The literal value both ends of a link write, on which they are joined: a route's service, method and path,
or a store's name and key. See [Connection points](flows-and-links.md#connection-points).

**Kind.** A closed classification, always of something named: an edge kind, a module `kind`, an entry kind, a gap
`kind`. See [Map model](map-model.md#edges-families-and-kinds), [Modules](modules.md#kinds),
[Entry points](flows-and-links.md#entry-points) and [Gap kinds](../reference/gap-kinds.md).

**Kiri.** Daodan's container engine, the only one it uses, at a pinned version. It runs on Windows in a WSL 2
distribution of its own and on Linux as root; elsewhere the steps that need a container end in gaps. See the
[ADR](../adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md).

**Level.** For modules, *physical* (build units and the source tree, which follow folders) or *logical* (declared
and proposed modules, which name a responsibility); see [What a module is](modules.md#what-a-module-is). For a view
of the map, a nature it is shown at; see [Nature filter](map-model.md#nature-filter).

**Lexical index.** The search index beside the manifest (`retrieval.sqlite`), queried with BM25. See
[Algorithms](../architecture/algorithms.md).

**Link rule.** A rule, written by a model once per project, that says where a construct is in the code and what it
means: a store written or read, a route called or offered, a user action bound to a handler. Daodan applies the rules
to the snapshot (`daodan/core/flows.py`), so the same snapshot and rules always give the same links. See
[Link rules](flows-and-links.md#link-rules).

**Link type.** A named pair of roles with the functions that turn raw values into a key and say whether two keys
meet. There is one, `rest`. See [Link types](flows-and-links.md#link-types).

**Login wall.** A page that asks a person to sign in before it shows anything else, recognized from standard
signals ([ADR](../adr/2026-11-30-detect-login-walls-from-standard-signals-without-a-model.md)). The exploration passes it
only with the user and the password [the person gives](../adr/2026-12-24-ask-in-the-conversation-for-what-a-start-needs.md#the-login).
Otherwise the gap is `login_not_passed`.

**Manifest.** Two meanings. A *build manifest* is a file a build tool reads to know a unit, such as `package.json`;
see [The build unit](modules.md#the-build-unit). `manifest.sqlite` is the file of the snapshot; see *Snapshot*.

**Manual edit.** A value a person sets on an object of the map (its name or description), kept only in the
`.daodan` file. See [Manual edits and conflicts](../specs/project-file.md#manual-edits-and-conflicts).

**Map.** The result of an analysis: files, symbols, modules, technologies, entry points, edges, flows and gaps, each
fact with the file, and where known the line, it comes from. See [What is Daodan](../overview/what-is-daodan.md)
and the [map model](map-model.md).

**Model command.** A build tool's own command that prints its model of the project (its units, targets and
commands), run in the container as a source of the pre-map. See
[04 · Module discovery](../architecture/steps/04-find-modules.md).

**Module.** A named part of the project. A module of provenance `build` is a build unit; `declared` comes from the
project's own `codebase-modules.json`; `proposed` comes from a model's answer and stays `inferred`; `virtual` is the
unit Daodan adds for source files no manifest covers. A build unit is classified on four axes: `category` (`module`
or `support`), `kind` (`app`, `service`, `worker`, `cli`, `library`, `plugin`, or a support kind such as `test` or
`docs`), `surfaces` and `runnable`. See [Modules](modules.md); how they are found is in
[04 · Module discovery](../architecture/steps/04-find-modules.md).

**Mukade.** The command-line tool through which Daodan calls every model, remote endpoint or local harness. See the
[ADR](../adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md).

**Nature.** One of five views of the map: people, logic, data, code, physical. A node has the nature of its species;
an external logical node is also physical and a group has the natures of what it holds. It is never stored
(`daodan/core/node_model.py`). See [Natures](map-model.md#natures) and the
[ADR](../adr/2026-11-26-give-each-map-node-a-closed-species-and-derive-its-natures.md).

**Noir (OWASP Noir).** A scanner that finds endpoints in source code, mostly the HTTP routes of backend frameworks.
Daodan runs a pinned release in the container and binds each route to its function. See the
[ADR](../adr/2026-11-25-find-entry-points-with-framework-tools-first-and-noir-everywhere.md).

**Object, version, revision.** In the `.daodan` file, an object is a thing of the map with an identity that never
changes; a version is its content over an interval of revisions; a revision is one analysis or one manual change.
See [Identity and versions](../specs/project-file.md#identity-and-versions).

**Observer.** The adapter of step 7 that runs the tests of one language family in the container under a call
recorder. See [07 · Dynamic observation](../architecture/steps/07-run-and-observe.md#observers).

**Origin.** How a link was found: `diretto`, `dedotto`, `osservato` or `dichiarato`. Who produced it is its
*Generator*. See *Provenance* and
[Candidate and proven links](flows-and-links.md#candidate-and-proven-links).

**Perimeter.** The part of a project folder an analysis reads: it leaves out what Git ignores, dependency and build
folders, most dot folders and links, and says what it left out. See
[01 · File inventory](../architecture/steps/01-list-files.md).

**Pipeline.** The nine steps of an analysis, always in the same order: `list_files`, `read_code`,
`recognize_stack`, `find_modules`, `link_calls`, `find_entry_points`, `run_and_observe`, `assemble_graph`,
`check_dependencies`. See
[How Daodan works](../overview/how-daodan-works.md) and the [pipeline contract](../specs/pipeline-contract.md).

**Plan.** The list of what an analysis will run on this project: which adapter on which files, whether it needs the
container, and what it waits for (`daodan/core/pipeline/plan.py`). The live plan adds each step's state, the network
policy, the actions and the gaps. It is computed at each call and never saved, and it is the same for the App, MCP
and the command line. See [The plan](../specs/pipeline-contract.md#the-plan) and
[Pipeline orchestration](../architecture/services/pipeline-orchestration.md).

**Pod.** The group of containers of one run that share a network: the project's container and the services started
beside it. See [Container and egress](../architecture/services/container-and-egress.md).

**Pre-map.** The record `premap.json` that step 4 writes: the project's build units, declared toolchains, packages
and commands, stated by file readers and by each build tool's own command run in the container
(`daodan/core/premap`). Where two sources disagree, the one with precedence stays and the other is kept as a
conflict. See [04 · Module discovery](../architecture/steps/04-find-modules.md).

**Preparation.** The phase of a container run before the command itself: it installs the tools and the project's
declared toolchains and restores its dependencies. See
[Container and egress](../architecture/services/container-and-egress.md).

**Proposed module.** A logical module written to the proposals ledger `proposals.json` from a model's answer. It
is never `confirmed`. See [Declared and proposed modules](modules.md#declared-and-proposed-modules).

**Provenance.** Where a fact comes from. A module has `build`, `declared`, `proposed` or `virtual`
([Modules](modules.md#provenance-and-status)). A link has an `origin`: `diretto` (a call the engine resolved),
`dedotto` (deduced by analysis), `dichiarato` (declared in a file) or `osservato` (observed in a run). An edge also
has a status, weakest first: `uncertain`, `declared`, `observed`, `inferred`, `confirmed`
([Candidate and proven links](flows-and-links.md#candidate-and-proven-links)). In the `.daodan` file every object
version has a provenance too, such as `analysis`, `declared`, `proposed`, `resolution` or `identity`, and a field
whose value has another producer names it (origin, tool, version, model) in `version_fields`
([project file](../specs/project-file.md#identity-and-versions)).

**Published run, working run.** The published run is the latest run of a store whose delivery passed its checks;
the working run follows it as the source changes. See
[Working run and published run](data-model.md#working-run-and-published-run).

**Reader.** For an entry point, the way a candidate was found: a markup attribute, a handler argument, a decorator,
a manifest, an observation. See [Entry points](flows-and-links.md#entry-points).

**Record.** A file a step writes beside the snapshot, such as `stack.json` or `premap.json`. See
[The artifacts](data-model.md#the-artifacts).

**Refresh.** The update of the working run after the source changed: only the changed files are read again, then
steps 3, 4, 6 and 9 run and the engine pass starts. See
[Working run and published run](data-model.md#working-run-and-published-run).

**Registry (service registry).** The shipped catalog of technologies, frameworks, tools and external services that
gives each recognized technology its id, category and type (`daodan/data/service-registry.json`). See the
[ADR](../adr/2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md).

**Resolver.** The name, stored on an edge, of the analyzer, observer or rule that produced it. See
[05 · Call resolution](../architecture/steps/05-link-calls.md).

**Restore.** The download of a project's dependencies, done in the preparation of a container run. See
[Container and egress](../architecture/services/container-and-egress.md).

**Review finding.** One defect the `senior-review` plugin reports. It must carry a file, a line, evidence, a severity,
a confidence, its premise and the premise's provenance; an eligible finding then faces one adversarial verifier. See the
[ADR](../adr/2026-12-11-anchor-review-findings-to-file-and-line-and-verify-them-in-isolation.md).

**Roster, rigor, reviewer.** In a review, a reviewer is one identity of the catalog, the roster is the set of
reviewers computed for a change, and the rigor (`quick`, `standard`, `deep`) says how deep the review goes. The other
review terms (job, wave, coordinator, isolated worker, verifier, critic, guard, ledger, learned fact) are defined in
[Review](../architecture/services/review.md).

**Router.** The selection of the sources of steps 4 and 6 from the recognized stack (`CatalogRouter`). See
[Pipeline orchestration](../architecture/services/pipeline-orchestration.md).

**Run.** One analysis of one project and the folder that holds its records: the snapshot `manifest.sqlite`, the
records of the steps beside it and the event journal `pipeline-events.jsonl`. See
[Data model](data-model.md).

**SCIP.** A file format for a whole-project code index: for each symbol, where it is defined and where it is
referenced. Compilers' indexers write it in the container and Daodan reads it as a graph to resolve calls
(`daodan/core/code_graph.py`). See the
[ADR](../adr/2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md).

**Scope.** What an analysis of a target would read, counted before anything starts: the MCP tool
`codebase_map_scope` returns the target's inventory and what its perimeter leaves out, and starts no analysis. See
*Perimeter* and [MCP tools](../reference/mcp-tools.md).

**Secret check.** Daodan's engine (`daodan.secrets.engine`) with the rules of Secretlint, Betterleaks, Kingfisher,
Titus and Microsoft security-utilities: it checks environment files, including examples, and masks recognised
secrets in guarded prompts and results. A clean scan never authorises a private value.
See [Secrets and masking](../architecture/services/secrets-and-masking.md).

**Seed volume.** A volume holding a restored Node dependency tree that the containers of a run share. See
[Node](../reference/build-tools/families/node.md).

**Shape.** Two meanings. For an entry point, the construct a reader found, such as `onClick`, which is classified
once for every place it occurs; see [Entry points](flows-and-links.md#entry-points). For a container, the CPUs and
memory a run gets (`container.shape`); see the
[ADR](../adr/2026-12-10-size-project-containers-like-a-ci-runner-from-free-memory.md).

**Sign.** One piece of evidence for a technology, with its file and line. See
[03 · Recognize stack](../architecture/steps/03-recognize-stack.md).

**Sigrid.** The design system whose components the App's screens are composed of, the package `@acaprino/sigrid`
at a pinned release (`viewer/package.json`). Its desktop shell (`@acaprino/sigrid/shell`) is the frame the App's pages
run in: the app is defined once with `defineApp` (`viewer/src/page.ts`) and each page fills the shell's regions. See
[Surfaces](../overview/surfaces.md#the-app) and the [ADR](../adr/2026-12-12-build-the-map-on-the-service-draw-it-with-graphcanvas-and-elk-and-serve-it-on-one-transport.md).

**Slot, alternative.** In step 7, a slot is a folder with a runner, and its alternatives are the commands offered for
it. See [07 · Run and observe](../architecture/steps/07-run-and-observe.md).

**Snapshot.** The structural reading of a project at one moment, `manifest.sqlite`: every file with its size, hash
and language, and every symbol, import, export and reference. Every later record is bound to it, so a changed file
is detected instead of trusted. See [The snapshot is the identity](data-model.md#the-snapshot-is-the-identity)
and [02 · Code reader](../architecture/steps/02-read-code.md).

**Source tree.** The one module of provenance `virtual` that Daodan adds at the root for code and runtime files no
build unit holds. See [What a module is](modules.md#what-a-module-is).

**Source.** Who states a fact, named with it: a *pre-map source* is a file reader or a build tool's model command;
a *command source* is `user`, `assistant`, `ci`, `project` or `convention`. See
[04 · Module discovery](../architecture/steps/04-find-modules.md) and
[How commands are known](../specs/pipeline-contract.md#how-commands-are-known).

**Specialist, launcher, version rule.** A specialist is the module of `daodan/core/preparation/` that knows one
toolchain; a launcher is a module that starts a tool in the container; a version rule is a row of a specialist's
`VERSION_RULES` for a range of versions. See [Upstream gaps](../upstream-gaps.md).

**Species.** The closed type of a node of the map, such as `modulo` (module), `file`, `database` or `schermata`
(screen). The full list is in the last section. See [Species](map-model.md#species) and the
[ADR](../adr/2026-11-26-give-each-map-node-a-closed-species-and-derive-its-natures.md).

**stack-analyser.** Daodan's Stack Analyzer, the recognizer of a project's technologies, derived from Specfy's
stack-analyser (MIT). Daodan runs a pinned release in its own Node, outside the analyzed project. See
[03 · Stack recognition](../architecture/steps/03-recognize-stack.md).

**Stage.** One analyzer's run inside the engine pass. See
[05 · Call resolution](../architecture/steps/05-link-calls.md).

**Status.** How far Daodan vouches for a fact. A module or node is `confirmed`, `inferred` or `incomplete`; an edge
is `uncertain`, `declared`, `observed`, `inferred` or `confirmed`, weakest first, and never more certain than the
weaker of its two nodes. See
[Provenance and status](modules.md#provenance-and-status) and
[Candidate and proven links](flows-and-links.md#candidate-and-proven-links).

**Step.** Two meanings. A *pipeline step* is one of the eight stages of the pipeline: it answers one question, owns
its facts and declares whether it executes anything in the container; see
[The nine steps](../specs/pipeline-contract.md#the-nine-steps) and
[the architecture index](../architecture/README.md). A *flow step* is one edge a flow walks, from a source to a
target, with its verb and its site; see [Map model](map-model.md#flows).

**Store.** Two meanings. In the map, something the code writes to or reads from, such as a table, a queue or an
event, named with its key by a link rule of link `scrive` or `legge`; writers and readers of the same store and key
meet on one node, `store:<store>/<key>`; see [Connection points](flows-and-links.md#connection-points). On disk, the
folder that holds the runs of a project; see [The layout on disk](data-model.md#the-layout-on-disk).

**Surface.** Two meanings. For a module, the kind of interface it shows a person: `web`, `webview`, `desktop`, `tui`,
`android`, `ios`, `windows`; see [Modules](modules.md#surfaces). For Daodan, a way to use it: the App, the MCP
server and plugins, the command line; see [Surfaces](../overview/surfaces.md).

**System map.** The map at the level a person names things: applications, screens, services, stores and actors, with
named flows between them. A model proposes it, and an arrow between two nodes with code holds only when the links
prove it. See [Map model](map-model.md#what-a-node-is) and
[Views and project file](../architecture/services/views-and-project-file.md).

**Technology.** A framework, library, tool or service of the service registry that the stack step recognized in
the project. Frameworks and tools are nodes; libraries are *tiles*, logos shown on the module that declares them.
See [Technologies as nodes](map-model.md#technologies-as-nodes).

**Toolchain.** A runtime, SDK or build tool at the version the project declares, which the preparation installs.
See [Module preparation and start](../specs/module-preparation-and-start.md).

**tree-sitter.** A parser library with one grammar per language. Step 2 reads source code from its syntax trees. See
the [ADR](../adr/2026-11-27-read-source-code-with-tree-sitter-except-sql-and-pl-sql.md).

**Vago.** The command-line tool that discovers the local coding-agent harnesses installed on the machine, which
Mukade can then call. See the
[ADR](../adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md).

**Variant.** A flow as it runs in one deployment profile. See [Flows](map-model.md#flows).

**Vault.** The one file, encrypted with a password a person chooses, that keeps the values and the files they gave to the
commands of their projects. See [The vault](../reference/configuration.md#the-vault).

**Verb.** The kind of the edge a flow step walks, one of ten, such as `chiama` or `scrive`. See
[The ten step verbs](map-model.md#the-ten-step-verbs).

**View.** What the service computes from the envelope for a page: the nodes in sight and the arrows between them,
given what is open and the nature filter. See [Depth](map-model.md#depth-opening-and-closing).

**Viewer.** The code of the two pages, the App and the map (`viewer/`). See
[Views and project file](../architecture/services/views-and-project-file.md).

**Work folder, shared folder.** The work folder is the App's `--work` directory; the shared folder is the per-user
`DAODAN_SHARED_DIR`. See [Configuration](../reference/configuration.md).

**Workspace.** A build manifest that lists other units as its members, such as `pnpm-workspace.yaml` or `go.work`.
See [Modules](modules.md#what-a-module-is).

## Stored Italian values

These Italian strings are data: the code stores them, compares them and emits them. They are quoted verbatim
everywhere in the documentation.

### Nodes

| Value | Field or enum | English meaning | Defined in |
|---|---|---|---|
| `attore`, `applicazione`, `schermata` | `species` | actor, application, screen | `daodan/core/node_model.py` |
| `funzionalità`, `servizio o API`, `gateway`, `autenticazione`, `lavoro a orario`, `altro` | `species` | feature, service or API, gateway, authentication, scheduled job, other | `daodan/core/node_model.py` |
| `entità`, `store` | `species` | entity, store | `daodan/core/node_model.py` |
| `modulo`, `cartella`, `file`, `simbolo`, `tecnologia` | `species` | module, folder, file, symbol, technology | `daodan/core/node_model.py` |
| `database`, `coda`, `filesystem`, `dispositivo`, `container`, `servizio in esecuzione`, `rete` | `species` | database, queue, file system, device, container, running service, network | `daodan/core/node_model.py` |
| `gruppo` | `species` | group | `daodan/core/node_model.py` |
| `persone`, `logico`, `dati`, `codice`, `fisico` | nature (`NATURES`), derived; also the levels a flow of the system map is shown at | people, logical, data, code, physical | `daodan/core/node_model.py`, `daodan/core/system_levels.py` |
| `interno`, `esterno`, `non visto` | `nodes.position` | internal, external, not seen | `daodan/core/project_schema.sql` |
| `confermato`, `dedotto`, `incompleto` | `nodes.status` | confirmed, inferred, incomplete | `daodan/core/project_schema.sql` |
| `concreto`, `astratto` | `nodes.abstraction` | concrete, abstract | `daodan/core/project_schema.sql` |

The same species list is the `CHECK` of `nodes.species` in `daodan/core/project_schema.sql`. The envelope uses the
English `internal`, `external`, `confirmed`, `inferred` and `incomplete`; `daodan/core/project_rows.py` translates
both ways. The schema allows `non visto`, but no code writes it: a row that holds it is read as `external`. The system
map's own `position` is English (`internal`, `external`, `unseen`).

### Edges, links and flows

| Value | Field or enum | English meaning | Defined in |
|---|---|---|---|
| `Struttura`, `Dipendenza`, `Comunicazione`, `Flusso` | edge family (`EDGE_FAMILIES`), derived from the kind | structure, dependency, communication, flow | `daodan/core/node_model.py` |
| `realizzato da` | edge kind | realized by | `daodan/core/node_model.py` |
| `stessa informazione` | edge kind, system-map arrow kind | same information: one datum kept in two places | `daodan/core/node_model.py`, `daodan/core/system_map.py` |
| `chiama`, `attiva`, `scrive`, `legge`, `usa`, `trasferisce`, `invia`, `riceve`, `ascolta`, `trasforma` | edge kind, verb of a flow step (`ARROW_KINDS`) | calls, triggers, writes, reads, uses, transfers, sends, receives, listens, transforms | `daodan/core/system_map.py` |
| `scrive`, `legge`, `rotta`, `offre`, `attiva`, `ingresso` | `link` of a link rule (`LINKS`) | writes a store, reads a store, calls a route, offers a route, triggers a handler, entry point | `daodan/core/flows.py` |
| `rotta`, `offre` | role pair of the `rest` link type | the side that asks for a route, the side that offers it | `daodan/core/link_types.py` |
| `diretto`, `dedotto`, `dichiarato`, `osservato` | `origin` of a link | a call the engine resolved, deduced by analysis, declared in a file, observed in a run | `daodan/core/flows.py` |
| `confermato`, `dedotto`, `incerto`, `osservato`, `dichiarato` | `edges.grade`, on read only | confirmed, inferred, uncertain, observed, declared | `daodan/core/project_rows.py` |
| `codice`, `moduli`, `dati`, `persone` | level a traced flow is shown at (`LEVELS`) | code, modules, data, people | `daodan/core/flows.py` |
| `dati`, `ux`, `servizio`, `dispositivo`, `misto` | type of a flow card (`CARD_TYPES`) | data, UX, service, device, mixed | `daodan/core/flows.py` |

Daodan writes `edges.grade` in English (`confirmed`, `inferred`, `uncertain`, `observed`, `declared`); when it reads a
`.daodan` file it translates the Italian forms above and passes any other value through. A flow has two level
vocabularies: `LEVELS` for a flow traced through the code, the natures for a flow of the system map.

### Entry points

| Value | Field or enum | English meaning | Defined in |
|---|---|---|---|
| `controllo dell'interfaccia`, `rotta`, `comando`, `messaggio`, `evento hardware` | entry kind (`entry_kinds`) | UI control, route, command, message, hardware event | `daodan/data/entry-queries.json` |
| `orario`, `cambio di un dato`, `avvio di un processo`, `evento del repository`, `evento del sistema operativo` | entry kind (`entry_kinds`) | schedule, change of a datum, process start, repository event, operating-system event | `daodan/data/entry-queries.json` |
| `azione`, `lavoro pianificato` | entry kind a link rule may also name | action, scheduled job | `daodan/core/flows.py` |
| `nessun ingresso` | classification of a shape (`NO_ENTRY`) | no entry | `daodan/core/entries.py` |
| `residuo`, `argomento`, `attributo`, `decoratore`, `manifesto` | `reader` of an entry candidate | residual, argument, attribute, decorator, manifest | `daodan/core/entries.py` |
| `classe`, `locale`, `regola`, `manifesto`, `osservato` | `handler_source` of an entry, beside `inline` and a resolver's name | method of the class, local function, link rule, manifest, observed in a run | `daodan/core/entries.py`, `daodan/core/flows.py`, `daodan/core/entry_points/flow_entries.py` |

### System map

| Value | Field or enum | English meaning | Defined in |
|---|---|---|---|
| `funzionale`, `operativo`, `tecnico`, `dati`, `hardware`, `devops`, `ui_ux` | `types` of a flow (`FLOW_TYPES`) | functional, operational, technical, data, hardware, DevOps, UI/UX | `daodan/core/system_map.py` |
| `accesso e identità`, `funzioni principali`, `pagamenti e abbonamenti`, `dati dell'utente` | `area` of a flow (`AREAS`) | access and identity, main functions, payments and subscriptions, user data | `daodan/core/system_map.py` |
| `integrazioni esterne`, `comunicazioni`, `amministrazione`, `esercizio` | `area` of a flow (`AREAS`) | external integrations, communications, administration, operations | `daodan/core/system_map.py` |
| `provider`, `piattaforma di integrazione` | `family` of an external service (`FAMILIES`) | provider, integration platform | `daodan/core/system_map.py` |

### Commands

| Value | Field or enum | English meaning | Defined in |
|---|---|---|---|
| `confermato`, `proposto` | `grade` of a stated command (`GRADES`) | confirmed: stated by the person and approved on their computer; proposed: stated by an assistant, or not approved on this computer | `daodan/core/commands.py` |
| `dichiarato`, `proposto` | `grade` of a command in a case of the reference corpus | declared by the project; proposed | `tests/references/real_references.py` |

### Labels

| Value | Field or enum | English meaning | Defined in |
|---|---|---|---|
| `Tecnologie` | name of the node `group:technologies` | technologies | `daodan/core/visual.py` |
| `predefinita` | name of a flow's variant that has no profile, in the `.daodan` file | default | `daodan/core/project_rows.py` |
| `terminale`, `Terminale` | key and name of the device of the surface `tui` | terminal | `daodan/core/visual.py` |
| `altri N` | name of the node that holds the rest of a large group in a view | N more | `daodan/core/app_view.py` |
| `confermare la corrispondenza` | `remedy` of the gap of an `identity_match` proposal, in the `.daodan` file | confirm the match | `daodan/core/project_rows.py` |
| `analisi parziale` | `cause` of the gap on a file a partial analysis did not read, in the `.daodan` file | partial analysis | `daodan/core/project_rows.py` |
