# The UI agent in a single Mukade session

[UI experiments](README.md) · [Agent architecture](../../docs/architecture/services/ui-agent/README.md) · [Session handoff](session.md) · [Midscene baseline](midscene.md)

Can one agent request an image when the native reader still has some controls, then return to
native evidence? The offline run tests the protocol and the browser. The scripted endpoint
knows the layout. Testing whether a model recognizes the gap requires a separate live run.

## What runs

1. [The explorer](session.cjs) submits a synthetic form in offline Chromium and hands over
   the same tab. [The adapter](agent.cjs) reads the first view before Mukade starts.
2. [The session](ui_agent.py) validates the initial observation before the first request to
   Mukade. Each turn carries the goal, allowed actions, last verified gesture and remaining
   budget. A native reference works only with its current snapshot. A crop renews the snapshot
   and is withheld if the native heading, message or button set changed during capture.
3. [The MCP transport](agent_mcp.py) uses the SDK on a temporary loopback URL. It publishes
   the session's schemas and passes the original arguments to the session. A surplus field
   rejects the whole action before the driver receives anything. One Mukade
   invocation allows eight tool rounds and 120 seconds. Each view is masked and limited to
   20,000 characters. These limits apply to individual views, not the full model history.
   Only the two canvas tasks enable vision, with a cumulative PNG budget of 128 KiB.
4. Playwright checks native references. For a point the adapter checks the current crop,
   original element, focus, geometry, scale, accessibility tree and pixels before dispatch.
   The 640 × 340 synthetic canvas contains only permitted choices. Its controls are external
   to the native button list. A lost receipt ends the run without another attempt.
5. [The runner](agent_probe.py) checks for a single submission, the exact sequence of trusted
   events, agreement between saved state and visible confirmation, closure of both visits and a
   successful Mukade trace with one tool per round. It requires zero images on native tasks and
   one on mixed tasks. The model's final `DONE` cannot establish success on its own.

## Offline results

[Recorded on Linux](agent-offline.jsonl) with Mukade 0.1.8, Playwright Core 1.64.1 and Chromium
headless shell 1248. One run per case. The [Chat Completions test double](scripted.py) received
tool results through Mukade and required a PNG before proposing a known point. No remote model
or API key was used. Byte counts cover the PNG supplied to MCP before base64 encoding.

| Task | Trusted clicks | MCP rounds | PNGs | Bytes | Confirmed |
| --- | --- | ---: | ---: | ---: | --- |
| `theme` | Dark | 2 | 0 | 0 | Yes |
| `reports` | Reports → Weekly → Save | 4 | 0 | 0 | Yes |
| `web-mixed` | Reports → Weekly on canvas → Save | 5 | 1 | 8542 | Yes |
| `web-partial` | Reports → Weekly → Save on canvas beside native Cancel | 5 | 1 | 3890 | Yes |

The [negative controls](../../tests/test_ui_agent.py) clear the canvas or replace it with a
pixel-identical copy after capture. Both must produce `stale`, with only the first two events
recorded. The adapter checks the coordinates delivered to the original canvas. The fixture
cannot establish safety for arbitrary content or eliminate a change between the last check
and delivery.

## Reading the result

For a complete record and the first check to make for each failure, see the
[diagnostic guide](../../docs/architecture/services/ui-agent/verifica.md).

Only `status: confirmed` passes. `protocol_ok` checks the Mukade trace, including a valid
`STOP` response. `evidence_ok` checks the recorded browser events and visible effect. A valid
stop is still incomplete. A visible effect with an incomplete trace can produce
`protocol_error` or `engine_failed`. Missing browser evidence prevents confirmation.
If delivery is uncertain, the session reports `unknown` and sends no further gesture.
The pipe carries no request identifiers, so a late reply cannot stand in for closure evidence.

## Reproduce

Use the [guided prerequisites](session.md#reproduce) including the pinned CLI, its chat binary,
Playwright and the MCP Python SDK. Run from the repository root with local testing authorized.

```sh
python -B -m pytest --noconftest -p no:cacheprovider -q tests/test_ui_agent.py
python -B benchmarks/ui-vision/agent_probe.py --offline web-partial
```

For a separately authorized live run replace `--offline` with `--configured`. Set
`DAODAN_LIVE_LLM=1`, the selected profile's key and `DAODAN_UI_ENGINE` to a remote profile
such as `{"engine":"remote","endpoint":"janura-fast"}`. The probe also accepts
`openrouter-sonnet` when explicitly selected. It never switches profiles. A live run can
incur charges. Local harnesses, desktop input, pixel redaction for real windows, Kiri and
recorder proof are outside this experiment. Step 7 remains unchanged.
