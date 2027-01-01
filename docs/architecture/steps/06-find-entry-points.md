# Step 06 · `find_entry_points` — Entry points

[← Link calls](05-link-calls.md) · [L3 · Pipeline 6 of 9](../../README.md#l3--architecture) · [Run and observe →](07-run-and-observe.md)

> **Pipeline position:** Step 6 (`find_entry_points`, fourth step inside `pipeline.STEPS`)  
> **Guide:** [How Daodan Works](../../overview/how-daodan-works.md#step-6-of-9--find_entry_points-find-routes-and-ui-entry-handlers) · **Index:** [`docs/architecture/README.md`](../README.md)

## Responsibility

Find where a flow of the project starts (HTTP routes, server pages, template events) and bind each route to the
function of the Step 2 snapshot that handles it. An entry point and its kinds are defined in
[Flows and links](../../concepts/flows-and-links.md#entry-points).

The step runs each framework's own tool and OWASP Noir in Daodan's container and binds their routes.
With a Python desktop graph it also reads the syntax candidates before observation.

### Candidate addresses

**Example.** The shop's `pay` function builds `https://${tenant}.example.org/orders`. The fast scan finds the
string even if the registry has no matching service. The local record gives the function, file, line and the
pattern `https://${}.example.org/orders`. A candidate alone proves no connection.

**Example.** The shop lists a payment URL in `settings.yaml` and publishes another in `.env.example`.
The map gives each origin its own location and marks the example. Private `.env` files stay unread.
If a document is invalid, the gap names the file and no partial list comes from it.

**Example.** The shop also has 40 style sheets and a private `.env`. The candidate reader has no query for these formats.
The person sees one gap for all of them, with the number of files (41) and the most frequent formats, and the record
keeps the first five paths. No value is copied. If a folder cannot be listed, a gap of its own names the folder.

[`address_settings.py`](../../../daodan/core/address_settings.py) reads string values in JSON and YAML and
assignments in public environment examples that passed the secret check. It keeps a public key when safe.
It never expands variables, follows aliases to publish hidden fields or chooses a deployment profile.
For HTTP credentials, only the separately checked origin can survive filtering. Settings paths, user
information, queries and fragments stay out of the record. Step 3 still runs its own scanner.

[`address_sites.py`](../../../daodan/core/address_sites.py) reads only files of the snapshot, verifying the
bytes against the inventory. It uses the `strings` queries of [the entry readers](../../../daodan/data/entry-queries.json).
Fixed string text must contain `://`. Each interpolation gets one placeholder, with the names in the expression
and declaration locations where the snapshot supplies them. The names include the properties, so
`${process.env.API_HOST}` gives `process`, `env` and `API_HOST`. The reader never evaluates an expression.

**Example.** An error message of the shop says `Read https://docs.example.org/start. Or ask @shop #orders`. The
record keeps `https://docs.example.org/start`, without the words around it. A string of the code that lists two
origins, `https://shop.example.org,https://pay.example.org`, gives two sites.

An address inside a text ends at a blank, a double quote, a backtick or an angle bracket
([RFC 3986, appendix C](https://www.rfc-editor.org/rfc/rfc3986#appendix-C)), and where the next address of a list
begins. The punctuation of the sentence after it is left out. A string with several addresses gives one site for each,
at the position of the string, with their order in `nth` from the second on. An address with no computed part counts once
on the same line of one function. At another site it remains evidence.

**Example.** The guide of the shop writes `https://s3.<region>.example.org/bills`. The address goes on after `<region>`,
which is a part to fill in, so the record keeps it whole and its host stays unresolved. The same holds for
`https://api.<your-domain>`. In `https://shop.example.org<br>` the address ends before the tag, and so it does
before the other common tags that start a new line, such as `<p>` and `<li>`.

**Example.** The shop sets an image URL in a Vue template and a different URL in its script. Both
locations appear. The attribute has no enclosing function. Dart, Elixir, PHP, Ruby and Swift files
collected without symbols can likewise supply string locations without a function.

**Example.** A payment URL includes a user name, password and a query. The reader omits these parts and the
fragment. If the secret check flags the line, the record keeps the location and withholds the pattern.
If the user name is computed, the public pattern stays available but
[graph assembly](08-assemble-graph.md#static-addresses) leaves the destination unresolved.

**Example.** The shop writes its database URL in pieces, `"postgresql://admin:" + os.environ["KEY"] + "@db.example.org"`.
The last string begins with `@`, so what comes before it is a user name and a password. The record keeps the location
and `postgresql://` alone.

The reader looks for that `@` in the strings joined after the address, side by side or by an operator (`+`, `.`, `<>`),
inside parentheses too. It goes through 20 strings at most, and one inside a call counts, such as `"KEY"` above. It
stops where an address inside a text ends, and at the first `/`, `?` or `#`. It does not look for an `@` after that.

**Example.** The shop prints `"SHOP_URL=https://shop.example.org\n" + "SHOP_MAIL=ann@example.org"`. The address ends
with its line, so the record keeps it. With a comma in place of `\n`, or a constant such as PHP's `PHP_EOL`, nothing in
the strings says that the address has ended. The reader takes `shop.example.org` for a user name and the record keeps
`https://` alone.

In any string the reader also keeps the location and withholds the pattern of an address that can hold a part of a
password or a token:

| The address | Example |
|---|---|
| Has something other than a port after the colon of its host. A port has at most five digits or a value filled in later (`${}`, `{port}`, `%d`, `*`) | `postgresql://admin:canary` |
| Has an `@` after a `/`, a `?` or a `#`, unless a host with a dot and no port comes first, as in `https://cdn.example.org/npm/cart@2.1/cart.js` | `redis://admin:7?canary@db.example.org` |
| Has in its path a second address with a user of its own | `https://proxy.example.org/redis://:canary@db.example.org` |
| Comes after the name of a credential and `=` on the same line of the string. A list on that line is withheld whole. The `=` and the value can also stand on a line below, after blanks and quotes alone | `WEBHOOK_SECRET=https://hooks.example.org/canary,https://pay.example.org` |
| Has before its query the name of a credential, `=` and a value | `https://hooks.example.org/token=canary` |

Some forms still [get through](../services/secrets-and-masking.md#known-secret-holes), a user name alone among them.

**Example.** The shop has a `POST /pay` route and more address data than the record can hold. The route and
its handler remain available. The address record reports `address_record_too_large` and contains no partial
list. If the limit increases, Daodan reads the candidates again.

**Example.** After a Daodan update, the resolver that linked a variable to its declaration has changed.
Daodan asks for a fresh snapshot before reusing those links. Routes remain available. If the update changed the
address reader alone, Daodan reads the same files again and replaces the old record.

The local record is `address-sites.json` beside the manifest. Its receipt, inventory digest, snapshot stamp
and reader digest must still match on reuse. The reader digest covers the reader's own code, the grammar mapping,
string queries, settings reader version, resolver version, secret mask schema and record size limit (64 MiB).
The `address_sites` product exposes only the candidate and gap counts.

**Example.** The shop builds a hostname with a region argument. The full scan can ask the
[private address task](../../../daodan/core/delegated_tasks/README.md#the-addresses-task) to
interpret this site. It sends a masked window of three lines on each side and relevant evidence
with local line numbers. It groups caller arguments separately. A remote engine can see those
excerpts. Changed, private or unmaskable evidence is withheld. The fast scan skips the request.

The response identifies the target, usage context, host set, HTTP method and path, source kinds,
any configuration key and citations. Unsupported fields, repeated site answers and missing
citations leave gaps. No provider text is used as a diagnostic. Static candidates survive an
unavailable engine or a failed review.
Missing readers and unreadable files appear in the [step's gaps](../../reference/gap-kinds.md#find_entry_points),
one gap for each cause.
The [benchmark](../../../benchmarks/service-hosts/README.md#i1-candidate-sites) checks the new sites and the
existing scanner separately.

## Contract

| Aspect | Value |
|---|---|
| **Step ID** | `find_entry_points` (`FindEntryPoints` in `daodan/core/pipeline/__init__.py`) |
| **Reads** | `inventory`, `stack` (the registry ids and imports Step 3 found), `premap` (toolchains, packages, units, starts, services, workflow triggers, declared entries, gaps and refused restores), `snapshot` (for the binding), optional `edges` for desktop arguments |
| **Desktop cache** | `entry-candidates.json` beside the manifest. The cache key includes the edge store, the stack record and its receipt. A cache miss repeats the reading independently of the route tools. |
| **Address output** | `address-sites.json` (`daodan/address-sites/v1`) beside the manifest holds the candidate sites, gaps and evidence for reuse. |
| **Writes** | `entry-points.json` (`daodan/entry-points/v1`) beside the manifest: `binding`, `inputs_digest`, `sources` (one status per source), `noir_entries` (present when Noir ran, even with no row), `framework_entries` (present only when a framework source stated rows), `tool_versions` (present only when a source states the versions of its tool, today Next.js), `declared_entries`, `declaration_gaps`, `gaps`, `egress`, and `bound` (`{reading, rows, route_named}`) once the snapshot is read |
| **Executes project code** | Only in Daodan's container (`EXECUTES = "container"`): Noir and the frameworks' tools. See [Run the analysed project's code only in Daodan's container](../../adr/2026-12-11-run-project-code-only-in-daodans-container.md) |
| **Failure** | An unreadable snapshot or a missing, corrupt or stale [pre-map](04-find-modules.md#pre-map-ownership-and-recovery) raises `StepFailed` even with cached entries. A source exception becomes a gap. Other failures allow the analysis to continue without routes. |
| **Freshness** | `FindEntryPoints.fresh` asks `entry_points.state`: the record is fresh for the same inventory digest, root, pre-map inputs (`_premap_inputs`: its `inputs_digest` and the pre-map facts listed above) and `NAME@VERSION` of the chosen sources. With a runner (`premap.freshness`) it is stale while a source is `failed`, `unavailable` or `not_run`, or after the answer about a host it asked for changed. A `not_run` whose recorded cause is `DAODAN_CONTAINER=off`, still set, is kept. `bound` has its own stamp (`entry_points.reading`) |

The step guarantees that every source has a status in `sources` (`ran`, `not_needed`, `not_run`, `failed`,
`unavailable`), that each source's rows stay apart (`IDENTITY` joins nothing: no two rows are one fact), and that a
bound row carries either its `symbol` or a `gap` saying why no single function was found.

### Contract departures

[`pipeline-contract.md`](../../specs/pipeline-contract.md#the-nine-steps) makes this step the owner of «where a user
or a request enters» and gives every fact one owner. The step's inputs, output, `EXECUTES`, `WITHOUT` and skipping
match the contract; part of the entries is established outside the step:

- **The host tree-sitter readers also run with the links.** Without a desktop graph the first reading waits for
  the links. The readers of `entries.py` run through `entries._cached_rows`, called by
  `flows.link_facts` (Step 8, `AssembleGraph.routes` → `flows.cached_links`), and through `entries.cached_syntax`,
  called outside the pipeline (`flow_questions`, `system_brief`, `mcp_service`, the command line of `flows`). Their
  rows are kept in `entry-candidates.json`, never in `entry-points.json`, and are read again only when that file's
  key is stale (`entries._stored_rows`).
- **The union of the sources is made with the links** (`entry_points.one_entry` and `flows._read_once`, called by
  `flows.link_facts`), not in the record.
- **Template events are bound with the links.** `angular.bind` runs in `entries.compiled`, not in the step.
- **Declared entries live in `entry-points.json`.** A separate `entry-candidates.json` holds syntax candidates.
  `flow_entries.evidence` derives declarations from `premap.json` only if a matching Step 6 copy is unavailable.

## Mechanics

For [Python windows](../services/desktop-windows.md), `entry_points/desktop.py` matches one external scip-python
symbol to one desktop technology via the imports used by `launchers`. In `entries._passed`, a confirmed SCIP read
of a project function or method must cover the whole argument value in the tree. Each such site gets a
`desktop:` shape classified as an interface entry with `handler_confidence: inferred`. The graph proves
the argument binding. A lambda written as the argument is the handler itself (`handler_source: inline`): the entry
is the lambda's own declaration, started from the function it is written in, and the calls in its body are its
own edges. Outside a resolved toolkit call, a lambda at an event argument (`command=`, `connect`) is a candidate
of the tree reader, with its label, like an arrow function. The [benchmark](../../../benchmarks/gui-python/README.md) shows why the control name
and evidence of execution remain with the press. No project code runs to read these candidates.

The package is `daodan/core/entry_points/`. `entry_points.write` uses the supplied model or reads
`premap.current(manifest)`. `__init__.py` orchestrates the entry sources with the pre-map's machinery
(`premap.Context`, `premap._run`, `premap.join`) and writes the record; `daodan/core/binder.py` binds the rows.

1. **Choose the sources** (`entry_points._chosen`). `CatalogRouter("entry_points.readers", …)` keeps a framework
   source when Step 3 found a registry id that `registry_build.READERS` maps to its module (`nextjs`,
   `reactrouterdom` and `remixrun`, `nuxtjs`, `sveltekit`, `angular`, `astro`). A matching direct npm declaration in
   `package.json` can also enable the reader when Step 3 misses its identifier. Noir runs on
   every project. With no stack record (`found is None`) every source of `SOURCES` runs.
2. **Run them in `SOURCES` order** (`noir`, `nextjs`, `react_router`, `nuxt`, `sveltekit`, `angular`, `astro`). Each
   source gives `commands(context)` and `read(context, commands, results)`; the runner executes the commands in the
   container. A framework source gives commands only for the folders whose `package.json` declares its package
   (`frameworks.folders`); with none it ends `not_needed`.
3. **Bind the routes** (`entry_points.bound`, only once the snapshot is read). `binder.bind` takes the rows of Noir
   and of `FRAMEWORK_SOURCES` and uses two exact forms:
   - **Exports** (`exports`, or `methods` when each export is an HTTP method of the route): the snapshot's export
     table names the function (`resolver.exported_target`).
   - **A name at a position** (`handler` with a `site` `file:line`): the one function of that name whose lines hold
     the line. For Noir's rows only, failing that, the one function that starts at the line when Noir's name agrees
     with it (`binder._agrees`: the same name or qualified name, the same last segment, the owning class, a factory;
     a function written with no name takes any).

     **Example.** Noir reads the routes from the source and says that `create_order`, at line 12 of `api/orders.py`,
     answers `POST /orders`. A function with that name starts there, so the route gets it. If `register_routes`
     started at line 12 instead, the route would get neither, and the gap would give both names: a line number alone
     does not prove who answers.

   - A row with no unique function carries a `gap` string. An export the module does not make is no gap when
     another export of the row is bound or the row's exports are optional (`exports_optional`, a layout's data
     functions).
4. **Publish** (`entry_points.write`): the record is written whole to a temporary file and renamed. A snapshot that
   changed while the sources ran is refused with an error. During a full pass (`fast_scan=False`) with an active AI
   profile, `graph_consolidation.classify_entry_shapes` also classifies unknown syntax entry shapes into
   `flow-rules.json` (`ingresso` rules with `source: modello`, under `model_rules`); a failed call is a `box_*` gap event, and neither
   it nor a missing engine blocks Step 6.

The record is not the last word on the entries. When the links are made (`flows.link_facts`):

- `entry_points.one_entry` drops Noir's route where a bound, gap-free row of a framework source has the same path
  schema in the same file or on the same function, with a compatible method. Another path, or a method no framework
  row of that file and path carries, stays a route of its own. The key holds no mount prefix or router, and no
  diagnostic records the dropped row.

  **Example.** In the same file Next.js finds `GET /api/orders/[id]` and Noir finds `GET /api/orders/:id`. These are
  two spellings of one route, so you see one entry, the one from Next.js. If Noir also finds a `DELETE` there, that
  is a second entry, because Next.js did not report it.

  **Example.** In `pages/api/orders.ts` one function answers every method, so Next.js's row has the method `*` and Noir's
  `GET` and `POST` on that function stay beside it. The shop's call `POST /api/orders` leads to the function in both
  cases, with or without Noir.

- `flows._read_once` does the same across the syntax readers and the rules, whose rows carry less. It drops a route
  with no path where a tool declares a route with its path on the same function, and the row a rule gives where a
  reader has the same function at the same place. Two routes of one function that a tool declares stay two. If the
  tool finds only one of them, the other gives no entry of its own: the function and its flow stay.

  **Example.** Noir finds `POST /orders` on `create_order`, and the decorator reader sees `@app.post` above the same
  function. You see one entry, `POST /orders`. For `refund_order`, which Noir missed, you see the decorator's entry,
  without the path.

  **Example.** The page calls `form.addEventListener('submit', sendOrder)`. The syntax reader finds it and a link rule
  names it too. You see one control. If `sendOrder` is also bound to a menu, that is a second one.

- `entries.compiled` puts the rows of Angular's compiler in place of the tree reader's at the same events and binds
  them (`angular.bind`). Astro's rows are added as they are: each carries a gap and is bound to no function.
- `flow_entries.evidence` reads the declarations saved by `flow_entries.from_premap` in Step 6. They include Cargo binaries,
  the programs of `[project.scripts]`, `[project.gui-scripts]`, `[tool.poetry.scripts]`, `setup.cfg` and a literal
  `setup()` (each citing the file that declares it), workflow triggers and Compose services.
- `observed_entries.rows` adds the controls Step 7 pressed in the browser that no static candidate stands for.

### Route sources

Which tool gives the entries of a framework:

| Framework | Source | Tool |
|---|---|---|
| Next.js | `nextjs.py` (`FRAMEWORK_SOURCES`) | Daodan's script `next_routes.mjs`, which asks the installed `next` for the list `next build` starts from, then `next typegen` for the layouts. [Results by version](../../upstream-gaps.md#nextjs). |
| React Router, Remix | `react_router.py` (`FRAMEWORK_SOURCES`) | `react-router routes --json` or `remix routes --json` |
| Nuxt | `nuxt.py` (`FRAMEWORK_SOURCES`) | `nuxt prepare`, then Daodan's script `nuxt_pages.mjs` for the pages |
| SvelteKit | `sveltekit.py` (`FRAMEWORK_SOURCES`) | `svelte-kit sync` |
| Angular | `angular.py` (`TEMPLATE_SOURCES`) | Angular's `parseTemplate` and template type checker (`angular_templates.mjs`) |
| Astro | `astro.py` (`TEMPLATE_SOURCES`) | `parse` of the project's own Astro compiler (`astro_templates.mjs`) |
| Every other backend framework (Express, Hono, Django, FastAPI, Flask among them) | `noir.py` only | OWASP Noir `1.5.0`: `noir scan /work -f json --no-log`, which reads routes without starting the app |
| A framework with no tool of its own for its events (React's `onClick`, for example) | `entries.py` with `daodan/data/entry-queries.json` | Host tree-sitter readers (`argomento`, `attributo`, `decoratore`, and the `residuo` net over the links), which execute nothing |

For Next.js the record also keeps `tool_versions`: for each folder, the version declared, the one the lockfile selects,
the one installed and the one that listed the routes. [Why the build's own functions](../../adr/2026-12-26-list-nextjs-routes-with-the-functions-its-build-uses.md).

**Example.** The shop declares `next` `^14.2.0` in `web/`, and its lockfile selects `14.2.3`. Next.js `14.2.3` is installed
and lists `/`, `/account` and `/signin` with their files. The record holds the four versions, one beside the other. If the
installed version were `14.2.35`, a gap would say that these are the routes of `14.2.35`.

A dedicated source exists only where the framework ships a tool that states its routes or template events:
[Find entry points with each framework's own tool first and Noir on every project](../../adr/2026-11-25-find-entry-points-with-framework-tools-first-and-noir-everywhere.md),
[Take Express, Hono, Django, FastAPI and Flask routes from Noir only](../../adr/2026-12-09-take-express-hono-django-fastapi-and-flask-routes-from-noir-only.md),
[Leave Noir's lost Express mount prefixes to an upstream release](../../adr/2026-12-09-leave-noirs-lost-express-mount-prefixes-to-an-upstream-release.md).
The host readers follow
[Read source code with tree-sitter](../../adr/2026-11-27-read-source-code-with-tree-sitter-except-sql-and-pl-sql.md)
and [Pick syntax nodes by type with a tree-sitter query](../../adr/2026-12-04-pick-syntax-nodes-by-type-with-a-tree-sitter-query.md).

## Gaps

What a gap is: [Gaps](../../concepts/gaps.md). The step keeps its gaps in `gaps` of `entry-points.json`, each with
the `source` that said it, and emits each one as a `gap` event.

| Kind | Cause | State of the source |
|---|---|---|
| `model_not_run` | No runner (`fast_scan=True`) or no container engine: the commands did not run. The gap carries its `cause` (`deferred` without a runner, else the engine's) and its `remedy` | `not_run` |
| `source_failed` | The source raised: Noir exited non-zero, its report has no `endpoints` array, or the runner answered fewer commands than asked | `failed` |
| `source_unavailable` | The source raised an error that names what to install | `unavailable` |
| `model_failed` | A framework tool exited non-zero, was ended by `timeout`, or printed no output of the known layout. A command the memory limit of its run killed (exit 137 outside `timeout`, or no exit status) also has one on its folder, from `premap._run`, whose cause names that limit in GB; where the kill ended the run's shell, only the first command without a status has it, as the ones after it never started. The source's other folders still count | `ran` |
| `model_partial` | The tool answered in part: two files for one address, a page in another language, a `basePath`, a lockfile that selects another version, or a list that only `next typegen` could give (Next.js); no route of the known layout (React Router, Nuxt), scan errors or an absent line (Noir), a template or component the compiler could not read (Angular, Astro) | `ran` |
| `outside_snapshot` | The tool cites a file that is not in the snapshot | `ran` |

[Gap kinds](../../reference/gap-kinds.md#find_entry_points) has the example of `outside_snapshot`.

A successful run that returns no entry is not a failure: the source ends `ran`. Because a `model_failed` gap leaves
its source `ran`, it does not make the record stale. Gaps of the container's preparation (a restore, a toolchain)
pass through with the source's name.

A row that cannot be bound has no gap kind: it keeps a `gap` string in `bound.rows`, for example an anonymous
default export (`ANONYMOUS_DEFAULT`) or several functions starting at the line Noir cites.

**Example.** The page `/orders` is a file that ends with `export default () => ...`, a function without a name.
Daodan knows that the page exists and has no function to start its flow from. The gap says that the default export is
anonymous. Give the function a name and Daodan can bind the page to it.

When the links read the records, `flow_entries.evidence` adds `noir_unavailable` (no readable record, or no Noir
run in it) and `declared_entries_unavailable` (no pre-map of this snapshot); they reach the journal as gaps of
Step 8.

## Handoffs

- [07 · `run_and_observe`](07-run-and-observe.md) seeds the browser exploration with the static page routes of the
  record (`dynamic.app._pages`), gives the `commands` task the entries of each module (`flow_entries.evidence`), and
  returns the controls it pressed as entries (`observed-controls.json`).
- [08 · `assemble_graph`](08-assemble-graph.md) joins the HTTP calls Step 5 resolved to the bound routes
  (`flows.cached_links`) and runs the host readers.
- The envelope (`visual.py`) reads `framework_entries` for the pages of the explored interface; its format is in
  [`visual-envelope.md`](../../specs/visual-envelope.md).
- Upstream: [01 · `list_files`](01-list-files.md), [02 · `read_code`](02-read-code.md),
  [03 · `recognize_stack`](03-recognize-stack.md), [04 · `find_modules`](04-find-modules.md); the router is
  described in [Pipeline orchestration](../services/pipeline-orchestration.md).

---

[Reading guide](../../README.md#l3--architecture) · [What can a run add to the map? →](07-run-and-observe.md)
