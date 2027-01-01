# Step 08 · `assemble_graph` — Graph assembly

[← Run and observe](07-run-and-observe.md) · [L3 · Pipeline 8 of 9](../../README.md#l3--architecture) · [Check dependencies →](09-check-dependencies.md)

> **Pipeline position:** Step 8 (`assemble_graph`, followed by [dependency security](09-check-dependencies.md))  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-8-of-9--assemble_graph-join-modules-routes-and-gaps) · **Index:** [`docs/architecture/README.md`](../README.md)

## Responsibility

Complete the module graph with the edges that need the files read, join the HTTP calls Step 5 resolved to the
routes Step 6 offers, and say what the graph does not hold: what a run left unobserved, the files an index left
out, the languages no analyzer lists, the calls between separately indexed languages. It ends with one verdict,
`graph.ready` or `graph.failed`, that every reader of the graph can trust.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `assemble_graph` (`AssembleGraph` in `daodan/core/pipeline/__init__.py`) |
| **Reads** | `snapshot`, `modules` (`modules.json`), `entry_points` (`entry-points.json`), `edges` (`engine-edges.sqlite`), `observed` (the result of Step 7), and `flow-rules.json` when it is beside the manifest |
| **Writes** | The `imports` and `calls` edges of `modules.json` when no earlier reader wrote them (`modules.ensure_graph`); `flow-rules.json`, when the rules a model wrote are no longer valid (any pass) and, during full passes (`fast_scan=False`) with an AI profile configured, when it is asked again; in those full passes also `entry-reviews.sqlite`, `system-map.json`, `flow-cards.json` and `cards.sqlite` (`graph_consolidation`); the links cache `flow-links.json` (`flows.cached_links`, schema `flows.LINKS_SCHEMA`); `gap` events; the event `graph.ready` or `graph.failed`. It has no record of its own ([Run independent checks within the selected analysis steps](../../adr/2026-12-22-run-independent-checks-within-the-selected-analysis-steps.md)): `pipeline._run` writes its verdict into `engine-report.json` |
| **Executes project code** | Never (`EXECUTES = "no"`) |
| **Failure** | Fatal at the step's boundary (`WITHOUT = None`). Inside it, one language's unreadable report and links that cannot be computed are gaps that stop no other report. A module graph that is not fresh is a gap too: the step goes on and ends with `graph.failed` |
| **Freshness** | Always runs (`pipeline._fresh`): `pipeline.runtime()` reads the runtime gaps from the journal's last `graph.ready` or `graph.failed` |

The step's result holds `languages`, `module_graph`, `assembly` (`{state, gaps, reason}`) and, when they exist,
`routes` (`offered`, `called`, `linked`, `observed`), `no_analyzer` and `not_joined`. When `link_calls` returned its
pass report and this step returned, `pipeline._run` adds `assembly`, `module_graph`, `failed_steps`, `complete`
(true only for the state `ready`) and `pipeline_complete: true` to `engine-report.json`, a `failed` verdict
included.

### Cited requests

**Example.** An internal POST names `/api/orders`. The graph uses the same service,
verb and path join as the indexed HTTP clients. The most literal route wins. Two equal
handlers remain candidates in the gap. A review does not duplicate a known route.

Only a current verified review of the exact string and occurrence can add a request.
The resulting link records `addresses` as its generator and `inferred` as its grade.
The site's own literal stays `mentioned`. A single cited host can fill a missing destination,
except where the site has caller-specific evidence. Approval and execution remain separate.

### Static addresses

**Example.** A shop builds `https://{host}/orders/{order.id}` in its payment function. A unique binding gives
`host` the value `pay.example`. The flow shows the inferred host and the line of its declaration even though
the order is unknown. The address adds no call step.

**Example.** The shop reads the host from an environment variable. If an index identifies the standard
library reader and the key is a public literal, the flow can show the key and its source line.
The analysis machine's own environment never supplies the value.

**Example.** A payment helper receives `os.environ["PAY_HOST"]`. Another caller reads
`os.environ.get("PAY_HOST", "test.example")`. Each can identify the key and its line.
The fallback alone leaves the host unresolved. A matching deployment can supply a host
for one profile without giving the helper a universal destination.

Python's index must identify the standard library mapping at the receiver, including
when the import uses an alias. The `get` method of a generic dictionary is insufficient.
The syntax tree must supply one literal text key. Byte strings, interpolation,
multiple subscripts, secret names and conflicting identities leave the key open.
The [whole repository checks](../../../benchmarks/service-hosts/repositories.md)
measure deployment, import and direct caller evidence separately.

For `process.env.PAY_HOST` and `process.env["PAY_HOST"]` the index must identify Node's
global `process`. Explicit `node:process` core module imports (`import * as process`,
`import process`, `import { env }`, `require("node:process")`) and unambiguous local
aliases to `process.env` are also accepted because `node:` is a reserved Node core scheme,
while unprefixed `'process'` imports still require SCIP `@types/node` proof (refusing npm
polyfills). A shadowing parameter, `eval`, a computed key or a credential name provides no key.

**Example.** The shop's build config writes `import * as process from "node:process"` and
reads `process.env.SHOP_HOST || "127.0.0.1"`. Even when npm restore is partial, Daodan
identifies `SHOP_HOST` and keeps the host open; inside `function f(process)`, the parameter
shadows the import and Daodan abstains.

**Example.** Checkout reads `PAY_HOST`, stores it in a variable and passes it to a helper. Refunds
pass another host to the same helper. Tracing checkout shows its own call site, variable, parameter
and destination. Starting at the helper alone leaves the parameter unresolved.

**Example.** The shop calls a helper with `region="eu"` by default. A call that omits the
argument inherits the public literal and records its line. A call that passes a value read
at runtime leaves the region open. Module initializers can supply arguments when their own
direct edge appears in the trace.

**Example.** The shop gives a client the entire `PAY_URL` variable. The address can be absent from
source strings. An indexed HTTP client's URL argument and an indexed environment read establish
which key the code requests. Looking up an arbitrary function with the same spelling gives no proof.

**Example.** The shop defines `PAY_HOST = os.getenv("PAY_HOST") or "sandbox.example"` in
`config.py` and imports it into `checkout.py` to build `http://{PAY_HOST}:{PORT}/pay`.
Daodan follows the import, records `PAY_HOST` and its declaration line in `config.py`, ignores
the dynamic port when checking the host, and leaves the host open unless Compose assigns it.
If another module mutates a shared config object (`Object.assign(config, ...)` or
`config.host = ...`), Daodan abstains instead of keeping its initial literal.

[`address_bindings.py`](../../../daodan/core/address_bindings.py) follows unambiguous cross-file
declarations (direct, aliased, default, namespace and CommonJS `require`/`module.exports`
imports, named/wildcard/namespace re-exports, unmutated object/dict/class members, constant
concatenation and template chains, destructured `process.env`, logical fallbacks `||`,
`??`, `or` without promoting fallbacks to hosts, and unconditional Python module bindings
written strictly after every `from ... import *` when no namespace writer such as `exec`,
`eval`, `globals()`, `locals()` or `vars()` appears in the module) and up to four hops of
direct callers through the existing edge view. Calls inside anonymous callbacks fold onto
their unique enclosing named function or `<module>` to match `flows.py`, without forwarding
unresolved parameters across anonymous callbacks. A parameter needs an exact lexical binding
or an indexed parameter read.

**Example.** A Django deployment file starts with `from .settings import *` and then sets
`RENDER_HOST = os.environ.get("RENDER_HOST")` unconditionally on line 19 before using it in
`https://{RENDER_HOST}`. Daodan identifies `RENDER_HOST` because no star import or namespace
writer can overwrite line 19; an assignment written above the star import, inside an `if`
branch, or beside `exec(...)` stays open.
Python's `inspect.Signature.bind` matches syntax nodes to parameters by position or name without
importing the project. Python, JavaScript and TypeScript can supply literal defaults for omitted
arguments. Each alternative in `arguments` belongs to one call chain, and the trace selects only
direct, certain edges it traversed end to end. A slash at the start of a path argument can close
the authority even if a later path segment is computed, and a dynamic port (`:${PORT}`) is split
from the host template while userinfo (`@`), extra colons and credential-named port variables
still leave the authority open.

**Example.** A service stores its settings in `config` and assigns `live = config`.
Writing `live.host` can invalidate the original host. A write to an unrelated object
does not invalidate it.

`address_bindings._scan_mutations` follows possible aliases backwards from writes in the
same syntax tree. The walk can block a claim and cannot establish one. Unknown computed
accessors also block a unique match. Static ports must have one to five ASCII digits and
be in the range 1–65535. When one function calls a helper twice, each host claim needs
the corresponding call position and all the direct edges in its chain.

**Example.** The shop passes `build("eu", ...options)`. The prefix is known even if the
options are computed. With `build(...options, "eu")` the prefix could be another argument.
Python calls with unpacking or conflicting keywords are left open.

**Example.** The shop's live and test profiles set different hosts for the same service. Both
profiles appear even when their functions and calls coincide. Selecting test in a saved flow
shows the test address. Two services with the same build context in that profile leave the host open.
When a root service uses `build: .` and a frontend service uses `build: ./frontend`, a file inside
`frontend/` uses the narrower `./frontend` context as long as that nearest context is unique and no
enclosing context also declares the same key.

For Compose the join requires the Step 4 image start, its unique nearest build context covering the
file that reads the key (with no conflicting declaration for that key in a broader enclosing
context), and a literal `services.<unit>.environment` mapping or `- KEY=VALUE` sequence entry in
the snapshot (bare `- KEY` passthroughs never supply a literal host). When profiles are declared,
their service and value must also agree. Each matching `source` gives file, line, unit and optional
profile. The trace keeps the checked host and exact catalog matches. The deployment remains
conditional. Nothing here proves that a profile ran.

**Example.** The shop's help text says `Read https://docs.example.org/start. Or ask @shop`. The flow shows the host
`docs.example.org`. A string with two addresses gives two rows at the same position, each with its own host and grade.
Two pages of the same site in one string give one row, because a row holds the host and not the page.

**Example.** The shop writes `"https://shop-" + region + ".example.org"`. The first string holds `shop-`, the beginning of
a host whose rest is computed. The flow leaves the host unresolved. Daodan does not put the strings together. For
`"https://api." + domain` it shows `api`, which is only the beginning of the host.

[`address_links.collect`](../../../daodan/core/address_links.py) joins the verified
[Step 6 record](06-find-entry-points.md#candidate-addresses) to the current snapshot and edge view.
`flow-links.json` v6 keeps a separate `addresses` list. A row holds the site, the unique enclosing function
when available, the host or null, the grade and any exact registry matches. A fixed host is `mentioned`.
An `inferred` host requires a unique literal binding for every variable in the authority. Missing proof,
an invalid authority, a host that ends with `-` or `_`, or withheld text leaves `unresolved`. Module-level sites
and ambiguous functions stay in the list without contributing to function traces.

**Example.** The shop publishes a sample `PAY_URL` and reads a variable of that name in its checkout
function. The sample address stays separate. The name alone cannot identify the active configuration.

Rows from public settings keep their file, line, optional key and example flag in `configuration`.
They have no enclosing function. Only functions reached by the trace contribute addresses to the flow. The App flow API and saved
`.daodan` keep those rows. MCP limits the rows and reports the total as `address_count`.
An address alone cannot establish that the service was used, identify an internal route or confirm a
network connection. The HTTP client and wrapper readers retain responsibility for route edges.

**Example.** A shop adds a tenant label to `api.telegram.org`. The catalog names that exact
suffix. The flow shows Telegram as a candidate for the suffix and leaves the destination
unresolved. If two entries share the suffix, the flow lists both candidates.

`registry_suffix` is separate from `services`. Only one variable label followed by a dot and
the entire fixed catalog host qualifies. A proven full host in a caller or profile takes precedence.
No suffix adds a call, service or route.

**Example.** The shop's refund and payment functions call one builder. Payment reads a key
with different live and test settings. The evidence shows both profile references under payment
and keeps the refund argument separate.

`address_links.contexts` renders unresolved rows on demand, outside the persisted links.
It checks each file against the snapshot, masks the whole text before selecting the use
and three lines on either side, and adds proven definitions, parameter and call locations.
A configuration contributes the key and deployment coordinates. A failed check withholds
the packet. The [cold comparison](../../../benchmarks/service-hosts/README.md#cold-step-8-comparison--1-january-2027)
measures line coverage without a model.

### Contract departures

- **An input the step does not declare.** `AssembleGraph.INPUTS` does not name `premap`; `flows.link_facts` reads
  `premap.json` for the declared entries (`flow_entries.evidence`) and the deployment profiles
  (`profile_flows.load_profiles`).
- **The join is a shared cache.** The join [`pipeline-contract.md`](../../specs/pipeline-contract.md#the-nine-steps)
  gives to `assemble_graph` is `flows.link_facts`, kept in `flow-links.json`, which any reader may write first
  (`system_brief`, `system_map`, `flow_paths`, `visual`, `mcp_service`). The step counts it. The reader
  digest covers both `link_types.py` and `link_strategies.py`.
- **A framework is named in the link code.** The contract asks for one adapter per kind of link, with no framework
  named in the code of the links ([Connection points](../../concepts/flows-and-links.md#connection-points)).
  `link_strategies.IpcCommandAdapter` is the Tauri `invoke` adapter, and `flows.link_facts` pairs Tauri events itself
  (`tauri_event`). `tests/test_codebase_map_link_types.py` reads `link_types.py` and three functions of `flows.py`
  (`link_facts`, `_declared_routes`, `_spec_routes`), not `link_strategies.py`.
- **Model-written rules enter the route union.** `AssembleGraph.routes` loads `flow-rules.json` when present (see
  [AI touchpoints](../services/ai-touchpoints.md#recorded-link-rules-in-the-route-union)), while the docstring of
  `pipeline/__init__.py` says the routes are counted «with no rule of the model».

## Mechanics

`AssembleGraph.run` does five things in order.

1. **Complete the module graph** (`modules.ensure_graph`). Assembly sets `require_premap=True` to check the
   [Step 4 model](04-find-modules.md#pre-map-ownership-and-recovery) against the snapshot and current sources
   before reusing or completing the graph. A missing, corrupt or stale model leaves the graph and links untouched.
   The step skips the index and route reads and reports `graph.failed` with the cause and how to resume at `find_modules`.
   A structure-only graph, as Step 4 leaves it, gets its
   `imports` edges from the resolved imports between files of different modules and its `calls` edges from the
   resolved and observed calls of the edge view (`module_derive._import_edges`, `_call_edges`), even for a
   physical-only graph. The caller's declaration ID distinguishes functions on one line. The same
   reference and target count once when both static and observed evidence exist. Other readers share this step:
   the `commands` task of Step 7, `flows.cached_links`, `visual`, `system_map`, `system_brief` and `mcp_service`
   make it too, and the first one completes the file. The edge kinds are defined in
   [Modules](../../concepts/modules.md).
2. **Report each language** of the edge store (`resolve_edges.edge_state`). A `partial` entry leaves a
   `partial-graph` gap, any other that is not fresh a `no-graph` one. For a fresh or a partial one,
   `AssembleGraph.observed` reads the coverage's `observed` part: it logs the sites observed and the holes closed,
   and says what stayed unobserved (see [Gaps](#gaps)).
3. **Report the seams.** The languages no analyzer lists, and the pairs of `AssembleGraph.APART` both present in
   the store: `java`/`kotlin`, `go`/`c`, `python`/`c`, `python`/`cpp`, `java`/`c`, `java`/`cpp`
   ([Report calls between separately indexed languages as `not-joined`](../../adr/2026-12-11-report-separately-indexed-language-pairs-as-not-joined.md)).
4. **Consolidate link rules and count the routes** (`graph_consolidation.consolidate_links`, which in every pass drops
   the [rules of a model that are no longer valid](../services/ai-touchpoints.md#when-the-link-rules-are-asked-again)
   and asks for new ones when `fast_scan=False` and an AI profile is configured, followed by `AssembleGraph.routes` → `flows.cached_links` → `flows.link_facts` on a
   cache miss; after `routes`, `consolidate_system_map` and `consolidate_cards` verify event paths, record
   `system-map.json`, and write `flow-cards.json` and Meta-Code symbol cards in `cards.sqlite`):
   - **Offered:** the bound routes of Step 6 after `entry_points.one_entry`, the routes of the recorded rules, and
     a route only an API specification declares (`flows._spec_routes`). The same pass runs the host entry readers
     (see [06 · `find_entry_points`](06-find-entry-points.md#contract-departures)).
   - **Called:** the calls Step 5 resolved into `daodan/data/http-clients.json` (`http_wrappers.CLIENTS`), and the
     calls of the project's own wrappers of a client, which `http_wrappers.py` proves through the edges
     ([List HTTP client functions in a data table keyed by the analyzer's symbol](../../adr/2026-11-27-list-http-client-functions-in-a-data-table.md)).
   - **Linked:** `link_types.join(REST, …)` meets a call and a route on service, method and path schema. The best
     route wins: the asked service before `ANY_SERVICE`, an explicit method before `ANY_METHOD`, then the most
     literal segments. No route, or several best, leaves no edge and a gap inside the links (`no handler`,
     `several handlers`). Where several are best and the pre-map declares deployment profiles that choose among
     them, the call gets one edge per profile instead (`profile_flows.resolve_route_by_profiles`).

     [Gaps](../../concepts/gaps.md) starts from an order request that meets no handler, or several.

     **Example.** The web app calls `GET /orders/latest`, and the server has both `/orders/latest` and `/orders/{id}`.
     Both fit. The arrow goes to the first, because it has the same words and the second accepts any.

     **Example.** The web app calls `https://api.example.com/orders`, and the shop's own server has a route `/orders`.
     Daodan draws no arrow: the path is the same, the server is another. The call is listed with `no handler`, which
     here only says that the shop does not answer it itself.

   - The same pass joins Tauri `invoke` calls to their commands through `link_strategies.default_link_router()`.
   - An edge that exists through a rule of `flow-rules.json`, or through a classification a model supplied, carries
     `rule: true`: the map reads its generators from it
     ([Candidate and proven links](../../concepts/flows-and-links.md#candidate-and-proven-links)).
   - `linked` counts answered calls before profile expansion and edge deduplication. Two calls on the
     same line count twice even if the display shows one edge. One call dispatched to two profiles counts
     once. The gap count is `called - linked`. The per-call details stay in `flow-links.json`.
   - A call Step 5 [leaves open](05-link-calls.md) keeps the link to its declaration, when one is proved, and goes in
     `undecided` with its candidates. It is no route and no gap of the step: the flows that reach it carry it
     ([decision](../../adr/2026-12-21-keep-the-destinations-a-call-leaves-open-beside-the-links.md)).
5. **Give the verdict.** `failed` when the module graph is not fresh; `partial` when a gap of the step remains or
   Step 7 reported `ui_gaps`; else `ready`. When observation was switched off, Step 8 skips its coverage checks.
   The event carries `assembly`, each language's `{state, engine}` and Step 7's `ui_controls` and
   `ui_gaps`.

   **Example.** Only the call to `POST /refunds` has no route. The verdict is `partial`: you can use the map, and a
   gap says what is missing. `failed` is another matter: the list of modules is missing or no longer matches the
   files, so analyse again before you use the map.

What a link, a connection point and a rule are, and how a flow is traced over the links, is in
[Flows and links](../../concepts/flows-and-links.md); the decisions are
[Join flow links only on a shared literal key, with one link type](../../adr/2026-11-27-join-flow-links-only-on-a-shared-literal-key.md)
and
[Make every edge in deterministic code, mark its generators, and keep it no more certain than its nodes](../../adr/2026-12-12-make-every-edge-in-deterministic-code-mark-its-generators-and-keep-it-no-more-certain-than-its-nodes.md).
The flow traces are breadth-first searches (`flows._bfs_trace`, `flow_paths._bfs_steps`), listed in
[Graph algorithms](../README.md#graph-algorithms). The envelope (`visual.build_envelope`) reads the same links from
their cache; its fields are in [`visual-envelope.md`](../../specs/visual-envelope.md).

### Reference corpus `.daodan` generation and L1–L5 verification

The step takes no part in the reference corpus: a case's `<case>.daodan` is written from the case's JSON files by
`tests/references/project_files.py`, never by a run of the pipeline, and checked in five layers (L1 to L5) by
`tests/references/verify_corpus.py`. The cases, the tools, the rules and the layers are in
[Reference corpus](../../reference/reference-corpus.md#the-layers-verify_corpuspy); the file format is in
[`project-file.md`](../../specs/project-file.md).

## Gaps

Every gap of this table is a `gap` event of the step and a row of `assembly.gaps`. A model call that failed is an event
only, and stays in `consolidation.<name>.gaps`
([Link rules, system map and documentation cards](../services/ai-touchpoints.md#link-rules-system-map-and-documentation-cards)).

| Kind | Cause |
|---|---|
| `module-graph-unavailable` | The module graph is not fresh after `ensure_graph`; the verdict is `failed` |
| `stage-failed` | A step before this one returned `failed` |
| `no-graph` | An analyzer lists the language and the store holds no fresh graph of it; the gap carries the stage's state and reason |
| `partial-graph` | The store holds a graph of the language with a part missing; the gap carries the reason |
| `files-unread` | The snapshot could only read part of a file or could not read it at all. The assembly is partial even when the index is fresh. |
| `files-missing` | Files of a language are not in its index; the gap counts them with the three commonest reasons |
| `unreadable-language-report` | A language's coverage could not be read |
| `no-analyzer` | The snapshot holds files of a language no analyzer lists |
| `not-joined` | Two languages of `APART` are both in the store: a symbol of the other language can read as external |
| `routes-unavailable` | The static links could not be computed |
| `routes-not-joined` | HTTP calls are linked to no route: none or several of the offered routes answer each |
| `tests-not-run` | A test run of Step 7 ended in a state other than `ran` |
| `not-observed` | A language has no observed edge; the detail is Step 7's reason |
| `observed-earlier` | A previous test or application run supplied observations that this pass did not refresh. Keep each stale source's time in `at_by_run` (unknown if absent) and the reason in the detail. Set `at` only for a single source. Count a shared destination once and mark the assembly incomplete. |
| `files-not-executed` | Files with calls that no test executed (the gap lists the first 60) |
| `observed-conflict` | An observed edge contradicts a proven edge at the same call; both are kept |

The last five are `pipeline.RUNTIME_GAPS`. The gaps of the entry sources that the links read (`source_gaps` of
`flow-links.json`, see [06 · `find_entry_points`](06-find-entry-points.md#gaps)) are emitted here with their own
kinds. `module_derive` adds `calls_unavailable` to the module graph's own gaps when the resolved calls cannot be
read.

Examples of these gaps are in [Gap kinds](../../reference/gap-kinds.md#assemble_graph) (`observed-earlier`,
`observed-conflict`) and in [Gaps](../../concepts/gaps.md#classes-of-gap) (`not-joined`, `no-analyzer`,
`files-not-executed`).

## Handoffs

- `pipeline.runtime()` gives a report's runtime coverage from the last verdict and its runtime gaps.
- `engine_pass.pass_state` reads `pipeline_complete`, so a pass that reached this step is not started again.
- The envelope, the views and the `.daodan` project file are built on the completed module graph and the cached
  links: [Views and project file](../services/views-and-project-file.md), [Data model](../../concepts/data-model.md).
- The App, the MCP server (`codebase_map_*` tools, the resource `daodan://project/live`) and the review
  ([Review](../services/review.md)) read the graph through those services.
- Upstream: [02 · `read_code`](02-read-code.md), [04 · `find_modules`](04-find-modules.md),
  [05 · `link_calls`](05-link-calls.md), [06 · `find_entry_points`](06-find-entry-points.md),
  [07 · `run_and_observe`](07-run-and-observe.md).

---

[Reading guide](../../README.md#l3--architecture) · [How are dependency versions checked? →](09-check-dependencies.md)
