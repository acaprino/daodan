# ZAP as a passive proxy of the exploration

Status: proposed. The code does not implement this page except where the first section says.

The security roles of a review need what the program really answers: response headers, cookies, and what reaches the
client on an error. This page proposes to pass the exploration's browser through OWASP ZAP, in passive mode, and to give
ZAP's alerts to the review as facts a tool reported. The decision is recorded in the ADR
[Run ZAP as a passive proxy of the exploration, and leave active scanning out](../../adr/2026-11-28-run-zap-as-a-passive-proxy-of-the-exploration.md)
(Proposed). The exploration is part of step 7, [`run_and_observe`](../../architecture/steps/07-run-and-observe.md).

## Current behaviour

- `daodan/core/dynamic/explore.cjs` launches headless Chromium with no proxy setting of its own. Of each `fetch` or
  `xhr` request it keeps the method and the URL.
- The only response header the exploration reads is `WWW-Authenticate` of a document that answers `401`
  (`daodan/core/dynamic/login_wall.cjs`). It keeps no other header and no cookie.
- Daodan has no check of response headers, hand-written or by a tool.
- `daodan/review/reviewer-common.md` defines the evidence class `tool-reported`: what a tool in the evidence pack
  reported.
- `container.beside` runs services beside a run in the same pod, and `container.masker` masks the values of tracked
  `.env` files in a run's output.

## Proposal

### 1. ZAP beside the application, in the pod

- The official image `ghcr.io/zaproxy/zaproxy`, pinned by digest, starts as a service of the exploration's pod
  (`container.beside`) with `zap.sh -daemon -silent -host 127.0.0.1 -port <port>`. `-silent` keeps ZAP from every request
  nobody asked for, its update check included. The pod's only way out stays the egress proxy.
- Daodan chooses the port outside those the application declares. ZAP's API listens only in the pod: no port is
  published on the host.
- ZAP runs no project code: it receives the browser's exchanges. It runs in the container all the same, never on the
  host.

### 2. The exploration's browser goes through ZAP

- With ZAP present, `explore.cjs` launches Chromium with Playwright's `proxy` option set to ZAP's address. The
  exploration is unchanged: same seeds, same controls, same limits.
- ZAP scans passively every message that crosses it, without changing it. No spider, no AJAX spider, no active scan.

### 3. Alerts as facts a tool reported

- When the exploration ends, Daodan waits, within a limit, until the passive scan queue is empty
  (`/JSON/pscan/view/recordsToScan/`), then reads the alerts (`/JSON/alert/view/alerts/`) and writes them to
  `zap-<n>.json` beside `explore-<n>.json`. Past the limit it is the gap `passive_scan_not_finished`, with the number of
  messages left.
- Of each alert it keeps: rule reference, name, risk, confidence, URL, parameter, evidence, CWE. No request or response
  body. The values of tracked `.env` files are masked as in the run's log.
- Daodan filters no rule: the list is ZAP's `release` rules. An alert that makes no sense on `http://localhost` is
  removed only after it is measured, with the rule and the reason written beside it.

### 4. Who reads them

- Review: the alerts enter the evidence pack of the reviewer whose perimeter holds the handler of the entry point. The
  entry point comes from the URL of the exchange; the handler from the root of the call tree, where there is one. The
  evidence class is `tool-reported`. An alert is a lead: the role still has to show the context that exposes data or
  permits the action.
- Gaps: an entry point that was not exercised has no alerts, and no alerts do not clear it. The gaps the exploration
  already writes say so (`explore_cap`, `explore_page_failed`, `page_without_controls`).
- No new evidence class and no new contract.

## Limits

- The headers seen are the program's, not those of a proxy, CDN or edge in front of it.
- On plain HTTP the rules about TLS say nothing of the release.
- Pages behind an access without a test credential do not cross ZAP, as they are not explored. See
  [Access barriers, credentials and UI flows](access-and-credentials.md).
- A passive scan does not prove that a defect can be exploited.
- ZAP is a Java program: its memory and start time add to the application's in the same pod.

## Proof required

Parameters and thresholds go in the benchmark's README before any measure. The runs are on Modal.

0. In the container, the facts the official documentation does not give:
   - whether Chromium sends requests to `localhost` through the proxy;
   - the key names of an alert in the API's JSON answer;
   - ZAP's start without network with `-silent`, and whether the API asks for a key from inside the same pod;
   - the size of the `stable` and `bare` images, and whether `bare` is enough;
   - how the image is fetched: the first download of a host outside the allowed ones asks the person's approval;
   - the licence of ZAP and of its rules.
1. Fidelity: a test application with seeds (no CSP, a session cookie without `HttpOnly`, an error trace in the
   response) and decoys (the same page with the correct header). Every seed has its alert and no decoy has one.
2. The exploration does not change: same controls pressed and same functions observed with and without the proxy.
3. Cost: ZAP's start time, the pod's peak memory, the exploration's duration with and without.
4. Noise: alerts per rule on the projects the exploration already opens; those that make no sense on
   `http://localhost` are counted before deciding to remove them.
5. Isolation: no request of ZAP reaches the egress proxy; no file and no port appears on the host.
6. Review: on a review that declared the gap about the effective response policy, the gaps the alerts close and the
   findings they confirm or refute.

## Reasons

None is measured. The ADR above holds the decision; in short:

| Choice | Reason | Rejected |
| --- | --- | --- |
| ZAP, in the pod | ZAP's passive rules are official, maintained material; a hand-written header check holds only for the cases it was born on | Reading headers from Playwright and judging them with Daodan's rules |
| A proxy of the exploration, not ZAP's spider | The exploration reads the controls from the accessibility tree and says which functions start; the spider gives neither | Replacing the exploration with the spider; running the spider as well |
| Alerts from the API, unfiltered | One call when the exploration ends; every filter is a rule of Daodan's to maintain | To compare in proof 0 with the Automation Framework's `report` job |
| `tool-reported`, as a lead | The class exists, and the roles already say a missing header alone is no finding | |

## Open questions

- Active scanning: out of this page. It really attacks the application and needs an explicit decision of the owner and a
  specification of its own.
- ZAP's OpenAPI import for entry points with parameters or a body: depends on proof 1.
- When it runs: at every exploration, or only when the review's roster has a security role.
- The API or the Automation Framework to read the alerts.
