# From a native click to a Python call in Kiri

[UI experiments](README.md) · [Agent](agent.md) · [Step 7](../../docs/architecture/steps/07-run-and-observe.md)

**Does the host recover the right function for each press?** The [fixture](step7_fixture.py)
offers a weekly subscription on a web page and in a Tk window. Both call the same Python
functions. The [driver](step7.cjs) starts the app once per run. Each comparison uses a
fresh container and application state.

## Decision rule

- With `--baseline`, run the ordinary script. Expect only the form submission on the web.
  The Tk batch starts with News, which replaces the initial buttons. Neither run should save.
- With `--offline`, use the real Mukade CLI and [MCP session](agent.md) with a deterministic
  [chat endpoint](scripted.py). Expect one snapshot, then Reports → Weekly → Save, one
  event per press, visible confirmation, a valid tool trace, `DONE` and zero images.
- Require two closed browser visits, a single submission, one matching POST per press
  and a distinct interval for each. On Tk require the initial window reading and an
  answered startup interval containing `initial` alone among the four functions below.
- Reject missing intervals and client-supplied joins. After [step 7](../../daodan/core/dynamic/app.py)
  records the exploration, read back each call from `fixture.py::change` with its reference ID.
  The destination must match exactly one expected function. A visible success alone fails.

| Event | Web | Tk |
| --- | --- | --- |
| Start | `initial` during form submission | `initial` at startup |
| Reports | `choose_reports` | `choose_reports` |
| Weekly | `choose_weekly` | `choose_weekly` |
| Save | `save_reports` | `save_reports` |

## Results

[Four runs](step7-kiri.jsonl) in a Linux VM on Modal, 17 December 2026. Kiri 0.3.2,
Mukade 0.1.8, Playwright Core 1.64.1 with Chromium headless shell 1248 and a private Xvfb
display for Tk. The two baselines stopped before saving. Both guided runs saved and
recovered all three expected calls. In the file, `baseline` measures the ordinary script,
`scripted` names the simulated chat endpoint and `passed` checks the respective prediction.

The driver and Python recorder run inside Kiri. Mukade and the temporary MCP server run
on the host. A bounded stdin/stdout channel carries views, actions and receipts. The
container returns named files separately. The host checks and joins them against a
snapshot of the fixture. The app supplies a private event log for independent evaluation.
This experiment measures the integration on known controls. The [ConvertX comparison](convertx.md)
tests a live model and a visual action on a real app, measuring the browser side only.
Background activity and the ordinary pipeline's model policy remain open.

## Reproduce

On a supported Kiri host with Daodan's dependencies and the [pinned Mukade CLI](agent.md#reproduce),
run from the repository root.

```sh
for surface in web tk
do
  python -B benchmarks/ui-vision/step7_probe.py --kiri --baseline "$surface"
  python -B benchmarks/ui-vision/step7_probe.py --kiri --offline "$surface"
done
node --test tests/ui_gestures.test.cjs
```

The [probe](step7_probe.py) accepts just these two fixtures. `--kiri` requires Daodan's
engine. An unavailable engine ends the run. The separate `--local` mode is for an explicitly
authorized fixture check on Linux with the same browser and window tools installed.
`--configured` uses the selected Mukade profile under the [live conditions](agent.md#reproduce).
The saved Kiri results use no real model or API credentials.
