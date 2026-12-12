# Approve every other host only in the App, holding the connection like a PC firewall

- **Status:** Accepted, partially superseded by [Allow every public host for one analysis only by an explicit command-line flag](2026-12-12-allow-every-public-host-for-one-analysis-only-by-an-explicit-command-line-flag.md)
- **Date:** 2026-11-28

## Context

The proxy used to open, besides the package registries, the hosts a project declared (as a CI would), fixed hosts of
Daodan's tools and a retry for Gradle: the analysed project chose where its code connected. Then every other host
became a request: the proxy refused it at once and the step ran again after a yes, while execution ran without
network, so a host it needed became a request re-run in the preparation. The owner asked that every run go with the
network, behind Daodan's firewall, and that the App behave like a PC's firewall: the connection waits for the person.

## Decision

- **Boundary:** no direct way out of a container that runs project code. The proxy ([Use Daodan's own zero-dependency egress proxy](2026-11-27-use-daodans-own-zero-dependency-egress-proxy.md)) is the only exit for
  every phase (preparation, lifecycle scripts, execution, the CI service pod), redirects, DNS and literal IPs included.
- **Without asking:** the canonical hosts ([Open only package registries and toolchain hosts without asking](2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)), the hosts approved for the project ([Keep network answers in the project's `.daodan`, applied only from their author](2026-11-28-keep-network-answers-in-the-project-file-trusted-only-from-their-author.md)) and those
  allowed for this analysis.
- **Blocked hosts:** refused at once, with a notice and no question (`host_denied`).
- **Any other host**, declared by the project or assigned by Daodan to a tool included, asks. In the App
  (`DAODAN_ANSWERS=app`, `egress.answerable`) the proxy holds the `CONNECT` before TLS (`DAODAN_ASK`,
  `container.Asked`) and the Requests drawer opens without taking focus. The connection waits with no time limit, and the
  wait does not count against the command's limit (`container.attached`). «Always» and «Only this time» let it pass,
  «No» and «Block» refuse it. If the tool gave up on its own timeout, the run goes again once after a yes
  (`Asked.settle`).
- **Declared hosts** are asked before the step starts (`egress.preflight`): in the App the step waits for the answers.
- **Where nobody answers** (MCP, command line) the proxy refuses at once and the request stays (`approval_required`).
- **Only the GUI approves.** MCP and the command line list pending requests (`codebase_map_status`, `daodan egress`) and
  never answer: the model reads the analysed project, and an MCP client that is an agent can answer an elicitation by
  itself.
- A step that succeeds despite a refused host keeps its result and the request stays visible. A request shows the
  resolved address and flags an address in the user's network.

## Alternatives considered

- Opening the hosts the project declares, as a CI does: withdrawn.
- Refusing at once and re-running the step after a yes: kept only where nobody can answer (MCP, command line), where
  the request waits for the App and a new analysis.
- Execution without network: replaced; every phase runs behind the same proxy.
- A time limit after which the run goes on without the answer: rejected; the run stops for the person.
- Approving from MCP or the command line: rejected, since an agent can approve its own request.

## Consequences

- Gaps: `approval_required`, `host_denied`, `proxy_connections_full`. The plan shows the waiting action as
  `awaiting_approval`; the pre-map turns stale only when an answer changes (`premap.egress_state`).
- The channel between proxy and host is the engine's command line: requests from the proxy log, answers copied into the
  proxy container (`egress_proxy.write_answer_tar`).
- From MCP or the command line, a project with undecided hosts stays incomplete until a person answers in the App.
- Open gaps: the wait has no upper bound, image pulls leave outside the proxy, and session answers are plain files of
  the user.
- The code does not look host names up on the host, so as not to open a DNS channel (`egress.requests`, `resolve_dns`
  off and set by no caller): only a literal address shows an address, and only it or a `localhost` name can carry the
  user's-network flag.

## Evidence

- `benchmarks/egress/` probe rows for approval and execution (removed from the tree on 30 November 2026; in git
  history, `git log -- benchmarks/egress`)
- [Container isolation and egress firewall](../architecture/services/container-and-egress.md)
- [`tests/test_codebase_map_egress.py`](../../tests/test_codebase_map_egress.py),
  [`tests/test_codebase_map_container.py`](../../tests/test_codebase_map_container.py)

## Related

- [Allow every public host for one analysis only by an explicit command-line flag](2026-12-12-allow-every-public-host-for-one-analysis-only-by-an-explicit-command-line-flag.md) (partially supersedes this decision)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Use Daodan's own zero-dependency egress proxy](2026-11-27-use-daodans-own-zero-dependency-egress-proxy.md)
- [Keep network answers in the project's `.daodan`, applied only from their author](2026-11-28-keep-network-answers-in-the-project-file-trusted-only-from-their-author.md)
- [Open only package registries and toolchain hosts without asking](2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)
- [Compute the plan on each call and share it across the App, MCP and the CLI](2026-11-25-compute-the-plan-on-each-call-and-share-it-across-surfaces.md)
