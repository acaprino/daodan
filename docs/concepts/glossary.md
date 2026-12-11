# Glossary

The terms Daodan's documentation and records use, in alphabetical order. Each entry says what the term is and links
the page that explains it in depth. The last section lists the Italian words the code stores or emits as data.

## Terms

**Adapter.** A thin module that wraps one official tool behind a shared interface: a language reader, a build tool's
model command, an entry-point source, a SCIP indexer, a call recorder. The plan picks the adapters that match the
project. See [Pipeline orchestration](../architecture/services/pipeline-orchestration.md).

**Binder.** The one place where a route or handler that a tool reports is tied to a function of the snapshot
(`daodan/core/binder.py`). A row it cannot tie is a gap. See
[05 · Entry points](../architecture/steps/05-find-entry-points.md).

**Box.** The record of a delegated task, in the format `daodan/box/v1`: its `state` (`ran`, `stub`, `failed`), the
engine that answered, the checked `output` and the `gaps`. `commands-box.json` and `runnable-box.json`, kept beside
the snapshot, are boxes. See
[AI touchpoints](../architecture/services/ai-touchpoints.md).

**Build unit.** A module that a build tool's manifest declares, such as a `package.json` or a `Cargo.toml`. It is a
module of provenance `build`. See *Module*.

**Container.** The disposable Linux container in which every command that can execute the project's code runs. It
gets a copy of the project, never a host folder, and reaches the network only through the egress proxy. See
[Container and egress](../architecture/services/container-and-egress.md).

**Corpus (reference corpus).** The cases in `examples/<case>/`: for each public repository at a fixed commit, the map
a correct analysis should give, written by hand, with every node citing a line of the project. `tests/references/`
checks the corpus; it is the yardstick for Daodan's output, not Daodan's output. See
[08 · Graph assembly](../architecture/steps/08-assemble-graph.md).

**`.daodan` file (project file).** One SQLite database per repository, format version 1, that holds the map, its
revisions, the manual edits, the gaps, the network answers and the commands. The App keeps it as `project.daodan`
beside its checkouts, never inside the analyzed project. Its schema is `daodan/core/project_schema.sql`. See the
[ADR](../adr/2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md).

**Delegated task.** A judgement Daodan hands to a tool the user configures: a model reached through Mukade.
Daodan builds the input, fixes the JSON schema of the answer and checks the answer against the project. The two tasks
are `commands` (how to start and test each module) and `runnable` (how to classify each module). See
[AI touchpoints](../architecture/services/ai-touchpoints.md).

**Edge (link, relation).** A connection between two nodes of the map: a containment, an import, a dependency, a call,
an HTTP call that reaches a route, a write or a read of a store. The edge's kind gives its family (`Struttura`,
`Dipendenza`, `Comunicazione`, `Flusso`). A model writes no edge directly; the two cases where its output decides one are in the
[safety model](../overview/safety-model.md). See *Provenance* and the
[ADR](../adr/2026-12-11-add-edges-only-from-analysis-or-observation-never-from-a-model.md).

**Egress proxy.** Daodan's own HTTP CONNECT proxy, the container's only way out to the network
(`daodan/core/egress_proxy.py`). It opens the package registries and toolchain hosts without asking. Any other host
needs a person's answer (`always`, `once`, `no`, `block`), given in the App. See
[Container and egress](../architecture/services/container-and-egress.md).

**Engine.** Three different things, told apart by context:

- the *container engine*: Kiri;
- a *model engine*: the endpoint or local harness a person configures for reasoning tasks (`daodan/core/engines.py`),
  see [AI touchpoints](../architecture/services/ai-touchpoints.md);
- a *call-resolution engine* (analyzer): a compiler's indexer that step 6 runs, see
  [06 · Call resolution](../architecture/steps/06-link-calls.md).

**Engine pass.** The detached process that runs one call-resolution stage per analyzer on a snapshot, skips the
languages that are fresh, adds each language's edges as its stage ends and runs the dynamic step when `run_commands`
asks (`daodan/core/engine_pass.py`). See
[How Daodan works](../overview/how-daodan-works.md#how-an-analysis-is-started-and-where-its-results-live).

**Entry point.** A place where a request or an action enters the code, bound to the function it reaches: a route, a
UI control, a command, a message, a scheduled job. The closed list of entry kinds is in the last section. See
[05 · Entry points](../architecture/steps/05-find-entry-points.md).

**Envelope (`daodan/visual@1`).** The JSON document the App draws, built from a run by `daodan/core/visual.py`:
`meta`, `entities` (nodes), `relations` (edges), `memberships`, `gaps`, `flows`, `technologies` and, where the
project declares them, `profiles`. It infers
nothing: every value comes from the record of the step that owns it. See the
[ADR](../adr/2026-11-28-version-the-envelope-the-app-shows-without-symbols.md).

**Flow.** A path through the map that starts at an entry point and follows links: calls, routes, store writes and
reads. A flow holds references to nodes and edges that already exist, never copies. See the
[ADR](../adr/2026-11-18-carry-flows-as-references-to-existing-map-entities.md).

**Gap.** A record of what Daodan could not do or establish, with its cause and, where there is one, a remedy. Whatever
is skipped, blocked or unresolved becomes a gap instead of being dropped; the envelope and the `.daodan` file carry
gaps. A hole is the narrower record of step 6. See
[How Daodan works](../overview/how-daodan-works.md#five-rules-every-step-follows).

**Hole.** A reference the index of a call-resolution engine does not answer, kept with its class and reason in the
`holes` table of `engine-edges.sqlite`, beside the resolved edges. A hole is no answer: it never reads as "this call
goes nowhere". See [06 · Call resolution](../architecture/steps/06-link-calls.md).

**Imago.** The application shell the App's pages run in, the package `@acaprino/imago` at a pinned release. The app
is defined once with Imago's `defineApp` (`viewer/src/page.ts`) and each page fills the shell's regions with Sigrid
components.

**Kiri.** Daodan's container engine, the only one it uses, at a pinned version. It runs on Windows in a WSL 2
distribution of its own and on Linux as root; elsewhere the steps that need a container end in gaps. See the
[ADR](../adr/2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md).

**Link rule.** A rule, written by a model once per project, that says where a construct is in the code and what it
means: a store written or read, a route called or offered, a user action bound to a handler. Daodan applies the rules
to the snapshot (`daodan/core/flows.py`), so the same snapshot and rules always give the same links. See
[AI touchpoints](../architecture/services/ai-touchpoints.md).

**Map.** The result of an analysis: files, symbols, modules, technologies, entry points, edges, flows and gaps, each
fact with the file, and where known the line, it comes from. See [What is Daodan](../overview/what-is-daodan.md).

**Module.** A named part of the project. A module of provenance `build` is a build unit; `declared` comes from the
project's own `codebase-modules.json`; `proposed` comes from a model's answer and stays `inferred`; `virtual` is the
unit Daodan adds for source files no manifest covers. A build unit is classified on four axes: `category` (`module`
or `support`), `kind` (`app`, `service`, `worker`, `cli`, `library`, `plugin`, or a support kind such as `test` or
`docs`), `surfaces` and `runnable`. See [04 · Module discovery](../architecture/steps/04-find-modules.md).

**Mukade.** The command-line tool through which Daodan calls every model, remote endpoint or local harness. See the
[ADR](../adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md).

**Nature.** One of five views of the map: people, logic, data, code, physical. A node has the nature of its species;
an external logical node is also physical and a group has the natures of what it holds. It is never stored
(`daodan/core/node_model.py`). See the
[ADR](../adr/2026-11-26-give-each-map-node-a-closed-species-and-derive-its-natures.md).

**Noir (OWASP Noir).** A scanner that finds endpoints in source code, mostly the HTTP routes of backend frameworks.
Daodan runs a pinned release in the container and binds each route to its function. See the
[ADR](../adr/2026-11-25-find-entry-points-with-framework-tools-first-and-noir-everywhere.md).

**Perimeter.** The part of a project folder an analysis reads: it leaves out what Git ignores, dependency and build
folders, most dot folders and links, and says what it left out. See
[01 · File inventory](../architecture/steps/01-list-files.md).

**Pipeline.** The eight steps of an analysis, always in the same order: `list_files`, `read_code`,
`recognize_stack`, `find_modules`, `find_entry_points`, `link_calls`, `run_and_observe`, `assemble_graph`. See
[How Daodan works](../overview/how-daodan-works.md).

**Plan.** The list of what an analysis will run on this project: which adapter on which files, whether it needs the
container, and what it waits for (`daodan/core/pipeline/plan.py`). The live plan adds each step's state, the network
policy, the actions and the gaps. It is computed at each call and never saved, and it is the same for the App, MCP
and the command line. See [Pipeline orchestration](../architecture/services/pipeline-orchestration.md).

**Pre-map.** The record `premap.json` that step 4 writes: the project's build units, declared toolchains, packages
and commands, stated by file readers and by each build tool's own command run in the container
(`daodan/core/premap`). Where two sources disagree, the one with precedence stays and the other is kept as a
conflict. See [04 · Module discovery](../architecture/steps/04-find-modules.md).

**Preparation.** The phase of a container run before the command itself: it installs the tools and the project's
declared toolchains and restores its dependencies. See
[Container and egress](../architecture/services/container-and-egress.md).

**Provenance.** Where a fact comes from. A module has `build`, `declared`, `proposed` or `virtual`. A link has an
`origin`: `dedotto` (deduced by analysis), `dichiarato` (declared in a file) or `osservato` (observed in a run). An
edge also has a status, weakest first: `uncertain`, `declared`, `observed`, `inferred`, `confirmed`. In the `.daodan`
file every object version has a provenance too: `analysis`, `declared`, `identity` or `manual`.

**Registry (service registry).** The shipped catalog of technologies, frameworks, tools and external services that
gives each recognized technology its id, category and type (`daodan/data/service-registry.json`). See the
[ADR](../adr/2026-11-12-build-the-service-registry-from-pinned-public-catalogs.md).

**Review finding.** One defect the `senior-review` plugin reports. It must carry a file, a line, evidence, a severity,
a confidence, its premise and the premise's provenance; an eligible finding then faces one adversarial verifier. See the
[ADR](../adr/2026-12-11-anchor-review-findings-to-file-and-line-and-verify-them-in-isolation.md).

**Run.** One analysis of one project and the folder that holds its records: the snapshot `manifest.sqlite`, the
records of the steps beside it and the event journal `pipeline-events.jsonl`. See
[How Daodan works](../overview/how-daodan-works.md#how-an-analysis-is-started-and-where-its-results-live).

**`run_commands`.** The setting that says what step 7 may run: `none` (plan and list the offers only, the default),
`preselected` (the alternative each slot arrives with) or `chosen` (what the person picked). A slot is one folder and
runner. See [07 · Dynamic observation](../architecture/steps/07-run-and-observe.md).

**SCIP.** A file format for a whole-project code index: for each symbol, where it is defined and where it is
referenced. Compilers' indexers write it in the container and Daodan reads it as a graph to resolve calls
(`daodan/core/code_graph.py`). See the
[ADR](../adr/2026-11-27-resolve-calls-through-one-evidence-model-over-scip-indexes.md).

**Scope.** What an analysis of a target would read, counted before anything starts: the MCP tool
`codebase_map_scope` returns the target's inventory and what its perimeter leaves out, and starts no analysis. See
*Perimeter*.

**Secretlint.** A secret scanner. Daodan runs a pinned release outside the project and masks what it finds in every
text that goes to a model or leaves the machine. See
[Secrets and masking](../architecture/services/secrets-and-masking.md).

**Sigrid.** The design system whose components the App's screens are composed of, the package `@acaprino/sigrid`
at a pinned release (`viewer/package.json`). See the [ADR](../adr/2026-11-24-draw-graphs-with-sigrid-graphcanvas.md).

**Snapshot.** The structural reading of a project at one moment, `manifest.sqlite`: every file with its size, hash
and language, and every symbol, import, export and reference. Every later record is bound to it, so a changed file
is detected instead of trusted. See [02 · Code reader](../architecture/steps/02-read-code.md).

**Species.** The closed type of a node of the map, such as `modulo` (module), `file`, `database` or `schermata`
(screen). The full list is in the last section. See the
[ADR](../adr/2026-11-26-give-each-map-node-a-closed-species-and-derive-its-natures.md).

**stack-analyser.** The recognizer of a project's technologies, a fork of Specfy's. Daodan runs a pinned release in
its own Node, outside the analyzed project. See
[03 · Stack recognition](../architecture/steps/03-recognize-stack.md).

**Step.** One of the eight stages of the pipeline. Each answers one question, owns its facts and declares whether it
executes anything in the container. See [the architecture index](../architecture/README.md).

**Store.** Something the code writes to or reads from, such as a table, a queue or an event, named with its key by a
link rule of link `scrive` or `legge`. Writers and readers of the same store and key meet on one node,
`store:<store>/<key>`.

**Surface.** Two meanings. For a module, the kind of interface it shows a person: `web`, `webview`, `desktop`, `tui`,
`android`, `ios`, `windows`. For Daodan, a way to use it: the App, the MCP server and plugins, the command line; see
[Surfaces](../overview/surfaces.md).

**System map.** The map at the level a person names things: applications, screens, services, stores and actors, with
named flows between them. A model proposes it, and an arrow between two nodes with code holds only when the links
prove it. See [AI touchpoints](../architecture/services/ai-touchpoints.md).

**tree-sitter.** A parser library with one grammar per language. Step 2 reads source code from its syntax trees. See
the [ADR](../adr/2026-11-27-read-source-code-with-tree-sitter-except-sql-and-pl-sql.md).

**`unit_key`.** The unique, deterministic identifier of a build unit in a project. It is the unit's `name` when that
is unique, else `name@root`, else `name@root@tool`; an unnamed unit takes its `root`, or `root@tool` when the folder
holds more than one. See the
[ADR](../adr/2026-12-08-classify-build-units-on-four-orthogonal-axes-with-a-deterministic-key.md).

**Vago.** The command-line tool that discovers the local coding-agent harnesses installed on the machine, which
Mukade can then call. See the
[ADR](../adr/2026-12-09-call-every-model-through-mukade-and-discover-harnesses-with-vago.md).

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
| `dedotto`, `dichiarato`, `osservato` | `origin` of a link | deduced by analysis, declared in a file, observed in a run | `daodan/core/flows.py` |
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
| `confermato`, `proposto` | `grade` of a stated command (`GRADES`) | confirmed: stated by the person who runs Daodan; proposed: stated by an assistant or by another author | `daodan/core/commands.py` |

### Labels

| Value | Field or enum | English meaning | Defined in |
|---|---|---|---|
| `Tecnologie` | name of the node `group:technologies` | technologies | `daodan/core/visual.py` |
| `predefinita` | name of a flow's variant that has no profile, in the `.daodan` file | default | `daodan/core/project_rows.py` |
