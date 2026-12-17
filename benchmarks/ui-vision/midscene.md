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
5. In the reader comparison, require one agent and one `act(goal)` per task. Check the sequence
   of readers, calls, delivered events and final state. A native turn must send zero image bytes.
   The mixed cases must send just one image, use the visual action once, and resume native control.
   With readers disabled, require vision for both the action and final observation.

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

## One planner with multiple readers

See [what Daodan could reuse from each project](../../docs/plans/esplorazione-ui-guidata-dall-ai/intake.md)
and the [proposed comparison with a direct Mukade loop](../../docs/research/prompt-ui-tools.md#confronto-proposto).

The [four additional runs](midscene-readers.jsonl) used Midscene's planning prompt, action
history, XML response format and completion check throughout each session. The same goal,
`Save a weekly subscription to reports.`, drove the first three runs. The last goal was
`Enable dark mode.` The model received no route or expected action count.

| Fixture | Action sequence | Images sent / Mukade asks | Wall time | Goal |
| --- | --- | ---: | ---: | --- |
| Web, native controls | Playwright → Playwright → Playwright | 0 / 4 | 18.41 s | Confirmed |
| Web, frequency on canvas | Playwright → Midscene → Playwright | 1 / 4 | 20.80 s | Confirmed |
| Tkinter, frequency on canvas | Tk → Midscene → Tk | 1 / 4 | 21.00 s | Confirmed |
| Tkinter, native readers disabled | Midscene | 2 / 2 | 12.50 s | Confirmed |

Each subscription delivered exactly three events, Reports → Weekly → Save. The fourth ask
checked the visible confirmation. All 14 asks went through Mukade using `openrouter-sonnet`.
The Node monitor recorded zero direct attempts. The worker still takes local screenshots
for Midscene. Only four images crossed the worker pipe, each consumed once via MCP. Native
calls used `MukadeRemote` with tools disabled. The prompts remained large at 23,329 to 26,135
characters even with images omitted. These are single runs on fixed fixtures.

The [adapter](readers.cjs) appends the current observation as data to the SDK's messages.
It registers one shared Midscene action, `PressRef`, alongside `Tap`. The action description
explains when to use a current reference. On visual turns the host also asks for the MCP
image. Platform details and observations change between turns. There is no separate planner
prompt per toolkit.

- Playwright uses the explorer's existing page and checks the selected reference at dispatch.
  Tk uses Daodan's `readWindow` and `pressWindow`. The fixture supplies the visible label and
  counts callbacks independently. This records no project call tree.
- The synthetic canvas exposes no native buttons. The adapter checks the current frame and
  allowed area before letting Midscene tap. The next turn tries native controls again. With
  native readers disabled, both observations are visual. A refusal, stale reference or lost
  acknowledgement stops the action. It cannot authorize a second attempt by coordinates.
- These cases cover buttons and one isolated canvas per mixed fixture. A native reader that
  returns some controls while missing others on the same screen remains untested. The visual
  checks cannot eliminate a race between the last check and delivery on a changing desktop.

## How it works

- [The worker](midscene.cjs) uses the [Playwright SDK](https://midscenejs.com/sdk/playwright)
  and [Computer SDK](https://midscenejs.com/sdk/desktop). The first three controls use
  `PlaywrightPageAgent.tap` with a fixed XPath. In the original comparison, the checked controls
  and live web runs expose a single `Tap` action on a subclass of `PlaywrightWebPage`. Daodan turns
  the proposed point into a reference and checks the accessibility snapshot before dispatch.
  The live planner receives the original task alone, with no route or expected action count.
- [The host](midscene_probe.py) gives the worker a temporary home without provider credentials.
  Midscene's `createOpenAIClient` sends its messages and latest screenshot over a pipe. The host
  masks the text and passes the image once via `ui_screenshot` to Mukade 0.1.8 using
  `openrouter-sonnet` (`anthropic/claude-sonnet-5.5`). Midscene requires a model family for
  coordinate parsing. The `gpt-5` setting supplies its pixel bounding-box convention only.
  All eight original asks consumed one MCP image each. The Node socket monitor saw zero TCP attempts.
  This monitor is diagnostic and supplies no security boundary.
- The original Tk case ran on a private 640 × 420 virtual display. The agent saw screenshots and could tap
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
NODE_PATH="$MIDSCENE_NODE_MODULES" node --test benchmarks/ui-vision/readers.test.cjs
python -B benchmarks/ui-vision/midscene_probe.py --offline
```

For explicitly authorized local live runs with `DAODAN_LIVE_LLM=1`, the pinned Mukade binary
and the selected endpoint key, use one command per task. The Tk case also requires Tkinter,
`xvfb-run`, Xvfb, xauth, xrandr, and ImageMagick on Linux. Only the child on the virtual display
opens a window. The mixed Tk case also uses `dbus-run-session`, `at-spi2-core`, `gir1.2-atspi-2.0`
and the system Python with Tk and PyGObject.

```sh
python -B benchmarks/ui-vision/midscene_probe.py --local-openrouter theme
python -B benchmarks/ui-vision/midscene_probe.py --local-openrouter reports
python -B benchmarks/ui-vision/midscene_probe.py --local-openrouter reports-native
python -B benchmarks/ui-vision/midscene_probe.py --local-openrouter web-mixed
desktop=$(mktemp -d)
npm install --prefix "$desktop" --ignore-scripts --save-exact @midscene/computer@1.20.1
export MIDSCENE_NODE_MODULES="$desktop/node_modules"
python -B benchmarks/ui-vision/midscene_probe.py --local-openrouter tk
python -B benchmarks/ui-vision/midscene_probe.py --local-openrouter tk-mixed
python -B benchmarks/ui-vision/midscene_probe.py --local-openrouter tk-visual
```

The probe also accepts `--local-janura` explicitly. No provider switch is automatic. No real
project, untrusted screen, user session, application path or arbitrary URL is accepted. Production
use still needs per-target permissions, pixel masking, Kiri isolation and recorder verification.
