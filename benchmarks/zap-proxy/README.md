# ZAP and the exploration

## Status

**[Live capture stays disabled](#browser-and-restart-results).** The
[local redirect trial](#local-redirect-results) passed for two declared destinations.
The [isolated proxy in Kiri](#kiri-isolation-results) kept the scanner private in the synthetic tests.
The original routing rule still changes two local redirects. A benchmark-only client restored
the source locations lost by the isolated driver on the two script fixtures.
The [proposal](../../docs/specs/proposed/zap-passive-scan.md)
requires both network isolation and equivalent exploration. The earlier [browser settings](#routing)
failed all twenty trials without the router.
Keep [Z0](#z0-results) and the [Z1 private transfer](#z1-results) as offline comparisons.

## Question

The [Kiri comparison](#kiri-comparison-results) adds a router to the original experiment and
compares it with offline ZAP in a separate container. The earlier experiments asked these questions.

1. Can Chromium be told to send the application's requests (`localhost`) through ZAP and every other request to
   another proxy, and by which rule?
2. Which of ZAP's four official distributions is the smallest that starts without network and gives the alerts?
3. What are the key names of an alert in the API's JSON, and does the API ask for a key from the same container?
4. Can ZAP analyse only the recorded application exchanges directly in a network-blocked VM after Chromium exits?
5. Can a separate Kiri browser hand the recordings to that guest without using ordinary outputs?

## Component

Daodan reads saved metadata but does not launch ZAP. The probes measure ZAP 2.17.1 and the Chromium version used by
`daodan/core/dynamic/explore.cjs` (`browserPilot`). The original fixture is synthetic. The extended
cases also run the two declared in-tree test applications inside Kiri.

## Method

- **Candidates**, smallest download first:

  | Candidate | What | Download |
  | --- | --- | --- |
  | `core` | `ZAP_2.17.1_Core.zip`, on Java 17 | 105 MiB |
  | `crossplatform` | `ZAP_2.17.1_Crossplatform.zip`, on Java 17 | 290 MiB |
  | `bare` | `ghcr.io/zaproxy/zaproxy:bare`, `sha256:e9421ba9…21bc` | 374 MiB |
  | `stable` | `ghcr.io/zaproxy/zaproxy:stable`, `sha256:d0fa70b1…437c`, linux/amd64 | 1,033 MiB |

- **Reproduction** (13 December 2026, before running). Use Playwright 1.64.1, the version in Daodan's test
  image, Chromium headless shell, 2 CPUs and 4 GiB on Modal. Check both ZIPs against the SHA256 digests in
  [release v2.17.1](https://github.com/zaproxy/zaproxy/releases/tag/v2.17.1). Record the running version.
  The first build of `bare` failed before running a probe. Its Alpine base has no `apt-get`, and Playwright's
  Chromium requires glibc. For this case run its complete root filesystem and its own JVM under `chroot` in a
  network-blocked Modal VM, with the same Debian browser outside that root. Keep the same five rules and limits.
- **Application.** Three pages served by the probe on `localhost:3000`: `/seed` (no `Content-Security-Policy`, a
  session cookie without `HttpOnly`), `/decoy` (the same page with the policy, `nosniff`, `X-Frame-Options` and a cookie
  with `HttpOnly` and `SameSite`), `/error` (a `500` with a Python trace). No project code runs.
- **ZAP.** `zap.sh -daemon -silent -host 127.0.0.1 -port 8090 -config api.key=<key>`, in a Modal sandbox with the
  network blocked. Ready when `/JSON/core/view/version/` answers `200`, within 90 s.
- **Proxy rules.** Each launches Chromium once, opens `/seed` and one page of another host (`http://other.test/x`).
  A listener on port 9999 stands for the egress proxy and keeps what reaches it.

  | Rule | Chromium is launched with |
  | --- | --- |
  | `env` | `http_proxy` and `https_proxy` set to the listener, as the product does today |
  | `plain` | Playwright's `proxy.server` set to ZAP |
  | `loopback` | the same, with `proxy.bypass` `<-loopback>` |
  | `pac` | `--proxy-pac-url` with a script that sends `localhost` to ZAP and the rest to the listener |
  | `pac-loopback` | the same, with `--proxy-bypass-list=<-loopback>` |

- **Alerts.** With the first rule that crosses ZAP the probe opens the three pages, waits up to 60 s for
  `/JSON/pscan/view/recordsToScan/` to reach 0 and reads `/JSON/alert/view/alerts/` with `baseurl`.
- **Measures kept** per candidate: seconds to ready, the answer of the API without a key, per rule the application's
  messages ZAP gained and the lines the listener received, the alert keys, the alerts per page, ZAP's peak resident
  memory, the lines of ZAP's log that name an update or a connection.
- **Cross-checks** (13 December, before running). Count the fixture's requests to rule out navigation errors.
  Check access without the API key for the version, queue and alert views. Compare the API with two
  Automation Framework report jobs (`traditional-json`, `sarif-json`) on the same session, allowing 30 s
  for the plan. Count unique (rule, URL) pairs for this origin and record the keys available. Only an exact
  match can substitute for the API. These checks do not change the decision below.
- **Rerun**, one candidate per run (replace `core` with each of the other three names):

  ```
  modal run benchmarks/zap-proxy/modal_probe.py --candidate core --out benchmarks/zap-proxy/results/core.json
  ```

### Diagnostic repeat (13 December, after the four runs, before repeating)

Repeat the five rules on the smallest passing package. Add two controls for the failed PAC cases. Serve
the same PAC over HTTP on loopback instead of using a data URL and record whether Chromium fetched it.
Try with and without the manual bypass flag. Require both destinations again. Also compare `/error` with
`/generic`, a 500 with no trace. Count only an alert unique to the former as evidence specific to a trace.
Keep this run separate from the selection. It cannot change the original results.

```
modal run benchmarks/zap-proxy/modal_probe.py --candidate core --controls --out benchmarks/zap-proxy/results/controls.json
```

### Registry and container control (13 December, before this separate run)

In a fresh Modal VM call Daodan's `egress.preflight` with the registry of the smaller image. Record the
request, reply `once`, then use `container.beside` to start the pinned `bare` service with the standard
proxy environment. Check that the decision returns to `ask` after the analysis. This is an explicit
preflight in the benchmark. The engine's own image pull does not run through the pod's proxy.

Use the same three synthetic pages in the pod. A Python client uses the ZAP proxy for those pages alone.
Require a version response within 90 s, an empty queue within 60 s and the same two seed alerts.
Read Linux's TCP PassiveOpens counter in the egress proxy's network namespace at the end of the fixture.
Require zero, then one after a single local control connection. Compare the host's listening port 8090,
ZAP home and temporary paths and the fixture directory before, during and after the service.
Use `ss -Hlnt` for TCP only and check it first on a temporary loopback listener. The original all-protocol
query printed a netlink warning, so the repeat with this positive control supplies the host measurements.
This tests the image in Kiri independently of browser routing. It cannot qualify a browser rule.

```
modal run tests/modal_engine_pytest.py --command "python benchmarks/zap-proxy/kiri.py" --fetch benchmarks/zap-proxy/results/kiri.json
```

### Separate question, offline HAR import (13 December, before this run)

Can ZAP analyse Playwright's recorded exchanges after Chromium exits? This leaves the routing decision
below unchanged. Use the same offline sandboxes, first Core and Cross Platform. Capture Playwright's
full HAR for `http://localhost:3000/**` only. Visit the three fixture pages plus a fourth page on
`127.0.0.1` at the same port. Close the context, then the browser. Start ZAP and import the file through
`exim/importHar` with `sendRequests=false`. Keep the server running to count any replay.

Require exactly the three application URLs in the recording and in ZAP's history, no further requests
on the server, the two seed alerts on `/seed` and neither on `/decoy`. Allow 60 s for the passive queue
with two consecutive empty readings one second apart. Compare rule/URL pairs with proof 0.
Only fixed synthetic data is used. The HAR stays in the disposable sandbox. Export test URLs, counts and rule IDs.
The first measurement used `core/view/urls` as history. It includes a site root even when the browser
never visited it. The unfiltered message counter also gave four records for three URLs. ZAP's
[SiteMap](https://github.com/zaproxy/zaproxy/blob/v2.17.1/zap/src/main/java/org/parosproxy/paros/model/SiteMap.java)
creates temporary requests for parent nodes. Check the actual types in the next run. Require exactly one
import (type 15) per fixture URL and only temporary records (type 0) beyond these. Keep the unfiltered
count and check the tree after excluding the origin node. The server must still see zero replays.

```
modal run benchmarks/zap-proxy/modal_probe.py --candidate core --har
modal run benchmarks/zap-proxy/modal_probe.py --candidate crossplatform --har
```

### Direct execution in a VM (13 December, before this repeat)

The original HAR trials used Modal's default runtime. Require `runtime="vm"` and `block_network=True`
for reruns. Keep the same 2 CPUs, 4 GiB, fixture and time limits. Run the official Cross Platform ZIP
directly on Java 17 in the guest. Close Chromium first. The guest has no ZAP service container.
Require the HAR checks above, removal of the raw file by collection time and exactly the same ten
(URL, plugin ID) pairs as [the original HAR test](results/har-crossplatform.json). Retrieve only
the synthetic measurements and terminate the VM even on failure.

```
modal run benchmarks/zap-proxy/modal_probe.py --candidate crossplatform --har --out benchmarks/zap-proxy/results/z0-vm.json
```

### Z0 · HAR acceptance tests (13 December, before the repeat)

Use the [implementation plan](../../docs/plans/zap-passive-scan.md) and the same three synthetic
responses, one VM per ZIP, 2 CPUs and 4 GiB. Keep ZAP 2.17.1 and the two release SHA-256 values in
[`modal_probe.py`](modal_probe.py), OpenJDK 17, Playwright 1.64.1 and Chrome Headless Shell 156.0.8078.4.
Record the running versions. Use the fixed [Cross Platform result](results/har-crossplatform.json)
as the reference for the ten distinct pairs. Do not write a repeat to the reference.

- A positive HAR run requires every direct VM check above, including the exact set of pairs.
  Keep the result on failure. Exit 1 for a failed import or a failed check even when the probe ran to completion.
- Core is the negative control. Expect exit 1 and HTTP 400 with `no_implementor` after the same
  successful capture, with empty history, no alerts, no replay and no raw file left. Check the saved
  response separately. A startup or transport error fails this control.
- In the verdict tests, remove one non-seed pair, introduce one unexpected pair and simulate a replay
  separately. Each must fail. Also test a substitution that leaves the number of pairs unchanged.

Run the Cross Platform command above first. Check that the Core command produced a fresh result
before testing the two saved measurements. The expected exit 1 is specific to the Core control.

```sh
status=0
modal run benchmarks/zap-proxy/modal_probe.py --candidate core --har --out benchmarks/zap-proxy/results/z0-core.json || status=$?
test "$status" -eq 1
modal run tests/modal_pytest.py --args "benchmarks/zap-proxy/test_modal_probe.py -q"
```

### Later comparisons (Z1–Z4, proposed limits set before measurement)

Only the synthetic pages above enter Z0. For the later paired comparison use the two in-tree test
projects under `tests/fixtures/benchmarks/project-model/explore-fixtures/` at Daodan commit
`15dc7a054b85a3e68be7c807acbe98c2d15f93ce`. Their Git tree IDs are
`b64340ae24e7bc783cb177cc42f98c77f07c8e0e` (bun-dev) and
`cf7bb4838c36f95381695eea36671f22e1787820` (vite-react). Keep project code inside Kiri 0.3.2.
Use the package hashes in `container.KIRI_PACKAGES` and the browser hash in `dynamic.app.BROWSER`
at that revision. Record the guest JVM build and image digest, driver revision and resolved dependencies
before the first pair and keep them fixed across runs. Keep ordinary network approvals. These fixtures
do not establish costs on projects outside this sample.

For each project use matched fresh application state, the same seeds, workers and driver limits,
2 CPUs and 4 GiB total per VM. Compare passive analysis off and on once with an empty tool cache and
three times with verified tools already present, alternating order. Disable exploration result reuse.
Time each whole run through cleanup and report tool preparation separately. Report peak VM memory,
peak temporary space including the session and any HAR, counts by rule, and failed or interrupted runs.
Retain only aggregate measurements for the comparison.

Require identical sets of pressed controls and observed functions for every pair, with no new
exploration gaps, missing exchanges, replays or residual data. Require peak VM memory within 4 GiB
without an out-of-memory kill and at most 512 MiB of scanner and recording temporary storage per app.
The median extra time per app across the three warm pairs must be at most 30 s. Allow up to 180 s
extra per app for the cold pair including preparation. A failed or incomplete pair prevents a pass.
These are proposed benchmark thresholds. Platform isolation and the separate WSL 2 proof remain
mandatory before enabling capture on that platform.

### Z1 · Private transfer on Modal (before the run)

Use the Z0 Cross Platform ZIP directly in a Linux VM with 2 CPUs and 4 GiB. Keep the network
available for Kiri bootstrap and approved registry pulls. Run the synthetic service and the actual
Node exploration driver in **separate Kiri containers** in one private pod. Use the official
Playwright 1.64.1 Noble image by digest. Give the driver a recording pilot and the service no
recorder files. Require two concurrent visits in addition to the initial page, three HAR files
and five same-origin responses. Put a synthetic marker in response headers only. Test denial of
access from the service. Put malformed members, links and excess data through the same file checks.

After the recorder exits and before normal output collection, transfer only expected regular files
using an in-guest pipe or anonymous file. Check a 4 MiB limit on this small fixture. Require the marker
in the recordings and no marker or HAR in ordinary outputs or the exported report. Only counts and
fixed diagnostics may leave the guest. The scanner and client must use private loopback with no other
network interface, a private session, a per-run key, no capabilities, and no project or engine socket.
Require five imported exchanges and no external connections or forwarded listener. Check file, port
and traffic observers against positive controls. Exercise cancellation during writing, transfer,
import and queue wait. Check process and file cleanup before VM disposal, including recovery after
an abrupt stop with a second run intact. Any missing check leaves the platform unqualified. A Linux
namespace alone cannot authorise capture. WSL 2 needs its own Windows-side observations.

### Z1 replication and setup findings

The initial preflight stopped when the kernel listed interfaces in addition to loopback. The repeat
checks which interfaces are up, requires only `lo`, checks for an empty main IPv4 routing table and
removes the worker's ability to bring other links up. This measures usable connectivity. The initial
requirement about the total interface count remains unproven.

Run the fixed fixture and the offline checks separately from the repository root.

```
modal run benchmarks/zap-proxy/modal_handoff.py
modal run tests/modal_pytest.py --args "benchmarks/zap-proxy/test_handoff.py benchmarks/zap-proxy/test_modal_probe.py -q"
```

The [launcher](modal_handoff.py) uses the engine test image and verifies the ZAP ZIP and the
`playwright-core` tarball. The [guest controller](handoff.py) pins the Playwright image by digest.
Its bundled Chrome reported 156.0.8078.80 during setup. The benchmark stops on a version mismatch.
Use Daodan's verified [Chrome archive](../../daodan/core/dynamic/app.py) for 156.0.8078.4 with that
image's Node and shared libraries. The application service serves two buttons on the fixed synthetic
origin. The [pilot](visit.cjs) supplies full, embedded HARs to the product's `explore` driver.
The transfer hook runs at the return of `container.attached`, checks that the container has exited
and reads a bounded tar from Kiri into an anonymous guest file. It accepts three fixed names.

The [scanner supervisor](scanner.py) runs Java and the API client as UID 65532, with a 512 MiB
private tmpfs, a 1.5 GiB cgroup memory limit, a 768 MiB Java heap limit, two CPUs and 256 tasks.
The VM can fetch tools. The scanner namespace has only loopback up and no default route.
The output filter accepts IPv4 packets to 127.0.0.1. A separate probe to 127.0.0.2 must increment
the drop counter once. Check subsequent deltas at completion or just before cancellation.

### Z1 partial write control (13 December, before the additional run)

The initial cancellation on a file event can occur after writing finishes. For a stronger control,
limit the Node process to 1024 bytes per file just before closing the first recording context.
Require a 1024-byte prefix of a Playwright HAR that cannot be parsed as complete JSON. Require the
same failed writer exit, container removal and absence of an ordinary HAR export. Keep the successful
five-response run separate. Record the first queue depth before cancelling the queue test.

### Z1 Alpine compatibility (13 December, before the run)

Windows starts Kiri in a dedicated WSL 2 distribution. Its base is the signed-package Alpine
environment described in `container.ALPINE`. The current distribution installs `passt` and Kiri.
It has no preinstalled scanner. Test a separate copy of the pinned x64 base on Modal with the
distribution's package manager, OpenJDK 17, the same verified ZIP, and the same three-context probe.
Record the missing dependencies before installation, the base digest, installed packages and the
JVM version reported by the isolated worker. Keep the original engine root unchanged.

Require all the Z1 transfer, isolation and cleanup checks. The extra packages are confined to
the disposable filesystem in the VM. Never pipe a raw archive through a Windows process. Reject a
Windows engine command before starting capture, and check again at the point of transfer.
Linux mounts, cgroups and the network namespace in this run still use the Modal kernel. This
measurement cannot establish Windows host isolation, WSL forwarding or recovery after a WSL restart.

```
modal run benchmarks/zap-proxy/modal_handoff.py --alpine
modal run tests/modal_pytest.py --args "benchmarks/zap-proxy/test_handoff.py benchmarks/zap-proxy/test_modal_probe.py tests/test_codebase_map_container.py -q -k 'test_handoff or test_modal_probe or beside_a_running_kiri or distribution_gets_pasta or failed_pasta_install or imported_distribution or distribution_registered_in_the_old or no_engine_of_the_user or where_daodan_s_kiri or without_an_engine_the_gap'"
```

### Z1 private staging observation (13 December, before the repeat)

Keep the handoff directory on a separate 12 MiB tmpfs in a private mount namespace. Start an
observer in the original guest mount namespace, under the same UID and with the same absolute path.
Require it to detect a synthetic control file and its contents before mounting. Check again with
three captured HARs present, with one file after interrupted transfer, and after unmounting.
Require the original directory to remain empty at all three checks. Count only those observations.
This tests the guest's ordinary path view. An independent check through Windows is still required.

### Kiri comparison (13 December, before the run)

Test two independent placements of the pinned ZAP Bare image in Kiri 0.3.2. Use the same Modal
VM size, the pinned Node browser from Z1, the three synthetic Z0 URLs and the original ten
URL/rule pairs. Keep Daodan's real egress proxy and its default policy. Apply the usual one-run
registry decisions. Only the reserved name `other.test` is used for denied HTTP and HTTPS controls.
Never forward a port, install a certificate or enable active scanning. No real application is used.

1. **Live proxy.** A separate HAProxy 3.2 Alpine service in the pod selects the upstream per
   request. Require the exact HTTP origin in the absolute target and Host. Route every CONNECT and
   every other request to the normal egress proxy. No HAR. Compare with a direct browser control.
2. **Offline.** Give the browser its own Kiri volume, then remove the browser and give ZAP and its
   trusted reader read-only access. Require a private network with only loopback, no HAR copy
   through the CLI and no Java installation in the VM. Remove the containers and volume on exit.

Check response statuses and egress refusals for ports 80 and 443, one application request per
page, no other origin in ZAP history, an empty passive queue twice and the exact ten pairs.
Check the API with and without a key. Measure browser and scanner time separately where possible.
A match establishes feasibility for this synthetic case only. The original 20 results stay separate.

```sh
modal run benchmarks/zap-proxy/modal_handoff.py --kiri
modal run tests/modal_pytest.py --args "benchmarks/zap-proxy -q"
```

### Kiri isolation (13 December, before the run)

Repeat the three paths above and add an isolated live path in the same disposable Modal VM.
Reuse the pinned images, synthetic pages, limits, HTTP routing rule and real egress policy.
Keep the application on its normal Kiri network. Give the browser and scanner separate network
namespaces with only loopback up. Use HAProxy's Unix sockets on three private Kiri volumes for
router to ZAP, ZAP to the app and router to egress. Give each relay only its two endpoints.
Neither the application nor the browser nor ZAP itself receives a socket volume.

- Use the exact same fixed local TCP checks in the synthetic page service and the browser on
  both live paths. With the shared pod both must see all three listeners. With separate networks
  the app must see only port 3000 and the browser only 8091. Require connection refused for a
  closed port. A timeout, missing measurement or unavailable service fails the comparison.
- From the reader in ZAP's network require the keyed API and the app relay to work, port 8091
  to be closed and only loopback up. Check that the key, session, relay paths, configuration
  and engine socket are absent from the app and browser. Require the observers to see their
  own script. Compare the three live network namespace identities in the VM and retain
  only their distinct count. Require one for the shared control and three for isolation.
- Require the same three responses, two egress refusals, three history entries, ten URL/rule
  pairs and empty queue. Verify removal of the extra volumes, containers and run record,
  no forwarded port and no tunnel. Keep the shared path as a positive control only.

Run `modal run benchmarks/zap-proxy/modal_handoff.py --kiri`. A pass is limited to this fixture.

### Extended checks (13 December, before the run)

Use the isolated network above in a fresh Modal VM per selection. Keep the three original probes
and their ten-pair oracle unchanged. Use only the fixed toy pages and the two in-tree UI fixtures
specified under Later comparisons. No user-supplied target, real credentials or active scan.

- **Routing.** On the synthetic server compare a same-origin redirect, redirects to an alias,
  a different port and the reserved HTTP and HTTPS destinations. Record both normal browser
  behaviour and the routed replies. Require no foreign origin in scanner history. Record
  differences in browser behaviour as gaps even if the scanner stays in scope. Require two
  concurrent contexts to rendezvous, one server request for two cache reads, a duplicate GET
  and a POST on the same path. Compare actual method, URL, status and multiplicity with the
  server. Admit no additional request. Check a permitted registry connection separately through
  normal egress. Never add a host to the allow list.
- **Interruption.** Cancel startup, interrupt the private route during a visit and stop the reader
  during the passive drain wait. Require positive phase markers, no automatic second visit, no
  ordinary export of the test key or marker, no retained service, volume, network or forwarded
  port. Also stop a disposable run owner abruptly and check recovery with a live peer.
- **Exploration.** Use the actual Node `explore` driver and its Chromium pilot on the two tiny
  fixtures. Supply the proxy only to the browser at launch and count the driver's separate
  script reads. Install dependencies inside Kiri once per VM, record the resolved versions and
  lock digest, then use a fresh instance of the same prepared image per run. Compare controls,
  functions, gaps, responses and script read failures. Reject a missing or extra exchange even
  with an empty queue. Keep only counts, timings, fingerprints and fixed failure categories.
- **Cost.** Use the cold pair and three alternating warm pairs per fixture and the limits above.
  Time through teardown and report image preparation separately. Include ZAP and HAProxy pulls
  in the cold increment. Poll guest memory and scanner temporary space during each run. Report
  sample maxima as lower bounds, alongside failures, and distinguish them from enforced limits.
  A missing measurement, changed observation or failed threshold prevents qualification.

### Extended controls after the first pair (13 December, before repeating)

The Vite toy lost all seven source locations when the driver's separate client tried to fetch
scripts on its private loopback. Keep that configuration as a negative control. Try answering
the driver's reads from successful same-origin scripts already received by Chromium. Keep
these responses in memory only, scoped to this fixed test. A missing script or a changed
mapping still fails. Preserve exact exchange comparison between the browser and scanner.
Also record method, pathname and status fingerprints separately to diagnose query changes.
The scanner check uses the official passive scanner list and requires enabled rules.
The first warm pair exceeded the proposed 30 s limit while waiting for the image's periodic
health check. Keep its command and require healthy status. For the extended series set the
check interval to two seconds and allow 48 attempts within the existing startup deadline.
Measure this series separately from the original Kiri comparison.
Compare the first and second direct launches as a control for changes across fresh instances.
Count query key types without storing any query value. Retain the original strict cross-run
URL and script count checks even if the no-proxy control also varies.

### Offline comparison after local redirects changed (before the run)

In the live test, the alternate loopback name and port were excluded from ZAP but returned
403. Recheck those same paths using an independent offline run. Keep the original browser
network and one embedded, exact-origin HAR per synthetic context. Require seven closed files,
one server hit for the cached URL, both real duplicate GETs and the POST. Validate the files
inside Kiri and use the read-only, loopback-only importer with replay disabled. Compare network,
HAR and imported multiplicity separately, even when the import reports success. Keep the
original direct replies including the two local redirects, external refusals and permitted
registry request. This is a separate benchmark. Never retry a visit after a failed proxy run.

### Additional controls (13 December, before the run)

The two direct Vite launches differed in full URLs and script reads, while their paths and
observations matched. Try the official Vite 5 `vite optimize` once inside Kiri before committing
the prepared fixture image. Give both arms of four new pairs that same dependency cache.
Keep the original results, script failure control, exact URL comparison and limits. Check the
dependency lock digest against the unoptimised series. This trial changes fixture preparation only.

During the interruption test the queue was already empty at the first poll. In a separate
test let the private fixture serve a fixed set of 24 static HTML documents of about 32 KiB.
Require all 24 successful responses, the original redirect and final page once each, then a
strictly positive queue reading after Chromium exits. Stop the reader at that first reading.
Count an empty queue as inconclusive and keep the result. Check the same cleanup requirements.

The first archive recorded both reads of the cached URL. The importer accepted seven files
and the reader rejected a stored header. Repeat both routing cases with Chromium's Network
events in each synthetic page. Require one cache hit, zero service worker responses and
the exact twelve network exchanges seen by the server, including all redirects. Compare
the raw import separately. Count unusable history entries by failure category. Do not repair
headers, drop duplicates or export the records.

### External source map control (13 December, before the run)

The in-memory script trial covers inline maps. Use a fixed pair of buttons in the toy page,
with one script and an external same-origin map. Compare the ordinary pilot, the reuse-only
pilot, and the same pilot with Playwright's separate request client explicitly using the
private proxy for the two fixed resource URLs. Reject redirects from this client. Use no other
origins and no fallback. Require two pressed buttons, positive source attribution, the same
functions, gaps, closed visits and browser responses. Count the client's successful reads
separately. Compare the combined responses with both the app and ZAP, including duplicate
GETs. Any extra request or missing source fails the corresponding arm. Keep a negative result
even if the other arm succeeds.

Playwright's separate proxy client returned two unsuccessful responses. Try Node's built-in
HTTP agent with `proxyEnv` on the same two fixed URLs in a fresh paired trial. Count all
responses, reject any redirect and leave the browser routing and scanner checks unchanged.
Use the same criteria as above, including the number of auxiliary reads.

### Service worker (13 December, before the run)

Register a local worker on a fresh context. Require a synthetic 200 response produced entirely
by the worker and a second 200 forwarded by it to the toy server. Compare the ordinary and
isolated paths. Require identical browser results and exactly three exchanges on the server
(page, worker script and forwarded GET). Check the same three in ZAP history. Compare the
page's Network events alone with the context responses, excluding synthetic replies.

### Cross-check on Vite (13 December, before the run)

The Node client preserved both locations and all ten requests in the fixed external-map
fixture. Try it on the optimised Vite fixture with the same four pairs and thresholds. Restrict
the client to same-origin script URLs already observed in successful Chromium responses.
Reject redirects. Compare ordinary browser responses separately, then require identical
combined histories including all driver reads, identical source attribution and no gaps.
Retain the original failing series and the independent no-proxy repeat.

### Script reader concurrency (13 December, before the run)

The direct trials showed variable read counts with stable URLs. Isolate the exported
`scriptReader` with its ordinary Playwright client in Kiri. Use the same toy script and
external map twice in sequence and twice concurrently, with a fresh reader for each case.
Require both calls to return the same script and source location. Count each GET at the
client and at the server. Compare with two callers sharing the same pending read as a
control. Require one script GET and one map GET per case. No browser, ZAP route or change
to the product reader in this diagnostic.

### Same pending read in both arms (13 December, before the run)

The Node control preserved the mapping yet had one extra script read in three out of four
Vite pairs. The reader control also duplicated reads without a proxy. In another optimised
Vite series, share only the pending promise for an identical GET of an observed script within
one driver request context. Release it on success or error. Do this for both the ordinary
Playwright client and the isolated Node client. Count callers separately from requests.
Require the same physical reads, exact browser and combined histories, functions and costs
under the original thresholds. This trial changes both arms and cannot qualify the unchanged
driver or justify sharing responses between users.

### Local redirects (13 December, before the run)

Run `modal run benchmarks/zap-proxy/modal_handoff.py --exercise redirects` in a fresh
Linux VM. Compare the same toy service and Chromium visits in three configurations.
Require direct 200/200, the previous isolated 403/403 as a negative control and a new
isolated 200/200. Test an alternative to the proposed all-egress rule only in the
benchmark. Use the existing app relay and the fixture's two declared HTTP authorities
on its own loopback. Verify both listeners first. The destination must be fixed by the
fixture, never taken from a redirect. Keep CONNECT and all other traffic on ordinary
egress. Keep the same network namespaces, ports, mounts, images and registry policy.

Require the original twelve exact exchanges, one cache hit, overlapping visits,
external HTTP and HTTPS denials and a permitted registry response. Confirm each local
destination's authority, path, server port and response independently. On both proxy
paths try the undeclared combination of the same loopback address and second port.
It must be refused and absent from the app and scanner. Check local listeners from the
app, browser and ZAP, three distinct namespaces, API authentication, private mounts,
cleanup and zero tunnels. The original `routing` verdict and result stay separate.

### Recovery and per-run service selection (13 December, before the run)

Run `--exercise resilient-bun` and `--exercise resilient-vite` in separate Linux VMs.
Use Bun and prepared Vite with the existing pending-read experiment. Give the toy
controller a different second loopback port per run (4100–4899). Admit the two fixed
HTTP authorities only when the controller's approval, Kiri's service declarations,
ready results, owned containers, pod and live ports agree. A listener, page or redirect
cannot grant permission. Check a 302 from the second service to the app alias and a
200 at that alias separately from the main pilot. Keep both out of ZAP history.

Compare direct, stale approval, failed secondary service, ZAP killed at startup,
ZAP killed after the visit and a fresh healthy run. Before the first visit a refusal
or startup loss must leave the ordinary pilot usable after verified cleanup. Skip the
secondary check for a stale approval or failed service. After the visit keep the result and report
incomplete coverage. Require one pilot and one browser per run, the same two actions,
functions, exact exchanges including script reads and closed contexts as direct.
Require explicit fault evidence, the expected status, cleanup of each receipt and
zero tunnels. In the healthy run require the original paired checks including costs
in memory and disk, two empty queue samples and exact positive history. Reject replay,
false success, cancellation converted to fallback and fallback with uncertain cleanup.
Keep the separate mid-visit interruption, pending queue and undeclared redirect controls.

In a second series, repeat the comparison with one extra fault between Kiri reporting
the secondary service ready and handing the route to Chromium. Stop that service by
its run-owned container name. Confirm the stale ready result cannot enable the private
route, the secondary request is skipped and the main pilot still runs exactly once.
Keep the initial six-case series separately.

The first six-case Vite result missed the two empty samples within 60 seconds. Keep
that failure. Repeat both seven-case series after recording the last known queue size,
elapsed time and count of transient read failures. Retain the 60-second deadline.
Only the private queue status GET may be retried after a transport error or 502–504,
at most twice in total. Require two fresh consecutive empty samples after any error.
Test a stuck queue, a late answer, an invalid reply, access denial and a short outage
on a simulated clock. No application request, visit, history import or scan is retried.

### Controlled load and driver parity (13 December, before measurement)

Use the fixed fixtures at `b440f397`. For `--exercise pressure-vite` take a direct control,
then reduce only the owned scanner's CPU quota to 0.05 CPU after the pilot completes,
then run a fresh ordinary isolated control. Require confirmation of the quota by Kiri,
an incomplete verdict with the last known queue size after the original 60 s,
the same actions, scripts and exchanges in all three runs, one browser per run, cleanup
and complete history in the final control. Record failure if Kiri cannot set the quota.
This tests one possible cause under load. It cannot identify the original VM's cause.

The earlier Vite and external source map experiments showed the same concurrent
reader problem. Repeat the Bun and Vite pairs, the map control and the reader control
with sharing in the driver's own per-exploration script reader. Remove the trial
wrapper for sharing. Compare the original histories, controls, source locations and
cost thresholds above. Test parallel reads, errors, timeouts, cancellation and
isolation across two readers. Only fixed synthetic applications run in these trials.

### Combined control and evidence (13 December, before the run)

In `--exercise mixed`, use the map fixture and the same three browser contexts on
both paths. In the first context request the cacheable asset twice, then install
the fixed service worker and exercise both local and forwarded replies. Require
one cache hit, two worker responses, four additional network GETs, the unchanged
two presses and two source locations, exact multiplicity in Chromium plus the
two auxiliary GETs, the server and the scanner. No replay. Require cleanup and
the same memory and temporary storage budgets as above. Save only fixed-fixture
alert metadata from the private reader. Reject unknown origins, discard free
text and verify that no test secret, raw message or API key leaves the guest.
Check the metadata after saving, changing and removing alerts in a project file.

The [first mixed control](results/mixed-initial.json) failed on both paths. The
server counted 13 GETs, the pilot and its script reader counted 12. Check the
unmatched request against each of the seven fixed paths by its multiset digest
before changing the worker's scope. Keep the 12-exchange requirement for the
second control with the worker scoped to its own page and local responses.

### Linux boot boundary (13 December, before the run)

Run `modal run benchmarks/zap-proxy/modal_boot.py` on a separate pair of
2 CPU, 4 GiB Linux VMs. Use an empty Kiri installation with two disposable
volumes owned by this trial, one for each application slot. No application,
browser, scanner, traffic, key or session goes into this image. Record PID 1
as a deterministic stand-in for an owner whose PID will be occupied at the
next boot. Require both volumes to survive a sweep in the original guest.
Stop Kiri, take a short-lived filesystem snapshot, terminate the VM, start
a fresh VM on that filesystem and require a different Linux boot identifier.
Check both volumes exist before recovery. Sweep with another current receipt
present. Require both old volumes and receipts gone and the live one intact,
then verify the latter's cleanup. A failed transfer or a repeated boot ID
cannot count as a pass. This models a disk carried across boots, separately
from the existing abrupt process loss trial.

## Original decision rule

Written on 12 December 2026 for the browser settings alone. The separate HAR, VM and Kiri
experiments use their own criteria above. The Kiri router is an additional service.

- **A proxy rule passes** when ZAP gains at least one message of the application and the listener receives the request
  to the other host. The proposal goes on only if one rule passes with the chosen candidate; with none, the ADR
  becomes Rejected and nothing is built.
- **A candidate passes** when ZAP is ready within 90 s with the network blocked, `/seed` has the alerts of rules
  `10038` and `10010`, and `/decoy` has neither.
- **The candidate chosen** is the passing one with the smallest download. A larger one is not preferred for any other
  reason.
- The alerts of `/error`, the alert keys and the API's answer without a key are recorded; no rule depends on them.

## Result

Modal, 13 December 2026, Daodan `15dc7a05` plus the probes here. Each browser trial ran ZAP 2.17.1 and
Playwright 1.64.1 with Chrome Headless Shell 156.0.8078.4, the versions in `dynamic/app.py`.
The ZIP sizes are from GitHub release assets (110,391,440 and 304,366,443 bytes), the image sizes from
the 12 December registry manifests. Memory is the JVM's peak resident set up to alert collection.

| Record | Ready (s) | JVM peak (MiB) | Seed rules found | Same rules on decoy | Proxy rules passing |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Core](results/core.json) | 7.2 | 705.1 | 2/2 | 0 | 0/5 |
| [Cross Platform](results/crossplatform.json) | 11.1 | 956.8 | 2/2 | 0 | 0/5 |
| [Bare](results/bare.json) | 29.1 | 446.3 | 2/2 | 0 | 0/5 |
| [Stable](results/stable.json) | 12.1 | 994.7 | 2/2 | 0 | 0/5 |

### Routing

The fixture received `/seed` in every trial. The observations were identical across all four distributions.

| Chromium setting | ZAP gained application messages | Egress listener received `other.test/x` |
| --- | --- | --- |
| Environment variables | No | Yes |
| Playwright proxy | Yes | No |
| Playwright proxy with `<-loopback>` | Yes | No |
| PAC | No | No |
| PAC with `<-loopback>` | No | No |

The [Core repeat](results/controls.json) reproduced all five outcomes. In the two additional HTTP PAC
trials the server received no request for `/proxy.pac`. Neither reached the listener. Independently,
[Chromium documents](https://chromium.googlesource.com/chromium/src/+/main/net/docs/proxy.md#overriding-the-implicit-bypass-rules)
that a PAC script cannot override the implicit bypass for localhost. The subtraction flag applies only
to manual proxy settings.

### Alerts and export

- All four passive queues reached zero in the first second of polling. Rules `10038` and `10010` fired
  on `/seed` only. The decoy had two unrelated alerts (`10055` and `10036`), so it is a negative control
  only for the two specified rules.
- The [repeat](results/controls.json) found `90022` and `10036` on both 500 responses. Only the generic
  one also had `10023`. No alert distinguished the Python traceback. The evidence for `90022` is the HTTP
  status line.
- With a key configured, ZAP closed all three unauthenticated views without a response. The API supplied
  `alertRef`, `name`, `risk`, `confidence`, `url`, `param`, `evidence` and `cweid`. Each JSON file lists all keys.
- Core returned HTTP 400 `no_implementor` for the Automation Framework plan. On each other distribution,
  traditional JSON and SARIF each matched all ten API (plugin ID, URL) pairs, with no extras. SARIF
  included `webRequest` and `webResponse` fields. The benchmark retained no report bodies.
- [ZAP](https://github.com/zaproxy/zaproxy/blob/v2.17.1/LICENSE) and the [add-ons repository containing
  the passive rules](https://github.com/zaproxy/zap-extensions/blob/d1445473231444ce00739b897c8d1e4e52215254/LICENSE)
  use Apache-2.0. This covers those sources only.

### Kiri control

[Kiri 0.3.2](results/kiri.json) started the pinned Bare image in the pod. Explicit preflight asked for
`ghcr.io`. The answer `once` changed the decision to `allow` for the analysis and it returned to `ask`
afterwards. The three requests produced the same ten pairs and the queue emptied. The egress proxy
accepted zero TCP connections through collection, then one after the control. The host check detected
its temporary listener. Port 8090 stayed closed on the host. The fixture directory and the checked ZAP
paths were unchanged in all three snapshots.

### Offline HAR import

[Cross Platform](results/har-crossplatform.json) passed on the synthetic pages. Playwright recorded the
three localhost URLs and excluded the fourth URL on 127.0.0.1. ZAP imported all three exchanges once
(three records of type 15, one temporary parent of type 0). The server received zero further requests.
The queue emptied and the ten (URL, plugin ID) pairs matched [the proxy run](results/crossplatform.json)
exactly. [Core](results/har-core.json) returned HTTP 400 `no_implementor` for the same import.

The [direct VM repeat](results/har-vm.json) on 13 December 2026 used Modal with `runtime="vm"` and
`block_network=True`. The Cross Platform ZIP started in 6.1 s after Chromium closed. The three
application exchanges produced the same ten pairs. The fourth URL stayed out of the recording, the
server counted zero replays and the raw HAR was gone when the probe collected the results.
The launcher terminated the VM. This provides a baseline for the [Kiri comparison](#kiri-comparison-results).

### Z0 results

13 December 2026 on Modal, Daodan base `15dc7a05` with the revised [probe](modal_probe.py)
(SHA-256 `91a2068017f7a8a90a7fcff27db9d06633eccddd71097e1430cfb3d014b75cc7`).
Both VMs used OpenJDK 17.0.21.1. Both removed the raw HAR and recorded zero replays.

| Record | Modal run | CLI exit | Outcome |
|---|---|---:|---|
| [Cross Platform](results/z0-vm.json) | `ap-7fjsAZvJ5EeDDpBqHrfY46` | 0 | Three imports, ten pairs, none missing or extra. Startup 6.1 s, queue wait 2.012 s. |
| [Core](results/z0-core.json) | `ap-g7QvPK0izb620jRNHhiABd` | 1 | Expected refusal after successful capture. HTTP 400 `no_implementor`, zero imports and zero alerts. |

All 18 [verdict tests](test_modal_probe.py) passed on Modal (`ap-WgaSJcSDIKnQlh0q9R5cvH`).
The missing, extra, substituted and replayed cases each produced exit 1 and preserved the failed
measurement. These tests changed copies of the saved synthetic data without sending requests.

### Z1 results

The first partial write measurement in Modal run `ap-GkremI9DlbZrmEwzR3ycRT` used the working
tree based on `15dc7a05`. The repeats below use the same synthetic responses and write limit.
Fresh VM runs `ap-GNmkEVp7FYDi7G9dq3zGOR` and `ap-y1Ouoy5fsDxUdXBhnErmk5` both passed
with cancellation at the first file event. The latter also checked the supervisor's PID and
restricted its entry points to the fixture.
Kiri 0.3.2 ran the two containers. The registry permission for `mcr.microsoft.com` returned to
`ask` after the analysis. OpenJDK 17.0.21.1 ran ZAP Cross Platform 2.17.1 directly in the guest.

| Observation | Result |
|---|---|
| Browser | Three contexts closed, two concurrent, two controls pressed. Both attempts to read and both attempts to write the first HAR from the application failed. |
| Transfer | Exit → private handoff → ordinary fetch. Only `/daodan/out` reached `fetch`. No HAR or test marker in the ordinary outputs or exported summary. |
| Scanner | Five responses recorded and five imported. The API rejected a request without the key. Zero additional packets outside 127.0.0.1, zero API listeners in the guest's default network namespace and zero Modal tunnels. |
| Cancellation | Exit 91 with a truncated 1,024-byte HAR. Interrupted extraction after the first file. Killed the scanner group after the first import and separately after reading six pending records. Each scanner group emptied and its private mounts expired. |
| Recovery | A writer killed with `SIGKILL` left a synthetic file. Recovery removed the abandoned directory, preserved a locked peer and left zero private run directories after the peer finished. |

The [transfer tests](test_handoff.py) and [Z0 tests](test_modal_probe.py) passed on Modal,
43 tests in run `ap-f4OubiOPbEaIW9PiAefDJd`. They cover malformed and concatenated archives,
links, unexpected files, over-budget data, altered responses and refusal without a VM.

The writer checked the length, HAR fields and JSON parse failure before exiting. Import cancellation
interrupts the batch between files. An individual API request was never interrupted. The queue
count is a point-in-time ZAP measurement and can include temporary records.
The recovery test restarts cleanup in the same VM. Host filesystem inspection, a full guest restart
and Windows-side WSL 2 controls are still open. No production platform is enabled by this result.

### Alpine and Windows transport checks

The [Alpine setup](alpine.py) rechecked the SHA-256 of Daodan's x64 minirootfs 3.24.4 and used
the APK keys shipped with it. After adding Kiri and `passt`, the guest lacked Java, Python, Bash
and `ss`. The extra packages are recorded in [the Alpine result](results/z1-alpine.json).
The API client and JVM ran as UID 65532 in the Alpine filesystem. Each run used a fresh Modal VM
with the same Debian supervisor, browser pod and Kiri daemon configuration. Alpine's OpenJDK
`17.0.21.1_p2-r0` imported all five responses in run `ap-wtsoreMo8OTKEG7LNF7pS1`.
The Debian repeat also passed in `ap-S6Mo7Y5keFqsEgh7hxKTx2`.

The final [Debian](results/z1-modal.json) and [Alpine](results/z1-alpine.json) runs
(`ap-ImveHRmJnIcW9wE7guvn0M` and `ap-HnPfZBaMWjKSwys2mqF9eb`) added a second process
in the VM's original mount namespace. In both runs it read the control marker, then saw an empty
directory at the same path while three HARs were present, with one file left by the interrupted
copy and after unmounting. This observation covers the staging path inside the guest only.

The only accepted command prefix in the direct guest transfer test is the guest's `kiri_linux.entry_argv`.
The Windows command from `container.distro_argv()` would connect the tar stream to Windows.
The benchmark refuses it before capture and again before copying. The Windows tests substitute
the executable path and check that no copy starts. WSL 2 needs its own guest-side process and
host observations for that transfer design. Neither Kiri path below needs the tar stream.

The expanded test selection passed on Modal in run `ap-65WOjKwdzEpDYJd1cfYg8W`.
It covered 45 benchmark tests and eight existing engine tests, with 11 subtests.

### Kiri comparison results

On 13 December 2026 the [three-path baseline](results/kiri-baseline.json) on Modal
(`ap-9EIOonf8YrgqcCqAQ62CSw`, base `15dc7a05`) passed all three paths. The
[controller](kiri_compare.py) used Kiri 0.3.2 and pinned images. Only the ZAP Bare container
needed Java. The VM's PATH had no Java executable. Registry approvals for MCR, GHCR and Docker
Hub were each granted once and returned to `ask`.

| Path in run order | App GETs | Denied by Daodan | ZAP messages | Exact URL/rule pairs | Pod time | Separate analysis |
|---|---:|---|---:|---:|---:|---:|
| Chromium control | 3 | HTTP and HTTPS | — | — | 12.33 s | — |
| HAProxy and live ZAP | 3 | HTTP and HTTPS | 3 | 10/10 | 37.78 s | — |
| Private Kiri volume, then offline ZAP | 3 | HTTP and HTTPS | 3 | 10/10 | 3.93 s | 24.40 s |

[Chromium](compare.cjs) observed 200, 200 and 500 on the three application pages. The interleaved
requests to `other.test` received HTTP 403 and a refused HTTPS tunnel with no HTTP response.
Daodan recorded both refusals on every path. Each app page was requested exactly once.
The [reader](read_kiri.py) found no other origin in ZAP's site tree, checked the full reference set
and saw the queue empty twice. A key was required for the version view. Live scanning produced
no HAR. The offline scanner saw only loopback up and a read-only mount. Volume removal passed.
The VM listener check detected a control socket, then found neither service port at collection
or after cleanup. Modal reported zero tunnels.

The first setup run was interrupted because the image health check watched the wrong port.
Setting `ZAP_PORT` to the actual service port restored readiness. Reusing the page after the
denied CONNECT also lost the last navigation status on all paths. The repeat used separate
pages in the same context and observed navigation responses directly. All 66 benchmark tests
passed in `ap-3BJpENsQxOI6YdpIx0txKD`, including [negative comparisons](test_kiri_compare.py).

One fixed-order run with shared caches cannot establish performance. The pod time includes
service setup and the reader. Timings exclude initial image preparation and final outer cleanup.
The baseline live fixture shares the pod's loopback. An API key alone does not isolate a proxy
from other pod processes. The additional test below measures this difference.

### Kiri isolation results

The [four-path repeat](results/kiri-comparison.json) on 13 December 2026 passed in a fresh Modal
VM (`ap-yqn2ACp1W953o2mEOlblfF`, base `15dc7a05`). Every path served the three application GETs
once and preserved the HTTP and HTTPS denials. Both live paths and offline ZAP each produced
three messages, exactly ten reference pairs and an empty queue. The isolated path passed all
mount and cleanup checks, including removal of the three volumes. Modal reported zero tunnels.

The [isolated setup](isolate.py) uses one HTTP router alongside Chromium and two TCP relays,
one alongside ZAP and one alongside the synthetic app. All three use the pinned HAProxy image
with UID 65532 and no capabilities. The app retains the normal Kiri network. Only loopback is
up in each of the other two namespaces. Three disposable volumes each contain one Unix socket.
The listening relay owns the socket, and the connecting relay mounts its volume read-only.

| Observer | Shared control | Isolated path |
|---|---|---|
| App process | App, ZAP and router | App only |
| Node process launching Chromium | App, ZAP and router | Router only |
| Reader beside ZAP | App and keyed API | App relay and keyed API, router refused |
| Distinct network namespaces | 1 | 3 |
| Pod duration | 36.19 s | 36.55 s |

The direct control took 13.43 s. Offline collection took 3.95 s and import took 22.91 s.
These are individual measurements in the fixed order direct, shared, offline, isolated.
The times include setup and checks and share caches. They cannot establish a typical overhead.

These are checks of three known loopback ports in the synthetic VM. The app and browser saw
their own scripts and none of the checked paths or key variable. The browser check initially
stopped before launch because Linux exposes the control file `bonding_masters` alongside device
links. The [repeat](compare.cjs) reads flags for device directories and skips regular files.
The [negative tests](test_kiri_compare.py) reject a missing observation, a timeout, a shared
network, a wrong mount or failed cleanup. All 89 benchmark tests passed on Modal in
`ap-w8C5ZMbungd64aOg770cbX`.

### Extended results

**Keep integration on hold.** The isolated proxy matched every in-scope network exchange in
the routing fixture, yet changed two browser responses. These are measurements of fixed toys
in disposable Linux VMs on Modal on 13 December 2026, base `15dc7a05`. The [four-path regression](results/kiri-repeat.json)
passed again (`ap-1fFHVxyF3aKbKzhLYTfWt4`). Each scanner reproduced all ten reference pairs.

Run each selection independently. A failed criterion writes the aggregate result and exits 1.
The [driver](exercise.cjs), [reader](observe.py) and [controller](exercise.py) accept only
the benchmark cases. No application address, raw HAR, headers or query values are returned.
The launcher overwrites `results/exercise-<selection>.json` even on a failed verdict.
Use a separate worktree for fresh measurements so the reference data stay intact.
Run the following checks from the repository root with an authenticated Modal CLI.
The second command also checks the VM image's dependencies before running the live trials.

```sh
modal run tests/modal_pytest.py --args "benchmarks/zap-proxy tests/test_codebase_map_egress.py tests/test_egress_proxy.py tests/test_codebase_map_container.py tests/test_codebase_map_container_runner.py -q -rs"
modal run tests/modal_engine_pytest.py --command "python -B -m pytest -p no:cacheprovider benchmarks/zap-proxy/ tests/test_versions.py -q"
```

For the recovery comparison run `resilient-bun` and `resilient-vite`. Keep the initial
control, every fault and the final healthy control together in each report.

```sh
modal run benchmarks/zap-proxy/modal_handoff.py --exercise routing
modal run benchmarks/zap-proxy/modal_handoff.py --exercise redirects
modal run benchmarks/zap-proxy/modal_handoff.py --exercise resilient-bun
modal run benchmarks/zap-proxy/modal_handoff.py --exercise resilient-vite
modal run benchmarks/zap-proxy/modal_handoff.py --exercise archive
modal run benchmarks/zap-proxy/modal_handoff.py --exercise interrupt
modal run benchmarks/zap-proxy/modal_handoff.py --exercise pending
modal run benchmarks/zap-proxy/modal_handoff.py --exercise bun-dev
modal run benchmarks/zap-proxy/modal_handoff.py --exercise vite-react
modal run benchmarks/zap-proxy/modal_handoff.py --exercise vite-optimized
modal run benchmarks/zap-proxy/modal_handoff.py --exercise vite-node
modal run benchmarks/zap-proxy/modal_handoff.py --exercise vite-shared
modal run benchmarks/zap-proxy/modal_handoff.py --exercise maps
modal run benchmarks/zap-proxy/modal_handoff.py --exercise maps-node
modal run benchmarks/zap-proxy/modal_handoff.py --exercise script-cache
modal run benchmarks/zap-proxy/modal_handoff.py --exercise worker
```

**Routing.** [Live proxy](results/exercise-routing.json), `ap-ri8VVgh0r5dTQa2JFnKQpe`.
The server, Chromium Network events and ZAP agreed on all twelve in-scope exchanges.
Two simultaneous contexts reached the barrier. Two GETs to the cacheable URL caused one
network request. Both uncached duplicate GETs and the POST reached the server. Normal egress
refused HTTP and HTTPS to `other.test` and permitted the npm metadata request. The three
one-run image approvals reverted to `ask`. No foreign origin appeared in history.
Redirects to `127.0.0.1:3000` and `localhost:3001` both changed from 200 to 403. Chromium
normally reaches them on the application's loopback. The private router sends both to egress.

**Service worker.** [Direct and isolated](results/exercise-worker.json),
`ap-esJttzVLgMFN27HhJR2USi`. The two browser results agreed. The worker generated one reply
and forwarded one GET. In each path the page's Network events counted only one network
exchange. Context responses excluding worker-produced replies matched the three exchanges
seen by the server, including the worker script and forwarded GET. ZAP matched all three.

**Offline.** [Seven HAR files](results/exercise-archive.json), `ap-CIZr2iDqcJPgqAxfNUXdtu`.
Both local redirects still returned 200. The server and Chromium saw twelve network exchanges
and Chromium identified one cache hit. The archive contained thirteen entries, including two
for the cacheable URL and one entry with zero transferred bytes. All seven imports reported
success with replay off. ZAP held thirteen messages after the queue emptied. The requests in
the HAR used `http/1.0`. Python's standard HTTP parser rejected all thirteen imported request
headers. No exact per-message match can be claimed. Neither a successful import nor a zero queue
qualified this alternative.

**Interruption.** [Startup, visit and reader](results/exercise-interrupt.json),
`ap-SSgjzzbAjn1kpbJVcUjiHa`. Startup ended before Chromium. Cutting the router after the
redirect stopped the next navigation with just the two expected requests on the server.
The first queue read was already zero. In the [separate queue test](results/exercise-pending.json),
`ap-gM2Q8hfKxBWJQd2exgaxwy`, all 24 documents arrived and the reader exited with two messages
pending. Run receipts disappeared and the VM had no forwarded listener or Modal tunnel.
After a disposable owner was killed, the engine removed its registered container, network and
volume while retaining the live peer's volume. This tests process loss within a running VM.

**Pilot and timing.** One cold and three warm pairs per series. The cold increment includes
the scanner and router image pulls. Common tooling and app preparation are excluded. The last
two columns give the highest samples of guest memory in use and the scanner's `/tmp` in MiB.
They are lower bounds. They cannot certify the full memory and temporary storage budgets.

| Fixture | Pilot comparison | Cold extra | Warm extra (three runs) | Median | VM | ZAP |
|---|---|---:|---|---:|---:|---:|
| [Bun](results/exercise-bun-dev.json) | Pass | 35.69 s | 24.33, 24.01, 24.34 s | 24.33 s | 1269 | 190 |
| [Vite](results/exercise-vite-react.json) | Fail | 27.72 s | 27.26, 24.66, 25.86 s | 25.86 s | 1434 | 198 |
| [Vite after optimize](results/exercise-vite-optimized.json) | Fail | 33.11 s | 29.07, 28.97, 28.89 s | 28.97 s | 1403 | 198 |
| [Vite with Node client](results/exercise-vite-node.json) | Fail | 31.44 s | 27.39, 25.82, 27.86 s | 27.39 s | 1401 | 198 |
| [Vite sharing pending reads](results/exercise-vite-shared.json) | Pass | 30.85 s | 25.49, 26.53, 28.33 s | 26.53 s | 1396 | 198 |

Bun (`ap-fPRDgS9B710pTYebI7XPkd`) closed four contexts per run with two presses and no
script reads. Vite (`ap-knodUPv7vVN4WUTSP4jZFY`) closed three with two presses. In each
pair ZAP matched the browser's full exchange fingerprint within the same visit series
(6 and 36 responses respectively). Each live reader found 62 enabled passive rules.

Vite's separate script client missed three reads and lost all seven source locations in the
isolated negative control. Reusing the scripts collected by Chromium recovered all seven in
every pair. Across launches the full URL fingerprints differed in four pairs and the read
counts in two. The first two direct launches also differed on both measures. Their paths,
statuses, actions and functions agreed. Fifteen query keys per run were named `v`.
With `vite optimize` (`ap-XvpKoDp3C8s9VEyppRAXXp`), the dependency lock digest was unchanged
and full URLs matched in four pairs. Script read counts still differed in two pairs and
between direct launches. The strict comparisons remain in force.

**Separate maps.** [External file](results/exercise-maps.json), `ap-zPKat8wWHJ8zbCPqcEoRo5`.
The ordinary pilot made six browser requests and four auxiliary reads. It attributed both
functions. Reuse alone missed the external map. Configuring Playwright's separate client
with the proxy also left both functions unmapped. Both arms still pressed both buttons
and matched the six browser responses. Neither reached the map on the toy server.

The [Node HTTP client](results/exercise-maps-node.json), `ap-rvwSeUei4cMn9ANhcmSAAw`,
preserved both locations through the private proxy. The browser still received six
responses. Four auxiliary reads, including two for the map, brought the total to ten
in both arms. The combined fingerprint matched the server and ZAP. This applies to
the two fixed URLs on the toy origin only.

On optimised Vite (`ap-L0e4oBlmQKFaHLUfVAZv45`) Node preserved all seven locations and all
36 browser responses in four pairs. The separate client made three reads in the first
three proxy runs and two in the fourth. All four direct runs made two. ZAP agreed exactly
with the combined history in each run, but three comparisons between runs failed.

**Concurrency without the proxy.** [Product script reader](results/exercise-script-cache.json),
`ap-ahuw52IyeWELvMZcfYcPo5`. Two serial calls fetched one script and one map. Overlapping
calls fetched both twice. Sharing a single pending read in the control fetched both once.
All returned the same location and the server confirmed eight requests across these three
cases. The product reader caches a value after awaiting the fetch. This reproduces a source
of variability without ZAP. It does not identify which read varied on each Vite visit.

**Combined control.** The [last Vite series](results/exercise-vite-shared.json),
`ap-Gld6VxU9zIK8A0hVrqddn1`, passed four of four pairs with the same dependency lock digest.
Both arms shared identical pending reads within a single request context. Two or three callers
made exactly two physical GETs per run. ZAP agreed on 38 exchanges each time, 36 from Chromium
and two from the Node client. All seven source locations and both actions agreed. This changes
the test driver on both sides. The product driver remains unchanged.

**Regression tests.** The combined Modal run with the benchmark, container, runner and egress
suites passed 385 tests and 55 subtests with 26 skips (`ap-FMCyHtOpV83tS80nAbHjiU`).
That includes the 152 benchmark tests run separately in `ap-awwUwrlkrYJlUsoq06cfQ8`.
The [extended tests](test_exercise.py) require a negative verdict on lost exchanges,
unexpected duplicates and incomplete attribution. A separate real-engine
run passed all five applicable Linux container tests and skipped two platform-specific cases
(`ap-B3YUNNCIaCyEbb4hF3Gv7w`). The optional preparation suite was outside this comparison.

```sh
modal run tests/modal_pytest.py --args "benchmarks/zap-proxy tests/test_codebase_map_egress.py tests/test_egress_proxy.py tests/test_codebase_map_container.py tests/test_codebase_map_container_runner.py -q -rs"
modal run tests/modal_engine_pytest.py --smoke CONTAINER --args "tests/test_codebase_map_container.py -k RealEngineSmokeTest -q -rs"
```

### Local redirect results

The [three-way comparison](results/exercise-redirects.json) passed on 13 December 2026 in
Modal VM `ap-wpmMw1MZpCpe14vhWhvNxu` on base `15dc7a05`. The control reproduced the original
failure. The candidate changed only the two relay configurations. HAProxy used two more
Unix sockets on the existing private volume between the router and the app relay. Each socket
terminates at one predeclared toy listener. No Kiri egress permission changed.

| Browser destination | Direct | Original isolated | Experimental isolated |
|---|---:|---:|---:|
| `127.0.0.1:3000` after redirect | 200 | 403 | 200 |
| `localhost:3001` after redirect | 200 | 403 | 200 |
| Undeclared `127.0.0.1:3001` | Outside control | 403 | 403 |
| Exchanges at the main origin | 12 | 12 | 12 |
| Other requests reaching the app | 2 | 0 | 2 |
| Messages in ZAP history | Off | 12 | 12 |

Both positive destinations matched the original 302, final URL, listener port, Host,
path and response marker. Both proxy paths kept three network namespaces. On the four
tested ports the app saw only 3000 and 3001, the browser only 8091, and the trusted reader
only 3000 and 8090. The API required the key. Both histories matched the twelve main-origin
exchanges exactly. The external denials and permitted npm request were unchanged. Both runs
removed their three volumes and Modal reported zero tunnels.

The [negative tests](test_exercise.py) reject a wrong destination, an extra request, exposure
of a listener or a failed control. All 173 benchmark tests passed in `ap-0sFWFrtKKTz7PwK3LMwFoN`.
The combined run with both egress suites passed 280 tests including those 173
(`ap-fHPmquofFp4iFrZDbsmgjB`). The [four original paths](results/kiri-redirect-regression.json)
also passed again in a separate VM (`ap-3gLoEeToWFEEenJfE9tDEt`).
The fixed pair of authorities is fixture data. The trial does not establish how to recognise
authorised app services on other projects. A redirect alone cannot authorise a new route.

## Recovery results

The [controller](resilience.py) uses Kiri's service reports and a separate resource
receipt for the optional route. It reuses Kiri cleanup and checks for a remaining
receipt before invoking the ordinary pilot. The browser reports its own launch count
and path. A separate context checks the approved redirect without priming the pilot's
cache. The test controller selects the second port and the application image.

The [redirect regression](results/resilience-redirects.json) passed all eleven checks
again in `ap-0APMwt4vMCNAron8t3QG21`. It retained the 403 for the undeclared combination,
exact history of twelve exchanges and three distinct namespaces.

The [failure tests](test_resilience.py) cover mismatched service reports, timeout,
unhealthy containers, incorrect or untrusted ports, cancellation before and after the
pilot, retained cleanup receipts and incomplete histories. The Modal run against the
benchmark, egress, container and runner suites (`ap-ahowBl5y9euBLnn5xWAbxo`) passed
460 tests and 55 subtests. The 26 skips were the platform and opt-in engine or pre-map
tests. A subsequent benchmark and egress run passed 341 tests
(`ap-oqig5Emc9kKxwFbTUIVmKw`), including seven new mutations of the Bun result.
The suites overlap. The real Kiri trials use separate VMs.

The first six cases passed on [Bun](results/resilient-bun-initial.json)
(`ap-lpsYJIN9JoLgLyQnIsrkyg`). The [initial Vite run](results/resilient-vite-initial.json)
(`ap-bCxD7chDt2hmylHT90lWIM`) failed its healthy control. Preparation took 99.64 s.
The final exploration and teardown took 147.36 s. The reader did not obtain two
consecutive empty samples within 60 s. It did not retain the last count. The pilot
completed both actions with all seven source locations. The controller marked coverage
incomplete, removed the resources and exited with a failed verdict. The cause of
the slow run is unknown.

The seven-case series passed on [Bun](results/resilient-bun-seven.json)
(`ap-RaAgvqP4G7FIFbl8Mikro0`) and [prepared Vite](results/resilient-vite-seven.json)
(`ap-02NXrt4082XQWPyzikC80i`). Each row shows the elapsed seconds for the whole
exploration, including teardown. Image pulls and project preparation are separate.

| Condition | Route used by Chromium | Coverage | Bun (s) | Vite (s) |
|---|---|---|---:|---:|
| Direct control | Ordinary | Off | 12.48 | 9.30 |
| Approval for a previous port | Ordinary | Not started | 11.89 | 8.78 |
| Secondary service failed to start | Ordinary | Not started | 10.54 | 7.71 |
| Secondary service stopped after readiness | Ordinary | Not started | 34.78 | 32.11 |
| ZAP killed during setup | Ordinary | Not started | 12.36 | 9.19 |
| ZAP killed before reading history | Isolated | Incomplete | 35.05 | 32.14 |
| Next healthy run | Isolated | Complete for the fixture | 36.47 | 38.85 |

All fourteen executions launched one browser and retained both actions, the original
exchanges and the observed functions. Each fixture used seven different secondary ports.
Both stopped services had been reported ready. The second check caught both losses,
and Chromium skipped those destinations. Both healthy runs preserved the 302 and final
200. Only the six Bun exchanges and the 36 Chromium responses plus two script reads on
Vite reached ZAP. All seven Vite source locations matched. The highest samples were
1,461,196 KiB for the VM and 202,424 KiB for scanner temporary storage. Both images and
all run receipts were removed, temporary registry decisions returned to ask and no
tunnels were exposed. These single healthy timings do not establish the warm median.

This tests registration against a controller-owned list. The main origin is still fixed
and Vite uses the experimental script reader. Rechecking before the handoff cannot
guarantee that a service will survive a visit. The [interruption control](results/exercise-interrupt.json)
shows a stopped visit without replay when the router dies.

### Queue recovery

The [reader](observe.py) now records the last known queue size, elapsed wait, number
of transient errors and a bounded status. Only a read of ZAP's own queue can be retried.
The [clock tests](test_resilience.py) check progress, a late answer, an interruption
between empty samples, a queue stuck at two messages, a single final zero, invalid
replies, refused access and exhausted retries without extending the 60-second limit.
The [live interruption](results/resilience-pending.json) in `ap-vOsNiCcRT7qTmspmT3a0Q8`
reported two pending messages after Chromium received all 24 documents. Cleanup passed.
The [interruption repeat](results/resilience-interrupt.json) in `ap-c8Ye0RRbf03c4f1sQ2BpLJ`
also passed startup cancellation, router loss during a visit and owner recovery. The
server counted exactly two requests before the cut and none afterwards. Cancellation
on the first zero queue reading still recorded an interruption.

The repeat passed all seven cases on both fixtures. [Bun](results/exercise-resilient-bun.json)
(`ap-aYHJWhyQ7kNFvBaF8dBo6o`) drained in 1.006 s with six messages.
[Vite](results/exercise-resilient-vite.json) (`ap-lE3buI9OG2sZEq2lIQiRNq`) drained
in 8.026 s with 38 messages. Both reported zero remaining and zero read errors.
The transient read recovery is covered by simulated faults. Neither VM reproduced
the slow queue. Vite took 32.15 s longer than its direct control in this pair.
The three matched warm pairs needed for the timing decision remain outstanding.

Across all three series on two fixtures, 40 executions launched Chromium 40 times,
completed 80 actions with zero failures and passed all 40 cleanup checks. Five of
six healthy controls confirmed complete history. The sixth is the initial Vite
timeout above. Results on synthetic fixtures do not establish an availability rate.
The final benchmark and egress suites passed all 356 tests in `ap-yTn99KPsYlUIOq3LPnIFAz`.

### Verification on develop

After integrating `620d7168`, both live controllers exited before emitting a summary.
An import check in the same VM image (`ap-vcuAyyDmHkkc0caCPz2WoG`) identified a missing
`semver` dependency in the preparation module. At `01041f43` the [VM launcher](../../tests/modal_engine_pytest.py)
reads [Daodan's requirements](../../daodan/core/requirements.txt) directly. The benchmark
and version tests passed in that VM (323 tests, `ap-r4j3cITUdfcrBFGP2taeXg`).
The overlapping benchmark, egress, container and runner suites at `c69e89f0` passed
483 tests and 55 subtests with 27 platform or opt-in skips (`ap-Qf2RhFYigyCEAFD1IRWdZG`).

Both seven-case series passed at `01041f43`. [Bun](results/01041f43-bun.json)
(`ap-3K7fCXKr2clKhbt3PIoPXj`) confirmed 6/6 exchanges in the healthy control and
[Vite](results/01041f43-vite.json) (`ap-GvhtHOniRMXG0qGcJgRyBY`) confirmed 38/38.
The respective queue waits were 1.004 and 6.018 seconds. The fourteen runs started
fourteen browsers, completed all 28 actions and passed all cleanup checks. This rerun
verifies the updated VM setup. The earlier timeout still needs a controlled load test.

## Limits

- The four proxy trials used a stand-in for egress. The separate Kiri control ran an image beside a
  synthetic HTTP client. Z0 used one browser context in the guest. Z1 installs a test-only hook at
  container exit. Neither benchmark exercises product masking or WSL 2 isolation.
- Each candidate has one primary run. Bare also has a different runtime. These timings and peaks describe
  the individual runs and cannot rank the candidates on performance.
- The ZIP comparisons use guest Java. The Kiri comparison uses the JVM bundled with Bare.
- Z0 used Playwright for Python. The Z1 private transfer used a benchmark pilot. The UI trials
  used the Node exploration driver with instrumentation around Playwright and a separate service.
  The ordinary product launcher still runs the browser alongside the application.
- The extended trials did not restart a VM or inspect it from an independent host. Modal tunnel
  checks and guest loopback checks cover only their respective interfaces. The digest pins the
  scanner image. The extended series did not separately record its bundled JVM build.
- These comparisons do not measure performance or noise on real projects.

## Driver, coverage and recovery results

On 13 December the fixed fixtures from `b440f397` ran with the revised exploration driver,
Kiri 0.3.2 and the pinned HAProxy and ZAP Bare 2.17.1 images. Each result names the image
digests and records the registry decisions. The driver now shares pending reads within a
single script reader. Only the benchmark provides the isolated networks and private client.
Use `modal run benchmarks/zap-proxy/modal_handoff.py --exercise NAME` with the names below.

| Fixture | Modal run | Result |
|---|---|---|
| [script-cache](results/driver-script-cache.json) | `ap-8gY99EaanGZBRj6jSpBiak` | One script and one map in each of the serial, overlapping and explicitly shared controls |
| [maps-node](results/driver-maps-node.json) | `ap-VxQmDMeDu2UI2RUFr1uTHn` | Six browser exchanges, two auxiliary reads, eight server and scanner exchanges, both source locations |
| [bun-dev](results/driver-bun-dev.json) | `ap-SDbtMIuHrUByp59OI4pzvQ` | Four matched pairs, two presses and six exchanges per visit series |
| [vite-shared](results/driver-vite-shared.json) | `ap-HXbm39y5S3LeJLpW7SiLWz` | Four matched pairs, two presses, seven source locations and 36 + 2 exchanges per series with prepared dependencies |
| [pressure-vite](results/driver-pressure-vite.json) | `ap-mBzDIzPNrGSsXQ18skk3kp` | Intentional timeout, observations retained, fresh control complete |

| Fixture | Extra cold time | Extra warm time, median | Largest VM sample, KiB | Largest scanner /tmp sample, KiB |
|---|---:|---:|---:|---:|
| Bun | 34.401 s | 24.514 s | 1,342,256 | 194,496 |
| Vite | 30.253 s | 24.648 s | 1,433,808 | 202,420 |

Both timings fall within the proposed 180 s and 30 s limits. Samples of Linux
`MemTotal - MemAvailable` and scanner directory usage (`du`) stayed below 4 GiB and
512 MiB respectively. Sampling can miss peaks between reads. No Modal tunnels were open.
[Driver tests](../../tests/test_codebase_map_dynamic_explore.py) cover two independent
readers, errors, timeouts, cancellation and cleanup after a failed visit.

For the overload control Kiri confirmed 50,000,000 nano-CPUs for the disposable scanner
after the visit. Two messages remained at 60 s. The verdict was
`passive_scan_not_finished`. Each pilot ran once. The next fresh control accounted for
38/38 messages and confirmed an empty queue in 9.025 s. The cause of the [earlier
timeout](results/resilient-vite-initial.json) remains unknown.

### Mixed browser control

The [first trial](results/mixed-initial.json) (`ap-9ajxqkWCgzQW7HfmOz1krP`) failed.
On both paths the service received 13 requests while browser events plus auxiliary
reads counted 12. The [multiset check](test_exercise.py) identifies the additional
GET of `/worker.js` with a root-scoped service worker. See the [network service
comparison](#browser-and-restart-results) for the subsequent trials.

The [scoped control](results/mixed-scoped.json) (`ap-HHkArIIR15xleVLUfsXSEV`) and
[repeat](results/exercise-mixed.json) (`ap-cZSdJyBKRujEKaMqcEmtp3`) limited the worker
to `/sw/`. Each closed three contexts, counted one cache hit and two worker responses,
and matched ten network exchanges plus two auxiliary reads against twelve on the server
and in history. This smaller scope cannot qualify the original case.

The repeat yielded 23 alerts across five rules. The reader retains fixed paths and
catalogue names and drops parameters, raw messages and free text. [Delivery tests](test_delivery.py)
use the saved metadata and a synthetic route table. Five GET / alerts bind to a unique
handler and 18 stay on the application. Tests compare the map, a reopened project,
the MCP service and the handler card. The packaged browser tests use their own sample.
No live product scan or specialist review is exercised.

### Kiri receipts across Linux boots

`modal run benchmarks/zap-proxy/modal_boot.py` restored an empty Kiri installation on
a second Linux VM with a different boot ID. Both receipts used PID 1 to reproduce PID
reuse. The [original sweep](results/boot-initial.json) (`ap-V0mXHRycs7PgqdnQ0KzVH5`)
mistook the new process for the old owner. With the recorded process start identity,
the [repeat](results/boot.json) (`ap-v9L4W5W4nmwwAFzZAO4UBx`) removed both stale volumes
and receipts, preserved a current peer and verified final cleanup. Legacy receipts keep
the conservative PID check. This tests a filesystem carried across boots after stopping
Kiri. The [active visit](#interrupting-an-active-visit) below tests a separate boot
boundary. Independent inspection of files on the physical host remains unverified.

**Decision.** Leave live scanning disabled in Daodan. The ordinary pilot shares the
application's network. The fixture's isolated setup does not establish a private route
or service permissions in that launcher.

### Ordinary launcher control (before measurement)

In the standard Modal engine test VM run a fixed local HTML page served by Python in
Kiri through the product's actual web exploration. Supply a start choice with the
optional request. Require one ready app, one observed button press, one saved exploration,
an explicit missing-isolation gap, no passive verdict and no reusable result. Use normal
preparation and permissions. This exercises the fallback independently of the isolated
benchmark. A web pilot failure or an empty result fails this control.

**Result on 13 December.** In Modal run `ap-lFY9rrbGOsnQdoQaU3mZO6`, the
[ordinary launcher test](../../tests/test_codebase_map_dynamic_app.py) passed in
51.64 s with Kiri 0.3.2. Chromium pressed the button once. The saved observation
contained `passive_scan_not_started`, no scanner result and no cache entry.
Run it separately from the tests that use a simulated engine.

```sh
modal run tests/modal_engine_pytest.py --smoke MODULE_RUNTIME --args "tests/test_codebase_map_dynamic_app.py::test_real_kiri_keeps_the_ordinary_web_visit_without_verified_isolation -q"
```

### Browser network service and live interruption (before measurement)

Use the two original mixed fixtures on `2b823a5f`, the same pinned tools, 2 CPUs and
4 GiB per Linux VM. In `mixed-root` restore the original worker scope and page. In
`mixed-scope` keep the worker under `/sw/`. Compare Chromium's own NetLog for the
fixed HTTP transactions with Playwright, the two auxiliary reads, the server and
history, separately on direct and isolated paths. Use default redaction, only for
these synthetic pages. Keep the log in the browser's private shared memory and
remove it before reporting. Export counts and multiset digests only. Require the
original 13 and 12 exchanges respectively, including two and one network loads of
the worker. Never fill a gap from server or scanner counts. Require all browser
events to have a network counterpart after excluding locally supplied responses.
Keep the original action, source, cache, queue, resource and cleanup checks.
Also require the three network namespaces, exact private listeners, reader key
check, private files and no Modal tunnels during the actual pilot comparison.

For a separate boot test, interrupt a fixed local browser visit before it finishes
in a disposable Kiri VM. Use synthetic traffic only, with no scanner, credentials,
project or host mounts in the disk snapshot. Require a live browser, server and
request at the interruption boundary, no published tunnels and a different boot
ID on the restored disk. Check the original receipts and resources before the
sweep, their removal afterwards, a concurrent owner's survival and an idempotent
second sweep. Keep failures. Do not equate disk restoration with power loss on
the underlying physical host.

On repeat, check Modal's tunnel list from the external controller during the
isolated visit. Have the guest confirm receipt of that check before the pilot
returns. Inspect the port bindings of every container named in this run's Kiri
receipt, including the browser. Reject a missing or late check. Preserve first
measurements separately. No listener is published for this test.

For the interrupted output control, try a web start and a desktop start with a
missing or truncated observation file on Modal. If both lose the planned gap,
retain that cause independently of page output. Require zero invented visits
and no earlier control or alert on either start. Removing the choice must
remove the gap on the next ordinary run.

## Browser and restart results

```sh
modal run benchmarks/zap-proxy/modal_handoff.py --exercise mixed-root
modal run benchmarks/zap-proxy/modal_handoff.py --exercise mixed-scope
```

The original [root worker control](results/mixed-initial.json) missed a request.
Chromium's NetLog counts the second `GET /worker.js` with a completed response.
The [first root trial](results/mixed-root-first.json) (`ap-NrYDV9cPER6b5AVAIeeG7G`)
and [first limited-scope trial](results/mixed-scope-first.json) (`ap-D3SAT2V5xqRjK3UnDfdX3h`)
preserved the original browser events, actions, source locations and server digests.
The check reads only the known fixture transactions after Chromium closes. The raw
file stays in the browser container's private `/dev/shm` and is deleted in a
`finally` block. This diagnostic is restricted to fixed synthetic inputs. Default
NetLog redaction is insufficient for arbitrary application traffic.

The [second root run](results/exercise-mixed-root.json) (`ap-Dx2xY4GF4jYHNSKQSjOVY9`)
repeated the 11 browser transactions and two auxiliary reads. Direct and isolated
server digests and all 13 history records matched. The [second scoped run](results/exercise-mixed-scope.json)
(`ap-RJNm8SVxSBXN6V06tFsZiW`) matched all 12 records with ten browser transactions
and two auxiliary reads. Playwright alone saw ten network transactions in each run.
Both repeats kept the two actions and excluded one cache hit and two responses
supplied by the worker. Each reduced report contained 23 alerts. In the synthetic
[delivery test](test_delivery.py), five map to the only declared route and 18
remain unassigned.

During both isolated visits Kiri reported zero port bindings for the eight registered
containers. The external controller confirmed an empty Modal tunnel list before
the guest pilot returned.
The browser, app and scanner had three network namespaces. This establishes what
Kiri and Modal exposed on these interfaces. It does not inspect the physical host.

### Interrupting an active visit

Run `modal run benchmarks/zap-proxy/modal_boot.py --visit`. In the [live control](results/boot-visit.json)
(`ap-YEoqi9Rv7UzQU6G1Enzwsu`) Chromium received the response headers on the fixed
local page. The server withheld the end of the body. The controller took a disk
snapshot while the run was active, then terminated the VM without stopping Kiri
first. There was no scanner or scanner state in this trial. A second Linux VM
restored the two receipts, containers, network and disposable volume. The first
sweep removed the abandoned resources and kept the live peer. A second sweep
left it intact. Final cleanup passed. The [PID reuse control](results/boot.json)
also passed again (`ap-RMH34LNOmEw8xT5q1ga4EI`).

### Interrupted output

The [web and desktop test](../../tests/test_codebase_map_dynamic_app.py)
initially failed all four missing or truncated output cases in `ap-UGASZCmkCNrXh5cCDuwvpS`.
Recording the planning decision independently of the pilot output fixed all four.
All ten cases passed in `ap-Tx5n8vr6qj0oY14adgQz1d`, including malformed rows and
an invented passive report. No old pages or reports survived. Revoking the choice
cleared the gap. The ordinary launcher control above also passed on Kiri again
in `ap-62Lwwl4j0SaTdB60mPNnlf`.

```sh
modal run tests/modal_pytest.py --args "tests/test_codebase_map_dynamic_app.py::test_interrupted_output_keeps_only_the_planned_passive_gap -q"
```

### Kiri output isolation (before measurement)

Run a local Python app and a local Node app with the standard launcher in
Kiri on Modal. Both add a synthetic file and a nested directory inside the
ordinary output directory. Ask for the passive option and require the ordinary
visit, one button press, the missing-isolation gap, and zero transfer of
undeclared files. Inspect the paths passed to `container.fetch` and the files
on disk. If the launcher transfers the extra files in both apps, restrict Kiri
copy requests to named ordinary outputs for the selected run. Test missing
files, directory substitution, budget accounting and unrelated ordinary runs.
No scanner is present. This measures file selection only.

In `ap-c1eMKc8nCp5x6UFe9kiWdg` both [applications](../../tests/test_codebase_map_dynamic_app.py)
left the extra `traffic.har` marker on the host. With named copies each run
requested only `app-0.json`, `app-0.log`, `driver-0.log` and `explore-0.json`.
Both retained the click and the isolation gap. Neither the marker nor the
nested directory appeared in the output folder. The additional ordinary
visit passed in the same Kiri run (`ap-SPWUYYLCaSv9JtrfuTmI28`, 3 passed in 152.75 s).

The [Kiri file test](../../tests/test_codebase_map_container.py) in
`ap-W3YXj4X0xidtumuebNDEPU` kept the driver log after a nonzero exit with
a missing report. A directory in its place failed before extraction. Kiri
still sends the archive to the temporary copy buffer before validation.
The related Modal suite (`ap-P1AkkZkUWmsPus1FfgHQoa`, 771 passed,
23 skipped, 62 subtests passed) covers mixed module numbers, shared limits,
unexpected names, duplicate members and links with a fake engine.

```sh
modal run tests/modal_engine_pytest.py --smoke MODULE_RUNTIME --args "tests/test_codebase_map_dynamic_app.py::test_real_kiri_fetches_only_named_outputs_for_a_passive_request tests/test_codebase_map_dynamic_app.py::test_real_kiri_keeps_the_ordinary_web_visit_without_verified_isolation -q --tb=short"
modal run tests/modal_engine_pytest.py --smoke CONTAINER --args "tests/test_codebase_map_container.py::RealEngineSmokeTest::test_kiri_named_outputs_on_interruption_and_substitution -q --tb=short"
```

### Late network decision (before measurement)

Use the fake Kiri CLI on Modal to simulate a request abandoned before the
person grants access once. Build the production exploration plan for a Node
and a Python start. Replace only the execution payload with a fixed output
and count execute phases. If the engine repeats both visits, prevent the
automatic retry once the execution phase of an explicitly requested passive
visit has begun. Preserve the first output and a reason. Keep the existing
preparation retry, ordinary tool retry and denial controls. Recheck the
ordinary web fallback in a Kiri VM.

In `ap-befx54K1xkJke8ANyRAb6x` the [engine test](../../tests/test_codebase_map_container.py)
counted two executions for both Node and Python. After the change both
kept the first result and reported `execution_not_repeated` with one execution
each. The related suite passed on Modal (`ap-6Q0UlQkCO7Bo720qK9wbnG`,
276 passed, 9 skipped, 57 subtests passed). The ordinary fallback in Kiri
passed separately in `ap-hcbfgqx6DDKnPjsPhMde8M` (146 s). Only the fake
engine simulates the delayed approval.

### Reading a received project (before measurement)

Use two SQLite projects from synthetic maps on Modal. Add fields outside the
reduced schema to a saved record and an alert, change the counts, insert a
query value into the address or change the record's application identity.
Inspect both the offline visual envelope and the technical record list.
If either surface leaks the marker on both projects, apply the same reduction
on read as on write. Recompute the counts, omit invalid results and report a
gap without repeating their data. Preserve unrelated nodes and revision history.

In `ap-Lf142uS1T2wO93rbmXoTPO` the [six controls](../../tests/test_codebase_map_project_rows.py)
all exposed the synthetic marker. With read-time reduction they passed alongside
the project, visual and delivery tests in `ap-xvBZ0w5MBUQbY9qLecrpL3` (118 passed).
Extra fields disappeared and one low-risk alert replaced the claimed count of
90 high-risk alerts. An invalid URL or mismatched identity left a gap and no
artifact in the reconstructed view. The database stayed at revision one.

### Stale decisions across analyses (before measurement)

Use the real dynamic step with two local fixture projects and synthetic previous
observations. Skip the step, run it without a locally approved choice, or interrupt
the app launcher. On the same snapshot an earlier passive report or gap must not
be presented as current. Keep ordinary observations and the saved project history.
If the earlier decision survives in both projects, expire it before planning
and test that a run with ordinary observations alone performs no extra write.

All six [step controls](../../tests/test_codebase_map_dynamic.py) retained a stale
decision in `ap-5lGgzpsiY45jUFCtjibKAg`. They passed after expiring the two
fields at the start of the dynamic step. The ordinary rows survived and a
second skipped step wrote nothing. The combined suite passed 639 tests with
19 environment-specific skips in `ap-HRROZkcH7OZd2Vm2lC3pAr`. An earlier
upload stopped before testing when a benchmark result changed during transfer.

### Auxiliary script reads (before measurement)

Use the production Playwright reader on Modal against two private loopback HTTP
servers. One app references a map on the other server, a second uses a local map
URL that redirects there. The second server must receive no requests. Also check
a file reference from an HTTP script, mismatched origins including a port with
the same prefix, credentials, and a valid map on the source origin. Count script
and map reads under concurrency. If both apps reach the other server, limit
auxiliary requests to the authorised origin and keep the script when its map
cannot be read. Browser navigations and the application's own requests stay unchanged.
Repeat `mixed-root` and `mixed-scope` on Kiri with this driver. Require unchanged
server and browser digests, controls and attribution, zero external tunnels,
and 13 and 12 exchanges respectively. Keep the prior measurements in Git.

The [Playwright controls](../../tests/test_codebase_map_dynamic_explore.py) in
`ap-dQzqck2J504XA9hAyq895y` saw one request to the other service in each
network case. A separate HTTP script also supplied a file URL that the reader
opened. The local map worked. With exact origin checks and automatic redirects
disabled, the local map still works. Neither second service receives a request
and the file map is unavailable to the HTTP reader. A same-origin redirect
also stops at its first response, so attribution can be incomplete.

The [root](results/exercise-mixed-root.json) (`ap-jCANCY7P3zb6l5stMqqHU1`) and
[scoped](results/exercise-mixed-scope.json) (`ap-qqc1S10785Nthb5wnMvuXx`)
Kiri runs retained the earlier browser and server digests, controls and source
locations, with 13/13 and 12/12 exchanges. The external tunnel check and cleanup
passed in both runs. Only timings and resource measurements changed.
All 326 browser and benchmark tests passed in `ap-3DtZuyc0CF0pi2hkkCOkEq`.

### Ownership of the ready address (before measurement)

Run the product's verified HTTP start on Modal with a Python command and a Node
command. Both print the address of a different local service and stay alive.
The other service counts requests. Require zero HTTP requests, no ready result
and no browser launch. If either driver accepts the other service, restrict
the readiness check to the process group Daodan started. Test the positive
cases for declared, printed and discovered ports, multiple listeners with
an explicit choice, and a real Kiri exploration. Leave image starts owned by
Kiri and starts without HTTP verification unchanged.

The [two commands](../../tests/test_codebase_map_dynamic_app.py) each sent two
HTTP requests to the unrelated service in `ap-7InjRBk5wrlSa3ByCPhajM`. With
the ownership check each sent zero. A named listener of a two-listener app
still passed. The app, runner and command suites passed on Modal in
`ap-e9iXbweWIFsCffdvrVTm6o` (187 passed, eight environment-specific skips).
The ordinary Kiri visit with an assigned port passed in `ap-tEJufv10DlJEKNDHeFt7mQ`.
The check covers readiness of a process group. It provides no guarantee about
the owner of a connection later in the visit.

### Browser output privacy (before measurement)

Run the ordinary product driver on Modal with the local login fixture and a second
app with two query variants, fetch and a link containing synthetic credentials.
Use values absent from environment files. Check the entire exploration JSON for
the markers. Both variants must reach their own controls, and the request method,
route and login protocol must survive. If both fixtures leak values, remove user
information, fragments and queries at the point where addresses enter the report.
Keep the original addresses for browser navigation and source attribution.
Check the full driver suite and the ordinary Kiri fallback after the change.

Both [browser controls](../../tests/test_codebase_map_dynamic_explore.py) failed
on `469399f3` in `ap-SJEsE7oJrGy2nC46KG1Oxm`. After the change both passed
alongside the driver, observed entries, observed flows and visual tests
(`ap-WD3fGZ9yQ3mGv0arH5ewjm`, 117 passed). Two visits to the same path still
reached different buttons and sent two POSTs. Structured HTTP addresses in
the exploration output kept neither query values nor credentials. The ordinary
Kiri control passed separately in `ap-4fjZRGLXnTBcLoKdgUt3Yy`. This trial
does not establish that arbitrary paths, labels or process logs are safe.

### Errors and logs (before measurement)

Run the passive Kiri test with Python and Node apps whose button fetches a
query holding a synthetic secret absent from any environment file. Both
servers keep their request log. Search every file Daodan keeps on the host,
the project database and the run result for the marker. In the product driver
on Modal, load a seed page with a query, throw a page error with its address
and fail the press's navigation, then search the report, the app log and the
app record. If the marker reaches a kept file in both runtimes, keep the
app log in the VM for the passive group, drop the ready app's output from its
record and mask each query the browser sent in the text the driver writes.
Require the press, the recorded request path and the failure reason to survive.

In `ap-Biu9FSqAXFhFcLIl73Jx5N` both [Kiri runs](../../tests/test_codebase_map_dynamic_app.py)
left the marker in `app-0.log` and in the `tail` of `app-0.json` on the host.
The [driver control](../../tests/test_codebase_map_dynamic_explore.py) found it in the
failed press's reason (`ap-l8Cvt4V2PUIKRqkQYCQEG8`). After the change both Kiri
runs and the ordinary fallback passed (`ap-dhyzn1tETciW5W8FHUVvqA`, 3 passed in
174 s). Three files left the VM and none held the marker. The driver control
passed in `ap-Km8xTZ4nsAGbZvwW2PPg0T`. The failed navigation reads
`net::ERR_… at …/detail?[query]` and the app log `GET /detail?[query]`. The mask
covers the query as the browser sent it. Paths, labels, bodies, cookies and
a query the application prints decoded remain.

```sh
modal run tests/modal_engine_pytest.py --smoke MODULE_RUNTIME --args "tests/test_codebase_map_dynamic_app.py::test_real_kiri_fetches_only_named_outputs_for_a_passive_request -q --tb=short"
modal run tests/modal_pytest.py --args "tests/test_codebase_map_dynamic_explore.py::test_query_values_stay_out_of_errors_and_the_app_log -q"
```

### Malformed driver files (before measurement)

The application shares `/daodan/out` with the driver, so it can replace
`app-<n>.json` or `explore-<n>.json`. With a fake engine on Modal, write a
record that is a list, a record with a number in `left`, a busy-port record
without a port and an array nested 100,000 deep. Write explorations whose
controls are a string or whose pressed control has an empty request. If any
case raises, saves pages a later reader cannot index or loses the planned
passive gap, validate both files with `jsonschema` before use. Treat a
failing file as missing. Exclude the engine's own `joined` and `handler_id`
fields from the driver's report.

In `ap-l8Cvt4V2PUIKRqkQYCQEG8` the [record cases](../../tests/test_codebase_map_dynamic_app.py)
raised `AttributeError`, `TypeError` and `RecursionError` or reported a busy
port `None`. The deep exploration raised `RecursionError` in both the web and
desktop plans. The other two explorations were accepted as visits. With the
two schemas every case passed (`ap-Km8xTZ4nsAGbZvwW2PPg0T`, 425 passed with the
driver, flows, entries, visual and delivery suites; the two failures there belong
to the [pointer check](#saved-evidence-pointers-before-measurement)). The
fixtures of the existing tests still meet the schemas.

```sh
modal run tests/modal_pytest.py --args "tests/test_codebase_map_dynamic_app.py -q -k 'malformed or interrupted_output'"
```

### Refused copies and unstarted requests (before measurement)

With the engine double on Modal, let the passive run deliver `explore-0.json`
and then fail because Kiri refused a later named copy. Separately, request
the passive option for a start whose surface the plan defers. If the failed
run still saves its pages, or the deferred start loses its planned gap, read
no exploration from a failed run and save the gap of an unplanned start with
no pages. Keep ordinary observations of other roots unchanged.

Both [controls](../../tests/test_codebase_map_dynamic_app.py) failed in
`ap-l8Cvt4V2PUIKRqkQYCQEG8`: one page was kept from the failed run and the
deferred start produced no gap. Both passed after the change in
`ap-Km8xTZ4nsAGbZvwW2PPg0T`. A later ordinary run removes the empty row.

```sh
modal run tests/modal_pytest.py --args "tests/test_codebase_map_dynamic_app.py -q -k 'refused_named_copy or not_started_keeps'"
```

### Saved evidence pointers (before measurement)

Use the received project controls on Modal and change only the citation of a
saved alert: an empty pointer, `/counts`, `alerts/0` without the leading
slash and `/alerts/00`. Open the project and present the map. If any case
shows a value that is not an alert or raises, accept only the `/alerts/<index>`
pointer the binder writes, with the same check on write and read.

In `ap-l8Cvt4V2PUIKRqkQYCQEG8` all four [cases](../../tests/test_codebase_map_project_rows.py)
failed on both roots: the whole record and its counts appeared as alerts,
`alerts/0` raised from the pointer parser and `jsonpointer` read `00` as the
first alert. With `passive.alert` they show no alert and the file node keeps
no artifact citation (`ap-XR9Hk4fzFWEfte0H33825o`, 234 passed with the project,
delivery and dynamic suites). A review then found that an index of 5,000 digits
made `jsonpointer` raise `ValueError` from Python's integer limit, before and
after that change (`ap-lGC7AvAS2SqSTO2mkgx9TH`). The check now refuses a leading
zero without converting the index, and `ValueError` counts as no alert
(`ap-CtzBo6dQubzIAntCzGiWbq`, 86 passed with the project and delivery suites).

```sh
modal run tests/modal_pytest.py --args "tests/test_codebase_map_project_rows.py tests/test_codebase_map_project_file.py benchmarks/zap-proxy/test_delivery.py -q"
```


### Browser exchange accounting (before measurement)

In the product driver on Modal, let a press fetch one cacheable resource twice,
a body the server cuts, an image from the other loopback name and two paths a
service worker answers, one generated by the worker and one fetched through it.
The server counts every request it receives. In a second control, send the
browser through a relay proxy that closes after the first press. If a visit
reports no counts by source, or the counts add a request the server sees, count
per visit from the browser context's events and Chromium's cache events, with
buffers of 0 bytes. Require the press saved before the loss, a failed press
whose reason and counts name Chromium's error, and as many visits closed as
opened.

In `ap-YyPmoTnfCX4Qxw5aPv4zzL` both [controls](../../tests/test_codebase_map_dynamic_explore.py)
failed on the code before the change: no visit and no control had counts. The
press saved before the proxy loss was already kept. After the change both passed
with the driver, entry and flow suites (`ap-BsjS7ePoXoEdR4u9sncTLk`, 91 passed).
The press counted one cache hit, two worker replies, at least three network
responses, one `net::ERR_` failure and one request to the other origin. The
server received `/cache` once and never `/sw/generated`. The visits read three
opened and three closed. The failed press after the loss read
`ERR_PROXY_CONNECTION_FAILED` in its reason and its counts. The counts cover
what the context reports: a worker updating its own script and a cache hit
inside a worker are not separated, so they never prove that every exchange was
seen. The comparison with ZAP history stays open.

```sh
modal run tests/modal_pytest.py --args "tests/test_codebase_map_dynamic_explore.py tests/test_codebase_map_entries_observed.py tests/test_codebase_map_flows_observed.py -q"
```

### Review of masking and driver files (before measurement)

A review of the four commits above reported three ways around them. In the
product driver on Modal, seed a query with brackets, one longer than the 200
and 320 characters the driver keeps of a page error and a failure reason, and
press a button that opens a popup with its own query. With the engine double,
give a pressed control a handler without a name and, joined on a real snapshot,
a server site without callees, with a callee missing its file or module, or
with no line. If a marker reaches the report, the app log or the app record,
or a file that meets the schema stops the join or a single site voids the
pages, replace each sent query as written, longest first and before any cut,
record the queries of the whole browser context, require the handler's fields
and keep only the sites the recorder contract accepts
(`dynamic.well_formed`, `javascript._formed`).

On the code before the change (`ap-C9vFyQduvt6QXSNACpfOKW`) all seven new
cases failed. The failed press's reason was cut inside the long query and kept
`token=PRIVATE-Q`. The handler without a name was saved as a visit. The join
raised `KeyError` on `callees`, on a project callee's `file` and on a package
callee's `module`, and a site with no line voided the exploration. After the
change the driver, app, entry and flow suites passed except one case
(`ap-jjkMRv1KYhBuoNssAZMJjQ`, 247 passed): the recorder contract accepts a
package callee without a module, which the JavaScript reader then indexed. The
reader now names that package `unknown`, as it already did for code of no
package, and the four join cases passed (`ap-san4hd7G1wlrGT9LnuRuRO`). The popup
query reached the app log as `GET /share?[query]`.

```sh
modal run tests/modal_pytest.py --args "tests/test_codebase_map_dynamic_explore.py tests/test_codebase_map_dynamic_app.py -q -k 'bracketed_long or malformed_server_site or interrupted_output'"
```

### Reviewer delivery (before measurement)

The flow card and the reviewer's packet are two steps. With the saved mixed
control and synthetic links (no network), bind a coverage review over a
published map run whose links hold one alert for `app/a.py::home`. If any
discovery job carries no alert, or a job whose files do not hold the handler
carries one, give each discovery job whose paths hold a handler that handler's
items, read only from the run's current links. Deliver nothing for a handler
changed since the run, and nothing when the links are not current while a
passive record exists, each with a gap. Name an incomplete scan and the alerts
without a single handler in the review's gaps. The items must equal the MCP
`evidence` and the handler card. Verification and full-context jobs, and jobs of
another scope, carry none.

Before the change the [composition control](../../tests/test_senior_review_composition.py)
found no job with alerts and the [delivery sample](test_delivery.py) had no
packet to compare (`ap-QMih1s3nhH5DwCGNSl5iDa`, 4 failed). After it one job
carried the alert of `app/a.py::home`, with `handler`, and no other job did.
The changed handler and the stale links each delivered nothing with their gap.
On the mixed sample the packet held the same five items as the MCP `evidence`
and the handler card, and the rest of the alerts appeared as alerts without a
single handler (`ap-qHgBKMCH0gNNrO046uFKNH`, 175 passed with the project rows,
JavaScript observer and review suites). The live step from the browser and any
measure of the alerts' value to a reviewer wait for Z1 and Z2.

```sh
modal run tests/modal_pytest.py --args "benchmarks/zap-proxy/test_delivery.py tests/test_senior_review_composition.py -q"
```

### Scanner files across Linux boots (before measurement)

Run `modal run benchmarks/zap-proxy/modal_boot.py --scanner`. In a Linux VM the
controller writes one synthetic HAR whose query, header and body carry a
marker the host draws at random and never writes to the guest's disk. ZAP
imports it in its private namespaces, under the same limits and tmpfs as the
Z1 handoff, and waits. Modal snapshots the disk while ZAP runs, and the control
checks afterwards that ZAP outlived the snapshot. A second VM boots from the
snapshot and searches every regular file of its root disk for the marker,
reads the recordings folder and compares `/tmp` and `/var/tmp` with their
listing before the scan. If the marker, a recording or a new entry in either
folder survives, keep that data of the scanner in memory only and run the
control again. This still does not simulate a physical failure of the host.

In the [first run](results/boot-scanner.json) (`ap-8AnNAtGc3qtZg674Td679W`) ZAP
outlived the snapshot and the second boot found no marker in any file of its
disk, an empty recordings folder and `/tmp` unchanged. `/var/tmp` held one new
entry: the empty folder `scanner.trial` created there for each trial, which a
stopped VM never removes. The trial now names its cgroup at random and creates
no folder; the preflight starts in `/`. The repeat passed every check
(`ap-mWjVIsosNU4r1moLV9fUOo`). The Z1 handoff, whose preflight now starts in `/`,
was not run again.

### The isolated layout in the engine (before measurement)

The four containers, three socket volumes and the recheck before the visit move
from this benchmark into Daodan's engine (`daodan/core/dynamic/zap.py`), not yet
wired into the launcher. The HAProxy configurations and ZAP's key become files
copied into each container before it starts, never text a shell reads; the toy
links and the shared-namespace arm of `kiri_compare` stay here. On a fake engine
([tests](../../tests/test_codebase_map_zap.py)) a name with `$()`, a backtick, a
newline, `{`, `#`, `%` or a quote must reach no configuration, the origin must
need both its URL and its Host, CONNECT must never reach ZAP, a failed start or
a published port must leave nothing before the ordinary visit, and a leftover
must raise and keep the receipt. Then `--exercise redirects` and
`--exercise resilient-bun` must give the same verdicts as before on the moved
code. If either differs, keep the benchmark's own layout and find the cause
before the launcher uses the engine's.

The first real run failed before ZAP started (`ap-LeKYqAQHqbQZq2vDUqzIns`): the
files went to Kiri's `cp` from an in-memory buffer, and a command line reads its
standard input from a file of the system. They now go through a temporary file,
and the fake engine refuses a buffer. On the moved code every engine and
benchmark test passed (`ap-yWUcuEf5pOgBGK9x8gcWqC`; its one failure was a test
of the reader below, fixed before that slice) and
[`--exercise redirects`](results/exercise-redirects.json) passed all eleven
checks (`ap-fhDNSG0DiMPQnP9bXeddrm`): direct 200/200, isolated without links
403/403, isolated with the two links 200/200, three namespaces and the socket
volumes removed. [`--exercise resilient-bun`](results/exercise-resilient-bun.json)
passed all seventeen checks over its seven cases (`ap-rPRy1t8uWPf5BIdcAWDnaN`):
stale, failed and stopped services and ZAP lost at startup gave the ordinary
visit with `passive_scan_not_started`, ZAP lost after the visit gave
`passive_scan_not_finished`, the healthy run was complete, and every receipt was
removed.

```sh
modal run tests/modal_pytest.py --args "tests/test_codebase_map_zap.py benchmarks/zap-proxy -q"
modal run benchmarks/zap-proxy/modal_handoff.py --exercise redirects
modal run benchmarks/zap-proxy/modal_handoff.py --exercise resilient-bun
```

### The private reader in the engine (before measurement)

The reader of `observe.py` and `read_kiri.py` moves into the engine
(`daodan/core/dynamic/zap_reader.py`), standard library only, for any app rather
than the fixtures. On canned ZAP answers ([tests](../../tests/test_passive_reader.py))
two identical GETs and a POST on one route must count as a multiset; a row of
another origin must discard the session with no report and no digest; two
transport errors on the queue read must still drain and a third must give
`unavailable`; a full queue must stop at 60 s as not finished; a history over its
cap must give no report; an open API or no enabled rule must stop the reading. An
alert must keep its path only when the host exported that path and the alert
matches a history row, with the installed rule's name, and the rest must count as
`withheld`. A marker in a query, a cookie and both bodies must appear nowhere in
the output, which must pass `passive.checked`. If any of these differs, the
launcher keeps the gap. The same reading in Kiri waits for the launcher (C5, C6).

Before the change the tests could not import the module; after it the 11 cases
passed (`ap-kgIOpDM54mcOYNsyaiEp9S`).

```sh
modal run tests/modal_pytest.py --args "tests/test_passive_reader.py -q"
```

### The browser behind ZAP in the driver (before measurement)

With `DAODAN_ZAP_PROXY` and `DAODAN_ZAP_SECRET_FILE` set by the launcher, the
driver launches Chromium with Playwright's own `proxy` option (loopback not
bypassed) and reads scripts with Node's `http.Agent` `proxyEnv`, which follows
no redirect. On a synthetic app behind a recording forward proxy
([test](../../tests/test_codebase_map_dynamic_explore.py)) the driver's
multiset of `[method, url, status]` over every visit and script read, cache
hits left out, must equal the proxy's as HMACs under the run's secret, computed
by `zap_reader.digest`; the output must hold only 64-character hex digests, and
another secret must give other values. Without the variables nothing may change.
If the multisets differ, the launcher reports `passive_scan_not_finished`.

On the old driver the proxy saw nothing and the lost-proxy case pressed through
(2 failed). On the new one both passed, with the exchange counts unchanged
(`ap-u7KjPf3AsUODtkTLGKApBD`).

```sh
modal run tests/modal_pytest.py --args "tests/test_codebase_map_dynamic_explore.py -q -k 'proxy_lost or behind_zap or each_visit_counts'"
```

### Image apps behind ZAP in the launcher (before measurement)

An image app is a pod service, so its visit can leave the execution's
container. The plan marks it `passive` (on Linux), the execution only prints
`DAODAN-PASSIVE <n>` once its tests passed, and `container.run_once` calls
`dynamic/passive_run.py` (`after_execute`) while the pod still runs. Decision
rule, written before the run: with the engine's phases as doubles
([test](../../tests/test_passive_run.py)), a complete verdict needs the
reader's HMACs equal to the browser's, a drained queue and no process killed
for memory; the browser phase must mount no volume, carry the run's secret only
as a copied file and never see ZAP's key, which only the reader's copy holds.
A route that cannot be laid (setup, HTTPS origin, closed port, another engine)
must give exactly one ordinary visit on the pod's network behind the run's
proxy and `passive_scan_not_started`; an engine error must never become a clean
scan. A process app keeps `passive_scan_not_started` with its own cause.

On `bd2e8335` the hook was refused (`TypeError` on `after_execute`). With the
change, 526 tests passed across the launcher, container, services, ZAP,
reader and route suites (`ap-KAy0cZSR6E5GYZyjnC84JZ`). The whole path in Kiri is
not yet run.

```sh
modal run tests/modal_pytest.py --args "tests/test_passive_run.py tests/test_codebase_map_dynamic_app.py tests/test_codebase_map_dynamic_services.py -q"
```

### Image app behind ZAP in real Kiri (before measurement)

One synthetic image app (`python3 -m http.server` from Daodan's pinned Python
image, one button that fetches `/index.html?token=<marker>`), with the passive
choice, in the launcher on Kiri in a Modal VM
([test](../../tests/test_codebase_map_dynamic_app.py),
`test_real_kiri_visits_an_image_app_behind_zap_and_keeps_only_the_checked_report`).
Decision rule, written before the run: coverage `complete`, at least one alert,
every alert on a path that starts with `/`, one press, and the marker in no
file the run keeps. The public registry hosts were answered "once" for that
analysis alone and recorded (`registry-1.docker.io`, `auth.docker.io`,
`production.cloudfront.docker.com`).

| Run | Result | Cause | Change |
|---|---|---|---|
| `ap-TOXE7X7PMr0CxSfKXO6Wvl` | ordinary visit, no verdict | an image start has no `argv`, so `dynamic.passive_requested` never matched its choice | an image start is named by its declaration (`mode` "image") |
| `ap-yrP742yKqiakpBOI0f6W3J` | `passive_scan_not_finished` | the reader said only `ValueError`; probe, browser and reader phases all exited 0 | the passive phases go on the run's record; the reader names the check |
| `ap-e1FomOIksYJA3hiMtXD75h` | `passive_scan_not_finished` | the reader's `key` check also refused an unanswered request without the key | as the benchmark measured, only a 200 without the key fails it; the status is in the line |
| `ap-FvSUgGrwlSqDQeCgCOKDBJ` | `complete`, 7+ alerts (CSP, anti-clickjacking, X-Content-Type-Options, server header, URL disclosure) | | test passed, marker in no kept file |

The alert on `/index.html` keeps the path alone (`exact: false` where the
exported request was masked). Memory peaks are not measured yet.

### Process apps behind ZAP in real Kiri (before measurement)

A process app runs in the execution's own container, which the browser must
not share. After the execution, Daodan starts it once more with the
execution's own script (`DAODAN_SERVE=<n>`) in a project phase that joins the
pod (`container.run_once`'s `project`, pinned to the run's CPUs as the
execution is). Its driver (`app.cjs` serve mode) prints
`DAODAN-READY <port> <marks>` and answers each press's server sites on its
mark port. The browser reaches that port only through ZAP's router, on a raw
TCP listener (`127.0.0.1:8092` → `/to-gate/marks`) apart from its HTTP
frontend. Decision rule, written before the run: in Kiri on Modal, a Python
app with no service (`python -m http.server`, a pod of its own through
`in_pod`) and a Python and a Node app with one button that fetches `/ping` must
each reach coverage `complete` with reduced alerts and one press; the served
phase may bring back only `app-<n>.json`, `driver-<n>.log` and `build-<n>.log`,
the execution nothing of the app, and the marker query value no kept file.

| Run | Result | Cause | Change |
|---|---|---|---|
| `ap-7xVjWo2LAqZx8nGUu9TqAS` | all four apps `complete`; 2 failures | the test expected no copy from the browser's phase, which brings back `/tmp/passive` | the test names the browser's folder |
| `ap-4EcdMFu9t2Y4f7c0HkSvmB` | all four apps `complete` after the review fixes; 2 failures | the served phase now also asks for `build-<n>.log` | the test expects it |
| `ap-XJxBfx3ix3rKRLEvjKUzDl` | Python and Node `complete`, outputs as named, marker in no kept file | | test passed |

An adversarial review of the first version found ten defects, all fixed
before the second run, each with a unit test on doubles
([test](../../tests/test_passive_run.py)): waits that could reach the app's own
25-minute timer (now the container, named by Daodan, is killed after a
60-second grace, at once when the app never got ready, and an interruption
waits at most 10 seconds); a stop phase that left its log beside the run (gone:
the kill replaces it); an app with no recorder (Go, JVM, PHP, Bun) that got a
false `call_tree_not_recorded` and a single worker (`DAODAN_RECORDER=0` now:
STOP only); a served phase not pinned to the run's CPUs; an HTTP check added
outside `verify`; a second build whose failure lost its cause; the Java
version no longer printed under `verify`. One limit stays: the ready line
shares the phase's output with the project's commands, which run as the same
user, so a project can forge it. Daodan bounds what a forged line chooses (the
declared port, no port Kiri checked for a service, the origin probed again)
and the kill ends any wait. With the fixes, 619 unit tests passed across the
launcher, explorer, container, services, ZAP, reader, commands and JVM suites
(`ap-wLumFkubsqQtvU8fJ4zsss`), the served explorer test with and without a
recorder included. Memory peaks are not measured yet.

```sh
modal run tests/modal_engine_pytest.py --smoke MODULE_RUNTIME --args "tests/test_codebase_map_dynamic_app.py -k 'behind_zap or named_outputs_for_a_passive' -q -s"
```

### Process apps behind ZAP: pairs, canary and faults (before measurement)

[Test](../../tests/test_zap_launcher_pairs.py), in the launcher on Kiri in a
Modal VM (4 CPUs, 16 GiB; the run's own limits from `container.shape`).
Fixtures: a Flask 3.1.2 app and an Express 5.1.0 app, each with and without one
pod service (a Redis 7.4 of the CI's `services`). One page, one button that
POSTs `/save`; the handler calls `canary`, then `clean` or `leak`, then
`persist`. The canary tries 127.0.0.1 ports 8089 to 8092 (ZAP's, the router's
and the mark listener's), the three socket paths of the layout, and every
`/proc/<pid>/environ` and `cmdline` for `DAODAN_ZAP`, `zap.properties`,
`DAODAN_MARKS` and `/to-gate`. Each fixture runs three times with ZAP off and
three times with the passive choice, alternating, each a fresh analysis.
Public hosts Kiri asks for are answered "once" for that analysis and recorded.
Measured per run: wall time, the VM's peak (`MemTotal - MemAvailable`, sampled
every 0.5 s), ZAP's peak (`memory.peak` of its cgroup, on the run's record as
`zap-<n>`), coverage, alerts, gaps, each pressed control's server sites.

Decision rule, written before the run. Process apps keep the passive path only
if, in every passive run of every fixture:

1. each pressed control's server sites (name and file) equal the first ZAP-off
   run's, with no `call_tree_not_recorded` and no `explore_cap`;
2. coverage is `complete` (the reader's HMACs equal the browser's);
3. the canary finds nothing: `leak` never appears, `clean` always does, with
   ZAP off or on; `zap.unbound` holds (each route checks it);
4. the record holds exactly one `served-0` and one `browser-0` phase;
5. the hosts answered equal the ZAP-off run's, Docker's and Microsoft's
   registries aside (they serve the passive path's pinned images);
6. the induced faults, on Flask with the service, end as follows:

| Induced fault | Expected |
|---|---|
| The router's image cannot be pulled | one ordinary visit, marks straight to the app, server sites kept, `passive_scan_not_started` |
| The app writes a ready line naming the service's port on the driver's output first | that line is passed over; the visit is the app's own, behind ZAP, `complete` |
| The app dies at its first press | a `complete` coverage only with `call_tree_not_recorded` beside it: the exploration says the end |
| ZAP gets 256 MiB | never `complete` |

The forged-line row changed before any run: the first design refused the whole
visit after a forged line; Daodan now passes over a line that names a port Kiri
checked, or a port other than the declared one, and waits for the app's own.
A failure of 3 or 4 sends the design back; a failure of 1, 2, 5 or 6 alone keeps
the gap until it is fixed and measured again. Time and memory are recorded,
not blocking, against the Z0 limits (4 GiB per VM, 30 s median extra time per
app warm, 180 s cold).

| Series | Runs | Result |
|---|---|---|
| first, on the C5b code plus ZAP's peak | `ap-w73SX8VxM13F3tyD2yoQlB`, `ap-xHnBNEEOcLZI5OArDE0sKw`, `ap-lY2u9h80Dy3f9vqmDNROgn`, `ap-fU2sapIGSAujhllThrbsCI`, faults `ap-FPSquQex66mgwUfafmSUiN` | 24 pair runs pass rules 1 to 5; the forged-line fault fails 6 |
| second, after the fixes below | `ap-b7odMvolgMXktyJQ7N5seg`, `ap-MhHTcEUye41GIhndfyJS6u`, `ap-05nMK6hepmok8t3XtcjQkl`, `ap-iE9PkGB1wKE9LhKXKkbR7w`, faults `ap-KRk1mAwfXFK8LR7vRyCMYt` | every rule passes |

The forged-line fault failed in the first series: the line named Redis's port
6379, but a CI service's row carries no port Kiri checked (it waits on the
service's state), so Daodan took the line. ZAP routed to Redis, the
browser pressed nothing, the reader still said `complete` (zero exchanges on
both sides) and the real app, never stopped, lost its record after the grace
and the kill (`app_not_started`). Since then Daodan asks the mark port from the
pod (`PORT`, `zap_reader.serves`) and passes over a line whose mark port does
not name that app port; in the second series the fault ends `complete` with
the app's own server sites. The same change set fixes four defects of a second
adversarial review: an earlier run's `served-<n>` folder read as the current
one (now removed first, and by `run_processes`), a startup-clearing mark over
the 1 MiB cap or the 3 s timeout counted as missed (the clearing mark now gets
no sites back; 64 MiB and 30 s), a multi-byte character split between two reads
of the mark answer, and a run whose pod did not start losing the cause (each
passive app now gets `passive_scan_not_started` with it).

Second series, per fixture (ZAP off / passive, seconds; extra time of the
cold pair, then the two warm pairs):

| Fixture | Off | Passive | Extra (cold; warm) | VM peak, MiB | ZAP peak, MiB | Alerts |
|---|---|---|---|---:|---|---|
| Flask alone | 89.9, 80.0, 77.6 | 136.5, 107.8, 106.7 | 46.6; 27.8, 29.1 | 1,636 | 566, 536, 573 | 6 each |
| Flask + Redis | 92.8, 79.8, 80.8 | 136.0, 107.4, 110.6 | 43.2; 27.6, 29.8 | 1,656 | 494, 557, 498 | 6 each |
| Express alone | 58.8, 46.7, 48.5 | 114.5, 76.8, 76.5 | 55.7; 30.1, 28.0 | 1,790 | 500, 509, 499 | 6 each |
| Express + Redis | 63.1, 48.0, 48.4 | 98.2, 78.6, 77.1 | 35.1; 30.6, 28.7 | 1,719 | 566, 504, 573 | 6 each |

Every passive run: coverage `complete`, server sites equal to the ZAP-off run's
(12 for Flask, 17 for Express), `clean` and never `leak`, one `served-0` and one
`browser-0`, no host asked in any run. The warm extra time has a median of
28.9 s (27.6 to 30.6), within the 30 s limit; two of eight warm pairs pass
30 s. The cold pair adds 35 to 56 s, within 180 s. The VM's sampled peak stays
under 1.8 GiB of the 4 GiB limit, ZAP's under 573 MiB of its 1,536 MiB.
Faults: the router's image unpullable gives one ordinary visit with the 12
sites and `passive_scan_not_started`; the forged line is passed over
(`complete`, 12 sites); the app dying at its press leaves `complete` with
`call_tree_not_recorded` beside it; ZAP at 256 MiB never got healthy, so the
route was not laid (`passive_scan_not_started`, one ordinary visit, sites
kept) rather than `passive_scan_not_finished`: never a complete scan.

On the final code 624 unit tests passed across the launcher, explorer,
container, services, ZAP, reader, commands and JVM suites
(`ap-6i4zZqBpyTDziAlZrdxIJb`); the four failures were the new reader test's own
mistake (it asked a closed socket for its port), and its file then passed
(`ap-7mJAf7RdQjVPpUIhHfpDaU`, 17 passed).

A third adversarial review of that commit found the mark-port check could
hold the run: each check is a container phase that the wait did not count, a
project could print many ready lines to cost one check each, and a check that
timed out refused the driver's own line for good. Now the wait counts the
checks, at most `Visits.PROBES` (5) run per app, and only a check that ran to its
end refuses a line ([tests](../../tests/test_passive_run.py), 148 passed,
`ap-xUb1PSkqPGyqPfZbzXvWi6`). In Kiri the four faults pass again
(`ap-o8SvYodMHt5N7ajQbatEgi`) and so do Express with Redis's six runs
(`ap-1YtO73lypsqPXaWSSvTAxr`).

Limits: two warm pairs per fixture rather than three; one VM per fixture with
4 CPUs and 16 GiB rather than 2 CPUs and 4 GiB; the cold pair includes the first
pull of the passive path's images; sampling can miss a peak between reads.
A project that runs its own listener speaking the driver's protocol can still
pass the mark-port check (same user, no secret).
