# Following one goal across changing screens

## Question

Can a model set invoice delivery to email and confirm the change using only a goal and the current screenshot?

## Component

[The evaluator](ui_navigation.py) uses the [existing click checks](ui_click.py), [Mukade and the MCP
screenshot tool](ui_vision.py) and [the Playwright canvas](canvas.cjs). Only the evaluator sees the
expected route and browser events.

## Method

1. Offline Chromium opens one 600 × 400 canvas. The three menus each offer six choices. The target
   buttons occupy distinct random slots. Each click updates the canvas in the page's event handler.
   After saving, the page displays the committed preference and a random six-digit confirmation number.
2. Playwright takes a CSS-pixel screenshot at startup and after every click. At each capture the fixture
   checks that the DOM and accessibility tree omit the button labels and confirmation number and that
   Daodan's control reader finds no controls.
3. Each fresh Mukade session gets the same goal and image dimensions. It can call `ui_screenshot` once.
   The reader receives no route, prior replies, browser events or expected answer. The evaluator sends
   only a validated pair of pixel coordinates to Playwright. The final screen permits no further click.

Use the [local Linux setup](README.md#local-linux-run-on-explicit-request) on explicit request.
The run makes up to four paid Mukade asks through `OPENROUTER_API_KEY`, with no retries.

```sh
DAODAN_LIVE_LLM=1 python -B benchmarks/ui-vision/ui_navigation.py --local-openrouter
```

## Decision rule

Pass only if each of four distinct screenshots is consumed once and all three clicks work on the first
try. Each must produce one trusted event at exactly the proposed pixel. The evaluator checks the hit
and resulting state after every click.

| Hit | Category | Delivery | Saved |
| --- | --- | --- | --- |
| Invoices | Invoices | Unset | No |
| Email | Invoices | Email | No |
| Apply | Invoices | Email | Yes |

The fourth response must match the six digits on the confirmation screen. Stop at the first failure,
including a repeated screenshot, malformed point, wrong action or wrong state.

## Result

The [local run](openrouter-navigation.jsonl) on 17 December 2026 passed in **15.24 seconds** on Linux.
It used Playwright Core 1.64.1, Chromium headless shell 1248 and Mukade 0.1.8 with
`anthropic/claude-sonnet-5.5` through `openrouter-sonnet`.

| Screen | PNG bytes | Seconds per ask | Observed outcome |
| --- | ---: | ---: | --- |
| Category | 21,144 | 3.31 | Invoices clicked at (500, 160) |
| Delivery | 15,383 | 3.17 | Email clicked at (300, 160) |
| Review | 17,556 | 4.57 | Apply clicked at (100, 160), preference saved |
| Confirmation | 17,334 | 2.98 | Exact six-digit match, no click |

All three events arrived at the requested pixels and all intermediate states matched. The random
placement put all three targets in the top row. This run exercised horizontal changes only.

The [ten offline tests](../../tests/test_ui_navigation_benchmark.py) passed. They include repeated
frames, a wrong button, a missing state change, a timeout and an attempted fourth click.

```sh
python -B -m pytest --noconftest -p no:cacheprovider tests/test_ui_navigation_benchmark.py
```

## Limits

This is a fixed-length synthetic task. It changes only in-memory state, sends no email and exercises
no real user account. The test stops on a mistake and does not measure recovery.
