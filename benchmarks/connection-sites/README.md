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
