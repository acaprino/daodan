# Reading a synthetic canvas through Mukade

## Question

Can the selected model read a random six-digit code that appears only in a Playwright screenshot?

## Component

[The fixture](canvas.cjs) uses the Playwright installation in [Daodan's test image](../../tests/modal_pytest.py)
and the existing [control reader](../../daodan/core/dynamic/explore.cjs). [The reader](ui_vision.py) uses the MCP
Python SDK, [Daodan's endpoint configuration](../../tests/llm_gateway.py), its CLI runner and the Mukade build
pinned in [the live test image](../../tests/modal_live_llm.py). Vision is enabled only for this probe.

## Method

1. A Modal worker without model credentials starts offline Chromium and draws a fresh code from 100000 to 999999
   on an otherwise empty 540 × 160 canvas. It checks that the code is absent from the DOM and accessibility tree
   and that the explorer finds no controls. Playwright captures only the canvas.
2. The evaluator keeps the expected value. A separate worker receives the PNG and profile name. The private
   stdio server offers one argument-free tool, `ui_screenshot`. It returns one MCP image block once. There is no
   text alternative, map resource, browser tool or OCR step. The server receives no API key.
3. Mukade asks `janura-fast` with a 120-second deadline, one tool round and a 128 KiB image budget.
   The evaluator compares the reply and prints only profile, status, PNG size and elapsed seconds per attempt.

Run manually from the repository root with Modal credentials and the `daodan-llm` secret containing
`DAODAN_API_KEY`. The client needs the Modal Python package. On a proxy network install
`modal[api-proxy-support]` and keep the proxy environment.

```sh
DAODAN_LIVE_LLM=1 modal run benchmarks/ui-vision/modal_vision.py
```

With explicit permission for a paid attempt, append `--allow-openrouter`. This requires `OPENROUTER_API_KEY`
in the same Modal secret. A provider failure, timeout, missed call, unreadable, truncated or incorrect answer
permits one separate attempt on the same synthetic frame with `openrouter-sonnet`. Missing credentials, an
invalid capture or an MCP tool failure stop the test. The product never switches profiles.

The manual Modal workflow accepts `run=vision` with a separate `allow_openrouter` switch, off by default.
Run and result notices contain no screenshot, code or provider text.

## Decision rule

Score each profile separately. A pass requires successful completion on the requested profile, one round,
one successful `ui_screenshot` call that consumed the frame, and the exact six ASCII digits after trimming
outer whitespace. Reject a truncated response. The command exits unsuccessfully if neither profile passes.

## Result

No live measurement yet. On 17 December 2026, 18 local checks passed on Linux with Python 3.13.5 and
MCP SDK 2.3.0. The [17 offline tests](../../tests/test_ui_vision_benchmark.py) used a simulated CLI and a
synthetic PNG. The stdio client received exactly one image block, no text or structured data, and an error
on a second request. The remaining check parsed the Modal driver. No browser, Modal worker or model ran.

```sh
python -B -m pytest --noconftest -p no:cacheprovider tests/test_ui_vision_benchmark.py \
  'tests/test_benchmark_modal_drivers_parse.py::test_a_modal_driver_of_the_benchmarks_parses[benchmarks/ui-vision/modal_vision.py]'
```

## Limits

One correct answer establishes one observation for that route. It gives no accuracy estimate and does not
authorize screenshots from real apps, coordinate input, local harnesses or production integration.
The benchmark accepts no project, desktop, image path or URL from a user.
