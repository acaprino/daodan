# Flows and links

A map of static calls stops wherever two pieces of code talk without sharing a symbol: a page calls `fetch('/api/x')`
and a server function answers that path, one function writes a table and another reads it. This page explains how
Daodan finds where a flow starts (entry points), how it crosses those borders (links), how sure each link is, and how
a flow is traced from them.

The species of nodes, the kinds of edges, the verbs of steps and the types of flows are in the
[map model](map-model.md). The files named
here (`entry-points.json`, `flow-rules.json`, `flow-links.json`) are placed in the run folder by the
[data model](data-model.md). The terms are in the [glossary](glossary.md).

## Entry points

An entry point is a place where something outside the code starts it: a person presses a control, an HTTP request
arrives, a command is typed, a timer fires. Daodan ties each one to an exact function, so a flow has a first node.

Every entry point has one of ten kinds. The list is closed and is data, `entry_kinds` in
`daodan/data/entry-queries.json`; the values are stored in Italian. A link rule may also carry two older spellings,
`azione` and `lavoro pianificato`, which `flows.validate_rules` accepts beside the ten:

| Kind | Meaning |
| --- | --- |
| `controllo dell'interfaccia` | a control of the user interface |
| `rotta` | a route |
| `comando` | a command |
| `messaggio` | a message |
| `evento hardware` | a hardware event |
| `orario` | a schedule |
| `cambio di un dato` | a change of a datum |
| `avvio di un processo` | the start of a process |
| `evento del repository` | an event of the repository |
| `evento del sistema operativo` | an event of the operating system |

Entry points come from three places:

- **The tools of step 5.** A framework's own tool or the scanner Noir reports routes and handlers, a manifest of
  the project declares commands and processes it starts (reader `manifesto`), and the binder ties each row to a
  function. See [05 · Entry points](../architecture/steps/05-find-entry-points.md).
- **Readers of the syntax tree** (`daodan/core/entries.py`). Each reader knows one way an entry is written: a markup
  attribute (`attributo`), an argument that is a handler (`argomento`), a decorator (`decoratore`). A reader yields
  a *candidate*: the reader, the *shape* it found (for example `onClick`), the site and the function.
- **Observation.** A control that a run of the app really pressed is an entry point of reader `observed`. It is
  dropped where a static entry point already starts at the same function.

A candidate becomes an entry point only when its shape is classified with one of the ten kinds, or discarded with
`nessun ingresso` (no entry). A classification is a decision about a shape, not about one site, so it holds for every
place the shape occurs. Daodan's own table classifies the shapes it knows (source `registro`): the event attributes
listed in `events` are `controllo dell'interfaccia`, and `known_shapes` names a few more. A model classifies the
others, one closed question per shape (source `modello`); it chooses a kind and never looks for entries itself.

## Connection points

A connection point is where code leaves its own module without calling a symbol: it asks for an address, leaves a
datum, or sends to a name. The other side is found only by a *key* both sides write. Daodan reads four kinds of
connection point:

| Connection point | Asking side | Offering side | Key |
| --- | --- | --- | --- |
| HTTP route | a call of an HTTP client (`rotta`) | a declared route (`offre`) | service, method, path schema |
| Store (table, collection, queue, app state) | a reader (`legge`) | a writer (`scrive`) | store name and key |
| Tauri command | `invoke('name')` in the page | the Rust function registered as that command | command name |
| Tauri event | a listener | an emitter on the other side of the bridge | event name |

Two more link words bind something to a function rather than joining two sides: `attiva` (a user action triggers a
handler) and `ingresso` (a construct is an entry point). The six words `scrive`, `legge`, `rotta`, `offre`, `attiva`,
`ingresso` are the closed list `LINKS` in `daodan/core/flows.py`.

A key counts only when it is a literal or a constant bound to one. A computed key is a gap, never a guess
([ADR](../adr/2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)). The wider catalogue of connection kinds
that were studied, most of which Daodan does not read, is the research note
[Connection points](../research/flow-connection-points.md).

### Link types

A *link type* (`daodan/core/link_types.py`) is a name, a pair of roles, a function that turns raw values into a key,
and a function that says whether an asking key meets an offering one and how closely. There is exactly one, `REST`,
with the pair (`rotta`, `offre`).

- **Key.** `(service, METHOD, path schema)`. The query, the fragment and the base URL are cut. Every parameter, whether
  interpolated (`${id}`) or declared (`:id`, `<id>`, `{id}`), becomes `{}`. A path whose first segment is interpolated
  has no key. A literal public host stays in front of the path (`//api.github.com/users/{}`): such a call asks another
  system and meets no route of the project.
- **Meeting.** Same number of segments, every segment compatible, the same method, and the same service. A route that
  step 5 declares carries the service `*`, which meets any service. The method `*`, which meets any method, is given
  only to a declared route without a method when it is offered to the requests a run of the app really sent; in the
  static join such a route is a gap. A route of the call's own service is preferred to one of `*`, an explicit
  method to `*`, and the most literal path to a looser one.

A store has no link type of its own: writer and reader meet on the same node `store:<store>/<key>`, so the node is
the join. The Tauri command is joined by an adapter behind the `BoundaryLinkStrategy` protocol
(`daodan/core/link_strategies.py`), which keeps the framework's name out of the generic code. A Tauri event joins
each emitter to each listener of the same name on the other side of the bridge.

### How a link is assembled from two ends

1. **The offering end.** Routes come from step 5's record (service `*`) and from `offre` rules. A store's writers come
   from `scrive` rules.
2. **The asking end.** The call-resolution engine resolves a call down to a function listed in
   `daodan/data/http-clients.json` (`fetch`, the functions of `requests`, and so on); that table says which argument
   holds the URL and where the method is read. A project function that wraps such a client is *proven* a wrapper from
   the engine's data, not from its name (`daodan/core/http_wrappers.py`), and its callers then ask too. `rotta` and
   `legge` rules add the rest. See the
   [ADR](../adr/2026-11-27-list-http-client-functions-in-a-data-table.md).
3. **The join.** `link_types.join` gives each asking point the offering points it meets best. One is a link. Several
   are an uncertain link, recorded as a gap with its `candidates` (`route ...: several handlers`), unless the
   deployment profiles tell them apart: then each profile has its own link. None is a single side, also a gap
   (`route ...: no handler`).

The links are computed when step 8 assembles the graph, and cached beside the snapshot as `flow-links.json`. See
[08 · Graph assembly](../architecture/steps/08-assemble-graph.md).

## Link rules

A link rule tells Daodan where a construct of one project is and what it means. Rules are needed for what no table
can know: which call of this project writes which store, which helper registers a route. The rules live in
`flow-rules.json` beside the snapshot, schema `daodan/flow-rules/v1`.

A rule says *where*, with exactly one of:

- `callee`: `file::name`, a project function the call resolves to;
- `written`: the callee as written, dotted, for calls through a library object (`router.post`, `db.*.find`), with
  `in` to restrict it to folders;
- `attribute`: a markup attribute bound to a handler; such a rule is always an `attiva` link.

And *what*, with `link` and the fields that link needs: `store` and `key` for `scrive` and `legge`; `route` (exactly
`service`, `method`, `path`) for `rotta` and `offre`; `handler` for `attiva` on a call; `entry` for `ingresso`. A
value is a literal or a position in the call: `arg0` is the first argument, `part1` the second part of the dotted
callee, `arg1.method|GET` the `method` key of the object passed second, `GET` when it is absent.

**Who writes them.** A model writes the rules once per project, through the MCP tool `codebase_map_flows`: with no
rules recorded the tool answers `needs_rules` with the rule format and the project's technologies; the model reads the
few files that decide how the project reaches its stores and routes, and passes `rules`. The shape classifications of
the previous section are stored in the same file as `ingresso` rules with `reader` and `shape`.

**How they are validated.** `flows.validate_rules` refuses the whole list on the first bad rule: an unknown `link` or
field, no *where* or more than one, a missing field, a `route` with other keys, the reserved service `*`, an unknown
entry kind, a `node_type` outside the closed list or on a rule that is not a store rule, two classifications of one
shape that disagree. A supplied classification must carry source `modello`.

**What a rule cannot do.** A rule only points at code. Daodan applies it by reading the call from the syntax tree, so
the same snapshot and rules always give the same links, and a value the tree does not hold as a literal is a gap. With
no rules at all, the static links still exist: entry points, direct calls, HTTP calls joined to declared routes, and
uses of services.

## Candidate and proven links

Three different fields describe a link. Its `origin`, on the edges of `flow-links.json`, on the steps of a flow and
on the link relations of the envelope, says how it was found; its values are Italian. Its `status`, on the relations
of the envelope, says how far to trust it; its values are English. Its `generators`, on the steps and on every
relation, say who produced it. None translates another.

| `origin` | Meaning | Example |
| --- | --- | --- |
| `diretto` (direct) | the engine resolved the call in the code | `save()` calls `validate()` |
| `dedotto` (deduced) | two ends share a key, or a rule or adapter binds them | a `fetch` joined to its route; a store access |
| `osservato` (observed) | seen in a run of the project | a request the browser really sent that meets a route |
| `dichiarato` (declared) | a file of the project states it | a symbol in a file that is evidence of an external service |

`generators` is a list of the values below, in this order (`edge_view.GENERATORS`). It is derived in one place
(`edge_view.generators`) from what the link carries: its grades, its origin and `rule`, which `flows.link_facts`
sets on a link that exists through a rule of `flow-rules.json` or a classification a model supplied. The file names
no author for a rule, so each of its rules counts as a model's.

| `generators` | Who | Example |
| --- | --- | --- |
| `analysis` | the static analysis of the code: an analyzer's answer, a declaration, a join that needs no rule | `["analysis"]`: a resolved call; a client call joined to a declared route |
| `model` | a rule or an answer a model wrote, applied by Daodan's code | `["model"]`: a store access or a route a link rule names |
| `run` | a recorded execution in the container: the tests or a started app | `["run"]`: a link only a run saw; `["model", "run"]` or `["analysis", "run"]`: a static link a run saw too |

The statuses, weakest first, are the list `STATUSES` in `daodan/core/node_model.py`:

| `status` | When |
| --- | --- |
| `uncertain` | several offering points meet the asking one equally, or the engine gave conflicting destinations at one call site |
| `declared` | the link's origin is `dichiarato` |
| `observed` | the link was seen in a run |
| `inferred` | the entity or relation comes from a registry or from UI detection, not from the code's own links; or one of the relation's two nodes is `inferred` |
| `confirmed` | exactly one offering point meets, or the engine resolved the call with no conflict |

A relation is never more certain than the weaker of its two nodes (`node_model.relation_status`): between a
`confirmed` node and an `inferred` one, a relation asked as `confirmed` is `inferred`. A node with no status, or an
`incomplete` one, is as certain as a `confirmed` one. `declared` and `observed` are under `inferred` in the order, so
such a relation keeps its status beside an `inferred` node. The finished map is checked for it; a relation that
breaks the rule, or names a node the map does not have, is the gap `incoherent_relation`
([Gap kinds](../reference/gap-kinds.md#the-map)).

A *candidate* link is an `uncertain` one: the map draws it, with its candidates as evidence, and no flow passes through
it. A *proven* link is `confirmed`. A link that a model's rule gives is `confirmed` too, with `generators: ["model"]`.
A route link both proven statically and seen in a run stays one edge and carries both grades
(`grades: ["confirmed", "observed"]`). A link only seen in a run is a new edge with origin `osservato`.
How a view sums several relations into one arrow is in [Summarised arrows](map-model.md#summarised-arrows). Why a
model's answer is never an origin is in the
[ADR](../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md); why a link names its
generators and follows its nodes is in the [ADR](../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md).

## Tracing a flow

A flow is traced, not stored as a list of guesses: `flows.trace` walks the links breadth-first from a node, each link
once.

- Direction `from` follows what the node causes: calls, activations, uses of services, writes, and the readers of
  what was written.
- Direction `to` follows where the node's data comes from: the stores it reads, their writers, and what those call.
- Direction `through` lists the entry points whose `from` flow contains the node.

Four things stop a path:

- an uncertain link is a barrier: it is listed with its reason and not followed;
- a store ends the path: in direction `from` the reader of a store is reached and not followed further, in direction
  `to` a store the node writes is reached and not followed further;
- a link that leaves the asked boundary is listed under `outside_boundary` and not followed;
- a budget of 5000 links ends the search with `stopped: "budget"`.

The flow is `complete` when there is no barrier, no link outside the boundary, no budget stop and no gap on a node
it reached. A store that ends a path does not make it incomplete. There is never a jump that no link proves: two
functions in the same module are not in the same flow unless an edge joins them.

The map's envelope holds one flow per entry point, traced `from` it; an entry point whose binding is uncertain has
a flow of one node, incomplete. Where edges belong to deployment profiles, the flow has one variant per profile.
`daodan/core/flow_paths.py` turns each entry point into a *path card* with numbered steps down to an effect, and
`daodan/core/flow_questions.py` asks a model one closed question at a time: first the unclassified shapes, then,
per card, which steps form a named behaviour. The answer cites step numbers; it can name a flow, mark it
`unresolved` where the proof stops, or `excluded`, and it cannot add a step that no link of the snapshot proves.

### A worked example

A small project has a page and a server:

```text
web/Tasks.tsx:12    <button onClick={addTask}>
web/Tasks.tsx:20    function addTask() { fetch('/api/tasks', { method: 'POST' }) }
api/routes.py:8     @app.post('/api/tasks')
api/routes.py:9     def create_task(): db.tasks.insert_one(...)
api/report.py:30    def weekly(): db.tasks.find(...)
```

1. The attribute reader finds the shape `onClick` at `web/Tasks.tsx:12`; the registry classifies it as
   `controllo dell'interfaccia`. The entry point is `web/Tasks.tsx::addTask`, with an `attiva` edge from the component.
2. The engine resolves `fetch` into the HTTP client table, which reads the URL from the first argument and the
   method from the `method` key of the second. The asking key is `(service, POST, /api/tasks)`.
3. Step 5 declares the route `POST /api/tasks` on `create_task`. The offering key is `(*, POST, /api/tasks)`.
4. One route meets: the join adds a `chiama` edge `addTask → create_task`, origin `dedotto`, status `confirmed`.
5. Two rules of the project, `written: "db.*.insert_one"` as `scrive` and `written: "db.*.find"` as `legge`, with
   `store: "mongo"` and `key: "part1"`, give `create_task → store:mongo/tasks` and `store:mongo/tasks → weekly`.
6. The trace `from` `addTask` is: `addTask` → `create_task` → `store:mongo/tasks` → `weekly`, and stops there.

Had the page called `` fetch(`/${area}/tasks`) ``, whose first segment is interpolated, step 2 would yield no key:
the call is a gap (`rotta: route ...`) and the flow ends at `addTask`, incomplete. See [Gaps](gaps.md).
