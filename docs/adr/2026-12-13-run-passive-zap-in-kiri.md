# Run passive ZAP in Kiri inside the analysis VM

- **Status:** Proposed
- **Date:** 2026-12-13

## Context

Reviewers need evidence about the headers, cookies and errors that reached the browser. The exploration
already visits the application under Daodan's network policy. A second client could repeat actions
or observe different responses. Recorded exchanges can carry credentials and private data.

## Decision

Use a dedicated Kiri container for ZAP inside the Linux analysis VM. The pinned official Bare
image contains its own Java runtime. Require explicit permission for passive analysis during an
authorised Chromium exploration. Keep it off by default.

Qualify the live proxy first. Chromium uses a private HAProxy service. It sends requests for the
application's exact HTTP origin to ZAP and other destinations, including CONNECT, to Daodan's
existing egress proxy. This avoids creating or transferring HAR files. Never intercept TLS, replay
requests, crawl or scan actively. Only masked evidence may leave the VM.

**Amendment (owner's decision, 2026-12-13).** Besides the origin and egress, the router opens private
links to the run's other local services: only those Kiri reports ready in this run, at the ports
Kiri checked accepted a connection, under the names the pod gives them
(`daodan/core/dynamic/passive_route.py`). A redirect, a page, an open port or an earlier run grants
no link. A service ready by its health check alone, with no checked port, gets none and is a limit.
Every other destination still goes to egress.

**Amendment (owner's decision, 2026-12-13): every app.** «Deve guardare qualsiasi app»: the passive path
covers every web app the exploration visits, apps started as a process (`npm run dev` and the like) as well
as image apps. The browser still shares no container, volume or network namespace with project code. A
process app keeps the server-side function recording it has today; the design that keeps both is open and
the process app keeps its gap until it is measured in Kiri.

The engine holds the layout (`daodan/core/dynamic/zap.py`): the HAProxy configurations and ZAP's key are
files copied into each container before it starts, never text a shell reads, and each name in them is a
checked host of letters, digits, `-`, `.` and `_`. For an image app the launcher runs the visit after the
execution, while the pod still runs (`daodan/core/dynamic/passive_run.py`): the browser gets a phase of its own
behind the router, with no volume, and the reader's verdict reaches the record only through `passive.checked`.

**Process apps (2026-12-13, carrying out the owner's "every app").** A process app is started once more after the
execution, by the execution's own script with `DAODAN_SERVE=<n>`, in a project phase that joins the pod
(`container.run_once`'s `project`, the execution's image, copy, volumes, user and environment; `in_pod` makes a pod
for a run without services). Its driver (`app.cjs` serve mode) checks the port belongs to the app's group, prints
`DAODAN-READY <port> <marks>` and answers, for each press, the server sites its recorder wrote. Two things differ from
an image app: the origin's port is the driver's ownership-checked port, re-checked by Daodan's probe and
`zap.available`, instead of a port Kiri checked (Daodan refuses a ready line that names a port Kiri checked for a
service); and the router has one more path into the pod, a raw TCP listener on `127.0.0.1:8092` that reaches the mark
port through `/to-gate/marks`, apart from the browser's HTTP frontend, so no page reaches it. The mark channel carries
only press marks and capped interval sites, which the app's own recorder already controlled. The design was chosen
among three independent proposals (scores 34, 33 and 30 of 50 on isolation, recording, reuse, testability and
failing closed). The served phase is pinned to the run's CPUs as the execution is, and brings back the app's record,
its driver's log and its build's log; its build line replaces the execution's in `execute.log`, so a second build that
fails says why. It ends on the browser's STOP; otherwise Daodan kills its container (named by Daodan) after a grace of
60 seconds, at once when the app never got ready, and an interruption waits at most 10 seconds. An app whose family has
no recorder (Go, JVM, PHP, Bun) is asked for no mark (`DAODAN_RECORDER=0`), so it keeps its parallel presses and gets
no false `call_tree_not_recorded`. The ready line shares the phase's output with the project's own commands, which
run as the same user, so a project can write one. Daodan passes over a line that names a port other than the declared
one, a port Kiri checked for a service, or a mark port where no driver answers `PORT` with that app port (asked from
the pod, `zap_reader.serves`, at most five checks per app, each counted in the wait), and waits for the app's own; the measured fault (a line naming the service's port) first
reached ZAP with the service as the origin, because a CI service's row carries no checked port. Residual limit: a
project that runs a listener speaking the driver's protocol can still pass the check, since no secret can be kept
from code of the same user in the same container; the origin is probed again and the kill ends any wait. When the
run's pod does not start, each passive app gets `passive_scan_not_started` with that cause.

The [proposal](../specs/proposed/zap-passive-scan.md) separates the app, browser and scanner
networks. The app keeps its normal egress policy. The browser and scanner share no loopback
with it or with each other. In the benchmark, three HAProxy instances use private Unix sockets
for the three allowed links. Only the trusted relays mount them. If isolation is unavailable,
preserve ordinary exploration and report the gap. No host execution or automatic second attempt.

## Alternatives considered

- Browser settings alone. All twenty trials failed to separate the two destinations. A separate
  router in Kiri passed the original three-page case.
- Single shared pod. Routing worked, but the synthetic app could open both the router and ZAP
  ports. Requiring a key for the API leaves these connections possible.
- Offline ZAP in Kiri. Reading a private, read-only HAR volume after Chromium exits also worked.
  It keeps the browser path unchanged and separates the scanner from the running app. It requires
  temporary storage for raw data. In the extended case it recorded one cache hit as an
  additional exchange. Keep it as a benchmark comparison only.
- Direct guest execution. The Cross Platform ZIP passed the offline test but requires a separate JVM
  and private file transfer in the VM. Core lacks the HAR importer.

## Consequences

The isolated path adds two relays to the router and runs the JVM alongside the browser. Check resource use,
exploration parity, isolation and cleanup before enabling it. An alert is a review lead about a
response seen locally. It cannot establish the deployed TLS policy or cover an unvisited route.

The [extended trials](../../benchmarks/zap-proxy/README.md#extended-results) block adoption.
The isolated proxy changed two local redirects to refusals. The driver's separate script client
also lost source attribution. A benchmark client preserved attribution on the tested fixtures
when combined with shared pending reads. A [separate trial](../../benchmarks/zap-proxy/README.md#local-redirect-results)
preserved both redirects using two fixed private links to declared app services.
The [recovery series](../../benchmarks/zap-proxy/README.md#recovery-results) checked
per-run permissions and service readiness on Bun and Vite. Before the pilot, verify
cleanup of any failed route. After it starts, keep observations and report a gap on
loss of coverage. An [earlier Vite trial](../../benchmarks/zap-proxy/results/resilient-vite-initial.json)
kept the exploration when queue confirmation timed out. The slow run and permissions
from actual project approvals remain open.
Keep ordinary exploration available with ZAP off.

The [driver and recovery trials](../../benchmarks/zap-proxy/README.md#driver-coverage-and-recovery-results)
confirmed source attribution on both fixtures and retained the visit when the queue timed
out under load. Kiri also reclaimed stale resources on a restored filesystem despite PID
reuse. The [worker trials](../../benchmarks/zap-proxy/README.md#browser-and-restart-results)
identified the missing worker update in Chromium's network log. Both isolated
visits had zero published Kiri ports and zero Modal tunnels. A [separate visit](../../benchmarks/zap-proxy/README.md#interrupting-an-active-visit)
verified recovery after VM termination with an unfinished response and no scanner.

When a visit has the passive option, stop automatic network retries at the
start of execution. A late approval would replay every action in the shared
command. The engine can independently establish when it entered execution,
even if the browser did not write a report.

Limit that group's copies to individually named driver results and logs.
In the [output trials](../../benchmarks/zap-proxy/README.md#kiri-output-isolation-before-measurement)
both applications could add files to the exported directory. Reject an
unexpected archive before extraction. Checking the name alone leaves the
contents under the application's control, so private data still needs a
separate storage boundary inside the VM.

Keep the application's log in the VM for that group and drop the app's
output from the record of a ready start. In the [log trial](../../benchmarks/zap-proxy/README.md#errors-and-logs-before-measurement)
both applications printed the query a press sent, and a failed navigation
put it in Playwright's error. The driver now writes each query it sent as
`?[query]` before the files leave. This mask covers the query as sent: a
decoded copy, a body or a cookie needs the separate boundary above.

Require process ownership during HTTP readiness checks. In the [local control](../../benchmarks/zap-proxy/README.md#ownership-of-the-ready-address-before-measurement)
two commands could nominate a different service by printing its address. An app
that passes readiness acquires no permission for other services.

Constrain the driver's own script and source map reads to the app origin.
Playwright's request client automatically followed a redirect to a second
service in the [controlled test](../../benchmarks/zap-proxy/README.md#auxiliary-script-reads-before-measurement).
Disable automatic redirects for those reads. A same-origin redirect can now
cost a source location. The application's own navigation stays unchanged.

Reduce structured HTTP addresses before writing the browser report. Removing the
query only from the login summary left it in the page and control records.
Keep live capture disabled. The ordinary launcher still shares a network with the
app and the diagnostic log is restricted to synthetic inputs. Saved observations
can be read independently of permission to launch a new exploration.

## Evidence

- [Shared loopback control and isolated networks](../../benchmarks/zap-proxy/README.md#kiri-isolation-results)
- [Kiri with Chromium, real egress, live ZAP and offline ZAP](../../benchmarks/zap-proxy/README.md#kiri-comparison-results)
- [Chromium settings alone](../../benchmarks/zap-proxy/README.md#routing)
- [Offline HAR import](../../benchmarks/zap-proxy/README.md#offline-har-import)

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Use only Daodan's own pinned Kiri as the container engine](2026-12-07-use-only-daodans-own-kiri-as-the-container-engine.md)
- [Run project commands for observation only when the person asks](2026-12-13-run-project-commands-for-observation-only-when-the-person-asks.md)
