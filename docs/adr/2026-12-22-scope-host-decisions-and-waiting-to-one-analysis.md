# Scope host decisions and waiting to one analysis

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

The proxy once opened, besides the package registries, the hosts a project declared (as a CI would), fixed hosts of
Daodan's tools and a retry for Gradle: the analysed project chose where its code connected. Every other host then
became a request refused at once and re-run after a yes, while execution ran without network. The owner asked that
every run go with the network, behind Daodan's firewall, and that the App behave like a PC's firewall: the connection
waits for the person.

A corpus or a benchmark run has no person to answer, and the test rule asks that each request for a public host be
answered «allow once» for that analysis and recorded, without adding a host to a pre-approved list. An in-process
callable (`on_request` of `egress.analysis`) answered in the person's place: no surface named it, no record said who
had answered, and nothing bound what it could answer.

Two concurrent analyses can run the same checkout and ask for the same host.
The project path alone cannot identify which run the person answered.
A detached analysis must also finish its cleanup when the App closes.

## Decision

- Each analysis gets a random identifier. Use it together with the canonical project path for pending requests,
  transient answers, automatic decisions, lookup budgets and the sites that declare hosts. The proxy thread inherits
  the context. An analyzer process takes the identifier from its running pass. Only the App routes a person's reply
  to a waiting group, under the shared file lock. A stale reply for a finished analysis cannot approve another.
  Unanswered requests remain visible after completion. A temporary answer given between runs goes to the next
  analysis that takes it. Persistent choices still apply to the project.

- **Boundary:** no direct way out of a container that runs project code. Every phase (preparation, lifecycle scripts,
  execution, the CI service pod) is on the run's internal network (`container.internal_network`, `INTERNAL_NETWORK`,
  `NO_HOST_ON_BRIDGE`), whose only exit is the run's proxy (`container.start_proxy`, `egress_proxy.EgressProxy`),
  redirects, DNS and literal IPs included.
- **Without asking** (`egress.decide` says `allow`): the canonical hosts (`egress.REGISTRIES`), the hosts answered
  `always` for the project and those answered `once` in this analysis.
- **Blocked hosts** (`block` for the project, `no` in this analysis): refused at once, with no question
  (`host_denied`). [Refusal tests](../../tests/test_codebase_map_egress.py) also cover an allowed
  HTTPS host that the proxy refused. Its gap identifies the proxy. A declaration or a held request
  supplies no such evidence.
- **Any other host**, declared by the project or assigned by Daodan to a tool included, asks.
- **In the App** (`DAODAN_ANSWERS=app`, set by `app.main`; `egress.answerable`) the gateway holds the
  connection after the client's TLS greeting, before anything is passed on (`DAODAN_ASK`, `container.Asked`,
  [Make the run's proxy the transparent gateway of its network](2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md)),
  the request is pending at once, and the requests drawer
  (`viewer/app/requests-drawer.tsx`) opens without taking focus. Each host has ten minutes from its own first request, so a host
  asked near the end of another's wait has its whole time. When a request has expired and no answer has come for ten
  minutes nobody is at the App: a host asked then does not wait, or a project that asks one new host after another would
  hold its run for ever. The wait does not count against the command's limit (`container.attached`). `always` and `once` let it pass,
  `no` and `block` refuse it (`egress.REPLIES`, `egress.reply`, `/api/app/egress`). Cleanup uses the remaining time.
  Expiry closes the route for this run without creating a user decision. When a tool gives up before approval,
  only replayable phases can run again (`Asked.settle`, `container.run_in_container`).
- **Declared hosts** are asked before the step starts (`egress.preflight`): in the App the step waits for the answers
  (`egress.wait`). A preflight still unanswered after ten minutes leaves the step unstarted with `approval_required`.
- **Where nobody answers** (MCP, the command line without the flag) the proxy refuses at once and the request stays
  (`approval_required`). MCP and the command line list pending requests (`egress.groups`, through
  `codebase_map_status` and `daodan egress`) and never answer: the model reads the analysed project, and an MCP client
  that is an agent can answer an elicitation by itself.
- A step that succeeds despite a refused host keeps its result, and the request stays visible. A request names its
  tool, the files that declare its host, its address and whether that address is in the user's network.
- **One flag answers for the person:** `--dangerously-allow-all-hosts` (`engine_pass.ALLOW_ALL_HOSTS`), on the two
  commands that start an analysis (`daodan snapshot write`, `snapshot.cmd_write`; `daodan resolve_edges MANIFEST
  --pass`). Without it only the person in the App approves.
  - It sets `allow_all_hosts` on `pipeline.run`, which enters `egress.analysis(project, allow_all_hosts=True)`, the one
    internal entry (`egress.allowing_all`, `ALLOWS_ALL`). The detached pass and each analyzer stage receive the flag in
    their own command line (`engine_pass.engine_command`, `engine_pass._launch`); a stage takes it only from a pass
    still running (`resolve_edges._arguments`, `_stage_of_a_running_pass`, `_stage`).
  - Each request of that analysis is answered at once through the path of the person's answer (`egress.collect`,
    `egress.respond`): `once` for a public host, `no` for a literal private, loopback, link-local or cloud-metadata
    address and for a `localhost` name (`host_denied`). The proxy holds the connection for the answer as in the App
    (`egress.answerable`). A name the flag allowed is connected only to a publicly routable address
    (`egress_proxy.connect_public`, `is_public_ip`), at port 443 only (an apt archive at 80); a host the project
    blocked stays blocked.
  - The answers are the analysis's (`SESSION_FILE`) and end with it (`egress.end`). Nothing is written to the
    project's lists in `.daodan`, to the canonical hosts or to a benchmark's list; the next analysis asks again.
  - Each answer the flag gives is kept beside the analysis's answers with `"by": "flag"` (`egress.FLAG`,
    `egress.answered`). The command prints one warning line on stderr when the analysis starts (`egress.analysis`);
    the journal carries a `warning` event at the start and one at the end with the answers (`pipeline._flagged`,
    `allow_all_hosts` and `answers` in its data).
  - Daodan reads it from no App setting, MCP tool argument or environment variable, so an assistant that drives Daodan
    through MCP cannot turn it on. A benchmark that calls Python and no command
    (`benchmarks/module-runtime/modal_corpus.py`) enters the same `egress.analysis`.

## Alternatives considered

- Opening the hosts the project declares, as a CI does: withdrawn; the analysed project would choose where its code
  connects.
- Refusing at once and re-running the step after a yes: kept only where nobody can answer (MCP, the command line
  without the flag), where the request waits for the App and a new analysis.
- Execution without network: replaced; every phase runs behind the same proxy.
- Waiting indefinitely can strand a detached process. Continuing with implicit access would bypass the person.
- Approving from MCP, by an answer or a tool argument: rejected, since an agent can approve its own request.
- Keeping the in-process callable: rejected; a capability that answers for the person must be declared, bounded and
  recorded.
- Adding the hosts a corpus needs to the canonical list or to a benchmark's list: rejected; a list approves a host for
  every project and every later analysis.
- An environment variable or an App setting for the flag: rejected; an agent can set either without the person seeing
  a command.
- Allowing non-public addresses with the flag too: rejected; the user's network and a cloud's metadata service hold
  what no corpus needs.

## Consequences

- Gaps: `approval_required`, `host_denied`, `proxy_connections_full`. The plan shows the waiting action as
  `awaiting_approval`; the pre-map turns stale only when an answer changes (`premap.egress_state`).
- The channel between proxy and host is the engine's command line: requests from the proxy's log, answers copied into
  the proxy container (`egress_proxy.write_answer_tar`).
- From MCP or the command line without the flag, a project with undecided hosts stays incomplete until a person
  answers in the App.
- The code does not look host names up on the host, so as not to open a DNS channel (`egress.requests`, `resolve_dns`
  off and set by no caller): only a literal address shows an address, and only it or a `localhost` name can carry the
  user's-network flag. A name that resolves to a non-public address is refused by the proxy.
- The flag's risk is plain: the proxy is what stops analysed code from sending data out. With the flag a malicious
  install script, build script or test reaches any public host and can send it whatever the container holds. The flag
  is for corpora and benchmarks of known projects, not for a repository that is not trusted. The container's other
  limits hold: the code still runs only in Daodan's container, behind the proxy, without the host's files or secrets
  beyond what the run is given.
- Image pulls occur outside the proxy. Pending requests and session answers are plain files outside the project.
  An abrupt termination can leave an orphaned register. A new analysis gets a new identifier and never inherits
  that register. After a flagged analysis only the journal's event and a benchmark's own result
  (`network_decisions`) keep the flag's answers; the App shows the journal's warning as any other event and has no
  view of its own for them.

## Evidence

- `benchmarks/egress/` probe rows for approval and execution (removed from the tree on 30 November 2026; in git
  history, `git log -- benchmarks/egress`)
- [Container isolation and egress firewall](../architecture/services/container-and-egress.md)
- [`daodan/core/egress.py`](../../daodan/core/egress.py), [`daodan/core/pipeline/__init__.py`](../../daodan/core/pipeline/__init__.py),
  [`daodan/core/resolve_edges.py`](../../daodan/core/resolve_edges.py),
  [`daodan/core/engine_pass.py`](../../daodan/core/engine_pass.py), [`daodan/core/snapshot.py`](../../daodan/core/snapshot.py)
- [`tests/test_codebase_map_egress.py`](../../tests/test_codebase_map_egress.py),
  [`tests/test_codebase_map_container.py`](../../tests/test_codebase_map_container.py),
  [`tests/test_codebase_map_resolve_edges.py`](../../tests/test_codebase_map_resolve_edges.py),
  [`tests/test_codebase_map_pipeline.py`](../../tests/test_codebase_map_pipeline.py)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Make the run's proxy the transparent gateway of its network](2026-12-24-make-the-runs-proxy-the-transparent-gateway-of-its-network.md)
- [Keep network answers as a log in the project's `.daodan`, applied only where the person approved them](2026-12-12-keep-network-answers-as-a-log-in-the-daodan-applied-only-where-the-person-approved-them.md)
- [Open only package registries and toolchain hosts without asking](2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)
- [Compute the plan on each call and share it across the App, MCP and the CLI](2026-11-25-compute-the-plan-on-each-call-and-share-it-across-surfaces.md)
