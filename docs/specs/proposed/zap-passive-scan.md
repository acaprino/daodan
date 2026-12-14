# Passive analysis of the exploration with ZAP in Kiri

## Current behaviour

[Step 7, `run_and_observe`](../../architecture/steps/07-run-and-observe.md), runs the application and its
browser in Daodan's container. `daodan/core/dynamic/explore.cjs` opens a fresh Chromium context per visit
(`browserPilot`). It records the method and a reduced address for each fetch or XHR.
The browser uses the full address in memory. Structured HTTP addresses in the driver report
exclude user information, queries and fragments. The login wall reads
`WWW-Authenticate` on a 401. Daodan does not record an HTTP Archive (HAR) or run ZAP.

The script reader shares pending reads within one exploration. It restricts its
own requests to the app's origin and refuses redirects and embedded credentials.
An HTTP script cannot nominate a local file as its source map. The command store can bind
an explicit request to an approved start. The ordinary launcher records a gap when asked
because it cannot establish the isolation below. The App and MCP offer no switch to turn it on.
They can display reduced evidence from a saved analysis. A project file grants no permission.
Each new dynamic step removes prior passive results and gaps from the working
observations before planning, including when execution is skipped. This leaves
the historical project revisions intact.
On reopening a project the technical record list and the map validate the
[reduced reports](../project-file.md#technical_records) and the pointers that cite them again. The map drops
citations to an invalid report and signals incomplete coverage. This check
cannot establish the authenticity of a file received from another person.

For verified web commands, the driver checks that the started process group owns
the selected listener before probing it. A port in a log cannot authorise a
neighbouring service. This check covers startup only. Image starts and service
authorisations for the visit still require a separate isolation decision.

The engine prevents automatic re-execution after a late network approval for
an explicitly requested web visit with the passive option. It uses entry into
the shared execution phase as the conservative boundary. An interrupted pilot
may leave no trusted signal of which actions it took. Preparation remains
eligible for the ordinary retry.

The engine checks the driver record and the exploration report against a JSON
Schema before use. The application can write into the same output directory.
A wrong type, deep nesting or a field only the engine adds counts as no result.
The planned gap survives. It also survives a run whose later copy Kiri refused,
which keeps none of that run's pages, and a requested start the plan could not
launch, such as a deferred surface.

For that same execution group, Kiri receives a separate copy request for each
planned [driver result or log](../module-preparation-and-start.md#5-what-the-run-reports).
Daodan never requests the entire output folder for this group. A missing file
can leave a partial result. A directory, another name or an extra archive
member fails the copy before extraction. A permitted name gives no guarantee
about the file's contents. The application's own log is not among those names,
and the app record keeps the application's output only for a failed start.
Inside the VM the driver writes every query its browser sent as `?[query]` in
the exploration's free text, its failures and the log. Paths, labels, bodies,
cookies and a query the application prints in another form still require review.
Each browser visit also writes its exchanges with the app's origin by network,
cache, service worker and failure, its requests to another origin, and the
report counts visits opened and closed. These counts are not yet compared with
ZAP history.
A coverage review gives each alert bound to a handler only to the discovery
job whose files hold that handler, from the map run's current links, and names
in its gaps an incomplete scan, alerts without a single handler and alerts
withheld because the links are stale or the handler changed.

## Proposal

**Run ZAP as a passive HTTP proxy in its own Kiri container inside the Linux analysis VM.**
The [proposed decision](../../adr/2026-12-13-run-passive-zap-in-kiri.md) keeps the browser, router,
application and scanner in Kiri. Java comes with ZAP's official Bare image. The live path uses no
HAR, guest Java installation, host service or additional certificate.

```text
Chromium → HAProxy ┬→ exact application HTTP origin → ZAP → application
                   └→ all other requests and CONNECT → Daodan egress
```

### When to start

- Passive analysis is off by default. It requires both an authorised web exploration and the person's
  explicit choice to enable ZAP for that project. Use the existing command choices in the App and MCP.
  A review cannot enable it or start an application on its own.
- When off or when the step is skipped, do no ZAP preparation, routing or analysis and emit no ZAP gap.
  Tests, builds and service starts alone never trigger it. Electron and Tauri are outside this proposal.
- Before changing Chromium's route, verify the VM boundary, the application's ready HTTP origin,
  isolated services and tools pinned by digest. Keep the ordinary registry approval flow.
  If the app requires HTTPS, the VM is absent or isolation fails, proceed with ordinary exploration.
  Native namespaces alone do not satisfy the VM requirement.

### Routing and isolation

1. Keep all project code inside Kiri. Separate the browser and trusted services from the
   application's processes, files and writable volumes. Only the trusted reader may control ZAP.
   The project must have no direct access to the browser's router, ZAP, its configuration,
   API, key or session. Preserve the application's ordinary access to Daodan's egress proxy.
   Place the application, browser and scanner in three separate network namespaces.
   A shared pod lets the app connect directly to the scanner even when the API requires a key.
2. Derive the exact origin from the ready application's URL using the URL parser. Match scheme,
   host and effective port on each request, including redirects. Require the absolute request
   target and Host to agree. Exclude different loopback names and ports from ZAP. Reject ambiguous targets.
   The fixed port and host in the benchmark are fixture data.
3. Keep Daodan's [egress policy](../../architecture/services/container-and-egress.md) for all
   other destinations. Pass CONNECT to egress without TLS interception. No direct external route,
   DNS exception, extra trust root or automatic proxy bypass. Keep the same seeds, controls,
   workers and limits. Verify equivalent responses, actions and observed functions. A redirect
   outside the application origin can stay out of ZAP and still change what the browser sees.
   Treat that change as a failure even when in-scope history is complete.
   The private relay experiment allows only exact local destinations already authorised for
   this run and matched to its Kiri pod, service, image and declared port. Recheck readiness
   just before the first visit. A redirect, an open port or an earlier run grants no access.
   If the ordinary behaviour cannot be preserved, leave the original exploration route intact.
4. Run ZAP in silent mode, unprivileged, with a fresh session per app, a per-run API key and
   connectivity limited to the intended application and trusted services. Publish no ports.
   Exclude engine sockets, project mounts and host shares. Keep the API client in Kiri. No replay,
   crawling, endpoint import or active scan.

### Completion

- Count actual in-scope network exchanges in Chromium. Compare method, URL, response status
  and multiplicity with ZAP history, excluding temporary parent nodes. Account for redirects,
  concurrent visits and cache hits. Include worker network requests and exclude replies
  generated locally. A page-level listener alone missed two of three exchanges in the
  [worker control](../../../benchmarks/zap-proxy/results/exercise-worker.json).
  Treat an unexpected origin as an isolation failure and
  discard that session. Never export its contents.
- Track the exploration driver's separate reads of scripts and source maps. Preserve the
  original attribution for each action. If an auxiliary read reaches ZAP, account for it
  separately from browser traffic. Never fetch extra copies for the sake of the scan.
- Verify passive scanning is enabled. After the last response, wait for the passive queue to
  drain and read the origin's alerts. Require two consecutive empty readings. A temporary
  failure may retry the private queue status read within the original time limit. Reset
  the consecutive count on error and retain the last known queue size on timeout.
  An empty queue alone cannot establish completeness.
- Bound CPU, memory, storage and time within the analysis budget. On every exit, including
  timeout and cancellation, stop the scanner and relays and remove the session, key, logs and temporary
  data. Recover abandoned runs without touching a concurrent analysis. Raw traffic must never
  enter `container.fetch`, ordinary outputs, snapshots, host logs or caches.

### What Daodan keeps

Use the existing [project file](../project-file.md). Keep a single `technical_records` payload of kind
`zap` per application with the version and reported alerts. Preserve rule reference, name, risk,
confidence, method, sanitised URL, parameter name, safe evidence and CWE. Apply the run's masking
before export. Drop credentials, cookie values, query values, bodies and any evidence fragment that
cannot be made safe. Keep all release rules until measurements on several projects justify a filter.

- Link each alert to its unambiguous entry point by method and route or page. Use `artifact` evidence
  with `record_version` and a locator in that record. Unmatched or ambiguous alerts stay in the record.
- Show counts by risk beside the App's exploration counts. Show the alert name, risk and safe URL under
  the node's «Evidenze». Return the same evidence and gaps through the existing MCP tools.
- Give the handler's reviewer the alert as `tool-reported`. A reviewer still needs the context that
  exposes data or permits an action. No alert establishes exploitability or clears an unvisited page.
  A local response cannot establish the deployed CDN or TLS policy.

### Failures

Keep the exploration result separate from the coverage verdict. Record a bounded, sanitised
cause for the application. Use the first pilot invocation as the boundary for recovery.

- Before it, release the optional services using their own Kiri receipt and verify cleanup.
  If that succeeds, run the ordinary pilot once. If cleanup is uncertain, stop, retain the
  receipt for Kiri's recovery and report the cause. Cancellation always stops the run.
- During a visit, retain completed observations and report an interruption. Never restart
  the pilot, switch to HAR or resend a request to complete the scan.
- After a visit, keep its result even if the scanner or reader has disappeared. Only an
  exact, positive history with a drained queue can qualify for complete coverage. A fresh
  authorised run gets new resources and does not inherit the previous run's verdict.

| Gap | Cause |
| --- | --- |
| `passive_scan_not_piloted` | Unsupported pilot |
| `passive_scan_not_started` | Unsupported origin, missing VM, unavailable verified images or failed routing or isolation check |
| `passive_scan_not_finished` | Lost route, incomplete or out-of-scope history, exhausted budget or queue timeout. Include remaining messages when known |
| `alert_without_entry` | Count of alerts with no unique entry point |

A failed or partial scan cannot be reused as a successful scan. A new scan requires an authorised
exploration. An earlier exploration without ZAP cannot supply the missing evidence.

## Evidence and implementation plan

In the [isolation test](../../../benchmarks/zap-proxy/README.md#kiri-isolation-results) the browser
and ZAP each have only loopback up. Three instances of the same HAProxy image connect the three
namespaces through Unix sockets. Only the relays mount the socket volumes. The app can reach
neither the router nor ZAP directly on the tested ports.

The [comparison](../../../benchmarks/zap-proxy/README.md#kiri-comparison-results) covers three
synthetic HTTP pages and two denied requests. Both live routes and offline ZAP produced the same ten
URL/rule pairs. The offline run imported a private read-only HAR with `sendRequests=false`.
It remains a benchmark alternative. The [500 control](../../../benchmarks/zap-proxy/results/controls.json)
also triggered on a response without a traceback.

The [extended trials](../../../benchmarks/zap-proxy/README.md#extended-results) found twelve
matching in-scope exchanges and two local redirects that changed from 200 to 403. The offline
alternative preserved both redirects and recorded a thirteenth entry for a cache hit.

A [separate router experiment](../../../benchmarks/zap-proxy/README.md#local-redirect-results)
preserved both 200 responses with private links to two exact local destinations declared
by the fixture. The undeclared combination stayed blocked and ZAP saw just the original
twelve exchanges. The owner adopted these links on 2026-12-13 ([ADR](../../adr/2026-12-13-run-passive-zap-in-kiri.md)).
`passive_route.admitted` identifies the authorised services from the run's own service specs and
Kiri's rows (ready, with the ports Kiri checked), independently of page content or redirects.
A loopback address alone grants nothing. In the launcher an image app's visit runs after the execution
(`passive_run`, through `container.run_once`'s `after_execute`), one browser phase behind ZAP's router or, if the
route cannot be laid, the same phase on the pod's network with `passive_scan_not_started`. A process app is served
once more in the pod by the execution's own script (`DAODAN_SERVE`) and answers each press's server sites over
Daodan's mark channel (router `127.0.0.1:8092`, raw TCP, out of every page's reach), so its server recording stays.

The [recovery series](../../../benchmarks/zap-proxy/README.md#recovery-results) used
run-specific port approvals on two fixtures. Both detected a secondary service that
stopped after Kiri reported readiness. Losing ZAP before the visit left the ordinary
pilot usable. Losing it afterwards preserved the visit with incomplete coverage.
All fourteen runs launched one browser each. In a separate [earlier Vite trial](../../../benchmarks/zap-proxy/results/resilient-vite-initial.json)
the healthy control missed the queue deadline. Coverage remained incomplete despite
a successful visit. The fixture controller still supplies the permissions and fixes
the main origin.

The isolated driver lost seven source locations on the Vite fixture. Reusing the scripts in memory
recovered all seven in the benchmark. An external map required a separate client. On two
fixed resource URLs the [Node client](../../../benchmarks/zap-proxy/results/exercise-maps-node.json)
preserved both locations and all ten exchanges. [Sharing pending reads on both sides](../../../benchmarks/zap-proxy/results/exercise-vite-shared.json)
also preserved all seven Vite locations and all 38 exchanges across four pairs.

The [driver comparison](../../../benchmarks/zap-proxy/README.md#driver-coverage-and-recovery-results)
repeated the matched pairs with shared reads in the product driver. The isolated client remains
in the benchmark. In the [worker trials](../../../benchmarks/zap-proxy/README.md#browser-and-restart-results)
Chromium's network log identified a second worker script request missing from Playwright's
events. The fixed fixtures accounted for 13/13 and 12/12 exchanges. The log stays in
private memory and is deleted in the benchmark. Its default redaction is insufficient
for project traffic. Both isolated trials exposed zero container ports and zero Modal
tunnels during the visit. The ordinary launcher still shares the application's network.

The [interrupted visit](../../../benchmarks/zap-proxy/README.md#interrupting-an-active-visit)
tested recovery across two Linux VMs with Chromium waiting for a synthetic response
and no scanner running. A separate [output test](../../../benchmarks/zap-proxy/README.md#interrupted-output)
verified that an interrupted pilot retains the planned gap without inheriting prior
observations. The [implementation plan](../../plans/zap-passive-scan.md) keeps live
capture disabled pending isolation, service authorisation and private accounting in
the ordinary launcher.
