# ZAP as a passive proxy of the exploration: proof 0

## Status

Not run. The download sizes below are measured; the probe (`modal_probe.py`) is written and has never been started.

## Question

Before any code of [ZAP as a passive proxy of the exploration](../../docs/specs/proposed/zap-passive-scan.md):

1. Can Chromium be told to send the application's requests (`localhost`) through ZAP and every other request to
   another proxy, and by which rule?
2. Which of ZAP's four official distributions is the smallest that starts without network and gives the alerts?
3. What are the key names of an alert in the API's JSON, and does the API ask for a key from the same container?

## Component

Nothing in `daodan/` uses ZAP. The probe measures ZAP 2.17.1 and Playwright's Chromium for the proposal's sections 2,
3 and 4; the code they would change is `daodan/core/dynamic/explore.cjs` (`browserPilot`) and
`daodan/core/dynamic/runner.py`.

## Method

- **Candidates**, smallest download first:

  | Candidate | What | Download |
  | --- | --- | --- |
  | `core` | `ZAP_2.17.1_Core.zip`, on Java 17 | 105 MB |
  | `crossplatform` | `ZAP_2.17.1_Crossplatform.zip`, on Java 17 | 290 MB |
  | `bare` | `ghcr.io/zaproxy/zaproxy:bare`, `sha256:e9421ba9…21bc` | 374 MiB |
  | `stable` | `ghcr.io/zaproxy/zaproxy:stable`, `sha256:d0fa70b1…437c`, linux/amd64 | 1,033 MiB |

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
- **Rerun**, one candidate per run:

  ```
  modal run benchmarks/zap-proxy/modal_probe.py --candidate core --out benchmarks/zap-proxy/results/core.json
  ```

## Decision rule

Written on 12 December 2026, before any run.

- **A proxy rule passes** when ZAP gains at least one message of the application and the listener receives the request
  to the other host. The proposal goes on only if one rule passes with the chosen candidate; with none, the ADR
  becomes Rejected and nothing is built.
- **A candidate passes** when ZAP is ready within 90 s with the network blocked, `/seed` has the alerts of rules
  `10038` and `10010`, and `/decoy` has neither.
- **The candidate chosen** is the passing one with the smallest download. A larger one is not preferred for any other
  reason.
- The alerts of `/error`, the alert keys and the API's answer without a key are recorded; no rule depends on them.

## Result

| Measure | Value | Provenance |
| --- | --- | --- |
| `stable` image, linux/amd64 | 1,033 MiB compressed, 20 layers | `ghcr.io` registry manifest, 12 December 2026 |
| `bare` image | 374 MiB compressed | `ghcr.io` registry manifest, 12 December 2026 |
| Cross Platform Package 2.17.1 | 290 MB | zaproxy.org download page, 12 December 2026 |
| Core Cross Platform Package 2.17.1 | 105 MB | zaproxy.org download page, 12 December 2026 |
| Java required by the packages | 17 or higher | zaproxy.org download page |
| Proxy rules, candidates, alert keys, API key, memory | not measured | the probe has not run |
| Licence | not established | the download page and the FAQ do not state it |

## Limits

- The probe has never run: its image recipe (Python and Playwright added to ZAP's images, `USER root`) is untried.
- It runs in a Modal sandbox, not under Daodan's Kiri and not behind Daodan's egress proxy. It answers what ZAP and
  Chromium do; how a candidate starts in the product's container, and whether ZAP reaches the egress proxy there, are
  proofs 3 and 5 of the proposal.
- The packages run on Debian's OpenJDK 17; the product would use the Temurin JDK 17 it already fetches.
- Playwright for Python drives the browser; the product drives it from Node. The proxy behaviour is Chromium's.
- The sha256 of the packages is published on ZAP's release page and is not read here.
- One application of three pages: it says nothing of the noise on real projects (proof 4).
