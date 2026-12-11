# Run ZAP as a passive proxy of the exploration, and leave active scanning out

- **Status:** Proposed
- **Date:** 2026-11-28

## Context

Security reviewers need the program's actual response: headers, cookies and what reaches the client on an error.
`browser-security-auditor` and `secret-exposure-auditor` declare it a gap, because code does not show it. The explorer
(`daodan/core/dynamic/explore.cjs`) launches Chromium without a proxy and keeps only method and URL of each `fetch` or
`xhr`. Daodan has no header check, by hand or by tool. The reviewers already have the evidence class `tool-reported`.

## Decision

Proposed by the owner, not implemented and not tried in the container:

- The official ZAP image (`ghcr.io/zaproxy/zaproxy`, pinned by digest) runs as a service of the exploration's pod with
  `zap.sh -daemon -silent`, on a port Daodan picks outside the app's; its API listens only in the pod and no port is
  published on the host. It leaves the pod only through the `egress` proxy.
- With ZAP present, `explore.cjs` launches Chromium with Playwright's `proxy` option on it. The exploration does not
  change: same seeds, controls and caps.
- ZAP scans passively every message, unmodified, which is its default. No spider, no AJAX spider, no active scan.
- After the exploration Daodan waits for the passive queue to empty within a limit, then reads the alerts from ZAP's
  API into `zap-<n>.json` beside `explore-<n>.json`: rule, name, risk, confidence, URL, parameter, evidence, CWE; no
  request or response body; values masked like the run's log. Past the limit, the gap `passive_scan_not_finished`.
- No filter of Daodan's on ZAP's `release` rules; an alert meaningless on `http://localhost` is removed only after a
  measurement, with the rule and the reason beside it.
- Alerts enter the evidence of the reviewer whose scope holds the entry's handler, as `tool-reported`: a hint, not a
  finding. No new evidence class or contract.
- Active scanning is out of scope: it attacks the app, and needs an explicit owner decision and its own spec.

## Alternatives considered

- Reading headers from Playwright and judging them with Daodan's rules: rejected; ZAP's passive rules are official and
  maintained, a hand-written check holds only for the cases it was written on.
- ZAP's spider instead of, or beside, the exploration: rejected; the exploration reads controls from the accessibility
  tree and says which functions run, the spider gives neither.
- Automation Framework `report` job (`traditional-json`, `sarif-json`) instead of the API: open, to compare in probe 0.

## Consequences

- Only the program's headers are seen, not those of proxies, CDNs or edges after it; on plain HTTP the TLS rules say
  nothing about the release; pages behind an access without a test credential are not scanned.
- A passive alert does not prove a defect is exploitable; absence of alerts does not clear an entry never exercised.
- ZAP is Java: its memory and start time add to the app's in the same pod.
- Open: when it runs (every exploration, or only with a security role in the roster); ZAP's OpenAPI import for entries
  with parameters or body. Probe 0 comes before any code: whether Chromium proxies `localhost`, the alert keys, offline
  start with `-silent`, image size (`stable` or `bare`), approval of `ghcr.io`, licence.

## Evidence

- [`docs/specs/2026-11-28-zap-scansione-passiva.md`](../specs/2026-11-28-zap-scansione-passiva.md), «Motivi delle
  scelte», «Prova», «Da decidere»

## Related

- [Run the analysed project's code only in Daodan's container](2026-12-11-run-project-code-only-in-daodans-container.md)
- [Use Daodan's own zero-dependency egress proxy](2026-11-27-use-daodans-own-zero-dependency-egress-proxy.md)
- [Import security attack classes as standalone review roles](2026-11-28-import-security-attack-classes-as-standalone-review-roles.md)
