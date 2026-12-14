# Find addresses and connections in Daodan, not in the stack recognizer

- **Status:** Proposed
- **Date:** 2026-12-13

## Context

The stack recognizer (the owner's fork of Specfy's stack-analyser) exists to name what a project's files declare:
dependencies, libraries, frameworks, tools. [The decision that put it first](2026-11-27-recognize-the-stack-only-with-the-stack-analyser-fork-from-the-inventory-alone.md)
said so: «what the code uses without declaring it (an HTTP call to a service with no SDK) is left to the flow analysis».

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

## Decision

One owner in Daodan holds the fact «this code talks to this address», under the owner's rule that
[code gathers the facts, the model judges and only a person confirms](2026-12-05-let-code-gather-facts-the-model-judge-and-only-a-person-confirm.md).
The stack recognizer returns to declarations.

| Phase | Owner | What it gives |
|---|---|---|
| Stack recognition | stack-analyser | Dependencies and technologies the files declare. No hostname, no interpolation |
| Candidate sites | Daodan, from the syntax tree | Every expression that holds an address or a path, whole or with interpolated parts, with its file, line, enclosing function and the lines around it. No interpretation |
| Model judgement | delegated task | For each site: what it calls (host, method, path), whether the target is a route of the project or an address outside it, and whether the site is application, test or example |
| Observed connections | `run_and_observe` | The host and port of each connection the proxy allowed, and of each one it refused or asked |
| Correlation | Daodan | The route or the service of each judged site, joined with the connections observed. An address no registry entry names stays an address |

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
  saw is observed. An observed connection to the host a site names confirms that site. Only the site gives the graph
  an edge from a function to a route or a service.
- With no engine configured the judgement is the gap `box_engine_unavailable`, as for every delegated task. Whole
  literals and observed connections remain.
- Built in this order: observed connections (the proxy already sees them), then candidate sites, then the judgement.
- A failed or absent phase is a gap with its cause. It is never proof that the project contacts nothing.
- The fork loses `src/rules/spec/hosts/`, the host fields of its CLI and the grammars bundled for them. `stack_recognition`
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
- Keep the detector in the fork and widen the model task: rejected. The coupling and the memory cost remain.

## Consequences

- The registry's hosts (40 hosts for 35 ids, today «all supplied by the fork») need an owner that is not the
  detector: the catalogue build keeps them, or the registry holds them directly.
- The row of [`docs/upstream-gaps.md`](../upstream-gaps.md) on the CLI's sited host projection is removed with the
  fork change it describes.
- [The service-hosts benchmark](../../benchmarks/service-hosts/README.md) and its challenge set stay as the measure:
  the new reader must keep the 23 fixture sites and the real-project digests, and is scored on the same 20 labelled
  sites, cases 14 and 15 included.
- To settle before acceptance:
  - which step owns the scan, under [one owner per fact](2026-12-13-run-the-analysis-as-nine-steps-with-one-owner-per-fact.md):
    a sub-step of an existing step or a new one, and whether the fast scan runs it;
  - what makes an expression a candidate, so that no site is lost and the count stays payable: the cost of the
    judgement grows with the number of sites;
  - what the model sees. The current host task withholds URLs and project values. Giving it source lines,
    even masked by Secretlint, moves a privacy boundary. The public benchmark leaves that choice open.
  - what becomes of `daodan/data/http-clients.json` and the wrapper proof once the judgement gives the route links;
  - whether an allowed connection is logged by the proxy for every container run or only for the app's run, and how
    a build's registry traffic is told from the app's.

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
- The owner's statement of 2026-12-13 in the project thread.
