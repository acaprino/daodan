# What a press moves, covers or replaces

[UI edges and access](README.md) · [Backlog](../../docs/backlog.md) · [The reviewer that reads the source](../review-recall/interface-layers.md)

## Question

When the exploration presses a control, can it record which of the other controls moved, ended up behind something or
were drawn again, exactly enough and often enough to help the reviewer of layers, placement and redraw?

The record is a clue, never a defect: a section that opens is meant to push what follows.

## Component

| Part | Code |
| --- | --- |
| The exploration that presses controls | [`explore.cjs`](../../daodan/core/dynamic/explore.cjs) |
| The measure under trial | [`layout.cjs`](layout.cjs), outside the product until the rule below holds |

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
3. **Projects without Sigrid**, in Daodan's container through the product's path: the five of
   [the UI measure](README.md#corpus) that the exploration has pressed at least ten controls of (`healthchecks`,
   `saaskit-deno`, `qwik-city-movies`, `flower`, `sveltekit-realworld`), each twice.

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
