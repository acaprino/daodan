# ConvertX after account setup

[UI experiments](README.md) · [Agent](agent.md) · [Python recorder](step7.md)

**The local planner reached four browser functions across three routes without a model.**
The two final Mukade runs reached the same functions. They opened History, checked Select all
on an empty list and opened Account. Only the checkbox added browser functions.

## Open exploration

The [eight results](convertx-open-kiri.jsonl) cover setup, five model runs and two local
planner runs on 17 December 2026. Each used a fresh Kiri container. Both `native` and
`fallback` used Mukade 0.1.8, the selected `openrouter-sonnet` profile and one shared goal.

> Explore the application, discover new features, and avoid repeating actions already taken.

| Prompt | Reader | Routes | New browser locations per guided click | PNG bytes | Outcome |
| --- | --- | ---: | --- | ---: | --- |
| No model | Script | 1 | No guided clicks | 0 | Baseline verified |
| Original | Native | 3 | 0, 3, 0 | 0 | Confirmed |
| Original | Visual first | 3 | 0, 3, 0 | 1,788 | Protocol error |
| Original | Visual first | 2 | 0, 3 | 1,788 | Stale request blocked |
| Sequential calls explicit | Visual first | 3 | 0, 3, 0 | 1,788 | Confirmed |
| Sequential calls explicit | Native | 3 | 0, 3, 0 | 0 | Confirmed |
| No model | Frontier, run 1 | 3 | 0, 3, 0 | 0 | Confirmed |
| No model | Frontier, run 2 | 3 | 0, 3, 0 | 0 | Confirmed |

In `frontier`, [the session](ui_agent.py) takes the first recommended native reference,
checks the receipt and recomputes the next move. It stops when the only choices require
an abort or visual action. The trace lists local session operations in `tools`. Neither
run started an MCP server, invoked a model or shared pixels. Both left two ledger entries
pending. Switching from this planner to Mukade mid-session remains future work.

Both original visual runs failed the tool count check. The second returned eight calls
across seven rounds. The revised shared instructions require waiting for a fresh result
after every call and using only the latest identifiers. The final visual run used five
calls over five rounds. The final native run used four. One pair gives no reliability estimate.

The [driver](convertx.cjs) offers eligible same-origin controls, without naming the desired
action. In `fallback` the first view withholds native controls and offers a lossless crop
of the header links. After a successful point click it returns to native references.
Both final model runs visited four GUI states. One entry in the visual ledger and two in the
native ledger remained pending in earlier states. A confirmed run verifies the measured
path. It does not imply exhaustive exploration.

## Earlier directed runs

[Recorded runs](convertx-kiri.jsonl), 17 December 2026. One fresh Kiri container per row.
The two live sessions used Mukade 0.1.8 with the selected `openrouter-sonnet` profile.

| Mode | Verified presses including setup | History opened | Select all checked | Browser functions | MCP rounds | PNG bytes sent |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| `script` | 1 | No | No | 1 | 0 | 0 |
| `native` | 3 | Yes | Yes | 4 | 3 | 0 |
| `fallback` | 3 | Yes | Yes | 4 | 4 | 1,083 |

Both live runs recorded on 17 December (`convertx-kiri.jsonl`) used a predetermined two-step
goal (`Open History and check Select all once on the empty Results list. Never delete or
convert anything.`) and a single permitted control per step.

## What counts

The [ordinary explorer](../../daodan/core/dynamic/explore.cjs) measures V8 precise coverage
around each press and removes functions seen while idle. The app builds its client with
linked source maps. For this pinned revision, count distinct file and line pairs at these
function starts, including the anonymous callback. The [probe](convertx_probe.py) fails
on missing, unexpected or misattributed calls.

| Press | Mapped source | Function |
| --- | --- | --- |
| Submit setup | [public/script.ts L141](https://github.com/C4illin/ConvertX/blob/6c4e3eca96b831efae1932bcd77bc9914e514bd4/public/script.ts#L141) | `updateSearchBar` |
| History | No additional function | Same-origin navigation to `/history` |
| Select all | [public/history.ts L45](https://github.com/C4illin/ConvertX/blob/6c4e3eca96b831efae1932bcd77bc9914e514bd4/public/history.ts#L45) | `change` listener |
| Select all | [public/history.ts L39](https://github.com/C4illin/ConvertX/blob/6c4e3eca96b831efae1932bcd77bc9914e514bd4/public/history.ts#L39) | `updateDeleteButton` |
| Select all | [src/helpers/historySelection.ts L1](https://github.com/C4illin/ConvertX/blob/6c4e3eca96b831efae1932bcd77bc9914e514bd4/src/helpers/historySelection.ts#L1) | `selectionState` |

After each guided press, the pilot copies only the source, line and count to the host.
The host compares the set of mapped locations for each individual press with the saved
report. Swapping the intervals fails this check even when totals agree. The model
receives no source locations. A recorded empty set differs from a missing interval.

Bun server calls remain unverified. Each guided press retained a `call_tree_not_recorded`
gap. The script has no guided intervals to check. ConvertX currently has no mapping from
controls to static entry points. The [Python snapshot test](../../tests/test_ui_memory_and_planner.py)
demonstrates how newly observed code changes the next recommendation when that mapping exists.

## Decision rule

1. Require one successful setup, an arrival with same-origin links, no failed press, all
   visits closed and a final SQLite count of one user, one job and zero filenames. Inspect
   only counts after shutdown. The script passes if it stops at the expected baseline.
2. For open-ended guidance, exclude external origins, downloads, new tabs, links with queries
   or fragments, known sign-out paths, file inputs and form submissions after setup.
   Require zero repeated `(page, role, name)` actions, no self-navigation, at least two
   distinct routes visited and at least three additional mapped client functions beyond the
   setup baseline, with a single trusted click per gesture.
3. Require clean channel closure and matching browser locations for every guided press.
   The local planner must finish with no model or images. For model runs require one tool
   per round, final `DONE`, and either zero images
   (`native`) or one navigation-bar PNG (`fallback`). For the visual gesture recheck the crop
   bounds and pixels locally before delivery. No form values, URLs with query strings, source
   files or full screenshots are part of the model request.

## Reproduce

Use a Linux Modal VM with Daodan's Kiri engine, the [pinned Mukade CLI](agent.md#reproduce)
and the [ConvertX revision](../../examples/convertx/source.json). Keep the archive outside
the checkout. The probe checks its SHA-256 before extraction. It installs Bun, installs the
locked dependencies, builds CSS and client scripts and runs the app and browser inside
Kiri only. No external conversion tools are needed. The measured runs used Kiri 0.3.2,
Bun 1.4.4 and Playwright Core 1.64.1 with Chromium headless shell 1248. There were no
additional network approval requests.

```sh
rev=6c4e3eca96b831efae1932bcd77bc9914e514bd4
archive=$(mktemp)
curl -fLsS "https://codeload.github.com/C4illin/ConvertX/tar.gz/$rev" -o "$archive"
python -B benchmarks/ui-vision/convertx_probe.py script "$archive"
python -B benchmarks/ui-vision/convertx_probe.py frontier "$archive"
```

For live runs, select a permitted remote profile in `DAODAN_UI_ENGINE`, provide its key
to the Mukade host and opt in with `DAODAN_LIVE_LLM=1`. The two commands below can incur
charges. The fallback command authorizes sharing the navigation crop for this fixture.
In the recorded runs a private pipe relayed the same JSON lines between the VM and
Mukade on a separate host. The provider key stayed on the Mukade host.

```sh
python -B benchmarks/ui-vision/convertx_probe.py native "$archive"
python -B benchmarks/ui-vision/convertx_probe.py fallback "$archive"
```

[Negative controls](../../tests/test_ui_convertx.py) cover missing observations and false
successes. With `DAODAN_PLAYWRIGHT` set, [the gesture test](../../tests/ui_gestures.test.cjs)
also checks that the second press starts at the current page. The experiment leaves
agent guidance and image sharing off in ordinary analyses.
