# The UI agent in a single Mukade session

[UI experiments](README.md) · [Agent architecture](../../docs/architecture/services/ui-agent/README.md) · [Session handoff](session.md) · [Midscene baseline](midscene.md)

Can the same prompt guide a browser and Python windows, request a crop despite a partial
native reading and switch back to native buttons? The offline endpoint knows the layout.
The [live runs](#live-results) give the model the goal and only the permitted observations.

## What runs

1. [The explorer](session.cjs) submits a synthetic form in offline Chromium and hands over
   the same tab. On Linux the [desktop worker](desktop.cjs) opens a single [synthetic Python
   window](desktop_fixture.py) on a private X server and session bus. Both [web](agent.cjs)
   and [desktop](agent_desktop.cjs) use [one driver loop](agent_driver.cjs) and read the first
   view before Mukade starts.
2. [The session](ui_agent.py) validates the initial observation before the first request to
   Mukade. Each turn carries the goal, allowed actions, last verified gesture and remaining
   budget. A native reference works only with its current snapshot. A crop renews the snapshot
   and is withheld if the native heading, message or button set changed during capture.
3. [The MCP transport](agent_mcp.py) uses the SDK on a temporary loopback URL. It publishes
   the session's schemas and passes the original arguments to the session. A surplus field
   rejects the whole action before the driver receives anything. One Mukade
   invocation allows eight tool rounds and 120 seconds. Each view is masked and limited to
   20,000 characters. These limits apply to individual views, not the full model history.
   Only the tasks with a visual step enable vision, with a cumulative PNG budget of 128 KiB.
4. Playwright checks native references. For a point the adapter checks the current crop,
   original element, focus, geometry, scale, accessibility tree and pixels before dispatch.
   The 640 × 340 synthetic canvas contains only permitted choices. Its controls are external
   to the native button list. A lost receipt ends the run without another attempt.
5. On desktop [Daodan's window readers](../../daodan/core/dynamic/app.cjs) bind the press to the
   reader, path, role and name. The fixture attests to focus, window identity, visible title,
   authorized region, actual pointer events and callbacks. Midscene's `ComputerDevice` supplies
   only screenshot and pointer operations. Before a tap, recheck the reading, region, lossless
   crop and widget under the point. A refusal or lost receipt ends the task.

## Decision rule

Require [the expected route](agent_adapters.py), one verified event per choice, visible
confirmation, a successful [Mukade trace](agent_probe.py) with one tool per round and a final
`DONE` alone. Require zero images on native tasks and one on each task with a visual step.
For web require one scripted submission, trusted events, saved state and two closed visits.
For desktop require the exact readers, callback sequence and clean window exit. The callback
counter replaces the project recorder for this experiment. A window with native readers
disabled still supplies the visible heading and final confirmation through the fixture.
The separate [step 7 comparison](step7.md) uses the real Python recorder in Kiri for native buttons.

## Offline results

[Recorded on Linux](agent-offline.jsonl) with Mukade 0.1.8, Playwright Core 1.64.1 and Chromium
headless shell 1248. One run per case. The [Chat Completions test double](scripted.py) received
tool results through Mukade and required a PNG before proposing a known point. No remote model
or API key was used. Byte counts cover the PNG supplied to MCP before base64 encoding.

| Task | Verified choices | MCP rounds | PNGs | Bytes | Confirmed |
| --- | --- | ---: | ---: | ---: | --- |
| `theme` | Dark | 2 | 0 | 0 | Yes |
| `reports` | Reports → Weekly → Save | 4 | 0 | 0 | Yes |
| `web-mixed` | Reports → Weekly on canvas → Save | 5 | 1 | 8542 | Yes |
| `web-partial` | Reports → Weekly → Save on canvas beside native Cancel | 5 | 1 | 3890 | Yes |
| `tk-window` | Dark by Tk | 2 | 0 | 0 | Yes |
| `gtk-theme` | Dark by AT-SPI | 2 | 0 | 0 | Yes |
| `tk-mixed` | Reports → Weekly on canvas → Save by Tk | 5 | 1 | 12997 | Yes |
| `tk-partial` | Reports → Weekly → Save in a 240 × 100 crop beside native Cancel | 5 | 1 | 2262 | Yes |
| `tk-visual` | Dark by point with native readers disabled | 3 | 1 | 7920 | Yes |

The [negative controls](../../tests/test_ui_agent.py) clear the canvas or replace it with a
pixel-identical copy after capture. Both must produce `stale`, with only the first two events
recorded. The adapter checks the coordinates delivered to the original canvas. The fixture
cannot establish safety for arbitrary content or eliminate a change between the last check
and delivery. On desktop the controls change a native name, repaint after capture, move focus
to a popup, reuse an expired image, request a forbidden capture or aim outside the buttons.
All require zero events.

## Live results

The [eight runs in order](agent-openrouter.jsonl) used Mukade 0.1.8 and the explicitly
selected `openrouter-sonnet` profile. The initial web and Tk partial cases produced all three
expected events but failed the protocol check. A fresh diagnostic web run isolated
`final_text`. The updated shared prompt requires exactly one final word without formatting
or explanation. The verifier still rejects extra text.

| Fresh task with updated prompt | Observed route | PNGs | Verdict |
| --- | --- | ---: | --- |
| `web-partial` | Playwright → Playwright → point | 1 | Confirmed |
| `tk-partial` | Tk → Tk → point | 1 | Confirmed |
| `gtk-theme` | AT-SPI | 0 | Confirmed |
| `tk-mixed` | Tk → point → Tk | 1 | Confirmed |
| `tk-visual` | Point | 1 | Confirmed |

These are individual runs on fixed layouts. They establish neither a success rate nor
the ability to recognize an arbitrary window. The agent has no OCR service or second model.

## Reading the result

For a complete record and the first check to make for each failure, see the
[diagnostic guide](../../docs/architecture/services/ui-agent/verifica.md).

Only `status: confirmed` passes. `protocol_ok` checks the Mukade trace, including a valid
`STOP` response. `evidence_ok` checks the recorded route, events and visible effect. A valid
stop is still incomplete. A visible effect with an incomplete trace can produce
`protocol_error` or `engine_failed`. Missing closure evidence prevents confirmation.
If delivery is uncertain, the session reports `unknown` and sends no further gesture.
The pipe carries no request identifiers, so a late reply cannot stand in for closure evidence.

## Reproduce

Use the [guided prerequisites](session.md#reproduce) including the pinned CLI, its chat binary,
and the MCP Python SDK. Web cases require Playwright. Desktop cases use Linux, Node 24, Xvfb,
xauth, `dbus-run-session`, `at-spi2-core`, `gir1.2-atspi-2.0` and `/usr/bin/python3` with
Tkinter, PyGObject and GTK 3. For visual desktop cases follow the [Midscene desktop setup](midscene.md#reproduce)
with `MIDSCENE_NODE_MODULES` pointing to the directory containing `@midscene/computer` 1.20.1
and `sharp` 0.35.6. The native cases require neither package. Run from the repository root
with local testing authorized.

```sh
python -B -m pytest --noconftest -p no:cacheprovider -q tests/test_ui_agent.py
python -B benchmarks/ui-vision/agent_probe.py --offline web-partial
python -B benchmarks/ui-vision/agent_probe.py --offline tk-partial
```

For a separately authorized live run replace `--offline` with `--configured`. Set
`DAODAN_LIVE_LLM=1`, the selected profile's key and `DAODAN_UI_ENGINE` to a remote profile
such as `{"engine":"remote","endpoint":"janura-fast"}`. The probe also accepts
`openrouter-sonnet` when explicitly selected. It never switches profiles. A live run can
incur charges. Local harnesses, pixel redaction for real windows, Kiri and recorder proof
remain outside this experiment. Step 7 recognizes both AT-SPI button names. Agent guidance
and image sharing remain off in ordinary analyses.
