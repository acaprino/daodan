# Clicking a button visible only in a screenshot

## Question

Can a model locate **Save** among six buttons and supply a point that activates it on the first click?

## Component

[The fixture](canvas.cjs) uses Daodan's Playwright Core and [control reader](../../daodan/core/dynamic/explore.cjs).
[The evaluator](ui_click.py) reuses the [single-use screenshot tool and Mukade CLI runner](ui_vision.py).

## Method

1. Offline Chromium draws six equally styled buttons on a 600 × 320 canvas. Save occupies a random
   slot. The fixture checks that the labels are absent from the DOM and accessibility tree and the
   control reader finds no buttons. Playwright takes a CSS-pixel screenshot and keeps the page open.
2. Mukade makes two independent asks on this frame. Both prompts specify the target and image size.
   The first withholds pixels. The second enables Vision. Only the private evaluator can act.
3. The evaluator accepts one JSON pair of in-bounds integers relative to the canvas. Playwright uses
   `locator.click({ position })` once. The page uses the same Canvas paths for drawing and hit testing.
   The fixture reports the actual click event, saved state and target center only after the action.

Use the [local Linux setup](README.md#local-linux-run-on-explicit-request) on explicit request.
The two asks use `OPENROUTER_API_KEY` and can incur charges.

```sh
DAODAN_LIVE_LLM=1 python -B benchmarks/ui-vision/ui_click.py --local-openrouter
```

## Decision rule

Each ask must consume the screenshot once on the selected profile without truncation. The first
must return `UNKNOWN`. Any other reply stops the run before the second ask. A failed ask or invalid
point prevents the click. A pass requires one trusted click at the proposed pixel that hits Save
and changes the canvas's saved flag from false to true.

## Result

On 17 December 2026, the [local run](openrouter-click.jsonl) passed with Mukade 0.1.8 on Linux,
Playwright Core 1.64.1, Chromium headless shell 1248 and `anthropic/claude-sonnet-5.5` through
`openrouter-sonnet`. Both asks consumed the same 12,009-byte PNG.

| Pixels forwarded | Reply | Seconds for the ask | Browser action |
| --- | --- | --- | --- |
| No | No point | 4.02 | None |
| Yes | (500, 240) | 2.91 | One trusted click on Save at (500, 240) |

The point matched the target center exactly. The click handler set the saved flag to true.
In a separate browser check, a click on the background at (5, 5) left the flag false.
The [23 offline checks](../../tests/test_ui_click_benchmark.py) cover response validation, isolation
of credentials, the control, the click event and the state change. Run them with
`python -B -m pytest --noconftest -p no:cacheprovider tests/test_ui_click_benchmark.py`.

## Limits

One random placement tests a single action. The button changes only the synthetic page's in-memory
state. Real projects, native desktops, scaled images and moving targets are outside this test.
