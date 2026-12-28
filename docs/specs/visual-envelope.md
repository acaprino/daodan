# The visual envelope (`daodan/visual@1`)

[← Module preparation](module-preparation-and-start.md) · [L4 · Contracts 3 of 4](../README.md#l4--reference) · [Project file →](project-file.md)

The envelope is the map of one run as one JSON object: the nodes, the relations between them, the groups they belong
to, the flows and the gaps. `daodan/core/visual.py` builds it from the run's records and infers nothing: every state
in it is the value its producer wrote. This page lists what the code emits. Where the records come from is in
[Data model](../concepts/data-model.md); what the species, families and verbs mean is in
[Map model](../concepts/map-model.md); terms are in the [glossary](../concepts/glossary.md).

The values the code stores in Italian (`modulo`, `dedotto`, `attiva`, ...) are data. They are quoted as stored, with
an English gloss.

## Producing and versioning

- `visual.build_envelope(run_dir, symbols=True)` returns the envelope. With `symbols=False` no file's outline or card
  is read: the only symbol entities are the ends of flows.
- `schema` is the constant `"daodan/visual@1"` (`visual.SCHEMA`), the format's only version mark. A reader accepts
  an envelope by comparing `schema` with that exact text (`parseEnvelope` of `viewer/src/envelope.ts` refuses any
  other value).
- `visual.validate_envelope` checks that every end of a relation, a membership, a flow and a variant names an
  entity. `visual.export` writes a file only when the check passes, the snapshot was written by the current parser
  identity, and the card store did not change while the envelope was built.
- `visual.export` writes `visual.json` in `<store>/views/<run>/<digest>/`, where the digest is the first 16
  hexadecimal characters of the SHA-256 of the envelope without `meta.created_at`. An existing export is never
  rewritten.
- `entities` and `relations` are sorted by `ref`, `memberships` by `view`, `group`, `member`. `flows` keep the
  order of the links' entries; `gaps` keep the order they were found in.

## Top-level keys

| Key | Type | Meaning |
|---|---|---|
| `schema` | string | `"daodan/visual@1"` |
| `meta` | object | The run and the digests of what the envelope was built from |
| `entities` | list | The nodes |
| `relations` | list | The edges between nodes |
| `memberships` | list | Which node lies in which group, per view |
| `gaps` | list | What the map does not hold, with the reason |
| `flows` | list | One flow per entry point |
| `passive` | optional list | Reduced [ZAP records](project-file.md#technical_records) by application, without their storage identity. Absent when there are no valid reports |
| `profiles` | list | The declared deployment profiles. The key is absent when the project declares none |
| `technologies` | list | Every technology the stack step recognized |

### `meta`

| Field | Type | Meaning |
|---|---|---|
| `project_root` | string | The snapshot's `root` |
| `run_id` | string | The name of the run folder |
| `target` | string | The snapshot's `target`, relative to the root |
| `git` | object or null | The Git metadata the module graph's binding holds: `commit`, `branch`, `dirty` (null where `dirty_unknown` says why) and, where the origin gives one, `repository`, the repository's name there (`example/shop`) |
| `snapshot_digest` | string | The snapshot's logical digest |
| `modules_digest` | string | The module graph's `inputs_digest` |
| `cards_digest` | string or null | SHA-256 of the card store's rows for this project; null without a card store |
| `created_at` | string | UTC time, `YYYY-MM-DDTHH:MM:SSZ` |

## Entities

### Identity

An entity's `ref` is `<type>:<key>`. It is the node's identity: relations, memberships and flows name nodes by it,
and `technical` is the part after the first colon.

| `type` | `ref` | Source |
|---|---|---|
| `build` | `build:<module id>` | A module of provenance `build` |
| `virtual` | `virtual:<module id>` | A module of provenance `virtual` |
| `component`, `feature` | `<kind>:<module id>` | A declared or proposed module, by its `kind` |
| `external` | `external:<id>` | An external module, or a service the stack step recognized |
| `directory` | `directory:<path>` | Every folder above a file of the snapshot |
| `file` | `file:<path>` | Every file of the snapshot |
| `symbol` | `symbol:<path>::<name>` | A symbol of a file's outline, or an end of a flow |
| `store` | `store:<store>/<key>` | A store the link rules name |
| `technology` | `technology:<registry id>` | A recognized framework or tool |
| `group` | `group:technologies` | The one group, named «Tecnologie», present when a `technology` entity exists |
| `applicazione` (application) | `applicazione:<slug>` | An interface of `ui.json`, or a folder a browser explored |
| `dispositivo` (device) | `dispositivo:<name>` | The device of an application's surface |
| `schermata` (screen) | `schermata:<application key>/<slug>` | A page or screen of an application |

Paths are POSIX and relative to the snapshot's root. A slug that is already taken gets the suffix `-2`, `-3`, and so
on. A surface maps to a device as follows: `web` to `dispositivo:browser`; `webview` and `desktop` to
`dispositivo:desktop`; `tui` to `dispositivo:terminale`; `android`, `ios` and `windows` to the device of the same
name; any other surface to `dispositivo:<slug of the surface>`. An application with no surface has no device.

### Fields of every entity

| Field | Type | Values and meaning |
|---|---|---|
| `ref` | string | The identity, above |
| `type` | string | One of the types above |
| `name` | string | The display name |
| `technical` | string | `ref` without its `<type>:` prefix |
| `description` | string | Empty when there is none |
| `evidence` | list of `{path, line}` | Where the node is seen; `line` may be null |
| `gaps` | list | The module's own gaps; empty for other types |
| `location` | string | `internal` or `external` |
| `species` | string | One value of `node_model.SPECIES`, derived from `type` (and from `node_type` for an `external`) |
| `concrete` | boolean | False for the species `attore`, `entità`, `funzionalità`, `gruppo`, and for a module whose nature in the module graph is `logical` |

`species` by type: `build`, `virtual`, `component` give `modulo` (module); `feature` gives `funzionalità` (feature);
`directory` gives `cartella` (folder); `file` gives `file`; `symbol` gives `simbolo` (symbol); `store` gives `store`;
`technology` gives `tecnologia` (technology); `group` gives `gruppo` (group); `applicazione`, `dispositivo` and
`schermata` are species themselves. An `external` is `servizio o API` (service or API) unless its `node_type` is a
species, which then wins. The natures of a node are not written: readers derive them from the species
(`node_model.natures`).

### Fields by type

A field with no value is absent.

| Field | On | Type | Values and meaning |
|---|---|---|---|
| `provenance` | modules | string | `build`, `declared`, `proposed`, `virtual` |
| | recognized service, technology | string | `registry` |
| | application, device, screen | string | `ui` |
| `generators` | application, device, screen | list of string | `analysis` for static evidence, `model` for a model target, `run` for an observed page or application |
| `field_provenance` | classified or edited nodes | object | Per field, `{origin, producer, version, model}` without what is not recorded. A model judgement names `model` and producer `runnable`. A manual choice names `manual` and its revision `author` |
| `status` | modules | string | `confirmed`, `inferred`, `incomplete` |
| | recognized service, technology, application, device | string | `inferred` |
| | screen | string | `confirmed` or `inferred` |
| `languages`, `toolchains` | modules | as in the module graph | The module's languages and toolchains |
| `technologies` | modules | list of string | The registry ids the module's files declare; absent when empty |
| `frameworks`, `services`, `tools` | modules | list of string | Registry ids, by category |
| `libraries` | modules | list of object | `ecosystem`, `name`, `path`, `line`, and when known `version`, `id`, `title` |
| `module_category` | modules | string | `module` or `support`, from `runnable-box.json` |
| `module_kind` | modules | string | `app`, `service`, `worker`, `cli`, `library`, `plugin`, or `workspace`, `config`, `tooling`, `test`, `benchmark`, `example`, `docs` |
| `surfaces` | modules | list of string | `web`, `webview`, `desktop`, `tui`, `android`, `ios`, `windows` |
| `runnable` | modules | boolean | Whether the module runs |
| `path` | directory, file, symbol | string | The path |
| `lines` | file | integer | The file's line count |
| | symbol | `[start, end]` | The symbol's lines; absent on a symbol known only as the end of a flow |
| `freshness` | symbol | string | The card's state: `fresh`, `stale_body`, `stale_interface`, `stale_callee`, `orphan`, `uncovered` |
| `node_type` | store | string | The type its link rule names, from `flows.NODE_TYPES`; absent when the rule names none |
| | recognized service, technology | string | The type of the registry entry; absent when it has none |
| | application, device, screen | string | `applicazione`, `dispositivo`, `schermata` |
| `site` | recognized service | string | The registry entry's site |
| `mark` | external, technology | string | The registry id whose logo exists; the page asks `/api/mark?id=<mark>` |
| `surface`, `ui_kind`, `technology` | application | string | From `ui.json`; `ui_kind` is `app`, `docs` or `workbench` |
| `root` | application, screen | string | The interface's folder |
| `flows` | screen | list of string | The refs of the flows that start on the screen; absent when there is none |

A symbol's `description` is the purpose its card records. The four classification fields of a module are written
only when `runnable-box.json` ran and holds a verdict for that module, each only when the verdict gives it.

No producer in `visual.py` writes an `address`. An entity that carries one has it passed through
`visual.sanitize_address`, which drops credentials, query and fragment.

## Relations

`ref` is `<kind>:<source>-><target>`, with a suffix that keeps parallel relations apart, given per kind below.

| Field | Type | Meaning |
|---|---|---|
| `ref` | string | The identity |
| `kind` | string | See the table below |
| `source`, `target` | string | Entity refs |
| `status` | string | `confirmed`, `inferred`, `uncertain`, `observed`, `declared`; never more certain than the weaker of the two nodes ([the status rule](#generators-and-the-status-rule)) |
| `generators` | list of string | Who produced the relation: `analysis`, `model`, `run`, in that order ([generators](#generators-and-the-status-rule)) |
| `evidence` | list of `{path, line}` | At most 20 sites |
| `counts` | object | `{<kind>: n}`: how many sites the relation stands for. Present on the rows below that name it |

| `kind` | Between | Status | Extra fields and `ref` suffix |
|---|---|---|---|
| `contains` | directory and its child | `confirmed` | |
| `contains` | device and application | `inferred` | |
| `contains` | application and screen | `inferred`, or `observed` for a page a browser opened | |
| `defines` | file and symbol | `confirmed` | |
| `imports` | two files | `confirmed` | |
| `calls` (resolved call) | two files | The call's confidence, `confirmed` when it has none | `counts.calls`; suffix ` observed` when observed, then `conflict: true` and suffix ` conflict` when the site has conflicting destinations. Evidence of such a call also carries `resolver` and `conflict` |
| `calls` (route link) | two files | `confirmed`, `uncertain`, `observed`, `declared` | `link_type: "rest"`, `key` (the route), `origin`, `counts.calls`; optional `grades`, `observed`, `profile`, `profile_site`, `condition`. Suffix ` rest <key>`, then the status when it is not `confirmed`, then ` @<profile>` |
| `reads` | reader's file and writer's file | `confirmed`, `uncertain` | `link_type: "store"`, `key` (store and key), `origin: "dedotto"`, `counts.reads`; optional `profile`. Suffix ` store <key>`, then the same rule |
| the module graph's kinds (`declares`, `contains`, `imports`, `calls`, `uses`) | two modules | The edge's `status`, `confirmed` when it has none | `counts.<kind>` |
| `uses` | file and recognized service | For a declared sign the status of the service's node: `inferred` for a service the registry proposes, the module's own for one the project declares. Else `uncertain` with suffix ` uncertain` | `counts.uses` |
| `uses` | module and technology | `inferred`, as the technology's node | `counts.uses` is 1 |
| `uses` | application and its module | `inferred` | |
| `on` | application and device | `inferred` | |
| `on` | module and the Compose service that starts it | `inferred` | `generators` is `["model"]`; the evidence is the service's own |
| `triggers` | screen and handler symbol | `confirmed`, or `observed` for a page a browser opened | |
| `attiva` (triggers) | screen and the screen a press opened | `observed` | `control_name`, `control_role` (null when the control has none), `event` (`click`), optional `opened_by`. Suffix ` click:<control name>` |

The statuses of the table are those the envelope holds, after [the status rule](#generators-and-the-status-rule).

`origin` on a link relation is one of `dedotto` (deduced), `dichiarato` (declared), `osservato` (observed). `grades`
lists the grades the link holds. A route link is `uncertain` when the call site has conflicting destinations or when
several files offer the route. A link whose two ends lie in one file, or whose end is no entity, gives no relation.
A screen's entity has the status `confirmed` when a browser opened its page: `observed` is a grade of relations.

### Generators and the status rule

Both are set for every relation in one place, `visual._finish_relations`, after all entities are in
([decision](../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)).

- **`generators`** says who produced the relation, as `origin` says how and `status` how far to trust it. It lists,
  in this order, `analysis` (the static analysis of the code: an analyzer's answer, a declaration, a join that
  needs no rule), `model` (a rule or an answer a model wrote, applied by Daodan's code) and `run` (a recorded
  execution in the container). `edge_view.generators` derives it from the relation's own fields: `run` when its
  status or one of its `grades` is `observed`, or its origin is `osservato`; `model` when it sums a link that exists
  through a rule of `flow-rules.json` (`rule` on the edge of `flow-links.json`); `analysis` for a static relation
  with no such rule. A link relation lists the generators of every link it sums. The relations a target of
  `ui.json` gives (`on`, `contains` from its device, `uses`, and `contains` to the screen of an application with no
  page) are `["model"]`, or `["run"]` for a folder the browser explored and no target of `ui.json` names. The `on`
  from a module to the Compose service that a model says starts it is `["model"]` too.
- **The status rule.** A relation is never more certain than the weaker of its two nodes. The order, weakest first,
  is `uncertain`, `declared`, `observed`, `inferred`, `confirmed` (`node_model.STATUSES`); an entity with no
  `status`, or an `incomplete` one, is as certain as a `confirmed` one. A relation asked as `confirmed` beside an
  `inferred` node is `inferred`; an `uncertain`, `declared` or `observed` one keeps its status. The `ref` keeps the
  suffix of the status the producer asked.

## Memberships

`{member, group, view}`: `member` and `group` are entity refs, `view` is `physical` or `logical`.

| Member | Group | `view` |
|---|---|---|
| file or directory | the directory that holds it | `physical` |
| file | a `build` or `virtual` module that holds it | `physical` |
| file | a declared or proposed module that holds it | `logical` |
| technology | `group:technologies` | `logical` |
| application | its device | `logical` |
| screen | its application | `logical` |

A file belongs to every module that holds it, so one member can have several groups in one view.

## Flows

One flow per entry of the links, in the links' order.

| Field | Type | Meaning |
|---|---|---|
| `ref` | string | `flow:<digest>`; the digest identifies the binding site of the entry |
| `entry` | string | The ref of the symbol the flow starts from |
| `entry_kind` | string | The kind of entry, below |
| `field_provenance` | object | When supplied, `entry_kind` names its origin and producer `entries`. A manual name records the revision author under `label` |
| `site` | string | `path:line` of the entry |
| `column`, `label`, `event`, `shape` | number, string | Present when the entry has them |
| `complete` | boolean | False when the trace met a gap, a barrier, a boundary or its budget |
| `nodes` | list of string | The refs the flow reaches, sorted |
| `steps` | list | The steps, below |
| `variants` | list | One per profile; absent when no step is tied to a profile |
| `divergences` | list | Where the profiles branch; absent when there is none |
| `succession` | list | [What follows each step](#succession). Present only when it was read in the source |
| `gaps` | list of `{site, reason}` | What stopped the flow. A call the analysis leaves open adds `candidates`, `resolver` and `confidence` |

`entry_kind` is one of the ten kinds of `daodan/data/entry-queries.json`: `controllo dell'interfaccia` (interface
control), `rotta` (route), `comando` (command), `messaggio` (message), `evento hardware` (hardware event), `orario`
(schedule), `cambio di un dato` (data change), `avvio di un processo` (process start), `evento del repository`
(repository event), `evento del sistema operativo` (operating system event); or, from a link rule, `azione` (action)
or `lavoro pianificato` (scheduled job).

An entry whose binding is unproved gives a flow with its entry as the only node, no steps, `complete: false` and one
gap with the reason.

### Steps

| Field | Type | Values and meaning |
|---|---|---|
| `source`, `target` | string | Entity refs. A link end `module:<name>` becomes the module's ref, or `external:<name>` or `technology:<name>` when such an entity exists |
| `type` | string | `chiama` (calls), `attiva` (triggers), `scrive` (writes), `legge` (reads), `usa` (uses) |
| `origin` | string | `diretto` (a resolved call), `dedotto` (deduced), `dichiarato` (declared), `osservato` (observed) |
| `generators` | list of string | Who produced the step's link: `analysis`, `model`, `run` ([generators](#generators-and-the-status-rule)) |
| `site` | string | `path:line`, or a path alone |
| `route` | list of string | Service, method and path, on a route link |
| `confidence` | string | The grade of the evidence, when the link carries one, for example `observed` or `declared` |
| `handler_confidence` | string | Evidence for the binding to an event handler when available |
| `resolver` | string | The tool that resolved the call |
| `conflict` | boolean | Conflicting destinations at the site |
| `grades` | list of string | The grades the edge holds |
| `observed` | object | What the run observed for the link |
| `profile`, `profile_site`, `condition` | string | The profile the step belongs to, the site that declares it, and the condition |

Only `source`, `target`, `type`, `origin`, `generators` and `site` are always present.

### Variants and divergences

A variant is `{name, profile, condition, complete, nodes, steps, gaps}`: `name` and `profile` are the profile's
name, `condition` joins the conditions of its steps with `; ` or is null, and the rest are as on a flow, traced with
only the edges active in that profile. When a flow has variants, its own `steps` and `nodes` are the union of the
variants'.

A divergence is `{node, site, branches}`: a source node and site from which steps of two or more profiles leave.
Each branch is `{profile, target, code_site, grade}` with optional `config_site` and `condition`; `grade` is the
step's confidence, else `declared` for a declared step, else `confirmed`.

### Succession

The order of `steps` says nothing of what causes what. A flow whose succession was declared by a reference has one item
per step, `{step, next}`: `step` is the place in `steps`, from 1. `next` lists the steps that follow as `{to, site}`,
with `when` (the condition), `else: true` (no `when` of the step holds) or `when: null` with `gap` (a condition nobody
could read). An empty `next` ends the flow. A step with no `next` was not verified.

`app_view.flow` puts `next` on each step, makes `parent` the first step that leads to it, and leaves both as they were
when a profile keeps only some of the steps. An analysis writes no succession.

**Example.** In the example shop the fraud check is step 2. Its `next` leads to step 3 with `when: "the check passes"`
and to step 4 with `else`. The App writes both under step 2, and «fine del percorso» under steps 3 and 4.

## Gaps

`refs` lists affected entities and can be empty. `reason` explains the gap. A flow or variant
uses `site` in place of `refs`. Optional fields include `kind`, `scope` (`module`, `entry_source`, `passive` or
`link`), `source`, `cause`, `remedy`, `detail`, `symbol`, `key`, `candidates`, `offered` and `generators`.
Entry source gaps apply to the inventory of starting points. The following cases produce gaps.

- a file whose symbols were cut at the readers' limit of 1000;
- an external module with no resolved evidence;
- a member shared by several modules (`shared_member: <member>`);
- every gap of the module graph and the entry sources, including stale or unreadable browser observations
- an unreadable `runnable-box.json` or `compose-services-box.json`;
- static links that could not be computed;
- every gap of the links, as `flow: <reason> (<site>)`;
- a relation of the finished envelope that names no entity, or is more certain than the weaker of its two nodes
  (`visual.incoherent_relations`). This gap also has `kind: "incoherent_relation"`, `relation` (the relation's ref)
  and `remedy`; its `reason` is `incoherent_relation: <ref>: <cause>` and its `refs` are the relation's nodes that
  exist. The relation is left as it is.

The structure of a gap in general is in [Gaps](../concepts/gaps.md).

## Profiles

Each item is `{profile, tool, declared_in, units}`, sorted by those three first fields, with the deployment the
profile declares when it has one:

| Field | Type | Meaning |
|---|---|---|
| `profile` | string | The profile's name |
| `tool` | string | The tool that declares it; empty when unknown |
| `declared_in` | string | The file that declares it |
| `units` | list of string | The units active in the profile |
| `workloads` | list | `{name, images, ports}` and, when a module builds its image, `module` (an entity ref) |
| `services` | list | `{name, ports, targets}` |
| `artifacts` | list | The built artifacts as the pre-map holds them, each with `module` when one builds it |

## Technologies

One item per entry the stack step recognized, of every category.

| Field | Type | Meaning |
|---|---|---|
| `id` | string | The registry id |
| `name` | string | The display name |
| `type` | string | The registry entry's type; `altro` (other) when it has none |
| `category` | string | `framework`, `library`, `tool`, `service` |
| `mark` | string | The id again, when the registry has a logo for it |
| `paths` | list of string | The files with a declared sign, sorted |
| `evidence` | list of `{path, line}` | The declared sites by which a module holds the technology |

Only frameworks and tools are also entities (`technology:<id>`); a recognized service is an `external` entity; a
library stays in its modules' `libraries`.

## Consumers

| Consumer | How it reads the envelope |
|---|---|
| The live explorer (`codebase_map_ui` of the MCP server) | `visual.live_routes`: `/data/visual.json` answers the full envelope, built at each request; `/api/view`, `/api/flow` and `/api/symbols` answer projections that `app_view` computes from a cached envelope built with `symbols=False` |
| `daodan visual envelope RUN_DIR [--out FILE]` | Prints or writes the envelope |
| `daodan visual export RUN_DIR`, `daodan visual serve EXPORT_DIR` | Publishes `visual.json`, and serves it with the viewer; `/api/view` and `/api/flow` are computed from the file |
| `daodan/core/app_view.py` | Groups the entities by module or folder, counts relations between groups and projects flows onto what is open. It reads a file's symbols on demand (`visual.file_symbols`) |
| The viewer (`viewer/src`) | Draws what `/api/view` and `/api/flow` answer. `viewer/src/envelope.ts` holds the envelope's types and `parseEnvelope`, which checks the schema, the lists `entities`, `relations` and `memberships`, the `view` of each membership, and that every reference names an entity |
| The App (`daodan/core/app.py`) | Takes the cached envelope without symbols and records it in the project file |
| `daodan/core/project_rows.py` | `from_envelope` turns the envelope into the rows of one revision; `to_envelope` rebuilds an envelope from the head revision of a `.daodan` file. The row format is in [the project file format](project-file.md) |

## The envelope read from a project file

`project_rows.to_envelope` answers the same schema and top-level keys from the head revision of a `.daodan` file,
with no run. It differs from the envelope of a run in these fields:

| Where | Difference |
|---|---|
| `meta` | `project_name`, `project_uuid`, `head_rev`, `created_at` (the analysis's start), `daodan_version`, `repository_uri`, `git_commit`, `git_committed_at`, `snapshot_digest` |
| entity | `technical` repeats `name`; `provenance` is the provenance of the stored version; `path` only on a file and a directory; of the fields by type only `node_type`, `mark`, `languages`, `technologies`, `libraries` and the module classification are restored |
| entity, flow | `manual: true` when the stored version carries a manual edit; `analysis_name` when the name was changed by hand; `conflict: true` when one of its edits has an open conflict |
| flow | `label` is always the stored name; `entry_kind` is `azione` when none is stored; `nodes` are in the order the steps reach them |
| step | `confidence` is always present; `label` is present when the stored step's label is not its verb |
| variant | `name`, `profile`, `condition`, `nodes`, `steps` only |
| `profiles` | Only `profile` is filled; `tool` and `declared_in` are empty and `units` is an empty list |
| lists | In the order of the stored rows, not sorted |

On the envelope of a run, the App lays the manual edits of the project file with `project_file.applied`: the same
three marks (`manual`, `analysis_name`, `conflict`), with the chosen name and description.

The envelope recorded in the project file is the one without symbols; the reason is in the ADR
[Version in the `.daodan` the envelope the App shows, without symbols](../adr/2026-11-28-version-the-envelope-the-app-shows-without-symbols.md).

---

[Reading guide](../README.md#l4--reference) · [How does the map persist across revisions? →](project-file.md)
