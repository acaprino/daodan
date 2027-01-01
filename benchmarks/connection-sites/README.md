# Which connection retains its caller?

**Example.** Checkout fetches a public resource during build and again after startup.
The gateway sees the same host twice. To name checkout the runtime must independently
give the requested host and the line where checkout called the client.

## Decision before execution · 1 January 2027

Run each runtime in a separate disposable Kiri project on Windows Actions. Use the
pinned preparation image and Daodan's Node distribution. Use the normal transparent
gateway. Answer once per analysis for public hosts, record the decisions, and keep
certificate verification on. A fresh process makes one request per case, sequentially,
to the same public host on 443. Close the connection before the next case.

* Direct HTTPS, a scheduled callback, a higher-level HTTP library and asynchronous
  TLS. Freeze the project file and expected line for each before running. A frame
  in the probe, runtime or library never counts. Compare the nearest project frame
  at event time. No joining a hostname from one event to the stack of another.
* Python [audit events](https://docs.python.org/3.12/library/audit_events.html)
  via `sys.addaudithook`: `socket.getaddrinfo`, `socket.connect`, `http.client.connect`.
  Node [diagnostics channels](https://nodejs.org/docs/latest-v24.x/api/diagnostics_channel.html):
  `net.client.socket`, `http.client.request.created`, `http.client.request.start`
  and [Undici](https://github.com/nodejs/undici/blob/main/docs/docs/api/DiagnosticsChannel.md)
  `undici:request:create`. Classify addresses as requested, gateway IP, absent or other.
* Require a successful exchange and one established gateway contact per case as
  controls. A failed control leaves the case unmeasured. Retry only the affected
  case on the same revision for runner trouble. Report counts for host, frame
  and their intersection. Enable a recorder only with the exact requested host,
  port and project line together for **4/4**, no conflicting project attribution,
  and a runtime-wide rule. Otherwise retain proxy evidence with an origin gap.
* Independently replay the same destination in install, build, test, start and
  exploration after phase attribution lands. Expect five separate rows. An
  ambiguous boundary must leave the phase unknown. Never correlate by order alone.

```sh
gh workflow run windows-containers.yml --ref <branch> -f 'tests=benchmarks/connection-sites/probe.py'
```

The pytest selectors accept one runtime and case. Only the runtime version, event
name, address category, public port, project frame and safe transport summary
leave the probe. No model or package install from a project is involved.

## Runtime results · 1 January 2027

[Decision at `f6877e28e`](https://github.com/acaprino/daodan/commit/f6877e28e) ·
[Windows and Kiri 0.3.2 at `827f6027e`](https://github.com/acaprino/daodan/actions/runs/53137893677) ·
[Eight original rows](events.jsonl). Each event array gives name, address category, port and
first project line. Counts below are cases with at least one such event. All eight exchanges
succeeded. Each opened one upstream transport to the already allowed registry.npmjs.org:443.
No interactive answers were needed. The standalone probe has no phase markers.

| Executed runtime | Requested host and port | Expected frame | Both in one event | Conflicts | Enable |
|---|---:|---:|---:|---:|---|
| Python 3.12.3 | 4/4 | 4/4 | 3/4 | 0 | No |
| Node 24.22.3 | 3/4 | 4/4 | 3/4 | 0 | No |

**Example.** Checkout opens asynchronous TLS on Python line 46. The name lookup has
the requested host but no project frame. The connect event has line 46 and the gateway
address. The result gives no source site.

Direct HTTPS, callback and library cases meet the joint condition on both runtimes.
Python's `http.client.connect` retains lines 13, 20 and 44. Node's
`http.client.request.created` retains 13 and 17 and Undici's `undici:request:create`
retains 21. Asynchronous TLS on Node yields only `net.client.socket` with line 24
and neither host nor port. Neither runtime clears the 4/4 rule. Keep the proxy
observation with `contact_origin_unknown`. No version rule or production hook follows.

For a replay use a branch at the desired revision. The first selector runs just the
eight controls. The second isolates one case. The third runs the separate phase control.

```sh
gh workflow run windows-containers.yml --ref <branch> -f 'tests=benchmarks/connection-sites/probe.py::test_event'
gh workflow run windows-containers.yml --ref <branch> -f 'tests=benchmarks/connection-sites/probe.py::test_event[tls-node]'
gh workflow run windows-containers.yml --ref <branch> -f 'tests=benchmarks/connection-sites/probe.py::test_phases'
gh workflow run mercury.yml --ref <branch> -f 'sites=unit'
```

## Phase control · 1 January 2027

[Before implementation](https://github.com/acaprino/daodan/actions/runs/53138270876)
at `96df6c092` two checks lacked the phase reader. The [first unit run](https://github.com/acaprino/daodan/actions/runs/53138516101)
at `faba8bf00` passed 384 tests and 128 subtests. The [first Kiri run](https://github.com/acaprino/daodan/actions/runs/53138513330)
at that revision failed. Its [seven rows](phases-first.jsonl) include three tool downloads
at install and only four transports to the target. There is no evidence for a fifth
transport or a completed visit. The log cannot distinguish reuse from a missed visit.

For the isolated replay require the same five rows for the target in order. Disable
connection pooling explicitly on each server request and require a completed local
visit. Keep every additional destination in the evidence and require it to be an
installation contact. The module driver uses run-specific markers for this replay.

[Isolated Kiri replay](https://github.com/acaprino/daodan/actions/runs/53139037312)
at `7e8b3a675` after merging `9ff0efe9b` passed. The [raw result](phases.jsonl)
records the completed visit, five separate target transports on port 443 in
`install`, `build`, `test`, `start` and `explore`, and three installer transports.
All eight have phases. The one gap is `contact_origin_unknown`. No source site is
inferred from phase or order. The [unit replay](https://github.com/acaprino/daodan/actions/runs/53139040907)
on the same commit passed 388 tests and 128 subtests including overlap, ties, wrong
run, missing time, approval without an established connection and private output.
