# ConvertX after account setup

[UI experiments](README.md) · [Agent](agent.md) · [Python recorder](step7.md)

**The local planner reached four browser functions across three routes without a model.**
The two final Mukade runs reached the same functions. They opened History, checked Select all
on an empty list and opened Account. Only the checkbox added browser functions. In one shared
session the planner [leased the model once](#one-session-two-authors), for the crop, and reached
the same four with half the model calls.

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
pending, which now close as known routes. The [hybrid arm](#one-session-two-authors) switches
from this planner to Mukade and back within one session.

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

## One session, two authors

The `hybrid` arm runs one [session](ui_agent.py) with one memory, one history, one gesture budget
(`ACTIONS`, 40) and one clock. The planner presses every control it can choose. It lends the
session to Mukade only on a screen where it cannot choose: a crop the native reader cannot read
(`visual_gap`) or a screen with only abort actions (`abort_only`). The lease ends at the first view
with a recommended native reference (`handed_back`), after `TURNS` calls, on a refused call or on
circling without new states. A model call after the hand back presses nothing and fails the lease
(`late_calls`). Each gesture records who chose it. In `hybrid` the [driver](convertx.cjs) withholds
only the header links it offers as a crop, a partial reader, and keeps the rest of the page native.

[Results](convertx-hybrid-kiri.jsonl), 17 December 2026: one fresh Modal VM and Kiri container per
row, Kiri 0.3.2, the pinned Mukade. The model arms answered from the [scripted endpoint](scripted.py)
through Mukade (`--offline`): they test the session and the protocol, not a model's judgement.

| Arm | Gestures by | Verified presses incl. setup | Routes | Browser functions | States, edges | Pending at the end | Closure | Model calls | PNG bytes | Seconds |
| --- | --- | ---: | ---: | ---: | --- | --- | --- | ---: | ---: | ---: |
| `script` | Driver | 1 | 1 | 1 | — | — | — | 0 | 0 | 30 |
| `frontier` | Planner 3 | 4 | 3 | 4 | 4, 3 | 0, two known routes | `complete` | 0 | 0 | 36 |
| `native` | Model 4 | 5 | 3 | 4 | 4, 4 | 0, one known route | `complete` | 5 | 0 | 36 |
| `fallback` | Model 4 | 5 | 3 | 4 | 4, 4 | 0 | `complete` | 6 | 1,788 | 48 |
| `hybrid` | Planner 2, model 1 | 4 | 3 | 4 | 4, 3 | 0, one known route | `complete` | 3 | 1,788 | 44 |

All four guided arms reached the same four mapped functions and were `confirmed` on the app's own
log. The hybrid session leased the model once (`visual_gap`, three calls, `handed_back`): the model
read the crop and pressed a header link by point, then the planner took the session back, checked
Select all and opened the remaining route. It used half the model calls of `fallback`. The model arms pressed once more than the planner
for no new function. The earlier frontier runs left two entries pending: the Account links of screens
left behind. They now close as `known_route` (`presumed_duplicate`), so `pending` is zero.

Code intervals are no longer one bucket. In every guided arm one press executed new browser functions
(`verified`, Select all) and the others executed none: recorded and empty (`empty`), never missing
(`absent`). Those empty presses ran code on the server: with its recorder every interval is
`verified` ([Server side](#server-side)). Each new page now samples its own idle coverage before its
first guided press.

The live arms on `janura-fast` failed on 17 December: three rows, `engine_failed` for `native` and
`fallback`, `blocked` for `hybrid`, no model call. From a Modal sandbox of the same image the gateway
did not accept a TCP connection within 90 seconds, and Mukade reported that the provider did not answer
in time. Those rows say `missing_reply` because the probe then dropped Mukade's failure object; it now
keeps its fixed kind (`engine_timeout`). The live `hybrid` row says `closure: complete`: that was a
defect, since the only action left was the crop nobody read. A stopped session with nothing pending
now closes with its stop cause (`blocked`). On 18 December the gateway still refused a TCP connection
from Modal.

The same three arms ran live on 18 December with `openrouter-sonnet`, a paid profile, at the owner's
request: one fresh VM and Kiri container per arm, the session and Mukade in the second sandbox that
holds the key. The seconds here count only that sandbox, from the first view of the app, so they do
not compare with the table above, which includes preparation. No server recorder ran (`--server`
off), so three intervals say `server_intervals_missing`.

| Arm | Gestures by | Verified presses incl. setup | Routes | Browser functions | States, edges | Pending | Closure | Model calls | Tokens in, out | PNG bytes | Seconds |
| --- | --- | ---: | ---: | ---: | --- | --- | --- | ---: | --- | ---: | ---: |
| `native` | Model 3 | 4 | 3 | 4 | 4, 3 | 0 | `complete` | 4 | 7,981, 342 | 0 | 12 |
| `fallback` | Model 3 | 4 | 3 | 4 | 4, 3 | 0 | `complete` | 5 | 12,487, 516 | 1,788 | 13 |
| `hybrid` | Planner 2, model 1 | 4 | 3 | 4 | 4, 3 | 0 | `complete` | 3 | 6,891, 309 | 1,788 | 11 |

All three were `confirmed` on the app's own log and reached the same four functions as the offline
arms. The real model pressed one control fewer than the scripted endpoint and chose no gesture without
a new state. The hybrid session leased it once, as offline (`visual_gap`, three calls, `handed_back`):
the model read the crop, pressed the header link by point and gave the session back. It spent 0.55 of
the input tokens of `fallback` and 0.86 of `native`. One run per arm on one app: the order holds for
this case only, and a run on `janura-fast` remains to be measured.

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

Without `--server` the Bun server is not recorded: each guided press keeps a `call_tree_not_recorded`
gap. ConvertX runs here without steps 1 to 6, so no control maps to a static entry point. The
[hybrid tests](../../tests/test_ui_hybrid.py) show how a route bound by step 6 (`link_types.join`)
or a joined handler changes the next recommendation when that mapping exists.

## Server side

With `--server` the [preload](bun_serve.cjs) runs in Bun's served process inside Kiri, beside a
staged copy of Daodan's own Bun recorder. Between the driver's two marks it keeps the call sites:
callers only, never a callee or a handler. The product records Bun only under `bun test`, so this
remains an experiment. The preload is named on the app's command line. Through `BUN_OPTIONS`,
Bun 1.4.4 printed its script list and exited: the two failed `frontier` rows and the `script` row
that showed why are kept.

| Press | New browser functions | Server call sites | New server locations |
| --- | ---: | ---: | ---: |
| Submit setup | 1 | 33 | — |
| History | 0 | 10 | 5 |
| Select all | 3 | 0 | 0 |
| Account | 0 | 4 | 1 |

Opening History executes no browser function and ten server call sites. A browser-only measure
records that press as empty. The explorer now hands the pilot the file and line of each server
site with the browser locations. Without an index, the session counts them as `server:file:line`,
apart from browser locations, and the probe compares each side with the app's own report. With
the recorder, every guided interval in all four arms was `verified`. The first four server rows
failed `evidence_mismatch`: the probe's own check rejected the new field. They stay recorded.
A server site is a caller. Naming the route handler it reached still needs the snapshot and
step 6. Server activity between the marks that belongs to no press is not subtracted yet.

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

The arms of [One session, two authors](#one-session-two-authors) and [Server side](#server-side)
ran on Modal through [`modal_kiri.py`](modal_kiri.py), one VM per arm. It appends every row to
`convertx-hybrid-kiri.jsonl`. With `--live`, the session and Mukade run in a second sandbox that
holds the `daodan-llm` secret, and the client carries the driver's JSON lines between the two.

```sh
modal run benchmarks/ui-vision/modal_kiri.py --arms script,frontier,hybrid
modal run benchmarks/ui-vision/modal_kiri.py --arms native,fallback
modal run benchmarks/ui-vision/modal_kiri.py --arms frontier,native,fallback,hybrid --server
modal run benchmarks/ui-vision/modal_kiri.py --arms native,fallback,hybrid --live janura-fast
modal run benchmarks/ui-vision/modal_kiri.py --arms native,fallback,hybrid --live openrouter-sonnet
```

[Negative controls](../../tests/test_ui_convertx.py) cover missing observations and false
successes. With `DAODAN_PLAYWRIGHT` set, [the gesture test](../../tests/ui_gestures.test.cjs)
also checks that the second press starts at the current page. The experiment leaves
agent guidance and image sharing off in ordinary analyses.
