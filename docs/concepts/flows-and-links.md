# Flows and links

[← The map model](map-model.md) · [L2 · Concepts 2 of 5](../README.md#l2--concepts) · [Gaps →](gaps.md)

A **link** connects two things, such as a request and the function that handles it. A **flow** follows links
from a starting point, such as a button. It can branch.

## How sure is this path?

**Daodan gives each connection a grade. There is no single score for the whole flow.**
In the [example shop](../overview/what-is-daodan.md), the web app sends `POST /orders`. Can we follow it to
`create_order`?

- **One handler matches.** The trace reaches `create_order`. This link can be `confirmed` from the request
  and the matching route in the source, even if nobody ran the app.
- **Two handlers tie.** If the deployment settings cannot tell them apart, Daodan keeps both candidates in
  a gap. The map can show them as `uncertain`. The trace stops at that choice. Other branches can continue.
- **A browser sent the request during a run.** The `observed` evidence tells us the request went out.
  To say which server code ran or whether the order was saved, we need evidence from those steps.

A trace can be complete even if nobody ran the app. It can also be incomplete while the shop works perfectly.
For a missing order, [inspect the first gap →](gaps.md) or look for evidence of the write if the handler is known.

## Reading the result

| Question | Where to look | What the answer covers |
| --- | --- | --- |
| Why is this link here? | The [relation](#candidate-and-proven-links) and its source locations | A `confirmed` match can come from the code alone. An `observed` request is evidence from a particular run. |
| What ran? | [`evidence_summary` on a trace](gaps.md#reading-a-trace-in-the-app-or-mcp) | Read the number of steps with observations alongside any barriers and missing sources. |
| Did the search finish? | [`complete` on the trace](#where-a-trace-stops) | `true` means the search finished within its rules without a gap or cutoff. |
| Do the named parts connect? | [`reachability` on a system-map flow](map-model.md#what-verified-means) | `verified` means the declared starts and effects pass the map's connectivity and evidence checks. |

**One arrow can hide several steps.** If you hide intermediate nodes, a single path through them takes the
weakest status along that stretch. For example, `confirmed → observed → confirmed` gives an `observed` arrow.
Switch to **Evidenzia** to see those steps. The [view rules](map-model.md#nature-filter) explain how several
paths can share an arrow.

## A worked example

**Does pressing “Add task” run the weekly report?** The button starts a request. Its handler writes to a
collection that the report reads. That shared collection explains why the report appears in the flow.

```text
Add task → addTask ──POST /api/tasks──► create_task
                                            │ writes
                                            ▼
                                     tasks collection
                                            │ read by
                                            ▼
                                          weekly
```

The trace ends at the reader. The report could run days later and read different tasks. The flow alone
cannot tell you when it ran or which records it read.

### From source to steps

```text
web/Tasks.tsx:12    <button onClick={addTask}>
web/Tasks.tsx:20    function addTask() { fetch('/api/tasks', { method: 'POST' }) }
api/routes.py:8     @app.post('/api/tasks')
api/routes.py:9     def create_task(): db.tasks.insert_one(...)
api/report.py:30    def weekly(): db.tasks.find(...)
```

1. The [entry point](#entry-points) is `web/Tasks.tsx::addTask`. The reader finds `onClick` on line 12,
   the registry classifies it as `controllo dell'interfaccia` and an `attiva` edge connects the component to the handler.
2. The [HTTP client table](#how-a-link-is-assembled-from-two-ends) tells Daodan where to read the URL and method
   of `fetch`. The call asks for `(service, POST, /api/tasks)`. Step 6 offers `(*, POST, /api/tasks)` on `create_task`.
3. Only one route matches. Daodan adds the `chiama` link from `addTask` to `create_task`. Its origin is
   `dedotto` because two keys matched. Its map relation is `confirmed` because the match is unambiguous.
4. Two [link rules](#link-rules) identify the write (`db.*.insert_one`, `scrive`) and the read (`db.*.find`,
   `legge`). Both use `store: "mongo"` and `key: "part1"`. The second part of each name is `tasks`, so both
   connect to `store:mongo/tasks`.

**Change just the URL.** With `` fetch(`/${area}/tasks`, { method: 'POST' }) `` the first segment depends on a runtime value.
Static analysis cannot form the key. In this example the trace ends at `addTask` with a [gap](gaps.md) and
`complete: false`.

The sections below explain how Daodan builds each link. To inspect an existing flow, jump to the
[evidence fields](#candidate-and-proven-links) or the [tracing rules](#tracing-a-flow).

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

- **The tools of step 6.** A framework's own tool or the scanner Noir reports routes and handlers, a manifest of
  the project declares commands and processes it starts (reader `manifesto`), and the binder ties each row to a
  function. See [06 · Entry points](../architecture/steps/06-find-entry-points.md).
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

The same start read twice is [one entry point](../architecture/steps/06-find-entry-points.md#mechanics): a route that a
tool and a syntax reader both find, or a control that a rule names where a reader has already read it.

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
  step 6 declares carries the service `*`, which meets any service. The method `*`, which meets any method, is given
  only to a declared route without a method when it is offered to the requests a run of the app really sent; in the
  static join such a route is a gap. A route of the call's own service is preferred to one of `*`, an explicit
  method to `*`, and the most literal path to a looser one.

A store has no link type of its own: writer and reader meet on the same node `store:<store>/<key>`, so the node is
the join. The Tauri command is joined by an adapter behind the `BoundaryLinkStrategy` protocol
(`daodan/core/link_strategies.py`), which keeps the framework's name out of the generic code. A Tauri event joins
each emitter to each listener of the same name on the other side of the bridge.

### How a link is assembled from two ends

1. **The offering end.** Routes come from step 6's record (service `*`) and from `offre` rules. A store's writers come
   from `scrive` rules, from deduced shared in-memory containers (`daodan/core/memory_stores.py`), from static
   standard-protocol boundaries (`daodan/core/protocol_stores.py` and `daodan/data/protocol-stores.json`: ANSI SQL
   `CREATE TABLE`, `INSERT`, `UPDATE`, `DELETE` and `MERGE` statements in `.sql` files or standard-library database calls
   parsed by `sqlglot`, W3C Web Storage `Storage.setItem` / `removeItem`, and standard HTTP cookie setters), and from
   observed runtime protocol boundaries recorded in the container (`run_and_observe`: masked PEP 249 and JDBC SQL
   queries, persistent project file writes observed via `sys.addaudithook("open")`, W3C `Storage` / `CookieStore` /
   `document.cookie` key writes in `explore.cjs`, and `Set-Cookie` names on matched declared routes).
2. **The asking end.** The call-resolution engine resolves a call down to a function listed in
   `daodan/data/http-clients.json` (`fetch`, the functions of `requests`, and so on); that table says which argument
   holds the URL and where the method is read. A project function that wraps such a client is *proven* a wrapper from
   the engine's data, not from its name (`daodan/core/http_wrappers.py`), and its callers then ask too. WHATWG HTML5
   `<form action method>` and submit `<button|input formaction formmethod>` elements read from the markup syntax tree
   (`daodan/core/languages/markup.py`) also ask for `GET` or `POST` routes. Constant folding (`Facts.literal`) resolves
   constant template holes, `+` of constant strings, single-assignment string-keyed entries on a resolved project object
   or map, and unanimous URL constants declared in `premap.json` environments or ConfigMaps. Standard-protocol static
   and runtime readers add `legge` links on `store:sql/<table>`, `store:files/<path>`, `store:localStorage/<key>`,
   `store:sessionStorage/<key>` and `store:cookies/<key>`, while shared in-memory containers whose non-local
   `project-value` symbol is both mutated and read across product callables add `scrive` and `legge` links on
   `store:memory/<file>/<qualified_name>`. When a runtime observation hits the same `(symbol, link, store, key)` already
   proven statically, the link stays one edge upgraded to `grades: ["confirmed", "observed"]`. `rotta` and `legge` rules
   add the rest. See the [HTTP client table ADR](../adr/2026-11-27-list-http-client-functions-in-a-data-table.md),
   the [shared in-memory store ADR](../adr/2026-12-23-deduce-shared-in-memory-stores-from-non-local-scip-project-values.md),
   the [standard protocol boundaries ADR](../adr/2026-12-23-link-standard-protocol-boundaries-from-html-sql-and-stdlib-scip-tables.md)
   and the [runtime protocol frontiers ADR](../adr/2026-12-23-observe-standard-runtime-protocol-frontiers-in-existing-recorders.md).
3. **The join.** `link_types.join` finds the best matches for each request. One match gives a link. When several
   tie, deployment profiles can select one link per profile. An unresolved tie leaves a gap with `candidates`
   (`route ...: several handlers`). No match leaves a gap with the reason `route ...: no handler`.

**Example.** In the shop's payments service, a module map or controller field `processedRequests` caches recent request
IDs: `submitPayment` checks `processedRequests.get(requestId)` and later runs `processedRequests.put(requestId, reply)`.
Daodan resolves both sites to the same non-local SCIP `project-value` symbol and links `submitPayment` to
`store:memory/<file>/<qualified_name>` with `legge` and `scrive`, without naming the cache library or requiring a rule.

**Example.** The shop's checkout template contains `<form action="/orders/{{ order.id }}/cancel" method="post">`, while
its preferences script calls `localStorage.setItem("shop.currency", chosen)` and `db/schema.sql` declares
`CREATE TABLE orders (...)` read by `cursor.execute("SELECT id FROM orders WHERE id = ?", (order_id,))`. Daodan links
the template to `POST /orders/{}/cancel`, records `scrive` on `store:localStorage/shop.currency` without storing
`chosen`, and joins the schema and query on `store:sql/orders`. A server template helper such as
`action="{% url 'orders:cancel' %}"` cannot be resolved from HTML alone and becomes an explicit gap instead of matching
`/{}`.

**Example.** During `run_and_observe`, the shop's ORM builds a query at run time in `orders/repo.py` and passes it to a
PEP 249 cursor, writes an invoice archive to `data/exports/invoice.zip`, and answers `POST /login` with
`Set-Cookie: shop_session=secret-token; HttpOnly`. Daodan strips every literal value in memory before writing the trace,
parses the masked SQL skeleton with `sqlglot` to link `orders/repo.py` to `store:sql/orders` (`origin: "osservato"`),
records `scrive` on `store:files/data/exports/invoice.zip`, and links the `POST /login` handler to
`store:cookies/shop_session` without ever storing `secret-token`.

**Example.** The shop runs from `/tmp/shop` and writes `data/exports/invoice.zip`. Its map can attribute
the new file to `data/exports` when the snapshot already contains a file there. A folder absent from
the inventory stays unverified. Files in the shop's configured temporary directory stay out of the trace.

**Example.** The invoice query reads `[line items]`. If the default SQLGlot parser rejects SQL containing
square brackets or backticks, Daodan retries with SQLGlot's SQLite grammar. A malformed query that
fails both attempts supplies no table link.

The links are computed when step 8 assembles the graph, and cached beside the snapshot as `flow-links.json`. See
[08 · Graph assembly](../architecture/steps/08-assemble-graph.md). Beside `edges` and `gaps`, `undecided` lists the
[calls the analysis leaves open](../adr/2026-12-21-keep-the-destinations-a-call-leaves-open-beside-the-links.md).

## Link rules

A link rule tells Daodan where a construct of one project is and what it means. Rules are needed for what no table
can know: which call of this project writes which store, which helper registers a route. The rules live in
`flow-rules.json` beside the snapshot, schema `daodan/flow-rules/v1`.

A rule says *where*, with exactly one of:

- `callee`: `file::name`, a project function the call resolves to;
- `written`: the callee as written, dotted, for calls through a library object (`router.post`, `db.*.find`), with
  `in` to restrict it to folders or files (a list, or one path as a text);
- `attribute`: a markup attribute bound to a handler; such a rule is always an `attiva` link.

And *what*, with `link` and the fields that link needs: `store` and `key` for `scrive` and `legge`; `route` (exactly
`service`, `method`, `path`) for `rotta` and `offre`; `handler` for `attiva` on a call; `entry` for `ingresso`. A
value is a literal or a position in the call: `arg0` is the first argument, `part1` the second part of the dotted
callee, `arg1.method|GET` the `method` key of the object passed second, `GET` when it is absent.

**Who writes them.** A model writes the rules once per project, through the MCP tool `codebase_map_flows`: with no
rules recorded the tool answers `needs_rules` with the rule format and the project's technologies; the model reads the
few files that decide how the project reaches its stores and routes, and passes `rules`. The shape classifications of
the previous section are stored in the same file as `ingresso` rules with `reader` and `shape`. A person can write or
pass rules too. A full analysis with an AI profile asks a model by itself only for the entry shapes, in
[step 6](../architecture/services/ai-touchpoints.md#link-rules-system-map-and-documentation-cards).

<a id="supplied-rules-and-rules-the-analysis-asked-for"></a>**Supplied rules and rules the analysis asked for.** The
file keeps the two apart, because only the second kind expires:

| Field | What it holds | When it stops counting |
| --- | --- | --- |
| `rules` | What was supplied: by a person, by an assistant through the flows tool or by «Collega le chiamate» in the App | Only when someone supplies other link rules |
| `model_rules` | What an analysis asked of a model by itself: the entry shapes of step 6, and the link rules an earlier version asked in step 8 | With AI off, all of it. When `inputs_digest` no longer matches, its link rules; a shape stays classified |
| `project_rules` | Whether the link rules are settled. `false` makes the flows tool answer `needs_rules`, so «Collega le chiamate» asks the engine | |
| `inputs_digest` | What the link rules of step 8 were written on: the project's files, its technologies and routes, the question and the engine's setting. Absent when the link rules were supplied | |

**Example.** An earlier analysis asked a model for the shop's link rules, and you added one rule by hand to `rules`. Then
you change `create_order`. The next analysis drops the model's rules and asks for no others. Your
rule is still there. If you turn AI off instead, the links use your rule alone.

The schema stays `daodan/flow-rules/v1`: the new fields are optional and an older file reads the same. Such a file does
not say who wrote its rules, so settled rules in it count as supplied. To have them asked again, delete the file.

**How they are validated.** `flows.validate_rules` refuses the whole list on the first bad rule: an unknown `link` or
field, no *where* or more than one, a missing field, a `route` with other keys, the reserved service `*`, an unknown
entry kind, a `node_type` outside the closed list or on a rule that is not a store rule, two classifications of one
shape that disagree. A supplied classification must carry source `modello`.

<a id="a-rule-that-matches-nothing"></a>**A rule that matches nothing.** The tool answers with the rules that met no
call and no markup attribute, in `unmet_rules`. Such a rule links nothing: the model corrects it or drops it. A usual
cause is `|`, which separates alternatives of *one part* of the callee. Daodan does not guess that whole callees were
meant, because `a.b|c.d` is also a valid callee of three parts.

**Example.** The shop saves an order with `order.save()` and deletes it with `order.delete()`. The model writes one rule,
`order.save|order.delete`, which Daodan reads as `order`, then `save` or `order`, then `delete`: no call looks like that.
The answer lists the rule in `unmet_rules`. Written as `order.save|delete`, or as two rules, it finds both writes.

**Example.** The model writes a rule for the Java annotation `@PostMapping`. An annotation is not among the calls Daodan
reads, so no spelling can match and the rule comes back. It can be dropped: step 6 already gives that route.

A rule that meets a call and cannot read its key is not in this list: it leaves a [gap](gaps.md) at that call. One case
still says nothing: a `holder` rule on a call whose receiver is not a handle of that store.

**What a rule cannot do.** A rule only points at code. Daodan applies it by reading the call from the syntax tree, so
the same snapshot and rules always give the same links, and a value the tree does not hold as a literal is a gap. With
no rules at all, the static links still exist: entry points, direct calls, HTTP calls joined to declared routes, and
uses of services.

## Candidate and proven links

For the request from `addTask` to `create_task`, the exported map can show all three of these facts together.

| Question | Field | Answer in this example |
| --- | --- | --- |
| How did Daodan find the link? | `origin` | `dedotto` because the request and route share a key |
| Who supplied the evidence? | `generators` | `["analysis"]` because the source and route declaration suffice |
| How certain is the relation? | `status` | `confirmed` because one route matches and neither endpoint lowers the grade |

### Origin and generators

`origin` appears on the edges of `flow-links.json`, on flow steps and on link relations in the exported map.

| `origin` | Meaning | Example |
| --- | --- | --- |
| `diretto` (direct) | the engine resolved the call in the code | `save()` calls `validate()` |
| `dedotto` (deduced) | two ends share a key, or a rule or adapter binds them | a `fetch` joined to its route; a store access |
| `osservato` (observed) | seen in a run of the project | a request the browser really sent that meets a route |
| `dichiarato` (declared) | a file of the project states it | a symbol in a file that is evidence of an external service |

`generators` is a list of the values below, in this order (`edge_view.GENERATORS`). It is derived in one place
(`edge_view.generators`) from what the link carries: its grades, its origin and `rule`, which `flows.link_facts`
sets on a link that exists through a rule of `flow-rules.json` or a classification a model supplied. A supplied rule
can come from a person or from an assistant and the file does not say which, so each of its rules counts as a model's.

| `generators` | Who | Example |
| --- | --- | --- |
| `analysis` | the static analysis of the code: an analyzer's answer, a declaration, a join that needs no rule | `["analysis"]`: a resolved call; a client call joined to a declared route |
| `model` | a rule or an answer a model wrote, applied by Daodan's code | `["model"]`: a store access or a route a link rule names |
| `run` | a recorded execution in the container: the tests or a started app | `["run"]`: a link only a run saw; `["model", "run"]` or `["analysis", "run"]`: a static link a run saw too |

### How the map assigns a status

Each map relation has a `status`. Here are typical sources of each grade, in the order Daodan uses when
combining evidence on the map, weakest first (`node_model.STATUSES`).

| `status` | When |
| --- | --- |
| `uncertain` | Several routes tie for the best match. The map can show each candidate. The candidates of a call the analysis leaves open are in the flow's gaps. |
| `declared` | A project file states the link. |
| `observed` | A run supplies the evidence, such as a browser request matched to a route. |
| `inferred` | A registry or UI detection supplies the relation or one of its endpoints. |
| `confirmed` | A call resolves unambiguously or exactly one route matches. A rule applied to the code can also establish a link. |

**The endpoints limit the grade.** Daodan takes the weakest of the proposed status and the two endpoint
statuses (`node_model.relation_status`). For example, an `inferred` endpoint lowers a `confirmed` relation to
`inferred`. An `observed` relation stays `observed` in that case. An absent or `incomplete` node status imposes
no limit. A missing endpoint or a violation of the rule produces an
[`incoherent_relation` gap](../reference/gap-kinds.md#the-map).

**A link can have two sources of evidence.** When a run also records a statically matched route, the same
edge carries `grades: ["confirmed", "observed"]`. A route linked only through a run has origin `osservato`
and confidence `observed`. The [flow step](../specs/visual-envelope.md#steps) carries `confidence` when
available. The [relation](../specs/visual-envelope.md#relations) carries `status`.

See the [decision on generators and certainty](../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md)
and the rules for [summarised arrows](map-model.md#summarised-arrows).

## Tracing a flow

`flows.trace` starts with the links already built for the project. The question determines which links to
follow. It leaves their evidence unchanged.

- **`from`** follows outgoing calls, activations, service uses, writes and the readers of what was written.
  Starting at `addTask` reaches `weekly` through the collection.
- **`to`** follows reads back to stores and stores back to their writers. It also follows outgoing calls,
  writes and service uses. Starting at `weekly` leads back to `create_task` through the same collection.
- **`through`** lists entry points whose `from` flow contains the chosen node.

### Where a trace stops

For `from` and `to`, `flows._bfs_trace` uses breadth-first search. It expands a scheduled node at most once.
The map's status order plays no part in choosing the next node. An observed call can be followed when it
has no conflict.

| Situation | What the trace does | Effect on `complete` |
| --- | --- | --- |
| A store connects a writer to a reader | `from` stops at the reader, as in the weekly report. `to` stops at a store the function writes. | None by itself |
| Several routes tie and profiles cannot separate them | The join records a gap with `candidates`. There is no link to follow at that site. | `false` |
| The analysis leaves a call open: several bodies implement the contract it goes through, or several functions answer its name | The trace follows the link to the declaration, when one is proved, and lists the call in `gaps` with its `candidates`. It enters none of them. A run that saw one adds an `observed` link to it, and the gap stays. | `false` |
| No analyzer answers a call: a [hole](gaps.md#gap-and-hole), such as a function held in a variable | There is no link and no gap at that site: the language's coverage counts the hole. | None. Read the coverage beside it. |
| A call has conflicting destinations | `edge_view.uncertainty` checks `conflict`. The trace lists the edge and puts the reason in `gaps` without crossing it. | `false` |
| A link leaves the requested scope | The trace lists it in `outside_boundary` and skips it. | `false` |
| The next edge would exceed `max_edges` (default 5,000) | The search stops with `stopped: "budget"` and records `stopped_at`. | `false` |

A gap on a reached symbol also makes the trace incomplete. A gap without a symbol counts when its site
is in a reached file. For `through`, check `incomplete_entries` as well as the matches. The result is complete
only when there are entries and all their traces are complete.

**For LLM investigations.** `flows.investigate` follows both candidates while keeping the uncertainty
visible, as the [uncertain path design](../specs/proposed/uncertain-paths.md) describes. The tool
`codebase_map_trace` returns it with `uncertain=true`.

### From a trace to a named flow

The map's envelope holds one flow per entry point, traced `from` it. A conflict in the entry binding gives
an incomplete flow with just the entry node. A flow with profile-specific edges has one variant per profile.

`daodan/core/flow_paths.py` turns each entry point into a *path card* with numbered steps down to an effect.
`daodan/core/flow_questions.py` first asks a model to classify unknown shapes, then asks which steps on each card
form a named behaviour. The model cites step numbers. It can name a flow, mark it `unresolved` where the evidence
ends or mark it `excluded`. It can only use steps supported by the snapshot.

## Implementation and formats

[Graph assembly](../architecture/steps/08-assemble-graph.md#mechanics) describes how Daodan builds the links.
The [data model](data-model.md) locates the files in a run. The exported map has separate records for
[relations](../specs/visual-envelope.md#relations) and [flow steps](../specs/visual-envelope.md#steps).

---

[Reading guide](../README.md#l2--concepts) · [What should I inspect when a trace stops? →](gaps.md)
