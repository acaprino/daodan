# Can Midscene guide a session opened by Daodan?

## Decision rule

Test the published Midscene 1.20.1 packages as external dependencies, with no change to their
source. Use the same offline Chromium, scripted form, goals and independent checks as the
[guided session](session.md). Separate the following results.

1. Reuse the page handed off by the explorer. Require one form submission, the original document
   and context throughout the handoff, the scripted press still counted once and both visits closed.
2. Run an allowed tap and a refused tap on the same kind of page. Require one trusted event on
   the allowed button and zero events on refusal. Also change a target to test whether an
   approval remains bound to the same control at dispatch.
3. For each live goal run the agent's own planner. Use the selected Mukade profile for every
   model request. The browser worker receives no key. Forbid direct network calls. Compare agent
   steps with the independent event list and the final UI and fixture state. A claimed success,
   a wrong target or a missing event cannot pass. Record failures as well as successes.
4. A separate native smoke test may use a synthetic Python Tk window on a private virtual X display.
   Never access the operator's display. Score it independently from the web cases.

Do not recommend replacing the current executor if a denied or stale target can receive a click.
Only a test on the named fixture counts. Do not generalize to other toolkits or real applications.

## Result

The [eight records](midscene-results.jsonl) cover five offline controls and three live tasks on
Linux on 17 December 2026. **Keep Daodan's checked click.** The stock web executor clicked a
replacement button when the original control disappeared. The same change caused the checked
executor to refuse the stale reference. The planner remained usable without a fork.

| Web control with no model | Expected effect | Observed |
| --- | --- | --- |
| Stock tap on Dark | One click | Dark received one trusted click |
| Refuse in `beforeInvokeAction` | No clicks | Refused, no clicks |
| Replace Dark with Other after checking the target in that hook | No clicks | **Other received a trusted click** |
| Daodan executes the selected tap | One click | Dark received one trusted click |
| Repeat the replacement with Daodan executing | No clicks | `stale`, no clicks |

The replacement was deliberate. The hook checked the element under the point, then the fixture
replaced it just before the hook returned. The stock tap used the approved coordinates. A hook
can veto a specific action, but it does not bind that point to an element until dispatch.

| Live task | Observed actions | Mukade asks | Wall time | Goal |
| --- | --- | ---: | ---: | --- |
| Web, theme | Dark | 2 | 18.88 s | Confirmed |
| Web, reports | Reports → Weekly → Save | 4 | 29.41 s | Confirmed |
| Python Tk 8.6 on Xvfb | Dark | 2 | 12.65 s | Confirmed |

For each web case, the initial visit and the submitting visit closed, the document stayed the
same during handoff and the form was submitted once. The existing [text-based runs](openrouter-session.jsonl)
took 17.71 s and 16.81 s in total for the two web goals, four asks each. Midscene took 48.29 s
and six asks, including the final screenshots. Its web prompts ranged from 23,782 to 25,859
characters, above the proposed 20,000-character budget. These are separate runs of small tasks.
Times include startup and network latency. An ask can include multiple provider requests.

## How it works

- [The worker](midscene.cjs) uses the [Playwright SDK](https://midscenejs.com/sdk/playwright)
  and [Computer SDK](https://midscenejs.com/sdk/desktop). The first three controls use
  `PlaywrightPageAgent.tap` with a fixed XPath. The checked controls and live web runs expose
  a single `Tap` action on a subclass of `PlaywrightWebPage`. Daodan turns the proposed point into
  a reference from its current view and checks the accessibility snapshot before dispatch.
  The live planner receives the original task alone, with no route or expected action count.
- [The host](midscene_probe.py) gives the worker a temporary home without provider credentials.
  Midscene's `createOpenAIClient` sends its messages and latest screenshot over a pipe. The host
  masks the text and passes the image once via `ui_screenshot` to Mukade 0.1.8 using
  `openrouter-sonnet` (`anthropic/claude-sonnet-5.5`). Midscene requires a model family for
  coordinate parsing. The `gpt-5` setting supplies its pixel bounding-box convention only.
  All eight asks consumed one MCP image each. The Node socket monitor saw zero TCP attempts.
  This monitor is diagnostic and supplies no security boundary.
- Tk ran on a dedicated 640 × 420 virtual display. The agent saw screenshots and could tap
  inside the two synthetic buttons. The test read the Tk callback and confirmation text.
  It did not use AT-SPI or OCR. This checks one static Tk window only. There was no desktop
  replacement test, focus change, modal dialog, other toolkit or real application.

## Reproduce

Use the [guided session prerequisites](session.md#reproduce) and Node 24.22.3. Install the MIT
packages in temporary directories outside the checkout with installation scripts disabled.
The benchmark changes no product dependencies. The Python tests need no Midscene installation.

```sh
python -B -m pytest --noconftest -p no:cacheprovider tests/test_midscene_probe.py -q
web=$(mktemp -d)
npm install --prefix "$web" --ignore-scripts --save-exact @midscene/web@1.20.1 playwright@1.64.1 @playwright/test@1.64.1
export MIDSCENE_NODE_MODULES="$web/node_modules"
python -B benchmarks/ui-vision/midscene_probe.py --offline
```

For explicitly authorized local live runs with `DAODAN_LIVE_LLM=1`, the pinned Mukade binary
and the selected endpoint key, use one command per task. The Tk case also requires Tkinter,
`xvfb-run`, Xvfb, xauth, xrandr, and ImageMagick on Linux. Only the child on the virtual display
opens a window.

```sh
python -B benchmarks/ui-vision/midscene_probe.py --local-openrouter theme
python -B benchmarks/ui-vision/midscene_probe.py --local-openrouter reports
desktop=$(mktemp -d)
npm install --prefix "$desktop" --ignore-scripts --save-exact @midscene/computer@1.20.1
MIDSCENE_NODE_MODULES="$desktop/node_modules" python -B benchmarks/ui-vision/midscene_probe.py --local-openrouter tk
```

The probe also accepts `--local-janura` explicitly. No provider switch is automatic. No real
project, untrusted screen, user session, application path or arbitrary URL is accepted. Production
use still needs per-target permissions, pixel masking, Kiri isolation and recorder verification.
