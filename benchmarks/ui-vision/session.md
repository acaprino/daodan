# Choosing one action at a time in the submitting tab

## Question

Can the explorer hand an open tab to a configured Mukade engine and finish a task whose length
the driver does not know? What stops a stale or invented action?

## Method and decision rule

Use the existing explorer on two synthetic pages in offline Chromium. A scripted password form
opens the task in memory. The adapter exposes only the heading and explicitly allowed, unambiguous
buttons in that tab. The model receives one masked view at a time. It can select a reference or
stop. Only the host can send the selected action to Playwright. No network request from the page,
real account, screenshot, project path or external side effect is needed.

| Case | Goal | Independent checks |
| --- | --- | --- |
| Theme | Switch to dark mode | The selected theme and the visible confirmation agree |
| Reports | Save weekly delivery of reports | The saved selection and visible confirmation agree |

Require one submission, one tab throughout the handoff and exactly one trusted event on each
chosen target. Check the observed outcome after every click. Require both goals with different
action counts, within eight turns each. The model never receives an expected path, a step count
required for success, a native reference, a recorder event or the verifier's private state.
Score a request to stop without proof as incomplete. Stop on invalid proposals, stale targets,
missing evidence, uncertain delivery, repeated actions or exhausted budget. Never retry a click
after a lost response.

Use offline tests for protocol failures and repeat the two tasks with a live profile only on
explicit opt-in. Keep the two results separate. These checks do not authorize any action in a real app.

## What ran

[The fixture](session.cjs) uses Playwright routing in an offline context. The scripted form opens
the settings in the same document. The [adapter](../../daodan/core/dynamic/ui_buttons.cjs) uses
`controlsOf` from the explorer, Playwright's accessible snapshot, `getByRef` and an actionability
trial. It rejects a replaced button even when the new label and URL match. The browser observes
each trusted click on the chosen element. A separate fixture listener records the resulting
selection and checks it against the visible status.

The [host](../../daodan/core/dynamic/ui_session.py) masks a small view and calls the selected
Mukade engine without tools. Its only accepted answer names the current snapshot and an offered
button reference, or requests a stop. A fresh observation follows each acknowledged click.
The [runner](ui_guided.py) compares the trace with the fixture's events and checks that both
the initial visit and the submitting visit closed. The final trace contains no screenshot,
native reference, prompt, raw reply or form value.

## Results

On 17 December 2026 both [local runs](openrouter-session.jsonl) used Linux, Playwright Core
1.64.1, Chromium headless shell 1248 and Mukade 0.1.8 with `openrouter-sonnet`. The first
selected the benchmark profile directly. The second used the same profile via Daodan's
`DAODAN_UI_ENGINE`. Times include the scripted visit, model calls and browser shutdown.

| Case | Clicks observed in each run | Direct | Configured | Goal verified |
| --- | --- | ---: | ---: | --- |
| Theme | Dark | 8.40 s | 7.20 s | Both |
| Reports | Reports → Weekly → Save | 9.31 s | 9.61 s | Both |

Each case had one form submission. The model chose the buttons without a prescribed path or
required action count. The [offline tests](../../tests/test_ui_guided.py) also exercise a stale
button, an incorrect selection, clicks without progress, lost responses and truncated answers.
They simulate the Mukade CLI for the local harness.

## Reproduce

With the project's Python dependencies, Node, `DAODAN_PLAYWRIGHT` pointing to Playwright Core
and `PLAYWRIGHT_BROWSERS_PATH` pointing to the matching browser cache, run the offline suite with

```sh
python -B -m pytest --noconftest -p no:cacheprovider tests/test_ui_guided.py -q
```

An explicitly requested live run also needs `DAODAN_LIVE_LLM=1`, Mukade and the selected
engine's configuration. With `DAODAN_UI_ENGINE` set, use

```sh
python -B benchmarks/ui-vision/ui_guided.py --configured
```

Use `--local-openrouter` or `--local-janura` instead to select a benchmark profile explicitly.
The runner never switches providers.

## Limits

Only the fixture opts in. Standard launches never hand a page to the model. The adapter handles
plain buttons on a single document and stops on a navigation, dialog or popup. The checks cover
in-memory state and visible effects on these pages. They establish neither persistence nor a
handler in source code. Real apps still need an isolated handoff, scoped permissions and an
independent verifier for each goal. This path uses no screenshots or coordinate clicks.
