# Allow every public host for one analysis only by an explicit command-line flag

- **Status:** Accepted
- **Date:** 2026-12-12

## Context

[Approve every other host only in the App, holding the connection like a PC firewall](2026-11-28-approve-other-hosts-only-in-the-app-holding-the-connection.md)
says that only the GUI approves and that the command line never answers. A corpus or a benchmark run has no person to
answer, and the test rule asks that each request for a public host be answered «allow once» for that analysis and
recorded, without adding a host to a pre-approved list. The code met this through an undeclared way in:
`egress.analysis(project, on_request=...)` took an in-process callable that answered each request in the person's
place. No surface named it, no record said who had answered, and nothing bound what the callable could answer.

## Decision

- **One flag, on the command line only:** `--dangerously-allow-all-hosts`, on the two commands that start an analysis
  (`daodan snapshot write`, `daodan resolve_edges MANIFEST --pass`). It supersedes, for this flag alone, the point
  «Only the GUI approves … the command line never answers» of the older ADR. Without the flag nothing changes: only
  the person in the App approves.
- **What it does:** each request of that analysis is answered at once in the person's place (`egress.collect`, through
  `egress.respond`, the path of the person's answer): «once» for a public host, «no» for an address of the user's own
  network. The proxy holds the connection for the answer as it does in the App (`egress.answerable`).
- **One analysis:** the answers are the analysis's (`SESSION_FILE`) and end with it (`egress.end`). Nothing is written
  to the project's lists in `.daodan`, to the canonical hosts or to a benchmark's list; the next analysis asks again.
- **Non-public addresses stay refused:** a literal private, loopback, link-local or cloud-metadata address and a
  `localhost` name are answered «no» (`host_denied`). A name the flag allowed is resolved by the proxy, which connects
  to a publicly routable address or to none (`egress_proxy.connect_public`, `is_public_ip`), at port 443 only (an apt
  archive at 80); a host the project blocked stays blocked.
- **Recorded with its author:** each answer the flag gives is kept beside the analysis's answers with `"by": "flag"`
  (`egress.FLAG`, `egress.answered`). The command says one warning line on stderr when the analysis starts; the
  pipeline's journal carries a `warning` event at the start and one at the end with the answers (`pipeline._flagged`,
  `allow_all_hosts` and `answers` in its data).
- **How it travels:** the flag sets `allow_all_hosts` on `pipeline.run`, which enters
  `egress.analysis(project, allow_all_hosts=True)`, the one internal entry. The detached pass and each analyzer stage
  receive the flag in their own command line (`engine_pass.engine_command`, `engine_pass._launch`); a stage takes it
  only from the pass that started it (`resolve_edges._arguments`). A caller that is no command line and measures a
  corpus (`benchmarks/module-runtime/modal_corpus.py`) calls the same entry.
- **Never from the App, MCP or the environment:** no App setting, no MCP tool argument and no environment variable
  sets it, so an assistant that drives Daodan through MCP cannot turn it on.
- **Removed:** the `on_request` parameter of `egress.analysis` and the callable it registered.

## Alternatives considered

- Keeping the in-process callable: rejected; a capability that answers for the person must be declared, bounded and
  recorded.
- Adding the hosts a corpus needs to the canonical list or to a benchmark's list: rejected; a list approves a host for
  every project and every later analysis.
- An environment variable or an App setting: rejected; an agent can set either without the person seeing a command.
- An MCP tool argument: rejected, for the reason of the older ADR: an agent can approve its own request.
- Allowing non-public addresses with the flag too: rejected; the user's network and a cloud's metadata service hold
  what no corpus needs.

## Consequences

- The risk is plain: the proxy is what stops analysed code from sending data out. With the flag a malicious install
  script, build script or test reaches any public host and can send it whatever the container holds. The flag is for
  corpora and benchmarks of known projects, not for a repository that is not trusted.
- The container's other limits hold: project code still runs only in Daodan's container, behind the proxy, without
  the host's files or secrets beyond what the run is given.
- The older ADR's rule stands everywhere else: MCP and the command line without the flag list requests and never
  answer.
- Open gaps: the answers the flag gave end with the analysis, so after it only the journal's event and the benchmark's
  own result (`network_decisions`) keep them; the App shows the journal's warning as any other event and has no view of
  its own for them. An analysis killed before its end leaves its answers until the next analysis of the project ends,
  as a person's «once» does.

## Evidence

- [`daodan/core/egress.py`](../../daodan/core/egress.py) (`analysis`, `allowing_all`, `collect`, `respond`,
  `answered`, `answerable`); [`daodan/core/pipeline/__init__.py`](../../daodan/core/pipeline/__init__.py) (`run`,
  `_flagged`); [`daodan/core/resolve_edges.py`](../../daodan/core/resolve_edges.py) (`_arguments`, `_stage`);
  [`daodan/core/engine_pass.py`](../../daodan/core/engine_pass.py) (`ALLOW_ALL_HOSTS`, `engine_command`, `_launch`);
  [`daodan/core/snapshot.py`](../../daodan/core/snapshot.py) (`cmd_write`)
- [`tests/test_codebase_map_egress.py`](../../tests/test_codebase_map_egress.py),
  [`tests/test_codebase_map_resolve_edges.py`](../../tests/test_codebase_map_resolve_edges.py),
  [`tests/test_codebase_map_pipeline.py`](../../tests/test_codebase_map_pipeline.py)
- [Container isolation and egress firewall](../architecture/services/container-and-egress.md)

## Related

- [Approve every other host only in the App, holding the connection like a PC firewall](2026-11-28-approve-other-hosts-only-in-the-app-holding-the-connection.md) (partially superseded by this decision)
- [Use Daodan's own zero-dependency egress proxy](2026-11-27-use-daodans-own-zero-dependency-egress-proxy.md)
- [Open only package registries and toolchain hosts without asking](2026-11-27-open-only-package-registries-and-toolchain-hosts-without-asking.md)
- [Keep network answers in the project's `.daodan`, applied only from their author](2026-11-28-keep-network-answers-in-the-project-file-trusted-only-from-their-author.md)
- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
