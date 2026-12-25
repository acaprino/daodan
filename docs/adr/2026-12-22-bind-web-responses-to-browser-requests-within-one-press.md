# Bind web responses to browser requests within one press

- **Status:** Accepted
- **Date:** 2026-12-22

## Context

Two controls can call the same route. Two requests can arrive at the
same route in a single press and receive responses in reverse order.
A URL used as a key can attach a result to the wrong action. Keeping
the full URL would also expose credentials and private queries.

## Decision

Use one identifier per browser exploration and number the dispatches
inside it (`pressJournal` in `daodan/core/dynamic/explore.cjs`). Keep fetch, XHR and same-origin main document HTTP requests,
including form submissions. Keep the first ten in their original
order for each dispatch and count omissions. Use the browser request
object to match response and failure events in the same interval.
Keep a status when available, a separate failure flag and the final
navigation state. Preserve missing and withheld answers.

Keep the existing control record as the per-action record. A route
edge can point to one example with the run and press identifiers.
Only the control record can account for repeated visits. Never read
headers or bodies to fill a gap in these records. A response during a
press can be background traffic. Neither the press nor its HTTP status
establishes a stored effect or a business outcome.

## Alternatives considered

Matching by sanitized path loses request identity. Matching by order
loses it on concurrent requests. A second traffic recorder would
duplicate browser evidence and require a second masking boundary.

## Consequences

The browser pilots remain available for the tested Chromium, Electron
and Tauri paths. The independent DOM coverage tuples cannot certify a
gesture. The optional ZAP report remains a consumer of its own passive
coverage. Neither supplies a missing browser response. A control may
remain useful when no request was made.

## Evidence

- [Same path, different responses](../../tests/test_codebase_map_dynamic_explore.py)
- [Kiri and masked replies](../../tests/test_codebase_map_dynamic_app.py)
- [Observed route edges](../../tests/test_codebase_map_flows_observed.py)
- [Browser pilots](../../benchmarks/minimum-product/w3.md#web-and-webviews)
