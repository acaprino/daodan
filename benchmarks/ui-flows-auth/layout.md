# What a press moves, covers or replaces

[UI edges and access](README.md) · [Backlog](../../docs/backlog.md) · [The reviewer that reads the source](../review-recall/interface-layers.md)

## Status

Stopped on 23 December 2026: the measure is exact and repeats, but on one project of four it costs more than its rule
allows ([result](#eighteen-projects-rules-2-to-5-it-does-not-hold)). The product is unchanged.

## Question

When the exploration presses a control, can it record which of the other controls moved, ended up behind something or
were drawn again, exactly enough and often enough to help the reviewer of layers, placement and redraw?

The record is a clue, never a defect: a section that opens is meant to push what follows.

## Component

| Part | Code |
| --- | --- |
| The exploration that presses controls | [`explore.cjs`](../../daodan/core/dynamic/explore.cjs) |
| The measure tried | [`layout.cjs`](layout.cjs), outside the product: [the rule did not hold](#eighteen-projects-rules-2-to-5-it-does-not-hold) |
| The copy of the explorer that carries it | [`layout_driver.py`](layout_driver.py) |
| The rule on the projects | [`layout_rule.py`](layout_rule.py) |

**Example.** In a shop the person presses "Check the address" and a warning appears above the switch "Gift wrap", which
drops by 48 px. Daodan notes on that press that "Gift wrap" moved by 0 and 48 px. It does not say that this is wrong:
the reviewer reads the note beside the source and decides.

## Method

The controls are those the explorer already reads from Playwright's accessibility tree. Right before a press and once
the page is still again, one read in the page takes for each of them:

- **Position**: the corner of its box in the viewport, in CSS pixels.
- **What is in front**: the element the browser gives at its centre. Unknown where the centre is out of the viewport.
- **Identity**: the element itself, held from before the press, not another one with the same role and name.

A press then has a clue for each control that:

| Clue | Meaning |
| --- | --- |
| `moved` | The same element is 1 px or more away. A control that only followed the scrolling of the page is not listed: the press says how far the page scrolled |
| `covered` | It was in front at its centre and another element now is |
| `gone` | It is no longer shown and nothing new took its role and name |
| `replaced` | A new element took its role and name, so what the old one held (focus, typed text) can be lost |

What moves by itself is left out: each page is read twice before its first press, and a control that changed meanwhile
is `restless` for all its presses.

**Cases**

1. **A page of pairs** written for this trial: for each clue a change with a known answer and a correct case that looks
   like it.
2. **Known defects of Daodan's own pages**, built on Sigrid: the screens that
   [PR 193](https://github.com/acaprino/daodan/pull/193) corrected, on the commit before it and on its merge. Three of
   its defects follow a press: the branch field that pushes the switch, the last "Mostra altri" that takes the button
   away, and the copy button of the site. The others follow no press of the exploration.
3. **Projects without Sigrid**, in Daodan's container through the product's path: the ten UI projects of
   [the UI measure](README.md#corpus), each twice, each run in a machine of its own. The first version of this page
   named five of them as already explored, and that was wrong for `sveltekit-realworld`, which [did not
   start](README.md#ui-edges). Corrected on 23 December 2026, before any project was run: all ten leave nothing to
   choose. Only four of them were explored on 11 December (`healthchecks`, `saaskit-deno`, `qwik-city-movies`,
   `flower`), which is the least the rule needs: with one fewer and none of the others started, the run decides nothing.

## Decision rule

Written on 23 December 2026, before the measure was run on any case.

1. **Exact on known answers.** On the page of pairs it gives every expected answer, distances within 1 px, and nothing
   else. On the pages of Daodan it reports the three defects on the commit before and none of them on the merge.
2. **It agrees with Playwright.** On the projects, for the controls whose Playwright reference outlives the press, the
   distance is that of Playwright's own boxes within 1 px in at least 99 % of the readings. Playwright's trial click
   refuses at least nine in ten of the controls called `covered`, because something else would take the click.
3. **It repeats.** Of the presses that both runs of a project made, at least 90 % have the same clues, in at least
   three quarters of the explored projects.
4. **It says something, and not always.** In at least three explored projects, and at least half of them, 10 % or more
   of the presses that stay on the page have a clue. In at least half of the explored projects fewer than half of those
   presses do: a clue on every press would point at nothing.
5. **It costs little.** In every explored project the measure takes at most 10 % of the time of the presses, and fails
   by itself on at most 1 % of them.

A project is **explored** here with at least ten presses that stay on the page. Rules 2 to 5 decide only with four
explored projects. When every rule holds, the record enters step 7 as a field of the press in
`observed-controls.json`, with no edge and no finding. When one fails, the product stays as it is and this page keeps
the figures.

How its words are read, written on the same day after cases 1 and 2 and before any project was run:

- A press **stays on the page** when the address and the document are the same. One that loads the page again has
  nothing to compare.
- A project's figures are those of its two runs together, on the app with the most presses. It is explored with ten such
  presses in each run.
- **The same clues** are the same counts and the same examples, distances within 1 px. A press whose measure failed
  repeats nothing.
- Rule 2 adds up the readings of all the explored projects. Playwright gives whole pixels, so its distance and the
  measure's can differ by 1 px for the rounding alone. At most three covered controls of a press are asked about, once
  the explorer has finished with the page, and only while they are still covered. Without a covered control on the
  projects its second half rests on the page of pairs, and the result says so.
- **The time of the presses** is all that the exploration spends on them, the page loaded again for each one and the
  presses that then failed included, without the measure and without the check of rule 2. The share of the gesture alone
  is reported beside it and decides nothing.

### Eight more projects

Written on 23 December 2026, after the first ten and before any of these was run. The owner chose to widen the trial with
the same rule, whose thresholds do not change.

- **How they are chosen.** By what the hand-written corpus says of each project, never by what Daodan or this measure
  gave: the project itself declares a start of a web interface that is not its documentation, and that start needs no
  required variable, no service and no cluster. No interface of the project has a login or opens in a window or on a
  phone. Those with the fewest modules come first, then the alphabet: less to install, so more of them start.
  [`layout_corpus.py`](layout_corpus.py) reads the corpus and prints the list.
- **The eight**: `fastapi-forge`, `hexapod-simulator`, `streamlit-uber-pickups`, `leptos-start-axum`,
  `tilt-example-microservices`, `kotaemon`, `radix-themes`, `zustand`. One that does not start is not swapped for the next.
- **What decides.** Rules 2 to 5 on all eighteen projects together, the three already explored included. If they hold,
  the record enters step 7. If one fails, or fewer than four projects are explored, the trial ends there and the product
  stays as it is.

## Result

### Known answers (rule 1): it holds

Measured on 23 December 2026 with Playwright 1.64.1 and Chromium 1243 (the product uses 1248).

- **Page of pairs**: 28 answers of 28, and nothing else. Playwright's boxes agree on 60 readings of 60 and its trial
  click refuses 6 covered controls of 6. The twelve broken versions of the measure (`BROKEN` in
  [`layout_driver.py`](layout_driver.py)), one for each thing it takes care of, are each caught by at least one case.
- **Daodan's pages**:

| Press | Before PR 193 | On its merge |
| --- | --- | --- |
| "Verifica accesso" in the branch field | The switch below moves by 101.9 px | It stays. The pressed button still moves by 21 px and "Richieste" by 1 px sideways, on both sides: their text changes |
| The last "Mostra altri risultati" | The pressed button is `gone` | It stays in sight, as a `replaced` one |
| The copy button of the site | Nine controls move by 57.6 px | No clue |

None of the three defects is on the merge. The `replaced` there is true and harmless: on a mouse click the button is
drawn again when it turns off, and the focus goes to the new one. It shows why the record is a clue and not a defect.

- **Cost**: the first version added 16.1 % to the presses of the page of pairs, more than rule 5 allows. It now asks the
  page once instead of twice, about frames only where there are any, and does not wait for what never stops: about 5 %.
  The limit of rule 5 was not touched.
- **An independent reading** of the trial before the full run found nine faults, all corrected. The worst two would have
  compared different presses with each other and could have lost runs already paid. A first pair of runs of `flower`,
  started before the corrections, is a rehearsal and is not in the figures. It pressed nothing: the harness no longer
  saw the network questions of an analysis, so the image of the app was never fetched. That is corrected too.

### The first ten projects: not decided

Measured on 23 December 2026 on Daodan `4e791ef`, asked for by the owner: ten projects, twenty machines, 2.3 hours of
machine. **Three projects are explored and the rule needs four, so it decides nothing
and the product stays as it is.**

| Project | Presses, two runs | Stay on the page | In both runs | Same clues | With a clue | Cost | What stops it |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `astro-paper` | 263 | 52 and 53 | 52 | 100 % | 65 % | 2.2 % | |
| `flower` | 219 | 82 and 83 | 29 | 100 % | 54 % | 3.6 % | |
| `healthchecks` | 600 | 42 and 13 | 7 | 100 % | 7 % | 5.3 % | |
| `sveltekit-realworld` | 32 | 6 and 6 | 6 | 100 % | 33 % | 6.1 % | its home answers 500 |
| `saaskit-deno` | 100 | 3 and 3 | 3 | 100 % | 0 | 4.1 % | its links load another page |
| `qwik-city-movies` | 36 | 0 | | | | 16.6 % | its links load another page |
| `convertx` | 2 | 0 | | | | 9.8 % | the login, after one press |
| `solid-hackernews`, `spring-petclinic`, `streamlit-llm-examples` | 0 | | | | | | no app to explore |

- **What the three explored projects say of each rule**, which is not a decision:
  - Rule 2: Playwright agrees on 10,463 boxes of 10,463 and refuses 72 covered controls of 72.
  - Rule 3: every press made in both runs has the same clues.
  - Rule 4 does not hold: two projects have a clue on 10 % of the presses, not three, and on both it is on more than
    half of them.
  - Rule 5: at most 5.3 % of the time, and no failure on 1,252 presses of the ten projects.
- **Read by hand, the clues are true and mostly say what everybody expects.** In `flower` they are the three choices of
  the theme menu that go away with the menu. In `healthchecks` they are the sign-up and password windows over the nine
  controls of the login page. In `astro-paper` most are Astro's own development toolbar, which rises by 40 px and covers
  what is below it: it belongs to the framework, not to the site. The one that a reviewer could use is there too: a link
  to the page one is already on draws again all its 18 to 30 controls.
- One more explored project does not settle rule 4 by itself: with four, it needs a clue on 10 % to 50 % of its presses.

### Eighteen projects (rules 2 to 5): it does not hold

The [eight more](#eight-more-projects) were measured on 23 December 2026 on Daodan `4d45a6a`: sixteen machines, 1.8
hours of machine. File, with the ten: [`layout.json`](layout.json). One of the eight is explored, which makes four, so
the rule decides. **Rule 5 fails: on `radix-themes` the measure takes 10.7 % of the time of the presses and the limit is
10 %. The measure does not enter step 7 and the trial ends.**

| Project | Presses, two runs | Stay on the page | In both runs | Same clues | With a clue | Cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `astro-paper` | 263 | 52 and 53 | 52 | 100 % | 65 % | 2.2 % |
| `flower` | 219 | 82 and 83 | 29 | 100 % | 54 % | 3.6 % |
| `healthchecks` | 600 | 42 and 13 | 7 | 100 % | 7 % | 5.3 % |
| `radix-themes` | 350 | 75 and 75 | 75 | 100 % | 24 % | **10.7 %** |

- **Rule 2 holds**: Playwright agrees on 32,427 boxes of 32,427 and refuses 154 covered controls of 154.
- **Rule 3 holds**: every press made in both runs has the same clues.
- **Rule 4 holds at its limit**: three projects of four have a clue on 10 % or more of the presses, and two of four on
  fewer than half.
- **Rule 5 does not hold**: 10.9 % in one run of `radix-themes` and 10.6 % in the other, so it is not one slow machine.
  No measure failed.
- **Where the time goes.** The cost follows the number of controls. With up to 100 on the page the measure takes 0.1 s a
  press, 2 to 4 % of it. The page `/sink` shows up to 997: 3.3 s a press, 41 % of it. Looking at fewer controls there
  would probably bring the project under the limit, but that is another measure, chosen after seeing the result: it would
  need a trial of its own on other projects.
- **Read by hand**, all the clues of `radix-themes` are controls `covered` by the dialog, the menu or the popover that
  the press opens. As on the first three projects, they are true and say what everybody expects.

The other seven gave no press, for the same cause in both runs:

| Project | What stops it |
| --- | --- |
| `hexapod-simulator`, `streamlit-uber-pickups`, `leptos-start-axum` | `no_start_command`: Daodan, without a model, finds no start command |
| `fastapi-forge` | `module_environment_failed`: its dependencies are not prepared |
| `zustand` | `restore_failed`: the packages of its examples are not installed |
| `kotaemon` | `app_not_started`: the command chosen prints its help and exits |
| `tilt-example-microservices` | `page_without_controls`: the page is empty without its API |

## Limits

- The controls of a framework's development toolbar count as the project's: the explorer presses them too.
- A press is matched between the runs by its page and its name: a random name in the address (`flower` puts the
  machine's) or in the control leaves it out of rule 3.
- An event that follows no press of the exploration (a message from the server, a timer, typing, a window resized)
  gives no record.
- The read comes once the page is still, at most one second after the explorer's own wait. What moves and comes back
  before that, and what moves later, is not seen. A page that never stops is marked `unsettled`.
- One point stands for a control: something over its edge alone is not `covered`.
- Controls inside a frame are left out, and so are the windows of Tauri, whose page gives no handle to the elements.
- The clue is of the whole press, the pointer that arrives over the control included. The measure keeps the press's
  interval open for as long as it reads, some 50 ms before the click: what the app does by itself in that time is
  counted with the press.
- What a control loses when it is `replaced` (focus, typed text) is not read.

## Rerun

Cases 1 and 2 need Node, a Playwright and a browser, and run no analysed project. The commands stand at the top of
[`layout_cases.cjs`](layout_cases.cjs) and [`layout_daodan.mjs`](layout_daodan.mjs). For a broken version give
`layout_driver.py` its name after the folder: the cases must then say `WRONG`. The rule and the places of the
measure in the explorer are tested without a browser: `python -m pytest benchmarks/ui-flows-auth/test_layout.py -q`.

Case 3 waits for its conversion from Modal, like [the other commands of this folder](README.md#rerun):

```sh
modal run benchmarks/ui-flows-auth/modal_measure.py --layout                    # the eighteen projects, twice
modal run benchmarks/ui-flows-auth/modal_measure.py --layout --only flower      # one project: the run it lacks, or two new ones
```

It writes `layout.json`, with the presses of each run and the decision.
