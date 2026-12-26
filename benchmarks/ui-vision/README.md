# Reading a synthetic canvas through Mukade

The [source reuse comparison](upstream-reuse.md) tests the original FlowState identity
module in Kiri and an MIT extraction in this benchmark. It covers Unicode labels, noisy
crops, exact-match precedence and replay. All 212 original checks, five new regressions
and 86 additional UI checks passed on Modal. The two benchmark host images install
[Pillow](requirements.txt) separately from the product.

The [three-project comparison](generalization.md) runs the script and the shared planner
after steps 1–6 on Django, CustomTkinter and Dear PyGui. Both planner arms have eight
gestures. The ordinary script retains its own limits. Coverage comes from the Python
recorder and the project's index. Both planner arms reached 11 functions on Healthchecks.
On CTk, all six apparent additions had run before a click in the other arm. Dear PyGui
opened with no usable controls. No case triggered a model handoff in that comparison.

The [opt-in desktop follow-up](window-vision.md) starts a visual session on a complete
empty reading. On Dear PyGui, Mukade chose one verified click from a reviewed crop.
The display changed. The only recorded project function was already active before the
click. CTk Theme Builder stayed on the native path without an image or a model call.

In the [two-click run](window-sequence.md), the first gesture opened Tools. The second
opened a local window and reached `showSimbadIDsWindow` for the first time. Both crops
were reviewed independently. Each showed a single control.

The [automatic localization trial](automatic-vision.md) uses the same content approvals
without giving the reader any saved coordinates. It tests pointer feedback on a private
display and native priority with a scripted Mukade endpoint. Ordinary step 7 stays unchanged.

The [button experiment](click.md) tests whether Playwright can act on a point supplied by the model.
The [navigation experiment](navigation.md) tests three consecutive actions and a final confirmation
using a fresh screenshot after each click.
The [guided session](session.md) continues a scripted visit in the same tab. It uses accessible
buttons and an independent goal check to decide when to stop.
The [Midscene comparison](midscene.md) runs its planner on those pages and a separate Tk window.
It tests a pre-click refusal and a target that changes after approval.
The [reader comparison](midscene.md#one-planner-with-multiple-readers) keeps the agent and its
prompt template across native and visual turns. Both mixed tasks needed just one image each.
The [UI agent](agent.md) runs one direct MCP loop through Mukade on Chromium, Tkinter and GTK.
In live runs it found Save in a crop on both web and Tk while Cancel remained available by reference.
The [step 7 comparison in Kiri](step7.md) tests whether the host can link native gestures
to separate Python calls on the same Chromium and Tkinter task.
On [ConvertX in Kiri](convertx.md#open-exploration), setup reached one browser function.
The local planner reached four without a model in two runs. The final native and visual
model runs independently chose History, Select all and Account.
The three new functions all appeared on the second guided click. The report includes
two earlier visual failures and the per-click comparison with the saved browser trace.
In [one shared session](convertx.md#one-session-two-authors) the planner leased Mukade once, for
the crop, and reached the same four functions. [Bun's server](convertx.md#server-side), recorded
by an experimental preload, ran ten call sites when History opened with no browser function.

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

The run starts Modal, which is no longer used: the command waits for its
[conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal).
It needs Modal credentials and the `daodan-llm` secret containing `JANURA_LLM_API_KEY`. The client needs the Modal
Python package. On a proxy network install
`modal[api-proxy-support]` and keep the proxy environment.

```sh
DAODAN_LIVE_LLM=1 modal run benchmarks/ui-vision/modal_vision.py
```

With explicit permission for a paid attempt, append `--allow-openrouter`. This requires `OPENROUTER_API_KEY`
in the same Modal secret. A provider failure, timeout, missed call, unreadable, truncated or incorrect answer
permits one separate attempt on the same synthetic frame with `openrouter-sonnet`. Missing credentials, an
invalid capture or an MCP tool failure stop the test. The product never switches profiles.

Run and result notices contain no screenshot, code or provider text.

### Local Linux run on explicit request

Only for this synthetic fixture. Use the pinned Mukade binary (`DAODAN_MUKADE`), Node, Playwright Core
1.64.1 (`DAODAN_PLAYWRIGHT` points to the package directory), its Chromium headless shell and the Python
dependencies of Daodan. Set `PLAYWRIGHT_BROWSERS_PATH` for a nonstandard browser cache.
Choose one command. Only Mukade receives the selected key. The browser and MCP tool receive neither key.

For a paid run through `openrouter-sonnet`, supply `OPENROUTER_API_KEY` through the environment.
This command skips Janura entirely.

```sh
DAODAN_LIVE_LLM=1 python -B benchmarks/ui-vision/ui_vision.py --local-openrouter --control
```

For `janura-fast` (`janura-chat`), supply `JANURA_LLM_API_KEY` through the environment.
This command stays on Janura even if the request fails.

```sh
DAODAN_LIVE_LLM=1 python -B benchmarks/ui-vision/ui_vision.py --local-janura --control
```

With `--control`, Mukade makes two independent asks on one freshly captured frame. Both asks can incur charges.
They use the same tool, prompt and profile. The first omits `--vision` and its byte budget, so Mukade
withholds the pixels. The second enables Vision. Omit `--control` to run only the Vision trial.

## Decision rule

Score each profile separately. A pass requires successful completion on the requested profile, one round,
one successful `ui_screenshot` call that consumed the frame, and the exact six ASCII digits after trimming
outer whitespace. Reject a truncated response. A paired run also requires a valid negative control.
The tool must consume the PNG once in each ask. Only a mismatch or unreadable answer counts as a valid
negative control. A correct answer without pixels invalidates the comparison.

## Result

On 17 December 2026, 23 offline checks passed on Linux with Python 3.13.5 and MCP SDK 2.3.0.
The [22 offline tests](../../tests/test_ui_vision_benchmark.py) cover the MCP tool, simulated CLI replies,
live opt-in and key isolation for both profiles. The remaining check parsed the Modal driver. A separate local capture
with Playwright Core 1.64.1 and Chromium headless shell 1248 returned one 540 × 160 PNG. The MCP client
received the same bytes and a second request failed as intended. The Modal workspace spend limit blocked
its run before capture.

Both local pairs ran on 17 December 2026 with Mukade 0.1.8 on Linux. Each pair reused its own synthetic screenshot.
[OpenRouter](openrouter-pair.jsonl) used `anthropic/claude-sonnet-5.5` and a 7,361-byte PNG.
[Janura](paired.jsonl) used the Janura model and an 8,738-byte PNG.

| Profile | Pixels forwarded | MCP screenshot | Outcome | Seconds |
| --- | --- | --- | --- | --- |
| `openrouter-sonnet` | No | One successful call | No six-digit answer | 2.92 |
| `openrouter-sonnet` | Yes | One successful call | All six digits correct | 3.01 |
| `janura-fast` | No | One successful call | No six-digit answer | 3.10 |
| `janura-fast` | Yes | One successful call | HTTP 400 after the tool call | 2.72 |

OpenRouter passed the paired test. Janura completed the control but rejected the Vision request.
The HTTP status alone cannot identify the cause. The command below reproduces the offline checks only.

```sh
python -B -m pytest --noconftest -p no:cacheprovider tests/test_ui_vision_benchmark.py \
  'tests/test_benchmark_modal_drivers_parse.py::test_a_modal_driver_of_the_benchmarks_parses[benchmarks/ui-vision/modal_vision.py]'
```

## Limits

One correct answer establishes one observation for that route. It gives no accuracy estimate and does not
authorize screenshots or clicks in real apps, local harnesses or production integration.
The benchmark accepts no project, desktop, image path or URL from a user.
