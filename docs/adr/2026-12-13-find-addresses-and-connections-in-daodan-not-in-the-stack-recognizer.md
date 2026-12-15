# Find addresses and connections in Daodan, not in the stack recognizer

- **Status:** Proposed
- **Date:** 2026-12-13

## Context

Daodan's [internal stack recognizer](2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md)
names the dependencies, libraries, frameworks and tools that a project's files declare.
Determining whether the code calls a service belongs to flow analysis.

On 13 December the fork also became the reader of hostnames in sources. Releases .13 to .15 added a host detector to it
(`src/rules/spec/hosts/`, 15 bundled Tree-sitter grammars), then a reader of simple interpolations that offers a
catalogue host when a variable name or a DNS suffix matches a rule. Daodan takes those rows (`hostHints`, `hostGaps`,
`mentions` in `stack_recognition._signs`) and the optional model task sees nothing else: `delegated_tasks/hosts.py`
sends `basis`, `tech`, `host`, `path` and `line` for each row and can only choose a context for it.

The owner named four mistakes in this: service recognition is coupled to dependency recognition; the fork carries
logic of Daodan's; the model is limited upstream; a later phase's work is done early. The measures agree.

- A service needs no dependency: `const HOST = "api.github.com"; fetch(`https://${HOST}/repos`)` uses GitHub with no
  GitHub package.
- On the 20-project challenge set, literal mentions find 0 of 10 true dynamic sites. Hints find 8 of 10 with 4 wrong
  hosts. Two projects that bind a variable to the GitHub API hostname are missed because the fork has no rule for that
  identifier, and «a model restricted to returned sites cannot recover them».
- A host outside the catalogue is never reported, by construction.
- The detector costs the recognizer its memory: up to 3.26 GiB of Node resident memory on the mixed-grammar fixture.
- Daodan already starts the project's environment, starts the app and passes every outbound connection through its
  own proxy (`daodan/core/egress_proxy.py`). The proxy logs refused, asked and lost connections and the full ceiling
  (`MARK_REFUSED`, `MARK_ASKED`, `MARK_GONE`, `MARK_FULL`). An allowed connection leaves no record. The browser counts
  requests to another origin and keeps no host.
- The proxy knows which host a run contacted and never which code contacted it. The recorders of the dynamic step
  (`dynamic/javascript_record.js`, `dynamic/python_record.py`) write each call site with its callee and no value. An
  address whose host or path is configured or computed at run time therefore has no reader: the site names no host
  for a connection to confirm.
- A service can receive a real value while an app reads a placeholder from an unselected `.env` file.
  [Two projects reproduced this failure](../../benchmarks/module-runtime/README.md#does-replacing-the-environment-file-change-what-the-app-can-connect-to).
  Both connected when the URL was authorised in the file.
- `flows` already reads a path as a schema (`path_schema`, `REST`: «each parameter is `{}`, a template counts»). The
  most literal route wins and a tie is «an uncertain link, a gap with its candidates».

## Decision

One owner in Daodan holds the fact «this code talks to this address», under the owner's rule that
[code gathers the facts, the model judges and only a person confirms](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md).
The stack recognizer returns to declarations.

### Prerequisite and disclosure

The [implementation plan](../plans/indirizzi-e-connessioni.md) starts with the
[environment rules for Kiri](../specs/module-preparation-and-start.md#rules-for-an-authorised-run).
Daodan checks every in-scope environment file with Secretlint, examples included. Kiri can already supply
[selected file and process inputs](../reference/configuration.md#project-settings-in-kiri) independently.
Services receive their own declared references. Neither a model response nor a clean scan authorises a value.
Private runs [check their output](../architecture/services/secrets-and-masking.md#how-daodan-checks-a-runs-output)
before publication. The proposed address task must also protect the source fragments it collects.

For each candidate the configured model, including a remote one, may read the expression and only the
declarations needed to explain its missing parts. Daodan substitutes references for known private values,
then checks the text with Secretlint. If either protection fails the text is withheld and the reason recorded.
The model may still see proprietary source. The task sends neither whole files nor the private mapping.

### Ownership and evidence

| Phase | Owner | What it gives |
|---|---|---|
| Stack recognition | stack-analyser | Dependencies and technologies the files declare. No hostname, no interpolation |
| Candidate sites | `find_entry_points`, from the syntax tree | Each candidate expression, its file, line, enclosing function and available declarations for interpolated names. No interpretation |
| Model judgement | a delegated task of `find_entry_points` | For each site: what it calls (host, method, path), the source of each part that is not written (a constant, a configuration key, a value computed at run time), whether the target is a route of the project or an address outside it, and whether the site is application, test or example |
| Proxy events | Kiri's egress proxy and the runner | Host, port and phase of each connection made through the proxy in every run. Requests for approval and refusals stay distinct |
| Observed calls | `run_and_observe` | The site that opened a connection, where the runtime recorder can identify it |
| Correlation | `flows` | The route or service of each judged site, joined with a declared route, an authorised hostname from the run or a connection observed. An address no registry entry names stays an address |

- The scan decides nothing. It has no rule per service, per library or per way of writing a call, and no table of
  functions that make requests: no table can name every way to make a call. It selects nodes by grammar
  (`daodan/core/languages/_treesitter.py`) and its one duty is to lose no site. Rebuilding a value from its bindings
  is the model's reading, not code.
- The model reads sites of every kind of call, inside the project and outside it. The same judgement serves the
  graph, the flows and the services, and closes the gap `flows.link_facts` leaves today: «a URL or method that is
  not a literal is a gap».
- Code keeps the answer in shape only (`delegated_tasks`): the task's schema, a site that exists in the inventory, a
  cited name or text that the cited lines hold. A dropped answer is a gap with its reason. Code never rewrites a
  judgement.
- Evidence keeps its grade. A whole literal is `mentioned`, a model's reading is `inferred`, a connection the proxy
  saw is observed. A configured hostname alone proves no contact.
- An address is an expression whose parts are written or not. Daodan needs the target of a site, not the value of
  each part: the written text is a schema in which a part that is not written meets anything, and resolving is
  meeting that schema with a whole fact. Code compares and never rebuilds a value. The rule is the one `flows` has
  for a path: the most literal target wins and a tie is an uncertain link with its candidates.
  - A path meets a route the project declares. For an address outside the project the host names the service and a
    computed path changes nothing.
  - During the run Daodan resolves a cited configuration key privately against the source supplied to the
    consumer. `commands.env_values` covers only values the person entered. Before discarding the binding, the
    runner can give `flows` the hostname and its provenance if disclosure is allowed. A missing, ambiguous or
    private destination stays unresolved unless a separate observation identifies a disclosable host.
  - A host written in part (`${tenant}.api.example.com`) meets a registry host or a connection the proxy saw.
- Kiri records permitted connections in every phase, including installation, build, tests, start and exploration.
  Keep only host, port and phase for each connection, subject to masking. Omit URLs, headers and payloads.
  Preserve repeated contacts across phases and keep network approvals unchanged. A build download cannot prove
  an application call, even when both use the same host. An approval alone proves no connection.
- Only a connection matched to the originating site in the same run and phase can confirm a call. Missing or
  ambiguous attribution leaves a gap with its cause and no inferred caller. Proxy events remain available even
  when the runtime has no recorder. For each connection the recorder takes the first project frame on the stack
  and writes `{site, host, port}` within that phase, using its existing call-site format.
  It is one hook per runtime, on the runtime's own instrumentation (the audit events of Python's
  `sys.audit`, the channels of Node's `diagnostics_channel`), never one per client library. It covers a host that is
  wholly computed and a call made inside a package, where the project holds no string. A runtime with no hook is a
  gap with its cause.
- Two steps own the work and stay separate. `find_entry_points` owns the static part: it has the snapshot among
  its inputs, the fast scan runs it, and the scan of sites runs nothing of the project. `run_and_observe` owns the
  dynamic part. Neither rediscovers the other's facts: the join reads the two records, as `flows` reads the routes.
- In an analysis the static phases run first and stand alone: the fast scan runs nothing, and a run sees only the
  code it executes. A site whose host is not written enters the graph as an unresolved address on its function. The
  run can supply the host. Confirmation requires an attributed connection.
- With no engine configured the judgement is the gap `box_engine_unavailable`, as for every delegated task. Whole
  literals and observed connections remain.
- The environment prerequisite comes first in development. It adds no execution to the fast scan.
- A failed or absent phase is a gap with its cause. It is never proof that the project contacts nothing.
- The recognizer (`stack-analyzer/`) loses `src/rules/spec/hosts/`, the host fields of its CLI and the grammars bundled for them. `stack_recognition`
  stops reading `hostHints`, `hostGaps` and host `mentions`.

## Alternatives considered

- Add rules to the fork for each missed identifier: rejected. It is a rule on the form of a case, and the next
  project is missed the same way.
- Give the model the whole source and no scan: rejected. Cost grows with the project, and a site needs a file and a
  line Daodan can verify.
- Rebuild dynamic values in code, or find calls through a table of client functions: rejected by the owner. It maps
  ways of writing a call one by one, and `daodan/data/http-clients.json` holds two clients under its three-project
  rule.
- Dynamic observation alone: rejected. A service on a path the exploration does not reach stays unseen, and the fast
  scan runs nothing.
- Take the place of an observed connection from the proxy: rejected. The proxy sees a host and a port, and a host
  with no site is no edge of the graph and no step of a flow.
- Record the value of every candidate expression as the run evaluates it: rejected. It rewrites project code for
  each language and misses a call a package makes. One hook where the runtime opens the connection gives the host
  and the place with less code.
- Keep the detector in the fork and widen the model task: rejected. The coupling and the memory cost remain.

## Consequences

- The registry's hosts (40 hosts for 35 ids, today «all supplied by the fork») need an owner that is not the
  detector: the catalogue build keeps them, or the registry holds them directly.
- The row of [`docs/upstream-gaps.md`](../upstream-gaps.md) on the CLI's sited host projection is removed with the
  fork change it describes.
- [The service-hosts benchmark](../../benchmarks/service-hosts/README.md) and its challenge set stay as the measure:
  the new reader must keep the 23 fixture sites and the real-project digests, and is scored on the same 20 labelled
  sites, cases 14 and 15 included.
- Before acceptance the benchmarks must show which candidate sites and declarations give the model sufficient
  coverage within budget, and whether the route links preserve the wrapper evidence from
  `daodan/data/http-clients.json`. Measure Python and Node behind the proxy before changing the recorders.
  Check whether each hook reports the requested host and retains a project frame even in a callback.

## Evidence

- [List HTTP client functions in a data table keyed by the analyzer's symbol](2026-11-27-list-http-client-functions-in-a-data-table.md):
  the call sites the graph has today and the gap on a URL that is not a literal.
- [benchmarks/service-hosts/README.md](../../benchmarks/service-hosts/README.md): what the fork's detector added,
  its memory and the code that remains.
- [benchmarks/service-hosts/corpus.md](../../benchmarks/service-hosts/corpus.md): the 20-project challenge set, the
  two missed GitHub sites and the model's review.
- On 14 December 2026 [rule A](../../benchmarks/service-hosts/candidates.md) offered every labelled site,
  including 14 and 15, with 295 candidates on the median project and 4,887 on the largest. It missed the
  proof line at 15 sites. The [judgement experiment](../../benchmarks/service-hosts/README.md#judging-the-labelled-sites-with-their-proof-14-december-2026)
  supplied the annotated proof lines alongside the masked context. One `janura-bench` batch failed
  (`box_engine_failed`). All 20 sites went unanswered. Host and target accuracy remain unknown.
  The sample contains only external destinations and says nothing about finding the bindings automatically.
- The owner's decisions of 13–15 December 2026 cover separate static and dynamic steps, faithful authorised
  configuration in Kiri, minimal masked source for the model and phase attribution across all proxy runs.
