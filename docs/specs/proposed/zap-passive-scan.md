# ZAP as a passive proxy of the exploration

Status: proposed. The code does not implement this page except where the first section says.

The security roles of a review need what the program really answers: response headers, cookies, and what reaches the
client on an error. This page proposes to pass the exploration's browser through OWASP ZAP, in passive mode, and to give
ZAP's alerts to the review as facts a tool reported. The decision is recorded in the ADR
[Run ZAP as a passive proxy of the exploration, and leave active scanning out](../../adr/2026-11-28-run-zap-as-a-passive-proxy-of-the-exploration.md)
(Proposed). The exploration is part of step 7, [`run_and_observe`](../../architecture/steps/07-run-and-observe.md).

## Current behaviour

- The exploration is part of `run_and_observe`. `daodan/core/dynamic/app.py` (`explore`, `observe`) plans it and runs
  it through `daodan/core/dynamic/runner.py` (`run_processes`) in one container run.
- In the container `daodan/core/dynamic/explore.cjs` starts the application and then a pilot: headless Chromium
  (`browserPilot`), Electron, or Tauri's webview. Chromium has no proxy setting of its own. Of each `fetch` or `xhr`
  request the exploration keeps the method and the URL.
- The only response header the exploration reads is `WWW-Authenticate` of a document that answers `401`
  (`daodan/core/dynamic/login_wall.cjs`). It keeps no other header and no cookie.
- Daodan has no check of response headers, hand-written or by a tool.
- The container's only way out is the egress proxy, which asks the person for every host outside the allowed ones.
- What the exploration sees goes to `explore-<n>.json`, then to `observed-controls.json` (`dynamic.app.record`).
- The [project file](../project-file.md) has the tables `technical_records` (a tool's result with its payload),
  `evidence` and `gaps`, and `command_choice` for what a person chose to run.
- `daodan/review/reviewer-common.md` defines the evidence class `tool-reported`: what a tool in the evidence pack
  reported.
- ZAP was evaluated once, for recognizing login pages, and not used: a proxy in Java, too large a dependency
  ([Access barriers, credentials and UI flows](access-and-credentials.md)).

## Proposal

### 1. Where it starts: in `run_and_observe`, only with the exploration

- ZAP starts only in the exploration's run, only for applications piloted by Chromium (surface `web`), and only when
  asked (section 6). The run of the tests has no ZAP.
- With the Electron and Tauri pilots ZAP does not start: the gap `passive_scan_not_piloted`, with the pilot.
- ZAP runs no project code: it receives the browser's exchanges. It runs in the container all the same, never on the
  host, and its API listens only there.

### 2. How it gets into the container

Four candidates, all ZAP's own official material. [Proof 0](../../../benchmarks/zap-proxy/README.md) chooses one by
the rule written there.

| Candidate | What | Download |
| --- | --- | --- |
| `core` | ZAP's Core Cross Platform Package, fetched and checked by sha256 like the browser, run with the Temurin JDK 17 Daodan already fetches for `scip-java`; started by `explore.cjs` before the application | 105 MB |
| `crossplatform` | ZAP's Cross Platform Package, the same way | 290 MB |
| `bare` | The official image `ghcr.io/zaproxy/zaproxy:bare`, pinned by digest, as a service of the run's pod beside the application (`container.beside`) | 374 MiB |
| `stable` | The official image `ghcr.io/zaproxy/zaproxy:stable`, the same way | 1,033 MiB |

- In every case the command is `zap.sh -daemon -silent -host 127.0.0.1 -port <port>`: `-silent` keeps ZAP from every
  request nobody asked for, its update check included, and Daodan chooses the port outside those the application
  declares.
- An image comes from `ghcr.io`, which is not among the egress proxy's canonical hosts: its first download asks the
  person's approval.

### 3. What crosses ZAP

- Only the application's own origin. The browser's requests to the application (`localhost:<port>`) go through ZAP;
  every other request keeps leaving through the egress proxy, as today.
- So ZAP intercepts no TLS, its certificate is not needed, and the egress proxy's lists and approvals do not change.
- The exploration is unchanged: same seeds, same controls, same limits. ZAP scans passively every message that crosses
  it, without changing it. No spider, no AJAX spider, no active scan.
- How to tell Chromium «the application through ZAP, the rest through the egress proxy» is for proof 0: Chromium
  skips a proxy for `localhost` unless told otherwise.

### 4. From the alerts to a file

- When the exploration ends, `explore.cjs` waits, within a limit, until the passive scan queue is empty
  (`/JSON/pscan/view/recordsToScan/`), then reads the alerts of the application's origin (`/JSON/alert/view/alerts/`,
  parameter `baseurl`) and writes them to `zap-<n>.json` beside `explore-<n>.json`.
- Of each alert it keeps: rule reference, name, risk, confidence, URL, parameter, evidence, CWE. No request or response
  body. The values of tracked `.env` files are masked as in the run's log.
- Daodan filters no rule: the list is ZAP's `release` rules. An alert that makes no sense on `http://localhost` is
  removed only after it is measured on several projects, with the rule and the reason written beside it.
- Gaps of the step, each with its cause: `passive_scan_not_started` (ZAP did not answer on its port, with the tail of
  its log), `passive_scan_not_finished` (the queue was not empty at the limit, with the messages left),
  `passive_scan_not_piloted`.

### 5. From the file to the map, the App, MCP and the review

No new table, node species, screen or MCP tool.

- Project file: `dynamic.app.record` keeps the alerts as one technical record per application (`technical_records`:
  tool `zap`, its version, the payload). Each alert becomes evidence of the entry point its URL exercises, a route or a
  page, and points to its place in the record. An alert is not a node. The gaps go to `gaps`, with the application as
  their object.
- A URL with no entry point in the map stays in the technical record and is counted in the gap `alert_without_entry`:
  no node is invented.
- App: the page of `run_and_observe` shows, for each explored application, the alerts by risk beside the exploration's
  counts. A node's details list its alerts under «Evidenze», the section that exists: name, risk, URL. To do: evidence
  is shown today as `path:line`, and evidence that points into a technical record needs a label of its own. Only
  Sigrid's components.
- MCP: the alerts come with a node's evidence, from the tools that already read a node and an entry point, and the
  gaps with the other gaps. Progress goes through the step's journal. Which tool returns an entry point's evidence
  today is to establish in the code before a plan.
- Review: the alerts enter the evidence pack of the reviewer whose perimeter holds the handler of the entry point,
  with class `tool-reported`. An alert is a lead: the role still has to show the context that exposes data or permits
  the action.
- No alerts do not clear an entry point that was not exercised. The gaps the exploration already writes say so
  (`explore_cap`, `explore_page_failed`, `page_without_controls`, `login_not_passed`).

### 6. When it runs

- Off until asked. A choice of the project for `run_and_observe` turns it on, kept where the other choices of what
  runs are (`command_choice`), from the App or from MCP.
- Off, the step downloads nothing of ZAP's and writes no gap of ZAP's.

## Limits

- The headers seen are the program's, not those of a proxy, CDN or edge in front of it.
- On plain HTTP the rules about TLS say nothing of the release.
- Pages behind an access without a test credential do not cross ZAP, as they are not explored. See
  [Access barriers, credentials and UI flows](access-and-credentials.md).
- A passive scan does not prove that a defect can be exploited.
- Responses the page receives from other origins are not scanned.
- ZAP is a Java program: its memory and start time add to the application's.

## Proof required

Parameters and thresholds go in the benchmark's README before any measure. The runs are on Modal.

0. Before any code, the facts the official documentation does not give, and the choice among the four candidates:
   [`benchmarks/zap-proxy`](../../../benchmarks/zap-proxy/README.md). The download sizes are measured; the rest is not
   run yet.
1. Fidelity: a test application with seeds (no CSP, a session cookie without `HttpOnly`, an error trace in the
   response) and decoys (the same page with the correct header). Every seed has its alert on the node of its entry point and no decoy has one.
2. The exploration does not change: same controls pressed and same functions observed with and without ZAP.
3. Cost: ZAP's start time, peak memory, the exploration's duration with and without.
4. Noise, on several projects: alerts per rule on the projects the exploration already opens. A rule is removed only
   if it makes no sense on several projects, not on one.
5. Isolation: no request of ZAP reaches the egress proxy; no file and no port appears on the host.
6. End to end: from the product, on a real container, one alert is read in a node's details, from an MCP tool and in
   a reviewer's pack.

## Reasons

None is measured. The ADR above holds the decision; in short:

| Choice | Reason | Rejected |
| --- | --- | --- |
| ZAP, not rules of Daodan's | ZAP's passive rules are official, maintained material; a hand-written header check holds only for the cases it was born on | Reading headers from Playwright and judging them with Daodan's rules |
| A proxy of the exploration, not ZAP's spider | The exploration reads the controls from the accessibility tree and says which functions start; the spider gives neither | Replacing the exploration with the spider; running the spider as well |
| Alerts from the API, unfiltered | One call when the exploration ends; every filter is a rule of Daodan's to maintain | To compare in proof 0 with the Automation Framework's `report` job |
| `tool-reported`, as a lead | The class exists, and the roles already say a missing header alone is no finding | |
| Only the exploration, only Chromium | ZAP needs a started application and a browser crossing it; Electron and Tauri's webview each set a proxy their own way and enter with a measured case | ZAP in every run |
| Only the application's origin | Sending everything through ZAP would mean decrypting other hosts' TLS and moving to ZAP the boundary that is the egress proxy's | ZAP with the egress proxy upstream |
| Evidence of a node, not nodes | The project file already has technical records, evidence and gaps, and the App already shows a node's evidence | A node species, a table, a screen or an MCP tool for alerts |
| Off until asked | It costs a download and a Java process at every exploration, and serves only who looks at security | Always on |
| The smallest candidate that passes | Size was the objection already made to ZAP | Choosing the image because it is the usual packaging |

## Open questions

- Active scanning: out of this page. It really attacks the application and needs an explicit decision of the owner and a
  specification of its own.
- ZAP's OpenAPI import for entry points with parameters or a body: depends on proof 1.
- Whether a review turns it on by itself when its roster has a security role, or only the project's choice does.
- The API or the Automation Framework to read the alerts.
