# Cross-cutting · Views and the project file

[← Algorithms](../algorithms.md) · [L3 · Understand the graph](../../README.md#shared-services) · [Arrows through hidden nodes →](hidden-node-projection.md)

> **Role:** How the map leaves the run folder and reaches a person: the envelope, the views computed from it, the
> servers that answer the two pages, and the `.daodan` file that keeps the map between analyses.  
> **Formats:** [Visual envelope](../../specs/visual-envelope.md) · [Project file](../../specs/project-file.md) ·
> **Meanings:** [The map model](../../concepts/map-model.md) · **Index:** [`docs/architecture/README.md`](../README.md)
> · **Related:** [Surfaces](../../overview/surfaces.md) · [Secrets and masking](secrets-and-masking.md)

## Responsibility

Turn the artifacts of a run ([data model](../../concepts/data-model.md)) into one document, the envelope
`daodan/visual@1`, compute on the service every view a page draws from it, serve those views on `127.0.0.1` to the
explorer (the map page) and to the App, and record the envelope as revisions of the repository's project file,
where a person's manual edits live. Nothing here analyses the project: every module composes what the nine steps wrote.

## Contract

**Reads.** The run's `state.json` and snapshot, the module graph, the stack record, the recorded link rules
(`flow-rules.json`) and the links they give, the `runnable` and `compose_services` records, `ui.json`, the card store
(`cards.sqlite`), the service registry and its marks, the recorded and the declared system map (`system-map.json`,
`codebase-system-map.json`), and the project file.

**Writes.**

| What | Where | Writer |
|---|---|---|
| A published envelope | `<store>/views/<run>/<digest>/visual.json` | `visual.export` |
| The system map | `system-map.json` beside the snapshot's manifest | `system_map.record` |
| Revisions, manual edits, conflicts | the repository's or local target's `project.daodan` | `project_file` |
| Cards | `cards.sqlite` of the analysis root | `card_store.write_cards` |
| The explorer's requests | Daodan's shared cache folder, `explorer/<hash of the store path>.json` | `MapService.ui_request` |
| Run events and the store pulse | `runs/<id>/mcp-events.json`, `<store>/live-pulse.jsonl` | `MapService._event` |

It also derives the module graph and the stack record when they are not fresh (`visual._derived`).

**Guarantees.**

- A view is computed in one place, `app_view`, for every server
  ([ADR](../../adr/2026-12-12-build-the-map-on-the-service-draw-it-with-graphcanvas-and-elk-and-serve-it-on-one-transport.md)).
  The pages draw what they receive.
- A node's species comes from a closed list and its natures are derived, never stored
  ([ADR](../../adr/2026-11-26-give-each-map-node-a-closed-species-and-derive-its-natures.md)).
- Every reference of a published envelope names an entity (`visual.validate_envelope`), and a published export is
  never rewritten.
- Each server listens on `127.0.0.1` only, matches paths exactly against a list built at start, refuses a request
  whose `Host` is not its own, and allows no other origin.
- A revision of the project file is written whole or not at all, after the head it was made on is compared and the
  resulting state is checked.
- A manual edit is written only to the project file
  ([ADR](../../adr/2026-11-28-write-manual-edits-only-to-the-daodan-file.md)).

### Contract departures

None found: the [pipeline contract](../../specs/pipeline-contract.md) states nothing about these modules that the
code contradicts. The limits of what the views build are under [Gaps](#gaps).

## Mechanics

### Node model (`node_model.py`)

Four functions derive what is never stored: `species_of(node)` from the node's `type` (an unknown type raises
`ValueError`), `natures(species, position, contained)`, `concrete(species, realization)` and `edge_family(kind)`.
The lists they read are explained in [the map model](../../concepts/map-model.md#species). `STATUSES` is the one
order of a relation's statuses, weakest first, and `relation_status(status, *ends)` gives a relation the status it
has between two nodes: its own, or the weaker node's.

### Envelope (`visual.py`)

`build_envelope(run_dir, symbols=True)` collects entities and relations by `ref` (`_collector`), in this order:
modules with the `runnable` classification and their edges, with the Compose service each runs on
(`compose_services`); the stack of each build unit; files and directories from
the snapshot's file headers; symbols from the outlines with card freshness and purpose (`_symbols`, skipped with
`symbols=False`); file relations and resolved calls; external services and technology nodes from the stack record;
memberships; flows and link relations (`_flows`); devices, applications and screens from `ui.json` (`_ui_nodes`).
Then every relation receives its `generators` and its status, never more certain than the weaker of its two nodes
(`_finish_relations`). Last, every address is stripped of credentials, query and fragment (`sanitize_address`),
every entity receives `species` and `concrete`, and the finished relations are checked (`incoherent_relations`): one
that breaks the rule is a gap `incoherent_relation`, not a correction. A relation keeps at most 20 evidence sites. The fields, the validation and the publishing
by `export` are in the [envelope specification](../../specs/visual-envelope.md#producing-and-versioning); the
command-line forms in the [CLI reference](../../reference/cli.md#daodan-visual).

- `file_symbols(run_dir, path)` reads one file's symbols and the resolved calls that start or end in it. The views
  use it when a file opens, so the cached envelope carries no symbols.
- `inputs_stamp(run_dir)` is the identity of the data an envelope is built on: the link inputs and the identity of
  each file `build_envelope` reads, with its SQLite log. `settle` writes what the build derives first, so the stamp
  taken next describes what the build leaves.
- `export` writes into a temporary folder beside the destination and moves it in place.

### The local server (`visual.make_server`)

One HTTP server class serves every surface. It takes the viewer's files, listed once at start (a link in the assets
is never served), further folders served under a name (`mounts`), and five optional maps from an exact path to a
function:

| Map | Method | Rules |
|---|---|---|
| `routes` | GET | JSON answer |
| `files` | GET | a file or 404; the token may come in the query |
| `stream` | GET | server-sent events; the token may come in the query |
| `actions` | POST | `application/json`, a JSON object of at most 16 KiB; `Origin` must be this server |
| `uploads` | POST | `application/octet-stream` of at most 64 MiB (`MAX_UPLOAD`); `Origin` must be this server |

- **Host.** A request whose `Host` is not `127.0.0.1:<port>` or `localhost:<port>` answers 421.
- **Token.** With a `token`, every route, stream, file, action, upload and `/data/visual.json` needs it, compared
  with `hmac.compare_digest`: in the header `X-Daodan-Token`, or in the query where the table says so. A wrong one
  answers 403. The static files need no token.
- **Refusals.** An action with an unknown path, another origin, another content type or a body outside the size
  limit answers 403 before the body is read; an upload that is empty or over the limit answers 400.
- **Errors.** A `ValueError`, a missing parameter or an unreadable file raised by a function answers 400; a project
  another helper holds (`confinement.ProjectBusy`) 503; any other error 500, with its traceback on stderr.
- **Headers.** Every answer carries `Cache-Control: no-store`; every answer but a stream carries the content
  security policy too.

Three route sets plug into it:

- `live_routes(service, cache)`, over one `MapService`: `/api/runs`, `/api/events`, `/api/modules`, `/api/stack`,
  `/api/pulse`, `/api/requests`, `/api/findings`, `/api/view`, `/api/flow`, `/api/symbols` and `/data/visual.json`
  (the full envelope, built at each request).
- `export_routes(export_dir)`, over one published `visual.json`: `/api/view` and `/api/flow`. `daodan visual serve`
  uses it, without a token.
- `live_stream(service)`: `/api/stream` sends a `snapshot` frame, then `update` frames with new run events and
  pulse lines, for `max_seconds` (15 by default, at most 60).

### Views (`app_view.py`, `view_cache.py`)

`view(envelope, groups, shown, symbols_of, natures, mode, profile)` answers one graph. What a person sees at each
part, and the limits of a view, are in [Depth](../../concepts/map-model.md#depth-opening-and-closing),
[Nature filter](../../concepts/map-model.md#nature-filter),
[Summarised arrows](../../concepts/map-model.md#summarised-arrows) and
[No limit](../../concepts/map-model.md#no-limit).

1. `_top` builds the first grouping, by module when the envelope has two or more code modules, otherwise by
   directory.
2. `_open` replaces each id of `open` by what it holds, in blocks of `BLOCK` children (`_block`); a file's symbols
   are read for that file only.
3. `levels` reads the natures to build: `persone`, `codice` and `fisico` (`SUPPORTED_LEVELS`), and `fisico` only
   beside `codice`. Without `levels` the view shows `codice` and `fisico`, plus `persone` when the envelope has UI
   nodes.
4. `_view_relations` selects the named profile's relations and the common ones. With no profile selected,
   all profiles enter the view. A selected profile also supplies its deployments (`_deployments`).
5. `_edges` lifts each relation to the node that shows each end. It computes the
   [summary](../../concepts/map-model.md#summarised-arrows) from every relation in the group. It orders
   relations by reference before taking the first 20 sites. Calls with the same reference are ordered
   by path, line and resolver. The graph and the flow use the same arrow identifier (`_edge_key`).
6. `_filter` applies the nature filter. `highlight` dims the other nodes. `hide` retains dense junctions
   as dim nodes and calls `system_levels._contract` to [project arrows through hidden nodes](hidden-node-projection.md).
   Each path uses at most one named profile. Within an open group, hidden steps left outside
   the projected paths can connect to the group's frame. The frame ends the path.

`flows_list` answers the summary of every flow and `flow` one flow step by step with the same opening; a closed
group the flow crosses lists in `to_prove` the paths no arc inside it joins
([Following a flow across groups](../../concepts/map-model.md#following-a-flow-across-groups)). `symbols` answers a
file's symbols and calls for the inspector. `premap`, `entries` and `unlinked` shape the pre-map, the entry points
and the unlinked calls for the App.

`ViewCache` keeps the envelope without symbols and up to `LEVELS` (64) answers for one run or one
`.daodan` file. It evicts the least recently used answer first. Concurrent requests for the same
view share a computation. Different views can run in parallel. The envelope is rebuilt when
`inputs_stamp` or a verified source changes. `view_params` and `flow_params` parse `open`, `natures`,
`mode` and `profile`. Only the graph accepts `levels`. When both requests use the same filters,
the flow can identify a step's projected `via` arrow while preserving its original proof.

### System map (`system_map.py`, `system_levels.py`, `system_brief.py`)

The system map is the model-proposed layer of named nodes, flows and areas (`daodan/system-map/v1`), reached through
the MCP tool `codebase_map_flows` ([MCP tools](../../reference/mcp-tools.md#flows-and-the-system-map)) and, in the
App, through `/api/app/map`.

- `system_brief.brief` composes, without a model, what the steps already produced. `fit` cuts the brief to what is
  left of `LIMIT` (31 800 characters of JSON) after the other keys of the answer.
- `system_map.record` validates a proposal (`validate`), verifies it on the links (`_verify`), merges it into the
  recorded map and writes `system-map.json`. An arrow between two internal nodes is proved by a link, by a write
  and a read of one store key, or by a synchronous `chiama` link in the opposite direction returning `trasferisce`,
  or refused; an arrow with an end that is not internal, or of kind
  `stessa informazione` (same information) or `trasforma` (transforms), is declared and cites an existing
  `path:line`. `module_records._member` resolves exact symbol names, unambiguous nested scope suffixes, and module- or
  class-scope bindings and properties.
- `system_map.load` answers the recorded map with the project's declared records (`codebase-system-map.json`) over
  it, verified again on the current snapshot.
- `system_levels.view(system, flow, levels, links)` shows each node at the first requested nature it has.
  It uses the [same projection](hidden-node-projection.md#contract) to combine steps of the named flow,
  checking the storage keys at hidden entities. `inside` opens one node.

### Project file (`project_rows.py`, `project_file.py`)

The format and its rules are in the [project file specification](../../specs/project-file.md); the decisions are
[one SQLite file](../../adr/2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md) and
[one format version](../../adr/2026-12-12-change-the-daodan-format-in-place-without-migrations-and-raise-its-version-at-each-change.md).

`project_rows` holds no connection to the file; it converts.

- `from_envelope(envelope, hashes)` gives the rows of one revision from an envelope built without symbols
  ([ADR](../../adr/2026-11-28-version-the-envelope-the-app-shows-without-symbols.md)).
- `reconcile(db, head, rows, hashes, unread)` gives each row the object id it continues
  ([rule](../../specs/project-file.md#recognising-the-same-node-at-re-analysis)).
- `to_envelope(db)` rebuilds an envelope from the head revision, so a saved file opens with no checkout
  ([differences](../../specs/visual-envelope.md#the-envelope-read-from-a-project-file)).

`project_file` owns the SQLite file.

| Function | What it does | Rule |
|---|---|---|
| `open_project` | checks the file, then turns trusted schema off, with foreign keys on; opens a copy protected with a password in memory, with the key `unlock` makes | [Recognising and opening the file](../../specs/project-file.md#recognising-and-opening-the-file) |
| `create`, `commit`, `check` | write a new file beside the path and move it in place; write one revision | [Integrity at save](../../specs/project-file.md#integrity-at-save) |
| `analyse` | reconciles the incoming rows, merges the manual edits on them (`_merge_all`), computes what opens and closes (`_delta`), calls `commit` | [Manual edits and conflicts](../../specs/project-file.md#manual-edits-and-conflicts) |
| `edit`, `release`, `resolve` | set one field by JSON Pointer (the App allows `name` and `description`, `FIELDS`), let it follow the analysis again, settle a conflict | the same |
| `confirm`, `pair` | settle an identity proposal | [Recognising the same node](../../specs/project-file.md#recognising-the-same-node-at-re-analysis) |
| `applied`, `history`, `conflicts`, `changes` | lay the manual edits on a run's envelope; read the revisions | |
| `copy` | consistent, whole copy, sealed with a password where one is chosen; nothing in it is approved at the new place | [Copies](../../specs/project-file.md#copies), [ADR](../../adr/2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md) |

### Card store (`card_store.py`)

A card is a model's reading of one symbol. Cards outlive a run, so they live in `cards.sqlite` of the analysis root
(`default_cards_path`), keyed by project root and symbol id, each with the digests of the symbol it was written
against. `validate_card` refuses an unknown field and bounds a card: `MAX_CARD_BYTES` (8 KiB) packed,
`MAX_FIELD_ITEMS` (40) items a list, `MAX_TEXT` (2000) characters a text. `write_cards` writes all rows or none.
The envelope's `meta.cards_digest` is the digest of the store's rows.

### The App server (`app.py`)

`daodan app` ([CLI reference](../../reference/cli.md#daodan-app)) starts one server with a fresh token and prints
`http://127.0.0.1:<port>/app/?token=<token>`. It mounts the App page under `/app/` and the explorer at `/`.

**One active repository.** `App` holds one `service` and one `context`. `select` refuses while a preparation, a
question to the engine, the link search or the system mapping runs; it clears the selection and prepares the new
one off the request: checkout, then a `MapService` beside the checkout and the run
`app-<first 12 digits of the commit>`. Before a selection the routes that need a repository answer 400, «no
repository is selected». Opening a `.daodan` file replaces the selection with a context that has no service: views
come from `ViewCache.for_project_file`, and the source of a file cannot be read. One that a password protects does not
replace it yet: its name is `locked_file` in the App's state until `project/unlock` brings the password or leaves it closed.
`locked_file_edited` beside it is true for the copy restored after a restart of the server, which may hold edits, and
false for a file just opened. `{"forget": true}` asked when no file waits is no error.

**After the pass.** When the selected run's pass ends `fresh`, `_follow` finds the links, maps the system, then
`_record` passes the cached envelope to `project_recording.record`. When a person's own request for the links or the map
ends, `_keep` records the graph again. After the delivery and freshness checks and
the mirror write, `snapshot.publish_run` uses that same writer with `visual.build_envelope(symbols=False)`.
Both paths add the records beside the graph and call `project_file.create` for the first revision and
`project_file.analyse` thereafter. [Recording a published run](../../specs/project-file.md#recording-a-published-run)
describes the destination and the independent result of the project write.

| Purpose | Endpoints under `/api/app/` |
|---|---|
| Repository | `check`, `select`, `retry`, `state` |
| Views of the run | `premap`, `entries`, `unlinked`, `paths`, `graph`, `flow`, `symbols`, `source`, `mark`, `changes`, `security` |
| Project file | `project/history`, `project/object`, `project/records`, `project/field`, `project/conflicts`, `project/edit`, `project/release`, `project/resolve`, `project/confirm`, `project/open`, `project/upload`, `project/unlock`, `project/save`, `project/network`, `project/logs` |
| Running the project | `command`, `run`, `foresee`, `egress`, `dialogue`, `vault`, `start-file` (an upload of at most 1 MiB, only for [a path a start has](../../specs/module-preparation-and-start.md#before-the-approval)), `start-file/remove` |
| Engine | `engine`, `engine/harnesses`, `engine/models`, `probe`, `ask`, `ask/stop`, `answer`, `link`, `map` |

The explorer's routes (`live_routes`) are bound to the active service; `/api/view`, `/api/flow` and `/api/symbols`
for the active run go through the App's own views, which overlay the manual edits (`_overlay`, cached by project
UUID and head). `/api/stream` adds an `app` frame with the App's state, first and whenever it changes.

### The live explorer through MCP (`mcp_server.py`, `mcp_service.py`)

`codebase_map_ui` starts the explorer server once per MCP server process, with `live_routes`, `live_actions`,
`live_stream` and a fresh token. The three explorer tools and the resource `daodan://project/live` are in
[MCP tools](../../reference/mcp-tools.md#explorer).

- **What the page may do** (`live_actions`): record a request for the host session (`POST /api/requests`, a text of
  at most 2000 characters, at most 200 open requests) and create a run (`POST /api/runs`), which starts no model.
  Everything else is a read.
- **Findings.** `ui_findings` reads the `retained_findings` or `findings` of the result files a closed request
  names.
- **Journals.** `MapService._event` appends a numbered event to the run's `mcp-events.json`, at most 10 000, and a
  line to the store's `live-pulse.jsonl` (`snapshot.append_live_pulse`). `/api/events`, `/api/pulse` and
  `/api/stream` read them with cursors.

### How the two pages consume the service

Both pages ask through `viewer/src/http.ts`: the token in `X-Daodan-Token`, a 503 or 429 asked again every 2
seconds for reads, never for posts.

- **The map** (`viewer/src`) lists the runs (`/api/runs`), reads `/api/view` and `/api/flow` (`model.ts`) and polls
  `/api/events`; a `phase_completed` event makes it read the view again (`main.tsx`). When `/api/runs` does not
  answer it treats the server as a static export.
- **The App** (`viewer/app`) observes `/api/stream` with `max_seconds=60` and the token in the query (`server.ts`),
  and reads and posts the `/api/app/*` endpoints from `model.ts`. Its link to the map is
  `/?token=<token>&run=<run id>` on the same server.

## Gaps

The service reports [gaps](../../concepts/gaps.md) in the answer where they arise.

| Answer | Where to look |
|---|---|
| Graph (`app_view.view`) | `gaps` carries the [envelope gaps](../../specs/visual-envelope.md#gaps) and any gaps from reading opened files, including the call limit in `file_symbols`. The graph uses `refs` and `reason` for a projection gap. |
| Flow (`app_view.flow`) | `gaps` comes from the flow or its selected variant. [`to_prove`](../../concepts/map-model.md#following-a-flow-across-groups) lists unconnected entries and exits inside closed groups. A step's `edge_reason` explains why it has no unique visible arrow. |
| System map (`system_levels.view`) | A refused step or incompatible storage keys on a path appear in [projection gaps](hidden-node-projection.md#gaps) with endpoints, intermediate nodes and cause. |

Both the graph and the system map report a projection gap if a cyclic witness search exceeds
`WITNESS_BUDGET`. The following limits apply independently of data gaps.

- The graph builds three levels (`persone`, `codice`, `fisico`). The `natures` filter and the system
  map flow accept all five natures, including `logico` and `dati`.
- An envelope read from a project file has no symbols and no calls between them.
- The explorer's HTTP answers and the `.daodan` file are not masked by the secret check
  ([Secrets and masking](secrets-and-masking.md)).
- In the project file a gap of the envelope becomes one `gaps` row per entity it names, with the reason as cause
  and no remedy (`project_rows.from_envelope`); an unsettled identity is a gap too (`reconcile`).

## Handoffs

- **A person in a browser or in Daodan's window:** the explorer and the App ([Surfaces](../../overview/surfaces.md)).
- **The host session of the MCP server:** the explorer's requests; a `review` request is run by
  [`senior-review`](review.md), whose result files the explorer then shows.
- **Engines:** the system brief and the system map tool, described in [AI touchpoints](ai-touchpoints.md).
- **Egress and commands:** the network answers and the commands kept in the project file, read by
  [Container and egress](container-and-egress.md) and by the
  [preparation and start specification](../../specs/module-preparation-and-start.md).
- **Another person:** a copy of the `.daodan` file (`/api/app/project/save`), with a password if the sender chose one,
  opened with `project/open` or `project/upload`.
